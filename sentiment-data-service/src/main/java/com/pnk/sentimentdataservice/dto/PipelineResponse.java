package com.pnk.sentimentdataservice.dto;

import java.time.LocalDateTime;
import java.util.Map;

public class PipelineResponse {
    private String status;
    private String message;
    private Integer recordsProcessed;
    private Integer recordsSaved;
    private LocalDateTime startTime;
    private LocalDateTime endTime;
    private Map<String, Long> sentimentDistribution;

    public PipelineResponse() {
    }

    public String getStatus() {
        return status;
    }

    public void setStatus(String status) {
        this.status = status;
    }

    public String getMessage() {
        return message;
    }

    public void setMessage(String message) {
        this.message = message;
    }

    public Integer getRecordsProcessed() {
        return recordsProcessed;
    }

    public void setRecordsProcessed(Integer recordsProcessed) {
        this.recordsProcessed = recordsProcessed;
    }

    public Integer getRecordsSaved() {
        return recordsSaved;
    }

    public void setRecordsSaved(Integer recordsSaved) {
        this.recordsSaved = recordsSaved;
    }

    public LocalDateTime getStartTime() {
        return startTime;
    }

    public void setStartTime(LocalDateTime startTime) {
        this.startTime = startTime;
    }

    public LocalDateTime getEndTime() {
        return endTime;
    }

    public void setEndTime(LocalDateTime endTime) {
        this.endTime = endTime;
    }

    public Map<String, Long> getSentimentDistribution() {
        return sentimentDistribution;
    }

    public void setSentimentDistribution(Map<String, Long> sentimentDistribution) {
        this.sentimentDistribution = sentimentDistribution;
    }
}

