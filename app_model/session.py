"""
session.py - Week 11: remember who is logged in. (st.session_state survives page reruns.)

"""

import streamlit as st      # import streamlit module


def init_session():
    """Make sure the three login values exist."""
    # If they don't exist, create them with default values.
    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False
        st.session_state["username"] = ""
        st.session_state["role"] = ""


def log_in(username, role):
    """Set the session state to logged in with the given username and role."""
    st.session_state["logged_in"] = True  
    st.session_state["username"] = username
    st.session_state["role"] = role


def log_out():
    """Set the session state to logged out."""
    st.session_state["logged_in"] = False  
    st.session_state["username"] = ""   
    st.session_state["role"] = ""

def require_login():
    """Put this at the top of every page that needs a login. Logged out? The page stops here."""
    # Make sure the session state is initialized.
    init_session()
    # If the user is not logged in, show a warning and stop the page.
    if not st.session_state["logged_in"]:
        st.warning("Please log in first: go to the Home page.")
        st.stop()
    # If the user is logged in, show their username in the sidebar.
    st.sidebar.write(f"Logged in as **{st.session_state['username']}**")