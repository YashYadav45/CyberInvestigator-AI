package com.cyberinvestigator.service;

import org.springframework.core.io.Resource;
import org.springframework.web.multipart.MultipartFile;
import java.io.IOException;

public interface StorageService {
    String store(MultipartFile file, String destinationSubPath) throws IOException;
    Resource loadAsResource(String path) throws IOException;
    String calculateSha256(byte[] data);
    void delete(String path) throws IOException;
}
