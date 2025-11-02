# API Examples - Curl Commands

## 1. Register a New User
```bash
curl -X POST http://localhost:8080/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "john@example.com",
    "password": "password123"
  }'
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "type": "Bearer",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "createdAt": "2025-11-01T20:52:23"
  }
}
```

## 2. Login
```bash
curl -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "password": "password123"
  }'
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "type": "Bearer",
  "user": {
    "id": 1,
    "username": "johndoe",
    "email": "john@example.com",
    "createdAt": "2025-11-01T20:52:23"
  }
}
```

## 3. Get Current User Details (Protected - Requires JWT Token)
```bash
# Save the token from login response in a variable
TOKEN="eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."

curl -X GET http://localhost:8080/api/users/me \
  -H "Authorization: Bearer $TOKEN"
```

**Or directly:**
```bash
curl -X GET http://localhost:8080/api/users/me \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```

**Response:**
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "createdAt": "2025-11-01T20:52:23"
}
```

## 4. Health Check
```bash
curl -X GET http://localhost:8080/api/health
```

**Response:**
```json
{
  "status": "UP",
  "service": "authservice"
}
```

## 5. Hello Endpoint
```bash
curl -X GET http://localhost:8080/api/hello
```

**Response:**
```json
{
  "message": "Hello from Auth Service!"
}
```

## Complete Workflow Example

```bash
# Step 1: Register a user
curl -X POST http://localhost:8080/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "test123"
  }' | jq .

# Step 2: Copy the token from the response, then login (or use the token from register)
curl -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "test123"
  }' | jq -r '.token' > token.txt

# Step 3: Use the token to get user details
TOKEN=$(cat token.txt)
curl -X GET http://localhost:8080/api/users/me \
  -H "Authorization: Bearer $TOKEN" | jq .
```

## Error Examples

### Invalid Credentials
```bash
curl -X POST http://localhost:8080/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "wronguser",
    "password": "wrongpass"
  }'
```

**Response (401 Unauthorized):**
```json
{
  "message": "Invalid username or password"
}
```

### Duplicate Username
```bash
curl -X POST http://localhost:8080/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "johndoe",
    "email": "another@example.com",
    "password": "password123"
  }'
```

**Response (400 Bad Request):**
```json
{
  "message": "Username is already taken!"
}
```

### Missing or Invalid Token
```bash
curl -X GET http://localhost:8080/api/users/me
```

**Response (401 Unauthorized):**
```json
{
  "timestamp": "2025-11-01T20:52:23",
  "status": 401,
  "error": "Unauthorized",
  "message": "Full authentication is required to access this resource"
}
```

