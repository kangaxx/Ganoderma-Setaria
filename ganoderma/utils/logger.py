"""
Logging utility for Ganoderma-Setaria.
Provides structured logging with file rotation.
"""

import logging
import os
from logging.handlers import RotatingFileHandler
from typing import Optional


class Logger:
    """Logger wrapper with file rotation support."""
    
    def __init__(self, name: str = "ganoderma", log_file: str = None, 
                 level: str = "INFO", max_bytes: int = 10485760, 
                 backup_count: int = 5):
        """
        Initialize logger.
        
        Args:
            name: Logger name
            log_file: Log file path
            level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            max_bytes: Maximum log file size before rotation
            backup_count: Number of backup files to keep
        """
        self.logger = logging.getLogger(name)
        self.logger.setLevel(getattr(logging, level.upper()))
        
        # Remove existing handlers
        self.logger.handlers = []
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_format = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        console_handler.setFormatter(console_format)
        self.logger.addHandler(console_handler)
        
        # File handler with rotation
        if log_file:
            # Create directory with exist_ok to avoid race conditions
            log_dir = os.path.dirname(log_file)
            if log_dir:
                os.makedirs(log_dir, exist_ok=True)
            file_handler = RotatingFileHandler(
                log_file, 
                maxBytes=max_bytes, 
                backupCount=backup_count,
                encoding='utf-8'
            )
            file_handler.setLevel(logging.DEBUG)
            file_format = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            file_handler.setFormatter(file_format)
            self.logger.addHandler(file_handler)
    
    def debug(self, msg: str, *args, **kwargs):
        """Log debug message."""
        self.logger.debug(msg, *args, **kwargs)
    
    def info(self, msg: str, *args, **kwargs):
        """Log info message."""
        self.logger.info(msg, *args, **kwargs)
    
    def warning(self, msg: str, *args, **kwargs):
        """Log warning message."""
        self.logger.warning(msg, *args, **kwargs)
    
    def error(self, msg: str, *args, **kwargs):
        """Log error message."""
        self.logger.error(msg, *args, **kwargs)
    
    def critical(self, msg: str, *args, **kwargs):
        """Log critical message."""
        self.logger.critical(msg, *args, **kwargs)
    
    def exception(self, msg: str, *args, **kwargs):
        """Log exception with traceback."""
        self.logger.exception(msg, *args, **kwargs)


# Global logger instance
_logger: Optional[Logger] = None


def get_logger() -> Logger:
    """Get global logger instance."""
    global _logger
    if _logger is None:
        from ganoderma.config.manager import get_config
        config = get_config()
        _logger = Logger(
            name="ganoderma",
            log_file=config.get('logging.file', 'logs/ganoderma.log'),
            level=config.get('logging.level', 'INFO'),
            max_bytes=config.get('logging.max_size', 10485760),
            backup_count=config.get('logging.backup_count', 5)
        )
    return _logger


def init_logger(name: str = "ganoderma", **kwargs):
    """
    Initialize global logger.
    
    Args:
        name: Logger name
        **kwargs: Additional arguments for Logger
    """
    global _logger
    _logger = Logger(name, **kwargs)
