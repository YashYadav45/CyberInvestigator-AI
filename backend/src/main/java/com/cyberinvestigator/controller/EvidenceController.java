package com.cyberinvestigator.controller;

import com.cyberinvestigator.model.Evidence;
import com.cyberinvestigator.service.InvestigationService;
import com.cyberinvestigator.service.StorageService;
import org.springframework.core.io.Resource;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/api/evidence")
public class EvidenceController {

    private final InvestigationService investigationService;
    private final StorageService storageService;

    public EvidenceController(InvestigationService investigationService, StorageService storageService) {
        this.investigationService = investigationService;
        this.storageService = storageService;
    }

    @GetMapping
    public ResponseEntity<List<Evidence>> getEvidence(@RequestParam(required = false) String investigationId) {
        if (investigationId != null && !investigationId.isBlank()) {
            return ResponseEntity.ok(investigationService.getEvidenceForInvestigation(investigationId));
        }
        return ResponseEntity.ok(investigationService.getAllEvidence());
    }

    @GetMapping("/{id}")
    public ResponseEntity<Evidence> getById(@PathVariable String id) {
        return investigationService.getEvidenceById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @PostMapping("/upload")
    public ResponseEntity<?> uploadEvidence(
            @RequestParam("file") MultipartFile file,
            @RequestParam("investigationId") String investigationId,
            @RequestParam(value = "uploadedBy", defaultValue = "Investigator") String uploadedBy) {
        try {
            Evidence evidence = investigationService.storeEvidence(investigationId, file, uploadedBy);
            return ResponseEntity.status(HttpStatus.CREATED).body(evidence);
        } catch (IllegalArgumentException e) {
            return ResponseEntity.badRequest().body(Map.of("error", e.getMessage()));
        } catch (IOException e) {
            return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                    .body(Map.of("error", "Failed to store evidence: " + e.getMessage()));
        }
    }

    @GetMapping("/{id}/download")
    public ResponseEntity<Resource> downloadEvidence(@PathVariable String id) {
        return investigationService.getEvidenceById(id).map(evidence -> {
            try {
                Resource resource = storageService.loadAsResource(evidence.getStoragePath());
                return ResponseEntity.ok()
                        .contentType(MediaType.APPLICATION_OCTET_STREAM)
                        .header(HttpHeaders.CONTENT_DISPOSITION, "attachment; filename=\"" + evidence.getFileName() + "\"")
                        .body(resource);
            } catch (IOException e) {
                return ResponseEntity.status(HttpStatus.NOT_FOUND).<Resource>build();
            }
        }).orElse(ResponseEntity.notFound().build());
    }

    @GetMapping("/{id}/verify")
    public ResponseEntity<?> verifyEvidenceIntegrity(@PathVariable String id) {
        return investigationService.getEvidenceById(id).map(evidence -> {
            try {
                Resource resource = storageService.loadAsResource(evidence.getStoragePath());
                byte[] bytes = resource.getContentAsByteArray();
                String computed = storageService.calculateSha256(bytes);
                boolean matches = computed.equalsIgnoreCase(evidence.getSha256Hash());
                return ResponseEntity.ok(Map.of(
                        "id", evidence.getId(),
                        "fileName", evidence.getFileName(),
                        "expectedHash", evidence.getSha256Hash(),
                        "calculatedHash", computed,
                        "verified", matches,
                        "status", matches ? "INTEGRITY_VERIFIED" : "HASH_MISMATCH_TAMPERING_DETECTED"
                ));
            } catch (IOException e) {
                return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR)
                        .body(Map.of("error", "Could not read file bytes for verification: " + e.getMessage()));
            }
        }).orElse(ResponseEntity.notFound().build());
    }
}
