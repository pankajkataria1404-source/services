# Database Information for sentiment-data-pipeline

## ✅ Yes, sentiment-data-pipeline Uses a Database

The pipeline service uses **PostgreSQL** (or SQLite as fallback) to store processed data.

---

## 📊 Database Configuration

### Current Setup
- **Database Type:** PostgreSQL
- **Database Name:** `sentiment_db`
- **Connection:** `postgresql://pankajkataria@localhost:5432/sentiment_db`
- **Shared Database:** Same database as `authservice` and `sentiment-data-service`

### Default Configuration
- **Default:** SQLite (`sqlite:///./sentiment_data.db`)
- **Production:** PostgreSQL (configured via `DATABASE_URL`)

---

## 🗄️ Database Tables

The pipeline creates and uses two main tables:

### 1. `energy_sentiments`
Stores processed sentiment data from Kaggle dataset.

**Columns:**
- `id` (Integer, Primary Key)
- `text` (Text) - The tweet/text content
- `sentiment_label` (String) - POSITIVE, NEGATIVE, or NEUTRAL
- `sentiment_score` (Float) - Sentiment confidence score
- `source` (String) - Data source
- `date` (DateTime) - Original date of the tweet
- `created_at` (DateTime) - When record was created
- `updated_at` (DateTime) - Last update timestamp

### 2. `pipeline_runs`
Tracks pipeline execution history.

**Columns:**
- `id` (Integer, Primary Key)
- `status` (String) - RUNNING, COMPLETED, or FAILED
- `dataset_name` (String) - Kaggle dataset name
- `records_processed` (Integer) - Number of records processed
- `records_saved` (Integer) - Number of records saved to database
- `error_message` (Text) - Error message if failed
- `start_time` (DateTime) - Pipeline start time
- `end_time` (DateTime) - Pipeline end time
- `created_at` (DateTime) - When run was created

---

## 🔍 How Database is Used

### 1. **Storing Processed Data**
- Pipeline downloads data from Kaggle
- Processes CSV files
- Performs sentiment analysis
- **Saves results to `energy_sentiments` table**

### 2. **Tracking Pipeline Runs**
- Each pipeline execution creates a `PipelineRun` record
- Tracks status, records processed, errors
- **Stored in `pipeline_runs` table**

### 3. **Statistics and Queries**
- `/api/statistics` - Queries database for counts
- `/api/sentiments` - Retrieves data from database
- Sentiment distribution calculated from database

---

## 📋 Database Operations

### Code Examples:

**Saving Sentiment Data:**
```python
sentiment = EnergySentiment(
    text="Tweet text here",
    sentiment_label="POSITIVE",
    sentiment_score=0.95,
    source="Kaggle",
    date=datetime.now()
)
db.add(sentiment)
db.commit()
```

**Querying Data:**
```python
# Get all sentiments
sentiments = db.query(EnergySentiment).all()

# Get by sentiment label
positive = db.query(EnergySentiment).filter(
    EnergySentiment.sentiment_label == 'POSITIVE'
).all()

# Count records
total = db.query(func.count(EnergySentiment.id)).scalar()
```

---

## 🔧 Database Configuration

### Environment Variable
```bash
DATABASE_URL=postgresql://pankajkataria@localhost:5432/sentiment_db
```

### Configuration File
`config.py`:
```python
DATABASE_URL: str = "sqlite:///./sentiment_data.db"  # Default
# For PostgreSQL: "postgresql://user:password@localhost/dbname"
```

---

## 🔗 Shared Database

The pipeline uses the **same PostgreSQL database** (`sentiment_db`) as:
- ✅ `authservice` - Stores user authentication data
- ✅ `sentiment-data-service` - Java service (if it also uses this DB)

**Tables in `sentiment_db`:**
- `users` (from authservice)
- `energy_sentiments` (from sentiment-data-pipeline)
- `pipeline_runs` (from sentiment-data-pipeline)

---

## 📊 Database Schema

### energy_sentiments Table
```sql
CREATE TABLE energy_sentiments (
    id SERIAL PRIMARY KEY,
    text TEXT NOT NULL,
    sentiment_label VARCHAR(50),
    sentiment_score FLOAT,
    source VARCHAR(255),
    date TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_sentiment_label ON energy_sentiments(sentiment_label);
CREATE INDEX idx_text ON energy_sentiments(text);
```

### pipeline_runs Table
```sql
CREATE TABLE pipeline_runs (
    id SERIAL PRIMARY KEY,
    status VARCHAR(50) DEFAULT 'RUNNING',
    dataset_name VARCHAR(255),
    records_processed INTEGER DEFAULT 0,
    records_saved INTEGER DEFAULT 0,
    error_message TEXT,
    start_time TIMESTAMP DEFAULT NOW(),
    end_time TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);
```

---

## 🧪 Verify Database Connection

```bash
# Check if tables exist
psql -U pankajkataria -d sentiment_db -c "\dt"

# Check energy_sentiments table
psql -U pankajkataria -d sentiment_db -c "SELECT COUNT(*) FROM energy_sentiments;"

# Check pipeline_runs table
psql -U pankajkataria -d sentiment_db -c "SELECT * FROM pipeline_runs ORDER BY created_at DESC LIMIT 5;"
```

---

## 📝 Summary

| Aspect | Details |
|--------|---------|
| **Database Type** | PostgreSQL (production) / SQLite (default) |
| **Database Name** | `sentiment_db` |
| **Tables** | `energy_sentiments`, `pipeline_runs` |
| **Shared with** | `authservice` (same database) |
| **ORM** | SQLAlchemy |
| **Auto-created** | Yes (on startup via `init_db()`) |

---

## ✅ Conclusion

**Yes, sentiment-data-pipeline uses PostgreSQL database** to:
- Store processed sentiment data
- Track pipeline execution history
- Provide statistics and queries
- Share data with other services (same database)

The database is automatically initialized when the service starts.

