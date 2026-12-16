# Phase 2 — Flight Data Cleaning, Merging & Enrichment

Scripts (run in order, reading `../phase0_raw/`):

1. `merge_and_enrich_flights.py` — builds the `flight4` route-weekday congestion lookup, harmonizes `flight2.csv` + `flight3.csv`, and defines target `class`.
2. `enrich_weather.py` — backfills missing weather columns on the 185 `flight3.csv` rows via the Open-Meteo Historical Weather API.
3. `clean_merged_columns.py` — reconstructs `-1` arrival timestamps and drops sparse, constant, and target-leakage columns.

## Pipeline Summary

1. **Schedule Congestion Lookup (`flight4`):** Cleaned `flight4_raw.csv` (removed missing schedule fields, exact duplicates, and the redundant `timezone` column), standardized airline/city names, exploded `daysOfWeek`, and aggregated unique flight slots by `(origin_city, dest_city, day_of_week)` into `route_sched_flights` and `route_active_airlines`.
2. **Harmonized Merge (`flight2.csv` + `flight3.csv`):**
   - Removed 10 internal duplicates from `flight2.csv`, filtered out 79 cancelled flights (`74` from `flight2` with `Status == 0`, `5` from `flight3` with `Cancelled == 1`), and corrected 9 midnight-wraparound arrival delays (`> 1300` min).
   - Standardized carrier names (`IndiGo`, `SpiceJet`, `GoAir`, `AirAsia India`, `Alliance Air`) and mapped IATA codes to city names (`BLR`→`Bengaluru`, `BOM`→`Mumbai`, `CCU`→`Kolkata`, `DEL`→`Delhi`, `HYD`→`Hyderabad`, etc.).
   - Left-joined `flight4` route congestion metrics (**99.99% match rate**, `10,816 / 10,817` flights matched).
3. **Weather Backfill (`enrich_weather.py`):** Queried the Open-Meteo archive API at each origin airport and scheduled departure hour for the 185 `flight3.csv` rows, mapping WMO weather codes into `flight2`'s `weather_desc` vocabulary (`0` nulls remaining across all 7 weather columns).
4. **Final Schema Cleanup (`clean_merged_columns.py`):**
   - Reconstructed 81 missing `act_arr` (`"-1"`) timestamps in `flight2.csv` from `sched_arr + arr_delay`.
   - Dropped `flight_number` (98.3% missing), `cancelled` (constant `0`), `air_time_min` (98.3% missing + post-flight leakage), and `delay_category_5` (post-flight leakage replaced by binary `class`).
5. **Target Variable (`class`):** Defined per standard aviation punctuality norms as `1` if `arr_delay >= 15` minutes else `0`.

## Output File & Schema (29 Columns)

| File                       |   Rows | Cols | Nulls | Description                                                                                                                   |
| -------------------------- | -----: | ---: | ----: | ----------------------------------------------------------------------------------------------------------------------------- |
| `flights_merged_clean.csv` | 10,817 |   29 |     0 | Completed flights (`10,632` from `flight2`, `185` from `flight3`); `class=0`: **7,225 (66.8%)**, `class=1`: **3,592 (33.2%)** |

- **Calendar & Time (5):** `flight_date`, `year`, `month`, `day_of_week`, `is_weekend`
- **Carrier & Route (5):** `airline`, `origin`, `origin_city`, `dest`, `dest_city`
- **Schedule, Actuals & Delays (7):** `sched_dep`, `sched_dep_hour`, `act_dep`, `dep_delay`, `sched_arr`, `act_arr`, `arr_delay` _(note: exclude `act_dep`, `dep_delay`, `act_arr`, and `arr_delay` from ML features `X` to prevent target leakage)_
- **Distance & Congestion (3):** `distance_km`, `route_sched_flights`, `route_active_airlines`
- **Weather at Departure (7):** `windspeed_kmph`, `weather_desc`, `precip_mm`, `humidity`, `visibility`, `pressure`, `cloudcover`
- **Provenance & Target (2):** `source_file`, `class`
