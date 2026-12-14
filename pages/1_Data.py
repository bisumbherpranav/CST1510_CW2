"""
pages/1_Data.py - Week 11: look at the data, search it and sort it.
"""

import streamlit as st

from app_model.db import connect_database
from app_model.records import (
    count_records,
    get_all_records,
    get_columns,
    search_records,
)
from app_model.session import require_login

# Set the page configuration and require the user to be logged in
st.set_page_config(page_title="Data", layout="wide")
require_login()

# Set the title and caption for the data page
st.title("Data")
st.caption("Explore the COVID-19 data in the database.")

# Connect to the database and get all records
conn = connect_database()

# Try to get all records from the database
try:
    df = get_all_records(conn)

# If the records table does not exist, display an info message and stop the app
except Exception:  # the records table does not exist yet
    st.info(
        "The database has no data yet. Run `python load_data.py` in the terminal first."
    )
    st.stop()

# Create two columns for the search and filter options
left, right = st.columns([1, 2]) 

# Create a selectbox for the user to choose which column to search in
search_column = left.selectbox("Search in column", get_columns(conn))

# Create a text input for the user to enter the search text
search_text = right.text_input("Contains")

# If the user has entered search text
if search_text:
    # Search the records in the database for the given column and text
    df = search_records(conn, search_column, search_text)

# If the dataframe is empty after searching, display an info message and stop the app
if df.empty:
    st.info("No rows match your search.")
    st.stop()

# Get the minimum and maximum values for the deaths column
low, high = float(df["deaths"].min()), float(df["deaths"].max()) 

# Create a slider for the user to filter the data by deaths range
chosen = st.slider("deaths range", low, high, (low, high))

# Filter the dataframe to only include rows where the deaths are within the chosen range
df = df[df["deaths"].between(*chosen)]

# Create a selectbox for the user to choose which column to sort by
sort_column = st.selectbox("Sort by", df.columns)

# Create a checkbox for the user to choose whether to sort in descending order
largest_first = st.checkbox("Largest first", value=True)

# Sort the dataframe by the chosen column and order
df = df.sort_values(sort_column, ascending=not largest_first)

# Display the number of rows being shown and the total number of rows in the database
st.caption(f"Showing {len(df)} of {count_records(conn)} rows")

# Display the dataframe in a table, hiding the index column
st.dataframe(df, hide_index=True)

# Close the database connection
conn.close()
