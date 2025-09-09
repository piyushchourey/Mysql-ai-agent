#!/usr/bin/env python3
"""Test script to verify all imports work correctly."""

import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_imports():
    """Test all critical imports."""
    try:
        print("Testing imports...")
        
        # Test utils imports
        from src.utils.config import config
        print("✓ Config import successful")
        
        from src.utils.logger import setup_logging, get_logger
        print("✓ Logger import successful")
        
        # Test tools imports
        from src.tools.query_validator import query_validator
        print("✓ Query validator import successful")
        
        from src.tools.mysql_connection import mysql_connection
        print("✓ MySQL connection import successful")
        
        from src.tools.mysql_tools import mysql_tools
        print("✓ MySQL tools import successful")
        
        # Test agents imports
        from src.agents.mysql_agent import mysql_agent
        print("✓ MySQL agent import successful")
        
        from src.agents.langgraph_agent import langgraph_mysql_agent
        print("✓ LangGraph agent import successful")
        
        # Test interfaces imports
        from src.interfaces.streamlit_app import main as streamlit_main
        print("✓ Streamlit app import successful")
        
        from src.interfaces.fastapi_app import app as fastapi_app
        print("✓ FastAPI app import successful")
        
        print("\n🎉 All imports successful! The system is ready to use.")
        return True
        
    except Exception as e:
        print(f"❌ Import error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_imports()
    sys.exit(0 if success else 1)
