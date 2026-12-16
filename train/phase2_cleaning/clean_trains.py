from pathlib import Path
import pandas as pd

RAW_PATH = Path(__file__).resolve().parent.parent / "phase0_raw" / "train1.csv"
OUT_DIR = Path(__file__).resolve().parent
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = OUT_DIR / "trains_clean.csv"

TRAIN_CATEGORY_MAP = {
    "0": "Special / Holiday",
    "1": "Mail / Express",
    "2": "Superfast / Shatabdi / Vande Bharat",
    "5": "Passenger",
    "8": "Suvidha Special",
}

df = pd.read_csv(RAW_PATH)

dt = pd.to_datetime(df["date"])
train_5 = df["train"].astype(str).str.strip().str.zfill(5)

sch_arr_t = pd.to_datetime(df["sch_arr"].str.strip(), format="%I:%M %p")
act_arr_t = pd.to_datetime(df["act_arr"].str.strip(), format="%I:%M %p")
sch_dep_t = pd.to_datetime(df["sch_dep"].str.strip(), format="%I:%M %p")
act_dep_t = pd.to_datetime(df["act_dep"].str.strip(), format="%I:%M %p")

sch_arr_m = sch_arr_t.dt.hour * 60 + sch_arr_t.dt.minute
sch_dep_m = sch_dep_t.dt.hour * 60 + sch_dep_t.dt.minute
dwell_min = (sch_dep_m - sch_arr_m) % 1440

clean = pd.DataFrame({
    "train_number": train_5,
    "train_category": train_5.str[0].map(TRAIN_CATEGORY_MAP).fillna("Other"),
    "train_date": dt.dt.strftime("%Y-%m-%d"),
    "day_of_month": dt.dt.day,
    "day_of_week": dt.dt.day_name(),
    "is_weekend": (dt.dt.dayofweek >= 5).astype(int),
    "station": df["station"].str.strip().str.upper(),
    "sch_arr": sch_arr_t.dt.strftime("%H:%M"),
    "sch_arr_hour": sch_arr_t.dt.hour,
    "act_arr": act_arr_t.dt.strftime("%H:%M"),
    "sch_dep": sch_dep_t.dt.strftime("%H:%M"),
    "sch_dep_hour": sch_dep_t.dt.hour,
    "act_dep": act_dep_t.dt.strftime("%H:%M"),
    "dwell_time_min": dwell_min,
    "arr_delay": df["arr_delay"].astype(int),
    "is_extreme_delay": (df["arr_delay"] > 720).astype(int),
    "class": (df["arr_delay"] >= 15).astype(int),
})

# Station-by-weekday traffic congestion metrics (mirrors flight4 congestion features)
congestion = (
    clean.groupby(["station", "day_of_week"], as_index=False)
    .agg(
        station_daily_trains=("train_number", "count"),
        station_unique_trains=("train_number", "nunique"),
    )
)
clean = clean.merge(congestion, on=["station", "day_of_week"], how="left")

clean.to_csv(OUT_PATH, index=False)
print(f"Saved {len(clean):,} rows x {len(clean.columns)} cols -> {OUT_PATH}")
print("Nulls:", int(clean.isna().sum().sum()))
print("Target 'class' counts (0: <15m, 1: >=15m):", clean["class"].value_counts().to_dict())