from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
FLIGHTS = ROOT.parent / "flight" / "phase2_cleaning" / "flights_merged_clean.csv"
TRAINS = ROOT.parent / "train" / "phase2_cleaning" / "trains_clean.csv"
TABLES = ROOT / "tables"
TABLES.mkdir(parents=True, exist_ok=True)

fdf = pd.read_csv(FLIGHTS)
tdf = pd.read_csv(TRAINS, dtype={"train_number": str})

summary = pd.DataFrame([
    {
        "domain": "Flights",
        "rows": len(fdf),
        "cols": fdf.shape[1],
        "date_span": f"{fdf['flight_date'].min()} -> {fdf['flight_date'].max()}",
        "class_1_pct": round(fdf["class"].mean() * 100, 2),
        "arr_delay_mean": round(fdf["arr_delay"].mean(), 2),
        "arr_delay_median": round(fdf["arr_delay"].median(), 2),
        "arr_delay_std": round(fdf["arr_delay"].std(), 2),
        "arr_delay_min": float(fdf["arr_delay"].min()),
        "arr_delay_p95": float(fdf["arr_delay"].quantile(0.95)),
        "arr_delay_p99": float(fdf["arr_delay"].quantile(0.99)),
        "arr_delay_max": float(fdf["arr_delay"].max()),
        "weekday_delay_pct": round(fdf.loc[fdf["is_weekend"] == 0, "class"].mean() * 100, 2),
        "weekend_delay_pct": round(fdf.loc[fdf["is_weekend"] == 1, "class"].mean() * 100, 2),
    },
    {
        "domain": "Trains",
        "rows": len(tdf),
        "cols": tdf.shape[1],
        "date_span": f"{tdf['train_date'].min()} -> {tdf['train_date'].max()}",
        "class_1_pct": round(tdf["class"].mean() * 100, 2),
        "arr_delay_mean": round(tdf["arr_delay"].mean(), 2),
        "arr_delay_median": round(tdf["arr_delay"].median(), 2),
        "arr_delay_std": round(tdf["arr_delay"].std(), 2),
        "arr_delay_min": float(tdf["arr_delay"].min()),
        "arr_delay_p95": float(tdf["arr_delay"].quantile(0.95)),
        "arr_delay_p99": float(tdf["arr_delay"].quantile(0.99)),
        "arr_delay_max": float(tdf["arr_delay"].max()),
        "weekday_delay_pct": round(tdf.loc[tdf["is_weekend"] == 0, "class"].mean() * 100, 2),
        "weekend_delay_pct": round(tdf.loc[tdf["is_weekend"] == 1, "class"].mean() * 100, 2),
    },
])
summary.to_csv(TABLES / "cross_domain_overview.csv", index=False)
print(summary.to_string(index=False))