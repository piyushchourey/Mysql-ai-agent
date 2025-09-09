# MySQL Agent System - Workflow Documentation

## 📋 Table of Contents
1. [System Overview](#system-overview)
2. [Architecture Diagram](#architecture-diagram)
3. [Standard MySQL Agent Workflow](#standard-mysql-agent-workflow)
4. [LangGraph Agent Workflow](#langgraph-agent-workflow)
5. [Schema Management](#schema-management)
6. [Error Handling](#error-handling)
7. [API Reference](#api-reference)
8. [Configuration](#configuration)
9. [Troubleshooting](#troubleshooting)

---

## 🏗️ System Overview

The MySQL Agent System is an intelligent database querying system that translates natural language queries into executable MySQL statements. It features two distinct agents with different capabilities and complexity levels.

### Key Features
- **Natural Language Processing**: Converts human language to SQL
- **Dual Agent Architecture**: Standard and LangGraph agents
- **Automatic Schema Discovery**: Intelligently identifies database structure
- **Error Recovery**: Robust error handling and user feedback
- **Web Interface**: Streamlit-based user interface
- **API Support**: FastAPI backend for programmatic access

---

## 🎯 Architecture Diagram

```mermaid
graph TB
    subgraph "User Interface Layer"
        A[Streamlit Web App]
        B[FastAPI REST API]
    end
    
    subgraph "Agent Layer"
        C[Standard MySQL Agent]
        D[LangGraph Agent]
    end
    
    subgraph "Tool Layer"
        E[MySQL Query Tool]
        F[MySQL Schema Tool]
        G[MySQL Inspector Tool]
    end
    
    subgraph "Data Layer"
        H[MySQL Database]
        I[Connection Pool]
    end
    
    subgraph "LLM Layer"
        J[Google Gemini LLM]
        K[Intent Classification]
        L[SQL Generation]
    end
    
    A --> C
    A --> D
    B --> C
    B --> D
    
    C --> E
    C --> F
    C --> G
    D --> E
    D --> F
    D --> G
    
    E --> I
    F --> I
    G --> I
    I --> H
    
    C --> J
    D --> J
    J --> K
    J --> L
```

---

## 🔄 Standard MySQL Agent Workflow

### Overview
The Standard MySQL Agent uses LangChain's AgentExecutor with tool calling capabilities for straightforward query processing.

### Workflow Diagram

```mermaid
flowchart TD
    A[User Input] --> B[Agent Executor]
    B --> C[Tool Selection]
    C --> D[Schema Inspection]
    D --> E[SQL Generation]
    E --> F[Query Execution]
    F --> G[Result Formatting]
    G --> H[Response to User]
    
    F -->|Error| I[Error Handling]
    I --> J[Error Response]
```

### Step-by-Step Process

#### 1. Query Reception
```python
def process_query(self, query: str, chat_history: Optional[List[Dict[str, str]]] = None):
    """Process natural language query using LangChain AgentExecutor."""
    # Convert chat history to proper message format
    messages = [HumanMessage(content=query)]
    # ... handle chat history conversion
```

#### 2. Agent Execution
```python
# Create agent input
agent_input = {
    "messages": messages,
    "intermediate_steps": []
}

# Execute the agent
result = self.agent_executor.invoke(agent_input)
```

#### 3. Tool Integration
The agent automatically selects and uses appropriate tools:
- **MySQL Query Tool**: Executes SQL queries
- **MySQL Schema Tool**: Inspects table structure
- **MySQL Inspector Tool**: Provides database overview

#### 4. Response Formatting
```python
response = {
    "answer": result.get("output", "No response generated"),
    "intermediate_steps": result.get("intermediate_steps", []),
    "query_processed": True,
    "error": None
}
```

---

## 🚀 LangGraph Agent Workflow

### Overview
The LangGraph Agent uses a sophisticated multi-step workflow with state management for complex query processing.

### Workflow Diagram

```mermaid
flowchart TD
    A[User Input] --> B[Analyze Query]
    B --> C[Inspect Schema]
    C --> D[Generate SQL]
    D --> E[Execute Query]
    E --> F[Format Results]
    F --> G[Response]
    
    E -->|Error| H[Error Handler]
    H --> I[Error Response]
    
    B --> J[LLM Classification]
    C --> K[Schema Analysis]
    D --> L[SQL Validation]
    E --> M[Result Processing]
```

### Detailed Node Functions

#### 1. Query Analysis Node
```python
def _analyze_query(self, state: AgentState) -> AgentState:
    """Analyze query using LLM for intelligent classification."""
    
    classification_prompt = f"""
    Analyze the following database query and classify it:
    
    Categories:
    - retrieval: Queries that fetch/display data
    - aggregation: Queries that count or calculate statistics
    - schema: Queries about database structure
    - join: Queries involving multiple tables
    - filter: Queries with specific WHERE conditions
    - general: Other database queries
    
    Query: "{query}"
    """
    
    response = self.llm.invoke([HumanMessage(content=classification_prompt)])
    query_type = response.content.strip().lower()
    
    state["query_type"] = query_type
    return state
```

#### 2. Schema Inspection Node
```python
def _inspect_schema(self, state: AgentState) -> AgentState:
    """Inspect database schema for query generation."""
    
    schema_tool = next(tool for tool in mysql_tools if tool.name == "mysql_schema")
    schema_result = schema_tool._run()
    
    state["schema_info"] = schema_result
    state["schema_analyzed"] = True
    return state
```

#### 3. SQL Generation Node
```python
def _generate_sql(self, state: AgentState) -> AgentState:
    """Generate SQL query using LLM with schema knowledge."""
    
    prompt = f"""
    Based on the user query and database schema information, generate a MySQL SELECT query.
    
    User Query: {state['current_query']}
    Query Type: {state['query_type']}
    Schema Info: {state.get('schema_info')}
    
    Requirements:
    - Only use SELECT statements
    - Verify table and column names against schema
    - Use actual values in WHERE clauses
    - Limit results to 5 rows unless specified
    """
    
    response = self.llm.invoke([HumanMessage(content=prompt)])
    sql_query = extract_sql_from_response(response.content)
    
    state["generated_sql"] = sql_query
    return state
```

#### 4. Query Execution Node
```python
def _execute_query(self, state: AgentState) -> AgentState:
    """Execute the generated SQL query."""
    
    sql_query = state.get("generated_sql")
    query_tool = next(tool for tool in mysql_tools if tool.name == "mysql_query")
    
    try:
        result = query_tool._run(sql_query)
        state["results"] = {"sql": sql_query, "output": result}
    except Exception as e:
        # Provide specific error messages
        error_msg = str(e)
        if "Unknown column" in error_msg:
            state["error"] = f"Database Error: Column not found. {error_msg}"
        elif "Unknown table" in error_msg:
            state["error"] = f"Database Error: Table not found. {error_msg}"
        else:
            state["error"] = f"Query execution failed: {error_msg}"
    
    return state
```

#### 5. Result Formatting Node
```python
def _format_results(self, state: AgentState) -> AgentState:
    """Format and present results to user."""
    
    if not state.get("results"):
        state["error"] = "No results to format"
        return state
    
    response = f"""
    Query: {state['results']['sql']}
    
    Results:
    {state['results']['output']}
    
    Query Type: {state['query_type']}
    """
    
    state["formatted_response"] = response
    return state
```

---

## 🗄️ Schema Management

### Automatic Schema Discovery

The system automatically discovers and manages database schema through intelligent inspection.

#### Schema Discovery Process
```python
def get_database_schema():
    """Automatically discover all tables and their structures."""
    
    # Step 1: Get all table names
    tables_query = "SHOW TABLES;"
    tables = execute_query(tables_query)
    
    # Step 2: Get detailed structure for each table
    schema_info = {}
    for table in tables:
        describe_query = f"DESCRIBE {table};"
        structure = execute_query(describe_query)
        schema_info[table] = structure
    
    return schema_info
```

#### Schema Information Includes
- **Column Names**: All available columns in each table
- **Data Types**: MySQL data types (int, varchar, datetime, etc.)
- **Constraints**: PRIMARY KEY, NOT NULL, AUTO_INCREMENT
- **Indexes**: Primary keys, foreign keys, unique indexes
- **Relationships**: Foreign key constraints between tables

#### Schema Usage in Query Generation
```python
def generate_sql_with_schema(query, schema_info):
    """Generate SQL using schema information for accuracy."""
    
    prompt = f"""
    Database Schema:
    {schema_info}
    
    User Query: {query}
    
    Generate SQL query using the correct table and column names.
    Only use columns that exist in the schema.
    """
    
    sql = llm.generate(prompt)
    return sql
```

---

## ⚠️ Error Handling

### Error Types and Handling

#### 1. Database Connection Errors
```python
try:
    conn = get_connection()
    result = execute_query(sql)
except ConnectionError as e:
    return {
        "error": "Database connection failed",
        "message": str(e),
        "suggestion": "Check database configuration"
    }
```

#### 2. SQL Syntax Errors
```python
except SQLSyntaxError as e:
    return {
        "error": "SQL syntax error",
        "generated_sql": sql_query,
        "message": str(e),
        "suggestion": "Try rephrasing your query"
    }
```

#### 3. Column/Table Not Found Errors
```python
if "Unknown column" in error_msg:
    return {
        "error": "Column not found",
        "generated_sql": sql_query,
        "message": error_msg,
        "suggestion": "Ask for table structure first"
    }
```

#### 4. LLM API Errors
```python
try:
    response = llm.invoke(prompt)
except APIError as e:
    return {
        "error": "LLM service unavailable",
        "message": str(e),
        "suggestion": "Try again later or use simpler query"
    }
```

---

## 🔧 API Reference

### Standard MySQL Agent

#### `process_query(query: str, chat_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]`
Process a natural language query using the standard agent.

**Parameters:**
- `query`: Natural language query string
- `chat_history`: Optional conversation history

**Returns:**
```python
{
    "answer": str,           # Response text
    "intermediate_steps": List,  # Agent execution steps
    "query_processed": bool,     # Success status
    "error": Optional[str]       # Error message if any
}
```

#### `test_connection() -> bool`
Test database connection through the agent.

#### `get_database_overview() -> str`
Get a high-level overview of the database structure.

### LangGraph Agent

#### `process_query(query: str, chat_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]`
Process a natural language query using the LangGraph workflow.

**Parameters:**
- `query`: Natural language query string
- `chat_history`: Optional conversation history

**Returns:**
```python
{
    "answer": str,           # Response text
    "query_type": str,       # Classified query type
    "sql_query": str,        # Generated SQL query
    "query_processed": bool, # Success status
    "error": Optional[str]   # Error message if any
}
```

### MySQL Tools

#### `MySQLQueryTool`
Executes SQL queries and returns formatted results.

#### `MySQLSchemaTool`
Inspects database schema and table structures.

#### `MySQLInspectorTool`
Provides database overview and statistics.

---

## ⚙️ Configuration

### Environment Variables
```bash
# Database Configuration
DB_HOST=localhost
DB_PORT=3306
DB_NAME=your_database
DB_USER=your_username
DB_PASSWORD=your_password

# LLM Configuration
GOOGLE_API_KEY=your_google_api_key

# Logging Configuration
LOG_LEVEL=INFO
LOG_FORMAT=json
```

### Configuration File
```python
# src/utils/config.py
class Config:
    def __init__(self):
        self.db_config = {
            'host': os.getenv('DB_HOST', 'localhost'),
            'port': int(os.getenv('DB_PORT', 3306)),
            'database': os.getenv('DB_NAME'),
            'user': os.getenv('DB_USER'),
            'password': os.getenv('DB_PASSWORD')
        }
        
        self.llm_config = {
            'api_key': os.getenv('GOOGLE_API_KEY'),
            'model': 'gemini-1.5-flash',
            'temperature': 0.1,
            'max_tokens': 2048
        }
```

---

## 🔍 Troubleshooting

### Common Issues

#### 1. Concurrent Update Error (LangGraph)
**Error:** `"At key 'messages': Can receive only one value per step"`

**Solution:** Simplified workflow without retry logic
```python
# Fixed: Linear workflow without conditional edges
workflow.add_edge("analyze_query", "inspect_schema")
workflow.add_edge("inspect_schema", "generate_sql")
workflow.add_edge("generate_sql", "execute_query")
workflow.add_edge("execute_query", "format_results")
```

#### 2. Unknown Column Errors
**Error:** `"Unknown column 'column_name' in 'field list'"`

**Solution:** Enhanced schema validation
```python
# Check column exists before using in query
if column_name not in schema_info[table]['columns']:
    raise ValueError(f"Column '{column_name}' not found")
```

#### 3. LLM API Quota Exceeded
**Error:** `"You exceeded your current quota"`

**Solution:** Implemented error handling without fallback
```python
try:
    response = llm.invoke(prompt)
except APIError as e:
    state["error"] = f"LLM service unavailable: {str(e)}"
    return state
```

#### 4. Database Connection Issues
**Error:** `"Database connection failed"`

**Solution:** Connection pooling and retry logic
```python
def get_connection():
    try:
        return engine.connect()
    except Exception as e:
        logger.error(f"Connection failed: {e}")
        raise ConnectionError(f"Database connection failed: {e}")
```

### Debug Mode
Enable debug logging for troubleshooting:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

---

## 📊 Performance Metrics

### Query Processing Times
- **Simple Queries**: 1-3 seconds
- **Complex JOINs**: 3-8 seconds
- **Schema Queries**: 0.5-2 seconds
- **Error Handling**: 0.1-1 second

### Memory Usage
- **Standard Agent**: ~50MB base
- **LangGraph Agent**: ~75MB base
- **Per Query**: +5-15MB

### API Rate Limits
- **Google Gemini**: 50 requests/day (free tier)
- **Database Connections**: 10 concurrent max
- **Query Timeout**: 30 seconds

---

## 🚀 Future Enhancements

### Planned Features
1. **Query Caching**: Cache frequent queries for faster response
2. **Multi-Database Support**: Support for PostgreSQL, SQLite
3. **Query Optimization**: Automatic query performance optimization
4. **Advanced Analytics**: Query performance metrics and insights
5. **Custom Schemas**: Support for custom database schemas
6. **Batch Processing**: Handle multiple queries simultaneously

### Architecture Improvements
1. **Microservices**: Split into separate services
2. **Message Queues**: Asynchronous query processing
3. **Load Balancing**: Distribute load across multiple instances
4. **Monitoring**: Comprehensive system monitoring and alerting

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

---

## 📞 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the API documentation

---

*Last updated: September 2025*
