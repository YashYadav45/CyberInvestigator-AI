package com.cyberinvestigator.service;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.core.io.ByteArrayResource;
import org.springframework.core.io.Resource;
import org.springframework.stereotype.Service;
import org.springframework.web.multipart.MultipartFile;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.core.ResponseBytes;
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.*;

import java.io.IOException;
import java.net.URI;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;

@Service
@ConditionalOnProperty(name = "app.storage.type", havingValue = "r2")
public class CloudflareR2StorageService implements StorageService {

    private final String bucketName;
    private final S3Client s3Client;

    public CloudflareR2StorageService(
            @Value("${app.storage.r2.endpoint:}") String endpoint,
            @Value("${app.storage.r2.access-key-id:}") String accessKeyId,
            @Value("${app.storage.r2.secret-access-key:}") String secretAccessKey,
            @Value("${app.storage.r2.bucket-name:cyberinvestigator-evidence}") String bucketName) {
        this.bucketName = bucketName;
        
        AwsBasicCredentials credentials = AwsBasicCredentials.create(
                accessKeyId != null ? accessKeyId : "dummy",
                secretAccessKey != null ? secretAccessKey : "dummy"
        );

        this.s3Client = S3Client.builder()
                .endpointOverride(URI.create(endpoint != null && !endpoint.isEmpty() ? endpoint : "https://dummy.r2.cloudflarestorage.com"))
                .credentialsProvider(StaticCredentialsProvider.create(credentials))
                .region(Region.of("auto"))
                .build();
    }

    @Override
    public String store(MultipartFile file, String destinationSubPath) throws IOException {
        PutObjectRequest putRequest = PutObjectRequest.builder()
                .bucket(bucketName)
                .key(destinationSubPath)
                .contentType(file.getContentType())
                .build();

        s3Client.putObject(putRequest, RequestBody.fromBytes(file.getBytes()));
        return destinationSubPath;
    }

    @Override
    public Resource loadAsResource(String path) throws IOException {
        GetObjectRequest getRequest = GetObjectRequest.builder()
                .bucket(bucketName)
                .key(path)
                .build();

        ResponseBytes<GetObjectResponse> bytes = s3Client.getObjectAsBytes(getRequest);
        return new ByteArrayResource(bytes.asByteArray());
    }

    @Override
    public String calculateSha256(byte[] data) {
        try {
            MessageDigest digest = MessageDigest.getInstance("SHA-256");
            return HexFormat.of().formatHex(digest.digest(data));
        } catch (NoSuchAlgorithmException e) {
            throw new RuntimeException("SHA-256 not available", e);
        }
    }

    @Override
    public void delete(String path) throws IOException {
        DeleteObjectRequest deleteRequest = DeleteObjectRequest.builder()
                .bucket(bucketName)
                .key(path)
                .build();
        s3Client.deleteObject(deleteRequest);
    }
}
