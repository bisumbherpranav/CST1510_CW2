"""
pages/3_Manage.py - Week 11: add, edit and delete rows.
"""

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_login

# Set the page configuration and require the user to be logged in
st.set_page_config(page_title="Manage", layout="wide")
require_login()

# Set the title for the manage page
st.title("Manage the data")

# Connect to the database and get the data
conn = connect_database()

# Get all records from the database
df = get_all_records(conn)

# If the dataframe is empty, display an info message and stop the app
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# Get the columns from the database
columns = get_columns(conn)

# Create a dictionary to store whether each column is numeric
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}

# Create tabs for adding, editing and deleting rows
add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

# Create a tab for adding rows
with add_tab:
    with st.form("add_form"):   # Create a form for adding rows
        values = {} # Create a dictionary to store the values for each column

        # For each column, create a number input if it is numeric
        for column in columns:
            if is_number[column]:
                values[column] = st.number_input(column, value=0.0)
            # Otherwise, create a text input
            else:
                values[column] = st.text_input(column)
        # If the user clicks the "Add row" button, add the row to the database
        if st.form_submit_button("Add row"):
            add_record(conn, values)
            # show a success message
            st.success("Row added.")

# Create a tab for editing rows
with edit_tab:

    # Create a number input for the row_id 
    row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
    
    # Create a selectbox for the column to change
    column = st.selectbox("Column to change", columns, key="edit_col")
    
    # Create a number input if the column is numeric
    if is_number[column]:
        new_value = st.number_input("New value", value=0.0, key="edit_number")
    
    # Otherwise, create a text input
    else:
        new_value = st.text_input("New value", key="edit_text")
   
    # If the user clicks the "Save change" button
    if st.button("Save change"):
        # If the row_id exists, update the value in the database
        if update_record(conn, int(row_id), column, new_value):
            # show a success message
            st.success("Updated.")
        
        # If the row_id does not exist, show an error message
        else:
            st.error("No row has that id.")

# Create a tab for deleting rows
with delete_tab:
    # Create a number input for the row_id to delete
    delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
    
    # Create a checkbox to confirm the deletion
    sure = st.checkbox("Yes, delete it for good")

    # If the user clicks the "Delete row" button, delete the row from the database
    if st.button("Delete row", disabled=not sure):
        if delete_record(conn, int(delete_id)):
            st.success("Deleted.")
        # If the row_id does not exist, show an error message
        else:
            st.error("No row has that id.")

# Close the database connection
conn.close()