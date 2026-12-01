"""
db.py - Week 10: how the rest of the project connects to the database.
"""

import sqlite3
from pathlib import Path

# path to the database file
DB_PATH = Path(__file__).parent.parent / "DATA" / "app.db"


def connect_database(path=DB_PATH):
    """Open the database file (it is created if it does not exist) and return the connection."""
    # create the parent folder if it does not exist
    path.parent.mkdir(exist_ok=True)
    # connect to the database file
    return sqlite3.connect(path)
