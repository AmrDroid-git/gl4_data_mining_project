# Flight data profile (quick EDA)

Scripts: `profile.py` (column profiles), `deep.py` (dates/enums/redundancy), `unified_values.py` (value ranges & vocabularies), `weather_api_check.py` (Open-Meteo feasibility). Raw data: `../phase0_raw/`. Nothing committed yet.

## Datasets

| File                    |       Rows |   Cols | Time span                   | Nature                                                                           |
| ----------------------- | ---------: | -----: | --------------------------- | -------------------------------------------------------------------------------- |
| ~~flight1~~ _(deleted)_ | ~~15,000~~ | ~~12~~ | ~~2019-01-01 → 2025-12-28~~ | **Excluded & deleted:** itineraries/price only (no delays) + synthetic anomalies |
| flight2                 |     10,718 |     29 | 2019-01-02 → 2020-01-31     | outcomes + weather + ratings; 5 airports only                                    |
| flight3                 |        190 |     18 | 2025-01-04 → 2025-09-27     | small, clean delays + cancellations, 12 airports                                 |
| flight4_raw             |    113,339 |     11 | schedules valid 2018 → 2025 | timetable only, **no delays**, city names                                        |
| flight4_clean           |     33,734 |     11 | same, filtered              | same schema as raw                                                               |

## What each uniquely has

- **flight1 _(excluded & deleted)_:** `Price`, `Additional_info` (9), `Total_stops`, full `route`, 10 airlines, 20 cities.
- **flight2:** weather (20 `weatherDesc` values + 6 numeric), `Passenger Load Factor`, `Airline Rating`, `Airport Rating`, `Market Share`, `OTP Index`, `Category` (0–4), `Status` (0/1).
- **flight3:** `Cancelled`, `AirlineCode`, `OriginCity`/`DestCity`, `AirTime_Min`, `Distance_KM`, `DayOfWeek`.
- **flight4:** validity windows (`validFrom`/`validTo`), `daysOfWeek` patterns, 14 airlines, 100+ cities — a schedule reference.

## Redundancy

- flight2: time strings ↔ numeric HHMM (`SDEP`=605 ↔ `06:05`, `SARR`, `DEP`, `ARR`); `Category` tracks delay size; `Status=0` ⇒ `Arrival Delay`=1440 (cancelled proxy).
- flight3: `Airline` ↔ `AirlineCode`; `Origin` ↔ `OriginCity`; `DayOfWeek` from date; delays derivable from scheduled vs actual times.
- flight1: `route` contains Source/destination; `Duration` = arrival − departure.
- flight4_clean is a filtered copy of flight4_raw (same columns).

## Key finding

`Category` in flight2 is effectively a delay-class target: mean `Arrival Delay` by category = **0.3 / 8.5 / 20.4 / 40.7 / 233.9 min**. This is likely the `class` variable the subject sheet asks to predict.

## Enums / places

- Airlines need normalization: `Indigo` (f2) vs `IndiGo`; `Spicejet`/`SpiceJet`; `Go Air`/`GoAir`/`Go First`; `Air Asia`/`AirAsia India`.
- Airports: f2 = 5 IATA codes (BLR, BOM, CCU, DEL, HYD), f3 = 12 IATA codes + city names, f1/f4 = city names. Overlap by code is zero with f4, but the cities overlap semantically.
- **No geocoordinates in any dataset.**

## External correlation

- Open-Meteo archive API works without a key: hourly temperature/precipitation for any lat/lon + date (tested: 2020-01-31 Delhi → 24 hourly values).
- Need an airport/city → lat/lon lookup (e.g. OurAirports public CSV; f3 gives 12 city mappings).

## Caveats

- Time ranges barely overlap: f2 is 2019–2020, f3 is 2025, f1 spans 2019–2025, f4 is schedule metadata. Cross-dataset temporal joins are limited.
- Duplicates: f2 = 10, f4_clean = 118, f4_raw = 3,404. f3 is tiny (190 rows, 5 cancellations) — weak for modeling on its own.
- **`flight1.csv` removed from `phase0_raw/`:** Excluded and deleted after profiling because it has no delay or actual arrival columns and contains synthetic generation artifacts (e.g., Akasa Air flights in 2019 prior to launch, TruJet flights in 2025 after shutdown, and `"non-stop"` flights labeled `"1 Long layover"`).

## Value ranges & discrete vocabularies (unified across datasets)

Low-level first pass of the data presentation: where semantics match, values are **merged into one vocabulary** (cities and airlines normalized) so you can gauge how much cleaning work there is. Rigorous visuals, stats and KNN/PCA-style work come later. _(Note: `flight1` numbers below are retained from the initial profiling pass prior to its deletion.)_

