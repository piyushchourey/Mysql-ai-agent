# MySQL Agent System - Quick Reference Guide

## 🚀 Quick Start

### Running the Application
```bash
# Activate virtual environment
source venv/bin/activate

# Start Streamlit app
streamlit run src/interfaces/streamlit_app.py

# Start FastAPI server
python src/interfaces/fastapi_app.py
```

### Basic Usage
```python
from src.agents.mysql_agent import mysql_agent
from src.agents.langgraph_agent import langgraph_mysql_agent

# Standard agent
result = mysql_agent.process_query("Show me all users")

# LangGraph agent
result = langgraph_mysql_agent.process_query("Find users with age > 25")
```

---

## 🔧 Agent Comparison

| Feature | Standard Agent | LangGraph Agent |
|---------|----------------|-----------------|
| **Complexity** | Simple | Advanced |
| **Workflow** | Linear | Multi-step |
| **Error Handling** | Basic | Sophisticated |
| **Intent Detection** | Tool-based | LLM-based |
| **State Management** | Stateless | Stateful |
| **Best For** | Simple queries | Complex queries |

---

## 📝 Common Query Patterns

### Data Retrieval
```python
# Show all records
"Show me all users"
"List all products"
"Get all orders"

# Filtered queries
"Find users with age > 25"
"Show products with price < 100"
"Get orders from last month"
```

### Aggregation Queries
```python
# Count queries
"How many users are there?"
"Count total orders"
"Number of products in stock"

# Statistical queries
"What's the average price?"
"Find the maximum age"
"Show total sales"
```

### Schema Queries
```python
# Table structure
"What is the structure of users table?"
"Describe the products table"
"Show me the database schema"

# Table listing
"List all tables"
"Show available tables"
"What tables are in the database?"
```

### Join Queries
```python
# Multi-table queries
"Show users with their orders"
"Find products and their categories"
"Get customers with their purchases"
```

---

## 🛠️ API Endpoints

### Streamlit Interface
- **URL**: `http://localhost:8501`
- **Features**: Interactive chat interface, agent selection, database overview

### FastAPI Endpoints
- **Base URL**: `http://localhost:8000`
- **Endpoints**:
  - `POST /query` - Process query
  - `GET /health` - Health check
  - `GET /schema` - Get database schema
  - `GET /tables` - List all tables

### Example API Usage
```python
import requests

# Process query
response = requests.post("http://localhost:8000/query", 
                        json={"query": "Show me all users"})
result = response.json()

# Get schema
response = requests.get("http://localhost:8000/schema")
schema = response.json()
```

---

## 🔍 Debugging

### Enable Debug Logging
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Common Issues

#### 1. Database Connection
```python
# Check connection
from src.tools.mysql_connection import get_connection
conn = get_connection()
print("Connected:", conn is not None)
```

#### 2. LLM API Issues
```python
# Check API key
import os
print("API Key set:", bool(os.getenv('GOOGLE_API_KEY')))
```

#### 3. Schema Issues
```python
# Check schema
from src.tools.mysql_tools import mysql_tools
schema_tool = next(tool for tool in mysql_tools if tool.name == "mysql_schema")
schema = schema_tool._run()
print("Schema:", schema)
```

---

## 📊 Configuration

### Environment Variables
```bash
# Database
export DB_HOST=localhost
export DB_PORT=3306
export DB_NAME=your_database
export DB_USER=your_username
export DB_PASSWORD=your_password

# LLM
export GOOGLE_API_KEY=your_api_key

# Logging
export LOG_LEVEL=INFO
```

### Configuration File
```python
# config.py
DB_CONFIG = {
    'host': 'localhost',
    'port': 3306,
    'database': 'your_database',
    'user': 'your_username',
    'password': 'your_password'
}

LLM_CONFIG = {
    'api_key': 'your_api_key',
    'model': 'gemini-1.5-flash',
    'temperature': 0.1
}
```

---

## 🧪 Testing

### Unit Tests
```bash
# Run tests
python -m pytest tests/

# Run specific test
python -m pytest tests/test_mysql_agent.py
```

### Integration Tests
```python
# Test agent
def test_mysql_agent():
    result = mysql_agent.process_query("Show me all users")
    assert result["query_processed"] == True
    assert "error" not in result

# Test LangGraph agent
def test_langgraph_agent():
    result = langgraph_mysql_agent.process_query("Count all users")
    assert result["query_processed"] == True
    assert result["query_type"] == "aggregation"
```

---

## 📈 Performance Tips

### Query Optimization
1. **Use specific columns** instead of `SELECT *`
2. **Add LIMIT clauses** for large datasets
3. **Use appropriate WHERE conditions**
4. **Avoid complex JOINs** when possible

### System Optimization
1. **Enable connection pooling**
2. **Cache schema information**
3. **Use appropriate LLM temperature**
4. **Monitor memory usage**

---

## 🔒 Security Best Practices

### Input Validation
```python
# Validate user input
def validate_query(query: str) -> bool:
    # Check for SQL injection patterns
    dangerous_patterns = ['DROP', 'DELETE', 'UPDATE', 'INSERT']
    return not any(pattern in query.upper() for pattern in dangerous_patterns)
```

### Database Security
1. **Use read-only database user**
2. **Implement query timeouts**
3. **Validate all inputs**
4. **Log all queries**

---

## 📚 File Structure

```
mysqlAgent/
├── src/
│   ├── agents/
│   │   ├── mysql_agent.py          # Standard agent
│   │   └── langgraph_agent.py      # LangGraph agent
│   ├── tools/
│   │   ├── mysql_tools.py          # Database tools
│   │   └── mysql_connection.py     # Connection management
│   ├── interfaces/
│   │   ├── streamlit_app.py        # Web interface
│   │   └── fastapi_app.py          # API interface
│   └── utils/
│       ├── config.py               # Configuration
│       └── logger.py               # Logging
├── docs/
│   ├── WORKFLOW_DOCUMENTATION.md   # Complete documentation
│   ├── FLOW_DIAGRAMS.md            # Visual diagrams
│   └── QUICK_REFERENCE.md          # This file
└── tests/
    ├── test_mysql_agent.py
    └── test_langgraph_agent.py
```

---

## 🆘 Troubleshooting Checklist

### Before Asking for Help
- [ ] Check database connection
- [ ] Verify API key is set
- [ ] Check logs for errors
- [ ] Test with simple query
- [ ] Verify database schema
- [ ] Check agent selection

### Common Solutions
1. **Restart the application**
2. **Check environment variables**
3. **Verify database permissions**
4. **Clear browser cache**
5. **Check API quotas**

---

## 📞 Support

### Getting Help
1. **Check documentation** first
2. **Review error messages** carefully
3. **Check logs** for details
4. **Test with simple queries**
5. **Create issue** with details

### Useful Commands
```bash
# Check logs
tail -f logs/mysql_agent.log

# Test connection
python -c "from src.tools.mysql_connection import get_connection; print(get_connection())"

# Run specific agent
python -c "from src.agents.mysql_agent import mysql_agent; print(mysql_agent.test_connection())"
```

---

*This quick reference guide provides essential information for working with the MySQL Agent System.*
