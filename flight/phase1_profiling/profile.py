"""Compact profile of the raw flight datasets. Prints metadata/summaries only."""
from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "phase0_raw"
for f in sorted(RAW.glob("*.csv")):
    df = pd.read_csv(f)
    print(f"\n{'=' * 72}\n{f.name}  [{f.stat().st_size / 1e6:.2f} MB]  rows={len(df):,} cols={len(df.columns)}")
    print("COLUMNS (dtype | null% | unique | small-cardinality values)")
    for c in df.columns:
        s = df[c]
        nu = s.nunique(dropna=True)
        line = f"  {c!r:44} {str(s.dtype):9} null={100 * s.isna().mean():5.1f}% uniq={nu:8,}"
        if nu <= 12:
            line += f"  {s.dropna().astype(str).value_counts().head(12).to_dict()}"
        print(line)
    dateish = [c for c in df.columns if any(k in c.lower() for k in ("date", "time", "day", "month", "year", "week", "sched", "actual"))]
    print("DATE-ISH:", dateish)
    for c in dateish[:8]:
        print(f"   {c}: {df[c].dropna().astype(str).head(3).tolist()}")
    geo = [c for c in df.columns if any(k in c.lower() for k in ("lat", "lon", "coord", "geo"))]
    print("GEO-ISH:", geo)
    num = list(df.select_dtypes(include="number").columns)
    print("NUMERIC:", num)
    for c in [c for c in num if any(k in c.lower() for k in ("delay", "price", "distance", "rating", "load", "otp", "temp", "hour"))][:15]:
        print(f"   {c}: min={df[c].min()} max={df[c].max()} mean={df[c].mean():.2f}")
    print("DUPLICATE ROWS:", int(df.duplicated().sum()))
