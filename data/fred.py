#!/usr/bin/env python3
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API_KEY = "1dade77407dd196872e34334aa7c71ab"

if not API_KEY:
    sys.exit("Set FRED_API_KEY first: export FRED_API_KEY='your-key'")

OUT = Path("housing-data")
OUT.mkdir(exist_ok=True)

# Public FRED series: house prices, mortgage rates, debt, and mortgage stress.
SERIES = {
    "CSUSHPINSA": "Case-Shiller national home-price index",
    "MORTGAGE30US": "30-year fixed mortgage rate",
    "TDSP": "Household debt-service ratio",
    "MDSP": "Mortgage debt-service ratio",
    "CMDEBT": "Household and nonprofit debt",
    "DRSFRMACBS": "Single-family residential mortgage delinquency rate",
}

def get_observations(series_id):
    params = urllib.parse.urlencode({
        "series_id": series_id,
        "api_key": API_KEY,
        "file_type": "json",
    })
    url = f"https://api.stlouisfed.org/fred/series/observations?{params}"
    request = urllib.request.Request(
        url, headers={"User-Agent": "housing-data-collector/1.0"}
    )

    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                payload = json.load(response)
            return payload["observations"]
        except Exception as exc:
            if attempt == 2:
                raise exc
            time.sleep(2 ** attempt)

rows = []
failed = []

for series_id, description in SERIES.items():
    print(f"Fetching {series_id}...", flush=True)
    try:
        observations = get_observations(series_id)
        # Keep a raw JSON copy for each successfully retrieved series.
        (OUT / f"{series_id}.json").write_text(
            json.dumps(observations), encoding="utf-8"
        )

        for item in observations:
            value = item.get("value", "")
            if value in ("", "."):
                continue
            rows.append({
                "date": item["date"],
                "geography": "United States",
                "series_id": series_id,
                "indicator": description,
                "value": value,
                "units": item.get("units", ""),
            })
        print(f"  OK ({len(observations)} observations)")
    except Exception as exc:
        failed.append((series_id, str(exc)))
        print(f"  FAILED: {exc} — continuing")

output = OUT / "housing_data_tidy.csv"
with output.open("w", newline="", encoding="utf-8") as f:
    columns = ["date", "geography", "series_id", "indicator", "value", "units"]
    writer = csv.DictWriter(f, fieldnames=columns)
    writer.writeheader()
    writer.writerows(sorted(rows, key=lambda r: (r["series_id"], r["date"])))

print(f"\nWrote {len(rows):,} observations to {output}")

if failed:
    print("\nSeries that failed:")
    for series_id, error in failed:
        print(f"  {series_id}: {error}")
