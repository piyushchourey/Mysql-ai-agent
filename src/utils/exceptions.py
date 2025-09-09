"""Custom exceptions for the MySQL Agent system."""

from typing import Optional, Dict, Any


class MySQLAgentError(Exception):
    """Base exception for MySQL Agent system."""
    
    def __init__(self, message: str, error_code: Optional[str] = None, details: Optional[Dict[str, Any]] = None):
        self.message = message
        self.error_code = error_code
        self.details = details or {}
        super().__init__(self.message)


class DatabaseConnectionError(MySQLAgentError):
    """Raised when database connection fails."""
    
    def __init__(self, message: str = "Database connection failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "DB_CONNECTION_ERROR", details)


class QueryValidationError(MySQLAgentError):
    """Raised when SQL query validation fails."""
    
    def __init__(self, message: str = "Query validation failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "QUERY_VALIDATION_ERROR", details)


class QueryExecutionError(MySQLAgentError):
    """Raised when SQL query execution fails."""
    
    def __init__(self, message: str = "Query execution failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "QUERY_EXECUTION_ERROR", details)


class LLMError(MySQLAgentError):
    """Raised when LLM operations fail."""
    
    def __init__(self, message: str = "LLM operation failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "LLM_ERROR", details)


class ConfigurationError(MySQLAgentError):
    """Raised when configuration is invalid or missing."""
    
    def __init__(self, message: str = "Configuration error", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "CONFIG_ERROR", details)


class SecurityError(MySQLAgentError):
    """Raised when security constraints are violated."""
    
    def __init__(self, message: str = "Security constraint violated", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "SECURITY_ERROR", details)


class AgentError(MySQLAgentError):
    """Raised when agent operations fail."""
    
    def __init__(self, message: str = "Agent operation failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "AGENT_ERROR", details)


class ToolError(MySQLAgentError):
    """Raised when tool operations fail."""
    
    def __init__(self, message: str = "Tool operation failed", details: Optional[Dict[str, Any]] = None):
        super().__init__(message, "TOOL_ERROR", details)
