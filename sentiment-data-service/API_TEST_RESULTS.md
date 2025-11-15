# Sentiments API Test Results

## ✅ API Test - SUCCESS

**Test Date:** 2025-11-15  
**Status:** ✅ **WORKING**

---

## 🔐 JWT Authentication

- **Status:** ✅ **Working**
- **Token:** Validated successfully
- **User:** `testuser`
- **JWT Secret:** Matched with authservice

---

## 🌐 API Endpoints

### Base URL
**External IP:** `34.131.223.187`

### Correct Endpoints

1. **Get Sentiments (Paginated)**
   ```
   GET http://34.131.223.187/api/pipeline/sentiments?page=0&size=5
   ```
   - **Authentication:** JWT required
   - **Query Parameters:**
     - `page` (default: 0)
     - `size` (default: 20, max: 100)
     - `sentimentLabel` (optional: POSITIVE, NEGATIVE, NEUTRAL)

2. **Get Statistics**
   ```
   GET http://34.131.223.187/api/pipeline/statistics
   ```
   - **Authentication:** JWT required

3. **Get Recent Sentiments**
   ```
   GET http://34.131.223.187/api/pipeline/sentiments/recent?limit=10
   ```
   - **Authentication:** JWT required

4. **Run Pipeline**
   ```
   POST http://34.131.223.187/api/pipeline/run
   ```
   - **Authentication:** JWT required

---

## 📊 Test Results

### 1. Get Sentiments API

**Request:**
```bash
curl -X GET "http://34.131.223.187/api/pipeline/sentiments?page=0&size=5" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ0ZXN0dXNlciIsImlhdCI6MTc2MzIxOTY0MiwiZXhwIjoxNzY1ODExNjQyfQ.nBGVCnEy2LK63T1OX4y_4nDB4S9OEWXXLOMlTqLztQo"
```

**Response:** ✅ **200 OK**
```json
{
  "content": [
    {
      "id": 1,
      "text": "With domestic output exceeding regional demand...",
      "sentimentLabel": "NEGATIVE",
      "sentimentScore": -0.9929,
      "source": "Kaggle: Energy Crude Oil Sentiment",
      "date": "2019-07-05T12:52:01",
      "createdAt": "2025-11-15T14:52:04.159756"
    },
    ...
  ],
  "totalPages": 208,
  "totalElements": 1040,
  "size": 5,
  "number": 0
}
```

**Status:** ✅ **Working - Data returned successfully**

### 2. Get Statistics API

**Request:**
```bash
curl -X GET "http://34.131.223.187/api/pipeline/statistics" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ0ZXN0dXNlciIsImlhdCI6MTc2MzIxOTY0MiwiZXhwIjoxNzY1ODExNjQyfQ.nBGVCnEy2LK63T1OX4y_4nDB4S9OEWXXLOMlTqLztQo"
```

**Response:** ✅ **200 OK**
```json
{
  "totalRecords": 1040,
  "positiveCount": 73,
  "negativeCount": 960,
  "neutralCount": 7
}
```

**Status:** ✅ **Working - Statistics returned successfully**

---

## 📋 Database Status

- **Total Records:** 1,040
- **Positive:** 73
- **Negative:** 960
- **Neutral:** 7
- **Database:** Cloud SQL PostgreSQL ✅ Connected

---

## 🔍 Important Notes

### Endpoint Path
⚠️ **Correct Path:** `/api/pipeline/sentiments`  
❌ **Incorrect Path:** `/api/sentiments`

The controller uses `@RequestMapping("/api/pipeline")`, so all endpoints are under `/api/pipeline/`.

### JWT Token
- Token must be obtained from `authservice`
- Token must be included in `Authorization: Bearer <token>` header
- JWT secret must match between `authservice` and `sentiment-data-service`

---

## ✅ Summary

| Component | Status | Details |
|-----------|--------|---------|
| JWT Authentication | ✅ Working | Token validated successfully |
| Get Sentiments API | ✅ Working | Returns paginated data |
| Get Statistics API | ✅ Working | Returns statistics |
| Database Connection | ✅ Working | 1,040 records found |
| Cloud SQL | ✅ Connected | PostgreSQL via proxy |

---

## 🧪 Quick Test Commands

```bash
# Set variables
TOKEN="eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ0ZXN0dXNlciIsImlhdCI6MTc2MzIxOTY0MiwiZXhwIjoxNzY1ODExNjQyfQ.nBGVCnEy2LK63T1OX4y_4nDB4S9OEWXXLOMlTqLztQo"
EXTERNAL_IP="34.131.223.187"

# Get sentiments
curl -X GET "http://$EXTERNAL_IP/api/pipeline/sentiments?page=0&size=5" \
  -H "Authorization: Bearer $TOKEN"

# Get statistics
curl -X GET "http://$EXTERNAL_IP/api/pipeline/statistics" \
  -H "Authorization: Bearer $TOKEN"

# Get recent sentiments
curl -X GET "http://$EXTERNAL_IP/api/pipeline/sentiments/recent?limit=10" \
  -H "Authorization: Bearer $TOKEN"
```

---

**Status:** ✅ **ALL TESTS PASSED - API WORKING CORRECTLY**

