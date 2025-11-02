package com.pnk.sentimentdataservice.scheduler;

import com.pnk.sentimentdataservice.dto.PipelineRequest;
import com.pnk.sentimentdataservice.service.KagglePipelineService;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
public class PipelineScheduler {

    private static final Logger logger = LoggerFactory.getLogger(PipelineScheduler.class);

    @Autowired
    private KagglePipelineService pipelineService;

    @Value("${pipeline.scheduled.enabled:true}")
    private boolean scheduledEnabled;

    @Value("${pipeline.scheduled.dataset:yassinehamdaoui1/sentiment-analysis-in-energy-crude-oil}")
    private String defaultDataset;

    @Value("${pipeline.scheduled.limit:1000}")
    private Integer defaultLimit;

    /**
     * Run pipeline every 30 minutes
     * Cron format: second minute hour day month weekday
     * 0 0/30 * * * * = every 30 minutes
     */
    @Scheduled(cron = "${pipeline.scheduled.cron:0 0/30 * * * *}")
    public void runScheduledPipeline() {
        if (!scheduledEnabled) {
            logger.debug("Scheduled pipeline execution is disabled");
            return;
        }

        logger.info("Starting scheduled pipeline execution...");

        try {
            PipelineRequest request = new PipelineRequest();
            request.setKaggleDataset(defaultDataset);
            request.setLimitRecords(defaultLimit);
            request.setPerformSentimentAnalysis(true);

            pipelineService.runPipeline(request);
            logger.info("Scheduled pipeline execution completed successfully");

        } catch (Exception e) {
            logger.error("Scheduled pipeline execution failed", e);
        }
    }
}

