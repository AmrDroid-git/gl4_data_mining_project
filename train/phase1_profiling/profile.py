from pathlib import Path
import numpy as np
import pandas as pd

RAW_PATH = Path(__file__).resolve().parent.parent / "phase0_raw" / "train1.csv"
df = pd.read_csv(RAW_PATH)

print("=== SHAPE & NULLS ===")
print(f"Rows: {len(df):,} | Columns: {len(df.columns)} | Total nulls: {int(df.isna().sum().sum())}")
print(f"Exact duplicates: {int(df.duplicated().sum())}")

dt = pd.to_datetime(df["date"])
print(f"\nDate range: {dt.min().date()} -> {dt.max().date()} (unique days: {dt.nunique()})")
print(f"arr_delay == dep_delay on all rows: {bool((df['arr_delay'] == df['dep_delay']).all())}")

# Verify (scheduled + delay) mod 24h == actual
sch_arr_t = pd.to_datetime(df["sch_arr"].str.strip(), format="%I:%M %p")
act_arr_t = pd.to_datetime(df["act_arr"].str.strip(), format="%I:%M %p")
sch_arr_m = sch_arr_t.dt.hour * 60 + sch_arr_t.dt.minute
act_arr_m = act_arr_t.dt.hour * 60 + act_arr_t.dt.minute

exp_act_m = (sch_arr_m + df["arr_delay"].astype(int)) % 1440
diff_m = (act_arr_m - exp_act_m) % 1440
err_m = np.where(diff_m > 720, diff_m - 1440, diff_m)

print("\n=== ARITHMETIC CONSISTENCY (sch_arr + arr_delay == act_arr) ===")
print(f"Exact 0-min match: {(err_m == 0).sum():,} / {len(df):,} ({(err_m == 0).mean()*100:.2f}%)")
print(f"Within +/- 1 min:  {(np.abs(err_m) <= 1).sum():,} / {len(df):,} ({(np.abs(err_m) <= 1).mean()*100:.2f}%)")

y = (df["arr_delay"] >= 15).astype(int)
print("\n=== TARGET BALANCE (arr_delay >= 15 min) ===")
print(y.value_counts().to_dict())
print(y.value_counts(normalize=True).round(4).to_dict())