from flask import Flask, render_template, request, redirect, session, jsonify
from functools import wraps
import sqlite3
from datetime import datetime

app = Flask(__name__, static_folder="static", template_folder="templates")
app.secret_key = "smartnote_secret_key"

DB_PATH = "notes.db"

# ------------------ DATABASE ------------------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT,
            user_id INTEGER,
            created_at TEXT,
            updated_at TEXT
        )
    """)

    conn.commit()
    conn.close()

init_db()

def get_db():
    return sqlite3.connect(DB_PATH)

def login_required(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            return redirect("/login")
        return func(*args, **kwargs)
    return wrapper

# ------------------ AUTH ------------------
@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/signup")
def signup():
    return render_template("signup.html")

@app.route("/do_signup", methods=["POST"])
def do_signup():
    username = request.form["username"]
    email = request.form["email"]
    password = request.form["password"]

    conn = get_db()
    c = conn.cursor()
    try:
        c.execute(
            "INSERT INTO users (username, email, password) VALUES (?, ?, ?)",
            (username, email, password)
        )
        conn.commit()
    except:
        conn.close()
        return "User already exists"
    conn.close()
    return redirect("/login")

@app.route("/do_login", methods=["POST"])
def do_login():
    email = request.form["email"]
    password = request.form["password"]

    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id FROM users WHERE email=? AND password=?", (email, password))
    user = c.fetchone()
    conn.close()

    if user:
        session["user_id"] = user[0]
        return redirect("/")
    return "Invalid login"

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ------------------ HOME ------------------
@app.route("/")
@login_required
def home():
    return render_template("index.html")

# ------------------ SAVE NOTE ------------------
@app.route("/save_note", methods=["POST"])
@login_required
def save_note():
    data = request.get_json()
    text = data.get("note", "").strip()

    if not text:
        return jsonify({"message": "Empty note"}), 400

    now = datetime.utcnow().isoformat()
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "INSERT INTO notes (content, user_id, created_at, updated_at) VALUES (?, ?, ?, ?)",
        (text, session["user_id"], now, now)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Note saved successfully"})

# ------------------ SUMMARIZATION ------------------
@app.route("/summarize", methods=["POST"])
@login_required
def summarize():
    data = request.get_json()
    text = data.get("text", "").strip()

    if not text:
        return jsonify({"error": "No text provided"}), 400

    sentences = text.replace("\n", " ").split(".")
    sentences = [s.strip() for s in sentences if s.strip()]

    summary = ". ".join(sentences[:3])
    if summary and not summary.endswith("."):
        summary += "."

    return jsonify({"summary": summary})

# ------------------ VIEW NOTES ------------------
@app.route("/notes")
@login_required
def notes():
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "SELECT id, content, created_at, updated_at FROM notes WHERE user_id=? ORDER BY id DESC",
        (session["user_id"],)
    )
    rows = c.fetchall()
    conn.close()

    notes = [
        {"id": r[0], "note": r[1], "created_at": r[2], "updated_at": r[3]}
        for r in rows
    ]
    return render_template("notes.html", notes=notes)

# ------------------ DELETE NOTE ------------------
@app.route("/delete_note/<int:note_id>", methods=["POST"])
@login_required
def delete_note(note_id):
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "DELETE FROM notes WHERE id=? AND user_id=?",
        (note_id, session["user_id"])
    )
    conn.commit()
    conn.close()
    return redirect("/notes")

# ------------------ EDIT NOTE ------------------
@app.route("/edit_note/<int:note_id>", methods=["POST"])
@login_required
def edit_note(note_id):
    new_content = request.form.get("note", "").strip()
    if not new_content:
        return redirect("/notes")

    now = datetime.utcnow().isoformat()
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "UPDATE notes SET content=?, updated_at=? WHERE id=? AND user_id=?",
        (new_content, now, note_id, session["user_id"])
    )
    conn.commit()
    conn.close()
    return redirect("/notes")

# ------------------ RUN ------------------
if __name__ == "__main__":
    app.run(debug=True)
