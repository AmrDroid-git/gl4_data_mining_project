from pathlib import Path
import pandas as pd

RAW = Path(__file__).resolve().parent.parent / "phase0_raw"
OUT = Path(__file__).resolve().parent
OUT.mkdir(parents=True, exist_ok=True)

# 1. Shared normalization dictionaries (aligned with phase1_profiling/unified_values.py)
AIRLINE_NORM = {
    "indigo": "IndiGo",
    "spicejet": "SpiceJet",
    "go air": "GoAir",
    "go first": "GoAir",
    "air asia": "AirAsia India",
    "airasia": "AirAsia India",
    "airasia india": "AirAsia India",
    "alliance air (india)": "Alliance Air",
}

CITY_NORM = {
    "bangalore": "Bengaluru",
    "cochin": "Kochi",
    "new delhi": "Delhi",
    "calcutta": "Kolkata",
    "bombay": "Mumbai",
    "madras": "Chennai",
}

IATA_TO_CITY = {
    "AMD": "Ahmedabad",
    "BLR": "Bengaluru",
    "BOM": "Mumbai",
    "CCU": "Kolkata",
    "COK": "Kochi",
    "DEL": "Delhi",
    "GOI": "Goa",
    "HYD": "Hyderabad",
    "JAI": "Jaipur",
    "LKO": "Lucknow",
    "MAA": "Chennai",
    "PNQ": "Pune",
}


def norm_airline(val):
    if pd.isna(val):
        return pd.NA
    s = str(val).strip()
    return AIRLINE_NORM.get(s.lower(), s)


def norm_city(val):
    if pd.isna(val):
        return pd.NA
    s = str(val).strip()
    return CITY_NORM.get(s.lower(), s)


# 2. Build route-by-weekday congestion lookup from flight4
f4_path = RAW / "flight4_raw.csv" if (RAW / "flight4_raw.csv").exists() else RAW / "flight4_clean.csv"
f4 = pd.read_csv(f4_path)

f4_clean = (
    f4.dropna(subset=["airline", "origin", "destination", "scheduledDepartureTime", "scheduledArrivalTime"])
    .drop_duplicates()
    .copy()
)
if "timezone" in f4_clean.columns:
    f4_clean = f4_clean.drop(columns=["timezone"])

f4_clean["airline"] = f4_clean["airline"].map(norm_airline)
f4_clean["origin_city"] = f4_clean["origin"].map(norm_city)
f4_clean["dest_city"] = f4_clean["destination"].map(norm_city)

f4_days = f4_clean.assign(day_of_week=f4_clean["daysOfWeek"].str.split(",")).explode("day_of_week")
f4_days["day_of_week"] = f4_days["day_of_week"].str.strip()

# Deduplicate recurring seasonal copies of the same scheduled flight slot
f4_unique_slots = f4_days.drop_duplicates(
    subset=["airline", "flightNumber", "origin_city", "dest_city", "day_of_week", "scheduledDepartureTime"]
)

route_congestion = (
    f4_unique_slots.groupby(["origin_city", "dest_city", "day_of_week"], as_index=False)
    .agg(
        route_sched_flights=("scheduledDepartureTime", "count"),
        route_active_airlines=("airline", "nunique"),
    )
)
print(f"Built route congestion lookup from {f4_path.name}: {len(route_congestion)} (origin, dest, weekday) pairs")

# 3. Clean & standardize flight2.csv
f2 = pd.read_csv(RAW / "flight2.csv").drop_duplicates().copy()
f2["cancelled"] = (f2["Status"] == 0).astype(int)

# Fix midnight-wraparound artifacts (e.g. scheduled 00:10, arrived 23:56 -> 1426 instead of -14)
wrap_mask = (f2["cancelled"] == 0) & (f2["Arrival Delay"] > 1300) & (f2["Departure Delay"] < 60)
f2.loc[wrap_mask, "Arrival Delay"] -= 1440

