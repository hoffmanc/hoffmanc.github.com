#!/usr/bin/env python3
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/housing.csv")

# Convert year and month number into a date for the timeline
df["date"] = pd.to_datetime(
    df["yr"].astype(str) + "-" + df["period"].astype(str).str.zfill(2) + "-01"
)

df = df.sort_values("date")

fig, ax = plt.subplots(figsize=(11, 5))
ax.plot(df["date"], df["index_nsa"], label="Not seasonally adjusted")
ax.plot(df["date"], df["index_sa"], label="Seasonally adjusted")

ax.set(
    title="East North Central Division — House Price Index",
    xlabel="Date",
    ylabel="House Price Index",
)
ax.grid(True, alpha=0.3)
ax.legend()
fig.autofmt_xdate()
plt.tight_layout()
plt.show()
