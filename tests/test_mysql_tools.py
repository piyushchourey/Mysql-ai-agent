"""Tests for MySQL tools module."""

import pytest
from unittest.mock import Mock, patch, MagicMock
from src.tools.mysql_tools import MySQLQueryTool, MySQLSchemaTool, MySQLInspectorTool
from src.utils.exceptions import QueryExecutionError, DatabaseConnectionError


class TestMySQLQueryTool:
    """Test cases for MySQLQueryTool class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.tool = MySQLQueryTool()
    
    @patch('src.tools.mysql_tools.query_validator')
    @patch('src.tools.mysql_tools.mysql_connection')
    def test_valid_query_execution(self, mock_connection, mock_validator):
        """Test execution of valid queries."""
        # Mock validator
        mock_validator.validate_query.return_value = (True, "")
        mock_validator.sanitize_query.return_value = "SELECT * FROM users"
        
        # Mock database connection and result
        mock_conn = Mock()
        mock_result = Mock()
        mock_result.fetchall.return_value = [("1", "John"), ("2", "Jane")]
        mock_result.keys.return_value = ["id", "name"]
        mock_conn.execute.return_value = mock_result
        mock_connection.get_connection.return_value.__enter__.return_value = mock_conn
        
        # Execute query
        result = self.tool._run("SELECT * FROM users")
        
        # Verify results
        assert "Query Results:" in result
        assert "John" in result
        assert "Jane" in result
        mock_validator.validate_query.assert_called_once()
        mock_validator.sanitize_query.assert_called_once()
    
    @patch('src.tools.mysql_tools.query_validator')
    def test_invalid_query_rejection(self, mock_validator):
        """Test rejection of invalid queries."""
        # Mock validator to return invalid
        mock_validator.validate_query.return_value = (False, "Forbidden operation detected: INSERT")
        
        # Execute query
        result = self.tool._run("INSERT INTO users VALUES (1, 'John')")
        
        # Verify rejection
        assert "Query validation failed" in result
        assert "Forbidden operation detected" in result
        mock_validator.validate_query.assert_called_once()
    
    @patch('src.tools.mysql_tools.query_validator')
    @patch('src.tools.mysql_tools.mysql_connection')
    def test_query_execution_error(self, mock_connection, mock_validator):
        """Test handling of query execution errors."""
        # Mock validator
        mock_validator.validate_query.return_value = (True, "")
        mock_validator.sanitize_query.return_value = "SELECT * FROM non_existent_table"
        
        # Mock database connection to raise exception
        mock_connection.get_connection.return_value.__enter__.side_effect = Exception("Table doesn't exist")
        
        # Execute query
        result = self.tool._run("SELECT * FROM non_existent_table")
        
        # Verify error handling
        assert "Query execution failed" in result
        assert "Table doesn't exist" in result
    
    @patch('src.tools.mysql_tools.query_validator')
    @patch('src.tools.mysql_tools.mysql_connection')
    def test_empty_results(self, mock_connection, mock_validator):
        """Test handling of empty query results."""
        # Mock validator
        mock_validator.validate_query.return_value = (True, "")
        mock_validator.sanitize_query.return_value = "SELECT * FROM users WHERE id > 1000"
        
        # Mock database connection with empty results
        mock_conn = Mock()
        mock_result = Mock()
        mock_result.fetchall.return_value = []
        mock_result.keys.return_value = ["id", "name"]
        mock_conn.execute.return_value = mock_result
        mock_connection.get_connection.return_value.__enter__.return_value = mock_conn
        
        # Execute query
        result = self.tool._run("SELECT * FROM users WHERE id > 1000")
        
        # Verify empty results handling
        assert "No results found" in result


class TestMySQLSchemaTool:
    """Test cases for MySQLSchemaTool class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.tool = MySQLSchemaTool()
    
    @patch('src.tools.mysql_tools.mysql_connection')
    def test_list_tables(self, mock_connection):
        """Test listing database tables."""
        # Mock database connection
        mock_conn = Mock()
        
        # Mock SHOW TABLES result
        mock_tables_result = Mock()
        mock_tables_result.fetchall.return_value = [("users",), ("orders",), ("products",)]
        mock_conn.execute.return_value = mock_tables_result
        
        # Mock COUNT queries
        mock_count_results = [Mock(), Mock(), Mock()]
        for i, mock_result in enumerate(mock_count_results):
            mock_result.fetchone.return_value = (i * 10,)
        
        mock_conn.execute.side_effect = [
            mock_tables_result,  # SHOW TABLES
            mock_count_results[0],  # COUNT for users
            mock_count_results[1],  # COUNT for orders
            mock_count_results[2],  # COUNT for products
            Mock()  # TABLE_COMMENT queries
        ]
        
        mock_connection.get_connection.return_value.__enter__.return_value = mock_conn
        
        # Execute tool
        result = self.tool._run()
        
        # Verify results
        assert "Database Tables:" in result
        assert "users" in result
        assert "orders" in result
        assert "products" in result
    
    @patch('src.tools.mysql_tools.mysql_connection')
    def test_get_table_schema(self, mock_connection):
        """Test getting table schema."""
        # Mock database connection
        mock_conn = Mock()
        
        # Mock DESCRIBE result
        mock_describe_result = Mock()
        mock_describe_result.fetchall.return_value = [
            ("id", "int", "NO", "PRI", None, "auto_increment"),
            ("name", "varchar(255)", "NO", "", None, ""),
            ("email", "varchar(255)", "YES", "", None, "")
        ]
        
        # Mock SHOW INDEX result
        mock_index_result = Mock()
        mock_index_result.fetchall.return_value = [
            ("users", 0, "PRIMARY", 1, "id", "A", 0, None, None, "", "BTREE", "", "", "YES")
        ]
        
        mock_conn.execute.side_effect = [mock_describe_result, mock_index_result]
        mock_connection.get_connection.return_value.__enter__.return_value = mock_conn
        
        # Execute tool
        result = self.tool._run("users")
        
        # Verify results
        assert "Table Schema: users" in result
        assert "id: int" in result
        assert "name: varchar(255)" in result
        assert "email: varchar(255)" in result
    
    @patch('src.tools.mysql_tools.mysql_connection')
    def test_schema_error_handling(self, mock_connection):
        """Test error handling in schema operations."""
        # Mock database connection to raise exception
        mock_connection.get_connection.return_value.__enter__.side_effect = Exception("Connection failed")
        
        # Execute tool
        result = self.tool._run()
        
        # Verify error handling
        assert "Schema inspection failed" in result
        assert "Connection failed" in result


