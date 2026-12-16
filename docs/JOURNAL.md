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

## Next Steps

1. Harmonize, deduplicate, and clean the delay-labeled flight and train tables on `main`.
2. Define the target `class` (`< 15 min` vs. `>= 15 min` delay) and remove post-event leakage features.
3. Enrich missing weather/calendar context via the Open-Meteo archive API before EDA, clustering, and modeling.
