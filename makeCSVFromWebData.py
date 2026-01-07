#!/usr/bin/env python3
import argparse, csv, time, requests, datetime

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; louisville-crime-subset/1.1)"}
LAYER_URL = "https://services1.arcgis.com/79kfd2K6fskCAkyg/ArcGIS/rest/services/crimedata2024/FeatureServer/0"

def get_meta():
    r = requests.get(LAYER_URL, params={"f": "json"}, headers=HEADERS, timeout=60)
    r.raise_for_status()
    j = r.json()
    return j["objectIdField"], int(j.get("maxRecordCount", 1000))

def fetch_page(out_fields, where, oid_field, offset, page_size):
    q = LAYER_URL.rstrip("/") + "/query"
    params = {
        "where": where,
        "outFields": ",".join(out_fields),
        "returnGeometry": "false",
        "orderByFields": f"{oid_field} ASC",
        "resultOffset": offset,
        "resultRecordCount": page_size,
        "f": "json",
    }
    r = requests.get(q, params=params, headers=HEADERS, timeout=120)
    r.raise_for_status()
    return r.json().get("features", [])

def convert_date(value):
    """Convert ArcGIS timestamp (milliseconds since epoch) to human-readable format."""
    if isinstance(value, (int, float)):
        try:
            return datetime.datetime.fromtimestamp(value / 1000).strftime("%Y-%m-%d %H:%M:%S")
        except Exception:
            return ""
    return value or ""

def main():
    ap = argparse.ArgumentParser(description="Export selected columns from Louisville Crime Data 2024.")
    ap.add_argument("--out", default="better_crime_subset.csv", help="Output CSV filename")
    ap.add_argument("--where", default="1=1", help="Optional ArcGIS SQL filter (default: all rows)")
    args = ap.parse_args()

    # Updated field list (removed offense_code_name)
    out_fields = [
        "date_occurred",
        "offense_classification",
        "block_address",
        "zip_code"
    ]

    oid_field, page_size = get_meta()

    total = 0
    offset = 0
    wrote_header = False

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        while True:
            feats = fetch_page(out_fields, args.where, oid_field, offset, page_size)
            if not feats:
                break
            if not wrote_header:
                w.writerow(out_fields)
                wrote_header = True
            for ft in feats:
                a = ft.get("attributes", {})
                row = []
                for col in out_fields:
                    val = a.get(col)
                    if col == "date_occurred":
                        val = convert_date(val)
                    row.append(val)
                w.writerow(row)
                total += 1
            if len(feats) < page_size:
                break
            offset += len(feats)
            time.sleep(0.15)  # be polite

    print(f"Done. Wrote {total} rows to {args.out}")

if __name__ == "__main__":
    main()
