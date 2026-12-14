"""
pages/4_Ask_AI.py - Week 12: chat with an AI about your data.
"""

import os

import streamlit as st

from app_model.ai import AI_PROVIDER, ask_ai
from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

# Set the page configuration
st.set_page_config(page_title="Ask AI", layout="wide") # Set the page title and layout
require_login()


def find_api_key():
    """Look in an environment variable first, then in .streamlit/secrets.toml."""
    # Check the environment variables first
    key = os.environ.get("AI_API_KEY")
    # if the key is found in the environment variables, return it
    if key:
        return key
    # If not found in the environment variables, check the secrets file
    try:
        return st.secrets["AI_API_KEY"]
    # If the key is not found in either place, return None
    except Exception:          # no secrets file, or no such key
        return None
st.title("Ask AI about your data")
st.caption(f"Provider: {AI_PROVIDER}")

# Find the API key
api_key = find_api_key()
# If no API key is found, display an info message and stop the app
if not api_key:
    st.info(
        "This page needs an API key.\n\n"
        "1. Get a free key at console.groq.com (or use an OpenAI key).\n"
        "2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`.\n"
        "3. Paste your key in it, then restart the app."
    )
    st.stop()

# Connect to the database and get the data
conn = connect_database()
# Get all records from the database
df = get_all_records(conn)
# Close the database connection
conn.close()
# If the dataframe is empty, display an info message and stop the app
if df.empty:
    st.info("The database is empty. Run `python load_data.py` first.")
    st.stop()

# If the chat history is not in the session state, initialize it as an empty list
if "chat" not in st.session_state:
    st.session_state["chat"] = []

# Display the chat messages from the session state
for message in st.session_state["chat"]:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# Get the user's question
question = st.chat_input("Ask a question about the data")

# If the user asked a question, display it and get the AI's answer
if question:
    with st.chat_message("user"):
        st.write(question)
    # Show a spinner while the AI is thinking
    with st.spinner("Thinking..."):
        # Get the AI's answer to the question about the data
        answer = ask_ai(question, df, api_key, st.session_state["chat"])

    # Display the AI's answer in the chat
    with st.chat_message("assistant"):
        st.write(answer)
    # Add the user's question and the AI's answer to the chat history in the session state
    st.session_state["chat"] += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]

# If the user clicks the "Clear chat" button, clear the chat history in the session state 
if st.session_state["chat"] and st.button("Clear chat"):
    st.session_state["chat"] = []
    # Rerun the app to clear the chat messages from the display
    st.rerun()