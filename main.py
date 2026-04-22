from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import sqlite3
from typing import List

app = FastAPI(title="Winx Club Fanbase API")

# --- Database Setup ---
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS characters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            power TEXT,
            actor_name TEXT
        )
    """)
    cursor.execute("SELECT COUNT(*) FROM characters")
    if cursor.fetchone()[0] == 0:
        seed_data = [
            ("Bloom", "Dragon Flame", "Abigail Cowen"),
            ("Stella", "Sun and Moon", "Hannah van der Westhuysen"),
            ("Flora", "Nature", "Precious Mustapha"),
            ("Musa", "Music/Mind", "Elisha Applebaum"),
            ("Aisha", "Waves", "Precious Mustapha")
        ]
        cursor.executemany("INSERT INTO characters (name, power, actor_name) VALUES (?, ?, ?)", seed_data)
        conn.commit()
    conn.close()

init_db()

# --- UI (HTML/CSS) ---
@app.get("/", response_class=HTMLResponse)
async def get_ui():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Winx Fanbase API</title>
        <style>
            body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background: #ffe6f2; color: #d63384; text-align: center; padding: 50px; }
            .container { background: white; padding: 30px; border-radius: 20px; box-shadow: 0 10px 25px rgba(214, 51, 132, 0.2); max-width: 600px; margin: auto; border: 2px solid #ffb3d9; }
            h1 { color: #ff3399; text-shadow: 2px 2px #fff; }
            .btn-group { display: flex; flex-direction: column; gap: 10px; margin-top: 20px; }
            a { text-decoration: none; background: #ff3399; color: white; padding: 12px; border-radius: 50px; font-weight: bold; transition: 0.3s; }
            a:hover { background: #e60073; transform: scale(1.05); }
            .footer { margin-top: 20px; font-size: 0.8em; color: #ff80bf; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>✨ Winx Club API ✨</h1>
            <p>Welcome to Alfea's digital archive.</p>
            <div class="btn-group">
                <a href="/characters">View All Fairies (JSON)</a>
                <a href="/characters/1">Get Bloom's Details</a>
                <a href="/actors">See the Cast</a>
                <a href="/docs">Interactive API Docs (Swagger)</a>
            </div>
            <div class="footer">Created with Magic and FastAPI</div>
        </div>
    </body>
    </html>
    """

# --- API Endpoints ---

@app.get("/characters")
def get_all_characters():
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM characters")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

@app.get("/characters/{char_id}")
def get_character(char_id: int):
    conn = sqlite3.connect("database.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM characters WHERE id = ?", (char_id,))
    row = cursor.fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Fairy not found")
    return dict(row)

@app.get("/actors")
def get_actors():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()
    cursor.execute("SELECT DISTINCT actor_name FROM characters")
    actors = [row[0] for row in cursor.fetchall()]
    conn.close()
    return {"actors": actors}
