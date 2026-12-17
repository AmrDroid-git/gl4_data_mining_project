from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
FLIGHTS = ROOT.parent / "flight" / "phase2_cleaning" / "flights_merged_clean.csv"
TRAINS = ROOT.parent / "train" / "phase2_cleaning" / "trains_clean.csv"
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
TRAIN_COLOR = "#2ca02c"

fdf = pd.read_csv(FLIGHTS)
tdf = pd.read_csv(TRAINS, dtype={"train_number": str})
f_base = fdf["class"].mean() * 100
t_base = tdf["class"].mean() * 100

# 1. Overview (delay rate, severity, time-of-day pattern)
fig, axes = plt.subplots(1, 3, figsize=(14.5, 4.6))
bars = axes[0].bar(
    [f"Flights\n(n={len(fdf):,})", f"Trains\n(n={len(tdf):,})"],
    [f_base, t_base], color=[FLIGHT_COLOR, TRAIN_COLOR], width=0.52, edgecolor="black", linewidth=0.6
)
for b, r in zip(bars, [f_base, t_base]):
    axes[0].text(b.get_x() + b.get_width() / 2, r + 1.0, f"{r:.2f}%", ha="center", va="bottom", fontweight="bold")
axes[0].set_ylim(0, 48)
axes[0].set_ylabel("Delay rate (% >= 15 min)")
axes[0].set_title("Overall Delay Rate")
axes[0].grid(axis="x", visible=False)

metrics = ["Median", "Mean", "Std", "p95", "p99"]
f_vals = [fdf["arr_delay"].median(), fdf["arr_delay"].mean(), fdf["arr_delay"].std(),
          fdf["arr_delay"].quantile(0.95), fdf["arr_delay"].quantile(0.99)]
t_vals = [tdf["arr_delay"].median(), tdf["arr_delay"].mean(), tdf["arr_delay"].std(),
          tdf["arr_delay"].quantile(0.95), tdf["arr_delay"].quantile(0.99)]
x = np.arange(len(metrics))
w = 0.36
b1 = axes[1].bar(x - w / 2, f_vals, w, color=FLIGHT_COLOR, edgecolor="black", linewidth=0.5, label="Flights")
b2 = axes[1].bar(x + w / 2, t_vals, w, color=TRAIN_COLOR, edgecolor="black", linewidth=0.5, label="Trains")
for b in list(b1) + list(b2):
    axes[1].text(b.get_x() + b.get_width() / 2, b.get_height() + 5, f"{b.get_height():.0f}", ha="center", fontsize=7.5)
axes[1].set_xticks(x)
axes[1].set_xticklabels(metrics)
axes[1].set_ylim(0, max(t_vals) * 1.15)
axes[1].set_ylabel("Minutes")
axes[1].set_title("Delay Severity (arr_delay)")
axes[1].legend(fontsize=8.5)
axes[1].grid(axis="x", visible=False)

band_labels = ["Night\n(00-05)", "Morning\n(06-11)", "Afternoon\n(12-17)", "Evening\n(18-23)"]
fdf["hour_band"] = pd.cut(fdf["sched_dep_hour"], bins=[-1, 5, 11, 17, 23], labels=band_labels)
tdf["hour_band"] = pd.cut(tdf["sch_arr_hour"], bins=[-1, 5, 11, 17, 23], labels=band_labels)
fh = fdf.groupby("hour_band", observed=False)["class"].mean() * 100
th = tdf.groupby("hour_band", observed=False)["class"].mean() * 100
axes[2].plot(range(4), fh.values, marker="o", linewidth=2.2, color=FLIGHT_COLOR, label="Flights (dep hour)")
axes[2].plot(range(4), th.values, marker="s", linewidth=2.2, color=TRAIN_COLOR, label="Trains (arr hour)")
for i, (fv, tv) in enumerate(zip(fh.values, th.values)):
    # Place the higher value above and lower value below so Evening (39.9% vs 38.1%) never collides
    f_off, t_off = (1.8, -3.2) if fv >= tv else (-3.2, 1.8)
    axes[2].text(i, fv + f_off, f"{fv:.1f}%", ha="center", fontsize=7.8, color=FLIGHT_COLOR, fontweight="bold")
    axes[2].text(i, tv + t_off, f"{tv:.1f}%", ha="center", fontsize=7.8, color=TRAIN_COLOR, fontweight="bold")
