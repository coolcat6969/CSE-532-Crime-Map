#!/usr/bin/env python3
"""
Stable-sort a crime CSV by existing columns only (no helper columns written).

Order:
  1) location (built from ZIP + Block, computed only in-memory)
  2) period   (day if 08:00–19:59, else night; unknown last)
  3) hour     (0–23 within the period; unknown last)
  4) crime    (offense_classification)
  5) datetime (final tiebreaker)

Expected existing columns from your downloader:
  - date_occurred (readable: "YYYY-MM-DD HH:MM:SS")
  - offense_classification
  - block_address
  - zip_code
"""

from __future__ import annotations
from pathlib import Path
import pandas as pd

# ========= EDIT THESE TWO LINES AND PRESS RUN IN VS CODE =========
INPUT_CSV  = r"C:\Users\rlove\OneDrive\Documents\other\better_crime_subset.csv"
OUTPUT_CSV = r"C:\Users\rlove\OneDrive\Documents\other\better_crime_sorted.csv"
# ================================================================


def _period_from_hour(h) -> int:
    """
    Map hour to an order value:
    day = 6:00 (6) through 19:30 (~19)
    night = all other times
    unknown = NaN
    """
    if pd.isna(h):
        return 2  # unknown last
    h = float(h)
    # treat any hour >=6 and <=19.5 (~7:30 PM) as day
    return 0 if 6 <= h <= 19.5 else 1



def _build_location_key(zip_val, block_val) -> str:
    """
    Build a deterministic location string from existing columns only.
    (No lat/lon or neighborhood required.)
    """
    parts = []
    if pd.notna(zip_val) and str(zip_val).strip():
        # normalize ZIP like "40202.0" -> "40202"
        parts.append(f"ZIP:{str(zip_val).split('.')[0]}")
    if pd.notna(block_val) and str(block_val).strip():
        parts.append(f"BLK:{str(block_val).strip()}")
    return " | ".join(parts) if parts else "UNKNOWN"


def sort_crimes_in_memory_only(input_csv: Path, output_csv: Path) -> None:
    df = pd.read_csv(input_csv)

    # Soft checks for expected columns; if missing, create safe fallbacks
    dt_col   = "date_occurred" if "date_occurred" in df.columns else None
    crimecol = "offense_classification" if "offense_classification" in df.columns else None
    zipcol   = "zip_code" if "zip_code" in df.columns else None
    blkcol   = "block_address" if "block_address" in df.columns else None

    # Parse datetime (only in memory)
    if dt_col:
        dt = pd.to_datetime(df[dt_col], errors="coerce", utc=False)
    else:
        dt = pd.Series(pd.NaT, index=df.index)

    # Hour + period order (in memory)
    hour = pd.to_datetime(dt, errors="coerce").dt.hour
    period_order = hour.map(_period_from_hour)

    # Crime key from existing column
    if crimecol and crimecol in df.columns:
        crime_key = df[crimecol].astype("string").fillna("unknown").str.strip()
    else:
        crime_key = pd.Series(["unknown"] * len(df), dtype="string")

    # Location key from existing columns
    zip_vals = df[zipcol] if zipcol in df.columns else pd.Series([None] * len(df))
    blk_vals = df[blkcol] if blkcol in df.columns else pd.Series([None] * len(df))
    loc_key = [_build_location_key(z, b) for z, b in zip(zip_vals, blk_vals)]

    # Hour within period; unknown hours sort last within their period
    hour_for_sort = hour.fillna(24).astype(int)

    # Do a stable multi-key sort using temporary columns via assign()
    df_sorted = (
        df.assign(
            __loc_key=loc_key,
            __period_order=period_order,
            __hour_for_sort=hour_for_sort,
            __crime_key=crime_key,
            __dt=dt,
        )
        .sort_values(
            by=["__loc_key", "__period_order", "__hour_for_sort", "__crime_key", "__dt"],
            kind="mergesort",
        )
        .drop(columns=["__loc_key", "__period_order", "__hour_for_sort", "__crime_key", "__dt"])
        .reset_index(drop=True)
    )

    # Write ONLY the original columns back out (no helpers)
    df_sorted.to_csv(output_csv, index=False)
    print(f"Sorted file written to: {output_csv}")


if __name__ == "__main__":
    sort_crimes_in_memory_only(Path(INPUT_CSV), Path(OUTPUT_CSV))
