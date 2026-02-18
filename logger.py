"""
Logging module for the private browser application.
Provides structured logging with rotation and custom formatting.
"""
import os
import logging
import logging.handlers
from datetime import datetime
from typing import Optional
from config import config


class Logger:
    """Custom logger with rotation and formatting."""
    
    def __init__(self, name: str = "PrivateBrowser"):
        """
        Initialize logger.
        
        Args:
            name: Logger name
        """
        self.name = name
        self.logger = logging.getLogger(name)
        self._setup_logger()
    
    def _setup_logger(self):
        """Setup logger with handlers and formatting."""
        # Get configuration
        log_level = config.get('logging.level', 'INFO')
        log_dir = config.get('logging.log_dir', 'logs')
        max_size = config.get('logging.max_size_mb', 10) * 1024 * 1024
        backup_count = config.get('logging.backup_count', 5)
        
        # Create log directory if not exists
        os.makedirs(log_dir, exist_ok=True)
        
        # Set log level
        self.logger.setLevel(getattr(logging, log_level))
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
        
        # Rotating file handler
        log_file = os.path.join(log_dir, f'{self.name}.log')
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=max_size,
            backupCount=backup_count,
            encoding='utf-8'
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self.logger.debug(message, **kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        self.logger.info(message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self.logger.warning(message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message."""
        self.logger.error(message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message."""
        self.logger.critical(message, **kwargs)
    
    def log_action(self, action: str, details: Optional[dict] = None):
        """
        Log user action with structured data.
        
        Args:
            action: Action description
            details: Additional details dictionary
        """
        message = f"ACTION: {action}"
        if details:
            message += f" | Details: {details}"
        self.info(message)
    
    def log_network(self, method: str, url: str, status: int, duration: float):
        """
        Log network request.
        
        Args:
            method: HTTP method
            url: Request URL
            status: Response status code
            duration: Request duration in seconds
        """
        self.info(f"NETWORK: {method} {url} - Status: {status} - Duration: {duration:.2f}s")
    
    def log_error_with_trace(self, error: Exception):
        """
        Log error with stack trace.
        
        Args:
            error: Exception object
        """
        self.logger.exception(f"ERROR: {str(error)}")


# Global logger instance
logger = Logger()
