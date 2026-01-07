import pandas as pd
import time
import re
import json
from geopy.geocoders import ArcGIS
from tqdm import tqdm

# ----------------------------
# Normalize Address
# ----------------------------
def normalize_address(row):
    street = str(row["block_address"]).strip()
    street = re.sub(r"\(.*?\)|\[.*?\]", "", street).strip()

    zip_code = str(row.get("zip_code", "")).strip()

    if zip_code and zip_code != "nan":
        return f"{street}, Louisville, KY {zip_code}"
    else:
        return f"{street}, Louisville, KY"

# ----------------------------
# Main Script
# ----------------------------
def main():
    print("Loading CSV...")
    df = pd.read_csv("crime_data.csv")
    print(f"Loaded {len(df)} rows from crime_data.csv")

    print("Cleaning addresses...")
    df["clean_address"] = df.apply(normalize_address, axis=1)

    # Load cache if exists
    try:
        with open("geocode_cache.json", "r") as f:
            cache = json.load(f)
    except:
        cache = {}

    unique = df["clean_address"].unique()
    print(f"Unique addresses: {len(unique)}")

    to_geocode = [a for a in unique if a not in cache]
    print(f"Addresses not in cache: {len(to_geocode)}")

    # ----------------------------
    # USE ARC GIS (FAST)
    # ----------------------------
    geolocator = ArcGIS(timeout=10)   # No API key needed!

    for addr in tqdm(to_geocode, desc="Geocoding", unit="addr"):
        try:
            loc = geolocator.geocode(addr)
            if loc:
                cache[addr] = {"lat": loc.latitude, "lon": loc.longitude}
            else:
                cache[addr] = {"lat": None, "lon": None}

        except:
            cache[addr] = {"lat": None, "lon": None}

        # Save cache every 500
        if len(cache) % 500 == 0:
            with open("geocode_cache.json", "w") as f:
                json.dump(cache, f)

    # Write cache
    with open("geocode_cache.json", "w") as f:
        json.dump(cache, f)

    # Apply coordinates
    df["lat"] = df["clean_address"].apply(lambda x: cache[x]["lat"])
    df["lon"] = df["clean_address"].apply(lambda x: cache[x]["lon"])

    # Drop missing (rare)
    df = df.dropna(subset=["lat", "lon"])

    # Save final CSV
    df.to_csv("crime_data_geocoded.csv", index=False)
    print("Wrote crime_data_geocoded.csv")
    print(f"Final rows with coordinates: {len(df)}")

if __name__ == "__main__":
    main()

