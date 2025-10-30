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
    """Test GET /api/syllabus endpoint"""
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
            
            # Validate structure of each subject
            for i, subject in enumerate(data):
                # Check required fields
                if not isinstance(subject, dict):
                    print(f"❌ GET /api/syllabus test FAILED - Subject {i} is not an object")
                    return False
                
                if "subject" not in subject:
                    print(f"❌ GET /api/syllabus test FAILED - Subject {i} missing 'subject' field")
                    return False
                
                if "topics" not in subject:
                    print(f"❌ GET /api/syllabus test FAILED - Subject {i} missing 'topics' field")
                    return False
                
                if not isinstance(subject["subject"], str):
                    print(f"❌ GET /api/syllabus test FAILED - Subject {i} 'subject' field is not a string")
                    return False
                
                if not isinstance(subject["topics"], list):
                    print(f"❌ GET /api/syllabus test FAILED - Subject {i} 'topics' field is not an array")
                    return False
                
                print(f"✅ Subject {i}: '{subject['subject']}' with {len(subject['topics'])} topics")
                
                # Validate topics structure
                for j, topic in enumerate(subject["topics"]):
                    if not isinstance(topic, dict):
                        print(f"❌ GET /api/syllabus test FAILED - Subject {i}, Topic {j} is not an object")
                        return False
                    
                    if "name" not in topic:
                        print(f"❌ GET /api/syllabus test FAILED - Subject {i}, Topic {j} missing 'name' field")
                        return False
                    
                    if "resources" not in topic:
                        print(f"❌ GET /api/syllabus test FAILED - Subject {i}, Topic {j} missing 'resources' field")
                        return False
                    
                    if not isinstance(topic["name"], str):
                        print(f"❌ GET /api/syllabus test FAILED - Subject {i}, Topic {j} 'name' field is not a string")
                        return False
                    
                    if not isinstance(topic["resources"], list):
                        print(f"❌ GET /api/syllabus test FAILED - Subject {i}, Topic {j} 'resources' field is not an array")
                        return False
                    
                    # Validate resources structure and URLs
                    for k, resource in enumerate(topic["resources"]):
                        if not isinstance(resource, dict):
                            print(f"❌ GET /api/syllabus test FAILED - Subject {i}, Topic {j}, Resource {k} is not an object")
                            return False
                        
                        if "title" not in resource or "url" not in resource:
                            print(f"❌ GET /api/syllabus test FAILED - Subject {i}, Topic {j}, Resource {k} missing 'title' or 'url' field")
                            return False
                        
                        if not isinstance(resource["title"], str) or not isinstance(resource["url"], str):
                            print(f"❌ GET /api/syllabus test FAILED - Subject {i}, Topic {j}, Resource {k} 'title' or 'url' is not a string")
                            return False
                        
                        # Validate URL format (HTTP/HTTPS)
                        url_to_check = resource["url"]
                        if not (url_to_check.startswith("http://") or url_to_check.startswith("https://")):
                            print(f"❌ GET /api/syllabus test FAILED - Subject {i}, Topic {j}, Resource {k} URL is not HTTP/HTTPS: {url_to_check}")
                            return False
                        
                        print(f"  ✅ Resource: '{resource['title']}' -> {resource['url']}")
            
            print("✅ GET /api/syllabus test PASSED")
            return True
            
        else:
            print(f"❌ GET /api/syllabus test FAILED - Status code: {response.status_code}")
            print(f"Response body: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ GET /api/syllabus test FAILED - Exception: {str(e)}")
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
        "get_syllabus": False
    }
    
    # Test 1: Hello World endpoint
    test_results["hello_world"] = test_hello_world_endpoint(base_url)
    
    # Test 2: Create status check
    create_success, created_item = test_create_status_check(base_url)
    test_results["create_status"] = create_success
    
    # Test 3: Get status checks (including verification of created item)
    test_results["get_status"] = test_get_status_checks(base_url, created_item)
    
    # Test 4: Get syllabus endpoint
    test_results["get_syllabus"] = test_get_syllabus(base_url)
    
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