"""MySQL tools for LangChain integration."""

from typing import Dict, Any, List, Optional
from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from sqlalchemy import text
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.tools.mysql_connection import mysql_connection
from src.tools.query_validator import query_validator
from src.utils.logger import get_logger

logger = get_logger(__name__)


class MySQLQueryInput(BaseModel):
    """Input schema for MySQL query tool."""
    query: str = Field(description="The SQL query to execute")


class MySQLSchemaInput(BaseModel):
    """Input schema for MySQL schema inspection tool."""
    table_name: Optional[str] = Field(default=None, description="Specific table name to inspect")


class MySQLInspectorInput(BaseModel):
    """Input schema for MySQL inspector tool."""
    pass  # No input parameters needed


class MySQLQueryTool(BaseTool):
    """Tool for executing MySQL queries safely."""
    
    name: str = "mysql_query"
    description: str = "Execute a MySQL SELECT query and return results. Only SELECT queries are allowed."
    args_schema: type = MySQLQueryInput
    
    def _run(self, query: str) -> str:
        """Execute a MySQL query and return formatted results."""
        try:
            # Validate query
            is_valid, error_msg = query_validator.validate_query(query)
            if not is_valid:
                return f"Query validation failed: {error_msg}"
            
            # Sanitize query
            sanitized_query = query_validator.sanitize_query(query)
            
            logger.info(f"Executing query: {sanitized_query}")
            
            # Execute query
            with mysql_connection.get_connection() as conn:
                result = conn.execute(text(sanitized_query))
                
                # Fetch results
                rows = result.fetchall()
                columns = result.keys()
                
                if not rows:
                    return "Query executed successfully. No results found."
                
                # Format results
                formatted_results = self._format_results(columns, rows)
                return formatted_results
                
        except Exception as e:
            error_msg = f"Query execution failed: {str(e)}"
            logger.error(error_msg)
            return error_msg
    
    def _format_results(self, columns: List[str], rows: List[tuple]) -> str:
        """Format query results for display."""
        if not rows:
            return "No results found."
        
        # Limit results to configured maximum
        max_results = 10  # Increased for better data display
        limited_rows = rows[:max_results]
        
        # Create formatted output
        result_lines = []
        result_lines.append("📊 **Query Results:**")
        result_lines.append("")
        
        # Add summary
        result_lines.append(f"Found **{len(rows)}** row(s)")
        if len(rows) > max_results:
            result_lines.append(f"Showing first **{max_results}** rows")
        result_lines.append("")
        
        # Create proper Markdown table format for Streamlit
        if limited_rows:
            # Create table header
            header_line = "| " + " | ".join(columns) + " |"
            separator_line = "|" + "|".join(" --- " for _ in columns) + "|"
            
            result_lines.append(header_line)
            result_lines.append(separator_line)
            
            # Add data rows
            for row in limited_rows:
                row_values = []
                for i, val in enumerate(row):
                    if val is None:
                        val_str = "NULL"
                    else:
                        val_str = str(val)
                    # Escape pipe characters in values
                    val_str = val_str.replace('|', '\\|')
                    row_values.append(val_str)
                
                row_line = "| " + " | ".join(row_values) + " |"
                result_lines.append(row_line)
        
        if len(rows) > max_results:
            result_lines.append("")
            result_lines.append(f"*... and {len(rows) - max_results} more rows*")
        
        return "\n".join(result_lines)


