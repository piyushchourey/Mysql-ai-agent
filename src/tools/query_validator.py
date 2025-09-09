"""Query validation and security for MySQL operations."""

import re
from typing import List, Tuple, Dict, Any
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.config import config
from src.utils.logger import get_logger

logger = get_logger(__name__)


class QueryValidator:
    """Validates MySQL queries for security and compliance."""
    
    def __init__(self):
        """Initialize query validator with security configuration."""
        self.security_config = config.get_security_config()
        self.allowed_operations = self.security_config['allowed_operations']
        self.forbidden_keywords = self.security_config['forbidden_keywords']
        self.max_query_length = self.security_config['max_query_length']
    
    def validate_query(self, query: str) -> Tuple[bool, str]:
        """
        Validate a MySQL query for security and compliance.
        
        Args:
            query: The SQL query to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not query or not query.strip():
            return False, "Empty query provided"
        
        query = query.strip()
        
        # Check query length
        if len(query) > self.max_query_length:
            return False, f"Query exceeds maximum length of {self.max_query_length} characters"
        
        # Check for forbidden keywords (case-insensitive)
        query_upper = query.upper()
        for keyword in self.forbidden_keywords:
            if keyword.upper() in query_upper:
                return False, f"Forbidden operation detected: {keyword}"
        
        # Check if query starts with allowed operation
        first_word = query_upper.split()[0] if query_upper.split() else ""
        if first_word not in [op.upper() for op in self.allowed_operations]:
            return False, f"Query must start with one of: {', '.join(self.allowed_operations)}"
        
        # Check for SQL injection patterns
        injection_patterns = [
            r';\s*(DROP|DELETE|INSERT|UPDATE|CREATE|ALTER)',
            r'UNION\s+SELECT',
            r'--\s*$',
            r'/\*.*\*/',
            r'EXEC\s*\(',
            r'EXECUTE\s*\(',
            r'xp_cmdshell',
            r'sp_executesql'
        ]
        
        for pattern in injection_patterns:
            if re.search(pattern, query_upper, re.IGNORECASE):
                return False, f"Potentially malicious pattern detected: {pattern}"
        
        # Check for balanced parentheses
        if not self._check_balanced_parentheses(query):
            return False, "Unbalanced parentheses in query"
        
        # Check for semicolon at end (optional but recommended)
        if not query.endswith(';'):
            query += ';'
        
        return True, ""
    
    def _check_balanced_parentheses(self, query: str) -> bool:
        """Check if parentheses are balanced in the query."""
        count = 0
        for char in query:
            if char == '(':
                count += 1
            elif char == ')':
                count -= 1
                if count < 0:
                    return False
        return count == 0
    
    def sanitize_query(self, query: str) -> str:
        """
        Sanitize a query by removing potentially dangerous elements.
        
        Args:
            query: The SQL query to sanitize
            
        Returns:
            Sanitized query string
        """
        # Remove comments
        query = re.sub(r'--.*$', '', query, flags=re.MULTILINE)
        query = re.sub(r'/\*.*?\*/', '', query, flags=re.DOTALL)
        
        # Remove extra whitespace
        query = ' '.join(query.split())
        
        # Ensure query ends with semicolon
        if not query.endswith(';'):
            query += ';'
        
        return query
    
    def extract_table_names(self, query: str) -> List[str]:
        """
        Extract table names from a SELECT query.
        
        Args:
            query: The SQL query
            
        Returns:
            List of table names found in the query
        """
        # Simple regex to find table names in FROM and JOIN clauses
        table_pattern = r'(?:FROM|JOIN)\s+([a-zA-Z_][a-zA-Z0-9_]*)'
        matches = re.findall(table_pattern, query.upper())
        return list(set(matches))
    
    def validate_table_access(self, query: str, available_tables: List[str]) -> Tuple[bool, str]:
        """
        Validate that the query only references available tables.
        
        Args:
            query: The SQL query
            available_tables: List of available table names
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        table_names = self.extract_table_names(query)
        available_tables_upper = [t.upper() for t in available_tables]
        
        for table in table_names:
            if table not in available_tables_upper:
                return False, f"Table '{table}' not found in available tables"
        
        return True, ""
    
    def get_query_analysis(self, query: str) -> Dict[str, Any]:
        """
        Analyze a query and return detailed information.
        
        Args:
            query: The SQL query to analyze
            
        Returns:
            Dictionary with query analysis results
        """
        is_valid, error_msg = self.validate_query(query)
        
        analysis = {
            'is_valid': is_valid,
            'error_message': error_msg,
            'query_length': len(query),
            'table_names': self.extract_table_names(query),
            'operation_type': query.strip().upper().split()[0] if query.strip() else None,
            'has_where_clause': 'WHERE' in query.upper(),
            'has_order_by': 'ORDER BY' in query.upper(),
            'has_limit': 'LIMIT' in query.upper(),
            'estimated_complexity': self._estimate_complexity(query)
        }
        
        return analysis
    
    def _estimate_complexity(self, query: str) -> str:
        """Estimate query complexity based on various factors."""
        query_upper = query.upper()
        
        complexity_score = 0
        
        # Count JOINs
        complexity_score += query_upper.count('JOIN')
        
        # Count subqueries
        complexity_score += query_upper.count('(SELECT')
        
        # Count aggregate functions
        aggregate_functions = ['COUNT', 'SUM', 'AVG', 'MIN', 'MAX', 'GROUP_CONCAT']
        for func in aggregate_functions:
            complexity_score += query_upper.count(func)
        
        # Count WHERE conditions
        where_count = len(re.findall(r'AND|OR', query_upper))
        complexity_score += where_count
        
        if complexity_score == 0:
            return "Simple"
        elif complexity_score <= 3:
            return "Medium"
        else:
            return "Complex"


# Global validator instance
query_validator = QueryValidator()
