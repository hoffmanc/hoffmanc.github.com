#!/usr/bin/env python3
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

df = pd.read_csv("data/housing.csv")
fig, ax = plt.subplots(figsize=(11, 5))
df = df[df["hpi_type"].isin(["traditional", "manufactured"])].copy()
df = df.sort_values(["yr", "period"])
months = df["period"].map({1: 1, 2: 4, 3: 7, 4: 10})
df["date"] = pd.to_datetime(
    {"year": df["yr"], "month": months, "day": 1}
)
for hpi_type, group in df.groupby("hpi_type"):
    ax.plot(group["date"], group["index_nsa"], label=hpi_type.title())

ax.set(
    title="House Price Index - National (Quarterly)",
    xlabel="Date",
    ylabel="House Price Index",
)

ax.grid(True, alpha=0.3)
ax.legend()
fig.autofmt_xdate()
plt.tight_layout()
fig.savefig("data/housing_price_index.png", dpi=300, bbox_inches="tight")
