import sqlite3
import requests
import json

from flask import redirect, render_template, session
from functools import wraps


def query_db(query, args=(), one=False):
    conn = sqlite3.connect("practicehub.db")
    conn.row_factory = sqlite3.Row
    cur = conn.execute(query, args)
    
    # If it's a SELECT, fetch results
    if query.strip().upper().startswith("SELECT"):
        rv = cur.fetchall()
        conn.close()
        return (rv[0] if rv else None) if one else rv
    else:
        # For INSERT/UPDATE/DELETE
        conn.commit()
        conn.close()
        return cur.lastrowid  # useful when inserting new rows


def login_required(f):
    """
    Decorate routes to require login.

    https://flask.palletsprojects.com/en/latest/patterns/viewdecorators/
    """

    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None:
            return redirect("/login")
        return f(*args, **kwargs)
    return decorated_function

def apology(message, code=400):
    """Render message as an apology to user."""

    return render_template("apology.html", top=code, bottom=message), code

