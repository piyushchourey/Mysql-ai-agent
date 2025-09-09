"""Tests for the query validator module."""

import pytest
from src.tools.query_validator import QueryValidator
from src.utils.exceptions import QueryValidationError


class TestQueryValidator:
    """Test cases for QueryValidator class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.validator = QueryValidator()
    
    def test_valid_select_query(self):
        """Test validation of valid SELECT queries."""
        valid_queries = [
            "SELECT * FROM users",
            "SELECT id, name FROM users WHERE age > 18",
            "SELECT COUNT(*) FROM orders",
            "SELECT u.name, o.total FROM users u JOIN orders o ON u.id = o.user_id"
        ]
        
        for query in valid_queries:
            is_valid, error_msg = self.validator.validate_query(query)
            assert is_valid, f"Query should be valid: {query}. Error: {error_msg}"
    
    def test_invalid_dml_queries(self):
        """Test rejection of DML queries."""
        invalid_queries = [
            "INSERT INTO users (name) VALUES ('John')",
            "UPDATE users SET name = 'Jane' WHERE id = 1",
            "DELETE FROM users WHERE id = 1",
            "DROP TABLE users",
            "CREATE TABLE test (id INT)",
            "ALTER TABLE users ADD COLUMN email VARCHAR(255)"
        ]
        
        for query in invalid_queries:
            is_valid, error_msg = self.validator.validate_query(query)
            assert not is_valid, f"Query should be invalid: {query}"
            assert "Forbidden operation" in error_msg or "must start with" in error_msg
    
    def test_query_length_validation(self):
        """Test query length validation."""
        # Create a very long query
        long_query = "SELECT * FROM users " + "WHERE id > 0 " * 200
        
        is_valid, error_msg = self.validator.validate_query(long_query)
        assert not is_valid
        assert "exceeds maximum length" in error_msg
    
    def test_empty_query(self):
        """Test empty query validation."""
        is_valid, error_msg = self.validator.validate_query("")
        assert not is_valid
        assert "Empty query" in error_msg
        
        is_valid, error_msg = self.validator.validate_query("   ")
        assert not is_valid
        assert "Empty query" in error_msg
    
    def test_sql_injection_patterns(self):
        """Test detection of SQL injection patterns."""
        injection_queries = [
            "SELECT * FROM users; DROP TABLE users;",
            "SELECT * FROM users UNION SELECT * FROM passwords",
            "SELECT * FROM users -- DROP TABLE users",
            "SELECT * FROM users /* DROP TABLE users */",
            "SELECT * FROM users; EXEC xp_cmdshell('del *.*')"
        ]
        
        for query in injection_queries:
            is_valid, error_msg = self.validator.validate_query(query)
            assert not is_valid, f"Query should be invalid: {query}"
            assert "malicious pattern" in error_msg or "Forbidden operation" in error_msg
    
    def test_balanced_parentheses(self):
        """Test parentheses balancing validation."""
        unbalanced_queries = [
            "SELECT * FROM users WHERE (id > 0",
            "SELECT * FROM users WHERE id > 0)",
            "SELECT * FROM users WHERE ((id > 0)",
            "SELECT * FROM users WHERE (id > 0))"
        ]
        
        for query in unbalanced_queries:
            is_valid, error_msg = self.validator.validate_query(query)
            assert not is_valid, f"Query should be invalid: {query}"
            assert "Unbalanced parentheses" in error_msg
    
    def test_sanitize_query(self):
        """Test query sanitization."""
        queries_with_comments = [
            "SELECT * FROM users -- This is a comment",
            "SELECT * FROM users /* This is a comment */",
            "SELECT * FROM users   -- Comment\nWHERE id > 0"
        ]
        
        for query in queries_with_comments:
            sanitized = self.validator.sanitize_query(query)
            assert "--" not in sanitized
            assert "/*" not in sanitized
            assert "*/" not in sanitized
    
    def test_extract_table_names(self):
        """Test table name extraction from queries."""
        query = "SELECT u.name, o.total FROM users u JOIN orders o ON u.id = o.user_id"
        table_names = self.validator.extract_table_names(query)
        
        assert "USERS" in table_names
        assert "ORDERS" in table_names
        assert len(table_names) == 2
    
    def test_validate_table_access(self):
        """Test table access validation."""
        query = "SELECT * FROM users"
        available_tables = ["users", "orders", "products"]
        
        is_valid, error_msg = self.validator.validate_table_access(query, available_tables)
        assert is_valid
        
        # Test with non-existent table
        query = "SELECT * FROM non_existent_table"
        is_valid, error_msg = self.validator.validate_table_access(query, available_tables)
        assert not is_valid
        assert "not found" in error_msg
    
    def test_get_query_analysis(self):
        """Test query analysis functionality."""
        query = "SELECT id, name FROM users WHERE age > 18 ORDER BY name LIMIT 5"
        analysis = self.validator.get_query_analysis(query)
        
        assert analysis["is_valid"] is True
        assert analysis["query_length"] == len(query)
        assert "USERS" in analysis["table_names"]
        assert analysis["operation_type"] == "SELECT"
        assert analysis["has_where_clause"] is True
        assert analysis["has_order_by"] is True
        assert analysis["has_limit"] is True
        assert analysis["estimated_complexity"] in ["Simple", "Medium", "Complex"]
    
    def test_estimate_complexity(self):
        """Test query complexity estimation."""
        simple_query = "SELECT * FROM users"
        medium_query = "SELECT u.name, o.total FROM users u JOIN orders o ON u.id = o.user_id WHERE o.date > '2023-01-01'"
        complex_query = "SELECT COUNT(*), AVG(total) FROM (SELECT u.name, SUM(o.total) as total FROM users u JOIN orders o ON u.id = o.user_id WHERE o.date > '2023-01-01' GROUP BY u.id) subquery"
        
        assert self.validator._estimate_complexity(simple_query) == "Simple"
        assert self.validator._estimate_complexity(medium_query) == "Medium"
        assert self.validator._estimate_complexity(complex_query) == "Complex"
