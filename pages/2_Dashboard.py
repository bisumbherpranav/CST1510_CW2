"""
pages/2_Dashboard.py - COVID-19 snapshot overview and country comparisons.
"""
# Question: Which 10 countries have the highest reported COVID-19 deaths per 100,000 people?

import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

# Set the page configuration and require the user to be logged in
st.set_page_config(page_title="COVID-19 Dashboard", layout="wide")
require_login()

# Set the title and caption for the dashboard
st.title("COVID-19 Dashboard")
st.caption(
    "Explore the reported country-level snapshot. The dataset has no dates, "
    "so these charts compare cumulative totals rather than trends over time."
)
# Connect to the database
conn = connect_database()

# Get all records from the database
try:
    df = get_all_records(conn)

finally:    # Close the database connection even if an error occurs
    conn.close()

# If the dataframe is empty, display an info message and stop the app
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# dictionary of required columns for the dashboard
required_columns = {
    "country",
    "continent",
    "cases",
    "deaths",
    "recovered",
    "tests",
    "population",
    "active",
}

missing_columns = required_columns.difference(df.columns) # Find any missing columns

# If any required columns are missing, display an error message and stop the app
if missing_columns:
    st.error(
        "The COVID-19 dashboard is missing required data columns: "
        + ", ".join(sorted(missing_columns))
    )
    st.stop()

df["continent"] = df["continent"].fillna("Not reported") # Fill missing values with "Not reported"

# Create the sidebar for filtering the dashboard
st.sidebar.header("Filter the dashboard")

# Create the filter options for continents
continent_options = sorted(df["continent"].unique().tolist())
# Create the multiselect for continents
selected_continents = st.sidebar.multiselect(
    "Continents",
    continent_options,
    default=continent_options,
)
# Create the filter options for countries
country_options = sorted(df["country"].dropna().unique().tolist())
# Create the multiselect for countries
selected_countries = st.sidebar.multiselect(
    "Countries (optional)",
    country_options,
    help="Leave empty to include every country in the selected continents.",
)
# Filter the dataframe based on the selected continents and countries
filtered = df[df["continent"].isin(selected_continents)].copy()
if selected_countries:
    filtered = filtered[filtered["country"].isin(selected_countries)]

# If the filtered dataframe is empty, display a warning message and stop the app
if filtered.empty:
    st.warning("No countries match these filters.")
    st.stop()

# Calculate the total cases, deaths, and case fatality ratio for the filtered dataframe
total_cases = int(filtered["cases"].sum())
total_deaths = int(filtered["deaths"].sum())
case_fatality_ratio = total_deaths / total_cases * 100 if total_cases else 0

# Display the overall reported burden
st.subheader("What is the overall reported burden?")

first_row = st.columns(4) # Create four columns for the metrics

# Display the metrics for confirmed cases, deaths, recovered, and active cases
first_row[0].metric("Confirmed cases", f"{total_cases:,}")
first_row[1].metric("Deaths", f"{total_deaths:,}")
first_row[2].metric("Recovered", f"{int(filtered['recovered'].sum()):,}")
first_row[3].metric("Active cases", f"{int(filtered['active'].sum()):,}")

# Display the metrics for tests reported
second_row = st.columns(3)
second_row[0].metric(
    "Tests reported",
    f"{int(filtered['tests'].sum()):,}",
    help="Sum of the reported test counts in the selected records.",
)
# Display the metrics for countries and territories
second_row[1].metric("Countries and territories", f"{filtered['country'].nunique():,}")

# Display the metric for case fatality ratio
second_row[2].metric(
    "Case fatality ratio",
    f"{case_fatality_ratio:.2f}%",
    help="Reported deaths divided by confirmed cases; this is not an individual risk estimate.",
)

# Create tabs for the dashboard: overview, country comparisons, and testing and data
overview_tab, country_tab, testing_tab = st.tabs(
    ["Overview", "Country comparisons", "Testing and data"]
)

# Display the content for each tab
with overview_tab:
    # Create two columns for the charts
    left, right = st.columns(2)
    with left:
        st.subheader("What are the reported case outcomes?")
        # Create a bar chart for the reported case outcomes: recovered, active, and deaths
        outcomes = pd.Series(
            {
                "Recovered": int(filtered["recovered"].sum()),
                "Active": int(filtered["active"].sum()),
                "Deaths": total_deaths,
            },
            name="Reported cases",  # Set the name of the series for the chart
        )
        # Display the bar chart for the reported case outcomes
        st.bar_chart(
            outcomes,
            horizontal=True,
            x_label="Reported cases",
            y_label="Outcome",
        )
        st.caption("The source snapshot reports these as the current case-status totals.")

    # Display the chart for the continents with the most cases
    with right:
        st.subheader("Which continents report the most cases?")
        # Create a bar chart for the total cases by continent
        continent_cases = (
            filtered.groupby("continent")["cases"]
            .sum()
            .sort_values(ascending=True)
        )
        st.bar_chart(
            continent_cases,
            horizontal=True,
            x_label="Confirmed cases",
            y_label="Continent",
        )

