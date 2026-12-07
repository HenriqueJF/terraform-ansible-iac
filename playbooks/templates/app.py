import os
import socket

import psycopg2
from flask import Flask, jsonify, redirect, render_template_string, request

app = Flask(__name__)

DB = dict(
    host=os.environ["DB_HOST"],
    port=os.environ.get("DB_PORT", "5432"),
    dbname=os.environ["DB_NAME"],
    user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    connect_timeout=5,
)


def conn():
    c = psycopg2.connect(**DB)
    with c, c.cursor() as cur:
        cur.execute(
            "CREATE TABLE IF NOT EXISTS notes ("
            "id SERIAL PRIMARY KEY, text TEXT NOT NULL, "
            "created_at TIMESTAMP DEFAULT now())"
        )
    return c


PAGE = """<!doctype html><meta charset="utf-8"><title>Projeto IaC</title>
<body style="font-family:sans-serif;max-width:640px;margin:2rem auto">
<h1>Projeto IaC: Terraform + Ansible</h1>
<p><b>Atendido por (app):</b> {{ host }}<br>
<b>Banco de dados:</b> {{ dbhost }}<br>
<b>Passou pelo proxy Nginx?</b> {{ "SIM (X-Forwarded-For: " + xff + ")" if xff else "NAO (acesso direto)" }}</p>
<form method="post" action="/notes">
  <input name="text" placeholder="Nova nota" required>
  <button>Salvar no banco</button>
</form>
<h3>Notas persistidas no PostgreSQL ({{ notes|length }})</h3>
<ul>{% for n in notes %}<li>#{{ n[0] }} - {{ n[1] }} <small>({{ n[2] }})</small></li>{% endfor %}</ul>
</body>"""


@app.get("/")
def index():
    with conn() as c, c.cursor() as cur:
        cur.execute("SELECT id, text, created_at FROM notes ORDER BY id DESC")
        notes = cur.fetchall()
    return render_template_string(
        PAGE,
        notes=notes,
        host=socket.gethostname(),
        dbhost=DB["host"],
        xff=request.headers.get("X-Forwarded-For", ""),
    )


@app.post("/notes")
def add_note():
    with conn() as c, c.cursor() as cur:
        cur.execute("INSERT INTO notes (text) VALUES (%s)", (request.form["text"],))
    return redirect("/")


@app.get("/api/notes")
def api_notes():
    with conn() as c, c.cursor() as cur:
        cur.execute("SELECT id, text FROM notes ORDER BY id")
        return jsonify([{"id": i, "text": t} for i, t in cur.fetchall()])


@app.get("/health")
def health():
    with conn() as c, c.cursor() as cur:
        cur.execute("SELECT 1")
    return jsonify(status="ok", db="ok")
