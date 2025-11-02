"""
Configuration settings for the sentiment data pipeline service
"""
import os
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings"""
    
    # Service Configuration
    APP_NAME: str = "sentiment-data-pipeline"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8083
    
    # Database Configuration
    DATABASE_URL: str = "sqlite:///./sentiment_data.db"
    # For PostgreSQL: "postgresql://user:password@localhost/dbname"
    
    # Kaggle Configuration
    KAGGLE_USERNAME: Optional[str] = None
    KAGGLE_KEY: Optional[str] = None
    KAGGLE_DATASET: str = "yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil"
    KAGGLE_DATASET_FILE: str = "tweets.csv"  # Specific file to process
    
    # Data Directory
    DATA_DIRECTORY: str = "./data"
    KAGGLE_DATA_DIR: str = "./data/kaggle"
    
    # Pipeline Configuration
    DEFAULT_LIMIT_RECORDS: int = 1000
    BATCH_SIZE: int = 100
    
    # Sentiment Analysis Configuration
    USE_ML_MODEL: bool = True  # DistilBERT is enabled by default
    SENTIMENT_MODEL_PATH: Optional[str] = "distilbert-base-uncased-finetuned-sst-2-english"
    SENTIMENT_ANALYSIS_METHOD: str = "distilbert"  # Options: 'distilbert', 'keyword'
    
    # Scheduled Pipeline Configuration
    SCHEDULED_PIPELINE_ENABLED: bool = True
    SCHEDULED_PIPELINE_INTERVAL_MINUTES: int = 30
    SCHEDULED_LIMIT_RECORDS: int = 1000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()

