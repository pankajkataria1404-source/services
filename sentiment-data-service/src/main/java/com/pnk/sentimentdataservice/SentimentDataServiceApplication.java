package com.pnk.sentimentdataservice;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.scheduling.annotation.EnableScheduling;

@SpringBootApplication
@EnableScheduling
public class SentimentDataServiceApplication {

	public static void main(String[] args) {
		SpringApplication.run(SentimentDataServiceApplication.class, args);
	}

}

