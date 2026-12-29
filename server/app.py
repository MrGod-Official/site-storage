import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, jsonify, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "data.db"))

app = Flask(__name__)


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                text TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def row_to_dict(row):
    return {"id": row[0], "name": row[1], "text": row[2], "created_at": row[3]}


def cors(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


@app.after_request
def add_cors(response):
    return cors(response)


@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "time": datetime.now(timezone.utc).isoformat()})


@app.get("/api/messages")
def list_messages():
    try:
        limit = int(request.args.get("limit", 20))
    except (TypeError, ValueError):
        limit = 20
    limit = max(1, min(limit, 100))
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT id, name, text, created_at FROM messages ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return jsonify({"messages": [row_to_dict(r) for r in rows]})


@app.post("/api/messages")
def add_message():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()[:100]
    text = (data.get("text") or "").strip()[:2000]
    if not name or not text:
        return jsonify({"error": "Укажите имя и текст сообщения"}), 400
    created = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute(
            "INSERT INTO messages (name, text, created_at) VALUES (?, ?, ?)",
            (name, text, created),
        )
        msg_id = cur.lastrowid
    return jsonify({"id": msg_id, "name": name, "text": text, "created_at": created}), 201


@app.route("/api/messages", methods=["OPTIONS"])
def messages_options():
    return ("", 204)


@app.route("/api/health", methods=["OPTIONS"])
def health_options():
    return ("", 204)


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
