package com.cyberinvestigator.repository;

import com.cyberinvestigator.model.Investigation;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;

@Repository
public interface InvestigationRepository extends JpaRepository<Investigation, String> {
    List<Investigation> findAllByOrderByCreatedAtDesc();
    List<Investigation> findByStatusIgnoreCase(String status);
    List<Investigation> findByPriorityIgnoreCase(String priority);
    List<Investigation> findByTitleContainingIgnoreCaseOrDescriptionContainingIgnoreCase(String title, String description);
}
