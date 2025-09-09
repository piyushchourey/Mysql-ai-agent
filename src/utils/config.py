"""Configuration management for the MySQL Agent system."""

import os
from typing import Dict, Any
from pathlib import Path
from dotenv import load_dotenv

try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


class Config:
    """Configuration manager for the MySQL Agent system."""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """Initialize configuration from YAML file and environment variables."""
        self.config_path = Path(config_path)
        self._config = self._load_config()
        load_dotenv()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        try:
            if not YAML_AVAILABLE:
                print("Warning: PyYAML not available. Using default configuration.")
                return self._get_default_config()
            
            with open(self.config_path, 'r') as file:
                return yaml.safe_load(file)
        except FileNotFoundError:
            print(f"Warning: Config file {self.config_path} not found. Using defaults.")
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration values."""
        return {
            'app': {'name': 'MySQL Agent', 'version': '1.0.0', 'debug': False, 'log_level': 'INFO'},
            'database': {'connection_pool_size': 10, 'max_overflow': 20, 'pool_timeout': 30},
            'llm': {'model': 'gemini-pro', 'temperature': 0.1, 'max_tokens': 2048},
            'agent': {'max_query_results': 5, 'enable_memory': True},
            'security': {'allowed_operations': ['SELECT'], 'max_query_length': 1000}
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get configuration value by key (supports dot notation)."""
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def get_database_config(self) -> Dict[str, str]:
        """Get database configuration with environment variable overrides."""
        return {
            'host': os.getenv('MYSQL_HOST', 'localhost'),
            'port': int(os.getenv('MYSQL_PORT', '3306')),
            'user': os.getenv('MYSQL_USER', 'root'),
            'password': os.getenv('MYSQL_PASSWORD', ''),
            'database': os.getenv('MYSQL_DATABASE', 'test'),
            'charset': os.getenv('MYSQL_CHARSET', 'utf8mb4')
        }
    
    def get_llm_config(self) -> Dict[str, Any]:
        """Get LLM configuration with environment variable overrides."""
        return {
            'api_key': os.getenv('GOOGLE_API_KEY'),
            'model': os.getenv('LLM_MODEL', self.get('llm.model')),
            'temperature': float(os.getenv('LLM_TEMPERATURE', self.get('llm.temperature'))),
            'max_tokens': int(os.getenv('LLM_MAX_TOKENS', self.get('llm.max_tokens')))
        }
    
    def get_security_config(self) -> Dict[str, Any]:
        """Get security configuration."""
        return {
            'allowed_operations': self.get('security.allowed_operations', ['SELECT']),
            'forbidden_keywords': self.get('security.forbidden_keywords', 
                ['INSERT', 'UPDATE', 'DELETE', 'DROP', 'CREATE', 'ALTER', 'TRUNCATE']),
            'max_query_length': self.get('security.max_query_length', 1000),
            'query_timeout': self.get('security.query_timeout', 30)
        }


# Global configuration instance
config = Config()
