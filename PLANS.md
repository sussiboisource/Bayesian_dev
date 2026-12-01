<!-- made by Akshay Agrawal, intern at DRL -->
# Plans: UX, backend, inputs & outputs, model

Written 19 Nov 2026. These are proposals; nothing here is decided.

**Sources:**
- **A**: the internal AI review.
- **B / C**: interview transcripts, cited by line (B-L##, C-L##).
- **R#**: `papers/BO_PHARMA_EVIDENCE.md`.

**Fixed goal:** find the best run (Maximize / Minimize / Target / Must-pass), HPLC, frontend first. Values on screens stay placeholders.

---

## Plan 1 · Make the UI easier (inside the AAP look)

What the scientist does:
- **Once:** set up (steps 1–4).
- **Many times, over days:** run in the lab → bring results in → decide the next runs.

So:
- **Setup** should be fast, with good defaults.
- **The loop** should take seconds per round.
- **Every number** should say whether it was measured or predicted.

### 1a. Faster setup

| # | Idea | Screen | Why | Effort |
|---|---|---|---|---|
| U1 | **Start options on Experiments:** New · Copy an earlier experiment · Start from an existing method. Each copy prefills product, inputs, ranges, limits and goals | 0 | A8 (re-typing pain); C-L14–16 (AAP templates) | S |
| U2 | **Input library:** pick pH, Column temperature, Gradient time, Flow, Start %B, Buffer strength or Column from a list. Unit and a typical range fill themselves; the scientist only edits the range | 2 | Fewer typing errors; C-L56 (the scientist's own list) | S |
| U3 | **Output presets per test type.** Example for Related Substances: Resolution (critical pair) ≥ 2.0 as a Target; Run time as Minimize; Tailing ≤ 2.0 and Pressure ≤ 400 bar as Must-pass. One click, then edit | 2 | Most setups look alike; B-L32 (target for RS / QA work) | S |
| U4 | **Live counter and inline checks:** "3 of 3 continuous inputs · 1 of 1 categorical"; red text under a field (lower > upper, range outside the hard limit) instead of a toast | 2, 3 | Errors found where they happen | S |
| U5 | **Hard limits filled from the chosen column** (pH range, max temperature, max pressure), shown as editable defaults, each with a reason | 3 | B-L30–31, B-L112–117 (column pH, pressure, temperature) | M (needs column data) |
| U6 | **Rules written as sentences:** "Never run [pH] [above] [4.2] and [Temperature] [above] [40] · reason [Column limit]" | 3 | Easier to read back than six dropdowns | S |
| U7 | **Help button on every step** (same pattern as the LHS / FFF panel): one picture + 3 lines + "in this experiment" | all | B-L96 (help when stuck) | S each |

### 1b. A faster loop

| # | Idea | Screen | Why | Effort |
|---|---|---|---|---|
| U8 | **Run sheet = results template.** The download already carries Exp No and settings, so the scientist only types the numbers. Upload matches by Exp No | 4, 6 → 5 | B-L101–102 (screenshots + Copilot today) | S |
| U9 | **Paste box:** copy the result table from the Empower report and paste it; the column mapping is remembered per user | 5 | Same pain; no integration needed | M |
| U10 | **Sticky progress line** on loop screens: "Run 5 of 8 · best Rs 2.1 (Exp 2) · target 2.0 ✓" | 5, 6 | C-L48 (budget understood as a ceiling) | S |
| U11 | **Stop panel with the reason:** "Target met at Exp 6 → confirm it" / "No gain in the last 3 runs" / "Budget used" | 6 | A (stop rule must say what triggered it) | S |
| U12 | **Edit a suggestion inline**, checked against limits as you type; **Skip** asks a reason from a short list | 6 | A-C16; R5 / R6 (human in charge) | S |
| U13 | **Run order grouped by column**, with "column changes: 1" shown (equilibration time) | 4, 6 | A10 | S (UI) + backend sort |

### 1c. Trust and clarity

| # | Idea | Screen | Why |
|---|---|---|---|
| U14 | **One visual language:** solid = measured, dashed outline = predicted, on maps, tables and charts, with one legend component | 5, 6, 7 | C-L38–47 ("is it actual or predicted?") |
| U15 | **Hide "Which inputs matter" until there are enough runs** (e.g. ≥ 2 × inputs + 1); before that, "Not enough runs yet" | 6 | A9; C-L33 |
| U16 | **History drawer:** every upload, decision and edit, with who, when and why | all | A7, A-C18 (data integrity, Part 11) |
| U17 | **Advanced settings folded away** (Focus, weights) with sensible defaults | 2, 6 | Less to read |

**Next UI batch (my pick):** U1, U3, U4, U8, U10, U11, U14, U15. All are small, all are frontend, and all address what the interviews raised.

---

## Plan 2 · How to build the backend

### 2a. Shape

```
AAP frontend (React / Bootstrap)
   │  REST + JSON
API service (Python, e.g. FastAPI): experiments · setup · design · results · model · report · audit
   │                    │                         │
Database (Postgres)   File store (uploads,      Optimizer module = wrapper around
                      kept unchanged, hashed)    the EXISTING code (B-L74, C-L59)
```

- **Python**, because every Bayesian-optimization library and the existing code are Python.
- Model training takes seconds on a CPU, so v1 calls are synchronous. A job queue comes later, only if needed.
- **Unknown, ask first:** the AAP stack, hosting and login (S5). The design above works behind any of them.

### 2b. Data (tables)

| Table | Key fields |
|---|---|
| experiment | product, test, stage, status, run_budget, runs_per_round, created_by, version |
| factor | name, type (continuous / categorical), unit, explore_lo, explore_hi, hard_lo, hard_hi, levels[] |
| fixed_condition | name, value, unit (printed on run sheets) |
| response | name, unit, goal (max / min / target / must-pass), lo, hi, target, importance (H / M / L) |
| rule | conditions (JSON), reason |
| run | exp_no, round, source (start / top-up / suggested / own / confirm / earlier), planned settings, actual settings, status (planned / sent / done / invalid / failed-limit) |
| measurement | run, response, value, critical pair (peaks), file, entered_by |
| suggestion | run, predicted mean, low, high, chance to pass, reason tag, model_version, decision (accept / edit / skip) + reason |
| model_version | algorithm, settings, data hash, seed, created |
| file | sha256, name, uploaded_by, time (never overwritten) |
| audit_event | who, when, what, before, after, reason |

### 2c. Experiment status (drives the Experiments list)

`setting up → design ready → waiting for lab (round n) → results need checking → ready to train → next runs ready → (loop) → confirming best → finished | budget used`

### 2d. API (first cut)

| Call | Does |
|---|---|
| `POST /experiments` · `PUT /experiments/{id}/setup` | create; save inputs, outputs and rules, with the same checks as U4 |
| `POST /experiments/{id}/design` | starting runs (LHS or FFF by the rule), or a check of earlier runs plus top-ups |
| `GET /experiments/{id}/runsheet` | Excel run sheet = results template (U8) |
| `POST /experiments/{id}/results` → `POST …/results/commit` | parse and preview (matched / missing / settings differ) → save the decisions |
| `POST /experiments/{id}/train` | fit the model; return next runs, map, importance and the stop panel |
| `PATCH /suggestions/{id}` · `POST /experiments/{id}/runs` | accept / edit / skip; add your own run |
| `POST /experiments/{id}/confirm` · `GET …/report` · `GET …/audit` | confirm, report, history |

### 2e. Order of work (mock first, so the UI can be shown before the model exists)

| Phase | When | Output |
|---|---|---|
| B0 | wk of 23 Nov | Get the existing code and the AAP stack answer. Write the API contract. **Mock API** that returns the screens' placeholder values, so the click-through works end to end |
| B1 | +1 wk | Experiments, setup save and validation, starting design (LHS / FFF), run sheet |
| B2 | +1 wk | Results import (Excel / CSV first), check table, statuses |
| B3 | +1–2 wk | Wrap the existing optimizer: fit, suggest, intervals, chance to pass, importance, stop rule |
| B4 | +1 wk | Report, history / audit, fixed seeds and model versions (reproducible) |
| B5 | later | Empower route (file format first, API if confirmed), MDR earlier runs |

**Tests:**
- unit tests for the parsers and the rule checker;
- fixed-seed tests for the designs;
- replay of 1–2 real past cases before any pilot.

---

## Plan 3 · Inputs and outputs: how many, and what "weightage" means

### 3a. "Weightage" means two different things. Keep them apart.

| | Inputs (pH, temperature…) | Outputs (resolution, run time…) |
|---|---|---|
| Who sets it | **Nobody.** The model learns it from the runs | **The scientist**, as High / Medium / Low |
| What it is | How strongly each input changes the results ("which inputs matter") | How much each goal counts when goals pull in different directions |
| Shown as | strong / medium / weak, only after enough runs | a word, not a number; the tool converts it |
| Why | A user-set input weight would steer the search by opinion; the point is to learn it. The scientist read it as a p-value (C-L33) | Resolution vs run time is a real trade-off that only the scientist can judge (A5) |

**Input importance (model side):**
- Taken from the model's own sensitivity per input (one "length-scale" per input, or a variance split).
- Hidden until there are at least 2 × inputs + 1 runs. Always labelled "early estimate".

**Output weights (user side):**
- Default mapping: High = 3, Medium = 2, Low = 1, normalised. For example Resolution High + Run time Medium → 0.6 / 0.4.
- Published HPLC work used 0.6 / 0.3 / 0.1 for resolution, peak count and time (R1).

### 3b. How outputs are combined (v1)

1. **Must-pass outputs are not weighted.** They are pass / fail limits (tailing ≤ 2.0, pressure ≤ 400 bar). The model predicts the chance each one passes, and a run that would likely fail is not suggested.
2. **Each objective is scored 0–1** (a desirability score):
   - Maximize: 0 at the lower value → 1 at the target or above.
   - Minimize: the reverse.
   - Target: 1 at the target, falling to 0 at the edges.
3. **Overall score = weighted geometric mean** of the objective scores × chance all must-pass outputs pass. One bad objective pulls the score down, which is what scientists expect.
4. **Every raw response is stored,** so goals and weights can change later without new lab runs (R1). The 7b "Change the goal" option already relies on this.
5. Later: a trade-off (Pareto) view of resolution vs run time instead of fixed weights (A).

### 3c. Limits for v1

| Item | v1 limit | Reason |
|---|---|---|
| Continuous inputs | **1–3** | Existing code limit (C-L59); Bayesian optimization needs far more runs per extra input (R2, R14); the scientist agrees to pick "only critical parameters" (C-L60) |
| Categorical inputs | **0–1** (Column), **2–4 options** | The scientist's summary: "three continuous variable and the category" (C-L53, C-L65). Each option adds runs; warn at 5+ (C-L57) |
| Total inputs | **≤ 4** (3 + 1) | **Check with the backend developer** that the code allows 3 + 1, not 3 in total (C1) |
| Fixed conditions | any number | Not optimised; printed on the run sheet |
| Objectives (Max / Min / Target) | **1–3**, exactly one marked High | More objectives dilute the search; 1 primary + up to 2 secondary is the common pattern (R1) |
| Must-pass outputs | **0–4** | Cheap to add; each needs its own prediction |
| Total outputs | **≤ 6** | Every output must be measurable from the Empower export; more means more data entry |
| Blocked rules | **≤ 5**, max 2 conditions each, with a reason | Keeps the allowed area understandable; hard limits only (C4) |
| Starting runs | 1–5, default 5 (decided) | Warn when fewer than the number of columns |

### 3d. Checks the UI enforces

- lower < upper;
- explore range inside the hard limit;
- units always shown;
- at least 1 objective;
- every Must-pass has a limit;
- a Target sits inside a sensible range;
- column options are unique;
- rules may not block the whole area.

---

## Plan 4 · If we build the model: what we need

### 4a. Decisions first

| # | Decision | Options | Lean |
|---|---|---|---|
| M1 | What is modelled | Resolution directly (simple) **vs** retention time per peak, then compute resolution (better, but needs peak identity, A1 / A2) | v1: model each response directly. Retention model in v2 if peak tables are available |
| M2 | How goals combine | Desirability score (3b) **vs** Pareto | Desirability in v1 |
| M3 | Next-run choice | Expected improvement with must-pass limits; batch version for 2–3 runs per round | Use what the existing code does, if it does this |
| M4 | Runs per round | 1 vs batch (C3, still open) | Support 1–3; default from the walkthrough |
| M5 | Stop rule | budget used · target met + confirmed · little chance of beating the best | Show which one fired (U11) |
| M6 | Noise | from repeat runs, or a set value per response | Ask the lab for the usual repeat spread |

### 4b. Parts the model needs

1. **Model:** a Gaussian process per response.
   - Continuous inputs scaled to 0–1; one length-scale each (this gives the importance).
   - The Column handled as a category.
   - Later: column descriptors (hydrophobic-subtraction values) so columns can share information.
2. **Starting design:**
   - centred maximin LHS;
   - FFF (cluster-centre filling inside the allowed area; JMP has it, we need our own);
   - an earlier-runs check plus top-ups.
3. **Constraints:** hard limits as bounds; blocked rules removed from the search area.
4. **Outputs per suggestion:** predicted mean, likely range (90 %), chance all must-pass outputs pass, and a reason tag (near best / untested area).
5. **Importance, stop rule and confirmation check** (repeats vs predicted range).
6. **Reproducibility:** fixed seed, saved model version and data hash for every suggestion (audit).

### 4c. Data

| Need | From | Use |
|---|---|---|
| 3–5 finished method-development studies (run tables, results, ideally chromatograms and peak tables) | the scientist's contact with real self-optimizing cases (B-L76); MDR | Replay and validation before any pilot |
| Repeat-run spread per response | lab / system suitability data | Noise setting (M6) |
| Column limits (pH, temperature, pressure) and, later, descriptors | Column Selector card or vendor sheets | U5, the model |
| Sample Empower exports | the lab | Parser and template (U8, U9) |

### 4d. Software and people

- **Code:** the existing internal code first. If it lacks a piece, use an open library: BoTorch / Ax (MIT), or BayBE (Apache-2.0, Merck KGaA: categorical inputs, constraints, earlier data). Pin versions; get library approval early.
- **People:**
  - the backend developer;
  - me (UI + model wiring);
  - a scientist for peak identity and checks;
  - QA for data integrity (Part 11).
- **Compute:** a normal server; each fit takes seconds.

### 4e. How we know it works (before any pilot)

1. **Replay:** on 1–2 real cases, do the suggestions point where the team actually found the best?
2. **Range check:** do about 9 in 10 measured results fall inside the "likely range"? If not, widen the ranges.
3. **Pilot gate:** one live method, an agreed budget, measured in runs, days and analyst hours (R8, R13). Success = target met and confirmed, and the scientist would use it again.

**Biggest risk:** peak identity. If the critical pair changes between runs, a directly modelled "resolution" can mislead (A1). The minimum is a "confirm the critical pair" tick on Results; v2 is the retention model.

---

## Order across all four plans

1. **This week (UI):** the U-picks in Plan 1. All frontend; no data needed.
2. **Week of 23 Nov:**
   - Backend B0: code access, stack, API contract, **mock API**.
   - Settle the Plan 3 limits with the backend developer (C1).
3. **Following weeks:**
   - Backend B1–B4.
   - Model M1–M6 decisions, then wrap the existing code.
   - Replay a real case.
4. **Before the pilot:** pass the checks in 4e.
