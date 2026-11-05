package com.cyberinvestigator.repository;

import com.cyberinvestigator.model.Correlation;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface CorrelationRepository extends JpaRepository<Correlation, String> {
    List<Correlation> findByInvestigationIdOrderByDetectedAtDesc(String investigationId);
    List<Correlation> findByIndicatorTypeIgnoreCase(String indicatorType);
    List<Correlation> findByIndicatorValueIgnoreCase(String indicatorValue);
}
