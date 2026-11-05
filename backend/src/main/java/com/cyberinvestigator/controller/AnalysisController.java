package com.cyberinvestigator.controller;

import com.cyberinvestigator.service.AnalysisProxyService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/analysis")
public class AnalysisController {

    private final AnalysisProxyService analysisProxyService;

    public AnalysisController(AnalysisProxyService analysisProxyService) {
        this.analysisProxyService = analysisProxyService;
    }

    @PostMapping("/email")
    public ResponseEntity<?> analyzeEmail(@RequestBody Map<String, String> request) {
        String rawContent = request.get("raw_content");
        String investigationId = request.get("investigation_id");
        String evidenceId = request.get("evidence_id");
        if (rawContent == null || rawContent.isBlank()) {
            return ResponseEntity.badRequest().body(Map.of("error", "raw_content is required"));
        }
        return ResponseEntity.ok(analysisProxyService.analyzeEmail(rawContent, investigationId, evidenceId));
    }

    @PostMapping("/url")
    public ResponseEntity<?> analyzeUrl(@RequestBody Map<String, String> request) {
        String url = request.get("url");
        String investigationId = request.get("investigation_id");
        String evidenceId = request.get("evidence_id");
        if (url == null || url.isBlank()) {
            return ResponseEntity.badRequest().body(Map.of("error", "url is required"));
        }
        return ResponseEntity.ok(analysisProxyService.analyzeUrl(url, investigationId, evidenceId));
    }

    @PostMapping("/logs")
    public ResponseEntity<?> analyzeLogs(@RequestBody Map<String, String> request) {
        String rawContent = request.get("raw_content");
        String format = request.getOrDefault("log_format", "auto");
        String investigationId = request.get("investigation_id");
        String evidenceId = request.get("evidence_id");
        if (rawContent == null || rawContent.isBlank()) {
            return ResponseEntity.badRequest().body(Map.of("error", "raw_content is required"));
        }
        return ResponseEntity.ok(analysisProxyService.analyzeLogs(rawContent, format, investigationId, evidenceId));
    }
}
