"""
Encrypted communication module for secure server communication.
Handles authentication, task downloads, and log uploads with encryption.
"""
import os
import json
import time
import requests
from typing import Optional, Dict, Any, List
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.backends import default_backend
from config import config
from logger import logger


class CryptoComm:
    """Encrypted communication handler."""
    
    def __init__(self):
        """Initialize crypto communication."""
        self.server_url = config.get('server.url', 'https://example.com/api')
        self.timeout = config.get('server.timeout', 30)
        self.verify_ssl = config.get('server.verify_ssl', True)
        self.cipher = self._init_cipher()
        self.auth_token = None
        self.session = requests.Session()
    
    def _init_cipher(self) -> Fernet:
        """
        Initialize encryption cipher.
        
        Returns:
            Fernet cipher instance
        """
        key_file = config.get('encryption.key_file', 'encryption.key')
        
        if os.path.exists(key_file):
            with open(key_file, 'rb') as f:
                key = f.read()
        else:
            # Generate new key
            key = Fernet.generate_key()
            with open(key_file, 'wb') as f:
                f.write(key)
            logger.info(f"Generated new encryption key: {key_file}")
        
        return Fernet(key)
    
    def encrypt(self, data: str) -> bytes:
        """
        Encrypt data.
        
        Args:
            data: Data to encrypt
            
        Returns:
            Encrypted data
        """
        return self.cipher.encrypt(data.encode('utf-8'))
    
    def decrypt(self, data: bytes) -> str:
        """
        Decrypt data.
        
        Args:
            data: Data to decrypt
            
        Returns:
            Decrypted data
        """
        return self.cipher.decrypt(data).decode('utf-8')
    
    def authenticate(self, username: str, password: str) -> bool:
        """
        Authenticate with server.
        
        Args:
            username: User username
            password: User password
            
        Returns:
            True if authentication successful
        """
        logger.info(f"Authenticating user: {username}")
        
        try:
            # Encrypt credentials
            credentials = json.dumps({
                'username': username,
                'password': password,
                'timestamp': time.time()
            })
            encrypted_creds = self.encrypt(credentials)
            
            # Send authentication request
            start_time = time.time()
            response = self.session.post(
                f"{self.server_url}/auth",
                data=encrypted_creds,
                headers={'Content-Type': 'application/octet-stream'},
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            duration = time.time() - start_time
            
            logger.log_network('POST', f"{self.server_url}/auth", 
                             response.status_code, duration)
            
            if response.status_code == 200:
                # Decrypt and parse response
                decrypted = self.decrypt(response.content)
                auth_data = json.loads(decrypted)
                self.auth_token = auth_data.get('token')
                logger.info("Authentication successful")
                return True
            else:
                logger.error(f"Authentication failed: {response.status_code}")
                return False
                
        except Exception as e:
            logger.log_error_with_trace(e)
            return False
    
    def download_task_list(self) -> Optional[List[Dict[str, Any]]]:
        """
        Download task list from server.
        
        Returns:
            List of tasks or None if failed
        """
        if not self.auth_token:
            logger.error("Not authenticated. Cannot download task list.")
            return None
        
        logger.info("Downloading task list")
        
        try:
            start_time = time.time()
            response = self.session.get(
                f"{self.server_url}/tasks",
                headers={
                    'Authorization': f'Bearer {self.auth_token}',
                    'Content-Type': 'application/octet-stream'
                },
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            duration = time.time() - start_time
            
            logger.log_network('GET', f"{self.server_url}/tasks", 
                             response.status_code, duration)
            
            if response.status_code == 200:
                # Decrypt and parse response
                decrypted = self.decrypt(response.content)
                tasks = json.loads(decrypted)
                logger.info(f"Downloaded {len(tasks)} tasks")
                return tasks
            else:
                logger.error(f"Failed to download tasks: {response.status_code}")
                return None
                
        except Exception as e:
            logger.log_error_with_trace(e)
            return None
    
    def download_info(self, info_id: str) -> Optional[Dict[str, Any]]:
        """
        Download specific information from server.
        
        Args:
            info_id: Information ID
            
        Returns:
            Information data or None if failed
        """
        if not self.auth_token:
            logger.error("Not authenticated. Cannot download info.")
            return None
        
        logger.info(f"Downloading info: {info_id}")
        
        try:
            start_time = time.time()
            response = self.session.get(
                f"{self.server_url}/info/{info_id}",
                headers={
                    'Authorization': f'Bearer {self.auth_token}',
                    'Content-Type': 'application/octet-stream'
                },
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            duration = time.time() - start_time
            
            logger.log_network('GET', f"{self.server_url}/info/{info_id}", 
                             response.status_code, duration)
            
            if response.status_code == 200:
                # Decrypt and parse response
                decrypted = self.decrypt(response.content)
                info = json.loads(decrypted)
                logger.info(f"Downloaded info: {info_id}")
                return info
            else:
                logger.error(f"Failed to download info: {response.status_code}")
                return None
                
        except Exception as e:
            logger.log_error_with_trace(e)
            return None
    
    def upload_logs(self, log_data: str) -> bool:
        """
        Upload logs to server.
        
        Args:
            log_data: Log data to upload
            
        Returns:
            True if upload successful
        """
        if not self.auth_token:
            logger.error("Not authenticated. Cannot upload logs.")
            return False
        
        logger.info("Uploading logs")
        
        try:
            # Encrypt log data
            encrypted_logs = self.encrypt(log_data)
            
            # Send upload request
            start_time = time.time()
            response = self.session.post(
                f"{self.server_url}/logs",
                data=encrypted_logs,
                headers={
                    'Authorization': f'Bearer {self.auth_token}',
                    'Content-Type': 'application/octet-stream'
                },
                timeout=self.timeout,
                verify=self.verify_ssl
            )
            duration = time.time() - start_time
            
            logger.log_network('POST', f"{self.server_url}/logs", 
                             response.status_code, duration)
            
            if response.status_code == 200:
                logger.info("Logs uploaded successfully")
                return True
            else:
                logger.error(f"Failed to upload logs: {response.status_code}")
                return False
                
        except Exception as e:
            logger.log_error_with_trace(e)
            return False
    
    def close(self):
        """Close the session."""
        self.session.close()
        logger.info("Communication session closed")


# Global crypto communication instance
crypto_comm = CryptoComm()
