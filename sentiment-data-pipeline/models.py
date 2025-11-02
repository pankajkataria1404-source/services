"""
Database models for sentiment data
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.sql import func
from database import Base


class EnergySentiment(Base):
    """Model for storing energy sentiment data"""
    __tablename__ = "energy_sentiments"

    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False, index=True)
    sentiment_label = Column(String(50), index=True)
    sentiment_score = Column(Float)
    source = Column(String(255))
    date = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    def __repr__(self):
        return f"<EnergySentiment(id={self.id}, sentiment={self.sentiment_label})>"


class PipelineRun(Base):
    """Model for tracking pipeline runs"""
    __tablename__ = "pipeline_runs"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(String(50), default="RUNNING")
    dataset_name = Column(String(255))
    records_processed = Column(Integer, default=0)
    records_saved = Column(Integer, default=0)
    error_message = Column(Text)
    start_time = Column(DateTime, server_default=func.now())
    end_time = Column(DateTime)
    created_at = Column(DateTime, server_default=func.now())

    def __repr__(self):
        return f"<PipelineRun(id={self.id}, status={self.status})>"

