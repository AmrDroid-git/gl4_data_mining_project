# AGENTS.md

Intent: finish the project **and its report** (CRISP-DM is iterative — not a fixed pipeline). Subject sheet: `enonce/`.

## Read these
- `README.md` — human setup
- `docs/JOURNAL.md` — what we researched, tried, and why we chose the topic
- `docs/LINKS.md` — source links, names, licenses

## Layout (suggestion, not a rule)
Two separate domains, each with its own phases: `flight/phase<N>_<label>/` and `train/phase<N>_<label>/`.
Currently `flight/phase0_raw/` and `train/phase0_raw/`; add later phases only when work starts.
Scripts reference inputs by relative path (no copies/symlinks); outputs stay in the phase.
Shared: `enonce/`, `docs/`, `collaborators/`.

## Hard rules (the non-obvious ones)
- Don't open raw CSVs directly — too large, kills token budget. Use metadata / small samples.
- Don't commit temporary exploration datasets (gitignored). Small test samples commit normally; **LFS is only for genuinely big data** (`.gitattributes`).
- LFS quota is ~1 GB shared — if we approach it, cut down rather than force it.
