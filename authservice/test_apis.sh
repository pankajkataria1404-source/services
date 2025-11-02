#!/bin/bash

echo "========================================="
echo "   Testing All Auth Service APIs"
echo "========================================="
echo ""

# Wait for application to be ready
echo "Waiting for application to start..."
for i in {1..30}; do
    if curl -s http://localhost:8080/api/health > /dev/null 2>&1; then
        echo "✅ Application is ready!"
        break
    fi
    sleep 1
done

echo ""
echo "1️⃣  Health Check API"
echo "----------------------------------------"
curl -s http://localhost:8080/api/health | python3 -m json.tool 2>/dev/null || curl -s http://localhost:8080/api/health
echo -e "\n"

echo "2️⃣  Hello Endpoint"
echo "----------------------------------------"
curl -s http://localhost:8080/api/hello | python3 -m json.tool 2>/dev/null || curl -s http://localhost:8080/api/hello
echo -e "\n"

echo "3️⃣  Register User API"
echo "----------------------------------------"
REGISTER_RESPONSE=$(curl -s -X POST http://localhost:8080/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser'$(date +%s)'",
    "email": "test'$(date +%s)'@example.com",
    "password": "test123"
  }')
echo "$REGISTER_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$REGISTER_RESPONSE"
TOKEN=$(echo "$REGISTER_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['token'])" 2>/dev/null)
echo -e "\n"

echo "4️⃣  Login API"
echo "----------------------------------------"
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo'$(date +%s)'",
    "password": "demo123"
  }')
# First register the user
REGISTER_FOR_LOGIN=$(curl -s -X POST http://localhost:8080/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "demo'$(date +%s)'",
    "email": "demo'$(date +%s)'@example.com",
    "password": "demo123"
  }')
DEMO_USER=$(echo "$REGISTER_FOR_LOGIN" | python3 -c "import sys, json; print(json.load(sys.stdin)['user']['username'])" 2>/dev/null)
LOGIN_RESPONSE=$(curl -s -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"username\": \"$DEMO_USER\", \"password\": \"demo123\"}")
echo "$LOGIN_RESPONSE" | python3 -m json.tool 2>/dev/null || echo "$LOGIN_RESPONSE"
LOGIN_TOKEN=$(echo "$LOGIN_RESPONSE" | python3 -c "import sys, json; print(json.load(sys.stdin)['token'])" 2>/dev/null)
echo -e "\n"

echo "5️⃣  Get User Details API (Protected)"
echo "----------------------------------------"
if [ ! -z "$LOGIN_TOKEN" ]; then
    curl -s -X GET http://localhost:8080/api/users/me \
      -H "Authorization: Bearer $LOGIN_TOKEN" | python3 -m json.tool 2>/dev/null || \
    curl -s -X GET http://localhost:8080/api/users/me \
      -H "Authorization: Bearer $LOGIN_TOKEN"
else
    echo "⚠️  No token available. Please login first."
fi
echo -e "\n"

echo "========================================="
echo "   All API Tests Complete!"
echo "========================================="

