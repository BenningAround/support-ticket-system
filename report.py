# reports.py
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

DB = Path(__file__).with_name("tickets.db")

def load_df():
    conn = sqlite3.connect(DB)
    try:
        return pd.read_sql_query("SELECT * FROM tickets", conn)
    finally:
        conn.close()

def safe_get(df, candidates):
    """Return the actual column name matching any lowercased candidate."""
    lower = {c.lower(): c for c in df.columns}
    for k in candidates:
        if k in lower:
            return lower[k]
    return None

def save_bar(series, title, outfile, ylabel="Count"):
    if series.empty:
        print(f"⚠️  Nothing to plot for {title} (empty series).")
        return
    ax = series.plot(kind="bar", title=title)
    ax.set_ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(outfile)
    plt.close()
    print(f"✅ Saved {outfile}")

def main():
    if not DB.exists():
        print(f"❌ Database not found: {DB}")
        return

    df = load_df()
    if df.empty:
        print("❌ Table 'tickets' is empty.")
        return

    # ----- Status chart -----
    status_col = safe_get(df, ["status","ticket_status","state","current_status","ticket_state"])
    if status_col:
        s = (
            df[status_col]
            .astype(str).str.strip().str.lower()
            .replace({
                "opened": "open", "open ": "open", "in progress": "open",
                "in_progress": "open", "pending": "open",
                "resolve": "closed", "resolved": "closed", "close": "closed"
            })
            .replace({"nan": "unknown", "": "unknown"})
            .value_counts(dropna=False)
        )
        save_bar(s, "Ticket Status Counts", "report_status_counts.png")
    else:
        print("ℹ️  No status-like column found (tried: status/ticket_status/state/current_status/ticket_state).")

    # ----- Category chart -----
    cat_col = safe_get(df, ["category","ticket_category","type","ticket_type"])
    if cat_col:
        c = (
            df[cat_col]
            .astype(str).str.strip()
            .replace({"nan": "unknown", "": "unknown"})
            .value_counts()
            .head(10)
        )
        save_bar(c, "Tickets by Category (Top 10)", "report_category_top10.png")
    else:
        print("ℹ️  No category-like column found (tried: category/ticket_category/type/ticket_type).")

if __name__ == "__main__":
    main()
