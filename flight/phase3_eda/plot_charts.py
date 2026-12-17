from pathlib import Path
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT.parent / "phase2_cleaning" / "flights_merged_clean.csv"
OUT = ROOT / "charts"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "figure.dpi": 130,
    "savefig.dpi": 150,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "grid.alpha": 0.25,
    "grid.linestyle": "--",
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
})

FLIGHT_COLOR = "#1f77b4"
ACCENT = "#d95f02"
ONTIME_COLOR = "#4c9a8b"
DELAY_COLOR = "#d9534f"
TEXT_BG = dict(facecolor="white", alpha=0.82, edgecolor="none", pad=0.9)
DOW_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DOW_SHORT = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

df = pd.read_csv(DATA_PATH)
base = df["class"].mean() * 100

# 1. Target balance & arrival delay distribution
fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6))
counts = df["class"].value_counts().sort_index()
bars = axes[0].bar(
    ["On-time (<15 min)\nclass = 0", "Delayed (>=15 min)\nclass = 1"],
    counts.values, color=[ONTIME_COLOR, DELAY_COLOR], width=0.58, edgecolor="black", linewidth=0.6
)
for b, cnt in zip(bars, counts.values):
    axes[0].text(b.get_x() + b.get_width() / 2, cnt + 150, f"{cnt:,}\n({cnt / len(df) * 100:.2f}%)",
                 ha="center", va="bottom", fontweight="bold")
axes[0].set_ylim(0, counts.max() * 1.18)
axes[0].set_ylabel("Number of flights")
axes[0].set_title(f"Flights: Target Class Balance (n = {len(df):,})")
axes[0].grid(axis="x", visible=False)

clipped = df["arr_delay"].clip(-65, 180)
axes[1].hist(clipped, bins=49, color=FLIGHT_COLOR, alpha=0.82, edgecolor="white", linewidth=0.4)
axes[1].axvline(15, color=DELAY_COLOR, linestyle="--", linewidth=1.8, label="Threshold (15 min)")
axes[1].axvline(df["arr_delay"].median(), color="#111111", linestyle="-", linewidth=1.6,
                label=f"Median ({df['arr_delay'].median():.1f} min)")
axes[1].axvline(df["arr_delay"].mean(), color=ACCENT, linestyle=":", linewidth=2.0,
                label=f"Mean ({df['arr_delay'].mean():.1f} min)")
axes[1].text(
    0.98, 0.72,
    f"Full range: {df['arr_delay'].min():.0f} to {df['arr_delay'].max():.0f} min\n"
    f"p95 = {df['arr_delay'].quantile(0.95):.0f} | p99 = {df['arr_delay'].quantile(0.99):.0f}\n"
    f"Early (<0): {(df['arr_delay'] < 0).sum():,}\n"
    f"Clipped >180: {(df['arr_delay'] > 180).sum():,}",
    transform=axes[1].transAxes, ha="right", va="top", fontsize=9,
    bbox=dict(boxstyle="round,pad=0.4", facecolor="#f8f9fa", edgecolor="#cccccc"),
)
axes[1].set_xlabel("Arrival delay (minutes, clipped at [-65, 180])")
axes[1].set_ylabel("Number of flights")
axes[1].set_title("Flights: Arrival Delay Distribution")
axes[1].legend(loc="upper right", fontsize=8.5, frameon=True)
fig.tight_layout()
fig.savefig(OUT / "01_target_and_delay_dist.png", bbox_inches="tight")
plt.close(fig)

# 2. Delay rate by airline & major routes (n >= 50)
fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
air = df.groupby("airline").agg(n=("class", "count"), rate=("class", "mean")).sort_values("rate")
air["rate_pct"] = air["rate"] * 100
bars = axes[0].barh(
    air.index, air["rate_pct"],
    color=["#999999" if n < 50 else FLIGHT_COLOR for n in air["n"]],
    edgecolor="black", linewidth=0.5,
)
axes[0].axvline(base, color=DELAY_COLOR, linestyle="--", linewidth=1.4, label=f"Overall ({base:.2f}%)")
for b, pct, n in zip(bars, air["rate_pct"], air["n"]):
    flag = " *" if n < 50 else ""
    axes[0].text(pct + 0.8, b.get_y() + b.get_height() / 2,
                 f"{pct:.1f}% (n={int(n):,}){flag}", va="center", fontsize=8.8, bbox=TEXT_BG)
