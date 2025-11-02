package com.pnk.sentimentdataservice.service;

import org.springframework.stereotype.Service;

import java.util.Arrays;
import java.util.List;
import java.util.Locale;

@Service
public class SentimentAnalysisService {

    // Simple keyword-based sentiment analysis
    // In production, you would use a proper NLP library or ML model
    private static final List<String> POSITIVE_WORDS = Arrays.asList(
            "good", "great", "excellent", "positive", "up", "rise", "increase",
            "bullish", "growth", "profit", "gain", "surge", "rally", "strong",
            "better", "best", "improve", "optimistic", "favorable", "promising"
    );

    private static final List<String> NEGATIVE_WORDS = Arrays.asList(
            "bad", "poor", "terrible", "negative", "down", "fall", "decrease",
            "bearish", "decline", "loss", "drop", "crash", "weak", "worse",
            "worst", "deteriorate", "pessimistic", "unfavorable", "concern"
    );

    public String analyzeSentiment(String text) {
        if (text == null || text.trim().isEmpty()) {
            return "NEUTRAL";
        }

        String lowerText = text.toLowerCase(Locale.ROOT);
        int positiveCount = 0;
        int negativeCount = 0;

        for (String word : POSITIVE_WORDS) {
            if (lowerText.contains(word)) {
                positiveCount++;
            }
        }

        for (String word : NEGATIVE_WORDS) {
            if (lowerText.contains(word)) {
                negativeCount++;
            }
        }

        if (positiveCount > negativeCount) {
            return "POSITIVE";
        } else if (negativeCount > positiveCount) {
            return "NEGATIVE";
        } else {
            return "NEUTRAL";
        }
    }

    public Double calculateSentimentScore(String text) {
        if (text == null || text.trim().isEmpty()) {
            return 0.0;
        }

        String lowerText = text.toLowerCase(Locale.ROOT);
        int positiveCount = 0;
        int negativeCount = 0;

        for (String word : POSITIVE_WORDS) {
            if (lowerText.contains(word)) {
                positiveCount++;
            }
        }

        for (String word : NEGATIVE_WORDS) {
            if (lowerText.contains(word)) {
                negativeCount++;
            }
        }

        int total = positiveCount + negativeCount;
        if (total == 0) {
            return 0.0;
        }

        // Score ranges from -1.0 (very negative) to 1.0 (very positive)
        return (double) (positiveCount - negativeCount) / total;
    }
}

