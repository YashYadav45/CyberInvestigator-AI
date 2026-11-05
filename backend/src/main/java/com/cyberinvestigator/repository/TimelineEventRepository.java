package com.cyberinvestigator.repository;

import com.cyberinvestigator.model.TimelineEvent;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface TimelineEventRepository extends JpaRepository<TimelineEvent, String> {
    List<TimelineEvent> findByInvestigationIdOrderByCreatedAtAsc(String investigationId);
    List<TimelineEvent> findByInvestigationIdAndSeverityIgnoreCase(String investigationId, String severity);
}