class TestMySQLInspectorTool:
    """Test cases for MySQLInspectorTool class."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.tool = MySQLInspectorTool()
    
    @patch('src.tools.mysql_tools.mysql_connection')
    def test_successful_inspection(self, mock_connection):
        """Test successful database inspection."""
        # Mock database connection
        mock_conn = Mock()
        
        # Mock SELECT 1 result
        mock_test_result = Mock()
        mock_test_result.fetchone.return_value = (1,)
        
        # Mock database info queries
        mock_db_name_result = Mock()
        mock_db_name_result.fetchone.return_value = ("test_db",)
        
        mock_version_result = Mock()
        mock_version_result.fetchone.return_value = ("8.0.25",)
        
        mock_user_result = Mock()
        mock_user_result.fetchone.return_value = ("root@localhost",)
        
        mock_conn.execute.side_effect = [
            mock_test_result,  # SELECT 1
            mock_db_name_result,  # SELECT DATABASE()
            mock_version_result,  # SELECT VERSION()
            mock_user_result  # SELECT USER()
        ]
        
        mock_connection.get_connection.return_value.__enter__.return_value = mock_conn
        mock_connection.test_connection.return_value = True
        mock_connection.get_database_info.return_value = {
            "database_name": "test_db",
            "mysql_version": "8.0.25",
            "current_user": "root@localhost",
            "host": "localhost",
            "port": 3306
        }
        
        # Execute tool
        result = self.tool._run()
        
        # Verify results
        assert "Database Information:" in result
        assert "test_db" in result
        assert "8.0.25" in result
        assert "root@localhost" in result
        assert "Connection Status: ✓ Connected" in result
    
    @patch('src.tools.mysql_tools.mysql_connection')
    def test_connection_failure(self, mock_connection):
        """Test handling of connection failures."""
        # Mock connection test to fail
        mock_connection.test_connection.return_value = False
        
        # Execute tool
        result = self.tool._run()
        
        # Verify error handling
        assert "Database connection test failed" in result
    
    @patch('src.tools.mysql_tools.mysql_connection')
    def test_inspection_error(self, mock_connection):
        """Test error handling during inspection."""
        # Mock connection test to succeed but get_database_info to fail
        mock_connection.test_connection.return_value = True
        mock_connection.get_database_info.return_value = {}
        
        # Execute tool
        result = self.tool._run()
        
        # Verify error handling
        assert "Failed to retrieve database information" in result
