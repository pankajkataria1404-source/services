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
    # Support environment variables for Cloud SQL
    DB_HOST: Optional[str] = None
    DB_PORT: Optional[str] = None
    DB_NAME: Optional[str] = None
    DB_USERNAME: Optional[str] = None
    DB_PASSWORD: Optional[str] = None
    DATABASE_URL: Optional[str] = None
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Construct DATABASE_URL from components if provided
        if self.DB_HOST and self.DB_NAME and self.DB_USERNAME and self.DB_PASSWORD:
            port = self.DB_PORT or "5432"
            self.DATABASE_URL = f"postgresql://{self.DB_USERNAME}:{self.DB_PASSWORD}@{self.DB_HOST}:{port}/{self.DB_NAME}"
        elif not self.DATABASE_URL:
            # Default to SQLite if no configuration provided
            self.DATABASE_URL = "sqlite:///./sentiment_data.db"
    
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
    SCHEDULED_PIPELINE_INTERVAL_MINUTES: int = 30  # For backward compatibility
    SCHEDULED_PIPELINE_INTERVAL_DAYS: int = 10  # Primary interval (10 days)
    SCHEDULED_LIMIT_RECORDS: int = 1000
    
    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()

