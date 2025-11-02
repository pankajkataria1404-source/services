package com.pnk.sentimentdataservice.service;

import com.opencsv.CSVReader;
import com.pnk.sentimentdataservice.dto.PipelineRequest;
import com.pnk.sentimentdataservice.dto.PipelineResponse;
import com.pnk.sentimentdataservice.entity.EnergySentiment;
import com.pnk.sentimentdataservice.repository.EnergySentimentRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.domain.PageRequest;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.io.*;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;
import java.util.stream.Collectors;

@Service
public class KagglePipelineService {

    private static final Logger logger = LoggerFactory.getLogger(KagglePipelineService.class);

    @Autowired
    private EnergySentimentRepository repository;

    @Autowired
    private SentimentAnalysisService sentimentAnalysisService;

    @Value("${kaggle.data.directory:./data/kaggle}")
    private String kaggleDataDirectory;

    @Transactional
    public PipelineResponse runPipeline(PipelineRequest request) {
        PipelineResponse response = new PipelineResponse();
        response.setStartTime(LocalDateTime.now());
        response.setStatus("RUNNING");

        try {
            // Step 1: Download data from Kaggle
            logger.info("Starting Kaggle data pipeline for dataset: {}", request.getKaggleDataset());
            String csvFilePath = downloadKaggleData(request);

            // Step 2: Process and save data
            int recordsProcessed = processCsvFile(csvFilePath, request);

            // Step 3: Perform sentiment analysis if requested
            if (request.getPerformSentimentAnalysis() != null && request.getPerformSentimentAnalysis()) {
                performSentimentAnalysisOnRecentRecords(recordsProcessed);
            }

            // Step 4: Calculate statistics
            Map<String, Long> distribution = calculateSentimentDistribution();

            response.setStatus("COMPLETED");
            response.setMessage("Pipeline completed successfully");
            response.setRecordsProcessed(recordsProcessed);
            response.setRecordsSaved((int) repository.count());
            response.setSentimentDistribution(distribution);
            response.setEndTime(LocalDateTime.now());

            logger.info("Pipeline completed. Records processed: {}, Saved: {}", recordsProcessed, response.getRecordsSaved());

        } catch (Exception e) {
            logger.error("Pipeline failed", e);
            response.setStatus("FAILED");
            response.setMessage("Pipeline failed: " + e.getMessage());
            response.setEndTime(LocalDateTime.now());
        }

        return response;
    }

