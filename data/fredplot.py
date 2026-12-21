from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

file = Path("housing-data/housing_data_tidy.csv")
df = pd.read_csv(file, parse_dates=["date"])

# Use only indicators available in the collated FRED file.
wanted = {
    "CSUSHPINSA": ("Home prices (Case-Shiller index)", "Index"),
    "DRSFRMACBS": ("Single-family mortgage delinquency rate", "Percent"),
    "MDSP": ("Mortgage debt-service ratio", "Percent of disposable income"),
    "MORTGAGE30US": ("30-year fixed mortgage rate", "Percent"),
    "TDSP": ("Household debt-service ratio", "Percent of disposable income"),
}

df["value"] = pd.to_numeric(df["value"], errors="coerce")
available = [s for s in wanted if s in set(df["series_id"])]
if not available:
    raise SystemExit("No matching series in the CSV. Check its series_id column.")

fig, axes = plt.subplots(
    len(available), 1, figsize=(12, 2.8 * len(available)),
    sharex=True, constrained_layout=True
)
if len(available) == 1:
    axes = [axes]

for ax, series_id in zip(axes, available):
    rows = df[df["series_id"] == series_id].dropna(subset=["date", "value"])
    rows = rows.sort_values("date")
    title, ylabel = wanted[series_id]
    ax.plot(rows["date"], rows["value"], linewidth=1.5)
    ax.axvspan(pd.Timestamp("2007-12-01"), pd.Timestamp("2009-06-30"),
               color="gray", alpha=0.2, label="NBER recession (Dec 2007–Jun 2009)")
    ax.set_title(title, loc="left")
    ax.set_ylabel(ylabel)
    ax.grid(True, alpha=0.25)

axes[0].legend(loc="upper left", fontsize=8)
axes[-1].set_xlabel("Date")
fig.suptitle("U.S. housing and mortgage stress indicators", fontsize=14)
fig.savefig("housing_crisis_timeline.png", dpi=180)
plt.show()
