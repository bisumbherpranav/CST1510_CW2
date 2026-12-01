"""
users.py - Week 10: everything about users, now stored in the database.

generate_hash and is_valid_hash are the Week 9 functions, unchanged.
register_user and login_user keep the same shape: they return (True or False, message).
"""

import sqlite3

import bcrypt

# ---- passwords (Week 9) -----------------------------------------------------


def generate_hash(password):
    """Turn a password into a bcrypt hash (returned as text)."""
    # encode the password as bytes
    byte_password = password.encode("utf-8")
    # generate a salt
    salt = bcrypt.gensalt()
    # hash the password with the salt
    hashed = bcrypt.hashpw(byte_password, salt)
    # decode the hashed password back to a string
    return hashed.decode("utf-8")


def is_valid_hash(password, hashed):
    """True if the password matches the stored hash."""
    # encode the password and hashed password as bytes
    return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))


# ---- SQL: create, read, update, delete -------------------------------------


def add_user(conn, username, password_hash, role="user"):
    """INSERT one user. Raises sqlite3.IntegrityError if the username is taken."""
    # create a cursor to execute sql commands
    cur = conn.cursor()
    # insert a new user into the users table
    cur.execute(
        "INSERT INTO users (username, password_hash, role) VALUES (?, ?, ?)",
        (username, password_hash, role),  # pass the values as a tuple
    )
    # save the changes to the database
    conn.commit()


def get_user(conn, username):
    """SELECT one user: (id, username, password_hash, role), or None."""
    cur = conn.cursor()
    # select the user from the users table where the username matches
    cur.execute("SELECT * FROM users WHERE username = ?", (username,))
    # return the first row of the result, or None if no user was found
    return cur.fetchone()


def get_all_users(conn):
    """SELECT every user."""
    cur = conn.cursor()
    # select all users from the users table
    cur.execute("SELECT * FROM users")
    # return all rows of the result as a list of tuples
    return cur.fetchall()


def update_role(conn, username, new_role):
    """UPDATE one user's role."""
    cur = conn.cursor()
    # update the role of the user in the users table where the username matches
    cur.execute("UPDATE users SET role = ? WHERE username = ?", (new_role, username))
    # save the changes to the database
    conn.commit()


def delete_user(conn, username):
    """DELETE one user. (Without the WHERE it would delete everybody!)"""
    cur = conn.cursor()
    # delete the user from the users table where the username matches
    cur.execute("DELETE FROM users WHERE username = ?", (username,))
    # save the changes to the database
    conn.commit()


# ---- register and log in (Week 9, now using the database) --------------------


def register_user(conn, username, password):
    """Add a new user. Returns (True or False, a message)."""
    # remove whitespace from the username
    username = username.strip()
    # check if the username is empty, return False with a message if it is
    if username == "":
        return False, "Username cannot be empty."
    # check if the password is at least 8 characters long, return False with a message if it is not
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    # try to add the user to the database calling add_user with the username and hashed password
    try:
        add_user(conn, username, generate_hash(password))
    # return False with a message if the username is already taken
    except sqlite3.IntegrityError:
        return False, "That username is already taken."
    # return True with a message if the user was added successfully
    return True, "Registered. You can log in now."


def login_user(conn, username, password):
    """Check a username and password. Returns (True or False, a message)."""
    # calling get_user with the username and strip whitespace from it
    user = get_user(conn, username.strip())
    # check if the user exists and if the password matches the stored hash by calling is_valid_hash
    if user is not None and is_valid_hash(password, user[2]):
        # return True with a message if the login is successful
        return True, "Welcome back!"
    # return False with a message if the login fails
    return False, "Wrong username or password."  # same message for both problems


def migrate_users_file(conn, path):
    """Copy the users from the Week 9 users.txt into the database. Returns how many were added."""
    # check if the file exists, return 0 if it does not
    if not path.exists():
        return 0
    added = 0  # count of added users
    # open the file and read it line by line
    with open(path, "r") as file:
        for line in file:
            # strip whitespace from the line and split it into username and password_hash
            name, password_hash = line.strip().split(",", 1)
            # check if the user does not exists in the database by calling get_user with the username
            if get_user(conn, name) is None:
                # add the user to the database by calling add_user with the username and password_hash
                add_user(conn, name, password_hash)
                added += 1  # add 1 to the count of added users and return it
    return added
