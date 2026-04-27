"""Flask app for the backend webdev lab."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, send_from_directory, session, url_for


BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "lab.db"
STATIC_DIR = BASE_DIR / "static"


app = Flask(__name__)
app.config["SECRET_KEY"] = "replace-this-with-a-random-secret-before-deploying"


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


@app.context_processor
def inject_current_user() -> dict[str, str | None]:
    return {"current_username": session.get("username")}


@app.route("/")
def home():
    connection = get_connection()
    cursor = connection.cursor()
    cursor.execute(
        """
        SELECT
            messages.message_text,
            messages.created_at,
            users.username,
            users.age
        FROM messages
        JOIN users ON users.id = messages.user_id
        ORDER BY messages.created_at DESC, messages.id DESC
        """
    )
    message_rows = cursor.fetchall()
    connection.close()

    messages = [
        {
            "message_text": row["message_text"],
            "created_at": row["created_at"],
            "username": row["username"],
            "age": row["age"],
        }
        for row in message_rows
    ]
    return render_template("index.html", messages=messages)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "SELECT id, username FROM users WHERE username = ?",
            (username,),
        )
        user = cursor.fetchone()
        connection.close()

        if user is None:
            flash("That username does not exist yet. Create it first.")
            return redirect(url_for("create_user"))

        session["user_id"] = user["id"]
        session["username"] = user["username"]
        flash(f"Logged in as {user['username']}.")
        return redirect(url_for("home"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.")
    return render_template("logout.html")


@app.route("/create_user", methods=["GET", "POST"])
def create_user():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        age_text = request.form.get("age", "").strip()

        if not username:
            flash("Username is required.")
            return redirect(url_for("create_user"))

        try:
            age = int(age_text)
        except ValueError:
            flash("Age must be a whole number.")
            return redirect(url_for("create_user"))

        if age < 0:
            flash("Age cannot be negative.")
            return redirect(url_for("create_user"))

        connection = get_connection()
        cursor = connection.cursor()
        try:
            cursor.execute(
                "INSERT INTO users (username, age) VALUES (?, ?)",
                (username, age),
            )
            connection.commit()
        except sqlite3.IntegrityError:
            connection.close()
            flash("That username is already taken.")
            return redirect(url_for("create_user"))

        user_id = cursor.lastrowid
        connection.close()
        session["user_id"] = user_id
        session["username"] = username
        flash(f"Created user {username}.")
        return redirect(url_for("home"))

    return render_template("create_user.html")


@app.route("/create_message", methods=["GET", "POST"])
def create_message():
    if "user_id" not in session:
        flash("Please log in before posting a message.")
        return redirect(url_for("login"))

    if request.method == "POST":
        message_text = request.form.get("message_text", "").strip()
        if not message_text:
            flash("Message text cannot be empty.")
            return redirect(url_for("create_message"))

        connection = get_connection()
        cursor = connection.cursor()
        cursor.execute(
            "INSERT INTO messages (user_id, message_text) VALUES (?, ?)",
            (session["user_id"], message_text),
        )
        connection.commit()
        connection.close()
        flash("Message posted.")
        return redirect(url_for("home"))

    return render_template("create_message.html")


@app.route("/static/<path:filename>")
def static_files(filename: str):
    return send_from_directory(STATIC_DIR, filename)


if __name__ == "__main__":
    app.run(debug=True)
