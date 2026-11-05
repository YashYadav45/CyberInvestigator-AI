package com.cyberinvestigator.model;

import jakarta.persistence.*;
import java.time.Instant;

@Entity
@Table(name = "correlations")
public class Correlation {

    @Id
    @Column(length = 64)
    private String id;

    @Column(name = "investigation_id", length = 64, nullable = false)
    private String investigationId;

    @Column(name = "indicator_type", length = 64, nullable = false)
    private String indicatorType;

    @Column(name = "indicator_value", length = 255, nullable = false)
    private String indicatorValue;

    @Column(name = "matched_evidence_ids", columnDefinition = "TEXT")
    private String matchedEvidenceIds;

    @Column(name = "occurrences_count")
    private Integer occurrencesCount = 1;

    @Column(length = 32)
    private String severity = "MEDIUM";

    @Column(columnDefinition = "TEXT")
    private String explanation;

    @Column(name = "detected_at")
    private Instant detectedAt = Instant.now();

    public Correlation() {}

    public Correlation(String id, String investigationId, String indicatorType, String indicatorValue, String matchedEvidenceIds, Integer occurrencesCount, String severity, String explanation) {
        this.id = id;
        this.investigationId = investigationId;
        this.indicatorType = indicatorType;
        this.indicatorValue = indicatorValue;
        this.matchedEvidenceIds = matchedEvidenceIds;
        this.occurrencesCount = occurrencesCount;
        this.severity = severity;
        this.explanation = explanation;
        this.detectedAt = Instant.now();
    }

    public String getId() { return id; }
    public void setId(String id) { this.id = id; }

    public String getInvestigationId() { return investigationId; }
    public void setInvestigationId(String investigationId) { this.investigationId = investigationId; }

    public String getIndicatorType() { return indicatorType; }
    public void setIndicatorType(String indicatorType) { this.indicatorType = indicatorType; }

    public String getIndicatorValue() { return indicatorValue; }
    public void setIndicatorValue(String indicatorValue) { this.indicatorValue = indicatorValue; }

    public String getMatchedEvidenceIds() { return matchedEvidenceIds; }
    public void setMatchedEvidenceIds(String matchedEvidenceIds) { this.matchedEvidenceIds = matchedEvidenceIds; }

    public Integer getOccurrencesCount() { return occurrencesCount; }
    public void setOccurrencesCount(Integer occurrencesCount) { this.occurrencesCount = occurrencesCount; }

    public String getSeverity() { return severity; }
    public void setSeverity(String severity) { this.severity = severity; }

    public String getExplanation() { return explanation; }
    public void setExplanation(String explanation) { this.explanation = explanation; }

    public Instant getDetectedAt() { return detectedAt; }
    public void setDetectedAt(Instant detectedAt) { this.detectedAt = detectedAt; }
}
