# README (human)

Indian domestic **flight** and **railway** delay prediction (`class`: `1` if `arr_delay >= 15 min`, else `0`), structured around two separate domains plus a cross-domain comparison.

## Setup

```bash
git clone <url>
cd repo
git lfs install
```

Then read `AGENTS.md`, `docs/JOURNAL.md`, `docs/LINKS.md`.

## Status Snapshot

- **Flight Phase 1–2 (Profiling & Cleaning):** Done — `flights_merged_clean.csv` (**10,817 × 29**, 0 nulls, 33.21% delayed)
- **Train Phase 1–2 (Profiling & Cleaning):** Done — `trains_clean.csv` (**15,000 × 28**, 0 nulls, 38.05% delayed)
- **Phase 3 EDA (Both Domains):** Done — tables, charts, and `DESCRIPTIVE_FINDINGS.md`
- **Cross-Domain Comparison (`comparison/`):** Done — overview CSV, 2 charts, and `SUMMARY.md`
- **Phase 4 (Clustering & PCA) & Report / Modeling:** Next

## Folders

- `flight/` and `train/` — separate domains, each with its own `phase<N>_<label>/`:
  - `phase0_raw/` — raw downloads (`flight2`–`flight4` and `train1`)
  - `phase1_profiling/` — profiling scripts & `FINDINGS.md`
  - `phase2_cleaning/` — cleaning/enrichment scripts, `README.md`, and clean CSVs
  - `phase3_eda/` — `descriptive_analysis.py`, `plot_charts.py`, `DESCRIPTIVE_FINDINGS.md`, `tables/`, `charts/`
- `comparison/` — cross-domain synthesis (`cross_domain_summary.py`, `plot_charts.py`, `SUMMARY.md`, `tables/`, `charts/`)
- `docs/` — `JOURNAL.md` (decisions & progress), `LINKS.md` (sources & licenses)
- `enonce/` — subject sheet (`Machine Learning GL4.pdf` / `.txt`)
- `collaborators/` — personal scratch, optional

Add later phases only when work begins; scripts reference inputs by relative path.

## Quick Commands (Reproduce Phase 3 & Comparison)

```bash
python flight/phase3_eda/descriptive_analysis.py && python flight/phase3_eda/plot_charts.py
python train/phase3_eda/descriptive_analysis.py  && python train/phase3_eda/plot_charts.py
python comparison/cross_domain_summary.py        && python comparison/plot_charts.py
```

## Key Docs to Read First

- `comparison/SUMMARY.md` — side-by-side numbers and modeling takeaways
- `flight/phase3_eda/DESCRIPTIVE_FINDINGS.md` and `train/phase3_eda/DESCRIPTIVE_FINDINGS.md` — domain EDA cheat sheets
- `docs/JOURNAL.md` — topic pivots, cleaning choices, and progress log

## Data

Downloads go in the matching domain's `phase0_raw/`. License files can sit beside the data, or just send the links. Big files via Git LFS (`.gitattributes`); temp exploration data is ignored; small test samples commit normally. ~1 GB quota — cut down if near.
