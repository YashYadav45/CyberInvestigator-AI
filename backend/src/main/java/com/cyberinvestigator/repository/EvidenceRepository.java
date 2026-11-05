package com.cyberinvestigator.repository;

import com.cyberinvestigator.model.Evidence;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface EvidenceRepository extends JpaRepository<Evidence, String> {
    List<Evidence> findByInvestigationIdOrderByUploadedAtDesc(String investigationId);
    List<Evidence> findAllByOrderByUploadedAtDesc();
    Optional<Evidence> findBySha256Hash(String sha256Hash);
    List<Evidence> findByFileTypeIgnoreCase(String fileType);
}
