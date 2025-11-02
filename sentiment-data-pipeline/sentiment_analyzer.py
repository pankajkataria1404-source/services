"""
Sentiment analysis service using various methods
"""
import re
import logging
from typing import Dict, Optional
import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
from transformers import pipeline
import nltk

# Download required NLTK data
try:
    nltk.download('punkt', quiet=True)
    nltk.download('vader_lexicon', quiet=True)
except:
    pass

logger = logging.getLogger(__name__)


class SentimentAnalyzer:
    """Service for analyzing sentiment of text"""
    
    def __init__(self):
        """Initialize DistilBERT model for sentiment analysis"""
        self.model_name = "distilbert-base-uncased-finetuned-sst-2-english"
        self.tokenizer = None
        self.model = None
        self.sentiment_pipeline = None
        self._load_model()
    
    def _load_model(self):
        """Load DistilBERT model and tokenizer"""
        try:
            logger.info(f"Loading DistilBERT model: {self.model_name}")
            # Use pipeline for easier sentiment analysis
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model=self.model_name,
                tokenizer=self.model_name,
                return_all_scores=False
            )
            logger.info("DistilBERT model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load DistilBERT model: {e}")
            logger.warning("Falling back to keyword-based analysis")
            self.sentiment_pipeline = None
    
    # Keyword-based sentiment words
    POSITIVE_WORDS = {
        'good', 'great', 'excellent', 'positive', 'up', 'rise', 'increase',
        'bullish', 'growth', 'profit', 'gain', 'surge', 'rally', 'strong',
        'better', 'best', 'improve', 'optimistic', 'favorable', 'promising',
        'success', 'win', 'boom', 'peak', 'high', 'gain', 'profit'
    }
    
    NEGATIVE_WORDS = {
        'bad', 'poor', 'terrible', 'negative', 'down', 'fall', 'decrease',
        'bearish', 'decline', 'loss', 'drop', 'crash', 'weak', 'worse',
        'worst', 'deteriorate', 'pessimistic', 'unfavorable', 'concern',
        'fail', 'loss', 'crash', 'low', 'deficit', 'crisis', 'panic'
    }
    
    def analyze_keyword_based(self, text: str) -> Dict[str, any]:
        """
        Analyze sentiment using keyword matching
        
        Returns:
            dict with 'label' and 'score'
        """
        if not text or not text.strip():
            return {'label': 'NEUTRAL', 'score': 0.0}
        
        text_lower = text.lower()
        
        # Count positive and negative words
        positive_count = sum(1 for word in self.POSITIVE_WORDS if word in text_lower)
        negative_count = sum(1 for word in self.NEGATIVE_WORDS if word in text_lower)
        
        # Calculate score
        total_words = positive_count + negative_count
        if total_words == 0:
            return {'label': 'NEUTRAL', 'score': 0.0}
        
        score = (positive_count - negative_count) / max(total_words, 1)
        
        # Determine label
        if score > 0.1:
            label = 'POSITIVE'
        elif score < -0.1:
            label = 'NEGATIVE'
        else:
            label = 'NEUTRAL'
        
        return {
            'label': label,
            'score': round(score, 4)
        }
    
    def analyze_distilbert(self, text: str) -> Dict[str, any]:
        """
        Analyze sentiment using DistilBERT model
        
        Returns:
            dict with 'label' and 'score'
        """
        if not text or not text.strip():
            return {'label': 'NEUTRAL', 'score': 0.0}
        
        if self.sentiment_pipeline is None:
            logger.warning("DistilBERT model not loaded, falling back to keyword-based analysis")
            return self.analyze_keyword_based(text)
        
        try:
            # Truncate text to model's max length (512 tokens for DistilBERT)
            # The pipeline will handle truncation, but we can be explicit
            max_length = 512
            
            # Use pipeline for sentiment analysis
            result = self.sentiment_pipeline(text[:max_length * 4])  # Rough char estimate
            
            # DistilBERT SST-2 returns labels: 'POSITIVE' or 'NEGATIVE'
            label_from_model = result[0]['label'].upper()
            confidence = result[0]['score']
            
            # Map DistilBERT labels to our labels
            # DistilBERT SST-2: POSITIVE/NEGATIVE
            # We need: POSITIVE/NEGATIVE/NEUTRAL
            
            if label_from_model == 'POSITIVE':
                # Map high confidence positive as POSITIVE
                # Lower confidence positive as NEUTRAL
                if confidence > 0.6:
                    label = 'POSITIVE'
                    score = confidence
                elif confidence > 0.4:
                    label = 'NEUTRAL'
                    score = confidence - 0.5  # Center around 0
                else:
                    label = 'NEUTRAL'
                    score = confidence - 0.5
            elif label_from_model == 'NEGATIVE':
                # Map high confidence negative as NEGATIVE
                # Lower confidence negative as NEUTRAL
                if confidence > 0.6:
                    label = 'NEGATIVE'
                    score = -confidence  # Negative scores
                elif confidence > 0.4:
                    label = 'NEUTRAL'
                    score = 0.5 - confidence  # Center around 0
                else:
                    label = 'NEUTRAL'
                    score = 0.5 - confidence
            else:
                label = 'NEUTRAL'
                score = 0.0
            
            return {
                'label': label,
                'score': round(score, 4)
            }
        except Exception as e:
            logger.warning(f"DistilBERT analysis failed: {e}")
            return self.analyze_keyword_based(text)
    
    def analyze(self, text: str, method: str = 'distilbert') -> Dict[str, any]:
        """
        Analyze sentiment using specified method
        
        Args:
            text: Text to analyze
            method: 'keyword', 'distilbert', or 'textblob' (legacy support)
        
        Returns:
            dict with 'label' and 'score'
        """
        if method == 'keyword':
            return self.analyze_keyword_based(text)
        elif method == 'distilbert':
            return self.analyze_distilbert(text)
        elif method == 'textblob':
            # Legacy support - fallback to keyword
            logger.warning("TextBlob method is deprecated, using keyword-based analysis")
            return self.analyze_keyword_based(text)
        else:
            # Default to DistilBERT, fallback to keyword
            try:
                return self.analyze_distilbert(text)
            except:
                return self.analyze_keyword_based(text)


# Global sentiment analyzer instance
sentiment_analyzer = SentimentAnalyzer()
