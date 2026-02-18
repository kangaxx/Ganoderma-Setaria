"""
Configuration management for Ganoderma-Setaria.
Handles loading and validation of configuration settings.
"""

import os
import yaml
from typing import Dict, Any


class Config:
    """Configuration manager for the application."""
    
    def __init__(self, config_path: str = None):
        """
        Initialize configuration.
        
        Args:
            config_path: Path to configuration file. If None, uses default.
        """
        if config_path is None:
            config_path = os.path.join(
                os.path.dirname(__file__), 
                '..', 
                'config', 
                'default.yaml'
            )
        
        self.config_path = config_path
        self.config = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from file."""
        default_config = {
            'browser': {
                'headless': False,
                'window_size': {'width': 1920, 'height': 1080},
                'user_agent': None,
                'download_dir': './downloads'
            },
            'automation': {
                'action_delay': 0.5,
                'mouse_speed': 0.3,
                'screenshot_on_error': True
            },
            'server': {
                'url': 'http://localhost:8000',
                'timeout': 30,
                'retry_attempts': 3,
                'retry_delay': 5,
                'encryption': {
                    'enabled': True,
                    'algorithm': 'AES-256-GCM'
                }
            },
            'tasks': {
                'max_concurrent': 1,
                'task_timeout': 300,
                'auto_retry': True
            },
            'logging': {
                'level': 'INFO',
                'file': 'logs/ganoderma.log',
                'max_size': 10485760,  # 10MB
                'backup_count': 5
            }
        }
        
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    loaded_config = yaml.safe_load(f)
                    if loaded_config:
                        default_config.update(loaded_config)
            except Exception as e:
                print(f"Warning: Failed to load config from {self.config_path}: {e}")
        
        return default_config
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by key.
        
        Args:
            key: Configuration key (supports dot notation, e.g., 'browser.headless')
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
    
    def save(self, path: str = None):
        """
        Save configuration to file.
        
        Args:
            path: Path to save configuration. If None, uses original path.
        """
        save_path = path or self.config_path
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        
        with open(save_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.config, f, default_flow_style=False, allow_unicode=True)


# Global configuration instance
_config = None


def get_config() -> Config:
    """Get global configuration instance."""
    global _config
    if _config is None:
        _config = Config()
    return _config


def init_config(config_path: str = None):
    """
    Initialize global configuration.
    
    Args:
        config_path: Path to configuration file
    """
    global _config
    _config = Config(config_path)
