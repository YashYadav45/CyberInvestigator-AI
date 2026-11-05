package com.cyberinvestigator.repository;

import com.cyberinvestigator.model.Finding;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface FindingRepository extends JpaRepository<Finding, String> {
    List<Finding> findByInvestigationIdOrderByDetectedAtDesc(String investigationId);
    List<Finding> findByEvidenceId(String evidenceId);
    List<Finding> findBySeverityIgnoreCase(String severity);
}
