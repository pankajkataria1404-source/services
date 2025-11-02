# Sentiment Data Service - API Collection

**Base URL:** `http://localhost:8082`  
**Service:** sentiment-data-service  
**Port:** 8082

---

## Table of Contents
1. [Health & Status APIs](#health--status-apis)
2. [Pipeline APIs](#pipeline-apis)
3. [Sentiment Data APIs](#sentiment-data-apis)
4. [Statistics APIs](#statistics-apis)

---

## Health & Status APIs

### 1. Health Check
**GET** `/api/health`

Check if the service is running.

**Request:**
```bash
curl -X GET http://localhost:8082/api/health
```

**Response:**
```json
{
  "status": "UP",
  "service": "sentiment-data-service"
}
```

---

### 2. Hello Endpoint
**GET** `/api/hello`

Simple hello message.

**Request:**
```bash
curl -X GET http://localhost:8082/api/hello
```

**Response:**
```json
{
  "message": "Hello from Sentiment Data Service!"
}
```

---

## Pipeline APIs

### 3. Pipeline Status
**GET** `/api/pipeline/status`

Get the current pipeline status and total records count.

**Request:**
```bash
curl -X GET http://localhost:8082/api/pipeline/status
```

**Response:**
```json
{
  "status": "READY",
  "totalRecords": 100
}
```

---

### 4. Run Pipeline
**POST** `/api/pipeline/run`

Execute the data pipeline to download and process Kaggle dataset.

**Request:**
```bash
curl -X POST http://localhost:8082/api/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{
    "kaggleDataset": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
    "kaggleUsername": "pankajk14",
    "kaggleKey": "your_api_key",
    "limitRecords": 1000,
    "performSentimentAnalysis": true
  }'
```

**Request Body (PipelineRequest):**
```json
{
  "kaggleDataset": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
  "kaggleUsername": "pankajk14",
  "kaggleKey": "your_kaggle_api_key",
  "limitRecords": 1000,
  "performSentimentAnalysis": true
}
```

**Fields:**
- `kaggleDataset` (string, optional): Kaggle dataset name (format: username/dataset-name)
- `kaggleUsername` (string, optional): Kaggle username
- `kaggleKey` (string, optional): Kaggle API key
- `limitRecords` (integer, optional): Maximum number of records to process (default: 1000)
- `performSentimentAnalysis` (boolean, optional): Whether to perform sentiment analysis (default: true)

**Response (PipelineResponse):**
```json
{
  "status": "COMPLETED",
  "message": "Pipeline completed successfully",
  "recordsProcessed": 1000,
  "recordsSaved": 1000,
  "sentimentDistribution": {
    "POSITIVE": 228,
    "NEGATIVE": 285,
    "NEUTRAL": 487
  },
  "startTime": "2025-11-02T15:35:36.661045",
  "endTime": "2025-11-02T15:36:42.123456"
}
```

---

## Sentiment Data APIs

### 5. Get Sentiments (Paginated)
**GET** `/api/pipeline/sentiments`

Get paginated list of sentiment records.

**Query Parameters:**
- `page` (integer, optional, default: 0): Page number (0-indexed)
- `size` (integer, optional, default: 20): Number of records per page (max: 100)
- `sentimentLabel` (string, optional): Filter by sentiment label (POSITIVE, NEGATIVE, NEUTRAL)

**Request Examples:**

**Get all sentiments (page 0, size 20):**
```bash
curl -X GET "http://localhost:8082/api/pipeline/sentiments?page=0&size=20"
```

**Get sentiments by label:**
```bash
curl -X GET "http://localhost:8082/api/pipeline/sentiments?sentimentLabel=POSITIVE&page=0&size=10"
```

**Get negative sentiments:**
```bash
curl -X GET "http://localhost:8082/api/pipeline/sentiments?sentimentLabel=NEGATIVE&page=0&size=10"
```

**Response:**
```json
{
  "content": [
    {
      "id": 1,
      "text": "With domestic output exceeding regional demand...",
      "sentimentLabel": "NEUTRAL",
      "sentimentScore": 0.0,
      "source": "Kaggle: Energy Crude Oil Sentiment",
      "date": "2019-07-05T12:52:01",
      "createdAt": "2025-11-02T15:18:47"
    }
  ],
  "pageable": {
    "pageNumber": 0,
    "pageSize": 20,
    "sort": {
      "sorted": false,
      "unsorted": true
    }
  },
  "totalPages": 5,
  "totalElements": 100,
  "last": false,
  "first": true,
  "numberOfElements": 20,
  "size": 20,
  "number": 0,
  "empty": false
}
```

---

### 6. Get Recent Sentiments
**GET** `/api/pipeline/sentiments/recent`

Get the most recent sentiment records.

**Query Parameters:**
- `limit` (integer, optional, default: 10): Number of recent records to return

**Request:**
```bash
curl -X GET "http://localhost:8082/api/pipeline/sentiments/recent?limit=10"
```

**Response:**
```json
[
  {
    "id": 100,
    "text": "Crude oil prices surge amid supply concerns...",
    "sentimentLabel": "POSITIVE",
    "sentimentScore": 0.75,
    "source": "Kaggle: Energy Crude Oil Sentiment",
    "date": "2019-07-05T14:30:00",
    "createdAt": "2025-11-02T15:18:50"
  },
  {
    "id": 99,
    "text": "Oil prices drop on demand fears...",
    "sentimentLabel": "NEGATIVE",
    "sentimentScore": -0.65,
    "source": "Kaggle: Energy Crude Oil Sentiment",
    "date": "2019-07-05T14:25:00",
    "createdAt": "2025-11-02T15:18:50"
  }
]
```

---

## Statistics APIs

### 7. Get Statistics
**GET** `/api/pipeline/statistics`

Get overall statistics about sentiment data.

**Request:**
```bash
curl -X GET http://localhost:8082/api/pipeline/statistics
```

**Response:**
```json
{
  "totalRecords": 1000,
  "positiveCount": 228,
  "negativeCount": 285,
  "neutralCount": 487
}
```

---

## Complete API Reference

### Summary Table

| Method | Endpoint | Description | Status |
|--------|----------|-------------|--------|
| GET | `/api/health` | Health check | ✅ |
| GET | `/api/hello` | Hello message | ✅ |
| GET | `/api/pipeline/status` | Pipeline status | ✅ |
| POST | `/api/pipeline/run` | Run data pipeline | ⚠️ |
| GET | `/api/pipeline/sentiments` | Get paginated sentiments | ✅ |
| GET | `/api/pipeline/sentiments/recent` | Get recent sentiments | ✅ |
| GET | `/api/pipeline/statistics` | Get statistics | ✅ |

---

## Data Models

### EnergySentimentResponse
```json
{
  "id": 1,
  "text": "string",
  "sentimentLabel": "POSITIVE | NEGATIVE | NEUTRAL",
  "sentimentScore": 0.0,
  "source": "string",
  "date": "2019-07-05T12:52:01",
  "createdAt": "2025-11-02T15:18:47"
}
```

### PipelineRequest
```json
{
  "kaggleDataset": "string",
  "kaggleUsername": "string",
  "kaggleKey": "string",
  "limitRecords": 1000,
  "performSentimentAnalysis": true
}
```

### PipelineResponse
```json
{
  "status": "COMPLETED | RUNNING | FAILED",
  "message": "string",
  "recordsProcessed": 1000,
  "recordsSaved": 1000,
  "sentimentDistribution": {
    "POSITIVE": 228,
    "NEGATIVE": 285,
    "NEUTRAL": 487
  },
  "startTime": "2025-11-02T15:35:36.661045",
  "endTime": "2025-11-02T15:36:42.123456"
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "message": "Invalid request parameters"
}
```

### 500 Internal Server Error
```json
{
  "status": "FAILED",
  "message": "Pipeline execution failed: Error message here"
}
```

---

## Example Workflows

### Workflow 1: Check Service and Get Statistics
```bash
# 1. Check health
curl http://localhost:8082/api/health

# 2. Get statistics
curl http://localhost:8082/api/pipeline/statistics
```

### Workflow 2: Run Pipeline and View Results
```bash
# 1. Run pipeline
curl -X POST http://localhost:8082/api/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{
    "kaggleDataset": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
    "limitRecords": 100,
    "performSentimentAnalysis": true
  }'

# 2. Get recent sentiments
curl "http://localhost:8082/api/pipeline/sentiments/recent?limit=10"

# 3. Get statistics
curl http://localhost:8082/api/pipeline/statistics
```

### Workflow 3: Query Specific Sentiment Types
```bash
# Get positive sentiments
curl "http://localhost:8082/api/pipeline/sentiments?sentimentLabel=POSITIVE&size=20"

# Get negative sentiments
curl "http://localhost:8082/api/pipeline/sentiments?sentimentLabel=NEGATIVE&size=20"

# Get neutral sentiments
curl "http://localhost:8082/api/pipeline/sentiments?sentimentLabel=NEUTRAL&size=20"
```

---

## Notes

- All timestamps are in ISO 8601 format
- Sentiment scores range from -1.0 (very negative) to 1.0 (very positive)
- Sentiment labels: POSITIVE, NEGATIVE, NEUTRAL
- Default pagination: page=0, size=20
- Maximum page size: 100

