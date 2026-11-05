package com.cyberinvestigator.controller;

import com.cyberinvestigator.model.TimelineEvent;
import com.cyberinvestigator.service.InvestigationService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/timeline")
public class TimelineController {

    private final InvestigationService investigationService;

    public TimelineController(InvestigationService investigationService) {
        this.investigationService = investigationService;
    }

    @GetMapping
    public ResponseEntity<List<TimelineEvent>> getEvents(@RequestParam(required = false) String investigationId) {
        if (investigationId != null && !investigationId.isBlank()) {
            return ResponseEntity.ok(investigationService.getTimelineEvents(investigationId));
        }
        return ResponseEntity.ok(List.of());
    }

    @PostMapping
    public ResponseEntity<TimelineEvent> addEvent(@RequestBody TimelineEvent event) {
        TimelineEvent created = investigationService.addTimelineEvent(event);
        return ResponseEntity.status(HttpStatus.CREATED).body(created);
    }
}
