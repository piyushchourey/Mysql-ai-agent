# Developer Guide - MySQL Agentic AI System

This guide provides detailed information for developers working on the MySQL Agentic AI System.

## 🏗️ Project Structure

```
mysqlAgent/
├── src/                          # Source code
│   ├── agents/                   # AI agents
│   │   ├── __init__.py
│   │   ├── mysql_agent.py        # Standard LangChain agent
│   │   └── langgraph_agent.py    # LangGraph-based agent
│   ├── tools/                    # Database tools
│   │   ├── __init__.py
│   │   ├── mysql_connection.py   # Database connection management
│   │   ├── mysql_tools.py        # LangChain tools
│   │   └── query_validator.py    # Query security validation
│   ├── interfaces/               # User interfaces
│   │   ├── __init__.py
│   │   ├── streamlit_app.py      # Web interface
│   │   └── fastapi_app.py        # REST API
│   ├── utils/                    # Utilities
│   │   ├── __init__.py
│   │   ├── config.py             # Configuration management
│   │   ├── logger.py             # Logging setup
│   │   ├── exceptions.py         # Custom exceptions
│   │   └── error_handler.py      # Error handling utilities
│   └── __init__.py
├── tests/                        # Test suite
│   ├── __init__.py
│   ├── test_config.py
│   ├── test_mysql_tools.py
│   └── test_query_validator.py
├── config/                       # Configuration files
│   └── config.yaml
├── docs/                         # Documentation
│   └── DEVELOPER_GUIDE.md
├── logs/                         # Log files (created at runtime)
├── requirements.txt              # Python dependencies
├── pytest.ini                   # Test configuration
├── config.env.example           # Environment variables template
└── README.md                    # User documentation
```

## 🔧 Development Setup

### 1. Environment Setup

```bash
# Clone repository
git clone <repository-url>
cd mysqlAgent

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install development dependencies
pip install -r requirements-dev.txt  # If available
```

### 2. Configuration

```bash
# Copy environment template
cp config.env.example .env

# Edit configuration
nano .env
```

### 3. Database Setup

Ensure MySQL is running and create a test database:

```sql
CREATE DATABASE test_db;
CREATE USER 'test_user'@'localhost' IDENTIFIED BY 'test_password';
GRANT SELECT ON test_db.* TO 'test_user'@'localhost';
FLUSH PRIVILEGES;
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=src --cov-report=html

# Run specific test file
pytest tests/test_query_validator.py

# Run with verbose output
pytest -v

# Run only unit tests
pytest -m unit
```

### Test Categories

- **Unit Tests**: Test individual components in isolation
- **Integration Tests**: Test component interactions
- **Database Tests**: Tests requiring database connection
- **Slow Tests**: Long-running tests

### Writing Tests

```python
import pytest
from unittest.mock import Mock, patch
from src.tools.query_validator import QueryValidator

class TestQueryValidator:
    def setup_method(self):
        self.validator = QueryValidator()
    
    def test_valid_query(self):
        is_valid, error = self.validator.validate_query("SELECT * FROM users")
        assert is_valid
        assert error == ""
    
    @patch('src.tools.mysql_connection.mysql_connection')
    def test_database_operation(self, mock_connection):
        # Mock database operations
        mock_connection.get_connection.return_value.__enter__.return_value = Mock()
        
        # Test your code
        result = some_function()
        assert result is not None
```

## 🔍 Code Quality

### Linting

```bash
# Run flake8
flake8 src/

# Run black (code formatting)
black src/

# Run mypy (type checking)
mypy src/
```

### Code Style

Follow PEP 8 guidelines:

- Use 4 spaces for indentation
- Maximum line length of 88 characters
- Use descriptive variable names
- Add type hints for function parameters and return values
- Write docstrings for all public functions and classes

### Example Code Style