    private String downloadKaggleData(PipelineRequest request) throws Exception {
        // Create data directory if it doesn't exist
        Path dataDir = Paths.get(kaggleDataDirectory);
        Files.createDirectories(dataDir);

        // Write Kaggle credentials
        setupKaggleCredentials(request.getKaggleUsername(), request.getKaggleKey());

        // Run Python script to download data
        String pythonScript = "scripts/download_kaggle_data.py";
        String datasetName = request.getKaggleDataset();
        if (datasetName == null || datasetName.isEmpty()) {
            datasetName = "arunrajpurohit/crude-oil-price-sentiment-analysis";
        }

        String outputFile = kaggleDataDirectory + "/" + datasetName.replace("/", "_") + ".csv";

        ProcessBuilder processBuilder = new ProcessBuilder(
                "python3",
                pythonScript,
                "--dataset", datasetName,
                "--output", outputFile,
                "--limit", String.valueOf(request.getLimitRecords())
        );

        processBuilder.directory(new File("."));
        Process process = processBuilder.start();

        // Capture output
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(process.getInputStream()));
             BufferedReader errorReader = new BufferedReader(new InputStreamReader(process.getErrorStream()))) {

            String line;
            while ((line = reader.readLine()) != null) {
                logger.info("Kaggle download: {}", line);
            }

            StringBuilder errors = new StringBuilder();
            while ((line = errorReader.readLine()) != null) {
                errors.append(line).append("\n");
            }

            int exitCode = process.waitFor();
            if (exitCode != 0) {
                throw new RuntimeException("Kaggle download failed: " + errors.toString());
            }
        }

        return outputFile;
    }

    private void setupKaggleCredentials(String username, String key) throws IOException {
        if (username == null || key == null) {
            logger.warn("Kaggle credentials not provided, using environment variables or default config");
            return;
        }

        Path kaggleDir = Paths.get(System.getProperty("user.home"), ".kaggle");
        Files.createDirectories(kaggleDir);

        String kaggleJson = String.format(
                "{\"username\":\"%s\",\"key\":\"%s\"}",
                username, key
        );

        Files.write(kaggleDir.resolve("kaggle.json"), kaggleJson.getBytes());
    }

    private int processCsvFile(String csvFilePath, PipelineRequest request) throws Exception {
        logger.info("Processing CSV file: {}", csvFilePath);

        File csvFile = new File(csvFilePath);
        if (!csvFile.exists()) {
            throw new FileNotFoundException("CSV file not found: " + csvFilePath);
        }

        int recordsProcessed = 0;
        int recordsSaved = 0;
        int limit = request.getLimitRecords() != null ? request.getLimitRecords() : 1000;

        try (CSVReader reader = new CSVReader(new FileReader(csvFile))) {
            String[] headers = reader.readNext(); // Skip header row

            if (headers == null) {
                throw new RuntimeException("CSV file is empty or has no headers");
            }

            logger.info("CSV headers: {}", Arrays.toString(headers));

            // Find relevant columns (adjust based on actual dataset structure)
            int textColumnIndex = findColumnIndex(headers, "text", "Text", "content", "Content", "comment", "Comment");
            int dateColumnIndex = findColumnIndex(headers, "date", "Date", "timestamp", "Timestamp", "time", "Time");

            String[] line;
            while ((line = reader.readNext()) != null && recordsProcessed < limit) {
                try {
                    if (textColumnIndex >= 0 && textColumnIndex < line.length && line[textColumnIndex] != null && !line[textColumnIndex].trim().isEmpty()) {
                        EnergySentiment sentiment = new EnergySentiment();
                        sentiment.setText(line[textColumnIndex]);

                        if (dateColumnIndex >= 0 && dateColumnIndex < line.length) {
                            try {
                                sentiment.setDate(parseDate(line[dateColumnIndex]));
                            } catch (Exception e) {
                                logger.debug("Could not parse date: {}", line[dateColumnIndex]);
                            }
                        }

                        sentiment.setSource("Kaggle: Energy Crude Oil Sentiment");
                        repository.save(sentiment);
                        recordsSaved++;
                    }
                    recordsProcessed++;
                } catch (Exception e) {
                    logger.warn("Error processing record {}: {}", recordsProcessed, e.getMessage());
                }
            }
        }

        logger.info("Processed {} records, saved {} records", recordsProcessed, recordsSaved);
        return recordsSaved;
    }

    private int findColumnIndex(String[] headers, String... possibleNames) {
        for (int i = 0; i < headers.length; i++) {
            for (String name : possibleNames) {
                if (headers[i] != null && headers[i].equalsIgnoreCase(name)) {
                    return i;
                }
            }
        }
        return 0; // Default to first column
    }

    private LocalDateTime parseDate(String dateString) {
        if (dateString == null || dateString.trim().isEmpty()) {
            return LocalDateTime.now();
        }

        // Try multiple date formats
        DateTimeFormatter[] formatters = {
                DateTimeFormatter.ISO_LOCAL_DATE_TIME,
                DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss"),
                DateTimeFormatter.ofPattern("yyyy-MM-dd"),
                DateTimeFormatter.ofPattern("MM/dd/yyyy")
        };

        for (DateTimeFormatter formatter : formatters) {
            try {
                if (dateString.contains("T")) {
                    return LocalDateTime.parse(dateString, DateTimeFormatter.ISO_LOCAL_DATE_TIME);
                } else if (dateString.contains(" ")) {
                    return LocalDateTime.parse(dateString, DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss"));
                } else {
                    return LocalDate.parse(dateString, formatter).atStartOfDay();
                }
            } catch (Exception e) {
                // Try next format
            }
        }

        return LocalDateTime.now();
    }

    private void performSentimentAnalysisOnRecentRecords(int limit) {
        logger.info("Performing sentiment analysis on recent records");
        List<EnergySentiment> records = repository.findAll(PageRequest.of(0, limit)).getContent();

        for (EnergySentiment record : records) {
            if (record.getSentimentLabel() == null) {
                try {
                    String sentiment = sentimentAnalysisService.analyzeSentiment(record.getText());
                    Double score = sentimentAnalysisService.calculateSentimentScore(record.getText());

                    record.setSentimentLabel(sentiment);
                    record.setSentimentScore(score);
                    repository.save(record);
                } catch (Exception e) {
                    logger.warn("Error analyzing sentiment for record {}: {}", record.getId(), e.getMessage());
                }
            }
        }
    }

    private Map<String, Long> calculateSentimentDistribution() {
        Map<String, Long> distribution = new HashMap<>();
        List<String> labels = Arrays.asList("POSITIVE", "NEGATIVE", "NEUTRAL");

        for (String label : labels) {
            Long count = repository.countBySentimentLabel(label);
            distribution.put(label, count != null ? count : 0L);
        }

        return distribution;
    }

    public List<EnergySentiment> getRecentSentiments(int limit) {
        return repository.findAll(PageRequest.of(0, limit)).getContent();
    }
}