axes[0].set_xlim(0, 72)
axes[0].set_xlabel("Delay rate (% with arr_delay >= 15 min)")
axes[0].set_title("Flights: Delay Rate by Airline (* small sample)")
axes[0].legend(loc="lower right", fontsize=8.5)
axes[0].grid(axis="y", visible=False)

df["route"] = df["origin"] + " -> " + df["dest"]
rt = df.groupby("route").agg(n=("class", "count"), rate=("class", "mean"))
rt = rt[rt["n"] >= 50].sort_values("rate")
rt["rate_pct"] = rt["rate"] * 100
bars2 = axes[1].barh(rt.index, rt["rate_pct"], color="#3b82b8", edgecolor="black", linewidth=0.5, height=0.55)
axes[1].axvline(base, color=DELAY_COLOR, linestyle="--", linewidth=1.4, label=f"Overall ({base:.2f}%)")
for b, pct, n in zip(bars2, rt["rate_pct"], rt["n"]):
    axes[1].text(pct + 0.8, b.get_y() + b.get_height() / 2,
                 f"{pct:.1f}% (n={int(n):,})", va="center", fontsize=9, bbox=TEXT_BG)
axes[1].set_xlim(0, 58)
axes[1].set_xlabel("Delay rate (% with arr_delay >= 15 min)")
axes[1].set_title("Flights: Delay Rate by Major Route (n >= 50)")
axes[1].legend(loc="lower right", fontsize=8.5)
axes[1].grid(axis="y", visible=False)
fig.tight_layout()
fig.savefig(OUT / "02_delay_by_airline_and_route.png", bbox_inches="tight")
plt.close(fig)

# 3. Delay rate & volume by departure hour, plus day of week
fig, axes = plt.subplots(1, 2, figsize=(13, 4.6))
hr = df.groupby("sched_dep_hour").agg(n=("class", "count"), rate=("class", "mean"))
hr["rate_pct"] = hr["rate"] * 100
ax_twin = axes[0].twinx()
ax_twin.bar(hr.index, hr["n"], color="#dbe6f1", alpha=0.85, width=0.75, label="Flight count")
ax_twin.set_ylabel("Number of flights", color="#5a7691")
ax_twin.set_ylim(0, hr["n"].max() * 1.4)
ax_twin.spines["top"].set_visible(False)
ax_twin.grid(False)
axes[0].set_zorder(ax_twin.get_zorder() + 1)
axes[0].patch.set_visible(False)
axes[0].plot(hr.index, hr["rate_pct"], marker="o", color=FLIGHT_COLOR, linewidth=2.2, markersize=5.5, label="Delay rate (%)")
axes[0].axhline(base, color=DELAY_COLOR, linestyle="--", linewidth=1.3, label=f"Overall ({base:.2f}%)")
axes[0].set_xticks(range(0, 24, 2))
axes[0].set_ylim(0, 62)
axes[0].set_xlabel("Scheduled departure hour (0-23)")
axes[0].set_ylabel("Delay rate (%)", color=FLIGHT_COLOR)
axes[0].set_title("Flights: Delay Rate & Volume by Departure Hour")
h1, l1 = axes[0].get_legend_handles_labels()
h2, l2 = ax_twin.get_legend_handles_labels()
axes[0].legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8.2)

dow = df.groupby("day_of_week").agg(n=("class", "count"), rate=("class", "mean")).reindex(DOW_ORDER)
dow["rate_pct"] = dow["rate"] * 100
bars = axes[1].bar(
    DOW_SHORT, dow["rate_pct"],
    color=[ACCENT if d in ("Saturday", "Sunday") else FLIGHT_COLOR for d in DOW_ORDER],
    edgecolor="black", linewidth=0.5, width=0.62,
)
axes[1].axhline(base, color=DELAY_COLOR, linestyle="--", linewidth=1.4)
for b, pct in zip(bars, dow["rate_pct"]):
    axes[1].text(b.get_x() + b.get_width() / 2, pct + 0.8, f"{pct:.1f}%", ha="center", va="bottom", fontsize=9)
