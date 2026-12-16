"""Check that public Open-Meteo archive weather can enrich flights by departure time/place.

No key needed. Kept as a one-off connectivity/feasibility check (the heredoc run).
"""
from pathlib import Path
import pandas as pd
import requests

RAW = Path(__file__).resolve().parent.parent / "phase0_raw"
f4 = pd.read_csv(RAW / "flight4_raw.csv")

print("f4 origin sample:", f4.origin.dropna().unique()[:25].tolist())
print("f4 destination sample:", f4.destination.dropna().unique()[:25].tolist())

response = requests.get(
    "https://archive-api.open-meteo.com/v1/archive",
    params={
        "latitude": 28.5562,  # Delhi
        "longitude": 77.1,
        "start_date": "2020-01-31",
        "end_date": "2020-01-31",
        "hourly": "temperature_2m,precipitation",
    },
    timeout=30,
)
print("Open-Meteo status:", response.status_code)
if response.ok:
    hourly = response.json()["hourly"]
    print("hours:", len(hourly["time"]))
    print("temperature range:", min(hourly["temperature_2m"]), max(hourly["temperature_2m"]))
else:
    print(response.text[:200])
