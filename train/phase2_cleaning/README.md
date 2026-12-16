# Phase 2 — Indian Railways Data Cleaning & Weather Enrichment

Scripts (run in order, reading `../phase0_raw/train1.csv`):

1. `clean_trains.py` — parses 12-hour clocks to 24-hour `HH:MM`, zero-pads 5-digit `train_number`, engineers domain & station congestion features, drops redundant `dep_delay`, and derives binary target `class`.
2. `enrich_weather.py` — maps station codes to Indian Railways coordinates & administrative metadata (`station_name`, `railway_zone`, `state`) and joins hourly September 2024 weather from the Open-Meteo Historical Weather API.

## Output File & Schema (28 Columns)

| File               |   Rows | Cols | Nulls | Description                                                                                                   |
| ------------------ | -----: | ---: | ----: | ------------------------------------------------------------------------------------------------------------- |
| `trains_clean.csv` | 15,000 |   28 |     0 | Cleaned & weather-enriched Indian Railways logs; `class=0`: **9,293 (61.95%)**, `class=1`: **5,707 (38.05%)** |

- **Train & Service Tier (2):** `train_number` (5-digit zero-padded), `train_category` (`Mail / Express`, `Superfast / Shatabdi / Vande Bharat`, `Special / Holiday`, `Passenger`, `Suvidha Special`)
- **Calendar & Time (4):** `train_date`, `day_of_month`, `day_of_week`, `is_weekend`
- **Station & Geography (4):** `station`, `station_name`, `railway_zone`, `state`
- **Schedule, Actuals & Delays (9):** `sch_arr`, `sch_arr_hour`, `act_arr`, `sch_dep`, `sch_dep_hour`, `act_dep`, `dwell_time_min`, `arr_delay`, `is_extreme_delay` _(note: exclude `act_arr`, `act_dep`, `arr_delay`, and `is_extreme_delay` from ML features `X` to prevent target leakage)_
- **Station Congestion (2):** `station_daily_trains`, `station_unique_trains`
- **Weather at Arrival (6):** `weather_desc`, `windspeed_kmph`, `precip_mm`, `humidity`, `pressure`, `cloudcover`
- **Target (1):** `class` (`1` if `arr_delay >= 15` min else `0`)
