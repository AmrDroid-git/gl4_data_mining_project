from pathlib import Path
import pandas as pd

CSV_PATH = Path(__file__).resolve().parent / "flights_merged_clean.csv"
df = pd.read_csv(CSV_PATH)


def add_minutes_to_hhmm(hhmm_series, mins_series):
    parts = hhmm_series.astype(str).str.split(":", expand=True)
    h = pd.to_numeric(parts[0], errors="coerce")
    m = pd.to_numeric(parts[1], errors="coerce")
    total_mins = (h * 60 + m + mins_series).round().astype("Int64") % 1440
    return (total_mins // 60).astype(str).str.zfill(2) + ":" + (total_mins % 60).astype(str).str.zfill(2)


# 1. Reconstruct actual arrival HH:MM where act_arr == "-1"
mask_neg1 = df["act_arr"].astype(str).str.strip() == "-1"
df.loc[mask_neg1, "act_arr"] = add_minutes_to_hhmm(
    df.loc[mask_neg1, "sched_arr"],
    df.loc[mask_neg1, "arr_delay"],
)

# 2. Drop sparse, constant, and target-leakage columns
cols_to_drop = ["flight_number", "cancelled", "air_time_min", "delay_category_5"]
df = df.drop(columns=[c for c in cols_to_drop if c in df.columns])

df.to_csv(CSV_PATH, index=False)
print(f"Cleaned {CSV_PATH.name}: {len(df):,} rows x {len(df.columns)} columns")
print("Remaining nulls across entire dataset:", int(df.isna().sum().sum()))