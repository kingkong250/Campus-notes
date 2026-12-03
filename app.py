import os
import sqlite3
from flask import Flask, request, jsonify

app = Flask(__name__)
DB_PATH = "notes.db"


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with get_db() as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS notes ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "title TEXT NOT NULL, "
            "content TEXT NOT NULL)"
        )


@app.route("/")
def home():
    return jsonify({"app": "Campus-notes", "status": "running"})


@app.route("/notes", methods=["GET"])
def list_notes():
    with get_db() as conn:
        rows = conn.execute("SELECT id, title, content FROM notes").fetchall()
    return jsonify([dict(r) for r in rows])


@app.route("/notes", methods=["POST"])
def add_note():
    data = request.get_json(silent=True) or {}
    title = data.get("title", "").strip()
    content = data.get("content", "").strip()
    if not title or not content:
        return jsonify({"error": "title and content are required"}), 400
    with get_db() as conn:
        cur = conn.execute(
            "INSERT INTO notes (title, content) VALUES (?, ?)", (title, content)
        )
    return jsonify({"id": cur.lastrowid, "title": title, "content": content}), 201


@app.route("/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    with get_db() as conn:
        conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    return jsonify({"deleted": note_id})

@app.route("/search")
def search_notes():
    q = request.args.get("q", "")
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, title, content FROM notes WHERE title LIKE ?",
            ("%" + q + "%",),
        ).fetchall()
    return jsonify([dict(r) for r in rows])

if __name__ == "__main__":
    init_db()
    app.run(host=os.environ.get("HOST", "127.0.0.1"), port=5000)