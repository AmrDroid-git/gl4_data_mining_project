# Flight Phase 4 — Clustering & PCA Findings

Script: `cluster_and_pca.py` · Input: `../phase2_cleaning/flights_merged_clean.csv` (`10,817 × 29`, overall delay rate `33.21%`)
Outputs: `k_metrics.csv`, `cluster_profiles.csv`, `charts/01_k_validation.png`, `charts/02_pca_and_delay_rate.png`, `charts/03_centroids_and_dendrogram.png`

## Setup & Anti-Leakage Choices

- **8 standardized features (3 operational + 5 weather):** `sched_dep_hour`, `distance_km`, `route_sched_flights`, `windspeed_kmph`, `log1p(precip_mm)`, `humidity`, `visibility`, `pressure`.
- **Excluded:** target & leakage (`class`, `arr_delay`, `dep_delay`, `act_dep`, `act_arr`), collinear duplicates (`route_active_airlines`, `cloudcover`), and temporal sampling artifacts (`year`, `month`, `source_file`).
- **K-Means settings:** `random_state=42`, `n_init=30`; Silhouette computed on a fixed `n=4,000` sample (`RandomState(42)`).

## Selection of `k` (`k = 2..8`)

|   k   |   Inertia    | Silhouette (n=4k) | Davies-Bouldin | Calinski-Harabasz | Min Cluster Share |
| :---: | :----------: | :---------------: | :------------: | :---------------: | :---------------: |
|   2   |   71,002.4   |      0.2044       |     1.8239     |      2,366.1      |       38.1%       |
|   3   |   60,939.3   |      0.2277       |     1.5566     |      2,271.1      |       5.9%        |
| **4** | **52,247.2** |    **0.2624**     |   **1.4704**   |    **2,365.5**    |     **5.6%**      |
|   5   |   44,465.4   |      0.2786       |     1.2830     |      2,557.4      |       2.4%        |
|   6   |   39,386.4   |      0.2986       |     1.2069     |      2,588.4      |       2.4%        |
|   7   |   35,978.3   |      0.2797       |     1.2169     |      2,531.8      |       2.4%        |
|   8   |   33,388.0   |      0.2802       |     1.2154     |      2,458.0      |       2.4%        |

**Why `k = 4`:** Although `k = 6` peaks higher on Silhouette (`0.2986`) and lower on Davies-Bouldin (`1.2069`), it splits off a tiny outlier pocket of **257 flights (2.4%)** with unusually high visibility (`19.40 km`, delay `24.1%`). `k = 4` preserves balanced, operationally interpretable regimes (`min = 5.6%`).

## Validation & Cross-Algorithm Checks (`k = 4`)

- **Seed stability** (5 seeds `[0, 1, 7, 123, 999]`, `n_init=30`): ARI min **`0.9954`**, mean **`0.9968`**.
- **Ward Hierarchical vs. K-Means** (`n=2,500`): ARI **`0.5326`** (Ward Silhouette **`0.2285`**).
- **GMM (full covariance):** Silhouette **`0.0394`**, ARI vs. K-Means **`0.1097`** — poor fit caused by zero-inflated `precip_mm`.
- **PCA 2D variance explained:** PC1 **`24.05%`** + PC2 **`16.98%`** = **`41.03%`**.
- **Post-hoc target tests:** χ² (cluster vs. `class`) = **`66.35`** (dof = 3, **`p = 2.58e-14`**, Cramér's `V = 0.0783`); Kruskal-Wallis (vs. `arr_delay`) = **`112.69`** (**`p = 2.90e-24`**).

## Cluster Profiles (Post-Hoc Target Evaluation)

| Cluster | Regime Label                    |     n (%)     |  Delay %   | Mean / Med Delay | Key Traits (Original Units)                                                                     |
| :-----: | :------------------------------ | :-----------: | :--------: | :--------------: | :---------------------------------------------------------------------------------------------- |
| **C0**  | Low-Traffic Dry (DEL/CCU)       | 3,938 (36.4%) | **38.07%** |  20.2 / 7.0 min  | `route_vol = 111.7`, `hum = 42.6%`, `wind = 8.3 km/h`; 83.7% 2019 (`DEL` 1,991 · `CCU` 1,720)   |
| **C1**  | Busy Long-Haul Humid (BLR)      | 2,671 (24.7%) | **30.36%** |  16.4 / 3.0 min  | `dist = 1,735.9 km`, `route_vol = 197.9`, `hum = 76.8%` (`BLR` 2,670)                           |
| **C2**  | Rainy / Low-Vis Afternoon       |  608 (5.6%)   | **29.28%** |  11.8 / 0.0 min  | `precip = 3.75 mm`, `vis = 7.79 km`, `press = 1,007.2`, `dep_hr = 15.4`; 98.7% 2019             |
| **C3**  | Busy Short-Haul Humid (BLR/BOM) | 3,600 (33.3%) | **30.67%** |  12.9 / 0.0 min  | `dist = 969.3 km`, `route_vol = 177.3`, `hum = 73.0%`; 33.2% Jan 2020 (`BLR` 2,245 · `BOM` 976) |

## Key Takeaway

Both **route network structure** (volume/distance/hub) and **weather** (humidity/rain/visibility) separate the 4 regimes, with a statistically significant **8.79 pp** delay-rate spread (`C0` vs. `C2`). `C2`'s lower raw delay rate reflects the same 2019 vs. Jan 2020 seasonal sampling effect documented in `comparison/SUMMARY.md`. Because Cramér's `V = 0.0783` is modest, supervised modeling in Partie 2 will rely primarily on carrier/hub/route interactions and nonlinear models.
