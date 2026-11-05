package com.cyberinvestigator.service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.MediaType;
import org.springframework.http.client.SimpleClientHttpRequestFactory;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestClient;

import java.util.Map;

@Service
public class AnalysisProxyService {

    private final RestClient restClient;
    private final String baseUrl;

    public AnalysisProxyService(
            RestClient.Builder builder,
            @Value("${app.analysis-engine.base-url:http://localhost:8000/api/v1}") String baseUrl) {
        this.baseUrl = baseUrl;
        this.restClient = builder
                .requestFactory(new SimpleClientHttpRequestFactory())
                .baseUrl(baseUrl)
                .build();
    }

    public Map<String, Object> analyzeEmail(String rawContent, String investigationId, String evidenceId) {
        return restClient.post()
                .uri("/analyze/email")
                .contentType(MediaType.APPLICATION_JSON)
                .body(Map.of(
                        "raw_content", rawContent,
                        "investigation_id", investigationId != null ? investigationId : "",
                        "evidence_id", evidenceId != null ? evidenceId : ""
                ))
                .retrieve()
                .body(Map.class);
    }

    public Map<String, Object> analyzeUrl(String url, String investigationId, String evidenceId) {
        return restClient.post()
                .uri("/analyze/url")
                .contentType(MediaType.APPLICATION_JSON)
                .body(Map.of(
                        "url", url,
                        "investigation_id", investigationId != null ? investigationId : "",
                        "evidence_id", evidenceId != null ? evidenceId : ""
                ))
                .retrieve()
                .body(Map.class);
    }

    public Map<String, Object> analyzeLogs(String rawContent, String format, String investigationId, String evidenceId) {
        return restClient.post()
                .uri("/analyze/logs")
                .contentType(MediaType.APPLICATION_JSON)
                .body(Map.of(
                        "raw_content", rawContent,
                        "log_format", format != null ? format : "auto",
                        "investigation_id", investigationId != null ? investigationId : "",
                        "evidence_id", evidenceId != null ? evidenceId : ""
                ))
                .retrieve()
                .body(Map.class);
    }

    public Map<String, Object> correlate(Object requestBody) {
        return restClient.post()
                .uri("/correlate")
                .contentType(MediaType.APPLICATION_JSON)
                .body(requestBody)
                .retrieve()
                .body(Map.class);
    }

    public Map<String, Object> chatAssistant(Object requestBody) {
        return restClient.post()
                .uri("/assistant/chat")
                .contentType(MediaType.APPLICATION_JSON)
                .body(requestBody)
                .retrieve()
                .body(Map.class);
    }

    public Map<String, Object> generateReport(Object requestBody) {
        return restClient.post()
                .uri("/reports/generate")
                .contentType(MediaType.APPLICATION_JSON)
                .body(requestBody)
                .retrieve()
                .body(Map.class);
    }

    public String getBaseUrl() {
        return baseUrl;
    }
}
