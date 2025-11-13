import streamlit as st
from src.role_utils import get_admin_scope_summary


def render_sidebar(admin_scope):
    """Render admin information in sidebar."""
    st.sidebar.title("🔐 Admin Info")
    st.sidebar.write(f"👤 Name: {admin_scope['name']}")
    st.sidebar.write(f"🎓 Grade: {admin_scope['grade']}")
    st.sidebar.write(f"🌍 Region: {admin_scope['region']}")
    st.sidebar.divider()
    st.sidebar.caption(f"Access: {get_admin_scope_summary(admin_scope)}")


def render_main_ui():
    """Render main UI and return user query."""
    st.title("📚 Dumroo AI Query System")
    st.markdown(
        "Ask natural language questions about your students' performance and data."
    )

    st.divider()

    query = st.text_input(
        " Ask your question:",
        placeholder="e.g., Which students haven't submitted homework?",
    )

    return query


def display_result(result):
    """Display query result in a formatted way."""
    st.markdown("### Result:")
    st.info(result)


def display_example_queries():
    """Display example queries for guidance."""
    st.markdown("### 💡 Example Queries")
    examples = [
        "Which students haven't submitted their homework yet?",
        "Show me quiz scores for all students",
        "Who scored highest in my region?",
        "List all upcoming quizzes scheduled for next week",
        "What is the average quiz score in Grade 8?",
    ]

    for i, example in enumerate(examples, 1):
        st.caption(f"{i}. {example}")