class MySQLSchemaTool(BaseTool):
    """Tool for inspecting MySQL database schema."""
    
    name: str = "mysql_schema"
    description: str = "Inspect MySQL database schema, list tables, or get table structure."
    args_schema: type = MySQLSchemaInput
    
    def _run(self, table_name: Optional[str] = None) -> str:
        """Inspect database schema."""
        try:
            if table_name:
                return self._get_table_schema(table_name)
            else:
                return self._list_tables()
                
        except Exception as e:
            error_msg = f"Schema inspection failed: {str(e)}"
            logger.error(error_msg)
            return error_msg
    
    def _list_tables(self) -> str:
        """List all tables in the database."""
        try:
            with mysql_connection.get_connection() as conn:
                # Get all tables
                result = conn.execute(text("SHOW TABLES"))
                tables = [row[0] for row in result.fetchall()]
                
                if not tables:
                    return "No tables found in the database."
                
                # Get table information
                table_info = []
                for table in tables:
                    # Get row count
                    count_result = conn.execute(text(f"SELECT COUNT(*) FROM `{table}`"))
                    row_count = count_result.fetchone()[0]
                    
                    # Get table comment
                    comment_result = conn.execute(text(f"""
                        SELECT TABLE_COMMENT 
                        FROM INFORMATION_SCHEMA.TABLES 
                        WHERE TABLE_SCHEMA = DATABASE() 
                        AND TABLE_NAME = '{table}'
                    """))
                    comment = comment_result.fetchone()[0] or "No comment"
                    
                    table_info.append({
                        'name': table,
                        'rows': row_count,
                        'comment': comment
                    })
                
                # Format output
                result_lines = ["Database Tables:", "=" * 50]
                for info in table_info:
                    result_lines.append(f"Table: {info['name']}")
                    result_lines.append(f"  Rows: {info['rows']}")
                    result_lines.append(f"  Comment: {info['comment']}")
                    result_lines.append("")
                
                return "\n".join(result_lines)
                
        except Exception as e:
            return f"Failed to list tables: {str(e)}"
    
    def _get_table_schema(self, table_name: str) -> str:
        """Get detailed schema information for a specific table."""
        try:
            with mysql_connection.get_connection() as conn:
                # Get column information
                result = conn.execute(text(f"DESCRIBE `{table_name}`"))
                columns = result.fetchall()
                
                if not columns:
                    return f"Table '{table_name}' not found or has no columns."
                
                # Get indexes
                index_result = conn.execute(text(f"SHOW INDEX FROM `{table_name}`"))
                indexes = index_result.fetchall()
                
                # Format column information
                result_lines = [f"Table Schema: {table_name}", "=" * 60]
                result_lines.append("Columns:")
                result_lines.append("-" * 40)
                
                for col in columns:
                    field, type_info, null, key, default, extra = col
                    result_lines.append(f"  {field}: {type_info}")
                    result_lines.append(f"    Null: {null}, Key: {key}, Default: {default}")
                    if extra:
                        result_lines.append(f"    Extra: {extra}")
                    result_lines.append("")
                
                # Add index information
                if indexes:
                    result_lines.append("Indexes:")
                    result_lines.append("-" * 40)
                    index_dict = {}
                    for idx in indexes:
                        idx_name = idx[2]  # Key_name
                        if idx_name not in index_dict:
                            index_dict[idx_name] = []
                        index_dict[idx_name].append(idx[4])  # Column_name
                    
                    for idx_name, columns in index_dict.items():
                        result_lines.append(f"  {idx_name}: {', '.join(columns)}")
                
                return "\n".join(result_lines)
                
        except Exception as e:
            return f"Failed to get schema for table '{table_name}': {str(e)}"


class MySQLInspectorTool(BaseTool):
    """Tool for basic MySQL database inspection."""
    
    name: str = "mysql_inspector"
    description: str = "Inspect MySQL database connection and basic information."
    args_schema: type = MySQLInspectorInput
    
    def _run(self) -> str:
        """Inspect database connection and return basic information."""
        try:
            # Test connection
            if not mysql_connection.test_connection():
                return "Database connection test failed."
            
            # Get database info
            db_info = mysql_connection.get_database_info()
            
            if not db_info:
                return "Failed to retrieve database information."
            
            # Format output
            result_lines = ["Database Information:", "=" * 40]
            result_lines.append(f"Database: {db_info.get('database_name', 'Unknown')}")
            result_lines.append(f"MySQL Version: {db_info.get('mysql_version', 'Unknown')}")
            result_lines.append(f"Current User: {db_info.get('current_user', 'Unknown')}")
            result_lines.append(f"Host: {db_info.get('host', 'Unknown')}")
            result_lines.append(f"Port: {db_info.get('port', 'Unknown')}")
            result_lines.append("")
            result_lines.append("Connection Status: ✓ Connected")
            
            return "\n".join(result_lines)
            
        except Exception as e:
            error_msg = f"Database inspection failed: {str(e)}"
            logger.error(error_msg)
            return error_msg


# Export tools for LangChain integration
mysql_tools = [
    MySQLQueryTool(),
    MySQLSchemaTool(),
    MySQLInspectorTool()
]
