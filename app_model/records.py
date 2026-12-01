"""
records.py - Week 10: your API data, stored in the 'records' table.

The table is created from raw.csv, so its columns are whatever your data has.
Each row can be found by its row_id (SQLite's built-in rowid).
"""

import pandas as pd

TABLE = "records"  # the name of the table in the database


def load_csv(conn, csv_path):
    """Copy a CSV file into the records table (replacing what was there). Returns the number of rows."""
    # read the csv file
    df = pd.read_csv(csv_path)
    # write the dataframe to the database, replace if it exists already and use column names
    df.to_sql(TABLE, conn, if_exists="replace", index=False)
    # return the number of rows in the dataframe
    return len(df)


def get_columns(conn):
    """The column names of the records table."""
    cur = conn.cursor()
    # select all columns from records table, limit to 0 rows to get the columns names only
    cur.execute(f"SELECT * FROM {TABLE} LIMIT 0")
    # return a list of the column names
    return [column[0] for column in cur.description]


def get_all_records(conn):
    """Every row, as a table, with a row_id column at the front."""
    # return a dataframe of all records from the database table with row_id as the first column
    return pd.read_sql(f"SELECT rowid AS row_id, * FROM {TABLE}", conn)


def count_records(conn):
    """How many rows are in the records table"""
    cur = conn.cursor()
    # select the count of all rows in the records table
    cur.execute(f"SELECT COUNT(*) FROM {TABLE}")
    # return the first value 
    return cur.fetchone()[0]


def _check_column(conn, column):
    """A ? can protect a value but not a column NAME, so names are checked against the real list."""
    # get the list of columns in the records table
    if column not in get_columns(conn):
        # raise a ValueError if the column name is not in the list
        raise ValueError(f"Unknown column: {column}")


def search_records(conn, column, text):
    """Rows where a column contains some text."""
    # call _check_column
    _check_column(conn, column)
    # select rows from table where the column contains the matching text
    sql = f"SELECT rowid AS row_id, * FROM {TABLE} WHERE {column} LIKE ?"
    # return a dataframe with the text parameter passed as a tuple
    return pd.read_sql(sql, conn, params=(f"%{text}%",))


def add_record(conn, values):
    """INSERT one row. 'values' is a dictionary {column: value}."""
    # check each columm in values
    for column in values:
        # call _check_column with column passed as an argument
        _check_column(conn, column)
    # take column names from dict and joins them with a comma and space
    names = ", ".join(values)
    # count how many items are in values and create a string of '?' seperated by ', '
    marks = ", ".join("?" for _ in values)
    cur = conn.cursor()
    # insert names and marks in row with values passed as a tuple
    cur.execute(
        f"INSERT INTO {TABLE} ({names}) VALUES ({marks})", tuple(values.values())
    )
    conn.commit()  # save changes to the database


def update_record(conn, row_id, column, value):
    """UPDATE one value in one row. Returns how many rows changed (0 if the row_id does not exist)."""
    # call _check_column
    _check_column(conn, column)
    cur = conn.cursor()
    # update value in row where rowid matches, with row_id passed as a tuple
    cur.execute(f"UPDATE {TABLE} SET {column} = ? WHERE rowid = ?", (value, row_id))
    conn.commit()
    # return how many rows were updated
    return cur.rowcount


def delete_record(conn, row_id):
    """DELETE one row. Returns how many rows were deleted."""
    cur = conn.cursor()
    # delete the row where row_id matches
    cur.execute(f"DELETE FROM {TABLE} WHERE rowid = ?", (row_id,))
    conn.commit()
    # return how many rows were updated
    return cur.rowcount
