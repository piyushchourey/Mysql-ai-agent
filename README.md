# MySQL Agentic AI System

A sophisticated AI-powered system that translates natural language queries into MySQL database queries and executes them safely with read-only operations.

## 🚀 Features

- **Natural Language Processing**: Convert human language queries into SQL
- **Safe Query Execution**: Read-only operations with comprehensive security validation
- **Multiple Interfaces**: Web UI (Streamlit) and REST API (FastAPI)
- **Advanced AI Integration**: Powered by Google Gemini with LangChain and LangGraph
- **Database Schema Intelligence**: Automatic schema inspection and understanding
- **Error Handling**: Robust error recovery and user-friendly feedback
- **Security First**: Strict validation prevents data modification operations

## 📚 Documentation

- **[Complete Workflow Documentation](docs/WORKFLOW_DOCUMENTATION.md)** - Comprehensive system documentation with detailed workflows
- **[Flow Diagrams](docs/FLOW_DIAGRAMS.md)** - Visual diagrams of system architecture and processes
- **[Quick Reference Guide](docs/QUICK_REFERENCE.md)** - Quick start guide and common usage patterns

## 📋 Prerequisites

- Python 3.8 or higher
- MySQL Server 8.0 or higher
- Google API key for Gemini LLM
- Git (for version control)

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd mysqlAgent
```

### 2. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Environment Configuration

Copy the example environment file and configure your settings:

```bash
cp config.env.example .env
```

Edit `.env` with your configuration:

```env
# Database Configuration
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DATABASE=your_database

# LLM Configuration
GOOGLE_API_KEY=your_google_api_key
LLM_MODEL=gemini-pro
LLM_TEMPERATURE=0.1
LLM_MAX_TOKENS=2048

# Application Configuration
DEBUG=False
LOG_LEVEL=INFO
```

## 🚀 Quick Start

### Web Interface (Streamlit)

```bash
streamlit run src/interfaces/streamlit_app.py
```

Open your browser to `http://localhost:8501`

### API Server (FastAPI)

```bash
python -m src.interfaces.fastapi_app
```

API documentation available at `http://localhost:8000/docs`

### Command Line Usage

```python
from src.agents.mysql_agent import mysql_agent

# Process a query
result = mysql_agent.process_query("Show me all users who registered last month")
print(result["answer"])
```

## 📖 Usage Examples

### Web Interface

1. **Start the Streamlit app**:
   ```bash
   streamlit run src/interfaces/streamlit_app.py
   ```

2. **Ask questions in natural language**:
   - "Show me all tables in the database"
   - "List the first 5 users ordered by registration date"
   - "How many records are in the users table?"
   - "Find all orders from last week"

### API Usage

#### Health Check

```bash
curl http://localhost:8000/health
```

#### Process Query

```bash
curl -X POST "http://localhost:8000/query" \
     -H "Content-Type: application/json" \
     -d '{"query": "Show me all users", "agent_type": "standard"}'
```

#### Get Database Info

```bash
curl http://localhost:8000/database/info
```

### Python Integration

```python
from src.agents.mysql_agent import mysql_agent

# Basic query processing
result = mysql_agent.process_query("How many users do we have?")
print(f"Answer: {result['answer']}")
print(f"SQL Used: {result.get('sql_query', 'N/A')}")

# With conversation history
chat_history = [
    {"role": "user", "content": "Show me the users table structure"},
    {"role": "assistant", "content": "Here's the users table structure..."}
]

result = mysql_agent.process_query(
    "Now show me the first 3 users", 
    chat_history=chat_history
)
```

## 🏗️ Architecture

### System Components

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Human User    │───▶│   LLM Agent     │───▶│  MySQL Database │
│                 │    │                 │    │                 │
│ Natural Language│    │ Query Generator │    │   Data Storage  │
│    Input        │    │ & Executor      │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       ▲
         │                       │                       │
         ▼                       ▼                       │
