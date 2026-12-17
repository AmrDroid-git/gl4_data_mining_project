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

1. **Done (Flight Phase 1 & Phase 2 — Cleaning & Enrichment):**
   - Cleaned `flight4_raw.csv` into a route-by-weekday congestion lookup (`route_sched_flights`, `route_active_airlines`) and merged `flight2.csv` + `flight3.csv` (`merge_and_enrich_flights.py`).
   - Backfilled missing weather fields on all 185 `flight3.csv` rows via the Open-Meteo archive API (`enrich_weather.py`).
   - Reconstructed 81 `-1` `act_arr` timestamps and dropped sparse/constant/leakage columns (`flight_number`, `cancelled`, `air_time_min`, `delay_category_5`) via `clean_merged_columns.py`, yielding **`flight/phase2_cleaning/flights_merged_clean.csv` (10,817 rows × 29 columns, 0 nulls)** with binary target `class` (`0`: **7,225 [66.79%]**, `1`: **3,592 [33.21%]**).
2. **Done (Train Phase 1 & Phase 2 — Profiling, Cleaning & Enrichment):**
   - Profiled `train/phase0_raw/train1.csv` (`train/phase1_profiling/profile.py` & `FINDINGS.md`): verified `15,000` rows across September 2024 with `0` nulls, `100%` equality between `arr_delay` and `dep_delay`, and `100%` timestamp arithmetic consistency within ±1 min.
   - Cleaned timestamps, zero-padded 5-digit `train_number`, engineered domain & station congestion features (`train_category`, `dwell_time_min`, `station_daily_trains`, `station_unique_trains`), and enriched station metadata + hourly Open-Meteo weather (`clean_trains.py`, `enrich_weather.py`), producing **`train/phase2_cleaning/trains_clean.csv` (15,000 rows × 28 columns, 0 nulls)** with binary target `class` (`0`: **9,293 [61.95%]**, `1`: **5,707 [38.05%]**).
3. **Done (Phase 3 EDA — Both Domains):**
   - Built descriptive stats scripts, summary tables (`tables/`), charts (`charts/`), and `DESCRIPTIVE_FINDINGS.md` in `flight/phase3_eda/` and `train/phase3_eda/`.
   - Flights findings: mean delay **16.37 min** (median **3.0**, skew **5.04**); strong airline gap (SpiceJet **44.69%** / Air India **43.75%** vs. IndiGo **23.34%**), clear afternoon/evening buildup (15:00 at **48.85%** vs. 05:00 at **15.35%**), and sharp year shift (2019: **29.36%**, Jan 2020: **47.40%**, 2025: **45.95%**). Collinear pairs (`|ρ| >= 0.55`): `route_sched_flights`/`route_active_airlines` (**0.937**), `year`/`month` (**-0.742**), `humidity`/`cloudcover` (**0.597**). Leakage to drop: `dep_delay` (**ρ = 0.659** with `arr_delay`), `act_dep`, `act_arr`.
   - Trains findings: mean delay **31.63 min** (median **7.0**, skew **12.97**, max **4,333 min**); Special/Holiday (**41.95%**) & Mail/Express (**38.73%**) lag Superfast/Shatabdi/Vande Bharat (**30.45%**); wide zone gap (SCR **49.04%**, WCR **46.95%** vs. WR **23.08%**); two **1,080 min** `dwell_time_min` outliers (train `11057`). Collinear pairs: `sch_arr_hour`/`sch_dep_hour` (**0.996**), `station_daily_trains`/`station_unique_trains` (**0.989**). Leakage to drop: `is_extreme_delay`, `act_arr`, `act_dep`.
4. **Done (Cross-Domain Comparison — `comparison/`):**
   - Generated `tables/cross_domain_overview.csv`, comparison charts (`01_flights_vs_trains_overview.png`, `02_flights_vs_trains_rain_and_weekend.png`), and `SUMMARY.md`.
   - Key insight: **rain increases train delays (+4.46 pp: 40.97% vs. 36.52%; heavy rain >= 2 mm: 42.65%)**, whereas the raw flight reversal (**-3.97 pp**) is confounded by dry Jan 2020 winter sampling (**21.45%** of dry rows vs. **1.82%** of wet rows; gap shrinks to **-1.22 pp** within 2019 alone). Weekend effects are small in both domains (flights **-1.75 pp**, trains **+0.15 pp**).
5. **Done (Phase 4 — Clustering & PCA, Both Domains):**
   - Ran `cluster_and_pca.py` in `flight/phase4_clustering/` and `train/phase4_clustering/` on 8 standardized, non-leakage, non-redundant features (`log1p` on `precip_mm` and train `dwell_time_min`, `n_init=30`, post-hoc evaluation of `class` and `arr_delay`), saving `k_metrics.csv`, `cluster_profiles.csv`, 3 validation/PCA/dendrogram charts per domain, and `FINDINGS.md`.
   - **Flights (`k=4`):** Sil **0.2624** (`n=4,000`), DB **1.4704**, CH **2,365.5**, seed stability ARI min **0.9954** / mean **0.9968**, Ward ARI **0.5326**, GMM Sil **0.0394** (zero-inflated rain hurts full-cov. GMM), PCA 2D **41.03%**, post-hoc χ² **66.35** (`p = 2.58e-14`, `V = 0.0783`), KW H **112.69** (`p = 2.90e-24`). `k=6` peaked higher on Sil (**0.2986**) but split off a 257-flight (`2.4%`) visibility outlier pocket (~19.4 km). Delay spread across regimes: **8.79 pp** (`C0` Low-Traffic Dry DEL/CCU **38.07%** vs. `C2` Rainy/Low-Vis **29.28%**).
   - **Trains (`k=3`):** Sil **0.1659** (`n=4,000`), DB **1.9913**, CH **2,219.1**, Ward ARI **0.6544**, GMM Sil **0.0114**, PCA 2D **36.23%**, post-hoc χ² **21.28** (`p = 2.40e-05`, `V = 0.0377`), KW H **18.94** (`p = 7.73e-05`). Caught and fixed a local-minimum seed issue at `n_init=10` (seeds `0`/`123`: inertia **92,641.7**, ARI **0.1560**) by raising to `n_init=30` (all 5 seeds: inertia **92,596.8**, ARI **1.0000**). Weather-only ablation (5 weather features) reproduced nearly the same clusters (ARI **0.9771**, Sil **0.2753**). Delay spread: **6.92 pp** (`C1` Monsoon Rain & Wind **43.19%** vs. `C2` Clear/Partly Cloudy Calm **36.27%**).
6. **Next (Livrable 1 Report — Due Dec 17, 2026):**
   - Compile and export the formal Partie 1 PDF report (CRISP-DM framing, source selection, preparation/enrichment, EDA, cross-domain comparison, clustering/PCA) and upload the Classroom package (report + datasets + clean source code + `requirements.txt`).
7. **Next (Livrable 2 — Supervised Modeling & App, Due Jan 23, 2027):**
   - Train and compare binary classifiers for `class` per domain (strict leakage exclusion, CV-safe categorical encoding, time-aware validation on flights), then wrap the selected models in a functional prediction app.
