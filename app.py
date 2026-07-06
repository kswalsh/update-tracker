import sqlite3
from flask import Flask, request, jsonify, render_template_string
from datetime import date

app = Flask(__name__)
DB = "tracker.db"

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS updates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                update_date TEXT NOT NULL,
                updates TEXT NOT NULL
            )
        """)

HTML = """
<!DOCTYPE html>
<html>
<head>
  <title>Update Tracker</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; }
    h1 { color: #333; }
    form { background: #f5f5f5; padding: 20px; border-radius: 6px; margin-bottom: 30px; }
    label { display: block; margin-bottom: 4px; font-weight: bold; }
    input[type=date], textarea { width: 100%; padding: 8px; margin-bottom: 14px; box-sizing: border-box; border: 1px solid #ccc; border-radius: 4px; }
    textarea { height: 80px; resize: vertical; }
    button { background: #0066cc; color: white; padding: 10px 20px; border: none; border-radius: 4px; cursor: pointer; }
    button:hover { background: #0052a3; }
    table { width: 100%; border-collapse: collapse; }
    th { background: #0066cc; color: white; padding: 10px; text-align: left; }
    td { padding: 10px; border-bottom: 1px solid #ddd; vertical-align: top; }
    tr:hover { background: #f9f9f9; }
    .date-col { width: 140px; white-space: nowrap; }
    .del { color: #cc0000; cursor: pointer; font-size: 12px; }
  </style>
</head>
<body>
  <h1>Update Tracker</h1>
  <form method="POST" action="/add">
    <label>Update Date</label>
    <input type="date" name="update_date" value="{{ today }}" required>
    <label>Updates</label>
    <textarea name="updates" placeholder="Describe the update..." required></textarea>
    <button type="submit">Add Update</button>
  </form>
  <table>
    <tr><th class="date-col">Update Date</th><th>Updates</th><th></th></tr>
    {% for row in rows %}
    <tr>
      <td class="date-col">{{ row.update_date }}</td>
      <td>{{ row.updates }}</td>
      <td><form method="POST" action="/delete/{{ row.id }}"><button class="del" type="submit">Delete</button></form></td>
    </tr>
    {% endfor %}
  </table>
</body>
</html>
"""

@app.route("/")
def index():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM updates ORDER BY update_date DESC").fetchall()
    return render_template_string(HTML, rows=rows, today=date.today().isoformat())

@app.route("/add", methods=["POST"])
def add():
    update_date = request.form["update_date"]
    updates = request.form["updates"]
    with get_db() as conn:
        conn.execute("INSERT INTO updates (update_date, updates) VALUES (?, ?)", (update_date, updates))
    return index()

@app.route("/delete/<int:row_id>", methods=["POST"])
def delete(row_id):
    with get_db() as conn:
        conn.execute("DELETE FROM updates WHERE id = ?", (row_id,))
    return index()

@app.route("/api/updates")
def api_updates():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM updates ORDER BY update_date DESC").fetchall()
    return jsonify([dict(r) for r in rows])

if __name__ == "__main__":
    init_db()
    app.run(debug=True)
