"""
Main FastAPI application for sentiment data pipeline service
"""
import logging
from pathlib import Path
from typing import List, Optional
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from config import settings
from database import init_db, get_db
from schemas import (
    PipelineRequest, PipelineResponse, EnergySentimentResponse,
    StatisticsResponse, HealthResponse
)
from models import EnergySentiment, PipelineRun
from pipeline_service import PipelineService
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import timedelta

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Sentiment Data Pipeline Service for Energy Crude Oil Data from Kaggle"
)

# Initialize scheduler
scheduler = BackgroundScheduler()

def run_scheduled_pipeline():
    """Scheduled task to run pipeline at configured interval"""
    if not settings.SCHEDULED_PIPELINE_ENABLED:
        logger.debug("Scheduled pipeline execution is disabled")
        return
    
    logger.info("Starting scheduled pipeline execution...")
    db = None
    try:
        db = next(get_db())
        pipeline_service = PipelineService(db)
        
        request = PipelineRequest(
            kaggle_dataset=settings.KAGGLE_DATASET,
            limit_records=settings.SCHEDULED_LIMIT_RECORDS,
            perform_sentiment_analysis=True
        )
        
        pipeline_service.run_pipeline(request)
        logger.info("Scheduled pipeline execution completed successfully")
    except Exception as e:
        logger.error(f"Scheduled pipeline execution failed: {e}", exc_info=True)
    finally:
        if db:
            db.close()

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    logger.info("Initializing database...")
    init_db()
    logger.info("Database initialized successfully")
    
    # Start scheduler if enabled
    if settings.SCHEDULED_PIPELINE_ENABLED:
        # Use days if configured, otherwise fall back to minutes
        if hasattr(settings, 'SCHEDULED_PIPELINE_INTERVAL_DAYS') and settings.SCHEDULED_PIPELINE_INTERVAL_DAYS > 0:
            interval_days = settings.SCHEDULED_PIPELINE_INTERVAL_DAYS
            trigger = IntervalTrigger(days=interval_days)
            interval_description = f"{interval_days} day{'s' if interval_days > 1 else ''}"
        else:
            interval_minutes = settings.SCHEDULED_PIPELINE_INTERVAL_MINUTES
            trigger = IntervalTrigger(minutes=interval_minutes)
            interval_description = f"{interval_minutes} minute{'s' if interval_minutes > 1 else ''}"
        
        scheduler.add_job(
            run_scheduled_pipeline,
            trigger=trigger,
            id='pipeline_job',
            name=f'Run pipeline every {interval_description}',
            replace_existing=True
        )
        scheduler.start()
        logger.info(f"Scheduled pipeline started: runs every {interval_description}")

@app.on_event("shutdown")
async def shutdown_event():
    """Shutdown scheduler on app shutdown"""
    if scheduler.running:
        scheduler.shutdown()
        logger.info("Scheduler shut down")


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint"""
    return {
        "service": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


@app.get("/api/health", response_model=HealthResponse, tags=["Health"])
async def health():
    """Health check endpoint"""
    return HealthResponse(
        status="UP",
        service=settings.APP_NAME,
        version=settings.APP_VERSION
    )


@app.post("/api/pipeline/run", response_model=PipelineResponse, tags=["Pipeline"])
async def run_pipeline(
    request: PipelineRequest,
    db: Session = Depends(get_db)
):
    """
    Run the data pipeline to download and process Kaggle dataset
    
    - **kaggle_dataset**: Kaggle dataset name (format: username/dataset-name)
    - **kaggle_username**: Kaggle username (optional if set in env)
    - **kaggle_key**: Kaggle API key (optional if set in env)
    - **limit_records**: Maximum number of records to process
    - **perform_sentiment_analysis**: Whether to perform sentiment analysis
    """
    try:
        pipeline_service = PipelineService(db)
        pipeline_run = pipeline_service.run_pipeline(request)
        
        # Get sentiment distribution
        distribution = pipeline_service._calculate_sentiment_distribution()
        
        return PipelineResponse(
            id=pipeline_run.id,
            status=pipeline_run.status,
            message="Pipeline completed successfully" if pipeline_run.status == "COMPLETED" else pipeline_run.error_message or "Pipeline failed",
            dataset_name=pipeline_run.dataset_name,
            records_processed=pipeline_run.records_processed,
            records_saved=pipeline_run.records_saved,
            sentiment_distribution=distribution,
            start_time=pipeline_run.start_time,
            end_time=pipeline_run.end_time,
            error_message=pipeline_run.error_message
        )
    
    except Exception as e:
        logger.error(f"Pipeline execution failed: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Pipeline execution failed: {str(e)}")


@app.get("/api/pipeline/runs", response_model=List[PipelineResponse], tags=["Pipeline"])
async def get_pipeline_runs(
    limit: int = Query(default=10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """Get recent pipeline runs"""
    runs = db.query(PipelineRun).order_by(PipelineRun.created_at.desc()).limit(limit).all()
    return [
        PipelineResponse(
            id=run.id,
            status=run.status,
            message=run.error_message or "Pipeline completed",
            dataset_name=run.dataset_name,
            records_processed=run.records_processed,
            records_saved=run.records_saved,
            start_time=run.start_time,
            end_time=run.end_time,
            error_message=run.error_message
        )
        for run in runs
    ]


@app.get("/api/sentiments", response_model=List[EnergySentimentResponse], tags=["Sentiments"])
async def get_sentiments(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=20, ge=1, le=100),
    sentiment_label: Optional[str] = Query(default=None),
    db: Session = Depends(get_db)
):
    """
    Get sentiment data
    
    - **skip**: Number of records to skip
    - **limit**: Maximum number of records to return
    - **sentiment_label**: Filter by sentiment label (POSITIVE, NEGATIVE, NEUTRAL)
    """
    query = db.query(EnergySentiment)
    
    if sentiment_label:
        query = query.filter(EnergySentiment.sentiment_label == sentiment_label)
    
    sentiments = query.order_by(EnergySentiment.created_at.desc()).offset(skip).limit(limit).all()
    
    return [
        EnergySentimentResponse(
            id=s.id,
            text=s.text,
            sentiment_label=s.sentiment_label,
            sentiment_score=s.sentiment_score,
            source=s.source,
            date=s.date,
            created_at=s.created_at
        )
        for s in sentiments
    ]


@app.get("/api/statistics", response_model=StatisticsResponse, tags=["Statistics"])
async def get_statistics(db: Session = Depends(get_db)):
    """Get pipeline and sentiment statistics"""
    pipeline_service = PipelineService(db)
    stats = pipeline_service.get_statistics()
    
    return StatisticsResponse(
        total_records=stats['total_records'],
        positive_count=stats['positive_count'],
        negative_count=stats['negative_count'],
        neutral_count=stats['neutral_count'],
        sentiment_distribution=stats['sentiment_distribution']
    )


@app.get("/api/sentiments/{sentiment_id}", response_model=EnergySentimentResponse, tags=["Sentiments"])
async def get_sentiment(
    sentiment_id: int,
    db: Session = Depends(get_db)
):
    """Get a specific sentiment record by ID"""
    sentiment = db.query(EnergySentiment).filter(EnergySentiment.id == sentiment_id).first()
    
    if not sentiment:
        raise HTTPException(status_code=404, detail="Sentiment not found")
    
    return EnergySentimentResponse(
        id=sentiment.id,
        text=sentiment.text,
        sentiment_label=sentiment.sentiment_label,
        sentiment_score=sentiment.sentiment_score,
        source=sentiment.source,
        date=sentiment.date,
        created_at=sentiment.created_at
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )

