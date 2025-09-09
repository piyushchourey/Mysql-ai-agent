"""LangGraph-based MySQL Agent with advanced workflow orchestration."""

from typing import Dict, Any, List, Optional, TypedDict, Annotated
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.tools.mysql_tools import mysql_tools
from src.utils.config import config
from src.utils.logger import get_logger

logger = get_logger(__name__)


class AgentState(TypedDict):
    """State definition for the LangGraph agent."""
    current_query: str
    query_type: str
    schema_analyzed: bool
    schema_info: Optional[str]
    generated_sql: Optional[str]
    results: Optional[Dict[str, Any]]
    formatted_response: Optional[str]
    error: Optional[str]


class LangGraphMySQLAgent:
    """Advanced MySQL Agent using LangGraph for workflow orchestration."""
    
    def __init__(self):
        """Initialize the LangGraph MySQL Agent."""
        self.llm = self._setup_llm()
        self.tool_node = ToolNode(mysql_tools)
        self.graph = self._build_graph()
        logger.info("LangGraph MySQL Agent initialized successfully")
    
    def _setup_llm(self) -> ChatGoogleGenerativeAI:
        """Setup Gemini LLM with configuration."""
        llm_config = config.get_llm_config()
        
        if not llm_config['api_key']:
            raise ValueError("Google API key not found. Please set GOOGLE_API_KEY environment variable.")
        
        return ChatGoogleGenerativeAI(
            model=llm_config['model'],
            temperature=llm_config['temperature'],
            max_output_tokens=llm_config['max_tokens'],
            google_api_key=llm_config['api_key']
        )
    
    def _build_graph(self) -> StateGraph:
        """Build the LangGraph workflow."""
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("analyze_query", self._analyze_query)
        workflow.add_node("inspect_schema", self._inspect_schema)
        workflow.add_node("generate_sql", self._generate_sql)
        workflow.add_node("execute_query", self._execute_query)
        workflow.add_node("format_results", self._format_results)
        workflow.add_node("handle_error", self._handle_error)
        workflow.add_node("tools", self.tool_node)
        
        # Define the workflow edges
        workflow.set_entry_point("analyze_query")
        
        # Main workflow path - simplified without retry logic
        workflow.add_edge("analyze_query", "inspect_schema")
        workflow.add_edge("inspect_schema", "generate_sql")
        workflow.add_edge("generate_sql", "execute_query")
        workflow.add_edge("execute_query", "format_results")
        workflow.add_edge("format_results", END)
        
        # Error handling path
        workflow.add_edge("handle_error", END)
        
        return workflow.compile()
    
    def _analyze_query(self, state: AgentState) -> AgentState:
        """Analyze the user query to determine intent and requirements using LLM."""
        try:
            query = state["current_query"]
            logger.info(f"Analyzing query: {query}")
            
            # Use LLM for intelligent query classification
            classification_prompt = f"""
            Analyze the following database query and classify it into one of these categories:
            
            Categories:
            - retrieval: Queries that fetch/display data (SELECT, SHOW, LIST, GET, FIND)
            - aggregation: Queries that count, sum, or calculate statistics (COUNT, SUM, AVG, MIN, MAX)
            - schema: Queries about database structure (DESCRIBE, SHOW TABLES, STRUCTURE)
            - join: Queries that involve multiple tables with JOINs
            - filter: Queries with specific WHERE conditions
            - general: Other database queries
            
            Query: "{query}"
            
            Respond with only the category name (e.g., "retrieval", "join", "schema").
            """
            
            try:
                response = self.llm.invoke([HumanMessage(content=classification_prompt)])
                query_type = response.content.strip().lower()
                
                # Validate the response
                valid_types = ["retrieval", "aggregation", "schema", "join", "filter", "general"]
                if query_type not in valid_types:
                    query_type = "general"
                    
            except Exception as llm_error:
                logger.warning(f"LLM classification failed: {llm_error}. Using fallback.")
                # Fallback to simple word matching
                query_lower = query.lower()
                if any(word in query_lower for word in ["list", "show", "get", "find", "search"]):
                    query_type = "retrieval"
                elif any(word in query_lower for word in ["count", "how many", "total"]):
                    query_type = "aggregation"
                elif any(word in query_lower for word in ["describe", "structure", "schema"]):
                    query_type = "schema"
                elif any(word in query_lower for word in ["join", "with", "together"]):
                    query_type = "join"
                else:
                    query_type = "general"
            
            state["query_type"] = query_type
            state["schema_analyzed"] = False
            
            logger.info(f"Query classified as: {query_type}")
            return state
            
        except Exception as e:
            logger.error(f"Error in query analysis: {e}")
            state["error"] = f"Query analysis failed: {str(e)}"
            return state
    
    def _inspect_schema(self, state: AgentState) -> AgentState:
        """Inspect database schema to understand available tables and structure."""
        try:
            logger.info("Inspecting database schema")
            
            # Use the schema tool to get table information
            schema_tool = next(tool for tool in mysql_tools if tool.name == "mysql_schema")
            schema_result = schema_tool._run()
            
            # Update state without modifying messages directly
            state["schema_analyzed"] = True
            state["schema_info"] = schema_result
            
            logger.info("Schema inspection completed")
            return state
            
        except Exception as e:
            logger.error(f"Error in schema inspection: {e}")
            state["error"] = f"Schema inspection failed: {str(e)}"
            return state
    
    def _generate_sql(self, state: AgentState) -> AgentState:
        """Generate SQL query based on user intent and schema knowledge."""
        try:
            logger.info("Generating SQL query")
            
            # Create a prompt for SQL generation
            prompt = f"""
            Based on the user query and database schema information, generate a MySQL SELECT query.
            
            User Query: {state['current_query']}
            Query Type: {state['query_type']}
            Schema Info: {state.get('schema_info', 'No schema info available')}
            
            Requirements:
            - Only use SELECT statements
            - Limit results to 5 rows unless specified otherwise
            - Use appropriate WHERE clauses for filtering
            - Order results by relevant columns
            - Only select necessary columns
            - Use actual values in WHERE clauses, not parameters
            - For provider ID queries, use specific IDs like 1, 24, etc.
            - For JOIN queries, ensure all column names exist in the schema
            - Always verify table and column names against the provided schema
            - If unsure about column names, use simple queries without JOINs first
            
            IMPORTANT: Only use table and column names that exist in the schema. If you're not sure about column names, use a simple SELECT * FROM table_name query instead of complex JOINs.
            
            Generate the SQL query:
            """
            
            # Use LLM to generate SQL
            response = self.llm.invoke([HumanMessage(content=prompt)])
            sql_query = response.content.strip()
            
            # Extract SQL from response if it's wrapped in code blocks
            if "```sql" in sql_query:
                sql_query = sql_query.split("```sql")[1].split("```")[0].strip()
            elif "```" in sql_query:
                sql_query = sql_query.split("```")[1].split("```")[0].strip()
            
            # Store SQL query in state instead of messages
            state["generated_sql"] = sql_query
            
            logger.info(f"SQL query generated: {sql_query}")
            return state
            
        except Exception as e:
            logger.error(f"Error in SQL generation: {e}")
            state["error"] = f"SQL generation failed: {str(e)}"
            return state
    
    
    def _execute_query(self, state: AgentState) -> AgentState:
        """Execute the generated SQL query."""
        try:
            logger.info("Executing SQL query")
            
            # Get SQL from state
            sql_query = state.get("generated_sql", "")
            if not sql_query:
                raise ValueError("No SQL query found in state")
            
            # Use the query tool to execute
            query_tool = next(tool for tool in mysql_tools if tool.name == "mysql_query")
            result = query_tool._run(sql_query)
            
            state["results"] = {"sql": sql_query, "output": result}
            
            logger.info("Query executed successfully")
            return state
            
        except Exception as e:
            logger.error(f"Error in query execution: {e}")
            
            # Provide more specific error messages
            error_msg = str(e)
            if "Unknown column" in error_msg:
                state["error"] = f"Database Error: Column not found. The query used a column that doesn't exist in the database.\n\nGenerated SQL: {sql_query}\n\nError: {error_msg}\n\nPlease try rephrasing your query or ask for the table structure first."
            elif "Unknown table" in error_msg:
                state["error"] = f"Database Error: Table not found. The query referenced a table that doesn't exist.\n\nGenerated SQL: {sql_query}\n\nError: {error_msg}\n\nPlease check the available tables or ask for the database structure."
            elif "syntax error" in error_msg.lower():
                state["error"] = f"SQL Syntax Error: The generated SQL has invalid syntax.\n\nGenerated SQL: {sql_query}\n\nError: {error_msg}\n\nPlease try rephrasing your query."
            else:
                state["error"] = f"Query execution failed: {error_msg}\n\nGenerated SQL: {sql_query}"
            
            return state
    
    def _format_results(self, state: AgentState) -> AgentState:
        """Format and present the results to the user."""
        try:
            logger.info("Formatting results")
            
            if not state.get("results"):
                state["error"] = "No results to format"
                return state
            
            # Create a comprehensive response
            response = f"""
            Query: {state['results']['sql']}
            
            Results:
            {state['results']['output']}
            
            Query Type: {state['query_type']}
            """
            
            # Store formatted response in state instead of messages
            state["formatted_response"] = response
            
            logger.info("Results formatted successfully")
            return state
            
        except Exception as e:
            logger.error(f"Error in result formatting: {e}")
            state["error"] = f"Result formatting failed: {str(e)}"
            return state
    
    def _handle_error(self, state: AgentState) -> AgentState:
        """Handle errors and provide helpful feedback."""
        try:
            error_msg = state.get("error", "Unknown error occurred")
            
            response = f"""
            I encountered an error while processing your query:
            
            Error: {error_msg}
            
            Please try rephrasing your question or check if the database connection is working.
            """
            
            # Store error response in state instead of messages
            state["formatted_response"] = response
            
            logger.error(f"Error handled: {error_msg}")
            return state
            
        except Exception as e:
            logger.error(f"Error in error handling: {e}")
            return state
    
    
    def process_query(self, query: str, chat_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """
        Process a natural language query using the LangGraph workflow.
        
        Args:
            query: Natural language query from user
            chat_history: Optional conversation history
            
        Returns:
            Dictionary containing response and metadata
        """
        try:
            logger.info(f"Processing query with LangGraph: {query}")
            
            # Initialize state without messages
            initial_state = AgentState(
                current_query=query,
                query_type="",
                schema_analyzed=False,
                schema_info=None,
                generated_sql=None,
                results=None,
                formatted_response=None,
                error=None
            )
            
            # Execute the workflow
            final_state = self.graph.invoke(initial_state)
            
            # Extract the final response from formatted_response
            if final_state.get("formatted_response"):
                final_message = final_state["formatted_response"]
            else:
                final_message = "No response generated"
            
            response = {
                "answer": final_message,
                "query_type": final_state.get("query_type", "unknown"),
                "sql_query": final_state.get("results", {}).get("sql", ""),
                "query_processed": True,
                "error": final_state.get("error")
            }
            
            logger.info("Query processed successfully with LangGraph")
            return response
            
        except Exception as e:
            error_msg = f"Error processing query with LangGraph: {str(e)}"
            logger.error(error_msg)
            return {
                "answer": f"I encountered an error while processing your query: {error_msg}",
                "query_type": "error",
                "sql_query": "",
                "query_processed": False,
                "error": error_msg
            }


# Global LangGraph agent instance
langgraph_mysql_agent = LangGraphMySQLAgent()
