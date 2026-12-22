"""Build cases.json, the summary table and the summary chart from data/cases.csv.

Usage: python scripts/build.py   (needs pandas and matplotlib)
"""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
AREAS = [
    "AI literacy and civic engagement",
    "Policy and governance",
    "Discovery and reference agents",
    "Metadata and cataloging automation",
    "Accessibility",
    "Workforce development",
]

df = pd.read_csv(ROOT / "data" / "cases.csv", dtype=str).fillna("")
assert set(df["ai_area"]) <= set(AREAS), "unknown ai_area value"

records = df.to_dict(orient="records")
(ROOT / "data" / "cases.json").write_text(json.dumps({"cases": records}, indent=2, ensure_ascii=False) + "\n")

counts = df.groupby(["ai_area", "verification"]).size().unstack(fill_value=0).reindex(AREAS, fill_value=0)
for col in ["verified", "partly verified", "unverified"]:
    if col not in counts:
        counts[col] = 0
counts = counts[["verified", "partly verified", "unverified"]]
counts["total"] = counts.sum(axis=1)

lines = ["| AI use area | Cases | Verified | Partly verified | Unverified |", "|---|---:|---:|---:|---:|"]
for area, r in counts.iterrows():
    lines.append(f"| {area} | {r.total} | {r['verified']} | {r['partly verified']} | {r['unverified']} |")
lines.append(f"| **All** | **{counts.total.sum()}** | {counts['verified'].sum()} | {counts['partly verified'].sum()} | {counts['unverified'].sum()} |")
(ROOT / "figures" / "summary_table.md").write_text("\n".join(lines) + "\n")

fig, ax = plt.subplots(figsize=(8, 4.2))
left = [0] * len(counts)
colors = {"verified": "#2a6f97", "partly verified": "#8fb8d6", "unverified": "#c9c9c9"}
for col in ["verified", "partly verified", "unverified"]:
    ax.barh(counts.index, counts[col], left=left, color=colors[col], label=col, height=0.6)
    left = [a + b for a, b in zip(left, counts[col])]
ax.invert_yaxis()
ax.set_xlabel("Number of cases")
ax.set_title("AI in US libraries: cases by use area", loc="left", fontsize=12)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="lower right")
ax.xaxis.get_major_locator().set_params(integer=True)
fig.tight_layout()
fig.savefig(ROOT / "figures" / "cases_by_area.png", dpi=150)
print(counts)
