from flask import Flask, render_template, request, redirect, jsonify
import sqlite3
from datetime import datetime

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("expenses.db")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            note TEXT
        )
    ''')
    conn.commit()
    conn.close()

@app.route("/")
def index():
    conn = get_db()
    expenses = conn.execute("SELECT * FROM expenses ORDER BY date DESC").fetchall()
    conn.close()
    return render_template("index.html", expenses=expenses)

@app.route("/add", methods=["POST"])
def add_expense():
    title = request.form["title"]
    amount = request.form["amount"]
    category = request.form["category"]
    date = request.form["date"]
    note = request.form.get("note", "")
    conn = get_db()
    conn.execute("INSERT INTO expenses (title, amount, category, date, note) VALUES (?, ?, ?, ?, ?)",
                 (title, amount, category, date, note))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/delete/<int:id>")
def delete_expense(id):
    conn = get_db()
    conn.execute("DELETE FROM expenses WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect("/")

@app.route("/api/chart-data")
def chart_data():
    conn = get_db()
    rows = conn.execute("SELECT category, SUM(amount) as total FROM expenses GROUP BY category").fetchall()
    conn.close()
    labels = [row["category"] for row in rows]
    values = [row["total"] for row in rows]
    return jsonify({"labels": labels, "values": values})

@app.route("/export")
def export():
    import csv
    from flask import Response
    conn = get_db()
    expenses = conn.execute("SELECT * FROM expenses ORDER BY date DESC").fetchall()
    conn.close()

    def generate():
        yield "ID,Title,Amount,Category,Date,Note\n"
        for e in expenses:
            yield f"{e['id']},{e['title']},{e['amount']},{e['category']},{e['date']},{e['note']}\n"

    return Response(generate(), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment;filename=expenses.csv"})

if __name__ == "__main__":
    init_db()
    app.run(debug=True)