"""
Main pipeline service that orchestrates the data pipeline
"""
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import func

from models import EnergySentiment, PipelineRun
from schemas import PipelineRequest
from kaggle_service import KaggleService
from data_processor import DataProcessor
from sentiment_analyzer import sentiment_analyzer
from config import settings

logger = logging.getLogger(__name__)


class PipelineService:
    """Service for running the complete data pipeline"""
    
    def __init__(self, db: Session):
        self.db = db
        self.kaggle_service = KaggleService()
        self.data_processor = DataProcessor(db)
    
    def run_pipeline(self, request: PipelineRequest) -> PipelineRun:
        """
        Run the complete data pipeline
        
        Args:
            request: Pipeline request configuration
        
        Returns:
            PipelineRun object with results
        """
        # Create pipeline run record
        pipeline_run = PipelineRun(
            status="RUNNING",
            dataset_name=request.kaggle_dataset,
            start_time=datetime.now()
        )
        self.db.add(pipeline_run)
        self.db.commit()
        self.db.refresh(pipeline_run)
        
        try:
            logger.info(f"Starting pipeline run {pipeline_run.id} for dataset: {request.kaggle_dataset}")
            
            # Step 1: Download data from Kaggle
            logger.info("Step 1: Downloading data from Kaggle...")
            output_dir = self.kaggle_service.download_dataset(
                dataset=request.kaggle_dataset,
                unzip=True
            )
            
            # Step 2: Find CSV file(s) in downloaded directory
            # Look for tweets.csv specifically, or any CSV file
            csv_file = None
            dataset_file = settings.KAGGLE_DATASET_FILE or "tweets.csv"
            
            # Check if tweets.csv exists in root or in a subdirectory
            possible_paths = [
                output_dir / dataset_file,
                output_dir / "tweets.csv",
                output_dir / request.kaggle_dataset / dataset_file,
                output_dir / request.kaggle_dataset / "tweets.csv",
                output_dir / "input" / request.kaggle_dataset / dataset_file,
                output_dir / "input" / request.kaggle_dataset / "tweets.csv",
            ]
            
            for path in possible_paths:
                if path.exists():
                    csv_file = path
                    logger.info(f"Found CSV file at: {csv_file}")
                    break
            
            # If not found, search for any CSV file
            if csv_file is None:
                csv_files = list(output_dir.rglob("*.csv"))
                if csv_files:
                    csv_file = csv_files[0]
                    logger.info(f"Found CSV file: {csv_file}")
                else:
                    raise FileNotFoundError(f"No CSV files found in {output_dir}")
            
            if csv_file is None:
                raise FileNotFoundError(f"CSV file not found in {output_dir}")
            
            # Step 3: Process CSV file
            logger.info("Step 2: Processing CSV file...")
            stats = self.data_processor.process_csv_file(
                csv_path=csv_file,
                limit=request.limit_records,
                perform_sentiment_analysis=request.perform_sentiment_analysis
            )
            
            # Update pipeline run
            pipeline_run.records_processed = stats['records_processed']
            pipeline_run.records_saved = stats['records_saved']
            
            # Step 4: Calculate sentiment distribution
            logger.info("Step 3: Calculating sentiment distribution...")
            distribution = self._calculate_sentiment_distribution()
            
            # Step 5: Complete pipeline
            pipeline_run.status = "COMPLETED"
            pipeline_run.end_time = datetime.now()
            
            self.db.commit()
            
            logger.info(f"Pipeline run {pipeline_run.id} completed successfully")
            logger.info(f"Records processed: {stats['records_processed']}, Saved: {stats['records_saved']}")
            
            return pipeline_run
        
        except Exception as e:
            logger.error(f"Pipeline run {pipeline_run.id} failed: {e}", exc_info=True)
            
            pipeline_run.status = "FAILED"
            pipeline_run.error_message = str(e)
            pipeline_run.end_time = datetime.now()
            self.db.commit()
            
            raise
    
    def _calculate_sentiment_distribution(self) -> Dict[str, int]:
        """Calculate sentiment distribution from database"""
        results = (
            self.db.query(
                EnergySentiment.sentiment_label,
                func.count(EnergySentiment.id).label('count')
            )
            .group_by(EnergySentiment.sentiment_label)
            .all()
        )
        
        distribution = {}
        for label, count in results:
            distribution[label or 'UNKNOWN'] = count
        
        return distribution
    
    def get_statistics(self) -> Dict:
        """Get pipeline statistics"""
        total_records = self.db.query(func.count(EnergySentiment.id)).scalar() or 0
        
        positive_count = (
            self.db.query(func.count(EnergySentiment.id))
            .filter(EnergySentiment.sentiment_label == 'POSITIVE')
            .scalar() or 0
        )
        
        negative_count = (
            self.db.query(func.count(EnergySentiment.id))
            .filter(EnergySentiment.sentiment_label == 'NEGATIVE')
            .scalar() or 0
        )
        
        neutral_count = (
            self.db.query(func.count(EnergySentiment.id))
            .filter(EnergySentiment.sentiment_label == 'NEUTRAL')
            .scalar() or 0
        )
        
        return {
            'total_records': total_records,
            'positive_count': positive_count,
            'negative_count': negative_count,
            'neutral_count': neutral_count,
            'sentiment_distribution': {
                'POSITIVE': positive_count,
                'NEGATIVE': negative_count,
                'NEUTRAL': neutral_count
            }
        }

