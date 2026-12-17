# AGENTS.md

Intent: finish the project **and its report** (CRISP-DM is iterative — not a fixed pipeline). Subject sheet: `enonce/`.

## Read these

- `README.md` — human setup, status snapshot, and folder guide
- `docs/JOURNAL.md` — research trail, decisions, and phase progress
- `docs/LINKS.md` — source links, names, licenses
- `comparison/SUMMARY.md` — verified cross-domain EDA summary and modeling prep notes
- `flight/phase4_clustering/FINDINGS.md` & `train/phase4_clustering/FINDINGS.md` — clustering/PCA validation and cluster profiles

## Layout (suggestion, not a rule)

Two separate domains, each with its own phases: `flight/phase<N>_<label>/` and `train/phase<N>_<label>/`.

- Completed: `phase0_raw/`, `phase1_profiling/`, `phase2_cleaning/`, `phase3_eda/`, `phase4_clustering/` (both domains), plus shared `comparison/`.
- Next: formal **Partie 1 report** (due Dec 17, 2026), then Partie 2 supervised modeling & functional app (due Jan 23, 2027).

Scripts reference inputs by relative path (no copies/symlinks); outputs stay in the phase.
Shared: `enonce/`, `docs/`, `comparison/`, `collaborators/`.

## Hard rules (the non-obvious ones)

- Don't open raw CSVs directly — too large, kills token budget. Use metadata / small samples / clean Phase 2 outputs (`flight/phase2_cleaning/flights_merged_clean.csv`, `train/phase2_cleaning/trains_clean.csv`).
- Don't commit temporary exploration datasets (gitignored). Small test samples commit normally; **LFS is only for genuinely big data** (`.gitattributes`).
- LFS quota is ~1 GB shared — if we approach it, cut down rather than force it.
- **No target leakage in clustering or modeling:** Exclude `arr_delay`, `dep_delay`, `act_dep`, `act_arr` in flights; exclude `arr_delay`, `is_extreme_delay`, `act_arr`, `act_dep` in trains. Keep `class` (`arr_delay >= 15 min`) strictly post-hoc in unsupervised work.
- **Avoid collinear / artifact duplicates in distance-based models:** Drop one from `route_sched_flights`/`route_active_airlines` (ρ = 0.937), `sch_arr_hour`/`sch_dep_hour` (ρ = 0.996), and `station_daily_trains`/`station_unique_trains` (ρ = 0.989). Exclude `year`/`month`/`source_file` from flight clustering so clusters reflect operational/weather regimes rather than Jan 2020 sampling bias.
- **Reproducibility & transforms:** Apply `log1p` to heavily skewed inputs (`precip_mm` in both domains; `dwell_time_min` in trains) before scaling, and keep `n_init=30` in K-Means (prevents the suboptimal local minimum observed on Trains at `k=3` with `n_init=10`).
