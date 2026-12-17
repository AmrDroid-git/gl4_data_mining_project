# Train Phase 4 — Clustering & PCA Findings

Script: `cluster_and_pca.py` · Input: `../phase2_cleaning/trains_clean.csv` (`15,000 × 28`, overall delay rate `38.05%`)
Outputs: `k_metrics.csv`, `cluster_profiles.csv`, `charts/01_k_validation.png`, `charts/02_pca_and_delay_rate.png`, `charts/03_centroids_and_dendrogram.png`

## Setup & Anti-Leakage Choices

- **8 standardized features (3 operational + 5 weather):** `sch_arr_hour`, `log1p(dwell_time_min)`, `station_daily_trains`, `windspeed_kmph`, `log1p(precip_mm)`, `humidity`, `pressure`, `cloudcover`.
- **Excluded:** target & leakage (`class`, `arr_delay`, `is_extreme_delay`, `act_arr`, `act_dep`), collinear duplicates (`sch_dep_hour`, `station_unique_trains`), and calendar fields (data spans a single month, Sept 2024).
- **K-Means settings:** `random_state=42`, `n_init=30`; Silhouette computed on a fixed `n=4,000` sample (`RandomState(42)`).

## Selection of `k` (`k = 2..8`)

|   k   |   Inertia    | Silhouette (n=4k) | Davies-Bouldin | Calinski-Harabasz | Min Cluster Share |
| :---: | :----------: | :---------------: | :------------: | :---------------: | :---------------: |
|   2   |  104,325.5   |      0.1486       |     2.2126     |      2,253.4      |       30.8%       |
| **3** | **92,596.8** |    **0.1659**     |   **1.9913**   |    **2,219.1**    |     **9.1%**      |
|   4   |   83,085.0   |      0.1525       |     1.9007     |      2,220.9      |       8.1%        |
|   5   |   75,760.0   |      0.1531       |     1.7299     |      2,189.1      |       7.7%        |
|   6   |   69,909.2   |      0.1555       |     1.5908     |      2,148.7      |       7.3%        |
|   7   |   66,359.4   |      0.1604       |     1.6115     |      2,019.9      |       7.2%        |
|   8   |   63,354.4   |      0.1578       |     1.5954     |      1,914.9      |       6.9%        |

**Why `k = 3`:** Clear Silhouette peak (`0.1659`) with a clean elbow bend and 3 balanced monsoon weather regimes (`min = 9.1%`).

## Validation, Stability Fix & Ablation (`k = 3`)

- **Local-minimum fix (`n_init=10` → `30`):** At `n_init=10`, seeds `0` and `123` fell into a suboptimal solution (inertia `92,641.7`, ARI `0.1560`). Raising `n_init=30` resolves it completely: all 5 tested seeds converge to the exact same partition (inertia `92,596.8`, ARI min **`1.0000`**, mean **`1.0000`**).
- **Ward Hierarchical vs. K-Means** (`n=2,500`): ARI **`0.6544`** (Ward Silhouette **`0.1239`**).
- **GMM (full covariance):** Silhouette **`0.0114`**, ARI vs. K-Means **`0.0918`** — poor fit due to zero-inflated `precip_mm`.
- **Weather-only ablation (5 weather features, `k=3`):** Silhouette rises from **`0.1659` → `0.2753`**, with ARI **`0.9771`** against the full 8-feature clustering — proving weather accounts for nearly the entire partition while operational centroids stay near zero (`−0.04` to `+0.08`).
- **PCA 2D variance explained:** PC1 **`19.41%`** + PC2 **`16.82%`** = **`36.23%`**.
- **Post-hoc target tests:** χ² (cluster vs. `class`) = **`21.28`** (dof = 2, **`p = 2.40e-05`**, Cramér's `V = 0.0377`); Kruskal-Wallis (vs. `arr_delay`) = **`18.94`** (**`p = 7.73e-05`**).

## Cluster Profiles (Post-Hoc Target Evaluation)

| Cluster | Regime Label               |     n (%)     |  Delay %   | Mean / Med Delay | Key Traits (Original Units)                                              |
| :-----: | :------------------------- | :-----------: | :--------: | :--------------: | :----------------------------------------------------------------------- |
| **C0**  | Overcast Humid             | 9,199 (61.3%) | **38.15%** |  33.1 / 7.0 min  | `cloud = 95.1%`, `hum = 83.0%`, `precip = 0.09 mm`                       |
| **C1**  | Monsoon Rain & Wind        | 1,359 (9.1%)  | **43.19%** | 38.5 / 10.0 min  | `precip = 3.19 mm`, `wind = 12.5 km/h`, `hum = 90.8%`, `press = 1,003.3` |
| **C2**  | Clear / Partly Cloudy Calm | 4,442 (29.6%) | **36.27%** |  26.6 / 7.0 min  | `cloud = 20.1%`, `wind = 8.0 km/h`, `hum = 77.3%`                        |

## Key Takeaway

Without seeing `class` or `arr_delay`, K-Means isolates a monsoon storm regime (`C1`) running **+6.92 pp** above calm clear conditions (`C2`) and **+11.9 min** higher mean delay. Because Silhouette (`0.1659`) and Cramér's `V` (`0.0377`) are modest, operational/categorical attributes (`train_category`, `railway_zone`, `state`, `station`) and nonlinear models will drive supervised performance in Partie 2.