```python
from typing import Dict, List, Optional, Tuple
from src.utils.exceptions import MySQLAgentError

class ExampleClass:
    """Example class demonstrating code style."""
    
    def __init__(self, config: Dict[str, str]) -> None:
        """Initialize the example class.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config
    
    def process_data(self, data: List[str]) -> Tuple[bool, str]:
        """Process the input data.
        
        Args:
            data: List of strings to process
            
        Returns:
            Tuple of (success, message)
            
        Raises:
            MySQLAgentError: If processing fails
        """
        try:
            # Process data
            result = self._internal_process(data)
            return True, "Success"
        except Exception as e:
            raise MySQLAgentError(f"Processing failed: {str(e)}")
    
    def _internal_process(self, data: List[str]) -> str:
        """Internal processing method."""
        return "processed"
```

## 🏗️ Architecture Patterns

### 1. Agent Pattern

The system uses the Agent pattern for AI interaction:

```python
class MySQLAgent:
    def __init__(self):
        self.llm = self._setup_llm()
        self.agent = self._create_agent()
        self.agent_executor = self._create_agent_executor()
    
    def process_query(self, query: str) -> Dict[str, Any]:
        # Process natural language query
        pass
```

### 2. Tool Pattern

Database operations are encapsulated in tools:

```python
class MySQLQueryTool(BaseTool):
    name = "mysql_query"
    description = "Execute MySQL SELECT queries"
    
    def _run(self, query: str) -> str:
        # Execute query safely
        pass
```

### 3. Strategy Pattern

Different agent types can be selected:

```python
def get_agent(agent_type: str):
    if agent_type == "langgraph":
        return langgraph_mysql_agent
    else:
        return mysql_agent
```

## 🔒 Security Considerations

### 1. Query Validation

All queries must pass security validation:

```python
def validate_query(self, query: str) -> Tuple[bool, str]:
    # Check for forbidden operations
    # Validate query length
    # Check for SQL injection patterns
    # Verify parentheses balance
    pass
```

### 2. Input Sanitization

Sanitize all user inputs:

```python
def sanitize_query(self, query: str) -> str:
    # Remove comments
    # Normalize whitespace
    # Ensure proper formatting
    pass
```

### 3. Error Handling

Never expose sensitive information in errors:

```python
try:
    # Database operation
    pass
except Exception as e:
    logger.error(f"Database error: {e}")
    return "An error occurred while processing your request"
```

## 📊 Logging and Monitoring

### 1. Structured Logging

Use structured logging for better monitoring:

```python
import structlog

logger = structlog.get_logger(__name__)

logger.info("Processing query", query=query, user_id=user_id)
logger.error("Query failed", error=str(e), query=query)
```

### 2. Log Levels

- **DEBUG**: Detailed debugging information
- **INFO**: General information about operations
- **WARNING**: Potential issues that don't stop execution
- **ERROR**: Error conditions that need attention

### 3. Performance Monitoring

Log performance metrics:

```python
import time

start_time = time.time()
# Perform operation
duration = time.time() - start_time
logger.info("Operation completed", duration=duration, operation="query_processing")
```

## 🚀 Deployment

### 1. Production Configuration

```yaml
# config/production.yaml
app:
  debug: false
  log_level: "INFO"

database:
  connection_pool_size: 20
  max_overflow: 30

security:
  max_query_length: 500
  query_timeout: 15
```

### 2. Environment Variables

```bash
# Production environment
export MYSQL_HOST=prod-db.example.com
export MYSQL_USER=mysql_agent_user
export MYSQL_PASSWORD=secure_password
export GOOGLE_API_KEY=your_production_api_key
export LOG_LEVEL=INFO
export DEBUG=false
```

### 3. Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY src/ ./src/
COPY config/ ./config/

EXPOSE 8000
CMD ["python", "-m", "src.interfaces.fastapi_app"]
```

## 🔧 Debugging

### 1. Enable Debug Logging

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### 2. Database Connection Debugging

```python
from src.tools.mysql_connection import mysql_connection

# Test connection
if mysql_connection.test_connection():
    print("Database connected successfully")
else:
    print("Database connection failed")
