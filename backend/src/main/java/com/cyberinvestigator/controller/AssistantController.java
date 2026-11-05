package com.cyberinvestigator.controller;

import com.cyberinvestigator.model.Evidence;
import com.cyberinvestigator.model.Investigation;
import com.cyberinvestigator.service.AnalysisProxyService;
import com.cyberinvestigator.service.InvestigationService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.*;

@RestController
@RequestMapping("/api/assistant")
public class AssistantController {

    private final AnalysisProxyService analysisProxyService;
    private final InvestigationService investigationService;

    public AssistantController(AnalysisProxyService analysisProxyService, InvestigationService investigationService) {
        this.analysisProxyService = analysisProxyService;
        this.investigationService = investigationService;
    }

    @PostMapping("/chat")
    public ResponseEntity<?> chatWithAssistant(@RequestBody Map<String, Object> request) {
        String caseId = (String) request.get("caseId");
        String message = (String) request.get("message");

        if (message == null || message.isBlank()) {
            return ResponseEntity.badRequest().body(Map.of("error", "message is required"));
        }

        Map<String, Object> payload = new HashMap<>(request);

        // Enrich with database context if caseId is provided
        if (caseId != null && !caseId.isBlank()) {
            Optional<Investigation> invOpt = investigationService.getInvestigationById(caseId);
            List<Evidence> evidenceList = investigationService.getEvidenceForInvestigation(caseId);

            Map<String, Object> ctx = new HashMap<>();
            ctx.put("id", caseId);
            ctx.put("title", invOpt.map(Investigation::getTitle).orElse("Case " + caseId));
            ctx.put("description", invOpt.map(Investigation::getDescription).orElse(""));
            ctx.put("priority", invOpt.map(Investigation::getPriority).orElse("Medium"));
            ctx.put("status", invOpt.map(Investigation::getStatus).orElse("Open"));

            List<Map<String, String>> evSummaries = new ArrayList<>();
            for (Evidence e : evidenceList) {
                evSummaries.add(Map.of(
                        "id", e.getId(),
                        "name", e.getFileName(),
                        "type", e.getFileType(),
                        "sha256", e.getSha256Hash()
                ));
            }
            ctx.put("evidence_list", evSummaries);
            payload.put("investigation_context", ctx);
            payload.put("investigation_id", caseId);
        }

        try {
            Map<String, Object> response = analysisProxyService.chatAssistant(payload);
            return ResponseEntity.ok(response);
        } catch (Exception ex) {
            // Fallback response if analysis engine is offline
            return ResponseEntity.ok(Map.of(
                    "reply", "### CyberInvestigator AI Assistant\n" +
                            "Received question: \"" + message + "\"\n\n" +
                            "**Status:** Analysis engine proxy responded with: " + ex.getMessage() + ".\n" +
                            "Please ensure the FastAPI analysis engine is running on port 8000.",
                    "cited_evidence_ids", List.of(),
                    "suggested_actions", List.of("Verify FastAPI service is online at port 8000")
            ));
        }
    }
}
