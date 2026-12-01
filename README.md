<!-- made by Akshay Agrawal, intern at DRL -->
# Bayesian HPLC Method Optimization (AAP card)

A Bayesian-optimization card for HPLC method development: the scientist sets inputs (organic %, gradient time, pH, column…), goals (maximise resolution, minimise run time, must-pass limits) and a run budget. The tool picks starting runs, then suggests the next runs round by round until a good, confirmed method is found.

## What is here

| Folder | What it is |
|---|---|
| `backend/` | **v1 engine + API.** `optimizer.py` (BayBE wrapper: allowed-settings grid, blocked rules, LHS/FFF start, desirability score, suggestions with 90 % ranges, input importance, best measured run, stop rule), `api.py` (FastAPI + SQLite), `test_api.py`, `replay.py` (replays on real lab data), `fullgrid.py` (blind full-grid test), `report.py`. See `backend/README.md`. |
| `replay-results/` | Real-data replay results + `report.html` |
| `fullgrid/` | Full-grid blind-test results, fitted real-compound parameters, DRL 64-run grid run sheet |
| `wireframes-aap/` | The 7-step card screens (PNG + HTML sources) and the offline click-through `wireframes.html` |
| `lofi/`, `process-flow/`, `decks/` | Low-fi model, process-flow explainers, the "Choosing first runs" deck |
| `tools/` | Scripts that build the screens, deck viewer and Figma frames |
| `papers/` | Research notes and the open data sets used for testing (see below) |
| `Bayesian_HPLC_Project.md`, `PLANS.md` | Project notes and plans |
| `archive/` | Superseded October prototypes (history only) |

## Run

```
pip install baybe==0.15.0 fastapi uvicorn pydantic pandas numpy scipy scikit-learn openpyxl
python -I backend/optimizer.py                     # optimizer self-check
python -I backend/test_api.py                      # API end-to-end test
uvicorn api:app --app-dir backend --reload         # API, docs at http://127.0.0.1:8000/docs
python -I backend/replay.py dixon lhs 30           # replay on real data
python -I backend/fullgrid.py build                # rebuild fullgrid/truth.db (~70 MB, not in the repo)
GRID=real python -I backend/fullgrid.py build      # rebuild fullgrid/real.db
```

## Results so far (v1)

- **Real lab data (pool replay):** good run within budget in 100 % of repeats on Dixon 2024 and Olympus HPLC.
- **Full-grid blind test, real compounds, 3 inputs:** good run (all peaks, Rs ≥ 2, last peak ≤ 30 min) within 8 runs 53 %, within 12 runs 80 %, within 30 runs 100 % (random picking 22 / 31 / 56 %).
- Details: `replay-results/report.html`, `backend/README.md`.

## Data credits

- **Dixon et al. 2024**, *Digital Discovery* 3, 1591: optimisation 1 runs, decoded from github.com/Bourne-Group/HPLCMethodOptimisationGUI (MIT).
- **Olympus HPLC** data set (Roch, Häse et al., ChemOS), via the Olympus benchmark (MIT).
- **Van Laethem et al. 2022**, *Data in Brief* 41, 108017, "A pharmaceutical-related molecules dataset for reversed-phase chromatography retention time prediction…", Mendeley Data 10.17632/csm5gsmr5t.1 (CC BY 4.0). Used unchanged in `papers/liege2022/`; fitted parameters in `fullgrid/real_fits.csv`.
