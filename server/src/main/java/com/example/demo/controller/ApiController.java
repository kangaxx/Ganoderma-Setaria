package com.example.demo.controller;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import javax.crypto.Cipher;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;
import java.util.Base64;
import java.util.Map;

@RestController
@RequestMapping("/api")
public class ApiController {

    @Value("${app.sharedKeyBase64}")
    private String sharedKeyBase64;

    private byte[] keyBytes() {
        return Base64.getDecoder().decode(sharedKeyBase64);
    }

    @PostMapping("/auth")
    public ResponseEntity<?> auth(@RequestBody Map<String, String> payload) {
        String plain = tryDecrypt(payload);
        String resp = "{\"status\":\"ok\",\"user\":\"demo\"}";
        String enc = tryEncrypt(resp);
        return ResponseEntity.ok(Map.of("payload", enc));
    }

    @PostMapping("/tasks")
    public ResponseEntity<?> tasks(@RequestBody Map<String, String> payload) {
        String plain = tryDecrypt(payload);
        String resp = "{\"tasks\":[{\"id\":1,\"name\":\"sample\"}]}";
        String enc = tryEncrypt(resp);
        return ResponseEntity.ok(Map.of("payload", enc));
    }

    @PostMapping("/uploadLog")
    public ResponseEntity<?> uploadLog(@RequestBody Map<String, String> payload) {
        String plain = tryDecrypt(payload);
        System.out.println("Received log (decrypted): " + plain);
        String resp = "{\"status\":\"received\"}";
        String enc = tryEncrypt(resp);
        return ResponseEntity.ok(Map.of("payload", enc));
    }

    private String tryDecrypt(Map<String, String> payload) {
        try {
            String nonceB64 = payload.get("nonce");
            String cipherB64 = payload.get("ciphertext");
            if (nonceB64 == null || cipherB64 == null) return "";
            byte[] nonce = Base64.getDecoder().decode(nonceB64);
            byte[] ciphertext = Base64.getDecoder().decode(cipherB64);
            Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
            SecretKeySpec key = new SecretKeySpec(keyBytes(), "AES");
            GCMParameterSpec spec = new GCMParameterSpec(128, nonce);
            cipher.init(Cipher.DECRYPT_MODE, key, spec);
            byte[] plain = cipher.doFinal(ciphertext);
            return new String(plain);
        } catch (Exception e) {
            e.printStackTrace();
            return "";
        }
    }

    private String tryEncrypt(String plainText) {
        try {
            javax.crypto.Cipher cipher = javax.crypto.Cipher.getInstance("AES/GCM/NoPadding");
            byte[] keyBytes = keyBytes();
            SecretKeySpec key = new SecretKeySpec(keyBytes, "AES");
            // For demo use a static nonce (NOT secure for production). In production use secure random per message.
            byte[] nonce = new byte[12];
            java.util.Arrays.fill(nonce, (byte)1);
            GCMParameterSpec spec = new GCMParameterSpec(128, nonce);
            cipher.init(javax.crypto.Cipher.ENCRYPT_MODE, key, spec);
            byte[] cipherBytes = cipher.doFinal(plainText.getBytes());
            return Base64.getEncoder().encodeToString(cipherBytes);
        } catch (Exception e) {
            e.printStackTrace();
            return "";
        }
    }
}
