package com.cyberinvestigator.model;

import jakarta.persistence.*;
import java.time.Instant;

@Entity
@Table(name = "findings")
public class Finding {

    @Id
    @Column(length = 64)
    private String id;

    @Column(name = "investigation_id", length = 64, nullable = false)
    private String investigationId;

    @Column(name = "evidence_id", length = 64)
    private String evidenceId;

    @Column(nullable = false)
    private String title;

    @Column(columnDefinition = "TEXT")
    private String description;

    @Column(length = 32, nullable = false)
    private String severity = "MEDIUM";

    @Column(length = 64)
    private String category = "General";

    @Column(length = 255)
    private String indicator;

    @Column(length = 32)
    private String confidence = "HIGH";

    @Column(name = "detected_at")
    private Instant detectedAt = Instant.now();

    public Finding() {}

    public Finding(String id, String investigationId, String evidenceId, String title, String description, String severity, String category, String indicator) {
        this.id = id;
        this.investigationId = investigationId;
        this.evidenceId = evidenceId;
        this.title = title;
        this.description = description;
        this.severity = severity;
        this.category = category;
        this.indicator = indicator;
        this.detectedAt = Instant.now();
    }

    public String getId() { return id; }
    public void setId(String id) { this.id = id; }

    public String getInvestigationId() { return investigationId; }
    public void setInvestigationId(String investigationId) { this.investigationId = investigationId; }

    public String getEvidenceId() { return evidenceId; }
    public void setEvidenceId(String evidenceId) { this.evidenceId = evidenceId; }

    public String getTitle() { return title; }
    public void setTitle(String title) { this.title = title; }

    public String getDescription() { return description; }
    public void setDescription(String description) { this.description = description; }

    public String getSeverity() { return severity; }
    public void setSeverity(String severity) { this.severity = severity; }

    public String getCategory() { return category; }
    public void setCategory(String category) { this.category = category; }

    public String getIndicator() { return indicator; }
    public void setIndicator(String indicator) { this.indicator = indicator; }

    public String getConfidence() { return confidence; }
    public void setConfidence(String confidence) { this.confidence = confidence; }

    public Instant getDetectedAt() { return detectedAt; }
    public void setDetectedAt(Instant detectedAt) { this.detectedAt = detectedAt; }
}
