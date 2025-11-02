"""
Data processing service for CSV files from Kaggle
"""
import pandas as pd
import logging
from pathlib import Path
from typing import List, Optional, Dict
from datetime import datetime
from sqlalchemy.orm import Session
from models import EnergySentiment
from sentiment_analyzer import sentiment_analyzer
from config import settings

logger = logging.getLogger(__name__)


class DataProcessor:
    """Service for processing CSV data from Kaggle"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def process_csv_file(
        self,
        csv_path: Path,
        limit: int = None,
        perform_sentiment_analysis: bool = True,
        text_column: Optional[str] = None,
        date_column: Optional[str] = None
    ) -> Dict[str, int]:
        """
        Process CSV file and save to database
        
        Args:
            csv_path: Path to CSV file
            limit: Maximum number of records to process
            perform_sentiment_analysis: Whether to analyze sentiment
            text_column: Name of text column (auto-detect if None)
            date_column: Name of date column (auto-detect if None)
        
        Returns:
            dict with statistics
        """
        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found: {csv_path}")
        
        logger.info(f"Processing CSV file: {csv_path}")
        limit = limit or settings.DEFAULT_LIMIT_RECORDS
        
        try:
            # Read CSV file
            df = pd.read_csv(csv_path, nrows=limit)
            logger.info(f"Loaded {len(df)} records from CSV")
            
            # Auto-detect columns if not specified
            if text_column is None:
                text_column = self._detect_text_column(df.columns)
            if date_column is None:
                date_column = self._detect_date_column(df.columns)
            
            logger.info(f"Using text column: {text_column}, date column: {date_column}")
            
            if text_column not in df.columns:
                raise ValueError(f"Text column '{text_column}' not found in CSV")
            
            records_saved = 0
            records_processed = 0
            
            # Process records in batches
            for idx, row in df.iterrows():
                if records_processed >= limit:
                    break
                
                try:
                    text = str(row[text_column]) if pd.notna(row[text_column]) else None
                    
                    if not text or not text.strip():
                        continue
                    
                    # Parse date if available
                    date_value = None
                    if date_column and date_column in df.columns and pd.notna(row[date_column]):
                        date_value = self._parse_date(row[date_column])
                    
                    # Create sentiment record
                    sentiment = EnergySentiment(
                        text=text[:10000],  # Limit text length
                        source="Kaggle: Energy Crude Oil Sentiment",
                        date=date_value
                    )
                    
                    # Perform sentiment analysis if requested
                    if perform_sentiment_analysis:
                        sentiment_result = sentiment_analyzer.analyze(text)
                        sentiment.sentiment_label = sentiment_result['label']
                        sentiment.sentiment_score = sentiment_result['score']
                    
                    # Save to database
                    self.db.add(sentiment)
                    records_saved += 1
                    records_processed += 1
                    
                    # Commit in batches
                    if records_saved % settings.BATCH_SIZE == 0:
                        self.db.commit()
                        logger.debug(f"Saved {records_saved} records...")
                
                except Exception as e:
                    logger.warning(f"Error processing record {idx}: {e}")
                    continue
            
            # Final commit
            self.db.commit()
            
            logger.info(f"Processed {records_processed} records, saved {records_saved} records")
            
            return {
                'records_processed': records_processed,
                'records_saved': records_saved
            }
        
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error processing CSV file: {e}")
            raise
    
    def _detect_text_column(self, columns: List[str]) -> str:
        """Auto-detect text column name"""
        # Prioritize tweet-related columns for tweets.csv
        possible_names = ['tweet', 'Tweet', 'tweets', 'Tweets', 'text', 'Text', 
                          'content', 'Content', 'comment', 'Comment',
                          'message', 'Message', 'review', 'Review']
        
        for col in columns:
            if col in possible_names:
                return col
        
        # Return first column as default
        return columns[0] if columns else 'text'
    
    def _detect_date_column(self, columns: List[str]) -> Optional[str]:
        """Auto-detect date column name"""
        possible_names = ['date', 'Date', 'timestamp', 'Timestamp', 'time', 'Time',
                          'created_at', 'created', 'datetime', 'DateTime']
        
        for col in columns:
            if col in possible_names:
                return col
        
        return None
    
    def _parse_date(self, date_value) -> Optional[datetime]:
        """Parse date from various formats"""
        if pd.isna(date_value):
            return None
        
        try:
            # Try pandas to_datetime which handles multiple formats
            parsed = pd.to_datetime(date_value)
            return parsed.to_pydatetime()
        except:
            try:
                # Try common formats
                formats = [
                    '%Y-%m-%d %H:%M:%S',
                    '%Y-%m-%d',
                    '%m/%d/%Y',
                    '%d/%m/%Y',
                    '%Y-%m-%dT%H:%M:%S'
                ]
                
                for fmt in formats:
                    try:
                        return datetime.strptime(str(date_value), fmt)
                    except:
                        continue
            except:
                pass
        
        return None

