package com.cyberinvestigator;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.ConfigurationPropertiesScan;

@SpringBootApplication
@ConfigurationPropertiesScan
public class CyberInvestigatorApplication {

    public static void main(String[] args) {
        SpringApplication.run(CyberInvestigatorApplication.class, args);
    }
}
