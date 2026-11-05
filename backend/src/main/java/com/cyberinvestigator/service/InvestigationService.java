package com.cyberinvestigator.service;

import com.cyberinvestigator.model.*;
import com.cyberinvestigator.repository.*;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.time.Instant;
import java.time.Year;
import java.util.*;

@Service
@Transactional
public class InvestigationService {

    private final InvestigationRepository investigationRepository;
    private final EvidenceRepository evidenceRepository;
    private final FindingRepository findingRepository;
    private final TimelineEventRepository timelineEventRepository;
    private final CorrelationRepository correlationRepository;
    private final AuditLogRepository auditLogRepository;
    private final StorageService storageService;

    public InvestigationService(
            InvestigationRepository investigationRepository,
            EvidenceRepository evidenceRepository,
            FindingRepository findingRepository,
            TimelineEventRepository timelineEventRepository,
            CorrelationRepository correlationRepository,
            AuditLogRepository auditLogRepository,
            StorageService storageService) {
        this.investigationRepository = investigationRepository;
        this.evidenceRepository = evidenceRepository;
        this.findingRepository = findingRepository;
        this.timelineEventRepository = timelineEventRepository;
        this.correlationRepository = correlationRepository;
        this.auditLogRepository = auditLogRepository;
        this.storageService = storageService;
    }

    public List<Investigation> getAllInvestigations() {
        return investigationRepository.findAllByOrderByCreatedAtDesc();
    }

    public Optional<Investigation> getInvestigationById(String id) {
        return investigationRepository.findById(id);
    }

    public Investigation createInvestigation(Investigation request) {
        String year = String.valueOf(Year.now().getValue());
        String randomSuffix = String.format("%04d", new Random().nextInt(10000));
        String id = request.getId() != null && !request.getId().isBlank() ? request.getId() : "CASE-" + year + "-" + randomSuffix;
        
        request.setId(id);
        request.setCreatedAt(Instant.now());
        request.setUpdatedAt(Instant.now());
        if (request.getStatus() == null || request.getStatus().isBlank()) {
            request.setStatus("Open");
        }
        if (request.getPriority() == null || request.getPriority().isBlank()) {
            request.setPriority("Medium");
        }
        if (request.getAssignedInvestigator() == null || request.getAssignedInvestigator().isBlank()) {
            request.setAssignedInvestigator("Specialist");
        }

        Investigation saved = investigationRepository.save(request);

        // Audit Log
        auditLogRepository.save(new AuditLog(
                "AUD-" + System.currentTimeMillis(),
                "INVESTIGATION_CREATED",
                "Investigation",
                saved.getId(),
                saved.getAssignedInvestigator(),
                "Investigation created: " + saved.getTitle()
        ));

        // Initial Timeline Event
        timelineEventRepository.save(new TimelineEvent(
                "EVT-" + System.currentTimeMillis(),
                saved.getId(),
                null,
                Instant.now().toString(),
                "Investigation Initiated",
                "Case created with priority " + saved.getPriority() + " by " + saved.getAssignedInvestigator(),
                "INFO",
                "SYSTEM"
        ));

        return saved;
    }

    public Optional<Investigation> updateInvestigation(String id, Investigation updates) {
        return investigationRepository.findById(id).map(existing -> {
            if (updates.getTitle() != null && !updates.getTitle().isBlank()) existing.setTitle(updates.getTitle());
            if (updates.getDescription() != null) existing.setDescription(updates.getDescription());
            if (updates.getCategory() != null) existing.setCategory(updates.getCategory());
            if (updates.getPriority() != null) existing.setPriority(updates.getPriority());
            if (updates.getStatus() != null) {
                String oldStatus = existing.getStatus();
                existing.setStatus(updates.getStatus());
                if (!oldStatus.equalsIgnoreCase(updates.getStatus())) {
                    timelineEventRepository.save(new TimelineEvent(
                            "EVT-" + System.currentTimeMillis(),
                            existing.getId(),
                            null,
                            Instant.now().toString(),
                            "Status Changed: " + updates.getStatus(),
                            "Case status transitioned from " + oldStatus + " to " + updates.getStatus(),
                            "INFO",
                            "INVESTIGATOR"
                    ));
                }
            }
            if (updates.getAssignedInvestigator() != null) existing.setAssignedInvestigator(updates.getAssignedInvestigator());
            existing.setUpdatedAt(Instant.now());

            auditLogRepository.save(new AuditLog(
                    "AUD-" + System.currentTimeMillis(),
                    "INVESTIGATION_UPDATED",
                    "Investigation",
                    existing.getId(),
                    existing.getAssignedInvestigator(),
                    "Investigation details updated"
            ));

            return investigationRepository.save(existing);
        });
    }

