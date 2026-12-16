from pathlib import Path
import time
import pandas as pd
import requests

DIR = Path(__file__).resolve().parent
CSV_PATH = DIR / "trains_clean.csv"
CACHE_DIR = DIR / ".weather_cache"

DATAMEET_STATIONS_URL = "https://raw.githubusercontent.com/datameet/railways/master/stations.json"
BACKUP_STATIONS_URL = "https://raw.githubusercontent.com/prasenjit-27/Indian-Railway-Data/main/stations.json"


def load_station_lookup():
    """Fetch Indian Railways station coordinates, zone, state, and official name."""
    records = {}

    # 1. Primary source: DataMeet Railways GeoJSON
    try:
        r = requests.get(DATAMEET_STATIONS_URL, timeout=60)
        r.raise_for_status()
        for feat in r.json().get("features", []):
            props = feat.get("properties") or {}
            geom = feat.get("geometry") or {}
            coords = geom.get("coordinates")
            code = str(props.get("code") or "").strip().upper()
            if code and coords and len(coords) >= 2 and coords[0] is not None and coords[1] is not None:
                lon, lat = float(coords[0]), float(coords[1])
                if 6.0 <= lat <= 38.0 and 68.0 <= lon <= 98.0:
                    records[code] = {
                        "station_name": str(props.get("name") or code).strip(),
                        "railway_zone": str(props.get("zone") or "Unknown").strip(),
                        "state": str(props.get("state") or "Unknown").strip(),
                        "lat": lat,
                        "lon": lon,
                    }
    except Exception as exc:
        print(f"Warning: primary station lookup failed ({exc}), trying backup...")

    # 2. Secondary source: fill any missing station codes
    try:
        r2 = requests.get(BACKUP_STATIONS_URL, timeout=60)
        r2.raise_for_status()
        for item in r2.json():
            code = str(item.get("code") or "").strip().upper()
            coords = item.get("coordinates") or {}
            lat, lon = coords.get("latitude"), coords.get("longitude")
            if code and code not in records and lat is not None and lon is not None:
                lat, lon = float(lat), float(lon)
                if 6.0 <= lat <= 38.0 and 68.0 <= lon <= 98.0:
                    records[code] = {
                        "station_name": str(item.get("name") or code).strip(),
                        "railway_zone": str(item.get("zone") or "Unknown").strip(),
                        "state": str(item.get("state") or "Unknown").strip(),
                        "lat": lat,
                        "lon": lon,
                    }
    except Exception as exc:
        print(f"Warning: secondary station lookup skipped ({exc})")

    return pd.DataFrame.from_dict(records, orient="index").reset_index().rename(columns={"index": "station"})


def wmo_to_weather_desc(code, hour):
    """Map Open-Meteo WMO weather_code + scheduled arrival hour to flight2's weather_desc labels."""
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


def fetch_weather_batch(grid_batch, start_date, end_date, max_retries=6):
    """Fetch hourly archive weather for a batch of (grid_lat, grid_lon) pairs."""
    lats = ",".join(str(g[0]) for g in grid_batch)
    lons = ",".join(str(g[1]) for g in grid_batch)
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": lats,
        "longitude": lons,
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

    session = requests.Session()
    delay = 2.0
    payload = None

    for attempt in range(1, max_retries + 1):
        try:
            resp = session.get(url, params=params, timeout=90)
            if resp.status_code == 429 or resp.status_code >= 500:
                raise requests.HTTPError(f"HTTP {resp.status_code}", response=resp)
            resp.raise_for_status()
            payload = resp.json()
            break
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError, ValueError) as exc:
            session.close()
            session = requests.Session()
            if attempt == max_retries:
                raise
            sleep_for = min(delay * (2 ** (attempt - 1)), 30.0)
            print(f"    Retry {attempt}/{max_retries - 1} after {type(exc).__name__} (sleeping {sleep_for:.1f}s)...")
            time.sleep(sleep_for)

    session.close()

    items = [payload] if isinstance(payload, dict) else payload
    frames = []
    for (glat, glon), item in zip(grid_batch, items):
        hourly = item["hourly"]
        dt_hr = pd.to_datetime(hourly["time"])
        frames.append(pd.DataFrame({
            "grid_lat": glat,
            "grid_lon": glon,
            "train_date": dt_hr.strftime("%Y-%m-%d"),
            "sch_arr_hour": dt_hr.hour,
            "api_wmo_code": hourly["weather_code"],
            "windspeed_kmph": hourly["wind_speed_10m"],
            "precip_mm": hourly["precipitation"],
            "humidity": hourly["relative_humidity_2m"],
            "pressure": hourly["pressure_msl"],
            "cloudcover": hourly["cloud_cover"],
        }))
    return pd.concat(frames, ignore_index=True)


