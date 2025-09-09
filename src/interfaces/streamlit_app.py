"""Streamlit web interface for the MySQL Agent system."""

import streamlit as st
import pandas as pd
from typing import Dict, Any, List
import time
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

# Page configuration
st.set_page_config(
    page_title="MySQL Agent",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .query-box {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .result-box {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
    }
    .error-box {
        background-color: #f8d7da;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #dc3545;
    }
    .info-box {
        background-color: #d1ecf1;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #17a2b8;
    }
</style>
""", unsafe_allow_html=True)


def initialize_session_state():
    """Initialize session state variables."""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "agent_type" not in st.session_state:
        st.session_state.agent_type = "standard"
    if "database_connected" not in st.session_state:
        st.session_state.database_connected = False


def display_header():
    """Display the application header."""
    st.markdown('<h1 class="main-header">🗄️ MySQL Agent</h1>', unsafe_allow_html=True)
    st.markdown("""
    <div class="info-box">
        <strong>Welcome to MySQL Agent!</strong><br>
        Ask questions about your database in natural language, and I'll help you find the information you need.
        I can only perform SELECT queries to keep your data safe.
    </div>
    """, unsafe_allow_html=True)


def display_sidebar():
    """Display the sidebar with configuration options."""
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Agent type selection
        agent_type = st.selectbox(
            "Agent Type",
            ["standard", "langgraph"],
            index=0,
            help="Choose between standard LangChain agent or advanced LangGraph agent"
        )
        st.session_state.agent_type = agent_type
        
        # Database connection status
        st.subheader("🔌 Database Status")
        if st.button("Test Connection", width='stretch'):
            with st.spinner("Testing connection..."):
                if agent_type == "standard":
                    connected = mysql_agent.test_connection()
                else:
                    # For LangGraph agent, we'll test with a simple query
                    result = langgraph_mysql_agent.process_query("Test database connection")
                    connected = result["query_processed"] and not result.get("error")
                
                st.session_state.database_connected = connected
                
                if connected:
                    st.success("✅ Database connected successfully!")
                else:
                    st.error("❌ Database connection failed!")
        
        if st.session_state.database_connected:
            st.success("✅ Connected")
        else:
            st.warning("⚠️ Not connected")
        
        # Database overview
        if st.button("📊 Database Overview", width='stretch'):
            with st.spinner("Getting database overview..."):
                if agent_type == "standard":
                    overview = mysql_agent.get_database_overview()
                else:
                    result = langgraph_mysql_agent.process_query("Give me an overview of the database structure")
                    overview = result["answer"]
                
                st.text_area("Database Overview", overview, height=200)
        
        st.divider()
        
        # Chat controls
        st.subheader("💬 Chat Controls")
        
        # Clear chat history
        if st.button("🗑️ Clear Chat", width='stretch', type="secondary"):
            st.session_state.chat_history = []
            st.rerun()
        
        # Show chat count
        if st.session_state.chat_history:
            st.caption(f"💬 {len(st.session_state.chat_history)} messages")
        
        st.divider()
        
        # Available tools
        st.subheader("🛠️ Available Tools")
        if agent_type == "standard":
            tools = mysql_agent.get_available_tools()
        else:
            tools = [
                {"name": "mysql_query", "description": "Execute MySQL SELECT queries"},
                {"name": "mysql_schema", "description": "Inspect database schema"},
                {"name": "mysql_inspector", "description": "Check database connection"}
            ]
        
        for tool in tools:
            st.text(f"• {tool['name']}: {tool['description']}")




def process_user_query(query: str) -> Dict[str, Any]:
    """Process user query using the selected agent."""
    try:
        if st.session_state.agent_type == "standard":
            result = mysql_agent.process_query(query, st.session_state.chat_history)
        else:
            result = langgraph_mysql_agent.process_query(query, st.session_state.chat_history)
        
        return result
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        return {
            "answer": f"An error occurred while processing your query: {str(e)}",
            "query_processed": False,
            "error": str(e)
        }


def display_main_interface():
    """Display the main chatbot interface."""
    # Main chat interface
    st.markdown("### 💬 Chat with MySQL Agent")
    
    # Example queries section
    with st.expander("💡 Quick Start - Example Queries", expanded=False):
        examples = [
            "Show me all tables in the database",
            "How many records are in each table?",
            "What is the structure of the classrooms table?",
            "Find the minimum and maximum age of classrooms",
            "Show me all users with their roles",
            "List all modules and their details"
        ]
        
        cols = st.columns(2)
        for i, example in enumerate(examples):
            with cols[i % 2]:
                if st.button(example, key=f"example_{i}", width='stretch'):
                    st.session_state.example_query = example
                    st.rerun()
    
    # Display chat history
    if st.session_state.chat_history:
        for message in st.session_state.chat_history:
            # User message
            with st.chat_message("user"):
                st.write(message['query'])
            
            # Assistant response
            with st.chat_message("assistant"):
                if message.get("error"):
                    st.error(message["answer"])
                else:
                    # Display SQL query if available
                    if message.get("sql_query"):
                        with st.expander("🔍 SQL Query", expanded=False):
                            st.code(message["sql_query"], language="sql")
                    
                    # Display the main answer with proper table rendering
                    answer_text = message["answer"]
                    
                    # Check if this contains query results
                    if "📊 **Query Results:**" in answer_text:
                        # Split the answer to separate table from other content
                        parts = answer_text.split("📊 **Query Results:**")
                        
                        if len(parts) > 1:
                            # Display content before table
                            if parts[0].strip():
                                st.write(parts[0].strip())
                            
                            # Get the table content (everything after the header)
                            table_content = parts[1].strip()
                            
                            # Display table header
                            st.markdown("### 📊 Query Results")
                            
                            # Try to extract and display the table
                            try:
                                import re
                                
                                # Look for the specific table pattern from the logs
                                # Pattern: | id | provider_id | name | min_age | max_age |
                                table_pattern = r'^\|.*\|$'
                                lines = table_content.split('\n')
                                
                                # Find all table lines (including header and data rows)
                                table_lines = []
                                for line in lines:
                                    line = line.strip()
                                    if re.match(table_pattern, line) and '---' not in line:
                                        table_lines.append(line)
                                    else:
                                        # Check if line contains a table row that's concatenated with other text
                                        if '|' in line and '---' not in line:
                                            pipe_count = line.count('|')
                                            # More flexible pipe count detection
                                            if pipe_count >= 3:  # At least 3 pipes for a basic row
                                                # Find the position where the table row ends
                                                pipe_positions = [pos for pos, char in enumerate(line) if char == '|']
                                                if len(pipe_positions) >= 3:
                                                    # Take everything up to the last pipe
                                                    end_pos = pipe_positions[-1] + 1
                                                    table_row = line[:end_pos]
                                                    table_lines.append(table_row)
                                
                                if len(table_lines) >= 2:  # At least header and one data row
                                    # Parse the first line as headers
                                    header_line = table_lines[0]
                                    headers = [col.strip() for col in header_line.split('|') if col.strip()]
                                    
                                    # Parse data rows
                                    data_rows = []
                                    for line in table_lines[1:]:
                                        if line.strip():
                                            row_data = [col.strip() for col in line.split('|') if col.strip()]
                                            # Ensure data row has same number of columns as headers
                                            if len(row_data) == len(headers):
                                                data_rows.append(row_data)
                                            elif len(row_data) > len(headers):
                                                # Truncate if too many columns
                                                data_rows.append(row_data[:len(headers)])
                                            elif len(row_data) < len(headers):
                                                # Pad with empty strings if too few columns
                                                while len(row_data) < len(headers):
                                                    row_data.append("")
                                                data_rows.append(row_data)
                                    
                                    # Display as Streamlit table with proper headers
                                    if data_rows:
                                        # Create a DataFrame for better display
                                        import pandas as pd
                                        df = pd.DataFrame(data_rows, columns=headers)
                                        
                                        # Display row count
                                        st.info(f"📊 Found **{len(data_rows)}** row(s) with **{len(headers)}** columns")
                                        
                                        # Display the dataframe with better styling
                                        st.dataframe(
                                            df, 
                                            width='stretch',
                                            hide_index=True,
                                            height=min(400, (len(data_rows) + 1) * 35)
                                        )
                                        
                                        # Display any remaining content after the table
                                        remaining_text = ""
                                        for line in lines:
                                            line = line.strip()
                                            if not re.match(table_pattern, line) and '---' not in line and line:
                                                remaining_text += line + "\n"
                                        
                                        if remaining_text.strip():
                                            st.write(remaining_text.strip())
                                    else:
                                        # Fallback to markdown if no data rows found
                                        st.markdown(table_content)
                                else:
                                    # Fallback to markdown if no table pattern found
                                    st.markdown(table_content)
                                    
                            except Exception as e:
                                # Fallback to regular markdown if parsing fails
                                st.markdown(table_content)
                        else:
                            st.write(answer_text)
                    else:
                        # Display regular content
                        st.write(answer_text)
                    
                    # Display SQL query if available
                    if message.get("sql_query"):
                        with st.expander("🔍 View SQL Query", expanded=False):
                            st.code(message["sql_query"], language="sql")
                    
                    # Display metadata
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        if message.get("query_type"):
                            st.caption(f"Type: {message['query_type']}")
                    with col2:
                        if message.get("processing_time"):
                            st.caption(f"Time: {message['processing_time']:.2f}s")
                    with col3:
                        if message.get("query_processed"):
                            status = "✅ Success" if message["query_processed"] else "❌ Failed"
                            st.caption(status)
    else:
        # Welcome message when no chat history
        with st.chat_message("assistant"):
            st.write("👋 Hello! I'm your MySQL Agent. I can help you query your database using natural language.")
            st.write("Try asking me something like:")
            st.write("• 'Show me all tables in the database'")
            st.write("• 'How many users do we have?'")
            st.write("• 'What's the structure of the classrooms table?'")
    
    # Chat input
    if prompt := st.chat_input("Ask a question about your database..."):
        # Add user message to chat history
        st.session_state.chat_history.append({
            "query": prompt,
            "answer": "",
            "sql_query": "",
            "query_type": "unknown",
            "processing_time": 0,
            "error": None,
            "query_processed": False
        })
        
        # Process the query
        with st.spinner("🤔 Thinking..."):
            start_time = time.time()
            
            result = process_user_query(prompt)
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            # Update the last message in chat history
            if st.session_state.chat_history:
                st.session_state.chat_history[-1].update({
                    "answer": result["answer"],
                    "sql_query": result.get("sql_query", ""),
                    "query_type": result.get("query_type", "unknown"),
                    "processing_time": processing_time,
                    "error": result.get("error"),
                    "query_processed": result["query_processed"]
                })
        
        st.rerun()
    
    # Handle example query selection
    if hasattr(st.session_state, 'example_query'):
        query = st.session_state.example_query
        delattr(st.session_state, 'example_query')
        
        # Add user message to chat history
        st.session_state.chat_history.append({
            "query": query,
            "answer": "",
            "sql_query": "",
            "query_type": "unknown",
            "processing_time": 0,
            "error": None,
            "query_processed": False
        })
        
        # Process the query
        with st.spinner("🤔 Thinking..."):
            start_time = time.time()
            
            result = process_user_query(query)
            
            end_time = time.time()
            processing_time = end_time - start_time
            
            # Update the last message in chat history
            if st.session_state.chat_history:
                st.session_state.chat_history[-1].update({
                    "answer": result["answer"],
                    "sql_query": result.get("sql_query", ""),
                    "query_type": result.get("query_type", "unknown"),
                    "processing_time": processing_time,
                    "error": result.get("error"),
                    "query_processed": result["query_processed"]
                })
        
        st.rerun()


def display_footer():
    """Display the application footer."""
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666;">
        <p>MySQL Agent v1.0.0 | Built with Streamlit, LangChain, and Google Gemini</p>
        <p>⚠️ This system only performs SELECT queries to ensure data safety</p>
    </div>
    """, unsafe_allow_html=True)


def main():
    """Main application function."""
    try:
        # Initialize session state
        initialize_session_state()
        
        # Display components
        display_header()
        display_sidebar()
        display_main_interface()
        display_footer()
        
    except Exception as e:
        logger.error(f"Error in main application: {e}")
        st.error(f"An error occurred: {str(e)}")


if __name__ == "__main__":
    main()
