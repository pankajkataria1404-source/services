# Pipeline Run API - Complete Guide

## 🌐 API Endpoint

**URL:** `http://34.131.128.75/api/pipeline/run`

**Method:** `POST`

**Content-Type:** `application/json`

---

## 📋 Request Format

### Request Body

```json
{
  "kaggle_dataset": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
  "limit_records": 100,
  "perform_sentiment_analysis": true
}
```

### Request Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `kaggle_dataset` | string | Yes | Kaggle dataset identifier (format: `username/dataset-name`) |
| `limit_records` | integer | No | Maximum number of records to process (default: 1000) |
| `perform_sentiment_analysis` | boolean | No | Whether to perform sentiment analysis (default: true) |

---

## ✅ Success Response (200)

```json
{
  "id": 1,
  "status": "COMPLETED",
  "message": "Pipeline completed successfully",
  "dataset_name": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
  "records_processed": 100,
  "records_saved": 100,
  "sentiment_distribution": {
    "POSITIVE": 45,
    "NEGATIVE": 30,
    "NEUTRAL": 25
  },
  "start_time": "2025-11-15T13:00:00Z",
  "end_time": "2025-11-15T13:05:00Z",
  "error_message": null
}
```

---

## ❌ Error Response (500)

```json
{
  "detail": "Pipeline execution failed: [error message]"
}
```

---

## 🧪 Example Usage

### cURL Command

```bash
curl -X POST http://34.131.128.75/api/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{
    "kaggle_dataset": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
    "limit_records": 100,
    "perform_sentiment_analysis": true
  }'
```

### Python Example

```python
import requests

url = "http://34.131.128.75/api/pipeline/run"
payload = {
    "kaggle_dataset": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
    "limit_records": 100,
    "perform_sentiment_analysis": True
}

response = requests.post(url, json=payload)
print(response.json())
```

### JavaScript/Node.js Example

```javascript
const fetch = require('node-fetch');

const url = 'http://34.131.128.75/api/pipeline/run';
const payload = {
  kaggle_dataset: 'yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil',
  limit_records: 100,
  perform_sentiment_analysis: true
};

fetch(url, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify(payload)
})
.then(res => res.json())
.then(data => console.log(data));
```

### Postman Collection

1. **Method:** POST
2. **URL:** `http://34.131.128.75/api/pipeline/run`
3. **Headers:**
   - `Content-Type: application/json`
4. **Body (raw JSON):**
   ```json
   {
     "kaggle_dataset": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
     "limit_records": 100,
     "perform_sentiment_analysis": true
   }
   ```

---

## 📊 Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Pipeline run ID |
| `status` | string | Status: `RUNNING`, `COMPLETED`, or `FAILED` |
| `message` | string | Status message |
| `dataset_name` | string | Kaggle dataset name |
| `records_processed` | integer | Number of records processed |
| `records_saved` | integer | Number of records saved to database |
| `sentiment_distribution` | object | Distribution of sentiment labels |
| `start_time` | string | Pipeline start timestamp (ISO 8601) |
| `end_time` | string | Pipeline end timestamp (ISO 8601) |
| `error_message` | string/null | Error message if failed |

---

## ⚠️ Notes

1. **Processing Time:** Pipeline execution may take several minutes depending on:
   - Number of records to process
   - Network speed for Kaggle download
   - Sentiment analysis computation time

2. **Kaggle Credentials:** Must be configured in Kubernetes secrets:
   - `KAGGLE_USERNAME`
   - `KAGGLE_KEY`

3. **Database:** Results are automatically saved to Cloud SQL PostgreSQL:
   - Table: `energy_sentiments`
   - Pipeline history: `pipeline_runs`

4. **Scheduled Runs:** Pipeline also runs automatically every 30 minutes (if enabled)

---

## 🔍 Check Pipeline Status

After starting a pipeline run, you can check its status:

```bash
# Get recent pipeline runs
curl http://34.131.128.75/api/pipeline/runs?limit=5

# Get statistics
curl http://34.131.128.75/api/statistics
```

---

## ✅ Quick Test

```bash
# Quick test with minimal records
curl -X POST http://34.131.128.75/api/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{
    "kaggle_dataset": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
    "limit_records": 10,
    "perform_sentiment_analysis": true
  }'
```

---

## 📝 Full API Documentation

- **Base URL:** `http://34.131.128.75`
- **Health Check:** `GET /api/health`
- **Run Pipeline:** `POST /api/pipeline/run`
- **Get Pipeline Runs:** `GET /api/pipeline/runs?limit=10`
- **Get Sentiments:** `GET /api/sentiments?limit=20`
- **Get Statistics:** `GET /api/statistics`

---

**API URL:** `http://34.131.128.75/api/pipeline/run`

