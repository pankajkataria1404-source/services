package com.pnk.sentimentdataservice.repository;

import com.pnk.sentimentdataservice.entity.EnergySentiment;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.stereotype.Repository;

import java.time.LocalDateTime;
import java.util.List;

@Repository
public interface EnergySentimentRepository extends JpaRepository<EnergySentiment, Long> {

    Page<EnergySentiment> findBySentimentLabel(String sentimentLabel, Pageable pageable);

    List<EnergySentiment> findByDateBetween(LocalDateTime startDate, LocalDateTime endDate);

    @Query("SELECT e FROM EnergySentiment e WHERE e.sentimentScore IS NOT NULL ORDER BY e.sentimentScore DESC")
    List<EnergySentiment> findTopBySentimentScore(Pageable pageable);

    @Query("SELECT COUNT(e) FROM EnergySentiment e WHERE e.sentimentLabel = ?1")
    Long countBySentimentLabel(String sentimentLabel);
}

