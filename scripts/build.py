"""Build cases.json, the summary table and the summary chart from data/cases.csv.

Usage: python scripts/build.py   (needs pandas and matplotlib)
"""
from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker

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
plt.close(fig)
print(counts)

# ---------- More charts, all built from the 19 rows ----------
N = len(df)
FIG = ROOT / "figures"
BLUE, LIGHT = "#2a6f97", "#a9c6dd"


def style(ax, title, xlabel):
    ax.set_title(title, loc="left", fontsize=12)
    ax.set_xlabel(xlabel)
    ax.spines[["top", "right"]].set_visible(False)
    ax.xaxis.get_major_locator().set_params(integer=True)


def hbar(series, title, xlabel, name, note=None, height=None):
    series = series.sort_values(ascending=True)
    fig, ax = plt.subplots(figsize=(8, height or max(2.6, 0.42 * len(series) + 1.2)))
    ax.barh(series.index, series.values, color=BLUE, height=0.6)
    for y, v in enumerate(series.values):
        ax.text(v + max(series.max() * 0.01, 0.05), y, str(v), va="center", fontsize=9)
    style(ax, title, xlabel)
    if note:
        fig.text(0.01, 0.01, note, fontsize=8, color="#555555")
    fig.tight_layout(rect=(0, 0.04 if note else 0, 1, 1))
    fig.savefig(FIG / name, dpi=150)
    plt.close(fig)


# 1. Library type (first type listed for each case)
lib_type = df["library_type"].str.split("/").str[0].str.strip()
hbar(lib_type.value_counts(), f"Cases by library type (n = {N})", "Number of cases",
     "cases_by_library_type.png", "Cases listing two types are counted under the first one.")

# 2. States (a multi-state case counts once in each state it names)
states = df["states"].str.split(";").explode().str.strip()
hbar(states.value_counts(), f"States named in the cases (n = {N} cases)", "Number of cases naming the state",
     "cases_by_state.png", "A multi-state project counts once in each state it names, so bars add up to more than 19.")

# 3. Funder (grouped)
def funder_group(f):
    if f.startswith("IMLS"):
        return "IMLS"
    return f if f else "Not stated in source"
hbar(df["funder"].map(funder_group).value_counts(), f"Cases by funder (n = {N})", "Number of cases",
     "cases_by_funder.png")

# 4. Start year (first year in the year field)
start = df["year"].str.extract(r"(\d{4})")[0].fillna("Not stated")
order = sorted([y for y in start.unique() if y != "Not stated"]) + (["Not stated"] if (start == "Not stated").any() else [])
yc = start.value_counts().reindex(order)
fig, ax = plt.subplots(figsize=(8, 3.4))
ax.bar(yc.index, yc.values, color=[LIGHT if i == "Not stated" else BLUE for i in yc.index], width=0.6)
for x, v in enumerate(yc.values):
    ax.text(x, v + 0.08, str(v), ha="center", fontsize=9)
ax.set_title(f"Cases by start year (n = {N})", loc="left", fontsize=12)
ax.set_ylabel("Number of cases")
ax.spines[["top", "right"]].set_visible(False)
ax.yaxis.get_major_locator().set_params(integer=True)
fig.text(0.01, 0.01, "Year as stated in the source or taken from an IMLS log number.", fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig(FIG / "cases_by_year.png", dpi=150)
plt.close(fig)

# 5. Use area by library type matrix
mat = pd.crosstab(df["ai_area"], lib_type).reindex(AREAS, fill_value=0)
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.imshow(mat.values, cmap="Blues", vmin=0, vmax=max(mat.values.max(), 1) * 1.2, aspect="auto")
ax.set_xticks(range(len(mat.columns)), mat.columns)
ax.set_yticks(range(len(mat.index)), mat.index)
for i in range(mat.shape[0]):
    for j in range(mat.shape[1]):
        v = mat.values[i, j]
        ax.text(j, i, str(v) if v else "", ha="center", va="center", fontsize=10,
                color="white" if v >= 4 else "#1a1a1a")
ax.set_title(f"AI use area by library type (n = {N})", loc="left", fontsize=12)
ax.tick_params(length=0)
for side in ax.spines.values():
    side.set_visible(False)
fig.tight_layout()
fig.savefig(FIG / "area_by_library_type.png", dpi=150)
plt.close(fig)
mat.to_csv(FIG / "area_by_library_type.csv")

# 6. Dollar amounts named in sources
amt = df[df["amount_usd"] != ""].copy()
amt["amount"] = amt["amount_usd"].astype(float)
amt = amt.sort_values("amount")
fig, ax = plt.subplots(figsize=(8, 0.5 * len(amt) + 1.4))
ax.barh(amt["title"], amt["amount"], color=BLUE, height=0.6)
for y, v in enumerate(amt["amount"]):
    ax.text(v + amt["amount"].max() * 0.01, y, f"${v:,.0f}", va="center", fontsize=9)
style(ax, f"Dollar amounts named in sources ({len(amt)} of {N} cases)", "US dollars")
ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"${x / 1e6:g}M"))
ax.set_xlim(right=amt["amount"].max() * 1.25)
fig.text(0.01, 0.01, "Some IMLS figures are requested amounts; see amount_note in cases.csv.", fontsize=8, color="#555555")
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(FIG / "funding_amounts.png", dpi=150)
plt.close(fig)
print(mat)
