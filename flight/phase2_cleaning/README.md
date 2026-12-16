# Phase 2 — Flight Data Cleaning, Merging & Schedule Congestion Enrichment

Script: `merge_and_enrich_flights.py` (reads `../phase0_raw/`).

## Pipeline Summary

1. **Schedule Congestion Lookup (`flight4`):** Cleaned `flight4_raw.csv` (removed missing schedule fields, exact duplicates, and the redundant `timezone` column), standardized airline/city names, exploded `daysOfWeek`, and aggregated unique flight slots by `(origin_city, dest_city, day_of_week)` into `route_sched_flights` and `route_active_airlines`.
2. **Harmonized Merge (`flight2.csv` + `flight3.csv`):**
   - Removed 10 internal duplicates from `flight2.csv`, flagged 76 cancelled flights (`Status == 0`), and corrected 9 midnight-wraparound arrival delays (`> 1300` min).
   - Standardized carrier names (`IndiGo`, `SpiceJet`, `GoAir`, `AirAsia India`, `Alliance Air`) and mapped IATA codes to city names (`BLR`→`Bengaluru`, `BOM`→`Mumbai`, `CCU`→`Kolkata`, `DEL`→`Delhi`, `HYD`→`Hyderabad`, etc.).
   - Left-joined `flight4` route congestion metrics (**99.99% match rate**, `10,816 / 10,817` completed flights matched).
3. **Target Variable (`class`):** Defined per standard aviation punctuality norms as `1` if `arr_delay >= 15` minutes else `0`.

## Output Files

| File                       |   Rows | Cols | Description                                                                                                                        |
| -------------------------- | -----: | ---: | ---------------------------------------------------------------------------------------------------------------------------------- |
| `flights_merged_all.csv`   | 10,896 |   31 | All deduplicated flights from `flight2` + `flight3` (includes 79 cancelled flights)                                                |
| `flights_merged_clean.csv` | 10,817 |   32 | Completed flights only (`10,632` from `flight2`, `185` from `flight3`); `class=0`: **7,225 (66.8%)**, `class=1`: **3,592 (33.2%)** |

4. **Weather Backfill (`enrich_weather.py`):** Filled the 185 `flight3.csv` rows that lacked weather data by querying the Open-Meteo archive API at each origin airport and scheduled departure hour, mapping WMO weather codes into `flight2`'s `weather_desc` vocabulary (`0` nulls remaining across all 7 weather columns).
