<!-- made by Akshay Agrawal, intern at DRL -->
# v1 backend · Bayesian Method Optimization

v1 models each reported result directly (resolution, run time, tailing…) with BayBE. There is no training in advance: every `/train` call refits the model on that experiment's own runs (a few seconds).

## Run

```
uvicorn api:app --app-dir backend --reload        # docs: http://127.0.0.1:8000/docs
python -I backend/optimizer.py                    # optimizer self-check (toy HPLC)
python -I backend/test_api.py                     # API end-to-end test
python -I backend/replay.py dixon fff 30          # replay on real data (see below)
python -I backend/report.py                       # rebuild replay-results/report.html
```

Packages (all permissive licences): baybe==0.15.0, fastapi, uvicorn, pydantic 2, pandas, numpy, scipy, scikit-learn, openpyxl.

## Files

| File | What it is |
|---|---|
| `optimizer.py` | The logic: allowed-settings grid minus blocked rules, LHS / FFF starting design, goals → one 0–1 score, must-pass filter, suggestions with 90 % ranges and chance to pass, input importance, best measured run, stop rule |
| `api.py` | FastAPI app: request checks (v1 limits), SQLite storage, history (audit trail) |
| `test_api.py` | One end-to-end test of every endpoint |
| `replay.py` | Pool replays on real data: v1 may only pick runs that were really done |
| `report.py` | Builds the results page from `replay-results/*.txt` |

## API

| Call | Does |
|---|---|
| `POST /experiments` | create: inputs, outputs, blocked rules, run budget, runs per round |
| `GET /experiments` · `GET /experiments/{id}` | list · detail with runs, plan, best run, stop reason, history |
| `POST /experiments/{id}/design` | starting runs (1–5): LHS if all inputs continuous and nothing blocked, else FFF |
| `GET /experiments/{id}/runsheet` | Excel run sheet: settings filled in, result columns empty |
| `POST /experiments/{id}/results/file` | upload the filled sheet (.xlsx / .csv); empty rows = still waiting; planned vs actual differences listed |
| `POST /experiments/{id}/results` | the same as JSON; `source: earlier` for earlier OFAT runs |
| `POST /experiments/{id}/train` | next runs with predicted value, 90 % range, chance to pass; importance once runs ≥ 2 × inputs + 1 |
| `PATCH /experiments/{id}/planned/{exp_no}` | accept / edit / skip a suggestion (edit and skip need a reason) |
| `POST /experiments/{id}/runs` | add the scientist's own run (needs a reason) |
| `POST /experiments/{id}/confirm` | plan 1–3 repeats of the best measured run; verdict confirmed / not confirmed once they are in |

## Decisions in the code

- **Inputs on practical steps** (e.g. pH 0.1, °C 1): blocked rules then work exactly, and the grid is the search space (max 200,000 settings).
- **Score** = weighted geometric mean of goal scores (High / Medium / Low = 3 / 2 / 1). A must-pass output scores 1 at or inside its limit and 0 just past it, so a failing run scores 0.
- **Must-pass filter off by default** (`MIN_CHANCE_TO_PASS = 0`): on real data a filter made v1 slightly slower; a failing run already scores 0, so the model avoids likely failures. Each suggestion still shows its chance to pass. Set it above 0 only for a hard safety cut (e.g. pressure).
- **Never re-suggests a setting already run**; repeats belong to the confirm step.
- **Best run** = best measured run that passes every must-pass limit, never a prediction.
- **Reproducible:** fixed seed per suggestion; BayBE version written into the history.

## Not built yet

Postgres, login, Empower export parsing, PDF report, v2 retention model.
