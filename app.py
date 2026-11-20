from flask import Flask, render_template, redirect
import sqlite3
import requests

app = Flask(__name__)

def connect_db():
    return sqlite3.connect("quotes.db")

def create_table():
    conn = connect_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quote TEXT,
            author TEXT
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def home():
    conn = connect_db()
    history = conn.execute(
        "SELECT quote, author FROM history ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return render_template("index.html", history=history)

@app.route("/generate")
def generate():
    try:
        response = requests.get(
            "https://dummyjson.com/quotes/random",
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        quote = data["quote"]
        author = data["author"]

        conn = connect_db()
        conn.execute(
            "INSERT INTO history (quote, author) VALUES (?, ?)",
            (quote, author)
        )
        conn.commit()
        conn.close()

    except requests.RequestException:
        pass

    return redirect("/")

create_table()

if __name__ == "__main__":
    app.run()