df = pd.read_csv(CSV_PATH)
# Drop existing enrichment columns if re-running
drop_existing = [
    "station_name", "railway_zone", "state",
    "weather_desc", "windspeed_kmph", "precip_mm", "humidity", "pressure", "cloudcover",
]
df = df.drop(columns=[c for c in drop_existing if c in df.columns])

print("Loading Indian Railways station coordinates...")
stn_lookup = load_station_lookup()
df = df.merge(stn_lookup, on="station", how="left")

matched_pct = df["lat"].notna().mean() * 100
print(f"Matched station coordinates: {df['lat'].notna().sum():,} / {len(df):,} rows ({matched_pct:.2f}%)")

# Snap coordinates to 0.25-deg ERA5 grid cells
df["grid_lat"] = (df["lat"] * 4).round() / 4
df["grid_lon"] = (df["lon"] * 4).round() / 4

unique_grids = (
    df.dropna(subset=["grid_lat", "grid_lon"])[["grid_lat", "grid_lon"]]
    .drop_duplicates()
    .itertuples(index=False, name=None)
)
unique_grids = list(unique_grids)

min_date = df["train_date"].min()
max_date = df["train_date"].max()
batch_size = 15
CACHE_DIR.mkdir(exist_ok=True)
weather_parts = []

total_batches = (len(unique_grids) - 1) // batch_size + 1 if unique_grids else 0
print(f"Fetching Open-Meteo archive weather for {len(unique_grids)} unique 0.25° grid cells ({min_date} -> {max_date})...")

for idx in range(total_batches):
    start_i = idx * batch_size
    batch = unique_grids[start_i : start_i + batch_size]
    cache_file = CACHE_DIR / f"batch_{idx + 1:03d}_of_{total_batches:03d}_{min_date}_{max_date}.csv"

    if cache_file.exists():
        print(f"  Batch {idx + 1}/{total_batches} ({len(batch)} cells) -> loaded from cache")
        weather_parts.append(pd.read_csv(cache_file))
        continue

    print(f"  Batch {idx + 1}/{total_batches} ({len(batch)} cells)...")
    part = fetch_weather_batch(batch, min_date, max_date)
    part.to_csv(cache_file, index=False)
    weather_parts.append(part)
    time.sleep(1.0)

weather_grid = pd.concat(weather_parts, ignore_index=True).drop_duplicates(
    subset=["grid_lat", "grid_lon", "train_date", "sch_arr_hour"]
)

df = df.merge(weather_grid, on=["grid_lat", "grid_lon", "train_date", "sch_arr_hour"], how="left")
df["weather_desc"] = [
    wmo_to_weather_desc(code, hr)
    for code, hr in zip(df["api_wmo_code"], df["sch_arr_hour"])
]

# Fill metadata & weather for any minor halt codes absent from public station directories
df["station_name"] = df["station_name"].fillna(df["station"])
df["railway_zone"] = df["railway_zone"].fillna("Unknown")
df["state"] = df["state"].fillna("Unknown")

for col in ["windspeed_kmph", "precip_mm", "humidity", "pressure", "cloudcover"]:
    df[col] = df[col].fillna(df.groupby(["train_date", "sch_arr_hour"])[col].transform("median"))

def mode_or_default(s):
    m = s.mode()
    return m.iloc[0] if not m.empty else "Cloudy"

df["weather_desc"] = df["weather_desc"].fillna(
    df.groupby(["train_date", "sch_arr_hour"])["weather_desc"].transform(mode_or_default)
)

# Round numeric weather columns to match flights_merged_clean.csv formatting
df["windspeed_kmph"] = df["windspeed_kmph"].round().astype(int)
df["precip_mm"] = df["precip_mm"].round(1)
df["humidity"] = df["humidity"].round().astype(int)
df["pressure"] = df["pressure"].round().astype(int)
df["cloudcover"] = df["cloudcover"].round().astype(int)

df = df.drop(columns=["lat", "lon", "grid_lat", "grid_lon", "api_wmo_code"])
df.to_csv(CSV_PATH, index=False)

print(f"\nSaved {CSV_PATH.name}: {len(df):,} rows x {len(df.columns)} columns")
print("Remaining nulls across entire dataset:", int(df.isna().sum().sum()))
print("Weather condition counts:\n", df["weather_desc"].value_counts().to_dict())