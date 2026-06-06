from flask import Flask, request, jsonify
from datetime import datetime
from pathlib import Path
import sqlite3

app = Flask(__name__)

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / 'ads.db'


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS ads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        text TEXT NOT NULL,
        date TEXT NOT NULL
    )''')
    conn.commit()
    conn.close()

init_db()

@app.route('/api/list', methods=['GET'])
def get_ads():
    conn = get_connection()
    c = conn.cursor()
    c.execute('SELECT id, title, text, date FROM ads ORDER BY date DESC')
    rows = c.fetchall()
    conn.close()
    return jsonify([{'id': r[0], 'title': r[1], 'text': r[2], 'date': r[3]} for r in rows])

@app.route('/api/add', methods=['POST'])
def add_ad():
    data = request.get_json()
    title = data.get('title', '').strip()
    text = data.get('text', '').strip()
    if not title or not text:
        return jsonify({'error': 'Title and text required'}), 400
    date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    conn = get_connection()
    c = conn.cursor()
    c.execute('INSERT INTO ads (title, text, date) VALUES (?, ?, ?)', (title, text, date))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'date': date})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)