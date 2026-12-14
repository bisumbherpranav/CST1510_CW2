"""
main.py - Week 11: the home page. Register and log in here.

Run it:  streamlit run main.py
"""

import streamlit as st

from app_model.db import connect_database
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user

# Set the page configuration and initialize the session state
st.set_page_config(page_title="CST1510 Data App", layout="wide")
init_session()

# Connect to the database and create the user table if it does not exist
conn = connect_database()
create_user_table(conn)

# Set the title for the home page
st.title("Pranav's Data App")

# If the user is logged in, show a success message and a log out button
if st.session_state["logged_in"]:
    st.success(f"You are logged in as {st.session_state['username']}.")
    st.write("Use the menu on the left: **Data**, **Dashboard** and **Manage**.")
    if st.button("Log out"):
        log_out()
        st.rerun()
# If the user is not logged in, show tabs for logging in and registering
else:
    login_tab, register_tab = st.tabs(["Log in", "Register"])

    # Handle the login form
    with login_tab:
        # Create a form for logging in
        with st.form("login_form"):
            # Create text inputs for the username and password
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")

            # Create a submit button for the form
            submitted = st.form_submit_button("Log in")

        # If the form is submitted, try to log in the user
        if submitted:
            ok, message = login_user(conn, username, password)
            # If the login is successful, get the user from the database and log them in
            if ok:
                user = get_user(conn, username.strip())
                log_in(user[1], user[3])  # the username and role stored in the database
                st.rerun()

            # If the login is not successful, show an error message
            else:
                st.error(message)

    # Handle the register form
    with register_tab:
        # Create a form for registering a new user
        with st.form("register_form"):
            # Create text inputs for the new username, password and password confirmation
            new_name = st.text_input("Choose a username")
            new_password = st.text_input(
                "Choose a password (8+ characters)", type="password"
            )
            confirm = st.text_input("Confirm password", type="password")

            # Create a submit button for the form
            registered = st.form_submit_button("Register")

        # If the form is submitted, try to register the new user
        if registered:
            # If the passwords do not match, show an error message
            if new_password != confirm:
                st.error("The two passwords do not match.")

            # Otherwise, try to register the new user
            else:
                ok, message = register_user(conn, new_name, new_password)
                # If the registration is successful, show a success message
                if ok:
                    st.success(message)
                # If the registration is not successful, show an error message
                else:
                    st.error(message)
# Close the database connection
conn.close()
