# JWT Authentication Guide

## Overview

The `sentiment-data-service` now uses JWT authentication to secure its APIs. JWT tokens are issued by the `authservice` and validated by `sentiment-data-service`.

## Authentication Flow

1. **User authenticates with authservice**
   - POST `/api/auth/login` with username and password
   - Receive JWT token in response

2. **Use JWT token to access sentiment-data-service APIs**
   - Include token in `Authorization` header
   - Format: `Authorization: Bearer <token>`

## Setup

### 1. JWT Secret Configuration

The JWT secret must match between `authservice` and `sentiment-data-service`:

**authservice/application.properties:**
```properties
jwt.secret=mySecretKey1234567890123456789012345678901234567890
```

**sentiment-data-service/application.properties:**
```properties
jwt.secret=mySecretKey1234567890123456789012345678901234567890
```

**⚠️ Important:** Both services must use the same JWT secret for token validation to work.

### 2. Start Services

1. Start authservice (port 8080):
   ```bash
   cd authservice
   ./mvnw spring-boot:run
   ```

2. Start sentiment-data-service (port 8082):
   ```bash
   cd sentiment-data-service
   ./mvnw spring-boot:run
   ```

## API Endpoints

### Public Endpoints (No Authentication Required)

- `GET /api/health` - Health check
- `GET /api/hello` - Hello endpoint
- `GET /api/pipeline/status` - Pipeline status

### Protected Endpoints (JWT Authentication Required)

All other endpoints require a valid JWT token:

- `POST /api/pipeline/run` - Run pipeline
- `GET /api/pipeline/sentiments` - Get sentiments (paginated)
- `GET /api/pipeline/sentiments/recent` - Get recent sentiments
- `GET /api/pipeline/statistics` - Get statistics

## Usage Examples

### 1. Login to Get JWT Token

```bash
# Register a user (if not already registered)
curl -X POST http://localhost:8080/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "user1",
    "email": "user1@example.com",
    "password": "password123"
  }'

# Login to get JWT token
curl -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "user1",
    "password": "password123"
  }'
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "username": "user1",
  "email": "user1@example.com"
}
```

### 2. Access Protected Sentiment Data Service APIs

```bash
# Set token variable
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

# Run pipeline
curl -X POST http://localhost:8082/api/pipeline/run \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "kaggleDataset": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
    "limitRecords": 100,
    "performSentimentAnalysis": true
  }'

# Get sentiments
curl -X GET "http://localhost:8082/api/pipeline/sentiments?page=0&size=10" \
  -H "Authorization: Bearer $TOKEN"

# Get recent sentiments
curl -X GET "http://localhost:8082/api/pipeline/sentiments/recent?limit=5" \
  -H "Authorization: Bearer $TOKEN"

# Get statistics
curl -X GET http://localhost:8082/api/pipeline/statistics \
  -H "Authorization: Bearer $TOKEN"
```

### 3. Test Without Token (Should Fail)

```bash
# Try to access protected endpoint without token
curl -X GET http://localhost:8082/api/pipeline/sentiments

# Response: 401 Unauthorized
```

### 4. Test With Invalid Token (Should Fail)

```bash
# Try to access protected endpoint with invalid token
curl -X GET http://localhost:8082/api/pipeline/sentiments \
  -H "Authorization: Bearer invalid-token"

# Response: 401 Unauthorized
```

## Error Responses

### 401 Unauthorized
- No token provided
- Invalid token
- Expired token

**Example:**
```json
{
  "timestamp": "2024-11-02T10:30:00.000+00:00",
  "status": 401,
  "error": "Unauthorized",
  "message": "JWT token is missing or invalid",
  "path": "/api/pipeline/sentiments"
}
```

### 403 Forbidden
- Token is valid but user doesn't have required permissions

## Complete Example Script

```bash
#!/bin/bash

# Step 1: Register user (if needed)
curl -X POST http://localhost:8080/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123"
  }'

# Step 2: Login and get token
TOKEN=$(curl -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "password123"
  }' | jq -r '.token')

echo "Token: $TOKEN"

# Step 3: Access protected APIs
curl -X GET "http://localhost:8082/api/pipeline/sentiments?page=0&size=10" \
  -H "Authorization: Bearer $TOKEN"
```

## Integration with Frontend

### JavaScript/TypeScript Example

```javascript
// Login function
async function login(username, password) {
  const response = await fetch('http://localhost:8080/api/auth/login', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ username, password }),
  });
  
  const data = await response.json();
  localStorage.setItem('jwt_token', data.token);
  return data.token;
}

// API call with token
async function getSentiments(token) {
  const response = await fetch('http://localhost:8082/api/pipeline/sentiments', {
    method: 'GET',
    headers: {
      'Authorization': `Bearer ${token}`,
    },
  });
  
  return await response.json();
}

// Usage
const token = await login('user1', 'password123');
const sentiments = await getSentiments(token);
```

## Security Best Practices

1. **Always use HTTPS in production** - JWT tokens should only be transmitted over secure connections
2. **Store tokens securely** - Use httpOnly cookies or secure storage mechanisms
3. **Implement token refresh** - Use refresh tokens to get new access tokens
4. **Set appropriate expiration times** - Default is 30 days, adjust based on your needs
5. **Validate tokens server-side** - Never trust client-side validation alone
6. **Rotate JWT secrets regularly** - Change the secret periodically for better security

## Troubleshooting

### Token Validation Fails

1. **Check JWT secret matches:**
   - Verify `jwt.secret` in both services' `application.properties`
   - Secrets must be identical

2. **Check token expiration:**
   - Default expiration is 30 days (2592000000 milliseconds)
   - Try getting a new token

3. **Check token format:**
   - Must include `Bearer ` prefix: `Authorization: Bearer <token>`
   - Token should start with `eyJ`

4. **Check service logs:**
   - Check authservice logs for token generation errors
   - Check sentiment-data-service logs for validation errors

## Architecture

```
┌─────────────┐         ┌──────────────────────┐         ┌─────────────────────┐
│   Client    │────────▶│    authservice       │────────▶│ sentiment-data-     │
│             │  Login  │  (Port 8080)         │  JWT    │  service            │
│             │         │  - Issues JWT tokens │  Token  │  (Port 8082)        │
│             │         │                      │         │  - Validates tokens │
│             │◀────────│                      │         │  - Protects APIs    │
│             │  Token  │                      │         │                      │
└─────────────┘         └──────────────────────┘         └─────────────────────┘
```

## Next Steps

- [ ] Implement role-based access control (RBAC)
- [ ] Add token refresh mechanism
- [ ] Add request rate limiting
- [ ] Implement API key alternative authentication
- [ ] Add OAuth2 support

