package com.cyberinvestigator.service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.core.io.Resource;
import org.springframework.core.io.UrlResource;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;

import java.io.IOException;
import java.io.InputStream;
import java.nio.file.*;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;

@Service
@ConditionalOnProperty(name = "app.storage.type", havingValue = "local", matchIfMissing = true)
public class LocalStorageService implements StorageService {

    private final Path rootLocation;

    public LocalStorageService(@Value("${app.storage.local.base-dir:./storage/evidence}") String baseDir) {
        this.rootLocation = Paths.get(baseDir).toAbsolutePath().normalize();
        try {
            Files.createDirectories(this.rootLocation);
        } catch (IOException e) {
            throw new RuntimeException("Could not initialize local evidence storage folder", e);
        }
    }

    @Override
    public String store(MultipartFile file, String destinationSubPath) throws IOException {
        if (file.isEmpty()) {
            throw new IllegalArgumentException("Cannot store empty file.");
        }
        Path destination = this.rootLocation.resolve(destinationSubPath).normalize();
        if (!destination.startsWith(this.rootLocation)) {
            throw new SecurityException("Cannot store file outside current storage directory.");
        }
        Files.createDirectories(destination.getParent());
        try (InputStream inputStream = file.getInputStream()) {
            Files.copy(inputStream, destination, StandardCopyOption.REPLACE_EXISTING);
        }
        return this.rootLocation.relativize(destination).toString().replace('\\', '/');
    }

    @Override
    public Resource loadAsResource(String relativePath) throws IOException {
        Path file = this.rootLocation.resolve(relativePath).normalize();
        if (!file.startsWith(this.rootLocation) || !Files.exists(file)) {
            throw new NoSuchFileException("Evidence file not found: " + relativePath);
        }
        Resource resource = new UrlResource(file.toUri());
        if (resource.exists() && resource.isReadable()) {
            return resource;
        } else {
            throw new IOException("Could not read evidence file: " + relativePath);
        }
    }

    @Override
    public String calculateSha256(byte[] data) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            byte[] hash = digest.digest(data);
            return HexFormat.of().formatHex(hash);
        } catch (NoSuchAlgorithmException e) {
            throw new RuntimeException("SHA-256 algorithm not available", e);
        }
    }

    @Override
    public void delete(String relativePath) throws IOException {
        Path file = this.rootLocation.resolve(relativePath).normalize();
        if (file.startsWith(this.rootLocation) && Files.exists(file)) {
            Files.delete(file);
        }
    }
}
