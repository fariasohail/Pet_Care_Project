import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "petcare.db")

def init_database():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # 1. Tables create karna (bilkul app.py ke mutabiq)
    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS pets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            kind TEXT,
            age INTEGER,
            owner TEXT
        );

        CREATE TABLE IF NOT EXISTS schedule (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pet_id INTEGER,
            task TEXT,
            day TEXT,
            time TEXT,
            done INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS costs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pet_id INTEGER,
            item TEXT,
            category TEXT,
            amount REAL,
            day TEXT
        );
    """)

    # 2. Check karein ke pehle se data toh nahi hai
    cursor.execute("SELECT COUNT(*) FROM pets")
    if cursor.fetchone()[0] == 0:
        # Sample Pets
        pets_data = [
            ("Bruno", "🐶 Dog", 3, "Ali"),
            ("Mimi", "🐱 Cat", 2, "Sara"),
            ("Snowy", "🐰 Rabbit", 1, "Ahmed")
        ]
        cursor.executemany(
            "INSERT INTO pets (name, kind, age, owner) VALUES (?, ?, ?, ?)",
            pets_data
        )

        # Sample Schedule
        schedule_data = [
            (1, "🍖 Feeding", "2026-12-13", "08:00", 0),
            (1, "🦮 Walk", "2026-12-13", "17:30", 0),
            (2, "🏥 Vet Visit", "2026-12-14", "11:00", 0),
            (3, "🛁 Bath", "2026-12-12", "15:00", 1)
        ]
        cursor.executemany(
            "INSERT INTO schedule (pet_id, task, day, time, done) VALUES (?, ?, ?, ?, ?)",
            schedule_data
        )

        # Sample Costs
        costs_data = [
            (1, "Dog Kibble 5kg", "Food", 3500.0, "2026-12-10"),
            (2, "Cat Litter & Treats", "Food", 1800.0, "2026-12-11"),
            (1, "Vaccination Booster", "Vet", 2500.0, "2026-12-05"),
            (3, "Chew Toy", "Toys", 600.0, "2026-12-08")
        ]
        cursor.executemany(
            "INSERT INTO costs (pet_id, item, category, amount, day) VALUES (?, ?, ?, ?, ?)",
            costs_data
        )
        print("✅ Database 'petcare.db' ban gaya hai aur sample data add ho gaya hai!")
    else:
        print("ℹ️ Database pehle se maujood hai.")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_database()