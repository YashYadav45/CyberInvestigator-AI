package com.cyberinvestigator;

import com.cyberinvestigator.model.Investigation;
import com.cyberinvestigator.repository.InvestigationRepository;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;

import static org.assertj.core.api.Assertions.assertThat;

@SpringBootTest
class CyberInvestigatorApplicationTests {

    @Autowired
    private InvestigationRepository investigationRepository;

    @Test
    void contextLoads() {
        assertThat(investigationRepository).isNotNull();
    }

    @Test
    void testCreateAndFindInvestigation() {
        Investigation inv = new Investigation(
                "TEST-CASE-001",
                "Unit Test Case",
                "Testing backend persistence",
                "Phishing",
                "High",
                "Open",
                "Unit Tester"
        );
        investigationRepository.save(inv);

        assertThat(investigationRepository.findById("TEST-CASE-001")).isPresent();
        investigationRepository.deleteById("TEST-CASE-001");
    }
}
