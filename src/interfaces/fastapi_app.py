"""FastAPI interface for the MySQL Agent system."""

from fastapi import FastAPI, HTTPException, Depends, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
import time
import uvicorn
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.agents.mysql_agent import mysql_agent
from src.agents.langgraph_agent import langgraph_mysql_agent
from src.utils.config import config
from src.utils.logger import setup_logging, get_logger

# Setup logging
setup_logging()
logger = get_logger(__name__)

# FastAPI app initialization
app = FastAPI(
    title="MySQL Agent API",
    description="API for natural language to MySQL query translation",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.get("api.cors_origins", ["*"]),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class QueryRequest(BaseModel):
    """Request model for query processing."""
    query: str = Field(..., description="Natural language query", min_length=1, max_length=1000)
    agent_type: str = Field(default="standard", description="Agent type: standard or langgraph")
    chat_history: Optional[List[Dict[str, str]]] = Field(default=None, description="Previous conversation history")

class QueryResponse(BaseModel):
    """Response model for query processing."""
    answer: str = Field(..., description="Agent's response")
    sql_query: Optional[str] = Field(None, description="Generated SQL query")
    query_type: Optional[str] = Field(None, description="Type of query processed")
    processing_time: float = Field(..., description="Time taken to process query in seconds")
    query_processed: bool = Field(..., description="Whether query was processed successfully")
    error: Optional[str] = Field(None, description="Error message if any")

class HealthResponse(BaseModel):
    """Health check response model."""
    status: str = Field(..., description="Service status")
    database_connected: bool = Field(..., description="Database connection status")
    timestamp: str = Field(..., description="Current timestamp")

class DatabaseInfoResponse(BaseModel):
    """Database information response model."""
    database_name: str = Field(..., description="Database name")
    mysql_version: str = Field(..., description="MySQL version")
    current_user: str = Field(..., description="Current database user")
    host: str = Field(..., description="Database host")
    port: int = Field(..., description="Database port")

class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Error message")
    detail: Optional[str] = Field(None, description="Detailed error information")
    timestamp: str = Field(..., description="Error timestamp")


# Dependency functions
def get_agent(agent_type: str):
    """Get the appropriate agent based on type."""
    if agent_type == "langgraph":
        return langgraph_mysql_agent
    else:
        return mysql_agent


# API Routes
@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with API information."""
    return {
        "message": "MySQL Agent API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    try:
        # Test database connection
        db_connected = mysql_agent.test_connection()
        
        return HealthResponse(
            status="healthy" if db_connected else "unhealthy",
            database_connected=db_connected,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            database_connected=False,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
        )


@app.get("/database/info", response_model=DatabaseInfoResponse)
async def get_database_info():
    """Get database information."""
    try:
        from src.tools.mysql_connection import mysql_connection
        db_info = mysql_connection.get_database_info()
        
        if not db_info:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to retrieve database information"
            )
        
        return DatabaseInfoResponse(**db_info)
    except Exception as e:
        logger.error(f"Failed to get database info: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get database information: {str(e)}"
        )


@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest):
    """Process a natural language query."""
    try:
        start_time = time.time()
        
        # Get the appropriate agent
        agent = get_agent(request.agent_type)
        
        # Process the query
        result = agent.process_query(request.query, request.chat_history)
        
        processing_time = time.time() - start_time
        
        # Create response
        response = QueryResponse(
            answer=result["answer"],
            sql_query=result.get("sql_query", ""),
            query_type=result.get("query_type", "unknown"),
            processing_time=processing_time,
            query_processed=result["query_processed"],
            error=result.get("error")
        )
        
        logger.info(f"Query processed successfully: {request.query[:50]}...")
        return response
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing query: {str(e)}"
        )


@app.get("/tools")
async def get_available_tools():
    """Get list of available tools."""
    try:
        tools = mysql_agent.get_available_tools()
        return {"tools": tools}
    except Exception as e:
        logger.error(f"Failed to get tools: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tools: {str(e)}"
        )


@app.get("/database/tables")
async def get_database_tables():
    """Get list of database tables."""
    try:
        from src.tools.mysql_tools import MySQLSchemaTool
        schema_tool = MySQLSchemaTool()
        result = schema_tool._run()
        
        return {"tables_info": result}
    except Exception as e:
        logger.error(f"Failed to get database tables: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get database tables: {str(e)}"
        )


@app.get("/database/schema/{table_name}")
async def get_table_schema(table_name: str):
    """Get schema information for a specific table."""
    try:
        from src.tools.mysql_tools import MySQLSchemaTool
        schema_tool = MySQLSchemaTool()
        result = schema_tool._run(table_name)
        
        return {"table_schema": result}
    except Exception as e:
        logger.error(f"Failed to get table schema: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get table schema: {str(e)}"
        )


@app.post("/query/validate")
async def validate_query(query: str):
    """Validate a SQL query for security and compliance."""
    try:
        from src.tools.query_validator import query_validator
        is_valid, error_msg = query_validator.validate_query(query)
        
        analysis = query_validator.get_query_analysis(query)
        
        return {
            "is_valid": is_valid,
            "error_message": error_msg,
            "analysis": analysis
        }
    except Exception as e:
        logger.error(f"Failed to validate query: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to validate query: {str(e)}"
        )


# Error handlers
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    """Handle HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content=ErrorResponse(
            error=exc.detail,
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
        ).dict()
    )


@app.exception_handler(Exception)
async def general_exception_handler(request, exc):
    """Handle general exceptions."""
    logger.error(f"Unhandled exception: {exc}")
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=ErrorResponse(
            error="Internal server error",
            detail=str(exc),
            timestamp=time.strftime("%Y-%m-%d %H:%M:%S")
        ).dict()
    )


# Startup and shutdown events
@app.on_event("startup")
async def startup_event():
    """Application startup event."""
    logger.info("MySQL Agent API starting up...")
    
    # Test database connection
    try:
        if mysql_agent.test_connection():
            logger.info("Database connection successful")
        else:
            logger.warning("Database connection failed")
    except Exception as e:
        logger.error(f"Database connection error: {e}")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event."""
    logger.info("MySQL Agent API shutting down...")


# Main function for running the server
def run_server():
    """Run the FastAPI server."""
    uvicorn.run(
        "src.interfaces.fastapi_app:app",
        host=config.get("api.host", "0.0.0.0"),
        port=config.get("api.port", 8000),
        workers=config.get("api.workers", 1),
        reload=config.get("app.debug", False)
    )


if __name__ == "__main__":
    run_server()
