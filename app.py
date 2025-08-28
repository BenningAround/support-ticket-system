# app.py
import sqlite3
from pathlib import Path
from flask import Flask, request, jsonify

DB_PATH = Path(__file__).with_name("tickets.db")
app = Flask(__name__)

print("🔌 Using DB:", DB_PATH.resolve())  # <-- shows which DB Flask opens

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def detect_status_col():
    with get_conn() as conn:
        cols = [r["name"] for r in conn.execute("PRAGMA table_info(tickets)")]
    lowered = {c.lower(): c for c in cols}
    for key in ["status", "ticket_status", "state", "ticket_state", "current_status"]:
        if key in lowered:
            return lowered[key]
    return None

@app.get("/meta/columns")
def meta_columns():
    with get_conn() as conn:
        cols = [dict(r) for r in conn.execute("PRAGMA table_info(tickets)")]
    return jsonify(cols)

@app.get("/tickets")
def get_tickets():
    try:
        with get_conn() as conn:
            rows = conn.execute("SELECT * FROM tickets LIMIT 1000").fetchall()
        return jsonify([dict(r) for r in rows])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.get("/tickets/open")
def get_open_tickets():
    try:
        status_col = detect_status_col()
        with get_conn() as conn:
            if not status_col:
                # No status-like column; just return data
                rows = conn.execute("SELECT * FROM tickets LIMIT 1000").fetchall()
                return jsonify([dict(r) for r in rows])

            sql = f"""
                SELECT * FROM tickets
                WHERE {status_col} IS NULL
                   OR lower({status_col}) NOT IN ('closed','resolved')
                LIMIT 1000
            """
            rows = conn.execute(sql).fetchall()
        return jsonify([dict(r) for r in rows])
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.post("/tickets")
def add_ticket():
    data = request.get_json(silent=True) or {}
    if not data:
        return jsonify({"error": "JSON body required"}), 400

    with get_conn() as conn:
        cols = [r["name"] for r in conn.execute("PRAGMA table_info(tickets)")]
    payload = {k: v for k, v in data.items() if k in cols}
    if not payload:
        return jsonify({"error": "No valid columns in payload", "allowed": cols}), 400

    cols_csv = ",".join(payload.keys())
    placeholders = ",".join([f":{c}" for c in payload])
    sql = f"INSERT INTO tickets ({cols_csv}) VALUES ({placeholders})"

    with get_conn() as conn:
        conn.execute(sql, payload)
        conn.commit()
    return jsonify({"ok": True}), 201

if __name__ == "__main__":
    # disable reloader to avoid double-start confusion
    app.run(debug=True, use_reloader=False)
