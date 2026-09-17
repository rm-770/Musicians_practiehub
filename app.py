import os
import calendar
from datetime import datetime, date, timedelta
from collections import defaultdict
from time import strftime
from xmlrpc.client import DateTime
from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import query_db, login_required, apology

# -------------------- App Setup --------------------
app = Flask(__name__)

# Enable auto-reloading of templates
app.config["TEMPLATES_AUTO_RELOAD"] = True

# Configure session
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# -------------------- Prevent caching --------------------
@app.after_request
def after_request(response):
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response

# -------------------- Prevent static caching --------------------
@app.context_processor
def override_url_for():
    return dict(url_for=lambda endpoint, **values: 
                url_for(endpoint, **values, v=datetime.utcnow().timestamp()))


instruments = ["Guitar", "Electric Guitar","Drums", "Piano", "Violin", "Flute", "Saxophone"]
# -------------------- Routes --------------------
@app.route("/")
@login_required
def index():
    # Username
    username = query_db(
        "SELECT username FROM users WHERE id = ?", 
        [session["user_id"]], 
        one=True
    )

    # All practice sessions
    sessions = query_db(
        "SELECT * FROM practice_logs WHERE user_id = ?", 
        [session["user_id"]]
    )

    # Streak calculation
    current_streak = 0
    streakday = date.today()

    dates = []
    streak_rows = query_db(
        "SELECT timestamp FROM practice_logs WHERE user_id = ? ORDER BY timestamp DESC",
        [session["user_id"]]
    )
    for row in streak_rows:
        ts = row["timestamp"]
        if not ts:  # skip empty
            continue
        ts = ts.replace("T", " ")  # handle 'T'

        try:
            if len(ts) >= 19:  # 'YYYY-MM-DD HH:MM:SS'
                dt = datetime.strptime(ts[:19], "%Y-%m-%d %H:%M:%S")
            elif len(ts) >= 16:  # 'YYYY-MM-DD HH:MM'
                dt = datetime.strptime(ts[:16], "%Y-%m-%d %H:%M")
            else:
                continue
            dates.append(dt.date())
        except ValueError:
            continue  # skip bad formats

    unique_dates = sorted(set(dates), reverse=True)

    for d in unique_dates:
        if d == streakday:
            current_streak += 1
            streakday -= timedelta(days=1)
        else:
            break

    # Weekly summary
    start_date = date.today() - timedelta(days=date.today().weekday())
    end_date = date.today()

    stat_rows = query_db(
        """
        SELECT COUNT(*) AS total_sessions,
               SUM(duration) AS total_duration
        FROM practice_logs
        WHERE user_id = ?
          AND DATE(REPLACE(timestamp, 'T', ' ')) BETWEEN ? AND ?
        """,
        [session["user_id"], start_date, end_date],
        one=True
    )

    # Calendar (default: current month)
    now = datetime.now()
    month = int(request.args.get("month", now.month))
    year = int(request.args.get("year", now.year))
    month_days = calendar.monthcalendar(year, month)

    # Previous/next month for navigation
    prev_month = month - 1 if month > 1 else 12
    prev_year = year if month > 1 else year - 1
    next_month = month + 1 if month < 12 else 1
    next_year = year if month < 12 else year + 1

    # Group sessions by day
    practice_by_day = defaultdict(lambda: {"duration": 0, "instruments": []})
    for s in sessions:
        ts = s["timestamp"].replace("T", " ")
        try:
            if len(ts) >= 19:
                dt = datetime.strptime(ts[:19], "%Y-%m-%d %H:%M:%S")
            else:
                dt = datetime.strptime(ts[:16], "%Y-%m-%d %H:%M")
        except ValueError:
            continue

        day = dt.date()
        if day.year == year and day.month == month:
            practice_by_day[day]["duration"] += s["duration"]
            practice_by_day[day]["instruments"].append(s["instrument"])

    return render_template(
        "index.html",
        username=username["username"],
        current_streak=current_streak,
        month_days=month_days,
        year=year,
        month=month,
        practice_by_day=practice_by_day,
        prev_month=prev_month,
        prev_year=prev_year,
        next_month=next_month,
        next_year=next_year,
        date=date,
        total_sessions=stat_rows["total_sessions"] or 0,
        total_duration=stat_rows["total_duration"] or 0
    )



@app.route("/login", methods=["GET", "POST"])
def login():
    session.clear()
    if request.method == "POST":
        if not request.form.get("username"):
            return apology("Must provide username", 403)
        if not request.form.get("password"):
            return apology("Must provide password", 403)

        user = query_db("SELECT * FROM users WHERE username = ?", [request.form.get("username")], one=True)
        if user is None or not check_password_hash(user["hash"], request.form.get("password")):
            return apology("Invalid username and/or password", 403)

        session["user_id"] = user["id"]
        return redirect("/")
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    session.clear()
    return redirect("/login")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username:
            return apology("Must provide username", 403)
        if not password:
            return apology("Must provide password", 403)
        if len(password) < 8:
            return apology("Password must be at least 8 characters", 403)
        if password != confirmation:
            return apology("Passwords must match", 403)

        import sqlite3
        try:
            query_db(
                "INSERT INTO users (username, hash) VALUES (?, ?)",
                [username, generate_password_hash(password)]
            )
        except sqlite3.IntegrityError:
            return apology("Username already exists", 403)

        user = query_db("SELECT id FROM users WHERE username = ?", [username], one=True)
        session["user_id"] = user["id"]
        return redirect("/")
    return render_template("register.html")


@app.route("/metronome", methods=["GET", "POST"])
@login_required
def metronome():
    return render_template("metronome.html")


@app.route("/tuner", methods=["GET", "POST"])
@login_required
def tuner():
    return render_template("tuner.html")


@app.route("/practicelog", methods=["GET", "POST"])
@login_required
def practicelog():
    # Handle POST: adding a session
    if request.method == "POST":
        instrument = request.form.get("instrument")
        duration = request.form.get("duration")
        practice_date = request.form.get("date")
        notes = request.form.get("notes")
        goal = request.form.get("goal")

        if not instrument or instrument not in instruments or not duration or not duration.isdigit() or not practice_date:
            flash("Please fill out all required fields correctly.")
            return redirect("/practicelog")
        else:
            query_db(
                "INSERT INTO practice_logs (user_id, instrument, duration, timestamp, notes, focus) VALUES(?, ?, ?, ?, ?, ?)",
                [session["user_id"], instrument, int(duration), practice_date, notes, goal]
            )
            flash("Practice session added successfully!")
            return redirect("/practicelog")

    # GET request: fetch sessions
    sessions = query_db("SELECT * FROM practice_logs WHERE user_id = ?", [session["user_id"]])
    total_duration = query_db(
        "SELECT SUM(duration) AS total_duration FROM practice_logs WHERE user_id = ?", 
        [session["user_id"]], one=True
    )["total_duration"] or 0

    return render_template(
        "practicelog.html",
        instruments=instruments,
        sessions=sessions,
        total_duration=total_duration,
    )


# -------------------- Run app --------------------
if __name__ == "__main__":
    app.run(debug=True)