axes[1].set_ylim(0, 48)
axes[1].set_ylabel("Delay rate (%)")
axes[1].set_title("Flights: Delay Rate by Day of Week")
axes[1].legend(handles=[
    mpatches.Patch(color=FLIGHT_COLOR, label="Weekday"),
    mpatches.Patch(color=ACCENT, label="Weekend"),
    plt.Line2D([0], [0], color=DELAY_COLOR, linestyle="--", label=f"Overall ({base:.2f}%)"),
], loc="upper right", fontsize=8.3)
axes[1].grid(axis="x", visible=False)
fig.tight_layout()
fig.savefig(OUT / "03_delay_by_hour_and_dow.png", bbox_inches="tight")
plt.close(fig)

# 4. Month & weather description (n >= 20)
fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
mo = df.groupby("month").agg(n=("class", "count"), rate=("class", "mean")).reindex(range(1, 13))
mo["rate_pct"] = mo["rate"] * 100
bars = axes[0].bar(
    range(1, 13), mo["rate_pct"],
    color=["#999999" if n < 100 else FLIGHT_COLOR for n in mo["n"]],
    edgecolor="black", linewidth=0.5,
)
axes[0].axhline(base, color=DELAY_COLOR, linestyle="--", linewidth=1.3, label=f"Overall ({base:.2f}%)")
for b, pct, n in zip(bars, mo["rate_pct"], mo["n"]):
    axes[0].text(b.get_x() + b.get_width() / 2, pct + 1.0,
                 f"{pct:.0f}%\n({int(n)})", ha="center", va="bottom", fontsize=6.8, bbox=TEXT_BG)
axes[0].set_xticks(range(1, 13))
axes[0].set_xticklabels(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])
axes[0].set_ylim(0, 64)
axes[0].set_ylabel("Delay rate (%)")
axes[0].set_title("Flights: Delay Rate by Month (grey: n < 100)")
axes[0].legend(loc="upper right", fontsize=8.5)
axes[0].grid(axis="x", visible=False)

wf = df.groupby("weather_desc").agg(n=("class", "count"), rate=("class", "mean"))
wf = wf[wf["n"] >= 20].sort_values("rate")
wf["rate_pct"] = wf["rate"] * 100
bars2 = axes[1].barh(wf.index, wf["rate_pct"], color="#4f81bd", edgecolor="black", linewidth=0.45)
axes[1].axvline(base, color=DELAY_COLOR, linestyle="--", linewidth=1.3, label=f"Overall ({base:.2f}%)")
for b, pct, n in zip(bars2, wf["rate_pct"], wf["n"]):
    axes[1].text(pct + 0.7, b.get_y() + b.get_height() / 2,
                 f"{pct:.1f}% (n={int(n):,})", va="center", fontsize=7.6, bbox=TEXT_BG)
axes[1].set_xlim(0, 64)
axes[1].set_xlabel("Delay rate (%)")
axes[1].set_title("Flights: Delay Rate by Weather (n >= 20)")
axes[1].legend(loc="lower right", fontsize=8.5)
axes[1].grid(axis="y", visible=False)
fig.tight_layout()
fig.savefig(OUT / "04_delay_by_month_and_weather.png", bbox_inches="tight")
plt.close(fig)

# 5. Spearman correlation heatmap
corr_cols = [
    "year", "month", "is_weekend", "sched_dep_hour", "distance_km",
    "route_sched_flights", "route_active_airlines",
    "windspeed_kmph", "precip_mm", "humidity", "visibility", "pressure", "cloudcover",
    "class", "dep_delay", "arr_delay",
]
labels = [
    c.replace("route_", "rt_").replace("sched_dep_hour", "dep_hour")
     .replace("dep_delay", "dep_delay*").replace("arr_delay", "arr_delay*")
    for c in corr_cols
]
corr = df[corr_cols].corr(method="spearman")
mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
fig, ax = plt.subplots(figsize=(10.5, 8.2))
ax.grid(False)
sns.heatmap(
    corr, mask=mask, annot=True, fmt=".2f", cmap="coolwarm", center=0,
    vmin=-1, vmax=1, linewidths=0.4, cbar_kws={"shrink": 0.8},
    xticklabels=labels, yticklabels=labels, annot_kws={"size": 7.5}, ax=ax,
)
ax.set_title("Flights: Spearman Rank Correlation Matrix (* post-flight reference only)")
fig.tight_layout()
fig.savefig(OUT / "05_spearman_corr_heatmap.png", bbox_inches="tight")
plt.close(fig)

print(f"Saved {len(list(OUT.glob('*.png')))} flight charts -> {OUT}")