"""
Sentiment analysis service using various methods
"""
import re
import logging
from typing import Dict, Optional
from textblob import TextBlob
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
    
    def analyze_textblob(self, text: str) -> Dict[str, any]:
        """
        Analyze sentiment using TextBlob
        
        Returns:
            dict with 'label' and 'score'
        """
        if not text or not text.strip():
            return {'label': 'NEUTRAL', 'score': 0.0}
        
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            # Map polarity (-1 to 1) to our labels
            if polarity > 0.1:
                label = 'POSITIVE'
            elif polarity < -0.1:
                label = 'NEGATIVE'
            else:
                label = 'NEUTRAL'
            
            return {
                'label': label,
                'score': round(polarity, 4)
            }
        except Exception as e:
            logger.warning(f"TextBlob analysis failed: {e}")
            return self.analyze_keyword_based(text)
    
    def analyze(self, text: str, method: str = 'textblob') -> Dict[str, any]:
        """
        Analyze sentiment using specified method
        
        Args:
            text: Text to analyze
            method: 'keyword' or 'textblob'
        
        Returns:
            dict with 'label' and 'score'
        """
        if method == 'keyword':
            return self.analyze_keyword_based(text)
        elif method == 'textblob':
            return self.analyze_textblob(text)
        else:
            # Default to TextBlob, fallback to keyword
            try:
                return self.analyze_textblob(text)
            except:
                return self.analyze_keyword_based(text)


# Global sentiment analyzer instance
sentiment_analyzer = SentimentAnalyzer()

