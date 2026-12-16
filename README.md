# README (human)

## Setup
```bash
git clone <url>
cd repo
git lfs install
```
Then read `AGENTS.md`, `docs/JOURNAL.md`, `docs/LINKS.md`.

## Folders
- `flight/` and `train/` — separate domains, each with its own `phase<N>_<label>/`
- `flight/phase0_raw/` — flight1..flight4 downloads
- `train/phase0_raw/` — train1 download
- `docs/JOURNAL.md` — research, attempts, decisions
- `docs/LINKS.md` — source links, name mapping, licenses
- `enonce/` — subject sheet
- `collaborators/` — personal scratch, optional

Add later phases only when work begins; scripts reference inputs by relative path.

## Data
Downloads go in the matching domain's `phase0_raw/`. License files can sit beside the data, or just send the links. Big files via Git LFS (`.gitattributes`); temp exploration data is ignored; small test samples commit normally. ~1 GB quota — cut down if near.

Nothing committed yet.
