# db_setup.py
import pandas as pd
import sqlite3
from pathlib import Path

# ----- Paths -----
CSV_PATH = Path(__file__).with_name("customer_support_tickets.csv")
DB_PATH  = Path(__file__).with_name("tickets.db")
TABLE    = "tickets"

print(f"📄 Reading CSV: {CSV_PATH}")
df = pd.read_csv(CSV_PATH, low_memory=False)

# ----- Clean & normalise -----
# snake_case column names
df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

# common date columns to try parsing (only if they exist)
date_cols = [
    "created_at", "updated_at", "created_time", "updated_time",
    "time_to_resolution", "resolved_at"
]
for col in date_cols:
    if col in df.columns:
        df[col] = pd.to_datetime(df[col], errors="coerce")

# normalise status if present → 'open' or 'closed'
if "status" in df.columns:
    df["status"] = (
        df["status"]
        .astype(str).str.strip().str.lower()
        .replace({
            "opened": "open",
            "new": "open",
            "pending": "open",
            "in progress": "open",
            "in_progress": "open",
            "resolve": "closed",
            "resolved": "closed",
            "close": "closed",
            "closed": "closed"
        })
    )

# strip whitespace from object columns
for col in df.columns:
    if pd.api.types.is_object_dtype(df[col]):
        df[col] = df[col].astype(str).str.strip()

print(f"🧹 Cleaned columns: {list(df.columns)}")
print(f"👀 Preview:\n{df.head(3)}")

# ----- Write to SQLite -----
print(f"💾 Writing to SQLite: {DB_PATH} (table '{TABLE}')")
conn = sqlite3.connect(DB_PATH)
df.to_sql(TABLE, conn, if_exists="replace", index=False)

# helpful indexes (create if columns exist)
cur = conn.cursor()
def safe_index(col):
    if col in df.columns:
        try:
            cur.execute(f"CREATE INDEX IF NOT EXISTS idx_{TABLE}_{col} ON {TABLE}({col})")
        except Exception as e:
            print(f"Index on {col} skipped: {e}")

for c in ["status", "category", "priority"]:
    safe_index(c)

conn.commit()

# quick summary checks
row_count = cur.execute(f"SELECT COUNT(*) FROM {TABLE}").fetchone()[0]
open_count = None
if "status" in df.columns:
    open_count = cur.execute(
        f"SELECT COUNT(*) FROM {TABLE} WHERE status IS NULL OR status <> 'closed'"
    ).fetchone()[0]

conn.close()

print("✅ Done!")
print(f"   Rows saved: {row_count}")
if open_count is not None:
    print(f"   Open-ish tickets (status != 'closed'): {open_count}")
print(f"   DB file: {DB_PATH.resolve()}")
