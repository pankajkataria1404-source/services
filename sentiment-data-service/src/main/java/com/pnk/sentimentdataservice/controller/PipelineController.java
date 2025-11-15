package com.pnk.sentimentdataservice.controller;

import com.pnk.sentimentdataservice.dto.EnergySentimentResponse;
import com.pnk.sentimentdataservice.dto.PipelineRequest;
import com.pnk.sentimentdataservice.dto.PipelineResponse;
import com.pnk.sentimentdataservice.entity.EnergySentiment;
import com.pnk.sentimentdataservice.repository.EnergySentimentRepository;
import com.pnk.sentimentdataservice.service.KagglePipelineService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;
import org.springframework.data.domain.Pageable;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.stream.Collectors;

@RestController
@RequestMapping("/api/pipeline")
public class PipelineController {

    @Autowired
    private KagglePipelineService pipelineService;

    @Autowired
    private EnergySentimentRepository repository;

    @PostMapping("/run")
    public ResponseEntity<PipelineResponse> runPipeline(@RequestBody PipelineRequest request) {
        try {
            PipelineResponse response = pipelineService.runPipeline(request);
            return ResponseEntity.ok(response);
        } catch (Exception e) {
            PipelineResponse errorResponse = new PipelineResponse();
            errorResponse.setStatus("FAILED");
            errorResponse.setMessage("Pipeline execution failed: " + e.getMessage());
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(errorResponse);
        }
    }

    @GetMapping("/status")
    public ResponseEntity<?> getPipelineStatus() {
        try {
            long totalRecords = repository.count();
            return ResponseEntity.ok(new PipelineStatusResponse("READY", totalRecords));
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(new ErrorResponse("Error getting pipeline status: " + e.getMessage()));
        }
    }

    @GetMapping("/sentiments")
    public ResponseEntity<Page<EnergySentimentResponse>> getSentiments(
            @RequestParam(defaultValue = "0") int page,
            @RequestParam(defaultValue = "20") int size,
            @RequestParam(required = false) String sentimentLabel) {

        Pageable pageable = PageRequest.of(page, size);
        Page<EnergySentiment> sentiments;

        if (sentimentLabel != null && !sentimentLabel.isEmpty()) {
            sentiments = repository.findBySentimentLabel(sentimentLabel, pageable);
        } else {
            sentiments = repository.findAll(pageable);
        }

        Page<EnergySentimentResponse> responsePage = sentiments.map(this::convertToResponse);
        return ResponseEntity.ok(responsePage);
    }

    @GetMapping("/sentiments/recent")
    public ResponseEntity<List<EnergySentimentResponse>> getRecentSentiments(
            @RequestParam(defaultValue = "10") int limit) {
        List<EnergySentiment> sentiments = pipelineService.getRecentSentiments(limit);
        List<EnergySentimentResponse> responses = sentiments.stream()
                .map(this::convertToResponse)
                .collect(Collectors.toList());
        return ResponseEntity.ok(responses);
    }

    @GetMapping("/statistics")
    public ResponseEntity<?> getStatistics() {
        try {
            long totalRecords = repository.count();
            long positiveCount = repository.countBySentimentLabel("POSITIVE");
            long negativeCount = repository.countBySentimentLabel("NEGATIVE");
            long neutralCount = repository.countBySentimentLabel("NEUTRAL");

            StatisticsResponse stats = new StatisticsResponse();
            stats.setTotalRecords(totalRecords);
            stats.setPositiveCount(positiveCount);
            stats.setNegativeCount(negativeCount);
            stats.setNeutralCount(neutralCount);
            
            // Calculate percentages
            if (totalRecords > 0) {
                stats.setPositivePercentage((double) positiveCount / totalRecords * 100.0);
                stats.setNegativePercentage((double) negativeCount / totalRecords * 100.0);
                stats.setNeutralPercentage((double) neutralCount / totalRecords * 100.0);
            } else {
                stats.setPositivePercentage(0.0);
                stats.setNegativePercentage(0.0);
                stats.setNeutralPercentage(0.0);
            }

            return ResponseEntity.ok(stats);
        } catch (Exception e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(new ErrorResponse("Error getting statistics: " + e.getMessage()));
        }
    }

    private EnergySentimentResponse convertToResponse(EnergySentiment sentiment) {
        EnergySentimentResponse response = new EnergySentimentResponse();
        response.setId(sentiment.getId());
        response.setText(sentiment.getText());
        response.setSentimentLabel(sentiment.getSentimentLabel());
        response.setSentimentScore(sentiment.getSentimentScore());
        response.setSource(sentiment.getSource());
        response.setDate(sentiment.getDate());
        response.setCreatedAt(sentiment.getCreatedAt());
        return response;
    }

    // Inner classes for responses
    private static class PipelineStatusResponse {
        private String status;
        private long totalRecords;

        public PipelineStatusResponse(String status, long totalRecords) {
            this.status = status;
            this.totalRecords = totalRecords;
        }

        public String getStatus() {
            return status;
        }

        public void setStatus(String status) {
            this.status = status;
        }

        public long getTotalRecords() {
            return totalRecords;
        }

        public void setTotalRecords(long totalRecords) {
            this.totalRecords = totalRecords;
        }
    }

    private static class StatisticsResponse {
        private long totalRecords;
        private long positiveCount;
        private long negativeCount;
        private long neutralCount;
        private double positivePercentage;
        private double negativePercentage;
        private double neutralPercentage;

        public long getTotalRecords() {
            return totalRecords;
        }

        public void setTotalRecords(long totalRecords) {
            this.totalRecords = totalRecords;
        }

        public long getPositiveCount() {
            return positiveCount;
        }

        public void setPositiveCount(long positiveCount) {
            this.positiveCount = positiveCount;
        }

        public long getNegativeCount() {
            return negativeCount;
        }

        public void setNegativeCount(long negativeCount) {
            this.negativeCount = negativeCount;
        }

        public long getNeutralCount() {
            return neutralCount;
        }

        public void setNeutralCount(long neutralCount) {
            this.neutralCount = neutralCount;
        }

        public double getPositivePercentage() {
            return positivePercentage;
        }

        public void setPositivePercentage(double positivePercentage) {
            this.positivePercentage = positivePercentage;
        }

        public double getNegativePercentage() {
            return negativePercentage;
        }

        public void setNegativePercentage(double negativePercentage) {
            this.negativePercentage = negativePercentage;
        }

        public double getNeutralPercentage() {
            return neutralPercentage;
        }

        public void setNeutralPercentage(double neutralPercentage) {
            this.neutralPercentage = neutralPercentage;
        }
    }

    private static class ErrorResponse {
        private String message;

        public ErrorResponse(String message) {
            this.message = message;
        }

        public String getMessage() {
            return message;
        }

        public void setMessage(String message) {
            this.message = message;
        }
    }
}

