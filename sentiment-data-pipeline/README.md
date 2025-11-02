# Sentiment Data Pipeline Service

A Python-based microservice for downloading, processing, and analyzing sentiment data from Kaggle datasets, specifically designed for Energy Crude Oil sentiment analysis.

## Features

- 🚀 FastAPI-based REST API
- 📊 Download data from Kaggle datasets
- 🔍 Sentiment analysis using DistilBERT (Transformer model) and keyword matching
- 💾 SQLite/PostgreSQL database support
- 📈 Statistics and analytics endpoints
- 🔄 Pipeline tracking and monitoring

## Prerequisites

- Python 3.8+
- Kaggle API credentials ([Get them here](https://www.kaggle.com/account))

## Installation

1. **Clone or navigate to the service directory:**
   ```bash
   cd sentiment-data-pipeline
   ```

2. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and add your Kaggle credentials
   ```

## Configuration

Edit `.env` file with your configuration:

```env
KAGGLE_USERNAME=your_kaggle_username
KAGGLE_KEY=your_kaggle_api_key
KAGGLE_DATASET=arunrajpurohit/crude-oil-price-sentiment-analysis
PORT=8083
DATABASE_URL=sqlite:///./sentiment_data.db
```

## Running the Service

### Development Mode

```bash
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8083
```

### Production Mode

```bash
uvicorn main:app --host 0.0.0.0 --port 8083 --workers 4
```

The service will be available at `http://localhost:8083`

API documentation will be available at:
- Swagger UI: `http://localhost:8083/docs`
- ReDoc: `http://localhost:8083/redoc`

## API Endpoints

### Health Check

```bash
GET /api/health
```

### Run Pipeline

Download and process data from Kaggle:

```bash
POST /api/pipeline/run
Content-Type: application/json

{
  "kaggle_dataset": "arunrajpurohit/crude-oil-price-sentiment-analysis",
  "limit_records": 1000,
  "perform_sentiment_analysis": true
}
```

**Example with curl:**
```bash
curl -X POST http://localhost:8083/api/pipeline/run \
  -H "Content-Type: application/json" \
  -d '{
    "kaggle_dataset": "arunrajpurohit/crude-oil-price-sentiment-analysis",
    "limit_records": 1000,
    "perform_sentiment_analysis": true
  }'
```

### Get Pipeline Runs

```bash
GET /api/pipeline/runs?limit=10
```

### Get Sentiments

```bash
GET /api/sentiments?skip=0&limit=20&sentiment_label=POSITIVE
```

### Get Statistics

```bash
GET /api/statistics
```

**Response:**
```json
{
  "total_records": 1000,
  "positive_count": 350,
  "negative_count": 280,
  "neutral_count": 370,
  "sentiment_distribution": {
    "POSITIVE": 350,
    "NEGATIVE": 280,
    "NEUTRAL": 370
  }
}
```

### Get Single Sentiment

```bash
GET /api/sentiments/{sentiment_id}
```

## Project Structure

```
sentiment-data-pipeline/
├── main.py                 # FastAPI application
├── config.py               # Configuration settings
├── database.py             # Database setup
├── models.py               # SQLAlchemy models
├── schemas.py              # Pydantic schemas
├── kaggle_service.py       # Kaggle API integration
├── data_processor.py       # CSV processing
├── sentiment_analyzer.py   # Sentiment analysis
├── pipeline_service.py     # Pipeline orchestration
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variables template
└── README.md              # This file
```

## Database

The service uses SQLite by default. For production, configure PostgreSQL:

```env
DATABASE_URL=postgresql://user:password@localhost:5432/sentiment_db
```

## Sentiment Analysis

The service supports two sentiment analysis methods:

1. **DistilBERT** (default): Uses DistilBERT transformer model for sentiment analysis
2. **Keyword-based**: Matches positive/negative keywords

You can configure the method in `sentiment_analyzer.py`.

## Kaggle Dataset

Default dataset: `arunrajpurohit/crude-oil-price-sentiment-analysis`

To use a different dataset, specify it in the pipeline request:
```json
{
  "kaggle_dataset": "username/dataset-name"
}
```

## Development

### Running Tests

```bash
# Add pytest to requirements.txt for testing
pytest
```

### Code Style

```bash
# Format code
black .

# Lint code
flake8 .
```

## Docker (Optional)

Create a `Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8083

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8083"]
```

Build and run:
```bash
docker build -t sentiment-data-pipeline .
docker run -p 8083:8083 --env-file .env sentiment-data-pipeline
```

## Troubleshooting

### Kaggle API Issues

1. Verify your Kaggle credentials are correct
2. Ensure `kaggle` package is installed: `pip install kaggle`
3. Check that your Kaggle API token is valid

### Database Issues

1. Ensure database directory exists and is writable
2. For SQLite, check file permissions
3. For PostgreSQL, verify connection string and database exists

## License

This project is part of the services microservices architecture.

