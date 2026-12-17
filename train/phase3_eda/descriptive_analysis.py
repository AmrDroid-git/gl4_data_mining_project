from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA_PATH = ROOT.parent / "phase2_cleaning" / "trains_clean.csv"
TABLES = ROOT / "tables"
TABLES.mkdir(parents=True, exist_ok=True)

# Keep train_number as text identifier (preserves leading zeros)
df = pd.read_csv(DATA_PATH, dtype={"train_number": str})
df["hour_band"] = pd.cut(
    df["sch_arr_hour"],
    bins=[-1, 5, 11, 17, 23],
    labels=["Night (00-05)", "Morning (06-11)", "Afternoon (12-17)", "Evening (18-23)"],
)
df["dwell_bin"] = pd.cut(
    df["dwell_time_min"],
    bins=[-1, 1, 2, 5, 15, 2000],
    labels=["0-1 min", "2 min", "3-5 min", "6-15 min", ">15 min"],
)
df["cong_bin"] = pd.qcut(df["station_daily_trains"], q=4, duplicates="drop")
df["precip_bin"] = pd.cut(
    df["precip_mm"],
    bins=[-0.1, 0.0, 0.5, 2.0, 50.0],
    labels=["Dry (0)", "Trace (0.1-0.5)", "Light (0.6-2.0)", "Moderate+ (>2.0)"],
)
df["wind_bin"] = pd.cut(
    df["windspeed_kmph"],
    bins=[-1, 5, 10, 15, 50],
    labels=["Calm (0-5)", "Light (6-10)", "Moderate (11-15)", "Strong (>15)"],
)

LEAKAGE_COLS = ["act_arr", "act_dep", "arr_delay", "is_extreme_delay"]
num_cols = [
    "day_of_month", "is_weekend", "sch_arr_hour", "sch_dep_hour", "dwell_time_min",
    "station_daily_trains", "station_unique_trains",
    "windspeed_kmph", "precip_mm", "humidity", "pressure", "cloudcover",
    "is_extreme_delay", "arr_delay",
]

# 1. Overview & target balance
overview = pd.DataFrame([{
    "rows": len(df),
    "cols": df.shape[1] - 5,
    "nulls": int(df.isna().sum().sum()),
    "duplicates": int(df.duplicated().sum()),
    "date_min": df["train_date"].min(),
    "date_max": df["train_date"].max(),
    "class_0_count": int((df["class"] == 0).sum()),
    "class_1_count": int((df["class"] == 1).sum()),
    "delay_rate_pct": round(df["class"].mean() * 100, 2),
    "zone_unknown_or_q_pct": round(df["railway_zone"].isin(["Unknown", "?"]).mean() * 100, 2),
    "state_unknown_pct": round((df["state"] == "Unknown").mean() * 100, 2),
}])
overview.to_csv(TABLES / "01_overview.csv", index=False)

# 2. Univariate numeric stats
univar = df[num_cols].agg(["count", "mean", "median", "std", "min", "max", "skew"]).T
univar["q1"] = df[num_cols].quantile(0.25)
univar["q3"] = df[num_cols].quantile(0.75)
univar["p95"] = df[num_cols].quantile(0.95)
univar["p99"] = df[num_cols].quantile(0.99)
univar = univar[["count", "mean", "median", "std", "min", "q1", "q3", "p95", "p99", "max", "skew"]].round(2)
univar.to_csv(TABLES / "02_univariate_numeric.csv")

# 3. Bivariate breakdowns vs. class & arr_delay
def group_summary(col, name, min_n=1, order=None):
    g = df.groupby(col, observed=False).agg(
        n=("class", "count"),
        delay_rate_pct=("class", lambda x: round(x.mean() * 100, 2)),
        mean_arr_delay=("arr_delay", lambda x: round(x.mean(), 2)),
        median_arr_delay=("arr_delay", "median"),
    )
    if order is not None:
        g = g.reindex(order)
    else:
        g = g[g["n"] >= min_n].sort_values("delay_rate_pct", ascending=False)
    g.to_csv(TABLES / f"03_by_{name}.csv")
    return g

dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
group_summary("train_category", "train_category")
group_summary("railway_zone", "railway_zone")
group_summary("state", "state", min_n=50)
group_summary("station", "busiest_stations_n40", min_n=40)
group_summary("dwell_bin", "dwell_bin", order=df["dwell_bin"].cat.categories)
group_summary("day_of_month", "day_of_month", order=list(range(1, 31)))
group_summary("day_of_week", "day_of_week", order=dow_order)
group_summary("is_weekend", "is_weekend", order=[0, 1])
group_summary("hour_band", "hour_band", order=df["hour_band"].cat.categories)
group_summary("cong_bin", "congestion_bin", order=df["cong_bin"].cat.categories)
group_summary("weather_desc", "weather_desc")
group_summary("precip_bin", "precip_bin", order=df["precip_bin"].cat.categories)
group_summary("wind_bin", "wind_bin", order=df["wind_bin"].cat.categories)

# 4. Correlations (Pearson & Spearman; arr_delay reference-only)
corr_cols = [
    "day_of_month", "is_weekend", "sch_arr_hour", "sch_dep_hour", "dwell_time_min",
    "station_daily_trains", "station_unique_trains",
    "windspeed_kmph", "precip_mm", "humidity", "pressure", "cloudcover",
    "arr_delay", "class",
]
df[corr_cols].corr(method="spearman").round(3).to_csv(TABLES / "04_corr_spearman.csv")
df[corr_cols].corr(method="pearson").round(3).to_csv(TABLES / "04_corr_pearson.csv")

# 5. High collinearity pairs among candidate input features (|rho| >= 0.50)
in_cols = [c for c in corr_cols if c not in ("arr_delay", "class")]
sp_in = df[in_cols].corr(method="spearman")
pairs = [
    {"feat_1": in_cols[i], "feat_2": in_cols[j], "spearman_rho": round(sp_in.iloc[i, j], 3)}
    for i in range(len(in_cols))
    for j in range(i + 1, len(in_cols))
    if abs(sp_in.iloc[i, j]) >= 0.50
]
pd.DataFrame(pairs).sort_values("spearman_rho", key=abs, ascending=False).to_csv(
    TABLES / "05_high_collinearity_pairs.csv", index=False
)

print(f"Trains EDA complete -> {len(list(TABLES.glob('*.csv')))} tables saved to {TABLES}")
print(f"Remember to exclude leakage cols from ML inputs X: {LEAKAGE_COLS}")