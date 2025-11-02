# Postman Collection Setup Guide

## Import the Collection

1. **Open Postman**
2. Click **"Import"** button (top left)
3. Select `Sentiment_Data_Service.postman_collection.json`
4. Click **"Import"**

## Setup Environment Variables

### Option 1: Use Collection Variables (Easiest)

The collection already includes default variables:
- `base_url_auth`: http://localhost:8080
- `base_url_sentiment`: http://localhost:8082
- `jwt_token`: (set automatically after login)
- `username`: testuser
- `password`: password123

You can edit these by:
1. Click on the collection name
2. Go to **"Variables"** tab
3. Update values as needed

### Option 2: Create Postman Environment (Recommended)

1. Click **"Environments"** (left sidebar) or click **"+"** to create new environment
2. Create environment named **"Sentiment Data Service - Local"**
3. Add these variables:

| Variable | Initial Value | Current Value |
|----------|--------------|---------------|
| `base_url_auth` | http://localhost:8080 | http://localhost:8080 |
| `base_url_sentiment` | http://localhost:8082 | http://localhost:8082 |
| `jwt_token` | (leave empty) | (auto-filled after login) |
| `username` | testuser | testuser |
| `password` | password123 | password123 |

4. **Select the environment** from the dropdown (top right)

## Quick Start

### Step 1: Get JWT Token

1. Navigate to **"Auth Service (Get JWT Token)"** folder
2. Run **"Login"** request
   - If user doesn't exist, run **"Register User"** first
3. JWT token will be automatically saved to `jwt_token` variable

### Step 2: Use Protected Endpoints

1. Navigate to any folder under **"Pipeline (Protected)"** or **"Sentiments (Protected)"**
2. All requests will automatically use the saved JWT token
3. No need to manually add Authorization header!

### Step 3: Test Public Endpoints

1. Navigate to **"Health & Status (Public)"** folder
2. These endpoints don't require authentication
3. Run any request to verify service is running

## Collection Structure

```
Sentiment Data Service API Collection
├── Auth Service (Get JWT Token)
│   ├── Register User
│   └── Login ← Start here to get JWT token
│
├── Health & Status (Public)
│   ├── Health Check
│   ├── Hello
│   └── Pipeline Status
│
├── Pipeline (Protected) ← JWT required
│   ├── Run Pipeline
│   └── Get Statistics
│
└── Sentiments (Protected) ← JWT required
    ├── Get All Sentiments (Paginated)
    ├── Get Sentiments by Label - POSITIVE
    ├── Get Sentiments by Label - NEGATIVE
    ├── Get Sentiments by Label - NEUTRAL
    └── Get Recent Sentiments
```

## Features

### Automatic JWT Token Management

- Login/Register requests automatically save JWT token
- All protected endpoints automatically use the saved token
- Pre-request scripts warn if token is missing

### Bearer Token Authentication

All protected endpoints use **Bearer Token** authentication:
- Token is automatically included in `Authorization` header
- Format: `Authorization: Bearer <token>`
- No manual header management needed!

### Test Scripts

- Login requests automatically save token to environment
- Pre-request scripts check for token before protected requests

## Usage Examples

### Example 1: Complete Flow

1. **Get Token:**
   - Run "Login" in "Auth Service" folder
   - Token automatically saved

2. **Access Protected API:**
   - Run "Get All Sentiments" in "Sentiments (Protected)" folder
   - Token automatically included

3. **Check Statistics:**
   - Run "Get Statistics" in "Pipeline (Protected)" folder
   - Token automatically included

### Example 2: Test Without Token

1. Delete or clear `jwt_token` variable
2. Try to run any protected endpoint
3. You'll see a warning in pre-request script
4. Request will fail with 401 Unauthorized

### Example 3: Manual Token Refresh

If token expires:
1. Go to "Auth Service" folder
2. Run "Login" again
3. New token will replace old one
4. Continue using protected endpoints

## Troubleshooting

### 401 Unauthorized Errors

**Problem:** Getting 401 Unauthorized on protected endpoints

**Solutions:**
1. Check if JWT token exists: View collection variables or environment variables
2. Run "Login" request again to get a fresh token
3. Verify token hasn't expired (default: 30 days)
4. Check if authservice is running on port 8080

### Token Not Saving

**Problem:** Token not automatically saved after login

**Solutions:**
1. Make sure you're using the environment (not just collection variables)
2. Check Postman Console (View → Show Postman Console) for errors
3. Verify "Login" request returns token in response

### Services Not Running

**Problem:** Connection refused errors

**Solutions:**
1. Start authservice:
   ```bash
   cd authservice
   ./mvnw spring-boot:run
   ```

2. Start sentiment-data-service:
   ```bash
   cd sentiment-data-service
   ./mvnw spring-boot:run
   ```

3. Verify services are running:
   - Health Check should return 200 OK

## Tips

1. **Use Environments** for different environments (dev, staging, prod)
2. **Save Responses** for reference (click "Save Response")
3. **Use Collections Runner** to test all endpoints automatically
4. **Export Collection** to share with team

## Advanced Features

### Custom Scripts

You can add custom scripts to:
- Automatically refresh token when expired
- Handle different error responses
- Log request/response data

### Collection Runner

1. Click on collection name
2. Click **"Run"** button
3. Select requests to run
4. Configure iterations and delays
5. Run and see results

## API Endpoints Reference

### Public Endpoints (No Auth)

- `GET /api/health` - Health check
- `GET /api/hello` - Hello message
- `GET /api/pipeline/status` - Pipeline status

### Protected Endpoints (JWT Required)

- `POST /api/pipeline/run` - Run pipeline
- `GET /api/pipeline/statistics` - Get statistics
- `GET /api/pipeline/sentiments` - Get sentiments (paginated)
- `GET /api/pipeline/sentiments?sentimentLabel=POSITIVE` - Filter by label
- `GET /api/pipeline/sentiments/recent?limit=10` - Get recent sentiments

For detailed API documentation, see `JWT_AUTHENTICATION.md` and `API_COLLECTION.md`.

