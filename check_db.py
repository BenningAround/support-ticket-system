# check_db.py
import sqlite3, pathlib
p = pathlib.Path("tickets.db")
print("Using:", p.resolve())
conn = sqlite3.connect(p)
print(conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall())
print(conn.execute("PRAGMA table_info(tickets)").fetchall())
conn.close()
