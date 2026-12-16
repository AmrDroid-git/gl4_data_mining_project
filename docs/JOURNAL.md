# Journal

What we researched, what we tried, what we found, and why we chose the topic. Enough to justify the choice in the report — not implementation details.

## Decision: Indian railway train delays
Chosen because the professor expects us to find and clean data rather than use a ready-made clean dataset. Plan: enrich with weather (temperature, day of week). Target `class` to be defined after inspecting the data.

## What we tried
- **Tunisia** — `catalog.data.gov.tn` had bad servers; transport sites and social pages yielded no usable dataset.
- **Saudi flights** — papers used flight reports; no dataset with scheduled vs actual arrival. `adsblol` (100 GB, 2023–24) turned out to be live radio-receiver positions only — no schedule fields (scheduled/actual arrival, delay, cancelled). Abandoned after ~2 days.
- **US flights** — a Kaggle dataset was clean with millions of rows, but too ready-made for the assignment.
- **India** — railway train delay dataset on Kaggle selected. Indian flights also considered.

## Data found
Five candidates: four flight datasets in `flight/phase0_raw/` and one train dataset in `train/phase0_raw/` (links in `docs/LINKS.md`). The Hugging Face flight dataset has schedule fields only, no delay columns, so it is less useful for a delay target. Flights and trains are kept as separate domains.

## Next
Inspect the data, define `class`, then clean and enrich.
