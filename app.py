# Pet Care Jikimee - a small pet care website
# Module 1: Pets (user input / output)
# Module 2: Schedule (feeding, walks, vet visits...)
# Module 3: Cost (money spent on each pet)

import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash

app = Flask(__name__)
app.secret_key = "jikimee-secret"   # needed for flash messages
DB = os.path.join(os.path.dirname(__file__), "petcare.db")
CURRENCY = "Rs."


def get_db():
    """Open the database. Rows can be read like dictionaries: row['name']."""
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def create_tables():
    """Make the 3 tables (one for each module) if they don't exist yet."""
    with get_db() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS pets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT, kind TEXT, age INTEGER, owner TEXT);
            CREATE TABLE IF NOT EXISTS schedule (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pet_id INTEGER, task TEXT, day TEXT, time TEXT,
                done INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS costs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pet_id INTEGER, item TEXT, category TEXT,
                amount REAL, day TEXT);
        """)


@app.context_processor
def add_currency():
    """Makes CURRENCY usable inside every HTML template."""
    return {"currency": CURRENCY}


# ---------------- Home page ----------------
@app.route("/")
def home():
    conn = get_db()
    pets = conn.execute("SELECT COUNT(*) FROM pets").fetchone()[0]
    tasks = conn.execute("SELECT COUNT(*) FROM schedule WHERE done = 0").fetchone()[0]
    spent = conn.execute("SELECT IFNULL(SUM(amount), 0) FROM costs").fetchone()[0]
    upcoming = conn.execute("""
        SELECT s.*, p.name AS pet FROM schedule s JOIN pets p ON p.id = s.pet_id
        WHERE s.done = 0 ORDER BY s.day, s.time LIMIT 3""").fetchall()
    return render_template("index.html", pets=pets, tasks=tasks,
                           spent=spent, upcoming=upcoming)


# ---------------- Module 1: Pets (input / output) ----------------
@app.route("/pets", methods=["GET", "POST"])
def pets():
    conn = get_db()
    if request.method == "POST":              # INPUT: form was submitted
        name = request.form["name"].strip()
        if name:
            conn.execute("INSERT INTO pets (name, kind, age, owner) VALUES (?, ?, ?, ?)",
                         (name, request.form["kind"], request.form["age"],
                          request.form["owner"].strip()))
            conn.commit()
            flash(f"{name} joined the family! 🐾")
        return redirect(url_for("pets"))
    all_pets = conn.execute("SELECT * FROM pets ORDER BY id DESC").fetchall()
    return render_template("pets.html", pets=all_pets)   # OUTPUT: show list


@app.route("/pets/delete/<int:pet_id>", methods=["POST"])
def delete_pet(pet_id):
    conn = get_db()
    # also remove this pet's tasks and costs
    conn.execute("DELETE FROM schedule WHERE pet_id = ?", (pet_id,))
    conn.execute("DELETE FROM costs WHERE pet_id = ?", (pet_id,))
    conn.execute("DELETE FROM pets WHERE id = ?", (pet_id,))
    conn.commit()
    flash("Pet removed.")
    return redirect(url_for("pets"))


# ---------------- Module 2: Schedule ----------------
@app.route("/schedule", methods=["GET", "POST"])
def schedule():
    conn = get_db()
    if request.method == "POST":
        conn.execute("INSERT INTO schedule (pet_id, task, day, time) VALUES (?, ?, ?, ?)",
                     (request.form["pet_id"], request.form["task"],
                      request.form["day"], request.form["time"]))
        conn.commit()
        flash("Task added to the schedule! ⏰")
        return redirect(url_for("schedule"))
    all_pets = conn.execute("SELECT * FROM pets").fetchall()
    tasks = conn.execute("""
        SELECT s.*, p.name AS pet FROM schedule s JOIN pets p ON p.id = s.pet_id
        ORDER BY s.done, s.day, s.time""").fetchall()
    return render_template("schedule.html", pets=all_pets, tasks=tasks)


@app.route("/schedule/done/<int:task_id>", methods=["POST"])
def toggle_task(task_id):
    conn = get_db()
    conn.execute("UPDATE schedule SET done = 1 - done WHERE id = ?", (task_id,))
    conn.commit()
    return redirect(url_for("schedule"))


@app.route("/schedule/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    conn = get_db()
    conn.execute("DELETE FROM schedule WHERE id = ?", (task_id,))
    conn.commit()
    return redirect(url_for("schedule"))


# ---------------- Module 3: Cost ----------------
@app.route("/cost", methods=["GET", "POST"])
def cost():
    conn = get_db()
    if request.method == "POST":
        try:
            amount = float(request.form["amount"])
        except ValueError:
            amount = -1
        if amount < 0:
            flash("Please enter a valid amount.")
        else:
            conn.execute("""INSERT INTO costs (pet_id, item, category, amount, day)
                            VALUES (?, ?, ?, ?, ?)""",
                         (request.form["pet_id"], request.form["item"].strip(),
                          request.form["category"], amount, request.form["day"]))
            conn.commit()
            flash("Expense saved! 💰")
        return redirect(url_for("cost"))
    all_pets = conn.execute("SELECT * FROM pets").fetchall()
    costs = conn.execute("""
        SELECT c.*, p.name AS pet FROM costs c JOIN pets p ON p.id = c.pet_id
        ORDER BY c.day DESC""").fetchall()
    by_category = conn.execute("""
        SELECT category, SUM(amount) AS total FROM costs
        GROUP BY category ORDER BY total DESC""").fetchall()
    by_pet = conn.execute("""
        SELECT p.name, SUM(c.amount) AS total FROM costs c JOIN pets p ON p.id = c.pet_id
        GROUP BY p.id ORDER BY total DESC""").fetchall()
    total = sum(c["amount"] for c in costs)
    return render_template("cost.html", pets=all_pets, costs=costs, total=total,
                           by_category=by_category, by_pet=by_pet)


@app.route("/cost/delete/<int:cost_id>", methods=["POST"])
def delete_cost(cost_id):
    conn = get_db()
    conn.execute("DELETE FROM costs WHERE id = ?", (cost_id,))
    conn.commit()
    return redirect(url_for("cost"))


if __name__ == "__main__":
    create_tables()
    app.run(debug=True)
