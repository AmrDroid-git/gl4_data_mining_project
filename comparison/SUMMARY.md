# Cross-Domain Summary: Indian Domestic Flights vs. Railways

Comparative synthesis of Phase 3 exploratory analysis (`flight/phase3_eda/` and `train/phase3_eda/`), paired with `tables/cross_domain_overview.csv` and the two charts in `charts/`.

## 1. Side-by-Side Overview

| Metric                                     | Flights (`flights_merged_clean.csv`)                                                                   | Trains (`trains_clean.csv`)                                            |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------- |
| **Rows × Columns**                         | 10,817 × 29                                                                                            | 15,000 × 28                                                            |
| **Nulls / Duplicate rows**                 | 0 / 0                                                                                                  | 0 / 0                                                                  |
| **Date coverage**                          | 2019-01-02 to 2025-09-27 (`flight2`: 8,495 in 2019, 2,137 in Jan 2020; `flight3`: 185 in Jan–Sep 2025) | 2024-09-01 to 2024-09-30 (single monsoon month)                        |
| **Network scope**                          | 7 airlines · 12 origins · 12 destinations · 82 routes                                                  | 3,031 trains · 3,126 stations · 19 zones (9,942 `Unknown`) · 27 states |
| **Target `class` (`arr_delay >= 15 min`)** | On-time: **7,225 (66.79%)** · Delayed: **3,592 (33.21%)**                                              | On-time: **9,293 (61.95%)** · Delayed: **5,707 (38.05%)**              |
| **Mean / Median `arr_delay`**              | 16.37 min / 3.0 min (std 43.93)                                                                        | 31.63 min / 7.0 min (std 88.39)                                        |
| **IQR (P25–P75) / P90 / P95**              | -4.0 to 24.0 / 56.0 / 89.0 min                                                                         | 0.0 to 27.0 / 73.0 / 140.0 min                                         |
| **Min / Max / Skewness**                   | -61.0 / 887.0 min / 5.04                                                                               | 0.0 / 4,333.0 min / 12.97                                              |
| **Early or exact-zero arrivals**           | 3,346 early (`< 0 min`, 30.9%)                                                                         | 5,525 exact `0 min` (36.8%; no negative values)                        |
| **Extreme tail**                           | 26 flights `>= 300 min`                                                                                | 41 stops flagged `is_extreme_delay = 1` (`>= 732 min`)                 |

## 2. Key Cross-Domain Findings

- **Both domains are moderately imbalanced, with heavier train tails:** Trains run **+4.84 pp** higher in delay rate (`38.05%` vs. `33.21%`), nearly **double** the mean delay (`31.63` vs. `16.37` min), and more than **double** the skewness (`12.97` vs. `5.04`). Flights still record negative early arrivals; trains floor at `0 min`.
- **Rain impact diverges — due to seasonal confounding in flights:**
  - **Trains (no seasonal confounding, single monsoon month):** Rain (`precip_mm > 0`, n = 5,152) raises delay rate from **36.52%** (dry, mean 29.4 min) to **40.97%** (**+4.46 pp**, mean 35.9 min). Heavy rain (`>= 2 mm`, n = 755) reaches **42.65%** (mean 40.5 min).
  - **Flights (raw comparison reversed by winter sampling):** Raw wet rows (n = 933) appear _less_ delayed (**29.58%**, mean 11.9 min) than dry rows (n = 9,884, **33.55%**, mean 16.8 min; **-3.97 pp**). This is driven by **Jan 2020** (`47.40%` delay rate, n = 2,137), which accounts for **21.45%** of all dry rows vs. only **1.82%** of wet rows. Restricting to **2019 only** shrinks the gap to **-1.22 pp** (`28.26%` wet vs. `29.48%` dry).
- **Weekend vs. weekday effects are minor in both domains:**
  - **Flights:** Weekday `33.73%` (n = 7,590, 17.1 min) vs. weekend `31.98%` (n = 3,227, 14.5 min; **-1.75 pp**).
  - **Trains:** Weekday `38.00%` (n = 10,526, 30.4 min) vs. weekend `38.15%` (n = 4,474, 34.5 min; **+0.15 pp**).
- **Schedule / operational drivers differ sharply:**
  - **Flights:** Clear time-of-day cascade (15:00 peaks at **48.85%**, 18:00 at **46.39%**, 13:00 at **45.56%** vs. 05:00 at **15.35%** and 06:00 at **16.80%**), strong carrier spread (SpiceJet **44.69%** / Air India **43.75%** vs. IndiGo **23.34%**), and hub spread (BOM **40.94%**, CCU **39.33%**, DEL **35.44%** vs. BLR **28.19%**; major routes `n >= 50`: BOM→DEL **40.83%** vs. BLR→BOM **26.01%**).
  - **Trains:** Flatter hourly curve (12:00 peaks at **43.06%**, 09:00 at **42.21%** vs. 06:00 at **31.03%**), clear service-tier spread (Special / Holiday **41.95%** mean 51.9 min and Mail / Express **38.73%** vs. Superfast / Shatabdi / Vande Bharat **30.45%**), and wide zone spread among known zones with `n >= 200` (SCR **49.04%**, WCR **46.95%** vs. WR **23.08%**, NWR **27.51%**).

## 3. Modeling Implications (Phase 4 & Supervised Prep)

1. **Leakage columns to exclude before clustering/classification:**
   - **Flights:** `arr_delay`, `dep_delay` (Spearman ρ = **0.659** with `arr_delay`), `act_dep`, `act_arr`.
   - **Trains:** `arr_delay`, `is_extreme_delay` (derived from `arr_delay`), `act_arr`, `act_dep`.
2. **High collinearity pairs (`|ρ| >= 0.55`) to deduplicate (especially for distance-based clustering & linear models):**
   - **Flights:** `route_sched_flights` vs. `route_active_airlines` (**ρ = 0.937**), `year` vs. `month` (**ρ = -0.742**, sampling artifact), `humidity` vs. `cloudcover` (**ρ = 0.597**).
   - **Trains:** `sch_arr_hour` vs. `sch_dep_hour` (**ρ = 0.996**), `station_daily_trains` vs. `station_unique_trains` (**ρ = 0.989**).
3. **Skewed inputs to transform (`log1p`) before scaling/K-Means:** `precip_mm` in both domains, plus `dwell_time_min` in trains (median 2.0 min, two **1,080 min** outliers on train `11057`).
4. **Weak single-feature linear signals:** Outside leakage columns, max univariate Spearman `|ρ|` with `arr_delay` is **0.187** in flights (`sched_dep_hour`) and **0.093** in trains (`dwell_time_min`), confirming non-linear interactions and categorical entities (airline, route, category, zone) will be key for supervised models.
5. **Temporal validation caution (flights):** Because `year` shifts mix/delay rate sharply (2019: `29.36%`, Jan 2020: `47.40%`, 2025: `45.95%`), avoid leaking source-file artifacts into clustering and evaluate time-aware splits alongside stratified CV during supervised modeling.

## 4. Outputs in This Folder

- `cross_domain_summary.py` — generates `tables/cross_domain_overview.csv`
- `plot_charts.py` — generates:
  - `charts/01_flights_vs_trains_overview.png`
  - `charts/02_flights_vs_trains_rain_and_weekend.png`
