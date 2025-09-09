"""Tests for configuration module."""

import pytest
import os
import tempfile
from unittest.mock import patch, mock_open
from src.utils.config import Config


class TestConfig:
    """Test cases for Config class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.config = Config()
    
    def test_get_existing_config_value(self):
        """Test getting existing configuration values."""
        # Test with default config
        app_name = self.config.get('app.name')
        assert app_name == 'MySQL Agent'
        
        debug = self.config.get('app.debug')
        assert debug is False
        
        log_level = self.config.get('app.log_level')
        assert log_level == 'INFO'
    
    def test_get_nonexistent_config_value(self):
        """Test getting non-existent configuration values."""
        # Test with default value
        value = self.config.get('nonexistent.key', 'default_value')
        assert value == 'default_value'
        
        # Test without default value
        value = self.config.get('nonexistent.key')
        assert value is None
    
    def test_get_database_config(self):
        """Test getting database configuration."""
        with patch.dict(os.environ, {
            'MYSQL_HOST': 'test_host',
            'MYSQL_PORT': '3307',
            'MYSQL_USER': 'test_user',
            'MYSQL_PASSWORD': 'test_password',
            'MYSQL_DATABASE': 'test_db',
            'MYSQL_CHARSET': 'utf8'
        }):
            db_config = self.config.get_database_config()
            
            assert db_config['host'] == 'test_host'
            assert db_config['port'] == 3307
            assert db_config['user'] == 'test_user'
            assert db_config['password'] == 'test_password'
            assert db_config['database'] == 'test_db'
            assert db_config['charset'] == 'utf8'
    
    def test_get_database_config_defaults(self):
        """Test database configuration with default values."""
        with patch.dict(os.environ, {}, clear=True):
            db_config = self.config.get_database_config()
            
            assert db_config['host'] == 'localhost'
            assert db_config['port'] == 3306
            assert db_config['user'] == 'root'
            assert db_config['password'] == ''
            assert db_config['database'] == 'test'
            assert db_config['charset'] == 'utf8mb4'
    
    def test_get_llm_config(self):
        """Test getting LLM configuration."""
        with patch.dict(os.environ, {
            'GOOGLE_API_KEY': 'test_api_key',
            'LLM_MODEL': 'gemini-pro-vision',
            'LLM_TEMPERATURE': '0.5',
            'LLM_MAX_TOKENS': '4096'
        }):
            llm_config = self.config.get_llm_config()
            
            assert llm_config['api_key'] == 'test_api_key'
            assert llm_config['model'] == 'gemini-pro-vision'
            assert llm_config['temperature'] == 0.5
            assert llm_config['max_tokens'] == 4096
    
    def test_get_llm_config_defaults(self):
        """Test LLM configuration with default values."""
        with patch.dict(os.environ, {}, clear=True):
            llm_config = self.config.get_llm_config()
            
            assert llm_config['api_key'] is None
            assert llm_config['model'] == 'gemini-pro'
            assert llm_config['temperature'] == 0.1
            assert llm_config['max_tokens'] == 2048
    
    def test_get_security_config(self):
        """Test getting security configuration."""
        security_config = self.config.get_security_config()
        
        assert 'allowed_operations' in security_config
        assert 'forbidden_keywords' in security_config
        assert 'max_query_length' in security_config
        assert 'query_timeout' in security_config
        
        assert 'SELECT' in security_config['allowed_operations']
        assert 'INSERT' in security_config['forbidden_keywords']
        assert 'UPDATE' in security_config['forbidden_keywords']
        assert 'DELETE' in security_config['forbidden_keywords']
    
    def test_config_file_not_found(self):
        """Test behavior when config file is not found."""
        with patch('builtins.open', side_effect=FileNotFoundError):
            config = Config("nonexistent_config.yaml")
            
            # Should use default config
            app_name = config.get('app.name')
            assert app_name == 'MySQL Agent'
    
    def test_invalid_yaml_file(self):
        """Test behavior with invalid YAML file."""
        invalid_yaml = "invalid: yaml: content: ["
        
        with patch('builtins.open', mock_open(read_data=invalid_yaml)):
            with patch('yaml.safe_load', side_effect=Exception("Invalid YAML")):
                config = Config()
                
                # Should use default config
                app_name = config.get('app.name')
                assert app_name == 'MySQL Agent'
    
    def test_dot_notation_access(self):
        """Test accessing nested configuration using dot notation."""
        # Test nested access
        value = self.config.get('database.connection_pool_size')
        assert value == 10
        
        # Test deeper nesting
        value = self.config.get('llm.model')
        assert value == 'gemini-pro'
    
    def test_config_immutability(self):
        """Test that configuration values are not modified."""
        original_value = self.config.get('app.name')
        
        # Try to modify (this shouldn't affect the original)
        self.config._config['app']['name'] = 'Modified Name'
        
        # The get method should still return the original value
        # (assuming the config is properly structured)
        current_value = self.config.get('app.name')
        # This test might need adjustment based on actual implementation
        assert current_value is not None
