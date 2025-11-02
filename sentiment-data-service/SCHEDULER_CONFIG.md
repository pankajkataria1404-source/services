# Pipeline Scheduler Configuration

## Overview

Both sentiment-data-service (Java) and sentiment-data-pipeline (Python) are configured to automatically run the data pipeline every 30 minutes.

## Java Service (Spring Boot)

### Configuration
- **File:** `application.properties`
- **Scheduler:** Spring `@Scheduled` annotation
- **Cron Expression:** `0 0/30 * * * *` (every 30 minutes)

### Settings:
```properties
pipeline.scheduled.enabled=true
pipeline.scheduled.cron=0 0/30 * * * *
pipeline.scheduled.dataset=yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil
pipeline.scheduled.limit=1000
```

### Cron Expression Format:
```
0 0/30 * * * *
│ │ │ │ │ │ │
│ │ │ │ │ │ └─ Day of week (0-7, Sunday=0 or 7)
│ │ │ │ │ └─── Month (1-12)
│ │ │ │ └───── Day of month (1-31)
│ │ │ └─────── Hour (0-23)
│ │ └───────── Minute (0-59) - 0/30 means every 30 minutes starting at 0
│ └─────────── Second (0-59)
└───────────── Fixed value (0)
```

### To Disable:
Set `pipeline.scheduled.enabled=false` in `application.properties`

---

## Python Service (FastAPI)

### Configuration
- **File:** `config.py` / `.env`
- **Scheduler:** APScheduler (BackgroundScheduler)
- **Interval:** 30 minutes

### Settings (.env):
```env
SCHEDULED_PIPELINE_ENABLED=True
SCHEDULED_PIPELINE_INTERVAL_MINUTES=30
SCHEDULED_LIMIT_RECORDS=1000
```

### To Disable:
Set `SCHEDULED_PIPELINE_ENABLED=False` in `.env`

---

## How It Works

1. **On Service Startup:**
   - Scheduler initializes
   - Job is registered to run every 30 minutes

2. **Every 30 Minutes:**
   - Downloads dataset from Kaggle
   - Processes CSV file
   - Performs sentiment analysis
   - Saves records to PostgreSQL database

3. **Logs:**
   - Check logs for scheduled execution messages
   - Java: Check application logs
   - Python: Check `/tmp/sentiment-pipeline.log`

---

## Manual Execution

You can still manually trigger the pipeline via API:

**Java Service:**
```bash
curl -X POST http://localhost:8082/api/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{"limitRecords": 1000, "performSentimentAnalysis": true}'
```

**Python Service:**
```bash
curl -X POST http://localhost:8083/api/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{"limit_records": 1000, "perform_sentiment_analysis": true}'
```

---

## Monitoring

Check scheduled runs:
- Java: Check `PipelineController` logs or database `pipeline_runs` table
- Python: Check `/tmp/sentiment-pipeline.log` or database `pipeline_runs` table

View in PostgreSQL:
```sql
SELECT * FROM pipeline_runs ORDER BY start_time DESC LIMIT 10;
```

