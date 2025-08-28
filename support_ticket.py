import pandas as pd
from pathlib import Path

# Safer way: file is in the same folder as this script
CSV_PATH = Path(__file__).with_name("customer_support_tickets.csv")

print("Reading:", CSV_PATH)
df = pd.read_csv(CSV_PATH)

print("✅ Loaded! Shape:", df.shape)
print(df.head())