# Create the content for the country comparisons tab
with country_tab:
    st.subheader("Where are the largest total case counts?")
    # Create a bar chart for the top 10 countries with the most cases
    top_cases = (
        filtered.nlargest(10, "cases")
        .set_index("country")[["cases"]]
        .sort_values("cases")
    )
    st.bar_chart(
        top_cases,
        horizontal=True,
        x_label="Confirmed cases",
        y_label="Country",
    )

    # Create a bar chart for the countries with the highest case rates per 100,000 people
    rate_data = filtered[filtered["population"] > 0].copy() 

    # Calculate the cases, deaths, and tests per 100,000 people for each country
    rate_data["cases_per_100k"] = (
        rate_data["cases"] / rate_data["population"] * 100_000
    )
    rate_data["deaths_per_100k"] = (
        rate_data["deaths"] / rate_data["population"] * 100_000
    )
    rate_data["tests_per_100k"] = (
        rate_data["tests"] / rate_data["population"] * 100_000
    )

    if rate_data.empty:
        # If the rate_data dataframe is empty, display an info message
        st.info("Population-based comparisons need records with a positive population.")
    else:
        # Create two columns for the charts
        left, right = st.columns(2)

        # Display the chart for the countries with the highest case rates per 100,000 people
        with left:
            st.subheader("Which countries have the most cases per person?")
            st.caption("Confirmed cases per 100,000 people; excludes zero-population records.")
            # Create a bar chart for the top 10 countries with the highest cases per 100,000 people
            top_case_rates = (
                rate_data.nlargest(10, "cases_per_100k")
                .set_index("country")[["cases_per_100k"]]
                .sort_values("cases_per_100k")
            )
            st.bar_chart(
                top_case_rates,
                horizontal=True,
                x_label="Cases per 100,000 people",
                y_label="Country",
            )

        # Display the chart for the countries with the highest death rates per 100,000 people
        with right:
            st.subheader(
                "Which 10 countries have the highest reported COVID-19 deaths "
                "per 100,000 people?"
            )
            st.caption("Reported deaths per 100,000 people.")
            top_death_rates = (
                rate_data.nlargest(10, "deaths_per_100k")
                .set_index("country")[["deaths_per_100k"]]
                .sort_values("deaths_per_100k")
            )
            st.bar_chart(
                top_death_rates,
                horizontal=True,
                x_label="Deaths per 100,000 people",
                y_label="Country",
            )

# Create the content for the testing and data tab
with testing_tab:
    # Create a scatter chart to show the relationship between testing and detected cases
    st.subheader("Does more testing correspond to more detected cases?")
    st.caption(
        "Each point is a country or territory. This comparison shows association, "
        "not proof that testing caused higher case counts."
    )

    # Check if the rate_data dataframe is empty and display an info message if it is
    if rate_data.empty:
        st.info("The testing comparison needs records with a positive population.")

    # If the rate_data dataframe is not empty, display a scatter chart
    else:
        st.scatter_chart(
            rate_data,
            x="tests_per_100k",
            y="cases_per_100k",
            color="continent",
            x_label="Tests per 100,000 people",
            y_label="Cases per 100,000 people",
        )

    # Display the filtered country data
    st.subheader("Filtered country data")

    # Create a table to show the filtered country data, excluding the row_id column
    table = filtered.drop(columns=["row_id"], errors="ignore").copy()

    # Calculate the case fatality ratio for each country
    table["Case fatality ratio (%)"] = (
        table["deaths"] / table["cases"] * 100
    ).round(2)

    # Calculate the cases per 100,000 people for each country 
    table["Cases per 100,000 people"] = (
        table["cases"] / table["population"].where(table["population"] > 0) * 100_000
    ).round(2)

    # Calculate the deaths per 100,000 people for each country
    table["Deaths per 100,000 people"] = (
        table["deaths"]
        / table["population"].where(table["population"] > 0)
        * 100_000
    ).round(2)

    # Calculate the tests per 100,000 people for each country
    table["Tests per 100,000 people"] = (
        table["tests"] / table["population"].where(table["population"] > 0) * 100_000
    ).round(2)

    # Display the filtered country data in a dataframe
    st.dataframe(table, hide_index=True, width="stretch")
