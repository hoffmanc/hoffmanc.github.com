#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys
import pandas as pd

ROOT = Path("housing-data")
ROOT.mkdir(exist_ok=True)

def download(name, url, user_agent=None):
    dest = ROOT / name
    cmd = [
        "curl", "--fail", "--location", "--show-error", "--silent",
        "--retry", "2", "--retry-delay", "1", url, "--output", str(dest),
    ]
    if user_agent:
        cmd[1:1] = ["--user-agent", user_agent]

    print(f"Downloading {name}...", flush=True)
    result = subprocess.run(cmd, check=False)
    if result.returncode:
        dest.unlink(missing_ok=True)
        print(f"  FAILED; continuing.")
    else:
        print("  OK")

# Download attempts: failures are reported, but do not stop later downloads.
for series in (
    "CSUSHPINSA", "MORTGAGE30US", "TDSP", "MDSP",
    "CMDEBT", "DRCRELEXFACBS",
):
    download(
        f"fred_{series}.csv",
        f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={series}",
    )

download(
    "fhfa_hpi_master.csv",
    "https://www.fhfa.gov/hpi/download/monthly/hpi_master.csv",
)
bls = "https://download.bls.gov/pub/time.series/la/"
ua = "Mozilla/5.0 (compatible; public-data-download/1.0)"
for name in (
    "la.data.2.AllStatesU", "la.data.3.AllStatesS",
    "la.data.64.County", "la.series",
):
    download(name, bls + name, ua)

expected = [
    "fred_CSUSHPINSA.csv", "fred_MORTGAGE30US.csv", "fred_TDSP.csv",
    "fred_MDSP.csv", "fred_CMDEBT.csv", "fred_DRCRELEXFACBS.csv",
    "fhfa_hpi_master.csv", "la.data.2.AllStatesU",
    "la.data.3.AllStatesS", "la.data.64.County", "la.series",
]
missing = [name for name in expected if not (ROOT / name).is_file()]
if missing:
    print("\nMissing files (skipped during collation):")
    for name in missing:
        print(f"  - {name}")
else:
    print("\nAll expected files downloaded.")

parts = []

# FRED: one row per date and indicator.
for f in ROOT.glob("fred_*.csv"):
    try:
        df = pd.read_csv(f)
        date_col = next(c for c in df.columns if c.lower() in ("observation_date", "date"))
        value_col = next(c for c in df.columns if c != date_col)
        parts.append(pd.DataFrame({
            "date": pd.to_datetime(df[date_col], errors="coerce"),
            "geo": "US",
            "indicator": value_col,
            "value": pd.to_numeric(df[value_col], errors="coerce"),
            "source": f.stem,
        }))
    except Exception as e:
        print(f"Could not parse {f.name}: {e}")

# FHFA: monthly, not seasonally adjusted index.
f = ROOT / "fhfa_hpi_master.csv"
if f.is_file():
    try:
        df = pd.read_csv(f)
        df.columns = df.columns.str.strip().str.lower()
        df = df[df["frequency"].astype(str).str.lower().str.contains("monthly")]
        parts.append(pd.DataFrame({
            "date": pd.to_datetime(
                df["yr"].astype(str) + "-" +
                df["period"].astype(str).str.zfill(2) + "-01",
                errors="coerce",
            ),
            "geo": df["place_name"].astype(str),
            "indicator": "fhfa_" + df["hpi_type"].astype(str) + "_" +
                         df["hpi_flavor"].astype(str) + "_index_nsa",
            "value": pd.to_numeric(df["index_nsa"], errors="coerce"),
            "source": "fhfa_hpi_master",
        }))
    except Exception as e:
        print(f"Could not parse {f.name}: {e}")

# BLS LAUS: monthly observations; merge in descriptive series titles if available.
series_file = ROOT / "la.series"
series = None
if series_file.is_file():
    try:
        series = pd.read_csv(series_file, sep="\t", dtype=str)
        series.columns = series.columns.str.strip()
        series["series_id"] = series["series_id"].str.strip()
    except Exception as e:
        print(f"Could not parse {series_file.name}: {e}")

for name in ("la.data.2.AllStatesU", "la.data.3.AllStatesS", "la.data.64.County"):
    f = ROOT / name
    if not f.is_file():
        continue
    try:
        df = pd.read_csv(f, sep="\t", dtype=str)
        df.columns = df.columns.str.strip()
        for col in ("series_id", "period", "year", "value"):
            df[col] = df[col].str.strip()

        # M01–M12 are months; exclude annual average M13.
        df = df[df["period"].str.fullmatch(r"M(0[1-9]|1[0-2])", na=False)].copy()
        df["date"] = pd.to_datetime(
            df["year"] + "-" + df["period"].str[1:] + "-01",
            errors="coerce",
        )
        if series is not None:
            df = df.merge(series, on="series_id", how="left")

        title_col = next(
            (c for c in df.columns if c.lower() == "series_title"), None
        )
        parts.append(pd.DataFrame({
            "date": df["date"],
            "geo": df["series_id"],
            "indicator": df[title_col].fillna(df["series_id"])
                         if title_col else df["series_id"],
            "value": pd.to_numeric(df["value"], errors="coerce"),
            "source": name,
        }))
    except Exception as e:
        print(f"Could not parse {f.name}: {e}")

if not parts:
    sys.exit("No usable data files found; nothing to collate.")

out = pd.concat(parts, ignore_index=True)
out = out.dropna(subset=["date", "value"])
out = out.sort_values(["geo", "indicator", "date"])
target = ROOT / "housing_data_tidy.csv"
out.to_csv(target, index=False)
print(f"\nWrote {len(out):,} rows to {target}")
