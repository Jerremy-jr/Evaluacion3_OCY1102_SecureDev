from flask import Flask, request, render_template_string
import sqlite3

app = Flask(__name__)
# VULNERABILIDAD 1: Credencial/Clave secreta hardcodeada
app.secret_key = "super_secreto_hardcodeado_123"

def init_db():
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, role TEXT)")
    c.execute("DELETE FROM users")
    c.execute("INSERT INTO users (username, role) VALUES ('admin', 'administrator'), ('jeremy', 'developer')")
    conn.commit()
    conn.close()

@app.route("/")
def index():
    # VULNERABILIDAD 2: Cross-Site Scripting (XSS) Reflejado por concatenación directa
    name = request.args.get("user", "Invitado")
    html = f"""
    <h1>Portal SecureDev - Bienvenido {name}</h1>
    <form action="/search" method="get">
        <input type="text" name="username" placeholder="Buscar usuario">
        <button type="submit">Buscar</button>
    </form>
    """
    return render_template_string(html)

@app.route("/search")
def search():
    username = request.args.get("username", "")
    conn = sqlite3.connect("users.db")
    c = conn.cursor()
    # VULNERABILIDAD 3: SQL Injection por concatenación de string
    query = f"SELECT username, role FROM users WHERE username = '{username}'"
    c.execute(query)
    rows = c.fetchall()
    conn.close()
    return {"resultados": rows}

if __name__ == "__main__":
    init_db()
    # VULNERABILIDAD 4: Modo debug activo y exposición en todas las interfaces
    app.run(host="0.0.0.0", port=5000, debug=True)
