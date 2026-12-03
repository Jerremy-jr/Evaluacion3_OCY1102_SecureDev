import os
import sqlite3
from flask import Flask, request
from markupsafe import escape

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", os.urandom(24))

def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, role TEXT)")
    cursor.execute("INSERT OR IGNORE INTO users (id, username, role) VALUES (1, 'admin', 'administrator')")
    conn.commit()
    conn.close()

@app.after_request
def set_security_headers(response):
    response.headers["Content-Security-Policy"] = "default-src 'self'"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    return response

@app.route("/")
def index():
    return "<h1>SecureDev App - Version Mitigada (OCY1102)</h1>"

@app.route("/user")
def get_user():
    username = request.args.get("username", "")
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, role FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()
    if row:
        return f"Usuario encontrado: {escape(row[1])} (Rol: {escape(row[2])})"
    return "Usuario no encontrado", 404

if __name__ == "__main__":
    init_db()
    bind_host = os.environ.get("APP_HOST", "0.0.0.0")
    app.run(host=bind_host, port=5000, debug=False)
