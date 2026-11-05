package com.cyberinvestigator.model;

import jakarta.persistence.*;
import java.time.Instant;

@Entity
@Table(name = "timeline_events")
public class TimelineEvent {

    @Id
    @Column(length = 64)
    private String id;

    @Column(name = "investigation_id", length = 64, nullable = false)
    private String investigationId;

    @Column(name = "evidence_id", length = 64)
    private String evidenceId;

    @Column(name = "event_timestamp", length = 64, nullable = false)
    private String eventTimestamp;

    @Column(nullable = false)
    private String title;

    @Column(columnDefinition = "TEXT")
    private String description;

    @Column(length = 32)
    private String severity = "INFO";

    @Column(length = 64)
    private String source = "FORENSIC_LOG";

    @Column(name = "created_at")
    private Instant createdAt = Instant.now();

    public TimelineEvent() {}

    public TimelineEvent(String id, String investigationId, String evidenceId, String eventTimestamp, String title, String description, String severity, String source) {
        this.id = id;
        this.investigationId = investigationId;
        this.evidenceId = evidenceId;
        this.eventTimestamp = eventTimestamp;
        this.title = title;
        this.description = description;
        this.severity = severity;
        this.source = source;
        this.createdAt = Instant.now();
    }

    public String getId() { return id; }
    public void setId(String id) { this.id = id; }

    public String getInvestigationId() { return investigationId; }
    public void setInvestigationId(String investigationId) { this.investigationId = investigationId; }

    public String getEvidenceId() { return evidenceId; }
    public void setEvidenceId(String evidenceId) { this.evidenceId = evidenceId; }

    public String getEventTimestamp() { return eventTimestamp; }
    public void setEventTimestamp(String eventTimestamp) { this.eventTimestamp = eventTimestamp; }

    public String getTitle() { return title; }
    public void setTitle(String title) { this.title = title; }

    public String getDescription() { return description; }
    public void setDescription(String description) { this.description = description; }

    public String getSeverity() { return severity; }
    public void setSeverity(String severity) { this.severity = severity; }

    public String getSource() { return source; }
    public void setSource(String source) { this.source = source; }

    public Instant getCreatedAt() { return createdAt; }
    public void setCreatedAt(Instant createdAt) { this.createdAt = createdAt; }
}
