"""
Server communication client.
Handles encrypted communication with server for tasks, results, and logs.
"""

import json
import time
from typing import Dict, Any, Optional, List
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from ganoderma.server.encryption import EncryptionManager
from ganoderma.utils.logger import get_logger


class ServerClient:
    """Client for communicating with server."""
    
    def __init__(self, server_url: str, encryption_key: bytes = None,
                 timeout: int = 30, retry_attempts: int = 3,
                 retry_delay: int = 5, use_encryption: bool = True):
        """
        Initialize server client.
        
        Args:
            server_url: Server base URL
            encryption_key: Encryption key for secure communication
            timeout: Request timeout in seconds
            retry_attempts: Number of retry attempts
            retry_delay: Delay between retries
            use_encryption: Whether to use encryption
        """
        self.logger = get_logger()
        self.server_url = server_url.rstrip('/')
        self.timeout = timeout
        self.retry_attempts = retry_attempts
        self.retry_delay = retry_delay
        self.use_encryption = use_encryption
        
        # Initialize encryption if enabled
        self.encryption: Optional[EncryptionManager] = None
        if use_encryption:
            self.encryption = EncryptionManager(key=encryption_key)
        
        # Initialize session with retry strategy
        self.session = requests.Session()
        retry_strategy = Retry(
            total=retry_attempts,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
            allowed_methods=["GET", "POST"]
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        self.session.mount("http://", adapter)
        self.session.mount("https://", adapter)
        
        # Authentication token
        self.auth_token: Optional[str] = None
        
        self.logger.info(f"Server client initialized: {server_url}")
    
    def _encrypt_data(self, data: Dict[str, Any]) -> str:
        """Encrypt data for transmission."""
        if self.use_encryption and self.encryption:
            json_data = json.dumps(data)
            return self.encryption.encrypt_string(json_data)
        return json.dumps(data)
    
    def _decrypt_data(self, encrypted_data: str) -> Dict[str, Any]:
        """Decrypt received data."""
        if self.use_encryption and self.encryption:
            json_data = self.encryption.decrypt_string(encrypted_data)
            return json.loads(json_data)
        return json.loads(encrypted_data)
    
    def _make_request(self, method: str, endpoint: str, 
                     data: Dict[str, Any] = None,
                     headers: Dict[str, str] = None) -> Dict[str, Any]:
        """
        Make HTTP request to server.
        
        Args:
            method: HTTP method
            endpoint: API endpoint
            data: Request data
            headers: Request headers
            
        Returns:
            Response data
        """
        url = f"{self.server_url}/{endpoint.lstrip('/')}"
        
        # Prepare headers
        request_headers = {
            'Content-Type': 'application/json',
            'User-Agent': 'Ganoderma-Setaria/1.0'
        }
        
        if self.auth_token:
            request_headers['Authorization'] = f'Bearer {self.auth_token}'
        
        if headers:
            request_headers.update(headers)
        
        # Encrypt data if needed
        if data:
            if self.use_encryption:
                payload = {'encrypted': self._encrypt_data(data)}
            else:
                payload = data
        else:
            payload = None
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                json=payload,
                headers=request_headers,
                timeout=self.timeout
            )
            
            response.raise_for_status()
            
            # Parse response
            if response.content:
                response_data = response.json()
                
                # Decrypt if encrypted
                if self.use_encryption and 'encrypted' in response_data:
                    return self._decrypt_data(response_data['encrypted'])
                
                return response_data
            
            return {}
            
        except requests.exceptions.RequestException as e:
            self.logger.error(f"Request failed: {e}")
            raise
    
    def authenticate(self, username: str, password: str) -> bool:
        """
        Authenticate with server.
        
        Args:
            username: Username
            password: Password
            
        Returns:
            True if authentication successful
        """
        try:
            self.logger.info(f"Authenticating user: {username}")
            
            response = self._make_request(
                'POST',
                '/api/auth/login',
                data={'username': username, 'password': password}
            )
            
            if response.get('success'):
                self.auth_token = response.get('token')
                self.logger.info("Authentication successful")
                return True
            
            self.logger.warning("Authentication failed")
            return False
            
        except Exception as e:
            self.logger.error(f"Authentication error: {e}")
            return False
    
    def fetch_tasks(self) -> List[Dict[str, Any]]:
        """
        Fetch pending tasks from server.
        
        Returns:
            List of task definitions
        """
        try:
            self.logger.info("Fetching tasks from server")
            
            response = self._make_request('GET', '/api/tasks/pending')
            
            tasks = response.get('tasks', [])
            self.logger.info(f"Retrieved {len(tasks)} tasks")
            return tasks
            
        except Exception as e:
            self.logger.error(f"Failed to fetch tasks: {e}")
            return []
    
    def submit_task_result(self, task_id: str, result: Dict[str, Any]) -> bool:
        """
        Submit task execution result to server.
        
        Args:
            task_id: Task ID
            result: Task result data
            
        Returns:
            True if submission successful
        """
        try:
            self.logger.info(f"Submitting result for task: {task_id}")
            
            response = self._make_request(
                'POST',
                f'/api/tasks/{task_id}/result',
                data=result
            )
            
            success = response.get('success', False)
            if success:
                self.logger.info(f"Result submitted successfully: {task_id}")
            else:
                self.logger.warning(f"Result submission failed: {task_id}")
            
            return success
            
        except Exception as e:
            self.logger.error(f"Failed to submit result: {e}")
            return False
    
    def send_log(self, log_data: Dict[str, Any]) -> bool:
        """
        Send log data to server.
        
        Args:
            log_data: Log information
            
        Returns:
            True if sent successfully
        """
        try:
            response = self._make_request(
                'POST',
                '/api/logs',
                data=log_data
            )
            
            return response.get('success', False)
            
        except Exception as e:
            self.logger.error(f"Failed to send log: {e}")
            return False
    
    def send_heartbeat(self, status: Dict[str, Any]) -> bool:
        """
        Send heartbeat with current status.
        
        Args:
            status: Current status information
            
        Returns:
            True if sent successfully
        """
        try:
            response = self._make_request(
                'POST',
                '/api/heartbeat',
                data=status
            )
            
            return response.get('success', False)
            
        except Exception as e:
            self.logger.debug(f"Heartbeat failed: {e}")
            return False
    
    def update_task_status(self, task_id: str, status: str, 
                          progress: float = None) -> bool:
        """
        Update task status on server.
        
        Args:
            task_id: Task ID
            status: Task status
            progress: Task progress (0-100)
            
        Returns:
            True if updated successfully
        """
        try:
            data = {'status': status}
            if progress is not None:
                data['progress'] = progress
            
            response = self._make_request(
                'POST',
                f'/api/tasks/{task_id}/status',
                data=data
            )
            
            return response.get('success', False)
            
        except Exception as e:
            self.logger.error(f"Failed to update task status: {e}")
            return False
    
    def check_connection(self) -> bool:
        """
        Check server connection.
        
        Returns:
            True if server is reachable
        """
        try:
            response = self._make_request('GET', '/api/health')
            return response.get('status') == 'ok'
        except Exception as e:
            self.logger.debug(f"Connection check failed: {e}")
            return False
