"""MySQL database connection management."""

import pymysql
from sqlalchemy import create_engine, text
from sqlalchemy.pool import QueuePool
from typing import Dict, Any, Optional, List
from contextlib import contextmanager
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.config import config
from src.utils.logger import get_logger

logger = get_logger(__name__)


class MySQLConnection:
    """MySQL database connection manager with connection pooling."""
    
    def __init__(self):
        """Initialize MySQL connection manager."""
        self.db_config = config.get_database_config()
        self.engine = None
        self._setup_engine()
    
    def _setup_engine(self) -> None:
        """Setup SQLAlchemy engine with connection pooling."""
        try:
            connection_string = (
                f"mysql+pymysql://{self.db_config['user']}:{self.db_config['password']}"
                f"@{self.db_config['host']}:{self.db_config['port']}"
                f"/{self.db_config['database']}?charset={self.db_config['charset']}"
            )
            
            self.engine = create_engine(
                connection_string,
                poolclass=QueuePool,
                pool_size=config.get('database.connection_pool_size', 10),
                max_overflow=config.get('database.max_overflow', 20),
                pool_timeout=config.get('database.pool_timeout', 30),
                pool_recycle=config.get('database.pool_recycle', 3600),
                echo=config.get('database.echo', False)
            )
            
            logger.info("MySQL connection engine initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize MySQL connection: {e}")
            raise
    
    @contextmanager
    def get_connection(self):
        """Get a database connection from the pool."""
        connection = None
        try:
            connection = self.engine.connect()
            yield connection
        except Exception as e:
            logger.error(f"Database connection error: {e}")
            if connection:
                connection.rollback()
            raise
        finally:
            if connection:
                connection.close()
    
    def test_connection(self) -> bool:
        """Test database connection."""
        try:
            with self.get_connection() as conn:
                result = conn.execute(text("SELECT 1"))
                return result.fetchone()[0] == 1
        except Exception as e:
            logger.error(f"Database connection test failed: {e}")
            return False
    
    def get_database_info(self) -> Dict[str, Any]:
        """Get basic database information."""
        try:
            with self.get_connection() as conn:
                # Get database name
                db_name_result = conn.execute(text("SELECT DATABASE()"))
                db_name = db_name_result.fetchone()[0]
                
                # Get MySQL version
                version_result = conn.execute(text("SELECT VERSION()"))
                version = version_result.fetchone()[0]
                
                # Get current user
                user_result = conn.execute(text("SELECT USER()"))
                user = user_result.fetchone()[0]
                
                return {
                    'database_name': db_name,
                    'mysql_version': version,
                    'current_user': user,
                    'host': self.db_config['host'],
                    'port': self.db_config['port']
                }
        except Exception as e:
            logger.error(f"Failed to get database info: {e}")
            return {}
    
    def close(self) -> None:
        """Close the database engine and all connections."""
        if self.engine:
            self.engine.dispose()
            logger.info("MySQL connection engine closed")


# Global connection instance
mysql_connection = MySQLConnection()
