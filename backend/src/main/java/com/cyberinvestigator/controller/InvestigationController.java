package com.cyberinvestigator.controller;

import com.cyberinvestigator.model.Investigation;
import com.cyberinvestigator.service.InvestigationService;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

@RestController
@RequestMapping("/api/investigations")
public class InvestigationController {

    private final InvestigationService investigationService;

    public InvestigationController(InvestigationService investigationService) {
        this.investigationService = investigationService;
    }

    @GetMapping
    public ResponseEntity<List<Investigation>> getAll() {
        return ResponseEntity.ok(investigationService.getAllInvestigations());
    }

    @GetMapping("/{id}")
    public ResponseEntity<Investigation> getById(@PathVariable String id) {
        return investigationService.getInvestigationById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @PostMapping
    public ResponseEntity<Investigation> create(@RequestBody Investigation request) {
        Investigation created = investigationService.createInvestigation(request);
        return ResponseEntity.status(HttpStatus.CREATED).body(created);
    }

    @PutMapping("/{id}")
    public ResponseEntity<Investigation> update(@PathVariable String id, @RequestBody Investigation updates) {
        return investigationService.updateInvestigation(id, updates)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable String id) {
        if (investigationService.deleteInvestigation(id)) {
            return ResponseEntity.noContent().build();
        }
        return ResponseEntity.notFound().build();
    }
}
