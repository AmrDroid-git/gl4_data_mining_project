from pathlib import Path
import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT.parent / "phase2_cleaning" / "trains_clean.csv"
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

TRAIN_COLOR = "#2ca02c"
ACCENT = "#d95f02"
ONTIME_COLOR = "#4c9a8b"
DELAY_COLOR = "#d9534f"
TEXT_BG = dict(facecolor="white", alpha=0.82, edgecolor="none", pad=0.9)
DOW_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DOW_SHORT = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

df = pd.read_csv(DATA_PATH, dtype={"train_number": str})
base = df["class"].mean() * 100

# 1. Target balance & arrival delay distribution
fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6))
counts = df["class"].value_counts().sort_index()
bars = axes[0].bar(
    ["On-time (<15 min)\nclass = 0", "Delayed (>=15 min)\nclass = 1"],
    counts.values, color=[ONTIME_COLOR, DELAY_COLOR], width=0.58, edgecolor="black", linewidth=0.6
)
for b, cnt in zip(bars, counts.values):
    axes[0].text(b.get_x() + b.get_width() / 2, cnt + 200, f"{cnt:,}\n({cnt / len(df) * 100:.2f}%)",
                 ha="center", va="bottom", fontweight="bold")
axes[0].set_ylim(0, counts.max() * 1.18)
axes[0].set_ylabel("Number of train stops")
axes[0].set_title(f"Trains: Target Class Balance (n = {len(df):,})")
axes[0].grid(axis="x", visible=False)

clipped = df["arr_delay"].clip(0, 240)
axes[1].hist(clipped, bins=48, color=TRAIN_COLOR, alpha=0.80, edgecolor="white", linewidth=0.4)
axes[1].axvline(15, color=DELAY_COLOR, linestyle="--", linewidth=1.8, label="Threshold (15 min)")
axes[1].axvline(df["arr_delay"].median(), color="#111111", linestyle="-", linewidth=1.6,
                label=f"Median ({df['arr_delay'].median():.1f} min)")
axes[1].axvline(df["arr_delay"].mean(), color=ACCENT, linestyle=":", linewidth=2.0,
                label=f"Mean ({df['arr_delay'].mean():.1f} min)")
axes[1].text(
    0.98, 0.72,
    f"Full range: {df['arr_delay'].min():.0f} to {df['arr_delay'].max():.0f} min\n"
    f"p95 = {df['arr_delay'].quantile(0.95):.0f} | p99 = {df['arr_delay'].quantile(0.99):.0f}\n"
    f"Exactly 0 min: {(df['arr_delay'] == 0).sum():,}\n"
    f"Clipped >240: {(df['arr_delay'] > 240).sum():,} (>12h: {(df['arr_delay'] > 720).sum():,})",
    transform=axes[1].transAxes, ha="right", va="top", fontsize=9,
    bbox=dict(boxstyle="round,pad=0.4", facecolor="#f8f9fa", edgecolor="#cccccc"),
)
axes[1].set_xlabel("Arrival delay (minutes, clipped at [0, 240])")
axes[1].set_ylabel("Number of train stops")
axes[1].set_title("Trains: Arrival Delay Distribution")
axes[1].legend(loc="upper right", fontsize=8.5, frameon=True)
fig.tight_layout()
fig.savefig(OUT / "01_target_and_delay_dist.png", bbox_inches="tight")
plt.close(fig)

# 2. Train category & busiest stations (n >= 40)
fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.4))
cat = df.groupby("train_category").agg(n=("class", "count"), rate=("class", "mean")).sort_values("rate")
cat["rate_pct"] = cat["rate"] * 100
short_idx = [s.replace("Superfast / Shatabdi / Vande Bharat", "Superfast / Shatabdi /\nVande Bharat") for s in cat.index]
bars = axes[0].barh(
    short_idx, cat["rate_pct"],
    color=["#999999" if n < 50 else TRAIN_COLOR for n in cat["n"]],
    edgecolor="black", linewidth=0.5, height=0.58,
)
axes[0].axvline(base, color=DELAY_COLOR, linestyle="--", linewidth=1.4, label=f"Overall ({base:.2f}%)")
for b, pct, n in zip(bars, cat["rate_pct"], cat["n"]):
    flag = " *" if n < 50 else ""
    axes[0].text(pct + 0.8, b.get_y() + b.get_height() / 2,
                 f"{pct:.1f}% (n={int(n):,}){flag}", va="center", fontsize=8.6, bbox=TEXT_BG)
