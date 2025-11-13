import streamlit as st
from dotenv import load_dotenv
import os
import sys

#  Ensure the 'src' folder and project root are in Python's import path
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
if project_root not in sys.path:
    sys.path.append(project_root)
if current_dir not in sys.path:
    sys.path.append(current_dir)

#  Now safely import all your internal modules
from src.data_loader import load_student_data
from src.role_utils import apply_role_scope
from src.query_agent import create_agent, run_query
from src.ui import (
    render_sidebar,
    render_main_ui,
    display_result,
    display_example_queries,
)

# Load environment variables
load_dotenv()


def initialize_session_state():
    """Initialize Streamlit session state for conversation history and agent memory."""
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []
    if "agent" not in st.session_state:
        st.session_state.agent = None
    if "memory" not in st.session_state:
        st.session_state.memory = None


def main():
    """Main entry point for the Dumroo AI Query System."""
    st.set_page_config(
        page_title="Dumroo AI Query System",
        page_icon="📚",
        layout="wide",
    )

    # Initialize session variables
    initialize_session_state()

    # Simulated admin role context (you can later fetch from login)
    admin_scope = {
        "name": "mr.jitendra",
        "role": "grade_admin",
        "grade": 8,
        "region": "North",
    }

    # Render sidebar UI
    render_sidebar(admin_scope)

    # Capture user query
    query = render_main_ui()

    col1, col2 = st.columns([2, 1])

    # LEFT COLUMN — Query Execution
    with col1:
        if st.button("🚀 Run Query", use_container_width=True):
            if not query.strip():
                st.warning("Please enter a question to proceed.")
            else:
                try:
                    # Load data and initialize agent only once
                    if st.session_state.agent is None:
                        df = load_student_data()
                        scoped_df = apply_role_scope(df, admin_scope)

                        if scoped_df.empty:
                            st.error("No data available for your role scope.")
                        else:
                            st.session_state.agent, st.session_state.memory = create_agent(
                                scoped_df
                            )

                    # Execute query if agent is ready
                    if st.session_state.agent is not None:
                        with st.spinner("🤔 Thinking..."):
                            result = run_query(
                                st.session_state.agent,
                                query,
                                st.session_state.memory,
                            )

                            st.session_state.chat_history.append(
                                {"query": query, "result": result}
                            )

                        display_result(result)

                except Exception as e:
                    st.error(f"Error: {str(e)}")


    # RIGHT COLUMN — Reset Controls
  
    with col2:
        st.markdown("### 🔄 Reset")
        if st.button("Clear History", use_container_width=True):
            st.session_state.chat_history = []
            st.session_state.agent = None
            st.session_state.memory = None
            st.success("History cleared!")

    st.divider()

    # CONVERSATION HISTORY SECTION
    if st.session_state.chat_history:
        st.markdown("### 📋 Conversation History")
        for i, exchange in enumerate(st.session_state.chat_history, 1):
            with st.expander(f"Query {i}: {exchange['query'][:50]}..."):
                st.markdown(f"**Q:** {exchange['query']}")
                st.markdown(f"**A:** {exchange['result']}")

    st.divider()
    display_example_queries()


if __name__ == "__main__":
    main()
