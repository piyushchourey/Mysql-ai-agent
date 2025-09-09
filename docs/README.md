# MySQL Agent System - Documentation

Welcome to the MySQL Agent System documentation. This directory contains comprehensive documentation for understanding, using, and extending the system.

## 📚 Documentation Files

### Core Documentation
- **[WORKFLOW_DOCUMENTATION.md](WORKFLOW_DOCUMENTATION.md)** - Complete system documentation
  - System overview and architecture
  - Detailed workflow explanations
  - API reference
  - Configuration guide
  - Troubleshooting section

### Visual Guides
- **[FLOW_DIAGRAMS.md](FLOW_DIAGRAMS.md)** - Visual flow diagrams
  - System architecture diagrams
  - Workflow flowcharts
  - Process state diagrams
  - Error handling flows

### Quick Reference
- **[QUICK_REFERENCE.md](QUICK_REFERENCE.md)** - Quick start guide
  - Installation and setup
  - Common usage patterns
  - API examples
  - Troubleshooting checklist

### Project Structure
- **[FILE_STRUCTURE.md](FILE_STRUCTURE.md)** - File organization guide
  - Complete project structure
  - File dependencies
  - Development workflow
  - Naming conventions

## 🚀 Getting Started

1. **New to the system?** Start with [QUICK_REFERENCE.md](QUICK_REFERENCE.md)
2. **Need detailed understanding?** Read [WORKFLOW_DOCUMENTATION.md](WORKFLOW_DOCUMENTATION.md)
3. **Want visual understanding?** Check [FLOW_DIAGRAMS.md](FLOW_DIAGRAMS.md)

## 🏗️ System Architecture Overview

The MySQL Agent System consists of two main agents:

### Standard MySQL Agent
- **Purpose**: Simple, linear query processing
- **Best For**: Basic queries and straightforward operations
- **Technology**: LangChain AgentExecutor with tool calling

### LangGraph Agent
- **Purpose**: Advanced, multi-step query processing
- **Best For**: Complex queries requiring sophisticated reasoning
- **Technology**: LangGraph with stateful workflow management

## 🔄 Key Workflows

### Query Processing Flow
1. **Input Reception**: User submits natural language query
2. **Intent Analysis**: LLM classifies query type and intent
3. **Schema Inspection**: System examines relevant database structure
4. **SQL Generation**: LLM creates appropriate SQL query
5. **Query Execution**: Database executes the generated SQL
6. **Result Formatting**: Results are formatted for user display

### Error Handling Flow
1. **Error Detection**: System identifies query execution errors
2. **Error Classification**: Errors are categorized by type
3. **User Feedback**: Clear, actionable error messages are provided
4. **Recovery Suggestions**: Users receive guidance on fixing issues

## 🛠️ Development

### Adding New Features
1. Review the [WORKFLOW_DOCUMENTATION.md](WORKFLOW_DOCUMENTATION.md) for system architecture
2. Check [QUICK_REFERENCE.md](QUICK_REFERENCE.md) for development patterns
3. Use [FLOW_DIAGRAMS.md](FLOW_DIAGRAMS.md) to understand data flow

### Testing
- Unit tests are located in the `tests/` directory
- Integration tests verify end-to-end functionality
- Performance tests ensure system scalability

## 📊 Monitoring and Maintenance

### Logging
- All system activities are logged with structured JSON format
- Log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
- Log files are rotated automatically

### Performance Metrics
- Query processing times
- Memory usage patterns
- API response times
- Database connection health

## 🔒 Security Considerations

### Input Validation
- All user inputs are validated before processing
- SQL injection prevention measures are in place
- Query complexity limits prevent resource exhaustion

### Database Security
- Read-only database access by default
- Connection pooling for efficient resource usage
- Query timeout mechanisms prevent long-running operations

## 📞 Support

### Getting Help
1. Check the troubleshooting sections in the documentation
2. Review error messages and logs
3. Test with simple queries to isolate issues
4. Create detailed issue reports with system information

### Contributing
1. Fork the repository
2. Create a feature branch
3. Make your changes with appropriate tests
4. Submit a pull request with detailed description

---

*This documentation is maintained alongside the codebase and updated with each release.*
