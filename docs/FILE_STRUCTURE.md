# MySQL Agent System - File Structure

## 📁 Project Structure

```
mysqlAgent/
├── 📁 src/                          # Source code
│   ├── 📁 agents/                   # AI Agents
│   │   ├── 📄 mysql_agent.py        # Standard MySQL Agent
│   │   ├── 📄 langgraph_agent.py    # LangGraph Agent
│   │   └── 📄 __init__.py           # Package initialization
│   ├── 📁 tools/                    # Database Tools
│   │   ├── 📄 mysql_tools.py        # MySQL query tools
│   │   └── 📄 mysql_connection.py   # Database connection management
│   ├── 📁 interfaces/               # User Interfaces
│   │   ├── 📄 streamlit_app.py      # Web interface (Streamlit)
│   │   └── 📄 fastapi_app.py        # REST API interface
│   ├── 📁 utils/                    # Utility modules
│   │   ├── 📄 config.py             # Configuration management
│   │   └── 📄 logger.py             # Logging utilities
│   └── 📄 __init__.py               # Package initialization
├── 📁 docs/                         # Documentation
│   ├── 📄 README.md                 # Documentation index
│   ├── 📄 WORKFLOW_DOCUMENTATION.md # Complete system documentation
│   ├── 📄 FLOW_DIAGRAMS.md          # Visual flow diagrams
│   ├── 📄 QUICK_REFERENCE.md        # Quick start guide
│   └── 📄 FILE_STRUCTURE.md         # This file
├── 📁 tests/                        # Test files
│   ├── 📄 test_mysql_agent.py       # Standard agent tests
│   └── 📄 test_langgraph_agent.py   # LangGraph agent tests
├── 📁 logs/                         # Log files (generated)
│   └── 📄 mysql_agent.log           # Application logs
├── 📁 venv/                         # Virtual environment (generated)
├── 📄 requirements.txt              # Python dependencies
├── 📄 setup.py                      # Package setup
├── 📄 pyproject.toml                # Project configuration
├── 📄 .env.example                  # Environment variables template
├── 📄 .gitignore                    # Git ignore rules
└── 📄 README.md                     # Project main documentation
```

## 🔍 Key Files Explained

### Core Agent Files
- **`mysql_agent.py`**: Standard MySQL agent using LangChain AgentExecutor
- **`langgraph_agent.py`**: Advanced agent using LangGraph workflow management

### Tool Files
- **`mysql_tools.py`**: Database interaction tools (query, schema, inspector)
- **`mysql_connection.py`**: Database connection pooling and management

### Interface Files
- **`streamlit_app.py`**: Interactive web interface for users
- **`fastapi_app.py`**: REST API for programmatic access

### Utility Files
- **`config.py`**: Configuration management and environment variables
- **`logger.py`**: Structured logging with different levels

### Documentation Files
- **`WORKFLOW_DOCUMENTATION.md`**: Complete system documentation
- **`FLOW_DIAGRAMS.md`**: Visual diagrams and flowcharts
- **`QUICK_REFERENCE.md`**: Quick start and common patterns
- **`FILE_STRUCTURE.md`**: This file structure guide

## 🔄 Data Flow Through Files

```
User Input
    ↓
streamlit_app.py / fastapi_app.py
    ↓
mysql_agent.py / langgraph_agent.py
    ↓
mysql_tools.py
    ↓
mysql_connection.py
    ↓
MySQL Database
    ↓
Results back through the chain
```

## 📊 File Dependencies

### Agent Dependencies
```
mysql_agent.py
├── mysql_tools.py
├── mysql_connection.py
├── config.py
└── logger.py

langgraph_agent.py
├── mysql_tools.py
├── mysql_connection.py
├── config.py
└── logger.py
```

### Interface Dependencies
```
streamlit_app.py
├── mysql_agent.py
├── langgraph_agent.py
├── config.py
└── logger.py

fastapi_app.py
├── mysql_agent.py
├── langgraph_agent.py
├── config.py
└── logger.py
```

### Tool Dependencies
```
mysql_tools.py
├── mysql_connection.py
├── config.py
└── logger.py

mysql_connection.py
├── config.py
└── logger.py
```

## 🧪 Test Structure

```
tests/
├── test_mysql_agent.py
│   ├── test_process_query()
│   ├── test_connection()
│   └── test_error_handling()
└── test_langgraph_agent.py
    ├── test_workflow()
    ├── test_state_management()
    └── test_error_recovery()
```

## 📝 Configuration Files

### Environment Configuration
- **`.env.example`**: Template for environment variables
- **`config.py`**: Configuration management and defaults

### Package Configuration
- **`requirements.txt`**: Python package dependencies
- **`setup.py`**: Package installation configuration
- **`pyproject.toml`**: Modern Python project configuration

### Development Configuration
- **`.gitignore`**: Files to ignore in version control
- **`README.md`**: Project documentation and setup instructions

## 🔧 Development Workflow

### Adding New Features
1. **Create feature branch** from main
2. **Modify relevant files** in `src/` directory
3. **Add tests** in `tests/` directory
4. **Update documentation** in `docs/` directory
5. **Test thoroughly** before merging

### File Naming Conventions
- **Python files**: `snake_case.py`
- **Documentation**: `UPPERCASE_WITH_UNDERSCORES.md`
- **Test files**: `test_<module_name>.py`
- **Configuration**: `snake_case` or `UPPERCASE_WITH_UNDERSCORES`

### Import Structure
```python
# Standard imports
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# Local imports
from src.tools.mysql_tools import mysql_tools
from src.utils.config import config
from src.utils.logger import get_logger
```

## 📈 File Size Guidelines

### Source Files
- **Agent files**: 200-400 lines
- **Tool files**: 100-300 lines
- **Interface files**: 300-500 lines
- **Utility files**: 50-150 lines

### Documentation Files
- **Main documentation**: 500-1000 lines
- **Quick reference**: 200-400 lines
- **Flow diagrams**: 100-300 lines
- **File structure**: 100-200 lines

## 🔍 File Search Patterns

### Finding Code
```bash
# Find all Python files
find . -name "*.py" -type f

# Find specific function
grep -r "def process_query" src/

# Find imports
grep -r "from src" src/

# Find configuration
grep -r "DB_HOST" .
```

### Finding Documentation
```bash
# Find all markdown files
find . -name "*.md" -type f

# Find specific topic
grep -r "workflow" docs/

# Find code examples
grep -r "```python" docs/
```

---

*This file structure guide helps developers understand the organization and relationships between different components of the MySQL Agent System.*
