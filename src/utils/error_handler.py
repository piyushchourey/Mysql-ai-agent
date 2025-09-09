"""Error handling utilities for the MySQL Agent system."""

import traceback
from typing import Dict, Any, Optional, Callable
from functools import wraps
from src.utils.exceptions import MySQLAgentError
from src.utils.logger import get_logger

logger = get_logger(__name__)


def handle_errors(
    error_message: str = "An error occurred",
    return_value: Any = None,
    log_error: bool = True,
    reraise: bool = False
):
    """
    Decorator for handling errors in functions.
    
    Args:
        error_message: Custom error message to return
        return_value: Value to return on error
        log_error: Whether to log the error
        reraise: Whether to reraise the exception
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            try:
                return func(*args, **kwargs)
            except MySQLAgentError as e:
                if log_error:
                    logger.error(f"MySQL Agent Error in {func.__name__}: {e.message}")
                if reraise:
                    raise
                return return_value
            except Exception as e:
                if log_error:
                    logger.error(f"Unexpected error in {func.__name__}: {str(e)}")
                    logger.error(f"Traceback: {traceback.format_exc()}")
                if reraise:
                    raise MySQLAgentError(f"{error_message}: {str(e)}")
                return return_value
        return wrapper
    return decorator


def safe_execute(
    func: Callable,
    *args,
    error_message: str = "Operation failed",
    return_value: Any = None,
    **kwargs
) -> Any:
    """
    Safely execute a function with error handling.
    
    Args:
        func: Function to execute
        *args: Function arguments
        error_message: Error message for logging
        return_value: Value to return on error
        **kwargs: Function keyword arguments
        
    Returns:
        Function result or return_value on error
    """
    try:
        return func(*args, **kwargs)
    except MySQLAgentError as e:
        logger.error(f"{error_message}: {e.message}")
        return return_value
    except Exception as e:
        logger.error(f"{error_message}: {str(e)}")
        logger.error(f"Traceback: {traceback.format_exc()}")
        return return_value


def create_error_response(
    error: Exception,
    context: Optional[str] = None
) -> Dict[str, Any]:
    """
    Create a standardized error response.
    
    Args:
        error: The exception that occurred
        context: Additional context about where the error occurred
        
    Returns:
        Dictionary with error information
    """
    error_info = {
        "error": True,
        "message": str(error),
        "type": type(error).__name__,
        "context": context
    }
    
    if isinstance(error, MySQLAgentError):
        error_info.update({
            "error_code": error.error_code,
            "details": error.details
        })
    
    return error_info


def validate_required_params(params: Dict[str, Any], required: list) -> None:
    """
    Validate that required parameters are present.
    
    Args:
        params: Dictionary of parameters to validate
        required: List of required parameter names
        
    Raises:
        ConfigurationError: If required parameters are missing
    """
    missing = [param for param in required if param not in params or params[param] is None]
    
    if missing:
        from src.utils.exceptions import ConfigurationError
        raise ConfigurationError(
            f"Missing required parameters: {', '.join(missing)}",
            details={"missing_parameters": missing}
        )


def retry_on_failure(
    max_retries: int = 3,
    delay: float = 1.0,
    backoff_factor: float = 2.0,
    exceptions: tuple = (Exception,)
):
    """
    Decorator to retry function execution on failure.
    
    Args:
        max_retries: Maximum number of retry attempts
        delay: Initial delay between retries in seconds
        backoff_factor: Factor to multiply delay by after each retry
        exceptions: Tuple of exceptions to catch and retry on
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            current_delay = delay
            last_exception = None
            
            for attempt in range(max_retries + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    last_exception = e
                    if attempt == max_retries:
                        logger.error(f"Function {func.__name__} failed after {max_retries} retries: {str(e)}")
                        raise
                    
                    logger.warning(f"Function {func.__name__} failed (attempt {attempt + 1}/{max_retries + 1}): {str(e)}")
                    logger.info(f"Retrying in {current_delay} seconds...")
                    
                    import time
                    time.sleep(current_delay)
                    current_delay *= backoff_factor
            
            # This should never be reached, but just in case
            if last_exception:
                raise last_exception
                
        return wrapper
    return decorator


class ErrorContext:
    """Context manager for error handling with additional context."""
    
    def __init__(self, operation: str, log_level: str = "error"):
        self.operation = operation
        self.log_level = log_level
        self.start_time = None
    
    def __enter__(self):
        self.start_time = time.time()
        logger.info(f"Starting operation: {self.operation}")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = time.time() - self.start_time if self.start_time else 0
        
        if exc_type is None:
            logger.info(f"Operation completed successfully: {self.operation} (took {duration:.2f}s)")
        else:
            error_msg = f"Operation failed: {self.operation} (took {duration:.2f}s) - {str(exc_val)}"
            
            if self.log_level == "error":
                logger.error(error_msg)
            elif self.log_level == "warning":
                logger.warning(error_msg)
            else:
                logger.info(error_msg)
            
            logger.error(f"Traceback: {traceback.format_exc()}")
        
        return False  # Don't suppress the exception


# Import time module for the ErrorContext class
import time