| Family              | Unified vocabulary / range                                                                                      | Raw variants to reconcile                                                                                                                | In       |
| ------------------- | --------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| Airlines            | **15** airlines after normalization (21 raw strings)                                                            | `Indigo`→`IndiGo`; `Spicejet`→`SpiceJet`; `Go Air`/`Go First`→`GoAir`; `Air Asia`→`AirAsia India`; `Alliance Air (India)`→`Alliance Air` | all 4    |
| Cities / airports   | **116** city names in flight4; flight1 has 20, flight3 has 12 — all 12 of f3 are inside f4                      | `Bangalore`→`Bengaluru`; `Cochin`→`Kochi`; `Kalaburgi (Gulbarga)`, `Kannur International Airport`, `MIHAN` need cleanup                  | f1/f3/f4 |
| IATA codes          | 12 codes in f3, 5 in f2 (a subset); need city→code lookup for f1/f4                                             | flight4 has no codes at all                                                                                                              | f2/f3    |
| Airline code        | 7 codes: `AI`, `I5`, `QP`, `G8`, `6E`, `SG`, `UK`                                                               | map to the unified airline names                                                                                                         | f3       |
| Delay (min)         | f2: dep −60→1440, arr −61→1440; f3: dep −5→120, arr −15→135                                                     | 1440 is a cancellation sentinel in f2                                                                                                    | f2/f3    |
| Delay `class`       | f2 `Category`: {0: 5471, 1: 2286, 2: 1026, 3: 1027, 4: 908}; mean arr delay 0.3 / 8.5 / 20.4 / 40.7 / 233.9 min | f3 needs `ArrDelay` binning to match                                                                                                     | f2/f3    |
| Cancelled           | f2 `Status`: {1: 10642, 0: 76}; f3 `Cancelled`: {0: 185, 1: 5}                                                  | f2's `Status`=0 is the cancellation proxy                                                                                                | f2/f3    |
| Stops               | 4 values: non-stop / 1 / 2 / 3 stops                                                                            | —                                                                                                                                        | f1       |
| Additional info     | 9 values (New aircraft, Business class available, Red-eye flight, …)                                            | —                                                                                                                                        | f1       |
| Day of week         | 7 weekday names (f3) vs 125–127 comma-strings like `Thursday,Friday,Saturday` (f4)                              | per-flight day vs schedule pattern — different semantics                                                                                 | f3/f4    |
| Weather description | 20 enums: Clear, Cloudy, Sunny, Mist, Overcast, light/moderate/heavy rain, thunder & drizzle variants           | f2 raw; others need API at departure                                                                                                     | f2       |
| Weather numeric     | wind 1–36 kmph, precip 0–21 mm, humidity 5–96, visibility 2–20, pressure 991–1022, cloud 0–100                  | f2 raw                                                                                                                                   | f2       |
| Price (INR)         | 2,502–17,900 (mean 9,355)                                                                                       | f1 only                                                                                                                                  | f1       |
| Distance (km)       | f2: 5 fixed values (848/1138/1244/1312/1736); f3: 76 values, 150–2130                                           | route-based computation for f1/f4                                                                                                        | f2/f3    |
| Duration / air time | f1 `Duration`: 60 variants; f3 `AirTime_Min`: 64 variants                                                       | parse / derive                                                                                                                           | f1/f3    |
| Schedule times      | f4: 288 HHMM slots; validity 2018-10-28 → 2025-10-25; `lastUpdated` constant 2025-07-16                         | schedule metadata only                                                                                                                   | f4       |

## Column availability matrix (what each dataset _can_ have)

- `✅` = ready: present, or a trivial derivation.
- `🟨` = **a reach**: possible but takes real work — e.g. weather must be fetched at the _departure_ time/place, `class` must be inferred by binning delays, airline codes need a name→code search, or many string forms must be unified.
- `❌` = not reasonably producible.

`flight4` = raw + clean (same schema). Sorted by availability (✅+🟨) — common columns first, misses last. **Basis** tells whether it is already there (`raw`) or needs prep.

