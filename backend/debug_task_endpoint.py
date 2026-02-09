import requests
import json

# This is a test script to help debug the 422 error
# First, we need to authenticate to get a JWT token
BASE_URL = "http://127.0.0.1:8000/api"

def test_create_task_without_auth():
    """Test creating a task without authentication - should fail with 401 or 422"""
    url = f"{BASE_URL}/tasks"
    headers = {
        "Content-Type": "application/json"
    }
    payload = {
        "title": "Test task from debug script",
        "description": "This is a test task",
        "completed": False
    }

    print("Testing POST /api/tasks without authentication...")
    try:
        response = requests.post(url, headers=headers, json=payload)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        if response.headers.get('content-type', '').startswith('application/json'):
            print(f"JSON Response: {json.dumps(response.json(), indent=2)}")
    except Exception as e:
        print(f"Error: {e}")

def test_get_token_and_create_task():
    """Try to get a token first, then create a task"""
    # This would require a valid login, but let's see if we can at least get the structure right
    print("\nFor successful task creation, you need:")
    print("1. A valid JWT token from /api/auth/login")
    print("2. Correct JSON payload with required fields")
    print("3. Authorization header: Bearer <token>")

    print("\nCorrect request format should be:")
    print("POST /api/tasks")
    print("Headers: {")
    print('  "Content-Type": "application/json",')
    print('  "Authorization": "Bearer <valid-jwt-token>"')
    print("}")
    print("Body: {")
    print('  "title": "Required task title",')
    print('  "description": "Optional description",')
    print('  "completed": false')
    print("}")

if __name__ == "__main__":
    # First, test without auth to see the exact error
    test_create_task_without_auth()
    test_get_token_and_create_task()