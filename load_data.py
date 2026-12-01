"""
load_data.py - Week 10: fill the database. Safe to run again.

Run it:  python load_data.py
"""

from pathlib import Path

from app_model.db import connect_database
from app_model.records import count_records, load_csv
from app_model.schema import create_user_table
from app_model.users import migrate_users_file

# path to the data folder
DATA_FOLDER = Path(__file__).parent / "DATA"


if __name__ == "__main__":
    # connect to the database
    conn = connect_database()
    # create the users table
    create_user_table(conn)

    
    csv_file = DATA_FOLDER / "raw.csv"
    # check if the csv file exists
    if csv_file.exists():
        # load it into the records table
        load_csv(conn, csv_file)
        # print how many rows were loaded into the records table
        print(f"Loaded {count_records(conn)} rows into the records table.")
    else:
        # if the csv file does not exist, print a message
        print("DATA/raw.csv not found - run fetch_data.py first.")

    # migrate the users from the old users.txt file into the database
    moved = migrate_users_file(conn, DATA_FOLDER / "users.txt")
    # print how many users were moved 
    print(f"Moved {moved} user(s) from users.txt into the users table.")
    # close the database connection
    conn.close()