| Column / family                            | Basis                                           | flight1 _(deleted)_ | flight2 | flight3 | flight4 | n/4 |
| ------------------------------------------ | ----------------------------------------------- | :-----------------: | :-----: | :-----: | :-----: | :-: |
| Airline name                               | raw all; normalize case/variants                |         🟨          |   🟨    |   ✅    |   🟨    |  4  |
| Origin / destination city                  | f1/f3/f4 raw · f2 code→city                     |         ✅          |   🟨    |   ✅    |   🟨    |  4  |
| Origin / destination IATA code             | f2/f3 raw · f1/f4 city→code lookup              |         🟨          |   ✅    |   ✅    |   🟨    |  4  |
| Route (origin→destination)                 | derived from origin/destination                 |         ✅          |   ✅    |   ✅    |   ✅    |  4  |
| Clock times (dep / arr, any)               | f1/f2/f3 raw · f4 scheduled only                |         ✅          |   ✅    |   ✅    |   ✅    |  4  |
| Day of week                                | f3/f4 raw · f1/f2 from date                     |         ✅          |   ✅    |   ✅    |   🟨    |  4  |
| Duration / air time                        | f1/f3 raw · f2/f4 derived (midnight / schedule) |         ✅          |   🟨    |   ✅    |   🟨    |  4  |
| Distance origin→destination                | f2/f3 raw · f1/f4 via coords                    |         🟨          |   ✅    |   ✅    |   🟨    |  4  |
| Airport geocoordinates (lat/lon)           | public lookup; messy f4 names                   |         🟨          |   ✅    |   ✅    |   🟨    |  4  |
| Weather numeric **at departure**           | f2 raw · others API @ departure time/place      |         🟨          |   ✅    |   🟨    |   🟨    |  4  |
| Weather description enum                   | f2 raw · others API                             |         🟨          |   ✅    |   🟨    |   🟨    |  4  |
| Airline code                               | f3 raw · others name→code research              |         🟨          |   🟨    |   ✅    |   🟨    |  4  |
| Date (full calendar date)                  | f1/f2/f3 raw · f4 none                          |         ✅          |   ✅    |   ✅    |   ❌    |  3  |
| Day of month / month / year / weekend      | from date; f4 none                              |         ✅          |   ✅    |   ✅    |   ❌    |  3  |
| Scheduled dep / arr time                   | f2/f3/f4 raw · f1 one pair only                 |         ❌          |   ✅    |   ✅    |   ✅    |  3  |
| Actual dep / arr time                      | f1/f2/f3 raw · f4 none                          |         ✅          |   ✅    |   ✅    |   ❌    |  3  |
| Flight number                              | f3/f4 raw · f1/f2 none                          |         ❌          |   ❌    |   ✅    |   ✅    |  2  |
| Delay minutes (dep / arr)                  | f2/f3 raw · f1/f4 no scheduled-vs-actual        |         ❌          |   ✅    |   ✅    |   ❌    |  2  |
| Delay class (`class`)                      | f2 raw · f3 infer by binning · f1/f4 none       |         ❌          |   ✅    |   🟨    |   ❌    |  2  |
| Cancelled flag                             | f2 proxy (`Status`=0→1440 min) · f3 raw         |         ❌          |   🟨    |   ✅    |   ❌    |  2  |
| Price                                      | f1 only                                         |         ✅          |   ❌    |   ❌    |   ❌    |  1  |
| Stops / route detail / additional info     | f1 only                                         |         ✅          |   ❌    |   ❌    |   ❌    |  1  |
| Load factor / ratings / market share / OTP | f2 only                                         |         ❌          |   ✅    |   ❌    |   ❌    |  1  |
| Schedule validity window / weekday pattern | f4 only                                         |         ❌          |   ❌    |   ❌    |   ✅    |  1  |
| **Raw column titles (count)**              | —                                               |       **12**        | **29**  | **18**  | **11**  |  —  |

**What a dumb join would look like:** only the ✅/4/4 rows (identity, place, time-of-day, derived date parts) stack directly; the 🟨 cells need the prep listed below. The outcome signal — delays, `class`, cancellations — exists **only in flight2 and flight3**; flight1 adds price/stops (and has been deleted due to synthetic anomalies); flight4 is a schedule reference with **no flight date**, so it joins only as a lookup on airline+route+weekday. Date ranges barely overlap (f2 = 2019–2020, f3 = 2025), so a date-keyed join between them yields almost nothing.

## Planned cleaning / completion (brief effort, and whether we do it)

| Task                                                                             | Scope                        | Effort           | Do it?                       |
| -------------------------------------------------------------------------------- | ---------------------------- | ---------------- | ---------------------------- |
| Normalize airline names + map to IATA code                                       | remaining 3 (`f2`/`f3`/`f4`) | low–med          | yes                          |
| City/IATA → lat/lon via OurAirports; fix messy f4 names                          | f4                           | med              | yes                          |
| Parse dates/HHMM; derive day-of-week/month/weekend                               | f2/f3                        | low              | yes                          |
| Drop duplicates (10 / 118 / 3,404)                                               | f2/f4                        | low              | yes                          |
| Weather at **departure** time/place (Open-Meteo); validate f2's existing weather | f3 (+f2 check)               | med–high         | yes                          |
| Delay minutes from scheduled vs actual                                           | f2/f3                        | low              | yes                          |
| Bin `ArrDelay` into `class` to match f2's `Category`                             | f3                           | med (bin choice) | yes — document bins          |
| Cancellation proxy from `Status=0` / 1440 min                                    | f2                           | low              | yes                          |
| Price / stops / route detail                                                     | f1 only                      | —                | excluded (`flight1` deleted) |
| Delays / `class` for f4                                                          | f4                           | —                | no — schedule reference only |
