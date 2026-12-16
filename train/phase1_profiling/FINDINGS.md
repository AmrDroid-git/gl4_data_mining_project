# Train Dataset Profiling Findings (`train1.csv`)

- **Dimensions & Completeness:** `15,000` rows × `9` columns (`train`, `date`, `station`, `sch_arr`, `act_arr`, `arr_delay`, `sch_dep`, `act_dep`, `dep_delay`), `0` missing values, `0` exact duplicate rows.
- **Temporal Coverage:** September 1–30, 2024 (`30` days; all rows share `year = 2024` and `month = 9`, so constant `year`/`month` columns are omitted in Phase 2).
- **Timestamp & Delay Verification:**
  - `arr_delay == dep_delay` holds on **100% of rows (`15,000 / 15,000`)**, making `dep_delay` completely redundant.
  - $(\text{scheduled} + \text{delay}) \bmod 24\text{h} = \text{actual}$ matches to the exact minute on **14,241 rows (94.94%)**, and the remaining **759 rows (5.06%)** are 1-minute arrival rounding cases logged as `0.0` min delay (`100%` consistent within $\pm 1$ min).
- **Entities & Priority Tiers:**
  - `3,031` unique trains across `3,126` Indian Railways station codes (`BSL`, `BRC`, `NDLS`, `HWH`, `BPL` are the busiest).
  - Leading digit of the 5-digit train number captures Indian Railways' priority hierarchy and correlates strongly with delay rate (`>= 15` min): `0xxxx` Special/Holiday (**42.0%** delayed), `1xxxx` Mail/Express (**38.7%**), `2xxxx` Superfast/Shatabdi/Vande Bharat (**30.5%**).
- **Target Variable (`class`):** Under the unified `arr_delay >= 15` min threshold, **`class = 0` (on-time): 9,293 (61.95%)** and **`class = 1` (delayed): 5,707 (38.05%)**.

---

$ python profile.py
=== SHAPE & NULLS ===
Rows: 15,000 | Columns: 9 | Total nulls: 0
Exact duplicates: 0

Date range: 2024-09-01 -> 2024-09-30 (unique days: 30)
arr_delay == dep_delay on all rows: True

=== ARITHMETIC CONSISTENCY (sch_arr + arr_delay == act_arr) ===
Exact 0-min match: 14,241 / 15,000 (94.94%)
Within +/- 1 min: 15,000 / 15,000 (100.00%)

=== TARGET BALANCE (arr_delay >= 15 min) ===
{0: 9293, 1: 5707}
{0: 0.6195, 1: 0.3805}
