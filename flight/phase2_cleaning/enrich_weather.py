from pathlib import Path
import time
import pandas as pd
import requests

DIR = Path(__file__).resolve().parent
CSV_PATH = DIR / "flights_merged_clean.csv"

# Coordinates (lat, lon) for all 12 origin airports in flight3.csv
AIRPORT_COORDS = {
    "AMD": (23.0772, 72.6347),   # Ahmedabad
    "BLR": (13.1979, 77.7063),   # Bengaluru
    "BOM": (19.0887, 72.8679),   # Mumbai
    "CCU": (22.6547, 88.4467),   # Kolkata
    "COK": (10.1520, 76.4019),   # Kochi
    "DEL": (28.5562, 77.1000),   # Delhi
    "GOI": (15.3808, 73.8314),   # Goa (Dabolim)
    "HYD": (17.2403, 78.4294),   # Hyderabad
    "JAI": (26.8242, 75.8122),   # Jaipur
    "LKO": (26.7606, 80.8893),   # Lucknow
    "MAA": (12.9941, 80.1709),   # Chennai
    "PNQ": (18.5822, 73.9197),   # Pune
}


def wmo_to_weather_desc(code, hour):
    """Map Open-Meteo WMO weather_code + departure hour to flight2's weather_desc labels."""
    if pd.isna(code):
        return pd.NA
    c = int(code)
    is_day = 6 <= int(hour) < 18
    if c == 0:
        return "Sunny" if is_day else "Clear"
    if c in (1, 2):
        return "Partly cloudy"
    if c == 3:
        return "Overcast"
    if c in (45, 48):
        return "Mist"
    if c in (51, 53, 55, 56, 57):
        return "Light drizzle"
    if c in (61, 80):
        return "Light rain"
    if c in (63, 81):
        return "Moderate rain"
    if c in (65, 82):
        return "Heavy rain"
    if c in (95, 96, 99):
        return "Thundery outbreaks possible"
    return "Cloudy"


def fetch_airport_weather(iata, start_date, end_date):
    lat, lon = AIRPORT_COORDS[iata]
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lat,
        "longitude": lon,
        "start_date": start_date,
        "end_date": end_date,
        "hourly": ",".join([
            "weather_code",
            "wind_speed_10m",
            "precipitation",
            "relative_humidity_2m",
            "pressure_msl",
            "cloud_cover",
        ]),
        "timezone": "Asia/Kolkata",
    }
    resp = requests.get(url, params=params, timeout=60)
    resp.raise_for_status()
    hourly = resp.json()["hourly"]

    w_df = pd.DataFrame({
        "origin": iata,
        "dt_hour": pd.to_datetime(hourly["time"]),
        "api_wmo_code": hourly["weather_code"],
        "api_wind_kmph": hourly["wind_speed_10m"],
        "api_precip_mm": hourly["precipitation"],
        "api_humidity": hourly["relative_humidity_2m"],
        "api_pressure": hourly["pressure_msl"],
        "api_cloudcover": hourly["cloud_cover"],
    })
    w_df["flight_date"] = w_df["dt_hour"].dt.strftime("%Y-%m-%d")
    w_df["sched_dep_hour"] = w_df["dt_hour"].dt.hour
    return w_df.drop(columns=["dt_hour"])


df = pd.read_csv(CSV_PATH)
df["sched_dep_hour"] = df["sched_dep_hour"].fillna(0).astype(int)

# Identify ONLY rows missing weather (the 185 flight3.csv rows)
missing_mask = df["weather_desc"].isna()
print(f"Rows needing weather backfill: {int(missing_mask.sum())} / {len(df):,}")

if missing_mask.any():
    groups = (
        df.loc[missing_mask]
        .groupby("origin", as_index=False)
        .agg(min_date=("flight_date", "min"), max_date=("flight_date", "max"))
    )

    weather_tables = []
    print(f"Fetching Open-Meteo archive weather for {len(groups)} origin airports...")
    for row in groups.itertuples():
        print(f"  {row.origin}: {row.min_date} -> {row.max_date}")
        weather_tables.append(fetch_airport_weather(row.origin, row.min_date, row.max_date))
        time.sleep(0.25)

    weather_all = pd.concat(weather_tables, ignore_index=True).drop_duplicates(
        subset=["origin", "flight_date", "sched_dep_hour"]
    )

    df = df.merge(weather_all, on=["origin", "flight_date", "sched_dep_hour"], how="left")

    # Fill weather_desc and numeric weather ONLY on the missing flight3 rows
    df.loc[missing_mask, "weather_desc"] = [
        wmo_to_weather_desc(code, hr)
        for code, hr in zip(df.loc[missing_mask, "api_wmo_code"], df.loc[missing_mask, "sched_dep_hour"])
    ]
    df.loc[missing_mask, "windspeed_kmph"] = df.loc[missing_mask, "api_wind_kmph"].round().astype("Int64")
    df.loc[missing_mask, "precip_mm"] = df.loc[missing_mask, "api_precip_mm"].round(1)
    df.loc[missing_mask, "humidity"] = df.loc[missing_mask, "api_humidity"].round().astype("Int64")
    df.loc[missing_mask, "pressure"] = df.loc[missing_mask, "api_pressure"].round().astype("Int64")
    df.loc[missing_mask, "cloudcover"] = df.loc[missing_mask, "api_cloudcover"].round().astype("Int64")
    # Open-Meteo ERA5 archive omits visibility; fill those 185 rows with flight2's median visibility
    df.loc[missing_mask, "visibility"] = df["visibility"].median()

    df = df.drop(columns=[c for c in df.columns if c.startswith("api_")])

df.to_csv(CSV_PATH, index=False)

weather_cols = ["weather_desc", "windspeed_kmph", "precip_mm", "humidity", "visibility", "pressure", "cloudcover"]
print(f"\nSaved {CSV_PATH.name}: {len(df):,} rows x {len(df.columns)} columns")
print("Remaining nulls in weather columns:\n", df[weather_cols].isna().sum().to_dict())
print("Backfilled flight3 weather_desc counts:\n", df.loc[df["source_file"] == "flight3.csv", "weather_desc"].value_counts().to_dict())