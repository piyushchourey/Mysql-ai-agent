"""MySQL Agent with Gemini LLM integration."""

from typing import Dict, Any, List, Optional
from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
import sys
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.tools.mysql_tools import mysql_tools
from src.utils.config import config
from src.utils.logger import get_logger

logger = get_logger(__name__)


class MySQLAgent:
    """MySQL Agent powered by Gemini LLM for natural language to SQL translation."""
    
    def __init__(self):
        """Initialize the MySQL Agent with Gemini LLM."""
        self.llm = self._setup_llm()
        self.agent = self._create_agent()
        self.agent_executor = self._create_agent_executor()
        logger.info("MySQL Agent initialized successfully")
    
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
    
    def _create_agent(self):
        """Create the agent with tools and prompt."""
        # System prompt for the MySQL agent
        system_prompt = """You are an agent designed to interact with a SQL database.
Given an input question, create a syntactically correct MySQL query to run, 
then look at the results of the query and return the answer.

Unless the user specifies a specific number of examples they wish to obtain, 
always limit your query to at most 5 results.

You can order the results by a relevant column to return the most interesting 
examples in the database.

Never query for all the columns from a specific table, only ask for the 
relevant columns given the question.

You have access to tools for interacting with the database.
Only use the below tools. Only use the information returned by the below tools 
to construct your final answer.

You MUST double check your query before executing it. If you get an error while 
executing a query, rewrite the query and try again.

DO NOT make any DML statements (INSERT, UPDATE, DELETE, DROP etc.) to the database.

To start you should ALWAYS look at the tables in the database to see what you can query.
Do NOT skip this step.
Then you should query the schema of the most relevant tables.

When presenting results:
1. Always explain what the query does
2. Show the SQL query used
3. Present results in a clear, readable format
4. If no results are found, explain why and suggest alternatives
5. If there's an error, explain what went wrong and suggest fixes

Be helpful, accurate, and always prioritize data safety."""
        
        # Create the prompt template
        prompt = ChatPromptTemplate.from_messages([
            ("system", system_prompt),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder("agent_scratchpad")
        ])
        
        # Create the agent
        agent = create_tool_calling_agent(
            llm=self.llm,
            tools=mysql_tools,
            prompt=prompt
        )
        
        return agent
    
    def _create_agent_executor(self) -> AgentExecutor:
        """Create the agent executor with memory and error handling."""
        return AgentExecutor(
            agent=self.agent,
            tools=mysql_tools,
            verbose=True,
            handle_parsing_errors=True,
            max_iterations=5,
            early_stopping_method="generate",
            return_intermediate_steps=True
        )
    
    def process_query(self, query: str, chat_history: Optional[List[Dict[str, str]]] = None) -> Dict[str, Any]:
        """
        Process a natural language query and return results.
        
        Args:
            query: Natural language query from user
            chat_history: Optional conversation history
            
        Returns:
            Dictionary containing response and metadata
        """
        try:
            logger.info(f"Processing query: {query}")
            
            # Convert chat history to proper LangChain message format
            formatted_history = []
            if chat_history:
                for msg in chat_history:
                    if isinstance(msg, dict):
                        if 'role' in msg and 'content' in msg:
                            # Already in correct format
                            formatted_history.append(msg)
                        elif 'query' in msg and 'answer' in msg:
                            # Convert from our format to LangChain format
                            formatted_history.append({
                                'role': 'user',
                                'content': msg['query']
                            })
                            formatted_history.append({
                                'role': 'assistant', 
                                'content': msg['answer']
                            })
            
            # Prepare input for agent
            agent_input = {
                "input": query,
                "chat_history": formatted_history
            }
            
            # Execute the agent
            result = self.agent_executor.invoke(agent_input)
            
            # Extract response and metadata
            response = {
                "answer": result.get("output", "No response generated"),
                "intermediate_steps": result.get("intermediate_steps", []),
                "query_processed": True,
                "error": None
            }
            
            logger.info("Query processed successfully")
            return response
            
        except Exception as e:
            error_msg = f"Error processing query: {str(e)}"
            logger.error(error_msg)
            return {
                "answer": f"I encountered an error while processing your query: {error_msg}",
                "intermediate_steps": [],
                "query_processed": False,
                "error": error_msg
            }
    
    def get_available_tools(self) -> List[Dict[str, str]]:
        """Get list of available tools and their descriptions."""
        return [
            {
                "name": tool.name,
                "description": tool.description
            }
            for tool in mysql_tools
        ]
    
    def test_connection(self) -> bool:
        """Test database connection through the agent."""
        try:
            result = self.process_query("Can you check if the database connection is working?")
            return result["query_processed"] and "error" not in result["answer"].lower()
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def get_database_overview(self) -> str:
        """Get a high-level overview of the database."""
        try:
            result = self.process_query("Give me an overview of the database structure and available tables")
            return result["answer"]
        except Exception as e:
            logger.error(f"Failed to get database overview: {e}")
            return f"Failed to get database overview: {str(e)}"


# Global agent instance
mysql_agent = MySQLAgent()
