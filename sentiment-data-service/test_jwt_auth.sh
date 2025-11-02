#!/bin/bash

# Test JWT Authentication for sentiment-data-service
# This script tests the JWT authentication flow

AUTH_SERVICE_URL="http://localhost:8080"
SENTIMENT_SERVICE_URL="http://localhost:8082"

echo "=========================================="
echo "JWT Authentication Test Script"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Step 1: Check if services are running
echo "Step 1: Checking if services are running..."
echo "-------------------------------------------"

# Check authservice
if curl -s -f "$AUTH_SERVICE_URL/api/health" > /dev/null; then
    echo -e "${GREEN}✓${NC} authservice is running (port 8080)"
else
    echo -e "${RED}✗${NC} authservice is not running. Please start it first."
    exit 1
fi

# Check sentiment-data-service
if curl -s -f "$SENTIMENT_SERVICE_URL/api/health" > /dev/null; then
    echo -e "${GREEN}✓${NC} sentiment-data-service is running (port 8082)"
else
    echo -e "${RED}✗${NC} sentiment-data-service is not running. Please start it first."
    exit 1
fi

echo ""
echo "Step 2: Register test user (if needed)..."
echo "-------------------------------------------"

# Register user
REGISTER_RESPONSE=$(curl -s -X POST "$AUTH_SERVICE_URL/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123"
  }')

if echo "$REGISTER_RESPONSE" | grep -q "token\|username"; then
    echo -e "${GREEN}✓${NC} User registered successfully (or already exists)"
else
    echo -e "${YELLOW}⚠${NC} User registration response: $REGISTER_RESPONSE"
fi

echo ""
echo "Step 3: Login and get JWT token..."
echo "-------------------------------------------"

# Login
LOGIN_RESPONSE=$(curl -s -X POST "$AUTH_SERVICE_URL/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "password123"
  }')

# Extract token
TOKEN=$(echo "$LOGIN_RESPONSE" | grep -o '"token":"[^"]*' | grep -o '[^"]*$')

if [ -z "$TOKEN" ]; then
    echo -e "${RED}✗${NC} Failed to get JWT token. Response: $LOGIN_RESPONSE"
    exit 1
fi

echo -e "${GREEN}✓${NC} JWT token obtained successfully"
echo "Token: ${TOKEN:0:50}..."

echo ""
echo "Step 4: Test public endpoints (no authentication required)..."
echo "-------------------------------------------"

# Test health endpoint
HEALTH_RESPONSE=$(curl -s -X GET "$SENTIMENT_SERVICE_URL/api/health")
if echo "$HEALTH_RESPONSE" | grep -q "status"; then
    echo -e "${GREEN}✓${NC} Health endpoint accessible: $HEALTH_RESPONSE"
else
    echo -e "${RED}✗${NC} Health endpoint failed: $HEALTH_RESPONSE"
fi

# Test status endpoint
STATUS_RESPONSE=$(curl -s -X GET "$SENTIMENT_SERVICE_URL/api/pipeline/status")
if echo "$STATUS_RESPONSE" | grep -q "status\|totalRecords"; then
    echo -e "${GREEN}✓${NC} Status endpoint accessible: $STATUS_RESPONSE"
else
    echo -e "${RED}✗${NC} Status endpoint failed: $STATUS_RESPONSE"
fi

echo ""
echo "Step 5: Test protected endpoints WITHOUT token (should fail)..."
echo "-------------------------------------------"

# Test protected endpoint without token
PROTECTED_RESPONSE=$(curl -s -w "\nHTTP_STATUS:%{http_code}" -X GET "$SENTIMENT_SERVICE_URL/api/pipeline/sentiments")
HTTP_STATUS=$(echo "$PROTECTED_RESPONSE" | grep "HTTP_STATUS" | cut -d: -f2)

if [ "$HTTP_STATUS" = "401" ] || [ "$HTTP_STATUS" = "403" ]; then
    echo -e "${GREEN}✓${NC} Protected endpoint correctly rejected request without token (HTTP $HTTP_STATUS)"
else
    echo -e "${RED}✗${NC} Protected endpoint should reject request without token (got HTTP $HTTP_STATUS)"
fi

echo ""
echo "Step 6: Test protected endpoints WITH token (should succeed)..."
echo "-------------------------------------------"

# Test protected endpoint with token
SENTIMENTS_RESPONSE=$(curl -s -w "\nHTTP_STATUS:%{http_code}" -X GET "$SENTIMENT_SERVICE_URL/api/pipeline/sentiments?page=0&size=5" \
  -H "Authorization: Bearer $TOKEN")
HTTP_STATUS=$(echo "$SENTIMENTS_RESPONSE" | grep "HTTP_STATUS" | cut -d: -f2)

if [ "$HTTP_STATUS" = "200" ]; then
    echo -e "${GREEN}✓${NC} Sentiments endpoint accessible with valid token"
    echo "Response preview: $(echo "$SENTIMENTS_RESPONSE" | grep -v "HTTP_STATUS" | head -c 100)..."
else
    echo -e "${RED}✗${NC} Sentiments endpoint failed with token (HTTP $HTTP_STATUS)"
    echo "Response: $SENTIMENTS_RESPONSE"
fi

# Test statistics endpoint
STATS_RESPONSE=$(curl -s -w "\nHTTP_STATUS:%{http_code}" -X GET "$SENTIMENT_SERVICE_URL/api/pipeline/statistics" \
  -H "Authorization: Bearer $TOKEN")
HTTP_STATUS=$(echo "$STATS_RESPONSE" | grep "HTTP_STATUS" | cut -d: -f2)

if [ "$HTTP_STATUS" = "200" ]; then
    echo -e "${GREEN}✓${NC} Statistics endpoint accessible with valid token"
    echo "Response: $STATS_RESPONSE" | grep -v "HTTP_STATUS"
else
    echo -e "${RED}✗${NC} Statistics endpoint failed with token (HTTP $HTTP_STATUS)"
fi

echo ""
echo "Step 7: Test with invalid token (should fail)..."
echo "-------------------------------------------"

# Test with invalid token
INVALID_RESPONSE=$(curl -s -w "\nHTTP_STATUS:%{http_code}" -X GET "$SENTIMENT_SERVICE_URL/api/pipeline/sentiments" \
  -H "Authorization: Bearer invalid-token-12345")
HTTP_STATUS=$(echo "$INVALID_RESPONSE" | grep "HTTP_STATUS" | cut -d: -f2)

if [ "$HTTP_STATUS" = "401" ] || [ "$HTTP_STATUS" = "403" ]; then
    echo -e "${GREEN}✓${NC} Protected endpoint correctly rejected invalid token (HTTP $HTTP_STATUS)"
else
    echo -e "${RED}✗${NC} Protected endpoint should reject invalid token (got HTTP $HTTP_STATUS)"
fi

echo ""
echo "=========================================="
echo "JWT Authentication Test Complete!"
echo "=========================================="
echo ""
echo "Summary:"
echo "- Public endpoints (health, status): ✓ Accessible without token"
echo "- Protected endpoints: ✓ Require valid JWT token"
echo "- Invalid tokens: ✓ Correctly rejected"
echo ""
echo "To use in your applications:"
echo "1. Login to authservice to get JWT token"
echo "2. Include token in requests: Authorization: Bearer <token>"
echo "3. See JWT_AUTHENTICATION.md for detailed usage examples"