```

### 3. Query Debugging

```python
from src.tools.query_validator import query_validator

query = "SELECT * FROM users"
is_valid, error = query_validator.validate_query(query)
print(f"Valid: {is_valid}, Error: {error}")

analysis = query_validator.get_query_analysis(query)
print(f"Analysis: {analysis}")
```

## 📈 Performance Optimization

### 1. Connection Pooling

```python
# Configure connection pool
engine = create_engine(
    connection_string,
    pool_size=20,
    max_overflow=30,
    pool_timeout=30,
    pool_recycle=3600
)
```

### 2. Query Caching

```python
from functools import lru_cache

@lru_cache(maxsize=128)
def get_table_schema(table_name: str) -> Dict[str, Any]:
    # Cache schema information
    pass
```

### 3. Async Operations

```python
import asyncio
from concurrent.futures import ThreadPoolExecutor

async def process_queries_async(queries: List[str]) -> List[Dict]:
    with ThreadPoolExecutor() as executor:
        tasks = [
            asyncio.get_event_loop().run_in_executor(
                executor, process_query, query
            )
            for query in queries
        ]
        return await asyncio.gather(*tasks)
```

## 🧩 Extending the System

### 1. Adding New Tools

```python
class CustomTool(BaseTool):
    name = "custom_tool"
    description = "Custom database tool"
    
    def _run(self, input_data: str) -> str:
        # Implement custom functionality
        pass
```

### 2. Adding New Agent Types

```python
class CustomAgent:
    def __init__(self):
        # Initialize custom agent
        pass
    
    def process_query(self, query: str) -> Dict[str, Any]:
        # Implement custom processing
        pass
```

### 3. Adding New Interfaces

```python
# Custom interface implementation
class CustomInterface:
    def __init__(self):
        self.agent = mysql_agent
    
    def handle_request(self, request: Dict) -> Dict:
        # Process request
        result = self.agent.process_query(request["query"])
        return {"response": result["answer"]}
```

## 📚 API Documentation

### 1. OpenAPI Specification

The FastAPI interface automatically generates OpenAPI documentation:

- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### 2. Adding API Endpoints

```python
@app.post("/custom-endpoint")
async def custom_endpoint(request: CustomRequest):
    """Custom endpoint description."""
    try:
        result = custom_function(request.data)
        return {"result": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

## 🔄 Version Control

### 1. Git Workflow

```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes and commit
git add .
git commit -m "Add new feature"

# Push and create PR
git push origin feature/new-feature
```

### 2. Commit Messages

Follow conventional commit format:

```
feat: add new query validation rule
fix: resolve database connection timeout
docs: update API documentation
test: add unit tests for query validator
```

## 🐛 Common Issues

### 1. Database Connection Issues

```python
# Check connection parameters
db_config = config.get_database_config()
print(f"Host: {db_config['host']}")
print(f"Port: {db_config['port']}")
print(f"Database: {db_config['database']}")

# Test connection
if mysql_connection.test_connection():
    print("Connection successful")
else:
    print("Connection failed")
```

### 2. LLM API Issues

```python
# Check API key
llm_config = config.get_llm_config()
if not llm_config['api_key']:
    print("Google API key not configured")

# Test LLM connection
try:
    response = llm.invoke([HumanMessage(content="Test")])
    print("LLM connection successful")
except Exception as e:
    print(f"LLM connection failed: {e}")
```

### 3. Query Validation Issues

```python
# Debug query validation
query = "SELECT * FROM users"
is_valid, error = query_validator.validate_query(query)
print(f"Valid: {is_valid}")
if not is_valid:
    print(f"Error: {error}")

# Get detailed analysis
analysis = query_validator.get_query_analysis(query)
print(f"Analysis: {analysis}")
```

## 📞 Support

For development support:

1. Check the issue tracker
2. Review the code documentation
3. Ask questions in the development channel
4. Create detailed bug reports with reproduction steps

---

This developer guide should help you understand the codebase and contribute effectively to the MySQL Agentic AI System.
