"""
Configuration module for the private browser application.
Handles loading and managing application settings.
"""
import os
import json
from typing import Dict, Any


class Config:
    """Configuration manager for the application."""
    
    def __init__(self, config_file: str = "config.json"):
        """
        Initialize configuration manager.
        
        Args:
            config_file: Path to the configuration file
        """
        self.config_file = config_file
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """
        Load configuration from file.
        
        Returns:
            Configuration dictionary
        """
        default_config = {
            "server": {
                "url": "https://example.com/api",
                "timeout": 30,
                "verify_ssl": True
            },
            "logging": {
                "level": "INFO",
                "log_dir": "logs",
                "max_size_mb": 10,
                "backup_count": 5
            },
            "browser": {
                "user_agent": "PrivateBrowser/1.0",
                "disable_cache": True,
                "private_mode": True
            },
            "recording": {
                "output_dir": "recordings",
                "fps": 10,
                "format": "mp4"
            },
            "encryption": {
                "algorithm": "AES-256-GCM",
                "key_file": "encryption.key"
            }
        }
        
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    user_config = json.load(f)
                    # Merge user config with defaults
                    default_config.update(user_config)
            except Exception as e:
                print(f"Error loading config file: {e}")
        
        return default_config
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key.
        
        Args:
            key: Configuration key (supports dot notation, e.g., 'server.url')
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """
        Set configuration value.
        
        Args:
            key: Configuration key (supports dot notation)
            value: Value to set
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save(self):
        """Save configuration to file."""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config, f, indent=4, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving config file: {e}")


# Global configuration instance
config = Config()
