# build_crime_map.py
import pandas as pd
import json
from datetime import datetime

CSV_FILE = "crime_data_geocoded.csv"
POINTS_FILE = "points.json"
FILTERS_FILE = "filter_options.json"

# -------------------------------------------------------
# Load CSV
# -------------------------------------------------------
df = pd.read_csv(CSV_FILE, dtype=str, low_memory=False)

# Required fields (updated to match new CSV schema)
required = [
    "date_occurred", "offense_classification", "block_address",
    "offense_code_name", "zip_code", "lat", "lon"
]

for col in required:
    if col not in df.columns:
        df[col] = ""

# -------------------------------------------------------
# Convert lat/lon to numbers and drop rows missing them
# -------------------------------------------------------
df["lat"] = pd.to_numeric(df["lat"], errors="coerce")
df["lon"] = pd.to_numeric(df["lon"], errors="coerce")
df = df.dropna(subset=["lat", "lon"])

# -------------------------------------------------------
# Clean date
# -------------------------------------------------------
def fix_date(val):
    try:
        return str(pd.to_datetime(val).date())
    except:
        return ""

df["date_clean"] = df["date_occurred"].apply(fix_date)

# -------------------------------------------------------
# Basic string cleaner
# -------------------------------------------------------
def clean_str(v):
    if v is None:
        return ""
    if isinstance(v, float) and pd.isna(v):
        return ""
    return str(v).strip()

# -------------------------------------------------------
# Build point objects
# -------------------------------------------------------
points = []
for _, row in df.iterrows():
    points.append({
        "lat": float(row["lat"]),
        "lon": float(row["lon"]),
        "offense_classification": clean_str(row["offense_classification"]),
        "offense_code_name": clean_str(row["offense_code_name"]),
        "date_occurred": row["date_clean"],
        "block_address": clean_str(row["block_address"]),
        "zip_code": clean_str(row["zip_code"]),
    })

with open(POINTS_FILE, "w", encoding="utf8") as f:
    json.dump(points, f, indent=2, ensure_ascii=False)

# -------------------------------------------------------
# Build filters
# -------------------------------------------------------
offenses = sorted({
    p["offense_classification"]
    for p in points
    if p["offense_classification"]
})

def valid_zip(z):
    if not z:
        return False
    z = z.split()[0]
    return z.isdigit() and len(z) == 5

zips = sorted({
    p["zip_code"].split()[0]
    for p in points
    if valid_zip(p["zip_code"])
})

dates = sorted([p["date_occurred"] for p in points if p["date_occurred"]])
date_min = dates[0] if dates else ""
date_max = dates[-1] if dates else ""

filters = {
    "offenses": offenses,
    "zips": zips,
    "date_min": date_min,
    "date_max": date_max,
    "count": len(points)
}

with open(FILTERS_FILE, "w", encoding="utf8") as f:
    json.dump(filters, f, indent=2, ensure_ascii=False)

print(f"\n✔ Wrote {POINTS_FILE} with {len(points)} points")
print(f"✔ Wrote {FILTERS_FILE} (offenses: {len(offenses)}, zips: {len(zips)})")
print("Done!")