┌─────────────────┐    ┌─────────────────┐              │
│   User Interface│    │   LangChain     │              │
│                 │    │   Framework     │              │
│ Web/CLI/API     │    │                 │              │
└─────────────────┘    └─────────────────┘              │
                                │                       │
                                ▼                       │
                       ┌─────────────────┐              │
                       │   MySQL Tools   │──────────────┘
                       │                 │
                       │ Query Executor  │
                       │ Schema Inspector│
                       │ Result Formatter│
                       └─────────────────┘
```

### Key Components

1. **LLM Agent**: Processes natural language and generates SQL
2. **MySQL Tools**: Safe database interaction tools
3. **Query Validator**: Security and compliance validation
4. **Web Interface**: Streamlit-based user interface
5. **API Interface**: FastAPI-based REST API
6. **Error Handler**: Comprehensive error management

## 🔧 Configuration

### Database Configuration

```yaml
database:
  connection_pool_size: 10
  max_overflow: 20
  pool_timeout: 30
  pool_recycle: 3600
```

### LLM Configuration

```yaml
llm:
  model: "gemini-pro"
  temperature: 0.1
  max_tokens: 2048
  max_retries: 3
```

### Security Configuration

```yaml
security:
  allowed_operations: ["SELECT"]
  forbidden_keywords: ["INSERT", "UPDATE", "DELETE", "DROP"]
  max_query_length: 1000
  query_timeout: 30
```

## 🧪 Testing

### Run All Tests

```bash
pytest
```

### Run Specific Test Categories

```bash
# Unit tests only
pytest -m unit

# Integration tests
pytest -m integration

# Database tests (requires DB connection)
pytest -m database
```

### Test Coverage

```bash
pytest --cov=src --cov-report=html
```

## 📚 API Documentation

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information |
| GET | `/health` | Health check |
| POST | `/query` | Process natural language query |
| GET | `/database/info` | Get database information |
| GET | `/database/tables` | List database tables |
| GET | `/database/schema/{table}` | Get table schema |
| POST | `/query/validate` | Validate SQL query |

### Query Request Format

```json
{
  "query": "Show me all users",
  "agent_type": "standard",
  "chat_history": []
}
```

### Query Response Format

```json
{
  "answer": "Here are the users...",
  "sql_query": "SELECT * FROM users LIMIT 5",
  "query_type": "retrieval",
  "processing_time": 1.23,
  "query_processed": true,
  "error": null
}
```

## 🔒 Security Features

- **Read-Only Operations**: Only SELECT queries are allowed
- **Query Validation**: Comprehensive security checks
- **SQL Injection Prevention**: Parameterized queries and validation
- **Access Control**: Database user permissions
- **Audit Logging**: All operations are logged

## 🚨 Error Handling

The system includes comprehensive error handling:

- **Connection Errors**: Database connectivity issues
- **Query Errors**: SQL syntax and execution errors
- **Validation Errors**: Security constraint violations
- **LLM Errors**: AI model failures
- **Configuration Errors**: Missing or invalid settings

## 📊 Monitoring and Logging

### Log Levels

- **INFO**: General information
- **WARNING**: Potential issues
- **ERROR**: Error conditions
- **DEBUG**: Detailed debugging information

### Log Files

- `logs/mysql_agent.log`: Main application log
- Structured JSON logging for easy parsing

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Run the test suite
6. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:

1. Check the documentation
2. Review the issue tracker
3. Create a new issue with detailed information

## 🔄 Version History

- **v1.0.0**: Initial release with core functionality
  - Natural language to SQL translation
  - Web and API interfaces
  - Security validation
  - Error handling

## 🎯 Roadmap

- [ ] Support for additional database types
- [ ] Advanced query optimization
- [ ] User authentication and authorization
- [ ] Query performance analytics
- [ ] Custom query templates
- [ ] Multi-language support

---

**⚠️ Important Security Note**: This system is designed for read-only operations. Never use it with database credentials that have write permissions unless you fully understand the security implications.
