from fastapi import FastAPI, APIRouter, UploadFile, File, Form
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List
import uuid
from datetime import datetime, timezone
import json
import shutil


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")


# Define Models
class StatusCheck(BaseModel):
    model_config = ConfigDict(extra="ignore")  # Ignore MongoDB's _id field
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    client_name: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class StatusCheckCreate(BaseModel):
    client_name: str


# Syllabus models for in-app preview
class SyllabusEntry(BaseModel):
    model_config = ConfigDict(extra="ignore")

    subject: str
    summary: str | None = ""
    content: str | None = ""


SYLLABUS_FILE = ROOT_DIR / "data" / "syllabus.json"
UPLOADS_DIR = ROOT_DIR / "uploads"
UPLOADS_DIR.mkdir(exist_ok=True)


# Helpers
def _syllabus_meta():
    try:
        stat = SYLLABUS_FILE.stat()
        mtime = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()
    except FileNotFoundError:
        mtime = None
    try:
        with open(SYLLABUS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            count = len(data) if isinstance(data, list) else 0
    except Exception:
        count = 0
    return {"updated_at": mtime, "count": count}


# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "Hello World"}

@api_router.post("/status", response_model=StatusCheck)
async def create_status_check(input: StatusCheckCreate):
    status_dict = input.model_dump()
    status_obj = StatusCheck(**status_dict)
    
    # Convert to dict and serialize datetime to ISO string for MongoDB
    doc = status_obj.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    
    _ = await db.status_checks.insert_one(doc)
    return status_obj

@api_router.get("/status", response_model=List[StatusCheck])
async def get_status_checks():
    # Exclude MongoDB's _id field from the query results
    status_checks = await db.status_checks.find({}, {"_id": 0}).to_list(1000)
    
    # Convert ISO string timestamps back to datetime objects
    for check in status_checks:
        if isinstance(check['timestamp'], str):
            check['timestamp'] = datetime.fromisoformat(check['timestamp'])
    
    return status_checks


# Serve syllabus data for in-app preview (markdown capable)
@api_router.get("/syllabus", response_model=List[SyllabusEntry])
async def get_syllabus():
    with open(SYLLABUS_FILE, "r", encoding="utf-8") as f:
        raw = json.load(f)
    entries = [SyllabusEntry(**s) for s in raw]
    return entries

@api_router.get("/syllabus/meta")
async def get_syllabus_meta():
    return _syllabus_meta()


# Chunked upload flow for syllabus.json
@api_router.post("/syllabus/upload/init")
async def syllabus_upload_init():
    upload_id = str(uuid.uuid4())
    (UPLOADS_DIR / upload_id).mkdir(parents=True, exist_ok=True)
    return {"upload_id": upload_id}

@api_router.post("/syllabus/upload/chunk")
async def syllabus_upload_chunk(
    upload_id: str = Form(...),
    chunk_index: int = Form(...),
    total_chunks: int = Form(...),
    chunk: UploadFile = File(...),
):
    folder = UPLOADS_DIR / upload_id
    if not folder.exists():
        return {"ok": False, "error": "Invalid upload_id"}
    chunk_path = folder / f"chunk_{chunk_index:06d}"
    with open(chunk_path, "wb") as out:
        while True:
            b = await chunk.read(1024 * 1024)
            if not b:
                break
            out.write(b)
    return {"ok": True, "chunk_index": chunk_index, "total_chunks": total_chunks}

@api_router.post("/syllabus/upload/complete")
async def syllabus_upload_complete(
    upload_id: str = Form(...),
    total_chunks: int = Form(...),
    commit: bool = Form(True),
):
    folder = UPLOADS_DIR / upload_id
    if not folder.exists():
        return {"ok": False, "error": "Invalid upload_id"}

    # Merge chunks
    merged_path = folder / "merged.json"
    with open(merged_path, "wb") as out:
        for i in range(total_chunks):
            p = folder / f"chunk_{i:06d}"
            if not p.exists():
                return {"ok": False, "error": f"Missing chunk {i}"}
            with open(p, "rb") as inp:
                shutil.copyfileobj(inp, out)

    # Validate JSON
    try:
        with open(merged_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            return {"ok": False, "error": "JSON must be an array"}
        # lightweight schema: subject required
        for idx, item in enumerate(data):
            if not isinstance(item, dict) or "subject" not in item:
                return {"ok": False, "error": f"Entry {idx} missing 'subject'"}
            # normalize optional fields
            item.setdefault("summary", "")
            item.setdefault("content", "")
    except Exception as e:
        return {"ok": False, "error": f"Invalid JSON: {e}"}

    if commit:
        backup_path = SYLLABUS_FILE.with_suffix(".backup.json")
        try:
            if SYLLABUS_FILE.exists():
                shutil.copyfile(SYLLABUS_FILE, backup_path)
            # atomic replace
            tmp_target = SYLLABUS_FILE.with_suffix(".tmp.json")
            with open(tmp_target, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            os.replace(tmp_target, SYLLABUS_FILE)
        except Exception as e:
            return {"ok": False, "error": f"Failed to write: {e}"}

    # Cleanup could be added here, keeping chunks for traceability
    meta = _syllabus_meta() if commit else {"preview_count": len(data)}
    return {"ok": True, **meta}


# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
