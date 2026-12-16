"""Reproduce the 'Value ranges & discrete vocabularies' section of FINDINGS.md.

Offline: reads only phase0_raw, no network. Run from anywhere.
"""
from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "phase0_raw"
f1 = pd.read_csv(RAW / "flight1.csv")
f2 = pd.read_csv(RAW / "flight2.csv")
f3 = pd.read_csv(RAW / "flight3.csv")
f4 = pd.read_csv(RAW / "flight4_raw.csv")
f4c = pd.read_csv(RAW / "flight4_clean.csv")


def show(label, value):
    print(f"{label}: {value}")


# Airlines: 21 raw strings -> normalized union
raw_names = set()
for df, col in ((f1, "airline"), (f2, "Airline"), (f3, "Airline"), (f4, "airline"), (f4c, "airline")):
    raw_names |= set(df[col].dropna())

NORM = {
    "indigo": "IndiGo",
    "spicejet": "SpiceJet",
    "go air": "GoAir",
    "go first": "GoAir",
    "air asia": "AirAsia India",
    "alliance air (india)": "Alliance Air",
}


def norm(name):
    key = name.strip().lower()
    return NORM.get(key, name.strip())


show("Raw airline strings", len(raw_names))
show("Unified airlines", len({norm(n) for n in raw_names}))
show("Unified airline list", sorted({norm(n) for n in raw_names}))

# Cities / airports
c1 = set(f1.Source) | set(f1.destination)
c3 = set(f3.OriginCity) | set(f3.DestCity)
c4 = set(f4.origin.dropna()) | set(f4.destination.dropna())
show("f1 city names", len(c1))
show("f1 city list", sorted(c1))
show("f3 city names", len(c3))
show("f3 city list", sorted(c3))
show("f4 city names", len(c4))
show("f3 cities present in f4", len(c3 & c4))
show("sample f4-only cities", sorted(c4 - c3)[:15])

# IATA codes and airline codes
a2 = set(f2.From) | set(f2.To)
a3 = set(f3.Origin) | set(f3.Dest)
show("f2 IATA codes", sorted(a2))
show("f3 IATA codes", sorted(a3))
show("f2 codes subset of f3", a2 <= a3)
show("Airline codes (f3)", sorted(f3.AirlineCode.unique().tolist()))

# Delay ranges and class
show("f2 dep delay (min,max)", (f2["Departure Delay"].min(), f2["Departure Delay"].max()))
show("f2 arr delay (min,max)", (f2["Arrival Delay"].min(), f2["Arrival Delay"].max()))
show("f3 DepDelay (min,max)", (f3.DepDelay.min(), f3.DepDelay.max()))
show("f3 ArrDelay (min,max)", (f3.ArrDelay.min(), f3.ArrDelay.max()))
show("f2 Category counts", f2.Category.value_counts().sort_index().to_dict())
show("mean arr delay by Category", f2.groupby("Category")["Arrival Delay"].mean().round(1).to_dict())
show("f2 Status counts", f2.Status.value_counts().sort_index().to_dict())
show("f3 Cancelled counts", f3.Cancelled.value_counts().sort_index().to_dict())

# Small enums / weather / price / distance / duration / schedule
show("f1 Total_stops", f1.Total_stops.value_counts().to_dict())
show("f1 Additional_info (unique)", f1.Additional_info.nunique())
show("f2 weather descriptions", sorted(f2["weather__hourly__weatherDesc__value"].unique().tolist()))
for col in (
    "weather__hourly__windspeedKmph",
    "weather__hourly__precipMM",
    "weather__hourly__humidity",
    "weather__hourly__visibility",
    "weather__hourly__pressure",
    "weather__hourly__cloudcover",
):
    show(f"{col} (min,max)", (f2[col].min(), f2[col].max()))
show("f1 Price (min,max,mean)", (f1.Price.min(), f1.Price.max(), round(f1.Price.mean())))
show("f2 Distance values", sorted(f2.Distance.unique().tolist()))
show("f3 Distance_KM (min,max,unique)", (f3.Distance_KM.min(), f3.Distance_KM.max(), f3.Distance_KM.nunique()))
show("f1 Duration (unique)", f1.Duration.nunique())
show("f3 AirTime_Min (unique)", f3.AirTime_Min.nunique())
show("f4 HHMM slots", f4.scheduledDepartureTime.nunique())
show("f4 validity", (f4.validFrom.min(), f4.validTo.max()))
show("f4 lastUpdated", f4.lastUpdated.unique().tolist())

# Raw column counts (the 'Raw column titles' row of the matrix)
for name, df in (("flight1", f1), ("flight2", f2), ("flight3", f3), ("flight4", f4)):
    show(f"{name} raw column titles", len(df.columns))
