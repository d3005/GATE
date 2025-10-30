#!/usr/bin/env python3
"""
Backend API Testing Script
Tests the FastAPI backend endpoints for the application.
"""

import requests
import json
import uuid
from datetime import datetime
import os
import sys
from pathlib import Path

# Load environment variables to get the backend URL
def load_frontend_env():
    """Load frontend .env file to get REACT_APP_BACKEND_URL"""
    frontend_env_path = Path("/app/frontend/.env")
    env_vars = {}
    
    if frontend_env_path.exists():
        with open(frontend_env_path, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    env_vars[key] = value.strip('"')
    
    return env_vars

def test_hello_world_endpoint(base_url):
    """Test GET /api/ endpoint"""
    print("\n=== Testing GET /api/ ===")
    
    try:
        url = f"{base_url}/api/"
        print(f"Testing URL: {url}")
        
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Data: {data}")
            
            if data.get("message") == "Hello World":
                print("✅ GET /api/ test PASSED")
                return True
            else:
                print(f"❌ GET /api/ test FAILED - Expected message 'Hello World', got: {data}")
                return False
        else:
            print(f"❌ GET /api/ test FAILED - Status code: {response.status_code}")
            print(f"Response body: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ GET /api/ test FAILED - Exception: {str(e)}")
        return False

def test_create_status_check(base_url):
    """Test POST /api/status endpoint"""
    print("\n=== Testing POST /api/status ===")
    
    try:
        url = f"{base_url}/api/status"
        print(f"Testing URL: {url}")
        
        # Use realistic test data
        test_data = {"client_name": "integration_tester"}
        print(f"Request Data: {test_data}")
        
        response = requests.post(
            url, 
            json=test_data,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Data: {data}")
            
            # Validate response structure
            required_fields = ["id", "client_name", "timestamp"]
            missing_fields = [field for field in required_fields if field not in data]
            
            if missing_fields:
                print(f"❌ POST /api/status test FAILED - Missing fields: {missing_fields}")
                return False, None
            
            # Validate field types and values
            if not isinstance(data["id"], str):
                print(f"❌ POST /api/status test FAILED - ID should be string, got: {type(data['id'])}")
                return False, None
                
            # Validate UUID format
            try:
                uuid.UUID(data["id"])
            except ValueError:
                print(f"❌ POST /api/status test FAILED - Invalid UUID format: {data['id']}")
                return False, None
            
            if data["client_name"] != test_data["client_name"]:
                print(f"❌ POST /api/status test FAILED - Client name mismatch. Expected: {test_data['client_name']}, got: {data['client_name']}")
                return False, None
            
            # Validate timestamp format (should be ISO format)
            try:
                timestamp = datetime.fromisoformat(data["timestamp"].replace('Z', '+00:00'))
                print(f"Timestamp parsed successfully: {timestamp}")
            except ValueError as e:
                print(f"❌ POST /api/status test FAILED - Invalid timestamp format: {data['timestamp']}, error: {e}")
                return False, None
            
            print("✅ POST /api/status test PASSED")
            return True, data
            
        else:
            print(f"❌ POST /api/status test FAILED - Status code: {response.status_code}")
            print(f"Response body: {response.text}")
            return False, None
            
    except Exception as e:
        print(f"❌ POST /api/status test FAILED - Exception: {str(e)}")
        return False, None

def test_get_status_checks(base_url, created_item=None):
    """Test GET /api/status endpoint"""
    print("\n=== Testing GET /api/status ===")
    
    try:
        url = f"{base_url}/api/status"
        print(f"Testing URL: {url}")
        
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Data: {data}")
            
            if not isinstance(data, list):
                print(f"❌ GET /api/status test FAILED - Expected array, got: {type(data)}")
                return False
            
            print(f"Found {len(data)} status check(s)")
            
            # If we have a created item, verify it's in the list
            if created_item:
                found_item = None
                for item in data:
                    if item.get("id") == created_item["id"]:
                        found_item = item
                        break
                
                if not found_item:
                    print(f"❌ GET /api/status test FAILED - Created item not found in list")
                    return False
                
                print(f"✅ Found created item in list: {found_item}")
                
                # Validate timestamp conversion
                try:
                    timestamp = datetime.fromisoformat(found_item["timestamp"].replace('Z', '+00:00'))
                    print(f"✅ Timestamp conversion successful: {timestamp}")
                except ValueError as e:
                    print(f"❌ GET /api/status test FAILED - Timestamp conversion error: {e}")
                    return False
            
            # Validate all items have required fields and valid timestamps
            for i, item in enumerate(data):
                required_fields = ["id", "client_name", "timestamp"]
                missing_fields = [field for field in required_fields if field not in item]
                
                if missing_fields:
                    print(f"❌ GET /api/status test FAILED - Item {i} missing fields: {missing_fields}")
                    return False
                
                # Validate timestamp format
                try:
                    datetime.fromisoformat(item["timestamp"].replace('Z', '+00:00'))
                except ValueError as e:
                    print(f"❌ GET /api/status test FAILED - Item {i} invalid timestamp: {item['timestamp']}, error: {e}")
                    return False
            
            print("✅ GET /api/status test PASSED")
            return True
            
        else:
            print(f"❌ GET /api/status test FAILED - Status code: {response.status_code}")
            print(f"Response body: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ GET /api/status test FAILED - Exception: {str(e)}")
        return False

def test_get_syllabus(base_url):
    """Test GET /api/syllabus endpoint - Updated for new structure with subject, summary, content"""
    print("\n=== Testing GET /api/syllabus ===")
    
    try:
        url = f"{base_url}/api/syllabus"
        print(f"Testing URL: {url}")
        
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Data (first 500 chars): {str(data)[:500]}...")
            
            # Validate it's an array
            if not isinstance(data, list):
                print(f"❌ GET /api/syllabus test FAILED - Expected array, got: {type(data)}")
                return False
            
            # Validate at least 1 subject is returned
            if len(data) == 0:
                print(f"❌ GET /api/syllabus test FAILED - No subjects returned")
                return False
            
            print(f"✅ Found {len(data)} subject(s)")
            
            # Validate structure of each subject - NEW STRUCTURE: {subject, summary, content}
            for i, subject_entry in enumerate(data):
                # Check required fields
                if not isinstance(subject_entry, dict):
                    print(f"❌ GET /api/syllabus test FAILED - Subject {i} is not an object")
                    return False
                
                # Check for required fields: subject, summary, content
                required_fields = ["subject", "summary", "content"]
                for field in required_fields:
                    if field not in subject_entry:
                        print(f"❌ GET /api/syllabus test FAILED - Subject {i} missing '{field}' field")
                        return False
                    
                    if not isinstance(subject_entry[field], str):
                        print(f"❌ GET /api/syllabus test FAILED - Subject {i} '{field}' field is not a string, got: {type(subject_entry[field])}")
                        return False
                
                print(f"✅ Subject {i}: '{subject_entry['subject']}'")
                print(f"  Summary: {subject_entry['summary'][:100]}..." if len(subject_entry['summary']) > 100 else f"  Summary: {subject_entry['summary']}")
                print(f"  Content length: {len(subject_entry['content'])} characters")
            
            print("✅ GET /api/syllabus test PASSED")
            return True
            
        else:
            print(f"❌ GET /api/syllabus test FAILED - Status code: {response.status_code}")
            print(f"Response body: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ GET /api/syllabus test FAILED - Exception: {str(e)}")
        return False

def test_get_syllabus_meta(base_url):
    """Test GET /api/syllabus/meta endpoint"""
    print("\n=== Testing GET /api/syllabus/meta ===")
    
    try:
        url = f"{base_url}/api/syllabus/meta"
        print(f"Testing URL: {url}")
        
        response = requests.get(url, timeout=10)
        print(f"Status Code: {response.status_code}")
        print(f"Response Headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"Response Data: {data}")
            
            # Validate structure: {updated_at: string|null, count: number}
            if not isinstance(data, dict):
                print(f"❌ GET /api/syllabus/meta test FAILED - Expected object, got: {type(data)}")
                return False
            
            # Check required fields
            required_fields = ["updated_at", "count"]
            for field in required_fields:
                if field not in data:
                    print(f"❌ GET /api/syllabus/meta test FAILED - Missing '{field}' field")
                    return False
            
            # Validate updated_at (string or null)
            updated_at = data["updated_at"]
            if updated_at is not None and not isinstance(updated_at, str):
                print(f"❌ GET /api/syllabus/meta test FAILED - 'updated_at' should be string or null, got: {type(updated_at)}")
                return False
            
            # If updated_at is a string, validate ISO format
            if isinstance(updated_at, str):
                try:
                    datetime.fromisoformat(updated_at.replace('Z', '+00:00'))
                    print(f"✅ Valid timestamp format: {updated_at}")
                except ValueError as e:
                    print(f"❌ GET /api/syllabus/meta test FAILED - Invalid timestamp format: {updated_at}, error: {e}")
                    return False
            
            # Validate count (number)
            count = data["count"]
            if not isinstance(count, int):
                print(f"❌ GET /api/syllabus/meta test FAILED - 'count' should be integer, got: {type(count)}")
                return False
            
            if count < 0:
                print(f"❌ GET /api/syllabus/meta test FAILED - 'count' should be non-negative, got: {count}")
                return False
            
            print(f"✅ Meta data valid - updated_at: {updated_at}, count: {count}")
            print("✅ GET /api/syllabus/meta test PASSED")
            return True, data
            
        else:
            print(f"❌ GET /api/syllabus/meta test FAILED - Status code: {response.status_code}")
            print(f"Response body: {response.text}")
            return False, None
            
    except Exception as e:
        print(f"❌ GET /api/syllabus/meta test FAILED - Exception: {str(e)}")
        return False, None

def test_chunked_upload_workflow(base_url):
    """Test chunked upload workflow for syllabus.json"""
    print("\n=== Testing Chunked Upload Workflow ===")
    
    # Create a tiny test payload with 2 subjects
    test_payload = [
        {
            "subject": "Test Subject 1",
            "summary": "Test summary for subject 1",
            "content": "Test content for subject 1 with some details."
        },
        {
            "subject": "Test Subject 2", 
            "summary": "Test summary for subject 2",
            "content": "Test content for subject 2 with more details and information."
        }
    ]
    
    # Convert to JSON string and split into 2 chunks
    json_data = json.dumps(test_payload, ensure_ascii=False, indent=2)
    json_bytes = json_data.encode('utf-8')
    
    # Split into 2 chunks
    chunk_size = len(json_bytes) // 2
    chunk_0 = json_bytes[:chunk_size]
    chunk_1 = json_bytes[chunk_size:]
    
    print(f"Total payload size: {len(json_bytes)} bytes")
    print(f"Chunk 0 size: {len(chunk_0)} bytes")
    print(f"Chunk 1 size: {len(chunk_1)} bytes")
    
    try:
        # Step 1: Initialize upload
        print("\n--- Step 1: Initialize Upload ---")
        init_url = f"{base_url}/api/syllabus/upload/init"
        print(f"Testing URL: {init_url}")
        
        init_response = requests.post(init_url, timeout=10)
        print(f"Status Code: {init_response.status_code}")
        
        if init_response.status_code != 200:
            print(f"❌ Upload init FAILED - Status code: {init_response.status_code}")
            print(f"Response body: {init_response.text}")
            return False
        
        init_data = init_response.json()
        print(f"Init Response: {init_data}")
        
        if "upload_id" not in init_data:
            print(f"❌ Upload init FAILED - Missing upload_id in response")
            return False
        
        upload_id = init_data["upload_id"]
        print(f"✅ Upload initialized with ID: {upload_id}")
        
        # Step 2: Upload chunks
        print("\n--- Step 2: Upload Chunks ---")
        chunk_url = f"{base_url}/api/syllabus/upload/chunk"
        
        # Upload chunk 0
        print(f"Uploading chunk 0...")
        chunk_0_files = {'chunk': ('chunk_0', chunk_0, 'application/octet-stream')}
        chunk_0_data = {
            'upload_id': upload_id,
            'chunk_index': 0,
            'total_chunks': 2
        }
        
        chunk_0_response = requests.post(chunk_url, data=chunk_0_data, files=chunk_0_files, timeout=10)
        print(f"Chunk 0 Status Code: {chunk_0_response.status_code}")
        
        if chunk_0_response.status_code != 200:
            print(f"❌ Chunk 0 upload FAILED - Status code: {chunk_0_response.status_code}")
            print(f"Response body: {chunk_0_response.text}")
            return False
        
        chunk_0_result = chunk_0_response.json()
        print(f"Chunk 0 Response: {chunk_0_result}")
        
        if not chunk_0_result.get("ok"):
            print(f"❌ Chunk 0 upload FAILED - Response not ok: {chunk_0_result}")
            return False
        
        print(f"✅ Chunk 0 uploaded successfully")
        
        # Upload chunk 1
        print(f"Uploading chunk 1...")
        chunk_1_files = {'chunk': ('chunk_1', chunk_1, 'application/octet-stream')}
        chunk_1_data = {
            'upload_id': upload_id,
            'chunk_index': 1,
            'total_chunks': 2
        }
        
        chunk_1_response = requests.post(chunk_url, data=chunk_1_data, files=chunk_1_files, timeout=10)
        print(f"Chunk 1 Status Code: {chunk_1_response.status_code}")
        
        if chunk_1_response.status_code != 200:
            print(f"❌ Chunk 1 upload FAILED - Status code: {chunk_1_response.status_code}")
            print(f"Response body: {chunk_1_response.text}")
            return False
        
        chunk_1_result = chunk_1_response.json()
        print(f"Chunk 1 Response: {chunk_1_result}")
        
        if not chunk_1_result.get("ok"):
            print(f"❌ Chunk 1 upload FAILED - Response not ok: {chunk_1_result}")
            return False
        
        print(f"✅ Chunk 1 uploaded successfully")
        
        # Step 3: Complete upload with commit=false first (preview)
        print("\n--- Step 3a: Complete Upload (Preview, commit=false) ---")
        complete_url = f"{base_url}/api/syllabus/upload/complete"
        
        complete_preview_data = {
            'upload_id': upload_id,
            'total_chunks': 2,
            'commit': False
        }
        
        complete_preview_response = requests.post(complete_url, data=complete_preview_data, timeout=10)
        print(f"Complete Preview Status Code: {complete_preview_response.status_code}")
        
        if complete_preview_response.status_code != 200:
            print(f"❌ Complete preview FAILED - Status code: {complete_preview_response.status_code}")
            print(f"Response body: {complete_preview_response.text}")
            return False
        
        complete_preview_result = complete_preview_response.json()
        print(f"Complete Preview Response: {complete_preview_result}")
        
        if not complete_preview_result.get("ok"):
            print(f"❌ Complete preview FAILED - Response not ok: {complete_preview_result}")
            return False
        
        # Should have preview_count, not updated_at/count since commit=false
        if "preview_count" not in complete_preview_result:
            print(f"❌ Complete preview FAILED - Missing preview_count in response")
            return False
        
        if complete_preview_result["preview_count"] != 2:
            print(f"❌ Complete preview FAILED - Expected preview_count=2, got: {complete_preview_result['preview_count']}")
            return False
        
        print(f"✅ Preview complete - preview_count: {complete_preview_result['preview_count']}")
        
        # Step 3b: Complete upload with commit=true (actual commit)
        print("\n--- Step 3b: Complete Upload (Commit, commit=true) ---")
        
        complete_commit_data = {
            'upload_id': upload_id,
            'total_chunks': 2,
            'commit': True
        }
        
        complete_commit_response = requests.post(complete_url, data=complete_commit_data, timeout=10)
        print(f"Complete Commit Status Code: {complete_commit_response.status_code}")
        
        if complete_commit_response.status_code != 200:
            print(f"❌ Complete commit FAILED - Status code: {complete_commit_response.status_code}")
            print(f"Response body: {complete_commit_response.text}")
            return False
        
        complete_commit_result = complete_commit_response.json()
        print(f"Complete Commit Response: {complete_commit_result}")
        
        if not complete_commit_result.get("ok"):
            print(f"❌ Complete commit FAILED - Response not ok: {complete_commit_result}")
            return False
        
        # Should have updated_at and count since commit=true
        if "updated_at" not in complete_commit_result or "count" not in complete_commit_result:
            print(f"❌ Complete commit FAILED - Missing updated_at or count in response")
            return False
        
        if complete_commit_result["count"] != 2:
            print(f"❌ Complete commit FAILED - Expected count=2, got: {complete_commit_result['count']}")
            return False
        
        print(f"✅ Commit complete - updated_at: {complete_commit_result['updated_at']}, count: {complete_commit_result['count']}")
        
        # Step 4: Verify the syllabus endpoint reflects the update
        print("\n--- Step 4: Verify Syllabus Update ---")
        
        syllabus_response = requests.get(f"{base_url}/api/syllabus", timeout=10)
        if syllabus_response.status_code != 200:
            print(f"❌ Syllabus verification FAILED - Status code: {syllabus_response.status_code}")
            return False
        
        syllabus_data = syllabus_response.json()
        
        if len(syllabus_data) != 2:
            print(f"❌ Syllabus verification FAILED - Expected 2 subjects, got: {len(syllabus_data)}")
            return False
        
        # Check if our test subjects are there
        subjects = [item["subject"] for item in syllabus_data]
        expected_subjects = ["Test Subject 1", "Test Subject 2"]
        
        for expected_subject in expected_subjects:
            if expected_subject not in subjects:
                print(f"❌ Syllabus verification FAILED - Missing subject: {expected_subject}")
                return False
        
        print(f"✅ Syllabus updated successfully with test subjects: {subjects}")
        
        print("✅ Chunked Upload Workflow test PASSED")
        return True
        
    except Exception as e:
        print(f"❌ Chunked Upload Workflow test FAILED - Exception: {str(e)}")
        return False

def main():
    """Main test runner"""
    print("🚀 Starting Backend API Tests")
    print("=" * 50)
    
    # Load environment variables
    env_vars = load_frontend_env()
    base_url = env_vars.get('REACT_APP_BACKEND_URL')
    
    if not base_url:
        print("❌ REACT_APP_BACKEND_URL not found in frontend/.env")
        sys.exit(1)
    
    print(f"Base URL: {base_url}")
    
    # Track test results
    test_results = {
        "hello_world": False,
        "create_status": False,
        "get_status": False,
        "get_syllabus": False,
        "get_syllabus_meta": False,
        "chunked_upload_workflow": False
    }
    
    # Test 1: Hello World endpoint (regression check)
    test_results["hello_world"] = test_hello_world_endpoint(base_url)
    
    # Test 2: Create status check (regression check)
    create_success, created_item = test_create_status_check(base_url)
    test_results["create_status"] = create_success
    
    # Test 3: Get status checks (regression check)
    test_results["get_status"] = test_get_status_checks(base_url, created_item)
    
    # Test 4: Get syllabus endpoint (updated structure)
    test_results["get_syllabus"] = test_get_syllabus(base_url)
    
    # Test 5: Get syllabus meta endpoint (new)
    meta_success, meta_data = test_get_syllabus_meta(base_url)
    test_results["get_syllabus_meta"] = meta_success
    
    # Test 6: Chunked upload workflow (new)
    test_results["chunked_upload_workflow"] = test_chunked_upload_workflow(base_url)
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 TEST SUMMARY")
    print("=" * 50)
    
    passed_tests = sum(test_results.values())
    total_tests = len(test_results)
    
    for test_name, result in test_results.items():
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed!")
        return 0
    else:
        print("⚠️  Some tests failed!")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)