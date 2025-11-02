# Pipeline API Response Format

## POST /api/pipeline/run

### Success Response (200 OK)

```json
{
    "id": 14,
    "status": "COMPLETED",
    "message": "Pipeline completed successfully",
    "dataset_name": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
    "records_processed": 10,
    "records_saved": 10,
    "sentiment_distribution": {
        "POSITIVE": 407,
        "NEUTRAL": 1186,
        "NEGATIVE": 517
    },
    "start_time": "2025-11-02T17:01:46.513201",
    "end_time": "2025-11-02T17:01:48.501846",
    "error_message": null
}
```

### Response Fields

| Field | Type | Description |
|-------|------|-------------|
| `id` | integer | Pipeline run ID |
| `status` | string | Status: `COMPLETED`, `RUNNING`, `FAILED` |
| `message` | string | Human-readable message |
| `dataset_name` | string | Name of the Kaggle dataset processed |
| `records_processed` | integer | Number of records processed |
| `records_saved` | integer | Number of records saved to database |
| `sentiment_distribution` | object | Distribution of sentiment labels |
| `start_time` | datetime | Pipeline start time (ISO 8601) |
| `end_time` | datetime | Pipeline end time (ISO 8601) |
| `error_message` | string/null | Error message if pipeline failed |

### Example Request

```bash
curl -X POST http://localhost:8083/api/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{
    "kaggle_dataset": "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
    "limit_records": 10,
    "perform_sentiment_analysis": true
  }'
```

### Request Body Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `kaggle_dataset` | string | No | `yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil` | Kaggle dataset name |
| `kaggle_username` | string | No | From env | Kaggle username |
| `kaggle_key` | string | No | From env | Kaggle API key |
| `limit_records` | integer | No | 1000 | Max records to process (1-100000) |
| `perform_sentiment_analysis` | boolean | No | true | Whether to perform sentiment analysis |

### Status Values

- `COMPLETED` - Pipeline finished successfully
- `RUNNING` - Pipeline is currently executing
- `FAILED` - Pipeline execution failed (check `error_message`)

### Error Response (500 Internal Server Error)

```json
{
    "detail": "Pipeline execution failed: <error message>"
}
```

### Common Issues

#### 1. Invalid Dataset Name
```json
{
    "detail": "Pipeline execution failed: Dataset not found"
}
```

#### 2. Kaggle Authentication Failed
```json
{
    "detail": "Pipeline execution failed: 403 Forbidden"
}
```

#### 3. Database Connection Error
```json
{
    "detail": "Pipeline execution failed: Could not connect to database"
}
```

### Response Notes

1. **sentiment_distribution**: Shows total distribution across ALL records in database, not just the current run
2. **records_processed** vs **records_saved**: May differ if some records fail validation
3. **end_time**: Will be `null` if pipeline is still running
4. **error_message**: Only populated when `status` is `FAILED`

