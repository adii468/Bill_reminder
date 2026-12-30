import sqlite3
from contextlib import closing
from datetime import date, timedelta

DB_FILE = "bills.db"


def run(sql, values=()):
    """Run one statement, save it and return the rows."""
    with closing(sqlite3.connect(DB_FILE)) as db, db:
        return db.execute(sql, values).fetchall()


def add_bill(name, amount, due):
    run("INSERT INTO bills (name, amount, due_date) VALUES (?, ?, ?)", (name, amount, due))


def setup():
    """Create the table and add sample bills the first time."""
    run("""CREATE TABLE IF NOT EXISTS bills (
        id INTEGER PRIMARY KEY, name TEXT, amount REAL, due_date TEXT, paid_on TEXT)""")
    if run("SELECT COUNT(*) FROM bills")[0][0]:
        return
    today = date.today()
    # name, amount, due in days (negative = past)
    for name, amount, days in [("Electricity", 1340, -2), ("Wifi", 699, 1),
                               ("Mobile recharge", 299, 4), ("Water bill", 250, 6),
                               ("Netflix", 199, 12), ("Spotify", 119, 18), ("Gym", 1000, 25)]:
        add_bill(name, amount, (today + timedelta(days=days)).isoformat())
    # already paid bills, so the monthly chart has something to show
    for name, amount, days_ago in [("Electricity", 1180, 35), ("Wifi", 699, 33),
                                   ("Gym", 1000, 62), ("Electricity", 1420, 65)]:
        paid = (today - timedelta(days=days_ago)).isoformat()
        run("INSERT INTO bills (name, amount, due_date, paid_on) VALUES (?, ?, ?, ?)",
            (name, amount, paid, paid))
