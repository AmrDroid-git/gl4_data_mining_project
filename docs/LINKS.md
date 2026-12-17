# Raw data sources

Downloader: **you** for Kaggle (login needed). GitHub and Hugging Face files were public, so they were downloaded directly.

Flights → `flight/phase0_raw/` · Train → `train/phase0_raw/`

| Name                                 | Original file                | Source                                                                                                        | By   | License | Size   | Notes                                                                                                              |
| ------------------------------------ | ---------------------------- | ------------------------------------------------------------------------------------------------------------- | ---- | ------- | ------ | ------------------------------------------------------------------------------------------------------------------ |
| `flight1.csv` _(excluded & deleted)_ | flights.csv                  | https://www.kaggle.com/datasets/shraddha4ever20/indian-domestic-flights-dataset-20192025/data                 | you  | TBD     | 1.6 MB | Excluded after profiling: route/price only (no delay/actual arrival) & synthetic artifacts (see `docs/JOURNAL.md`) |
| `flight2.csv`                        | Dataset.csv                  | https://www.kaggle.com/datasets/shaunakmajumdar/flight-delay                                                  | you  | TBD     | 1.5 MB | scheduled/actual dep+arr, delays, weather                                                                          |
| `flight3.csv`                        | india_flight_delays_2025.csv | https://github.com/TejShah804/India-Flight-Delay-Data-Analysis-Project/blob/main/india_flight_delays_2025.csv | here | TBD     | 19 KB  | small; delays + cancelled                                                                                          |
| `flight4_raw.csv`                    | Air_full-Raw.csv             | https://huggingface.co/datasets/Kabil007/IndianDomesticAirlineDataset/tree/main                               | here | TBD     | 14 MB  | schedules only — no delay columns                                                                                  |
| `flight4_clean.csv`                  | Air-Clean.csv                | same HF dataset                                                                                               | here | TBD     | 4.3 MB | same columns as raw                                                                                                |
| `train1.csv`                         | datset railway.csv           | https://www.kaggle.com/datasets/codingsaint/sample-dataset-for-railway-train-delay                            | you  | TBD     | 969 KB | train, sch/act arr+dep, delays                                                                                     |

## External Enrichment API

- **Open-Meteo Historical Weather Archive API** — used by `flight/phase2_cleaning/enrich_weather.py` (185 `flight3.csv` rows) and `train/phase2_cleaning/enrich_weather.py` (15,000 `train1.csv` rows) to backfill hourly weather variables.

## Hugging Face download (worked without login)

```bash
curl -L -o flight4_raw.csv   "[https://huggingface.co/datasets/Kabil007/IndianDomesticAirlineDataset/resolve/main/Air_full-Raw.csv](https://huggingface.co/datasets/Kabil007/IndianDomesticAirlineDataset/resolve/main/Air_full-Raw.csv)"
curl -L -o flight4_clean.csv "[https://huggingface.co/datasets/Kabil007/IndianDomesticAirlineDataset/resolve/main/Air-Clean.csv](https://huggingface.co/datasets/Kabil007/IndianDomesticAirlineDataset/resolve/main/Air-Clean.csv)"
```

No `huggingface_hub` install needed — plain `curl` worked.

Licenses: TBD — check original Kaggle/GitHub/HF dataset cards before final submission if required.
