# Services - Microservices Architecture

A collection of microservices for authentication, sentiment analysis, and data pipeline management.

## 🏗️ Architecture Overview

This repository contains three main services:

1. **authservice** - JWT-based authentication service (Spring Boot)
2. **sentiment-data-service** - Sentiment data management service (Spring Boot)
3. **sentiment-data-pipeline** - Data pipeline service for Kaggle data processing (Python FastAPI)

## 📦 Services

### 1. Auth Service
**Port:** 8080  
**Technology:** Spring Boot, JWT, H2 Database

JWT-based authentication service providing:
- User registration
- User login
- JWT token generation and validation
- User profile management

**Documentation:**
- [API Examples](authservice/API_EXAMPLES.md)
- [Database Access](authservice/DATABASE_ACCESS.md)

### 2. Sentiment Data Service
**Port:** 8082  
**Technology:** Spring Boot, PostgreSQL, Scheduled Tasks

Java service for managing sentiment data:
- Pipeline orchestration
- Sentiment data retrieval
- Scheduled pipeline execution (every 30 minutes)
- RESTful APIs for sentiment data access

**Documentation:**
- [API Collection](sentiment-data-service/API_COLLECTION.md)
- [Scheduler Configuration](sentiment-data-service/SCHEDULER_CONFIG.md)

### 3. Sentiment Data Pipeline
**Port:** 8083  
**Technology:** Python FastAPI, PostgreSQL, APScheduler

Python service for data pipeline operations:
- Kaggle dataset download
- CSV data processing
- Sentiment analysis (TextBlob)
- Database persistence
- Scheduled pipeline execution (every 30 minutes)

**Documentation:**
- [Pipeline README](sentiment-data-pipeline/README.md)

## 🚀 Quick Start

### Prerequisites
- Java 17+
- Maven
- Python 3.9+
- PostgreSQL 14+
- Kaggle API credentials

### Setup

1. **Clone the repository:**
```bash
git clone https://github.com/pankajkataria1404-source/services.git
cd services
```

2. **Setup PostgreSQL Database:**
```bash
# Create database
createdb sentiment_db

# Or using psql
psql -U postgres
CREATE DATABASE sentiment_db;
```

3. **Start Auth Service:**
```bash
cd authservice
./mvnw spring-boot:run
```

4. **Start Sentiment Data Service:**
```bash
cd sentiment-data-service
./mvnw spring-boot:run
```

5. **Start Sentiment Data Pipeline:**
```bash
cd sentiment-data-pipeline
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

## 🔧 Configuration

### Environment Variables

**sentiment-data-pipeline/.env:**
```env
DATABASE_URL=postgresql://user:password@localhost:5432/sentiment_db
KAGGLE_USERNAME=your_kaggle_username
KAGGLE_KEY=your_kaggle_key
SCHEDULED_PIPELINE_ENABLED=True
SCHEDULED_PIPELINE_INTERVAL_MINUTES=30
```

**sentiment-data-service/application.properties:**
```properties
spring.datasource.url=jdbc:postgresql://localhost:5432/sentiment_db
spring.datasource.username=your_db_user
spring.datasource.password=your_db_password
pipeline.scheduled.enabled=true
pipeline.scheduled.cron=0 0/30 * * * *
```

## 📡 API Endpoints

### Auth Service (Port 8080)
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/users/me` - Get current user profile

### Sentiment Data Service (Port 8082)
- `POST /api/pipeline/run` - Run pipeline manually
- `GET /api/pipeline/status` - Get pipeline status
- `GET /api/sentiments` - Get all sentiments
- `GET /api/sentiments/{id}` - Get sentiment by ID
- `GET /api/sentiments/stats` - Get statistics

### Sentiment Data Pipeline (Port 8083)
- `POST /api/pipeline/run` - Run pipeline manually
- `GET /api/pipeline/status` - Get pipeline status
- `GET /api/sentiments` - Get all sentiments
- `GET /api/sentiments/{id}` - Get sentiment by ID
- `GET /api/statistics` - Get statistics

## 🔄 Scheduled Pipeline

Both services automatically run the pipeline every **30 minutes** to:
1. Download dataset from Kaggle
2. Process CSV files
3. Perform sentiment analysis
4. Save data to PostgreSQL

See [Scheduler Configuration](sentiment-data-service/SCHEDULER_CONFIG.md) for details.

## 📊 Database Schema

Both services use the same PostgreSQL database (`sentiment_db`) with the following main tables:
- `energy_sentiment` - Stores sentiment analysis results
- `pipeline_runs` - Tracks pipeline execution history

## 🧪 Testing

### Test Auth Service:
```bash
cd authservice
./test_apis.sh
```

### Test Sentiment Data Service:
```bash
cd sentiment-data-service
./test_all_apis.sh
```

## 📝 Project Structure

```
services/
├── authservice/                    # JWT Authentication Service
│   ├── src/main/java/            # Java source code
│   ├── pom.xml                   # Maven dependencies
│   └── API_EXAMPLES.md           # API documentation
│
├── sentiment-data-service/        # Java Sentiment Data Service
│   ├── src/main/java/            # Java source code
│   ├── pom.xml                   # Maven dependencies
│   ├── API_COLLECTION.md         # API documentation
│   └── SCHEDULER_CONFIG.md       # Scheduler configuration
│
├── sentiment-data-pipeline/       # Python Pipeline Service
│   ├── main.py                   # FastAPI application
│   ├── pipeline_service.py       # Pipeline logic
│   ├── requirements.txt          # Python dependencies
│   └── README.md                 # Service documentation
│
└── README.md                     # This file
```

## 🔐 Security

- JWT tokens for authentication
- Environment variables for sensitive data
- `.gitignore` configured to exclude credentials
- `.env` files should not be committed

## 📚 Documentation

- [Auth Service API Examples](authservice/API_EXAMPLES.md)
- [Sentiment Data Service API Collection](sentiment-data-service/API_COLLECTION.md)
- [Scheduler Configuration](sentiment-data-service/SCHEDULER_CONFIG.md)
- [Pipeline Service README](sentiment-data-pipeline/README.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## 📄 License

This project is open source and available under the MIT License.

## 👤 Author

**Pankaj Kataria**
- GitHub: [@pankajkataria1404-source](https://github.com/pankajkataria1404-source)

---

Made with ❤️ for sentiment analysis in energy markets