axes[2].set_xticks(range(4))
axes[2].set_xticklabels(band_labels)
axes[2].set_ylim(10, 48)
axes[2].set_ylabel("Delay rate (%)")
axes[2].set_title("Time-of-Day Pattern")
axes[2].legend(loc="lower right", fontsize=8.3)
fig.suptitle("Cross-Domain Comparison: Indian Flights vs. Indian Railways (Sujet 1)", fontsize=13.5, fontweight="bold", y=1.02)
fig.tight_layout()
fig.savefig(OUT / "01_flights_vs_trains_overview.png", bbox_inches="tight")
plt.close(fig)

# 2. Precipitation & weekday vs weekend
fig, axes = plt.subplots(1, 2, figsize=(12.2, 4.6))
rain_labels = ["Dry\n(0 mm)", "Trace\n(0.1-0.5)", "Light\n(0.6-2.0)", "Moderate+\n(>2.0)"]
fdf["precip_bin"] = pd.cut(fdf["precip_mm"], bins=[-0.1, 0.0, 0.5, 2.0, 50.0], labels=rain_labels)
tdf["precip_bin"] = pd.cut(tdf["precip_mm"], bins=[-0.1, 0.0, 0.5, 2.0, 50.0], labels=rain_labels)
fr = fdf.groupby("precip_bin", observed=False)["class"].mean() * 100
tr = tdf.groupby("precip_bin", observed=False)["class"].mean() * 100
fn = fdf.groupby("precip_bin", observed=False)["class"].count()
tn = tdf.groupby("precip_bin", observed=False)["class"].count()
xr = np.arange(4)
b1 = axes[0].bar(xr - w / 2, fr.values, w, color=FLIGHT_COLOR, edgecolor="black", linewidth=0.5, label="Flights")
b2 = axes[0].bar(xr + w / 2, tr.values, w, color=TRAIN_COLOR, edgecolor="black", linewidth=0.5, label="Trains")
for b, cnt in zip(b1, fn.values):
    axes[0].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{b.get_height():.1f}%\n({cnt})", ha="center", fontsize=7.0)
for b, cnt in zip(b2, tn.values):
    axes[0].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{b.get_height():.1f}%\n({cnt})", ha="center", fontsize=7.0)
axes[0].set_xticks(xr)
axes[0].set_xticklabels(rain_labels)
axes[0].set_ylim(0, 54)
axes[0].set_ylabel("Delay rate (%)")
axes[0].set_title("Delay Rate by Precipitation (n in parentheses)")
axes[0].legend(fontsize=8.5)
axes[0].grid(axis="x", visible=False)

fw = fdf.groupby("is_weekend")["class"].mean().reindex([0, 1]) * 100
tw = tdf.groupby("is_weekend")["class"].mean().reindex([0, 1]) * 100
xw = np.arange(2)
b1 = axes[1].bar(xw - w / 2, fw.values, w, color=FLIGHT_COLOR, edgecolor="black", linewidth=0.5, label="Flights")
b2 = axes[1].bar(xw + w / 2, tw.values, w, color=TRAIN_COLOR, edgecolor="black", linewidth=0.5, label="Trains")
for b in list(b1) + list(b2):
    axes[1].text(b.get_x() + b.get_width() / 2, b.get_height() + 0.8, f"{b.get_height():.2f}%", ha="center", fontsize=9)
axes[1].set_xticks(xw)
axes[1].set_xticklabels(["Weekday (Mon-Fri)", "Weekend (Sat-Sun)"])
axes[1].set_ylim(0, 48)
axes[1].set_ylabel("Delay rate (%)")
axes[1].set_title("Weekday vs. Weekend Delay Rate")
axes[1].legend(fontsize=8.5)
axes[1].grid(axis="x", visible=False)
fig.tight_layout()
fig.savefig(OUT / "02_flights_vs_trains_rain_and_weekend.png", bbox_inches="tight")
plt.close(fig)

print(f"Saved {len(list(OUT.glob('*.png')))} comparison charts -> {OUT}")