dt2 = pd.to_datetime(f2["Used Date"], format="%d-%m-%Y")
f2_std = pd.DataFrame({
    "flight_date": dt2.dt.strftime("%Y-%m-%d"),
    "year": dt2.dt.year,
    "month": dt2.dt.month,
    "day_of_week": dt2.dt.day_name(),
    "is_weekend": (dt2.dt.dayofweek >= 5).astype(int),
    "airline": f2["Airline"].map(norm_airline),
    "flight_number": pd.NA,
    "origin": f2["From"].str.strip().str.upper(),
    "origin_city": f2["From"].str.strip().str.upper().map(IATA_TO_CITY),
    "dest": f2["To"].str.strip().str.upper(),
    "dest_city": f2["To"].str.strip().str.upper().map(IATA_TO_CITY),
    "sched_dep": f2["Scheduled Departure"].astype(str).str.strip(),
    "sched_dep_hour": pd.to_numeric(f2["Scheduled Departure"].astype(str).str.split(":").str[0], errors="coerce"),
    "act_dep": f2["Departure"].astype(str).str.strip(),
    "dep_delay": pd.to_numeric(f2["Departure Delay"], errors="coerce"),
    "sched_arr": f2["Scheduled Arrival"].astype(str).str.strip(),
    "act_arr": f2["Arrival"].astype(str).str.strip(),
    "arr_delay": pd.to_numeric(f2["Arrival Delay"], errors="coerce"),
    "cancelled": f2["cancelled"],
    "delay_category_5": f2["Category"],
    "distance_km": pd.to_numeric(f2["Distance"], errors="coerce"),
    "air_time_min": pd.NA,
    "windspeed_kmph": f2["weather__hourly__windspeedKmph"],
    "weather_desc": f2["weather__hourly__weatherDesc__value"],
    "precip_mm": f2["weather__hourly__precipMM"],
    "humidity": f2["weather__hourly__humidity"],
    "visibility": f2["weather__hourly__visibility"],
    "pressure": f2["weather__hourly__pressure"],
    "cloudcover": f2["weather__hourly__cloudcover"],
    "source_file": "flight2.csv",
})

# 4. Clean & standardize flight3.csv
f3 = pd.read_csv(RAW / "flight3.csv").drop_duplicates().copy()
dt3 = pd.to_datetime(f3["FlightDate"])
f3_std = pd.DataFrame({
    "flight_date": dt3.dt.strftime("%Y-%m-%d"),
    "year": dt3.dt.year,
    "month": dt3.dt.month,
    "day_of_week": dt3.dt.day_name(),
    "is_weekend": (dt3.dt.dayofweek >= 5).astype(int),
    "airline": f3["Airline"].map(norm_airline),
    "flight_number": f3["FlightNumber"].astype(str).str.strip(),
    "origin": f3["Origin"].str.strip().str.upper(),
    "origin_city": f3["OriginCity"].map(norm_city),
    "dest": f3["Dest"].str.strip().str.upper(),
    "dest_city": f3["DestCity"].map(norm_city),
    "sched_dep": f3["CRSDepTime"].astype(str).str.strip(),
    "sched_dep_hour": pd.to_numeric(f3["CRSDepTime"].astype(str).str.split(":").str[0], errors="coerce"),
    "act_dep": f3["DepTime"].astype(str).str.strip(),
    "dep_delay": pd.to_numeric(f3["DepDelay"], errors="coerce"),
    "sched_arr": f3["CRSArrTime"].astype(str).str.strip(),
    "act_arr": f3["ArrTime"].astype(str).str.strip(),
    "arr_delay": pd.to_numeric(f3["ArrDelay"], errors="coerce"),
    "cancelled": pd.to_numeric(f3["Cancelled"], errors="coerce").fillna(0).astype(int),
    "delay_category_5": pd.NA,
    "distance_km": pd.to_numeric(f3["Distance_KM"], errors="coerce"),
    "air_time_min": pd.to_numeric(f3["AirTime_Min"], errors="coerce"),
    "windspeed_kmph": pd.NA,
    "weather_desc": pd.NA,
    "precip_mm": pd.NA,
    "humidity": pd.NA,
    "visibility": pd.NA,
    "pressure": pd.NA,
    "cloudcover": pd.NA,
    "source_file": "flight3.csv",
})

# 5. Merge flight2 + flight3 and deduplicate exact operational rows
merged = pd.concat([f2_std, f3_std], ignore_index=True)
dedup_cols = [c for c in merged.columns if c != "source_file"]
merged = merged.drop_duplicates(subset=dedup_cols, keep="first").reset_index(drop=True)

# 6. Join flight4 congestion metrics on (origin_city, dest_city, day_of_week)
merged = merged.merge(
    route_congestion,
    on=["origin_city", "dest_city", "day_of_week"],
    how="left",
)
# Fill the single unmatched corridor (COK -> LKO on Saturday) with 1 flight / 1 airline
merged["route_sched_flights"] = merged["route_sched_flights"].fillna(1).astype(int)
merged["route_active_airlines"] = merged["route_active_airlines"].fillna(1).astype(int)

# 7. Filter completed flights and create binary target class (>= 15 min arrival delay)
clean = merged[(merged["cancelled"] == 0) & (merged["arr_delay"].notna())].copy()
clean["class"] = (clean["arr_delay"] >= 15).astype(int)

merged.to_csv(OUT / "flights_merged_all.csv", index=False)
clean.to_csv(OUT / "flights_merged_clean.csv", index=False)

print(f"\nSaved {len(merged):,} total rows -> flight/phase2_cleaning/flights_merged_all.csv")
print(f"Saved {len(clean):,} clean rows -> flight/phase2_cleaning/flights_merged_clean.csv")
print("Rows by source:\n", clean["source_file"].value_counts().to_dict())
print("Target 'class' counts (0: <15m, 1: >=15m):\n", clean["class"].value_counts().to_dict())