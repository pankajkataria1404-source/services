# Login API Documentation

## 🔐 Login Endpoint

Authenticate a user and receive a JWT token.

---

## 📍 Endpoints

### HTTPS (Secure - Recommended)
```
POST https://returned-collective-dice-dependence.trycloudflare.com/api/auth/login
```

### HTTP (Not Secure - Development Only)
```
POST http://34.131.147.179/api/auth/login
```

---

## 📥 Request

### Method
`POST`

### Headers
```
Content-Type: application/json
```

### Request Body
```json
{
  "username": "your_username",
  "password": "your_password"
}
```

### Parameters
| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `username` | string | ✅ Yes | User's username |
| `password` | string | ✅ Yes | User's password |

---

## 📤 Response

### Success Response (200 OK)
```json
{
  "token": "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ1c2VybmFtZSIsImlhdCI6MTc2MzIwOTQyNiwiZXhwIjoxNzY1ODAxNDI2fQ...",
  "type": "Bearer",
  "user": {
    "id": 1,
    "username": "your_username",
    "email": "user@example.com",
    "createdAt": "2025-11-15T12:23:46.097082"
  }
}
```

### Error Response (401 Unauthorized)
```json
{
  "message": "Invalid username or password"
}
```

---

## 🧪 Example Usage

### cURL (HTTPS - Secure)
```bash
curl -X POST https://returned-collective-dice-dependence.trycloudflare.com/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "Test123456!"
  }'
```

### cURL (HTTP - Not Secure)
```bash
curl -X POST http://34.131.147.179/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "Test123456!"
  }'
```

### JavaScript (Fetch)
```javascript
const response = await fetch('https://returned-collective-dice-dependence.trycloudflare.com/api/auth/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    username: 'testuser',
    password: 'Test123456!'
  })
});

const data = await response.json();
console.log('Token:', data.token);
console.log('User:', data.user);
```

### Python (Requests)
```python
import requests

url = "https://returned-collective-dice-dependence.trycloudflare.com/api/auth/login"
payload = {
    "username": "testuser",
    "password": "Test123456!"
}

response = requests.post(url, json=payload)
data = response.json()

if response.status_code == 200:
    token = data['token']
    user = data['user']
    print(f"Token: {token}")
    print(f"User: {user}")
else:
    print(f"Error: {data['message']}")
```

### Java (HttpClient)
```java
HttpClient client = HttpClient.newHttpClient();
String json = "{\"username\":\"testuser\",\"password\":\"Test123456!\"}";

HttpRequest request = HttpRequest.newBuilder()
    .uri(URI.create("https://returned-collective-dice-dependence.trycloudflare.com/api/auth/login"))
    .header("Content-Type", "application/json")
    .POST(HttpRequest.BodyPublishers.ofString(json))
    .build();

HttpResponse<String> response = client.send(request, HttpResponse.BodyHandlers.ofString());
System.out.println(response.body());
```

---

## 🔑 Using the JWT Token

After successful login, use the token to access protected endpoints:

```bash
# Save token from login response
TOKEN="eyJhbGciOiJIUzI1NiJ9..."

# Use token for protected endpoints
curl https://returned-collective-dice-dependence.trycloudflare.com/api/users/me \
  -H "Authorization: Bearer $TOKEN"
```

---

## ⚠️ Error Handling

### Invalid Credentials
```json
{
  "message": "Invalid username or password"
}
```
**Status Code:** `401 Unauthorized`

### Missing Fields
```json
{
  "message": "Validation failed"
}
```
**Status Code:** `400 Bad Request`

---

## 🔒 Security Notes

1. **Always use HTTPS** in production
2. **Never log passwords** in client code
3. **Store tokens securely** (not in localStorage for sensitive apps)
4. **Token expires** after 30 days (configurable)
5. **Use strong passwords** (enforced by validation)

---

## 📋 Complete Workflow Example

```bash
# Step 1: Register a user (if not already registered)
curl -X POST https://returned-collective-dice-dependence.trycloudflare.com/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "Test123456!"
  }'

# Step 2: Login
LOGIN_RESPONSE=$(curl -s -X POST https://returned-collective-dice-dependence.trycloudflare.com/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "Test123456!"
  }')

# Step 3: Extract token
TOKEN=$(echo $LOGIN_RESPONSE | python3 -c "import sys, json; print(json.load(sys.stdin)['token'])")

# Step 4: Use token for protected endpoints
curl https://returned-collective-dice-dependence.trycloudflare.com/api/users/me \
  -H "Authorization: Bearer $TOKEN"
```

---

## 🧪 Quick Test

```bash
# Test login with a registered user
curl -X POST https://returned-collective-dice-dependence.trycloudflare.com/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "Test123456!"
  }' | python3 -m json.tool
```

---

## 📊 Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `token` | string | JWT token for authentication |
| `type` | string | Token type (always "Bearer") |
| `user.id` | integer | User's unique ID |
| `user.username` | string | User's username |
| `user.email` | string | User's email address |
| `user.createdAt` | string | Account creation timestamp |

---

## ✅ Status Codes

| Code | Meaning |
|------|---------|
| `200` | Login successful |
| `400` | Bad request (validation error) |
| `401` | Unauthorized (invalid credentials) |
| `500` | Server error |

---

**Current HTTPS URL:** `https://returned-collective-dice-dependence.trycloudflare.com`  
**Current HTTP URL:** `http://34.131.147.179`

