"""
Configuration management for SEO Unification Engine
"""
import os
from pathlib import Path
from typing import Any, Dict

# Default configuration
DEFAULT_CONFIG = {
    'fetch': {
        'timeout': 30,
        'max_retries': 3,
        'retry_delay': 2,
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    },
    'analysis': {
        'extract_keywords': True,
        'analyze_images': True,
        'check_schema': True
    },
    'output': {
        'format': 'json',
        'directory': 'output',
        'verbose': True
    }
}

class Config:
    """Configuration holder"""
    
    def __init__(self, config_dict: Dict = None):
        self.config = DEFAULT_CONFIG.copy()
        if config_dict:
            self._update_recursive(self.config, config_dict)
    
    def _update_recursive(self, base: Dict, update: Dict):
        """Recursively update nested dictionaries"""
        for key, value in update.items():
            if isinstance(value, dict) and key in base and isinstance(base[key], dict):
                self._update_recursive(base[key], value)
            else:
                base[key] = value
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get config value using dot notation
        Example: config.get('fetch.timeout')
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
        Set config value using dot notation
        Example: config.set('fetch.timeout', 60)
        """
        keys = key.split('.')
        target = self.config
        
        for k in keys[:-1]:
            if k not in target:
                target[k] = {}
            target = target[k]
        
        target[keys[-1]] = value

# Global config instance
_global_config = Config()

def get_config() -> Config:
    """Get the global config instance"""
    return _global_config

def set_config(config_dict: Dict):
    """Update the global config"""
    global _global_config
    _global_config = Config(config_dict)
