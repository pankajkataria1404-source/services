"""
Pydantic schemas for API requests and responses
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict
from datetime import datetime


class PipelineRequest(BaseModel):
    """Request schema for running pipeline"""
    kaggle_dataset: Optional[str] = Field(
        default="yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil",
        description="Kaggle dataset name (format: username/dataset-name)"
    )
    kaggle_username: Optional[str] = Field(
        default=None,
        description="Kaggle username (if not set in environment)"
    )
    kaggle_key: Optional[str] = Field(
        default=None,
        description="Kaggle API key (if not set in environment)"
    )
    limit_records: int = Field(
        default=1000,
        ge=1,
        le=100000,
        description="Maximum number of records to process"
    )
    perform_sentiment_analysis: bool = Field(
        default=True,
        description="Whether to perform sentiment analysis on the data"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "kaggle_dataset": "arunrajpurohit/crude-oil-price-sentiment-analysis",
                "limit_records": 1000,
                "perform_sentiment_analysis": True
            }
        }


class PipelineResponse(BaseModel):
    """Response schema for pipeline execution"""
    id: int
    status: str
    message: str
    dataset_name: Optional[str] = None
    records_processed: int = 0
    records_saved: int = 0
    sentiment_distribution: Optional[Dict[str, int]] = None
    start_time: datetime
    end_time: Optional[datetime] = None
    error_message: Optional[str] = None

    class Config:
        from_attributes = True


class EnergySentimentResponse(BaseModel):
    """Response schema for energy sentiment data"""
    id: int
    text: str
    sentiment_label: Optional[str] = None
    sentiment_score: Optional[float] = None
    source: Optional[str] = None
    date: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True


class StatisticsResponse(BaseModel):
    """Response schema for statistics"""
    total_records: int
    positive_count: int
    negative_count: int
    neutral_count: int
    sentiment_distribution: Dict[str, int]


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    service: str
    version: str