    public boolean deleteInvestigation(String id) {
        if (investigationRepository.existsById(id)) {
            investigationRepository.deleteById(id);
            auditLogRepository.save(new AuditLog(
                    "AUD-" + System.currentTimeMillis(),
                    "INVESTIGATION_DELETED",
                    "Investigation",
                    id,
                    "System",
                    "Investigation removed from workspace"
            ));
            return true;
        }
        return false;
    }

    // Evidence Management
    public Evidence storeEvidence(String investigationId, MultipartFile file, String uploadedBy) throws IOException {
        byte[] bytes = file.getBytes();
        String sha256 = storageService.calculateSha256(bytes);

        String originalFilename = file.getOriginalFilename() != null ? file.getOriginalFilename() : "evidence.bin";
        String ext = originalFilename.contains(".") ? originalFilename.substring(originalFilename.lastIndexOf(".") + 1).toLowerCase() : "bin";
        String fileType = switch (ext) {
            case "eml" -> "Email";
            case "csv", "json", "log", "txt" -> "Log";
            case "pdf", "docx" -> "Document";
            default -> "Other";
        };

        String evidenceId = "EVD-" + String.format("%04d", new Random().nextInt(10000)) + "-" + System.currentTimeMillis() % 1000;
        String relativeSubPath = investigationId + "/" + evidenceId + "_" + originalFilename;

        String storedPath = storageService.store(file, relativeSubPath);

        Evidence evidence = new Evidence(
                evidenceId,
                investigationId,
                originalFilename,
                fileType,
                file.getSize(),
                sha256,
                storedPath,
                uploadedBy != null ? uploadedBy : "Investigator"
        );

        Evidence saved = evidenceRepository.save(evidence);

        // Audit Log
        auditLogRepository.save(new AuditLog(
                "AUD-" + System.currentTimeMillis(),
                "EVIDENCE_STORED",
                "Evidence",
                saved.getId(),
                saved.getUploadedBy(),
                "Uploaded " + saved.getFileName() + " (" + saved.getFileSizeBytes() + " bytes) SHA-256: " + saved.getSha256Hash()
        ));

        // Timeline Event
        timelineEventRepository.save(new TimelineEvent(
                "EVT-" + System.currentTimeMillis(),
                investigationId,
                saved.getId(),
                Instant.now().toString(),
                "Evidence Vaulted: " + saved.getFileName(),
                saved.getFileType() + " artifact registered. SHA-256: " + saved.getSha256Hash().substring(0, 16) + "...",
                "INFO",
                "VAULT"
        ));

        return saved;
    }

    public List<Evidence> getEvidenceForInvestigation(String investigationId) {
        return evidenceRepository.findByInvestigationIdOrderByUploadedAtDesc(investigationId);
    }

    public List<Evidence> getAllEvidence() {
        return evidenceRepository.findAllByOrderByUploadedAtDesc();
    }

    public Optional<Evidence> getEvidenceById(String id) {
        return evidenceRepository.findById(id);
    }

    // Timeline Events
    public List<TimelineEvent> getTimelineEvents(String investigationId) {
        return timelineEventRepository.findByInvestigationIdOrderByCreatedAtAsc(investigationId);
    }

    public TimelineEvent addTimelineEvent(TimelineEvent event) {
        if (event.getId() == null || event.getId().isBlank()) {
            event.setId("EVT-" + System.currentTimeMillis());
        }
        if (event.getCreatedAt() == null) {
            event.setCreatedAt(Instant.now());
        }
        return timelineEventRepository.save(event);
    }

    // Correlations
    public List<Correlation> getCorrelations(String investigationId) {
        return correlationRepository.findByInvestigationIdOrderByDetectedAtDesc(investigationId);
    }

    public Correlation saveCorrelation(Correlation correlation) {
        if (correlation.getId() == null || correlation.getId().isBlank()) {
            correlation.setId("COR-" + System.currentTimeMillis());
        }
        return correlationRepository.save(correlation);
    }

    // Audit logs
    public List<AuditLog> getRecentAuditLogs() {
        return auditLogRepository.findTop50ByOrderByTimestampDesc();
    }
}
