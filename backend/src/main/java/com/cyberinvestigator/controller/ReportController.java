package com.cyberinvestigator.controller;

import com.cyberinvestigator.model.Evidence;
import com.cyberinvestigator.model.Investigation;
import com.cyberinvestigator.model.TimelineEvent;
import com.cyberinvestigator.service.AnalysisProxyService;
import com.cyberinvestigator.service.InvestigationService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.*;

@RestController
@RequestMapping("/api/reports")
public class ReportController {

    private final AnalysisProxyService analysisProxyService;
    private final InvestigationService investigationService;

    public ReportController(AnalysisProxyService analysisProxyService, InvestigationService investigationService) {
        this.analysisProxyService = analysisProxyService;
        this.investigationService = investigationService;
    }

    @PostMapping("/generate")
    public ResponseEntity<?> generateReport(@RequestBody Map<String, Object> request) {
        String investigationId = (String) request.get("investigation_id");
        Map<String, Object> payload = new HashMap<>(request);

        if (investigationId != null && !investigationId.isBlank()) {
            Optional<Investigation> inv = investigationService.getInvestigationById(investigationId);
            inv.ifPresent(i -> {
                payload.putIfAbsent("title", i.getTitle());
                payload.putIfAbsent("description", i.getDescription());
                payload.putIfAbsent("priority", i.getPriority());
                payload.putIfAbsent("status", i.getStatus());
                payload.putIfAbsent("assigned_to", i.getAssignedInvestigator());
            });

            if (!payload.containsKey("evidence_items")) {
                List<Evidence> evidence = investigationService.getEvidenceForInvestigation(investigationId);
                List<Map<String, String>> evList = new ArrayList<>();
                for (Evidence e : evidence) {
                    evList.add(Map.of(
                            "id", e.getId(),
                            "name", e.getFileName(),
                            "type", e.getFileType(),
                            "hash", e.getSha256Hash()
                    ));
                }
                payload.put("evidence_items", evList);
            }

            if (!payload.containsKey("timeline")) {
                List<TimelineEvent> timeline = investigationService.getTimelineEvents(investigationId);
                List<Map<String, String>> tmList = new ArrayList<>();
                for (TimelineEvent t : timeline) {
                    tmList.add(Map.of(
                            "time", t.getEventTimestamp(),
                            "title", t.getTitle(),
                            "desc", t.getDescription() != null ? t.getDescription() : ""
                    ));
                }
                payload.put("timeline", tmList);
            }
        }

        try {
            Map<String, Object> response = analysisProxyService.generateReport(payload);
            return ResponseEntity.ok(response);
        } catch (Exception ex) {
            return ResponseEntity.status(500).body(Map.of("error", "Failed to generate report via analysis engine: " + ex.getMessage()));
        }
    }
}
