#!/usr/bin/env python3
"""Test database connection and tools."""

import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_database_connection():
    """Test database connection and tools."""
    try:
        print("Testing database connection...")
        
        from src.tools.mysql_connection import mysql_connection
        from src.tools.mysql_tools import mysql_tools
        
        # Test connection
        print("Testing basic connection...")
        if mysql_connection.test_connection():
            print("✅ Database connection successful!")
        else:
            print("❌ Database connection failed!")
            return False
        
        # Test tools
        print("Testing MySQL tools...")
        
        # Test inspector tool
        inspector_tool = mysql_tools[2]  # MySQLInspectorTool
        result = inspector_tool._run()
        print(f"Inspector result: {result[:200]}...")
        
        # Test schema tool
        schema_tool = mysql_tools[1]  # MySQLSchemaTool
        result = schema_tool._run()
        print(f"Schema result: {result[:200]}...")
        
        print("✅ All database tests passed!")
        return True
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_database_connection()
    sys.exit(0 if success else 1)
