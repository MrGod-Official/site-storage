import html
import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, jsonify, request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.environ.get("DATABASE_PATH", os.path.join(BASE_DIR, "data.db"))

app = Flask(__name__)

PASSES = {
    "UMB-DIR-0001": {
        "id": "UMB-DIR-0001",
        "name": "MrGod",
        "role": "Director",
        "department": "Администрация",
        "access_level": "A-1",
        "status": "Действующий",
        "organization": "Umbrella Corporation",
    }
}


def page_shell(title, body, status=200):
    doc = f"""<!doctype html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: #eceef1; color: #121417; font: 16px/1.55 "Segoe UI", system-ui, -apple-system, Arial, sans-serif; }}
  main {{ max-width: 560px; margin: 0 auto; padding: 28px 16px 40px; }}
  header {{ background: #121417; color: #fff; border-bottom: 4px solid #c3151b; padding: 14px 18px; margin-bottom: 18px; }}
  header strong {{ display: block; font-size: 20px; letter-spacing: .04em; }}
  header span {{ display: block; font: 11px/1.2 Consolas, monospace; letter-spacing: .16em; color: #a6adb6; text-transform: uppercase; margin-top: 4px; }}
  .card {{ background: #fff; border: 1px solid #d3d8de; border-top: 4px solid #c3151b; padding: 18px; }}
  h1 {{ margin: 0 0 4px; font-size: 26px; }}
  .tag {{ display: inline-block; padding: 3px 8px; border: 1px solid #d3d8de; font: 11px/1.2 Consolas, monospace; text-transform: uppercase; color: #68717c; margin-bottom: 12px; }}
  dl {{ margin: 0; }}
  dt {{ font: 11px/1.2 Consolas, monospace; letter-spacing: .1em; text-transform: uppercase; color: #68717c; margin-top: 12px; }}
  dd {{ margin: 3px 0 0; font-size: 18px; font-weight: 700; }}
  .ok {{ color: #1c6b35; }}
  .err {{ color: #8f0f14; }}
  footer {{ margin-top: 16px; font: 12px/1.5 Consolas, monospace; color: #68717c; }}
  a {{ color: #8f0f14; }}
</style>
</head>
<body>
<main>
  <header><strong>UMBRELLA CORPORATION</strong><span>Research Division · Access Control</span></header>
  {body}
  <footer>Данные выданы сервером site-storage · <a href="/api/health">/api/health</a></footer>
</main>
</body>
</html>"""
    return doc, status


@app.get("/pass/<pass_id>")
def pass_page(pass_id):
    person = PASSES.get(pass_id)
    if not person:
        body = '<div class="card"><h1>Пропуск не найден</h1><p class="err">Запись с таким ID отсутствует в базе.</p></div>'
        return page_shell("Пропуск не найден", body, 404)
    rows = "".join(
        f"<dt>{html.escape(label)}</dt><dd>{html.escape(value)}</dd>"
        for label, value in [
            ("Имя", person["name"]),
            ("Должность", person["role"]),
            ("Подразделение", person["department"]),
            ("Уровень доступа", person["access_level"]),
            ("Статус", person["status"]),
        ]
    )
    body = (
        '<div class="card">'
        '<span class="tag">Досье сотрудника</span>'
        f'<h1>{html.escape(person["name"])}</h1>'
        f'<dl>{rows}</dl>'
        f'<p class="ok">✓ Пропуск действителен</p>'
        f'<p style="font:12px/1.4 Consolas,monospace;color:#68717c">ID: {html.escape(person["id"])}</p>'
        '</div>'
    )
    return page_shell(f"{person['name']} — {person['organization']}", body)


@app.get("/api/pass/<pass_id>")
def pass_api(pass_id):
    person = PASSES.get(pass_id)
    if not person:
        return jsonify({"error": "pass not found"}), 404
    return jsonify(person)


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