axes[0].set_xlim(0, 66)
axes[0].set_xlabel("Delay rate (% with arr_delay >= 15 min)")
axes[0].set_title("Trains: Delay Rate by Category (* small sample)")
axes[0].legend(loc="lower right", fontsize=8.5)
axes[0].grid(axis="y", visible=False)

stn = df.groupby("station").agg(n=("class", "count"), rate=("class", "mean"))
stn = stn[stn["n"] >= 40].sort_values("rate")
stn["rate_pct"] = stn["rate"] * 100
bars2 = axes[1].barh(stn.index, stn["rate_pct"], color="#3ca374", edgecolor="black", linewidth=0.45)
axes[1].axvline(base, color=DELAY_COLOR, linestyle="--", linewidth=1.4, label=f"Overall ({base:.2f}%)")
for b, pct, n in zip(bars2, stn["rate_pct"], stn["n"]):
    axes[1].text(pct + 0.7, b.get_y() + b.get_height() / 2,
                 f"{pct:.1f}% (n={int(n)})", va="center", fontsize=7.6, bbox=TEXT_BG)
axes[1].set_xlim(0, 72)
axes[1].set_xlabel("Delay rate (%)")
axes[1].set_title("Trains: Delay Rate at Busiest Stations (n >= 40)")
axes[1].legend(loc="lower right", fontsize=8.5)
axes[1].grid(axis="y", visible=False)
fig.tight_layout()
fig.savefig(OUT / "02_delay_by_category_and_stations.png", bbox_inches="tight")
plt.close(fig)

# 3. Scheduled arrival hour & day of week
fig, axes = plt.subplots(1, 2, figsize=(13, 4.6))
thr = df.groupby("sch_arr_hour").agg(n=("class", "count"), rate=("class", "mean"))
thr["rate_pct"] = thr["rate"] * 100
ax_twin = axes[0].twinx()
ax_twin.bar(thr.index, thr["n"], color="#d9eedb", alpha=0.85, width=0.75, label="Stop count")
ax_twin.set_ylabel("Number of stops", color="#3f7d44")
ax_twin.set_ylim(0, thr["n"].max() * 1.4)
ax_twin.spines["top"].set_visible(False)
ax_twin.grid(False)
axes[0].set_zorder(ax_twin.get_zorder() + 1)
axes[0].patch.set_visible(False)
axes[0].plot(thr.index, thr["rate_pct"], marker="o", color=TRAIN_COLOR, linewidth=2.2, markersize=5.5, label="Delay rate (%)")
axes[0].axhline(base, color=DELAY_COLOR, linestyle="--", linewidth=1.3, label=f"Overall ({base:.2f}%)")
axes[0].set_xticks(range(0, 24, 2))
axes[0].set_ylim(0, 62)
axes[0].set_xlabel("Scheduled arrival hour (0-23)")
axes[0].set_ylabel("Delay rate (%)", color=TRAIN_COLOR)
axes[0].set_title("Trains: Delay Rate & Volume by Arrival Hour")
h1, l1 = axes[0].get_legend_handles_labels()
h2, l2 = ax_twin.get_legend_handles_labels()
axes[0].legend(h1 + h2, l1 + l2, loc="upper left", fontsize=8.2)

tdow = df.groupby("day_of_week").agg(n=("class", "count"), rate=("class", "mean")).reindex(DOW_ORDER)
tdow["rate_pct"] = tdow["rate"] * 100
bars = axes[1].bar(
    DOW_SHORT, tdow["rate_pct"],
    color=[ACCENT if d in ("Saturday", "Sunday") else TRAIN_COLOR for d in DOW_ORDER],
    edgecolor="black", linewidth=0.5, width=0.62,
)
axes[1].axhline(base, color=DELAY_COLOR, linestyle="--", linewidth=1.4)
for b, pct in zip(bars, tdow["rate_pct"]):
    axes[1].text(b.get_x() + b.get_width() / 2, pct + 0.8, f"{pct:.1f}%", ha="center", va="bottom", fontsize=9)
