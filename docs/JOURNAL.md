# Journal

Research trail, rejected avenues, and justification for our final topic and datasets (for the methodology section of the report).

## Decision: Indian Flight & Railway Delay Prediction

We chose **delay prediction on Indian domestic flights and railways** (`class`: on-time vs. delayed) as two separate transport domains. This strikes the right balance for the assignment: both domains provide real operational delay ground truth while still requiring genuine data engineering—harmonizing heterogeneous sources, fixing timestamp and cancellation anomalies, normalizing carrier/station vocabularies, and enriching records with historical weather and calendar features.

## What We Tried & Why We Pivoted

- **Tunisia (abandoned — unavailable data):** Checked `catalog.data.gov.tn` (unstable servers) as well as Tunisian transport portals and social pages, finding no usable public delay datasets. Rejected generic fallback topics (such as scraping `tayara.tn` / `mubawat.tn` for real estate) in favor of transport operations.
- **Saudi Arabia Flights (abandoned after ~2 days — missing ground truth):** Reviewed aviation studies (based on private airline reports) and tested a 60 MB batch from the 100 GB `adsblol` archive (2023–2024) plus Riyadh airport schedules (`RUH`). `adsblol` proved to be raw live radio/MLAT radar coordinates with zero schedule metadata (`scheduled_arrival`, `actual_arrival`, `delay`), while airport schedule dumps lacked actual arrival timestamps—making delay calculation impossible.
- **US Domestic Flights (rejected — too pre-cleaned):** Evaluated the 2024 US BTS flight dataset on Kaggle (`flight-data-2024`). Although large and complete, it is already standardized and plug-and-play, which goes against the professor's requirement to source, clean, and enrich raw real-world data.
- **India Railways & Flights (selected):** Found real Indian Railways running-status logs (`train1.csv`) and Indian aviation datasets (`flight2`–`flight4`) covering historical delays, recent flight logs, and airline timetables.
- **Excluded candidate (`flight1.csv` deleted):** Initially inspected four flight files, but excluded and deleted `flight1.csv` after profiling showed it had no delay or actual arrival columns (pricing/itinerary only) and contained synthetic generation artifacts (e.g., Akasa Air flights in 2019 prior to launch, TruJet flights in 2025 after shutdown, and `"non-stop"` flights labeled `"1 Long layover"`).

## Data Collected

- **Flight domain (`flight/phase0_raw/`):** `flight2.csv` (historical delays with hourly weather), `flight3.csv` (recent 2025 flight logs), and `flight4_raw.csv` / `flight4_clean.csv` (airline timetables); `flight1.csv` removed after profiling (links in `docs/LINKS.md`).
- **Train domain (`train/phase0_raw/`):** `train1.csv` (15,000 Indian Railways station arrival/departure records from September 2024).

## Progress & Next Steps

1. **Done (Flight Phase 2 — Complete):**
   - Cleaned `flight4_raw.csv` into a route-by-weekday congestion lookup (`route_sched_flights`, `route_active_airlines`) and merged `flight2.csv` + `flight3.csv` (`merge_and_enrich_flights.py`).
   - Backfilled missing weather fields on all 185 `flight3.csv` rows via the Open-Meteo archive API (`enrich_weather.py`).
   - Reconstructed 81 `-1` `act_arr` timestamps and dropped sparse/constant/leakage columns (`flight_number`, `cancelled`, `air_time_min`, `delay_category_5`) via `clean_merged_columns.py`, yielding **`flight/phase2_cleaning/flights_merged_clean.csv` (10,817 rows × 29 columns, 0 nulls)** with binary target `class` (`0`: **7,225 [66.8%]**, `1`: **3,592 [33.2%]**).
2. **Next (Train Domain):** Profile (`train/phase1_profiling/`) and clean (`train/phase2_cleaning/`) `train/phase0_raw/train1.csv` (15,000 Indian Railways records), then enrich missing weather features via Open-Meteo.
3. **Next (EDA, Clustering & Modeling):** Perform exploratory analysis, clustering, and supervised classification (`class`) on both clean datasets.

## Next Steps

2. **Done (Train Phase 1 & Phase 2 — Complete):**
   - Profiled `train/phase0_raw/train1.csv` (`train/phase1_profiling/profile.py` & `FINDINGS.md`): verified `15,000` rows across September 2024 with `0` nulls, `100%` equality between `arr_delay` and `dep_delay`, and `100%` timestamp arithmetic consistency within $\pm 1$ min.
   - Cleaned timestamps, zero-padded 5-digit `train_number`, engineered domain & station congestion features (`train_category`, `dwell_time_min`, `station_daily_trains`, `station_unique_trains`), and enriched station metadata + hourly Open-Meteo weather (`clean_trains.py`, `enrich_weather.py`), producing **`train/phase2_cleaning/trains_clean.csv` (15,000 rows × 28 columns, 0 nulls)** with binary target `class` (`0`: **9,293 [61.95%]**, `1`: **5,707 [38.05%]**).

## Next Steps
