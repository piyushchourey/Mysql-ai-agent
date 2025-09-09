#!/usr/bin/env python3
"""Test complex query processing."""

import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def test_complex_query():
    """Test complex query processing."""
    try:
        print("Testing complex query processing...")
        
        from src.agents.mysql_agent import mysql_agent
        
        # Test a complex query about classrooms
        print("Testing classroom age query...")
        result = mysql_agent.process_query("What is the minimum and maximum age of classrooms?")
        
        print(f"Query processed: {result['query_processed']}")
        print(f"Answer: {result['answer']}")
        
        if result.get('error'):
            print(f"Error: {result['error']}")
        
        print("✅ Complex query test completed!")
        return True
        
    except Exception as e:
        print(f"❌ Complex query test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_complex_query()
    sys.exit(0 if success else 1)
