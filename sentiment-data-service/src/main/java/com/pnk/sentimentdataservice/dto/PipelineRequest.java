package com.pnk.sentimentdataservice.dto;

public class PipelineRequest {
    private String kaggleDataset;
    private String kaggleUsername;
    private String kaggleKey;
    private Integer limitRecords;
    private Boolean performSentimentAnalysis;

    public PipelineRequest() {
        this.limitRecords = 1000; // Default limit
        this.performSentimentAnalysis = true; // Default to true
    }

    public String getKaggleDataset() {
        return kaggleDataset;
    }

    public void setKaggleDataset(String kaggleDataset) {
        this.kaggleDataset = kaggleDataset;
    }

    public String getKaggleUsername() {
        return kaggleUsername;
    }

    public void setKaggleUsername(String kaggleUsername) {
        this.kaggleUsername = kaggleUsername;
    }

    public String getKaggleKey() {
        return kaggleKey;
    }

    public void setKaggleKey(String kaggleKey) {
        this.kaggleKey = kaggleKey;
    }

    public Integer getLimitRecords() {
        return limitRecords;
    }

    public void setLimitRecords(Integer limitRecords) {
        this.limitRecords = limitRecords;
    }

    public Boolean getPerformSentimentAnalysis() {
        return performSentimentAnalysis;
    }

    public void setPerformSentimentAnalysis(Boolean performSentimentAnalysis) {
        this.performSentimentAnalysis = performSentimentAnalysis;
    }
}