axes[1].set_ylim(0, 48)
axes[1].set_ylabel("Delay rate (%)")
axes[1].set_title("Trains: Delay Rate by Day of Week (Sept 2024)")
axes[1].legend(handles=[
    mpatches.Patch(color=TRAIN_COLOR, label="Weekday"),
    mpatches.Patch(color=ACCENT, label="Weekend"),
    plt.Line2D([0], [0], color=DELAY_COLOR, linestyle="--", label=f"Overall ({base:.2f}%)"),
], loc="upper right", fontsize=8.3)
axes[1].grid(axis="x", visible=False)
fig.tight_layout()
fig.savefig(OUT / "03_delay_by_hour_and_dow.png", bbox_inches="tight")
plt.close(fig)

# 4. Weather condition & dwell time
fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
wt = df.groupby("weather_desc").agg(n=("class", "count"), rate=("class", "mean")).sort_values("rate")
wt["rate_pct"] = wt["rate"] * 100
bars = axes[0].barh(wt.index, wt["rate_pct"], color=TRAIN_COLOR, alpha=0.88, edgecolor="black", linewidth=0.5)
axes[0].axvline(base, color=DELAY_COLOR, linestyle="--", linewidth=1.3, label=f"Overall ({base:.2f}%)")
for b, pct, n in zip(bars, wt["rate_pct"], wt["n"]):
    axes[0].text(pct + 0.7, b.get_y() + b.get_height() / 2,
                 f"{pct:.1f}% (n={int(n):,})", va="center", fontsize=8.2, bbox=TEXT_BG)
axes[0].set_xlim(0, 66)
axes[0].set_xlabel("Delay rate (%)")
axes[0].set_title("Trains: Delay Rate by Weather Condition")
axes[0].legend(loc="lower right", fontsize=8.5)
axes[0].grid(axis="y", visible=False)

df["dwell_bin"] = pd.cut(
    df["dwell_time_min"], bins=[-1, 1, 2, 5, 15, 2000],
    labels=["0-1 min", "2 min", "3-5 min", "6-15 min", ">15 min"],
)
dw = df.groupby("dwell_bin", observed=False).agg(n=("class", "count"), rate=("class", "mean"))
dw["rate_pct"] = dw["rate"] * 100
bars2 = axes[1].bar(dw.index.astype(str), dw["rate_pct"], color="#5ab4ac", edgecolor="black", linewidth=0.5, width=0.58)
axes[1].axhline(base, color=DELAY_COLOR, linestyle="--", linewidth=1.3, label=f"Overall ({base:.2f}%)")
for b, pct, n in zip(bars2, dw["rate_pct"], dw["n"]):
    axes[1].text(b.get_x() + b.get_width() / 2, pct + 0.8,
                 f"{pct:.1f}%\n(n={int(n):,})", ha="center", va="bottom", fontsize=8.2, bbox=TEXT_BG)
axes[1].set_ylim(0, 54)
axes[1].set_xlabel("Scheduled halt / dwell duration")
axes[1].set_ylabel("Delay rate (%)")
axes[1].set_title("Trains: Delay Rate by Dwell Time")
axes[1].legend(loc="upper right", fontsize=8.5)
axes[1].grid(axis="x", visible=False)
fig.tight_layout()
fig.savefig(OUT / "04_delay_by_weather_and_dwell.png", bbox_inches="tight")
plt.close(fig)

# 5. Spearman correlation heatmap
corr_cols = [
    "day_of_month", "is_weekend", "sch_arr_hour", "sch_dep_hour", "dwell_time_min",
    "station_daily_trains", "station_unique_trains",
    "windspeed_kmph", "precip_mm", "humidity", "pressure", "cloudcover",
    "class", "arr_delay",
]
labels = [c.replace("station_", "stn_").replace("arr_delay", "arr_delay*") for c in corr_cols]
corr = df[corr_cols].corr(method="spearman")
mask = np.triu(np.ones_like(corr, dtype=bool), k=1)
fig, ax = plt.subplots(figsize=(10.2, 7.8))
ax.grid(False)
sns.heatmap(
    corr, mask=mask, annot=True, fmt=".2f", cmap="coolwarm", center=0,
    vmin=-1, vmax=1, linewidths=0.4, cbar_kws={"shrink": 0.8},
    xticklabels=labels, yticklabels=labels, annot_kws={"size": 7.8}, ax=ax,
)
ax.set_title("Trains: Spearman Rank Correlation Matrix (* post-event reference only)")
fig.tight_layout()
fig.savefig(OUT / "05_spearman_corr_heatmap.png", bbox_inches="tight")
plt.close(fig)

print(f"Saved {len(list(OUT.glob('*.png')))} train charts -> {OUT}")