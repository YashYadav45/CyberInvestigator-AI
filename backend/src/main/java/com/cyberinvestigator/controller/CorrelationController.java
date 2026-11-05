package com.cyberinvestigator.controller;

import com.cyberinvestigator.service.AnalysisProxyService;
import com.cyberinvestigator.service.InvestigationService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.Map;

@RestController
@RequestMapping("/api/correlations")
public class CorrelationController {

    private final AnalysisProxyService analysisProxyService;
    private final InvestigationService investigationService;

    public CorrelationController(AnalysisProxyService analysisProxyService, InvestigationService investigationService) {
        this.analysisProxyService = analysisProxyService;
        this.investigationService = investigationService;
    }

    @GetMapping
    public ResponseEntity<?> getCorrelations(@RequestParam String investigationId) {
        return ResponseEntity.ok(investigationService.getCorrelations(investigationId));
    }

    @PostMapping("/run")
    public ResponseEntity<?> runCorrelation(@RequestBody Map<String, Object> request) {
        return ResponseEntity.ok(analysisProxyService.correlate(request));
    }
}
