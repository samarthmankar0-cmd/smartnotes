from flask import Flask, render_template, request, redirect, session, jsonify
from functools import wraps
import sqlite3

app = Flask(__name__)
app.secret_key = "smartnote_secret_key"


# ---------- Create DB if not exists ----------
def init_db():
    conn = sqlite3.connect("notes.db")
    c = conn.cursor()

    # Notes table
    c.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            user_id INTEGER
        )
    """)

    # Users table
    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            email TEXT,
            password TEXT
        )
    """)

    conn.commit()
    conn.close()


init_db()


# ---------- LOGIN REQUIRED DECORATOR ----------
def login_required(func):
    @wraps(func)      # 🔥 FIX: Prevent Flask from thinking all functions are "wrapper"
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return func(*args, **kwargs)
    return wrapper


# ---------- ROUTES ----------
@app.route("/")
@login_required
def home():
    return render_template("index.html")


@app.route("/login")
def login_page():
    return render_template("login.html")


@app.route("/signup")
def signup_page():
    return render_template("signup.html")


@app.route("/do_signup", methods=["POST"])
def do_signup():
    username = request.form.get("username")
    email = request.form.get("email")
    password = request.form.get("password")

    conn = sqlite3.connect("notes.db")
    c = conn.cursor()

    c.execute("INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
              (username, email, password))
    conn.commit()
    conn.close()

    return redirect("/login")


@app.route("/do_login", methods=["POST"])
def do_login():
    email = request.form.get("email")
    password = request.form.get("password")

    conn = sqlite3.connect("notes.db")
    c = conn.cursor()

    c.execute("SELECT id FROM users WHERE email=? AND password=?", 
              (email, password))
    user = c.fetchone()
    conn.close()

    if user:
        session["user_id"] = user[0]
        return redirect("/")
    else:
        return "Invalid login details"


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


@app.route("/save_note", methods=["POST"])
@login_required
def save_note():
    data = request.get_json()
    note = data.get("note", "")

    if note.strip() == "":
        return jsonify({"message": "Cannot save empty note!"})

    conn = sqlite3.connect("notes.db")
    c = conn.cursor()

    c.execute("INSERT INTO notes (content, user_id) VALUES (?, ?)", 
              (note, session["user_id"]))
    conn.commit()
    conn.close()

    return jsonify({"message": "Saved in app successfully!"})


@app.route("/notes")
@login_required
def notes():
    conn = sqlite3.connect("notes.db")
    c = conn.cursor()

    c.execute("SELECT id, content FROM notes WHERE user_id=? ORDER BY id DESC",
              (session["user_id"],))
    data = c.fetchall()
    conn.close()

    return render_template("notes.html", notes=data)


if __name__ == "__main__":
    app.run(debug=True)
