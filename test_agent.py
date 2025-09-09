#!/usr/bin/env python3
"""Test the MySQL agent functionality."""

import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_agent():
    """Test the MySQL agent."""
    try:
        print("Testing MySQL Agent...")
        
        from src.agents.mysql_agent import mysql_agent
        
        # Test a simple query
        print("Testing simple query...")
        result = mysql_agent.process_query("How many tables are in the database?")
        
        print(f"Query processed: {result['query_processed']}")
        print(f"Answer: {result['answer'][:200]}...")
        
        if result.get('error'):
            print(f"Error: {result['error']}")
        
        print("✅ Agent test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Agent test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_agent()
    sys.exit(0 if success else 1)
