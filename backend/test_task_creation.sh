#!/bin/bash
# Test script for debugging the 422 error in the FastAPI task endpoint
# This script will register a user, login, and then create a task

echo "=== Testing FastAPI Task Creation Endpoints ==="
echo ""

echo "Step 1: Register a new user..."
curl -X POST http://127.0.0.1:8000/api/auth/register \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=test@example.com&password=testpassword" \
  -v
echo ""
echo "----------------------------------------"
echo ""

echo "Step 2: Login with the registered user..."
LOGIN_RESPONSE=$(curl -X POST http://127.0.0.1:8000/api/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "email=test@example.com&password=testpassword" \
  -s)

echo "$LOGIN_RESPONSE"
echo ""
TOKEN=$(echo $LOGIN_RESPONSE | python -c "import sys, json; print(json.load(sys.stdin)['access_token'])" 2>/dev/null)
echo ""
echo "Extracted token: $TOKEN"
echo ""
echo "----------------------------------------"
echo ""

if [ ! -z "$TOKEN" ]; then
    echo "Step 3: Create a task with the obtained token..."
    curl -X POST http://127.0.0.1:8000/api/tasks \
      -H "Content-Type: application/json" \
      -H "Authorization: Bearer $TOKEN" \
      -d '{"title": "Test task from curl", "description": "This is a test task created via curl", "completed": false}' \
      -v
else
    echo "Failed to extract token from login response"
fi