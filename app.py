import os
import sqlite3
from flask import Flask, request, jsonify, Response

app = Flask(__name__)
DB_PATH = "notes.db"

PAGE = """<!doctype html>
<html lang="rw">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Campus Notes</title>
<style>
  body { font-family: Arial, sans-serif; background: #f4f7fa; margin: 0; color: #1b2733; }
  header { background: #0f2a43; color: #fff; padding: 18px 24px; }
  main { max-width: 760px; margin: 24px auto; padding: 0 16px; }
  .card { background: #fff; border: 1px solid #dce4eb; border-radius: 8px; padding: 16px; margin-bottom: 16px; }
  input, textarea { width: 100%; box-sizing: border-box; padding: 8px; margin: 6px 0; border: 1px solid #aab7c4; border-radius: 6px; font: inherit; }
  button { background: #14a38b; color: #fff; border: 0; padding: 8px 16px; border-radius: 6px; cursor: pointer; font: inherit; }
  button.del { background: #d64545; padding: 4px 10px; }
  .note { display: flex; justify-content: space-between; gap: 12px; border-top: 1px solid #eef2f5; padding: 10px 0; }
  .note:first-child { border-top: 0; }
  .muted { color: #5b6b7a; }
</style>
</head>
<body>
<header><h2 style="margin:0">Campus Notes</h2></header>
<main>
  <div class="card">
    <h3>Add a note</h3>
    <input id="title" placeholder="Title">
    <textarea id="content" rows="3" placeholder="Content"></textarea>
    <button id="add">Save note</button>
  </div>
  <div class="card">
    <h3>Search notes</h3>
    <input id="q" placeholder="Search by title">
    <button id="searchBtn">Search</button>
    <button id="allBtn" style="background:#5b6b7a">Show all</button>
  </div>
  <div class="card">
    <h3>Your notes</h3>
    <div id="list"></div>
  </div>
</main>
<script>
async function load(url) {
  const res = await fetch(url);
  const notes = await res.json();
  const list = document.getElementById("list");
  list.textContent = "";
  if (!notes.length) {
    const p = document.createElement("p");
    p.className = "muted";
    p.textContent = "No notes found.";
    list.appendChild(p);
    return;
  }
  notes.forEach(function (n) {
    const row = document.createElement("div");
    row.className = "note";
    const text = document.createElement("div");
    const t = document.createElement("strong");
    t.textContent = n.title;
    const c = document.createElement("div");
    c.className = "muted";
    c.textContent = n.content;
    text.appendChild(t);
    text.appendChild(c);
    const del = document.createElement("button");
    del.className = "del";
    del.textContent = "Delete";
    del.addEventListener("click", async function () {
      await fetch("/notes/" + n.id, { method: "DELETE" });
      load("/notes");
    });
    row.appendChild(text);
    row.appendChild(del);
    list.appendChild(row);
  });
}
document.getElementById("add").addEventListener("click", async function () {
  const title = document.getElementById("title").value;
  const content = document.getElementById("content").value;
  await fetch("/notes", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ title: title, content: content })
  });
  document.getElementById("title").value = "";
  document.getElementById("content").value = "";
  load("/notes");
});
document.getElementById("searchBtn").addEventListener("click", function () {
  load("/search?q=" + encodeURIComponent(document.getElementById("q").value));
});
document.getElementById("allBtn").addEventListener("click", function () {
  document.getElementById("q").value = "";
  load("/notes");
});
load("/notes");
</script>
</body>
</html>
"""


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
    return Response(PAGE, mimetype="text/html")


@app.route("/health")
def health():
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