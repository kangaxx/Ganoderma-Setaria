"""
Encryption utilities for secure communication.
Provides AES-256-GCM encryption and decryption.
"""

import os
import base64
from typing import Tuple, Optional
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.backends import default_backend

from ganoderma.utils.logger import get_logger


class EncryptionManager:
    """Manages encryption and decryption operations."""
    
    def __init__(self, key: bytes = None, password: str = None):
        """
        Initialize encryption manager.
        
        Args:
            key: 32-byte encryption key (for AES-256)
            password: Password to derive key from (if key not provided)
        """
        self.logger = get_logger()
        
        if key:
            if len(key) != 32:
                raise ValueError("Key must be 32 bytes for AES-256")
            self.key = key
            self.salt = None
        elif password:
            self.key, self.salt = self._derive_key(password)
        else:
            # Generate random key
            self.key = AESGCM.generate_key(bit_length=256)
            self.salt = None
        
        self.cipher = AESGCM(self.key)
        self.logger.info("Encryption manager initialized")
    
    def _derive_key(self, password: str, salt: bytes = None) -> Tuple[bytes, bytes]:
        """
        Derive encryption key from password.
        
        Args:
            password: Password string
            salt: Salt bytes (generated if None)
            
        Returns:
            Tuple of (derived_key, salt)
        """
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )
        
        key = kdf.derive(password.encode('utf-8'))
        return key, salt
    
    def encrypt(self, plaintext: bytes) -> Tuple[bytes, bytes]:
        """
        Encrypt data.
        
        Args:
            plaintext: Data to encrypt
            
        Returns:
            Tuple of (nonce, ciphertext)
        """
        try:
            nonce = os.urandom(12)  # 96-bit nonce for GCM
            ciphertext = self.cipher.encrypt(nonce, plaintext, None)
            return nonce, ciphertext
        except Exception as e:
            self.logger.error(f"Encryption failed: {e}")
            raise
    
    def decrypt(self, nonce: bytes, ciphertext: bytes) -> bytes:
        """
        Decrypt data.
        
        Args:
            nonce: Nonce used for encryption
            ciphertext: Encrypted data
            
        Returns:
            Decrypted plaintext
        """
        try:
            plaintext = self.cipher.decrypt(nonce, ciphertext, None)
            return plaintext
        except Exception as e:
            self.logger.error(f"Decryption failed: {e}")
            raise
    
    def encrypt_string(self, text: str) -> str:
        """
        Encrypt string and return base64-encoded result.
        
        Args:
            text: Text to encrypt
            
        Returns:
            Base64-encoded encrypted data (format: base64(nonce):base64(ciphertext))
        """
        plaintext = text.encode('utf-8')
        nonce, ciphertext = self.encrypt(plaintext)
        
        nonce_b64 = base64.b64encode(nonce).decode('utf-8')
        ciphertext_b64 = base64.b64encode(ciphertext).decode('utf-8')
        
        return f"{nonce_b64}:{ciphertext_b64}"
    
    def decrypt_string(self, encrypted_text: str) -> str:
        """
        Decrypt base64-encoded encrypted string.
        
        Args:
            encrypted_text: Base64-encoded encrypted data
            
        Returns:
            Decrypted text
        """
        try:
            nonce_b64, ciphertext_b64 = encrypted_text.split(':')
            nonce = base64.b64decode(nonce_b64)
            ciphertext = base64.b64decode(ciphertext_b64)
            
            plaintext = self.decrypt(nonce, ciphertext)
            return plaintext.decode('utf-8')
        except Exception as e:
            self.logger.error(f"Failed to decrypt string: {e}")
            raise
    
    def get_key_base64(self) -> str:
        """
        Get encryption key as base64 string.
        
        Returns:
            Base64-encoded key
        """
        return base64.b64encode(self.key).decode('utf-8')
    
    @staticmethod
    def from_key_base64(key_b64: str) -> 'EncryptionManager':
        """
        Create encryption manager from base64-encoded key.
        
        Args:
            key_b64: Base64-encoded key
            
        Returns:
            EncryptionManager instance
        """
        key = base64.b64decode(key_b64)
        return EncryptionManager(key=key)


def generate_key() -> bytes:
    """
    Generate random 256-bit encryption key.
    
    Returns:
        32-byte key
    """
    return AESGCM.generate_key(bit_length=256)


def generate_key_from_password(password: str, salt: bytes = None) -> Tuple[bytes, bytes]:
    """
    Generate key from password.
    
    Args:
        password: Password string
        salt: Optional salt (generated if None)
        
    Returns:
        Tuple of (derived_key, salt)
    """
    em = EncryptionManager(password=password)
    return em.key, em.salt
