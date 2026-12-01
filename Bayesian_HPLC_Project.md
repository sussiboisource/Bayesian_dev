# Bayesian HPLC Method Optimization (AAP) · Project Notes

Single merged document, 1 Nov 2026. It replaces the earlier separate notes: workflow, open items, user journey, AAP integration, student guide, papers list, UI reference and the deck source. **Where older notes disagreed, the latest decision wins.** Superseded decisions are listed once in section 10 and nowhere else.

Main files that stay next to this document:
- `wireframes-aap/*.png`: the screen images (static, exact AAP look)
- `decks/2026-11-01_Choosing_First_Runs/`: the deck, md source and HTML viewer together (saved)
- `reference/aap-ui/product_details.original.html`: the saved AAP page all screens copy
- `papers/`: saved papers and the Dixon 2024 run data
- `tools/`: scripts that rebuild the images and the deck viewer

---

## 1. Where things stand (5 Nov 2026)

| Topic | Current decision |
|---|---|
| What we build | The **Bayesian Method Optimization** card in AAP (Analytical Method Development). Frontend designs only for now; no backend |
| Look | **Exactly** the AAP Intelligent Analytical Experimentation pages: same top bar, sidebar, cards, fields, buttons (section 7). The AAP footer (support email, "Powered by DPEx") is left out on purpose |
| Steps (sidebar) | 1 Product Details · 2 Inputs & Outputs · 3 Safe Limits · 4 Starting Design · 5 Results ⟲ · 6 Model & Next Runs ⟲ · 7 Narrow & Finish |
| Two ways to start (step 4) | **New experiment:** the user sets a **run budget** (example 8) and **runs per round**; the tool makes the starting runs, then suggests runs round by round, aiming to reach the best method within the budget. **Import earlier test results** (Start from Earlier Runs = Yes, screen 4b): the tool checks each earlier run (used / not used, with the reason), maps the coverage and suggests **top-up runs only in the gaps** (starting runs wanted − usable earlier runs) |
| Step order | **Steps unlock one at a time.** Later steps are dimmed and can't be opened; done steps can be revisited. Moving forward only through each screen's own button (Proceed, Send to Empower, Train Model) |
| Units | Metric everywhere: °C, min, bar, mg (pH has no unit) |
| Blocked combinations | Rules can use the categorical input. Example: Rule 1 "pH above 4.2 and temperature above 40 °C" (all columns); Rule 2 "Column is C18 and pH above 6.5". The Search Area map shows one column at a time through a Column picker |
| Prototypes | (1) `wireframes-aap/wireframes.html`: one offline file with a **Click-through** tab (real typing, every dropdown and button, sequential steps, column pickers) and an **All screens** gallery. (2) Figma prototype (editable layers, Present mode): https://www.figma.com/design/fKh2T2FWIY6QgSEhPxRQql. (3) `wireframes-aap/figma-preview.html`: staging copy of the Figma prototype (same frames, overlays, transitions and timings, from `tools/figma/flow.py`); changes are checked here first and its "Pending for Figma" list is published in one batch. Section 2.2 |
| Goal of the tool (16 Nov) | Find the best run: each output is Maximize, Minimize, Target (reach a value) or Must-pass. Not a MODR hand-off (D3). Values on the screens are placeholders; the work is the user journey and the frontend, not the optimizer |
| Journey states added (16 Nov, staging copy only, not yet in Figma) | **0 Experiments**: the list a scientist comes back to, with a status per experiment. **Round strip** on Results and Model & Next Runs. **Results, waiting for the lab** (rounds 0 and 1) and **Results, round 1**: sending runs now returns to Results, so the loop is visible. **5c Results that need a decision**: missing run, different settings, invalid run vs failed limit. **7b Budget used, target not met**: add runs, change inputs, change the goal, or stop. Chosen files now show in the file field |
| Landscape research (25 Nov) | `papers/HPLC_OPTIMIZATION_LANDSCAPE.md`. The LHS / FFF start is fine. Three approaches exist: retention modelling (DryLab, ACD, ChromSword, Fusion, AutoLC; pharma-mature, needs peak identity), statistical DoE, and black-box Bayesian optimization (ours). Hybrids are best in tests. AutoLC, the one same-system comparison: retention modelling is more efficient but depends on peak tracking; BO is more flexible but limited in scalability. Plan: v1 = BO on reported responses; store peak tables from day one; v2 = hybrid if Empower gives peak IDs. Open before backend: K1 licences, K2 Empower peak IDs, K3 existing code, K4 how often the critical pair swaps |
| Plans (19 Nov, proposals) | `PLANS.md`: (1) UI ideas U1–U17 inside the AAP look; (2) backend shape, tables, status flow, API, phases B0–B5 (mock API first); (3) inputs vs outputs "weightage" (inputs learned by the model, outputs High / Medium / Low set by the scientist), v1 limits (≤ 3 continuous + 1 column, ≤ 3 objectives, ≤ 4 must-pass, ≤ 6 outputs); (4) model decisions M1–M6, data and checks before a pilot |
| AAP screens update (19 Nov) | Help button on Starting Design (4, 4b) with the LHS vs FFF panel; Reason per blocked rule; Run Budget + Runs per Round on step 4; screen 6 predicted ranges, plain "why", Your decision, Add My Own Run, importance as strong / medium / weak. Staging only; pending for the next Figma batch |
| Lo-fi model v2 (18 Nov, proposal, nothing decided) | `lofi/lofi-model.html`: 12 lo-fi frames of the journey after both interviews, each change annotated with its evidence. Biggest changes: a **Confirm best** step (7c), **Measured / Predicted** labels, **earlier runs first** plus the current method as run 1, **plan before the first run**, and suggestions with a range, a chance to pass and Accept / Edit / Skip. Change list L1–L27 in `expert-input/INSIGHTS_T1_T2.md`; published evidence in `papers/BO_PHARMA_EVIDENCE.md`; next steps and decisions V1–V8 in `lofi/PLAN_AFTER_LOFI.md` |
| Expert input (18 Nov) | `expert-input/`: the internal AI review (A), scientist interview 1 transcript (B), interview 2 transcript (C, added 18 Nov evening), and **`DECISION_CHECK.md`**: what they confirm, 9 conflicts that need a decision (inputs in v1, starting runs, one run vs batch, what Safe Limits are for, search range vs hard limit, "8 runs", MODR, status of the October simulations, card names), a backend list for next week and questions for interview 2. Nothing there is decided until copied here. Superseded October artifacts are saved in `archive/claude-artifacts/` |
| Sharing with other laptops | `wireframes-aap/RECREATE_WIREFRAMES.md` lets an LLM with no context rebuild the screens (sections 1–8) and the interactive prototype (section 9) |
| Starting design rule | All inputs continuous **and** no blocked combinations → **Latin hypercube (centred maximin)**. Any categorical input **or** any blocked combination → **Fast Flexible Filling (FFF)** |
| Why blocked combinations use FFF | LHS slices each full input range, so it can place a run inside a blocked zone. FFF places runs only inside the allowed region; it was designed for non-rectangular regions (Lekivetz & Jones 2015) |
| Starting runs | The user picks **1–5** (No. of Starting Runs dropdown on screen 4; default 5). Keep it to about a quarter of the run budget or less |
| Earlier runs | A project can start from earlier runs; they are kept, and the top-up runs follow the same rule |
| Bayesian loop | Gaussian process plus Expected Improvement, one round at a time, with a stop rule (no real gain in the last 3 runs, or budget used) |
| Simulations / optimizer code | Removed from the project. Claims rely on published sources only |
| Main output | Still open (D3): best method plus narrowed ranges now; MODR hand-off shown as an option |
| Starting situations | Two cases to design for: brand-new experiment (space-filling start) and earlier runs available (check, reuse, top up). Research in section 9 |
| Target to beat (internal) | The senior's tool: accurate best result within 8 runs for 2 continuous + 1 categorical input. Cannot be shared; a minor direction for now, not started (section 9.5) |

## 2. The Bayesian card in AAP

### 2.1 Side by side with Active Experimentation

Active Experimentation plans every run up front. The Bayesian card plans a few runs, learns from them and suggests the next ones in a loop.

| # | AAP Active Experimentation (live) | Bayesian card | Reuse |
|---|---|---|---|
| 1 | Product Details | **Product Details**: same fields (Vertical, Product, Stage, Market, Test Name, Instrumentation, Strength, Goal) | Same screen |
| 2 | Cpp & Cpa | **Inputs & Outputs**: continuous inputs (name, lower, upper, units) and categorical inputs (name, options); outputs (CPA, Goal = Maximize / Minimize / Must-pass, lower, upper, units) | Same pattern; Goal adds Must-pass |
| 3 | Interactions | **Safe Limits**: blocked combinations ("pH is above 4.2 and column temperature is above 40 °C") and the search area | New screen in the same style |
| 4 | No. of Experiments | **Starting Design**: design set by the rule, number of runs, start from earlier runs, run table, run map, Download Excel / Send to Empower | Replaces Interactions and No. of Experiments |
| 5 | Experiment Summary | **Results**: upload the Empower export or filled Excel, run table with outputs and pass/fail, best so far | Same run-table idea, per round |
| 6 | Rank Order & Synthetic Data | **Model & Next Runs**: model summary (best measured, model check, stop rule), predicted resolution map, which inputs matter, suggested next runs (runs per round, focus) | New |
| 7 | Knowledge Space | **Narrow & Finish**: best method and narrowed ranges, best result by run, confirmation runs, Download Report, Hand off to MODR | New |
| 8 | MODR | Only if IPDO keeps MODR as the final output (D3) | Possibly reused |

### 2.2 Screen images

Static images with example values, built on the exact AAP page (`tools/build_aap_screens.py`):

| Screen | Image |
|---|---|
| 1 Product Details | `wireframes-aap/01-product-details.png` |
| 2 Inputs & Outputs | `wireframes-aap/02-inputs-outputs.png` |
| 3 Safe Limits | `wireframes-aap/03-safe-limits.png` |
| 4 Starting Design | `wireframes-aap/04-starting-design.png` |
| 4b Starting Design, earlier results imported | `wireframes-aap/04-starting-design--earlier.png` |
| 5 Results | `wireframes-aap/05-results.png` |
| 6 Model & Next Runs | `wireframes-aap/06-model-next-runs.png` |
| 7 Narrow & Finish | `wireframes-aap/07-narrow-finish.png` |

Tables and charts do not appear on the saved Product Details page. They use the app's Bootstrap 5.3.7 styles until a page that shows them (e.g. Experiment Summary) is shared.

The builder also renders four column versions for the click-through: `03-safe-limits--phenyl-hexyl`, `03-safe-limits--polar-embedded`, `06-model-next-runs--c18` and `06-model-next-runs--polar-embedded`.

**Prototypes**

| Prototype | What it is | Built by |
|---|---|---|
| `wireframes-aap/wireframes.html` | One offline file. **Click-through** tab: real HTML controls placed over the screen images (fields take typing, every dropdown opens, every button acts, steps unlock in order, column pickers swap the map, values are remembered between screens). **All screens** tab: the gallery | `tools/build_aap_screens.py` → `tools/build_viewer.py` |
| Figma file [Bayesian Method Optimization – Wireframes](https://www.figma.com/design/fKh2T2FWIY6QgSEhPxRQql) | Editable layers matching the images (about 1 % pixel difference). Present mode: slide transitions, sliding sidebar pill, toasts, dialogs, a training overlay, typing fields, a fake upload, dropdowns, column pickers, sequential steps | `tools/figma/build_figma.py` (screens) + `tools/figma/interact_*.js` (interactions) |

**Figma calls:** the account is on the Starter plan with a View seat, which allows 20 reads a month. The running tally is kept in memory, so batch Figma changes.

### 2.3 Who does what on each screen

| Screen | Scientist does | Tool does |
|---|---|---|
| 1 Product Details | Picks product, stage, test, instrument; types the goal | Saves the project context; the goal feeds step 2 |
| 2 Inputs & Outputs | Adds 3–4 inputs, each continuous or categorical; adds outputs as Maximize, Minimize or Must-pass with limits | Checks every input has a range or an option list |
| 3 Safe Limits | Adds blocked combinations | Draws the search area and blocked zones; any blocked combination switches step 4 to FFF |
| 4 Starting Design | Checks the run list; can start from earlier runs | Picks LHS or FFF by the rule and shows why; makes the number of starting runs the user picks (1–5); sends the list to Empower |
| 5 Results | Runs the experiments in Empower and uploads the results | Matches results to runs, marks pass/fail, keeps failed runs, shows the best so far |
| 6 Model & Next Runs | Reviews the map and which inputs matter; picks runs per round and a focus (Balanced / Best only / Explore); can edit or skip runs | Fits a Gaussian process to all runs, checks the model (leave-one-out), suggests the next runs with predictions and a reason, checks the stop rule |
| 7 Narrow & Finish | Decides to stop, runs confirmation replicates, hands off | Shows the best method, narrowed ranges, best result by run, confirmation results, report |

### 2.4 Screens 6 and 7 in simple words

**6 · Model & Next Runs: "what do we know so far, and which runs are worth doing?"**
After the starting runs, the tool draws a best-guess map of the result for every setting not yet tried. Think of a weather map drawn from a few weather stations: accurate near a station, a guess in between.

| On the screen | Meaning |
|---|---|
| Predicted resolution map | Darker = higher predicted resolution; one map per column choice |
| Which inputs matter | Long bar = changing this input changes the result a lot |
| Model check | Each run is hidden and predicted from the others; close agreement means the model can be trusted to suggest runs |
| Suggested next runs | Each with predicted resolution ± how unsure, and why: *best guess* (likely good) or *explore* (the model knows little there) |
| Focus | Best only = near the good runs · Explore = where the model knows least · Balanced = a mix (default) |

**7 · Narrow & Finish: "are we done, and what do we walk away with?"**

| On the screen | Meaning |
|---|---|
| Best result by run | When the best-so-far stops rising, extra runs are not helping |
| Stop rule | No real gain in the last 3 runs, or the budget is used |
| Narrowed range | The smaller part of each input range where the good results are (journey step 6, "minimizing the region of experimentation") |
| Confirmation runs | Replicates of the best setting, checked against the limits |
| Hand off | Report, and optionally a MODR / robustness study (D3) |

### 2.5 Scientist input vs model (rules that still apply)

- The scientist always decides: any suggestion can be edited, and the final setting is their choice.
- Lab results are the only data that change the model. Failed runs are kept and marked with a reason; co-elution counts as resolution 0.
- The model works best with consistent conditions (same sample, column and fixed settings), correct peak identification, and honest results including failures.

## 3. How it works (student guide)

### 3.1 The problem
An HPLC method has a few settings (**inputs**), such as pH, % organic, temperature and the column. Somewhere among their combinations is the setting that separates every peak best. Each run costs time and sample, so we want it in as few runs as possible.

| Kind of input | Meaning | Examples |
|---|---|---|
| Continuous | A number on a scale | pH 2.5–7.5, organic 30–70 %, temperature 25–45 °C |
| Categorical | A choice from a list | Column A / B / C / D, organic solvent, buffer type |

### 3.2 Two stages
1. **Look around (the DOE):** a few starting runs spread across the ranges give a first picture.
2. **Learn and aim (Bayesian optimization):** a Gaussian process draws a map of the expected result and how unsure it is everywhere; Expected Improvement picks the run most likely to beat the best so far. You run it, add the result, the map is redrawn, and you repeat until the method is good enough [1].

### 3.3 LHS example (all inputs continuous, nothing blocked)
3 inputs, 4 runs. Cut each range into 4 slices and take each middle (pH 2.5–7.5 → 3.1, 4.4, 5.6, 6.9; organic 30–70 % → 35, 45, 55, 65; temperature 25–45 °C → 27.5, 32.5, 37.5, 42.5). Shuffle each list and pair them, so every slice of every input is used once [2].

| Run | pH | Organic % | Temp °C |
|---|---|---|---|
| 1 | 3.1 | 55 | 42.5 |
| 2 | 4.4 | 35 | 32.5 |
| 3 | 5.6 | 65 | 27.5 |
| 4 | 6.9 | 45 | 37.5 |

**Which LHS: centred maximin.** Maximin picks the LHS whose two closest runs are farthest apart [3]. Centred puts each run in the middle of its slice, so the outermost runs sit half a slice inside each bound (12.5 % of the range with 4 runs) and none lands on a corner. Corners add little because Bayesian optimization already explores them early [5]. It is available as the "centermaximin" criterion in pyDOE3.

### 3.4 FFF example (a categorical input, or blocked combinations)
LHS cannot slice "column A / B / C / D", and it can put runs inside blocked zones. FFF scatters thousands of random points over the allowed region, groups them into one cluster per run and uses each cluster centre as a run, sharing the column options across the runs [6, 7]. Example, 2 continuous inputs + 4 columns, 4 runs: (3.7, 40 %, A), (6.3, 41 %, B), (3.8, 60 %, C), (6.2, 59 %, D). To see every column in the start, use at least as many starting runs as columns.

### 3.5 How many starting runs
- Keep the start small; every starting run is a run the model cannot choose [4, 5, 9].
- About 1–3 runs per input: Dixon used 7 LHS runs for 3 inputs [10]; Taylor used 16 LHS runs for 5 inputs [11]; Ax uses 2 per input, at least 5 [12].
- No more than about a quarter of the budget: Ax caps the start at 1/5 of total runs, SMAC3 at 25 % [12, 13].
- Too few and too many both cost extra runs overall; the best number depends on the problem [5].

### 3.6 Why not factorial, central composite or Box–Behnken
They are built to fit a quadratic model, need 8–15 runs for three continuous inputs before the optimizer starts, and put most runs on corners and faces [14]. LHS and FFF work with any number of runs [2, 6].

Sources for section 3: [1] Jones, Schonlau & Welch 1998 · [2] McKay, Beckman & Conover 1979 · [3] Morris & Mitchell 1995 · [4] Bossek, Doerr & Kerschke 2020 · [5] Cheon et al. 2026 · [6] Lekivetz & Jones 2015 · [7] Lekivetz & Morgan 2019 · [9] Le Riche & Picheny 2021 · [10] Dixon et al. 2024 · [11] Taylor et al. 2023 · [12] Ax source code · [13] SMAC3 source code · [14] NIST/SEMATECH e-Handbook 5.3. Full references are in the deck (`decks/2026-11-01_Choosing_First_Runs/deck.md`, slide 14).

## 4. Published results to remember

| Study | Starting runs | Runs to the result | Result | Extra knowledge |
|---|---|---|---|---|
| Dixon et al. 2024, HPLC, 7 compounds, 3 continuous inputs | 7 LHS | 12, 19 and 9 (average 13) incl. starting runs | All peaks, Rs ≥ 2, last peak ≤ 6 min | None |
| Dixon et al. 2024, 11 compounds | 7 LHS | Average 29; one repeat needed 68 | Rs ≥ 2 not reachable; criteria relaxed to Rs ≥ 1.5 | None |
| Taylor et al. 2023, flow reactor (2 categorical + 3 continuous) | 16 LHS | 23 from scratch (74.6 % yield) | — | None |
| Taylor et al. 2023, new substrate, same reaction class | None | 5 (98 % yield) | — | Data from 2 earlier campaigns |
| Bos et al. 2022, AutoLC | 3 scouting gradients | 4–10 iterations incl. scouting | Optimum of resolution + time | Retention model + peak tracking |
| Ramos et al. 2023, BO-ICL | — | 6 experiments | CO yield > 20 %, near the thermodynamic maximum | Pretrained language model |

Lesson: LHS starts are standard; the fastest results all reused knowledge, so IPDO historical campaigns are worth collecting.

## 5. Open items

Status: **Open** · **Partly answered** · **Answered** · **Decided** · **Parked** (scientific detail, out of scope while the journey is defined).

### 5.1 Scope and data (needs IPDO / project lead)

| ID | Question | Current answer | Status |
|---|---|---|---|
| S1 | Actual deliverable? | Frontend screen designs in the exact AAP look; no backend for now | Partly answered |
| S2 | What real data will exist (past records, chromatograms, Empower exports)? | None yet | Open |
| S3 | Access to past method development records (e.g. the MDR repository)? | Not yet requested | Open |
| S4 | Who reviews the designs, and what comes next? | Unknown | Open |
| S5 | Tech stack and where the engine would run | AAP is React + Bootstrap 5.3.7 + rsuite + PrimeReact (from the saved page); engine location parked | Open |
| S6 | Empower link: file export/import or direct? | Empower runs the experiments; screens show Download Excel / Send to Empower and upload of the export | Partly answered |
| S7 | Does IPDO use JMP / JMP Pro (FFF, Bayesian Optimization)? | Unknown; the "FFF" vocabulary suggests JMP | Open |
| S8 | Which Bayesian library (BoTorch/Ax, BayBE, JMP Pro)? | Recommend BayBE or BoTorch/Ax unless JMP Pro is standard | Open |

### 5.2 Method and lab (normally IPDO scientists)

| ID | Question | Current answer | Status |
|---|---|---|---|
| Q1 / Q16 | MODR safety level: probability (90 % / 95 %), Cpk, tolerance interval? | Probability-based if MODR stays (D3) | Open |
| Q2 | Corner verification runs for the MODR? | Yes, if MODR stays | Open |
| Q3 | Which sample is injected during development? | One fixed spiked / stressed mixture | Open |
| Q4 | How are peaks identified when conditions change? | The critical pair must be identified in each run to measure its Rs | Open |
| Q5 | Typical inputs and ranges? | AAP deck: pH, column temperature, gradient time (pH 3.0–4.5, 25–45 °C, 10–30 min); column as a categorical input is now supported | Answered |
| Q6 / Q10 / Q28 / D9 | Starting runs and budget | User picks 1–5 starting runs (default 5); ~10–15 runs total for 3 inputs (AAP deck); runs per round chosen on screen 6 | Answered |
| Q7 / Q22 | Screening inside the module? | No; the scientist picks 3–4 inputs directly | Answered |
| Q8 | Unknown / new peaks | Scientist marks a peak "unknown / new" | Open |
| Q9 | Column or mobile-phase batch changes mid-project | Recorded and flagged | Open |
| Q11 | Centre-point repeat each round as a drift check? | AAP deck stresses randomised order; per-round repeat not mentioned | Open |
| Q12 | Baseline for "runs used vs typical approach" | AAP deck illustration: OFAT 15+, BBD 15, BO ~12 | Open |
| Q13 / D8 | Goals and must-pass limits | Goals: critical-pair Rs ↑, run time ↓; must-pass: tailing ≤ 2.0, pressure limit (plus min Rs, plates, first-peak retention, S/N as options) | Answered (D8 list open) |
| Q14 | What counts as a replicate | 1–2 centre repeats; preparation detail parked | Decided |
| Q15 / Q21 | Robustness and MODR after the optimum: DoE + ANOVA, GP map, or both? | AAP deck says both | Open |
| Q17 | Source of the test-methods reference | AAP New App Developments deck material (Appendix C) | Answered |
| Q18 | "Identification of edge of failures" | Known limits up front plus blocked combinations (screen 3) | Decided |
| Q19 | "FFF design?" | JMP's Fast Flexible Filling; now used for categorical inputs and blocked combinations | Answered |
| Q20 | "Minimizing the region of experimentation" | The narrowed ranges on screen 7 | Partly answered |
| Q23 / Q24 | Rounding of suggested values; run order | — | Parked |
| Q25 | Recording failed runs | Keep, mark failed with a reason; co-elution = Rs 0 | Open |
| Q26 | Empower-computed values or raw peak data; fixed critical pair? | Empower values via Excel/CSV; scientist confirms the critical pair per run | Open |
| Q27 | Start from earlier runs and top up | In scope; top-up follows the LHS / FFF rule | Decided |

### 5.3 Design choices

| ID | Question | Answer | Status |
|---|---|---|---|
| D1 | What does the model predict? | AAP deck: separate GP models for resolution, run time and tailing on measured values | Answered |
| D2 | One combined score or trade-off view? | AAP deck favours a Pareto front with constrained Expected Improvement | Partly answered |
| D3 | Main output | **The best run** (16 Nov): the tool maximises, minimises or reaches a target value for an output. It is not a hand-off to MODR. Screen 7 still shows narrowed ranges and a "Hand off to MODR" button; these are to be edited later | Answered (screen 7 edit pending) |
| D4 | Uncertainty calibration and prediction-interval pass/fail | Yes, standard checks (Appendix C) | Open |
| D5 | Classical statistics next to Bayesian results? | Yes, for effects, robustness and MODR (AAP deck) | Answered |
| D7 | Starting designs | Rule by input type and blocked combinations (section 1) | Decided (1 Nov) |
| D10 | Vocabulary | Plain first: inputs, outputs, input ranges, goals / must-pass limits, run, starting runs | Decided |
| D11 | Where the ATP sits | ATP first; this module is ICH Q14 / USP <1220> Stage 1 procedure design; result handed to Stage 2 | Answered |

### 5.4 Internal only (do not show in decks)

The senior's existing tool (2 continuous + 1 drop-down, accurate best result within 8 runs) is the benchmark to beat (cannot be shared; minor direction for now; section 9.5); decks must not present "8 runs with 3 inputs" as a target. Open questions about it: C1 which factors and options; C2 how "best" is judged; C3 split of starting vs model runs; C4 software and drop-down encoding; C5 how it was tested; C6 anonymised run logs.

## 6. User journey as shared (source, verbatim)

**Version 1 (21 Oct 2026), the curated journey:**

| Step | Journey step | Notes / questions alongside |
| --- | --- | --- |
| step 1 | identification of factors | |
| step 2 | identification of edge of failures | |
| step 3 | running some designs factorial and ofat and so on | use lhs as a design before actually getting into bayesian · FFF design? |
| step 4 | execution of experiments and results shown | can I embed other designs before going to gaussian |
| step 5 | fit a model with factor and responses | is bayesian categorical and continuous |
| step 6 | minimizzing the region of experimentation | |

**Version 2 (21 Oct 2026, later):**

> identification of factors ; identification of edge of failures; design of expt-lhs-latin hypercube design actually. sampling use as a design before Bayesian -figure out why lhs and alternatives ; min runes before nayesian ; how may responses to inc can you inc 5 or 6; execution of design in the labs; ome back with the results; fit a model with all data - factors and responses; bayseian optimization-prediction occurs here; nomenclature of Bayesian -single ;;; can i use any design type for initial data type or lhs; cont and categorical is Bayesian valid for both types?; multi objective - how many responses with diff objective(max and min)
>
> Bayesian optimization-space filling design Bayesian software

How the journey maps to the card: steps 1 → screens 1–2; step 2 → screen 3; step 3 → screen 4 (LHS, or FFF for categorical inputs / blocked combinations; earlier runs can be embedded); step 4 → screen 5; step 5 → screen 6 (Bayesian works with continuous and categorical inputs); step 6 → screen 7.

## 7. AAP UI reference

Source: `reference/aap-ui/product_details.original.html`, the user's SingleFile save of `/aap/add_details/product_details` (16 Oct 2026), kept exactly as saved. Every screen copies its `<head>` (styles, embedded Open Sans 400 and 700, favicon), top bar and footer unchanged.

| Region | Spec |
|---|---|
| Top bar | Fixed `navbar bg-purple`, gradient `linear-gradient(90deg, #4c48f7 -68.99%, #3200d8 152.74%)`; white Dr. Reddy's logo, 3px white divider, module title (Open Sans 600, 1.4rem); right: Projects, Home, Help ▾, initials chip (`#dfd9ff` / `#6900ef`), Logout, each with its icon |
| Sidebar | `col-lg-2` fixed, `bg-drl-color-6` gradient `linear-gradient(177deg, #2d2a91 -0.51%, #4c48f7 240.59%)`; one pill per step (`rounded-5`, 12px, weight 600); current step = white pill, dark text; no numbers or icons |
| Main area | `col-lg-10 offset-lg-2 p-4 pb-5`, background `rgb(225, 227, 255)` |
| Cards | White `card border-0 rounded-4 p-3 my-3`; title `sub-header-text` with an (i) icon; body `row collapse show` |
| Fields | Grid `col-xl-3 col-lg-4 col-md-4 col-sm-6`. Dropdown label: `lable-class` (0.9rem, 500, muted) with red `*`. Text-input label: 12px, 600, muted. Dropdowns `dropdown-box form-select` ("Select..."); inputs `form-control fs-13`; focus ring `#bfbef5` |
| Required note | Red italic 12px "Fields marked with an asterisk (*) are mandatory." |
| Buttons | `click-btn btn-style5`: pill, 35px, min width 150px, gradient `135deg #6900ef → #4c48f7`; Back left, Proceed right (disabled at 0.5 opacity until required fields are filled) |
| Footer | Fixed, light, 12px: support contact left, "Powered by DPEx" right |
| Tokens | `#6900ef`, `#3a0085`, success `rgba(48,171,48,1)` on `rgba(224,249,226,.5)`, error `rgba(235,71,71,1)` on `rgba(249,224,224,.5)`, warning `#ffb800`, accent text `#4c48f7`, page `#faf5f5` |

Live Active Experimentation flow (observed 14–16 Oct): AAP → Analytical Method Development → Intelligent Analytical Experimentation → Active Experimentation → pop-up "Select Chromatography Method" (Isocratic / Gradient) → wizard. Product Details fields: Vertical (dropdown), Product (~1000+ options), Stage (Screening / Optimization / Method Verification / Method Validation), Market, Test Name (Assay / Related Substances / Dissolution), Instrumentation (HPLC, UPLC, UV, GC, MS, FTIR, NMR, Titration, Others), Strength, Goal. Cpp & Cpa: continuous factors (name, lower, upper, units), categorical factors (name, comma-separated values), Excel export/upload; responses (CPA from a dropdown of HPLC attributes such as critical pair resolution, tailing factor, run time, back pressure; Goal, lower, upper, units). Interactions: model terms with estimability Necessary / If Possible. No. of Experiments: Minimum (3) / Default (5) / User specific. Experiment Summary: generated run table with a column per response, Excel download/upload.

Still needed from AAP to match every component exactly: Cpp & Cpa, Interactions, No. of Experiments, Experiment Summary, Rank Order & Synthetic Data, Knowledge Space, MODR, and the Isocratic / Gradient pop-up.

## 8. Papers and data in `papers/`

| File | Study | Why it matters |
|---|---|---|
| `Taylor2023_MultiTask_BO_ACSCentSci.pdf` | Taylor et al., ACS Cent. Sci. 9, 957–968 (2023) | 23 runs from scratch vs 5 runs reusing 2 earlier campaigns (different substrates, same reaction class) |
| `Ramos2023_BO-ICL_Catalysis_arXiv.pdf` | Ramos et al., arXiv 2304.05341 (2023) | CO yield > 20 % within 6 experiments using a pretrained language model |
| `Bos2022_AutoLC_AnalChem_fulltext.xml` | Bos et al., Anal. Chem. 94, 16060–16068 (2022); PDF at doi.org/10.1021/acs.analchem.2c03160 | 3 scouting gradients; optimum within 4–10 iterations; more than 3 scouting gradients not necessary |
| `dixon2024_optimisation1_runs.csv` | Dixon et al., Digital Discovery 3, 1591–1601 (2024), optimisation 1 | 40-run table decoded from the authors' data: 7 LHS starting runs, first passing run 12 |
| `BO_PHARMA_EVIDENCE.md` | Web research, 18 Nov 2026: 17 sources (R1–R17), pharma first (Pfizer, BMS, Merck KGaA, AstraZeneca, Astex, Liège QbD) | Lessons mapped to the lo-fi changes. No published human-in-the-loop HPLC BO with a column input, so no run-count promises |

## 9. Research: past runs vs a brand-new experiment, and runs before the optimizer

Added 1 Nov 2026. Research questions for us to work through; nothing here is built yet. Published claims carry their source; anything marked "our proposal" is a design idea to confirm.

### 9.1 Two starting situations

| | A · Brand-new experiment (no data) | B · Earlier runs already exist |
|---|---|---|
| What the model knows at the start | Nothing, so it needs a first picture | Something, depending on how relevant the old runs are |
| Starting runs | A space-filling start by the rule: LHS (all continuous, nothing blocked) or FFF (categorical input or blocked combinations); 1–5 runs, picked by the user | Fewer, sometimes none. Taylor et al. use an LHS start "only … when there is no previous experimental information" [T] |
| Risk | An unlucky start; one Dixon repeat needed 68 runs [D] | Old runs that don't match the new task can mislead or simply not help (below) |
| First suggestions | Rough until a few rounds are in | Better from round 1 if the old runs are relevant |

### 9.2 What kind of earlier runs, and what each means

| Kind of earlier runs | Example | How to use them | Evidence |
|---|---|---|---|
| Same method, same fixed conditions | Scouting runs on the same column, sample and settings, inside the new ranges | Add them directly as training data, then top up with new runs only where the space is empty | JMP Pro Bayesian Optimization fits its model to "historical data or an initial set of experimental runs" [J1]; JMP Augment Design adds space-filling runs to an existing design and accommodates disallowed combinations [J2] |
| Same method, but runs bunched together | OFAT along one line, or factorial corners only | Keep them, but top up to fill the gaps; bunched runs leave the model blind elsewhere | Space-filling augmentation is designed for exactly this [J2] |
| Related but different task | Another product, a different column batch or sample, an earlier project | Transfer learning or multi-task BO: "borrow strength from the past tasks … to accelerate the current optimization" [B]. Taylor: 23 runs from scratch vs 5 runs reusing two earlier campaigns of the same reaction class [T] | The gain depends on similarity: with a divergent earlier task, multi-task predictions are no better than single-task, and in one case MTBO "appears to perform poorly" [T] |
| Unrelated or unreliable | Different instrument type, different response definitions, unknown conditions | Do not feed to the model; keep for reference only | Our proposal |

**Compatibility check before using earlier runs (our proposal):** same instrument type and column (or the column is an input); same sample and fixed conditions; same output definitions (e.g. the same resolution formula); settings inside the new input ranges; failed runs kept and flagged; units checked. Runs that fail the check are shown but not used.

### 9.3 How this changes the screens (our proposal, for the next design round)

1. **Product Details or Inputs & Outputs** asks early: "Do you have earlier runs for this method?" → *New experiment* or *Use earlier runs*.
2. **Starting Design** branches:
   - *New experiment:* as now (LHS or FFF by the rule, 1–5 runs picked by the user).
   - *Use earlier runs:* import → compatibility table (used / not used, with a reason) → coverage map (old runs vs gaps) → number of top-up runs = target starting runs − usable old runs (possibly 0) → top-up placed by the same rule, only in the gaps.
3. **Later option:** "Use a related project" (transfer learning), only after the risk of negative transfer is understood [T, B].

### 9.4 How many runs before the Bayesian optimizer takes over

| Source | Starting runs | Note |
|---|---|---|
| Ax (Meta) | 2 × inputs, at least 5, at most 1/5 of total runs | Software default [A] |
| SMAC3 | 10 per input, at most 25 % of total runs | Software default [S] |
| scikit-optimize, Optuna | 10 | Software defaults [K, O] |
| Loeppky et al. 2009 | 10 per input | For an accurate map of the whole space, not for finding the best quickly [L] |
| Cheon et al. 2026 | Best ≈ 3 on a 4-input test; 16 on a 3-input example | Total runs U-shaped in starting runs; the best number is problem-dependent [C] |
| Bossek et al. 2020; Le Riche & Picheny 2021 | Small starting designs preferable | Benchmarks [Bo, R] |
| Dixon et al. 2024 (HPLC) | 7 LHS for 3 continuous inputs | Real lab [D] |
| Taylor et al. 2023 | 16 LHS for 5 inputs from scratch; 0 with earlier data | Real lab [T] |
| Bos et al. 2022; Kensert et al. 2021 | 3 scouting runs | Retention models [Bs, Ke] |
| JMP Pro Bayesian Optimization | Can start from very few rows | Vendor material: "Small starting data (8 factors, 2 starting runs!)" [J3] |

Questions still to research:
1. **Minimum start for 2 continuous + 1 categorical input.** Should every column option appear at least once before the model starts? That means 3–4 runs for 3–4 columns.
2. **Tension at small budgets.** With 8 runs in total, the software caps (1/5 to 1/4 of the budget) allow only about 2 starting runs. "One run per column" needs 3–4, and Ax's minimum is 5. How should the 8 runs be split?
3. **With earlier data:** how many new starting runs are still worth adding, and when is the answer zero?
4. **With related-project data:** how to detect a dissimilar earlier task before it misleads the model?

### 9.5 The target to beat (internal goal, not started)

The senior's existing tool reaches an accurate best result **within 8 runs for 2 continuous + 1 categorical input**. This is the benchmark the Bayesian card should beat, recorded as a goal only; no work has started. The tool itself cannot be shared, so it is a **minor direction to think about for now**, not a priority. Open questions are C1–C6 in section 5.4. Keep it internal: decks must not present "8 runs with 3 inputs" as a target.

Sources for section 9:
- [A] Ax source code, `calculate_num_initialization_trials`
- [B] Bai, Li, Shen, Zhang, Zhang, Cui. Transfer Learning for Bayesian Optimization: A Survey. arXiv 2302.05927 (2023)
- [Bo] Bossek, Doerr & Kerschke, GECCO 2020
- [Bs] Bos et al., Anal. Chem. 94, 16060–16068 (2022)
- [C] Cheon et al., arXiv 2607.04356 (2026)
- [D] Dixon et al., Digital Discovery 3, 1591–1601 (2024)
- [J1] JMP 19 help, Bayesian Optimization (JMP Pro)
- [J2] JMP help, Augment Designs / Space Filling Augmentation
- [J3] JMP Community, "High Impact JMP Pro 19 Capabilities" slides (vendor material)
- [K] scikit-optimize documentation, `gp_minimize`
- [Ke] Kensert et al., J. Chromatogr. A 1638, 461900 (2021)
- [L] Loeppky, Sacks & Welch, Technometrics 51, 366–376 (2009)
- [O] Optuna documentation, `TPESampler`
- [R] Le Riche & Picheny, Struct. Multidiscip. Optim. (2021)
- [S] SMAC3 source code, `get_initial_design`
- [T] Taylor et al., ACS Cent. Sci. 9, 957–968 (2023)

## 10. Superseded decisions (history)

| Date | Earlier decision | Replaced by |
|---|---|---|
| 19 Oct | 9-step workflow (Method Context … Report) with MODR as the main output | 7-step AAP card (section 2); D3 reopened |
| 19 Oct | Starting runs ≈ 2 × inputs + 1 (9 for 4 inputs) | 5 for 3 inputs, 7 for 4 |
| 5 Nov | Starting runs 5 for 3 inputs, 7 for 4 | User picks 1–5 (dropdown on screen 4) |
| 19 Oct | Example tailing limit ≤ 1.5 | Tailing ≤ 2.0 (AAP deck, FDA reviewer guidance) |
| 22 Oct | D6: categorical inputs "not now" | Categorical inputs supported; they switch the start to FFF |
| 22 Oct | D7: four starting designs chosen by 3 yes/no questions (LHS default, FFF for blocked combinations, half-fraction + centre, import + top-up) | Rule by input type and blocked combinations; import + top-up kept |
| 22–29 Oct | Low-fidelity wireframes, clickable prototype, simulation studies | Removed; replaced by exact AAP screen images |

---

# Appendices

Appendices A–C are the source material shared by the user, kept word for word. Our deck lives in its own folder: `decks/2026-11-01_Choosing_First_Runs/` (deck.md + deck.html, saved).

---

## Appendix A · AAP deck "Optimizing HPLC Methods" (shared 21 Oct 2026, verbatim)

# Optimizing HPLC Methods – Foundations and Experimental Design Strategies

Source: AAP New App Developments_Optimization methods.pptm (22 slides). Shared 21 Oct 2026; the project "is going to somewhat proceed on this logic". Kept as shared.

---

## Slide 1 – Title

Advanced Analytical Program · Bayesian Method Optimization

**Optimizing HPLC Methods**
Foundations and Experimental Design Strategies and Test Methods

[Image: 3D optimization surface with arrows across Parameter 1 and Parameter 2]

**Speaker notes:**
Opening: Today I will walk through the foundations behind the Bayesian Method Optimization module in AAP. First, the problem we are solving and how HPLC separates a mixture. Then what we optimize for, which parameters we tune, and how the goal is written down as the Analytical Target Profile. Then the experimental design strategies used to find the best method, from OFAT to full and fractional factorial designs. All numbers in the worked examples are illustrative.

---

## Slide 2 – Agenda

From the problem, to what we optimize, to how we choose experiments

1. **Problem Statement and Objective** – What we are solving and where we want to get
2. **HPLC – Principle of Separation** – How a mixture is separated into peaks
3. **Elution Modes and Design Concepts** – Isocratic vs gradient; factors, levels, responses
4. **Optimization Targets** – The responses that define a "best" method
5. **Selected Method Parameters** – Why pH, temperature and gradient time
6. **Analytical Target Profile (ATP)** – Defining the goal before the experiments
7. **Experimental Design Strategies** – Three families of approaches
8. **One-Factor-at-a-Time (OFAT)** – Approach, worked example and limitations
9. **Full Factorial Design** – Every combination; effects and interactions
10. **Fractional Factorial Design** – Screening many factors in fewer runs
11. **Retention Modelling** – Principle, workflow and peak crossovers
12. **Bayesian Optimization** – Principle, workflow and rationale
13. **Comparative Assessment** – All strategies side by side

**Speaker notes:**
Thirteen short sections. The first six build the foundation: the problem, how HPLC works, the key concepts, what we optimize for, which parameters we tune and why, and how the goal is written down as the ATP. The last seven introduce the experimental design strategies and walk through OFAT, full factorial and fractional factorial designs retention modelling and Bayesian optimization in detail, and close with a side-by-side comparison.

---

## Slide 3 – Problem Statement and Objective

[Image: Scientist loading vials into an HPLC system with a chromatogram on screen]

**THE PROBLEM**
Finding the right HPLC method takes many trial-and-error runs, and the drug and its impurities can still come out as overlapping peaks.
*Peaks overlap: impurities cannot be measured*

**OUR GOAL**
Reach a method that cleanly separates every peak in a short run, using as few experiments as possible.
*Peaks fully separated, in a shorter run*

**In AAP:** the Bayesian Method Optimization module learns from every run and proposes the next one

[Chart 1: Illustrative chromatogram with overlapping peaks, time 0–17 min]
[Chart 2: Illustrative chromatogram with fully separated peaks, time 0–20 min]

**Speaker notes:**
Problem: in HPLC method development we adjust settings such as pH, column temperature and gradient time to separate the drug from its impurities. Each experiment is one injection that costs instrument time, solvent and analyst time. Today this is largely trial and error or one setting at a time, so it takes many runs, and we can still end up with overlapping peaks, where impurities cannot be measured accurately.
Goal: reach a method that cleanly separates every peak in a short run, using as few experiments as possible. The Bayesian Method Optimization module in AAP is built for this: it learns from every run and proposes the next most informative one. It builds on classical DoE and ANOVA rather than replacing them.
[Sources] Visual on this slide was generated with Microsoft Copilot. Chromatograms are illustrative.

---

## Slide 4 – HPLC - Principle of Separation

A mixture is pushed through a packed column; each compound travels at its own speed and exits as a separate peak

**System flow:** Solvent A (water + buffer) / Solvent B (organic solvent) → Pump & mixer → Injector → Column (C18) → Detector → Chromatogram

1. **Inject the mixture** – The sample (the drug plus small amounts of impurities and degradants) is injected into the flowing liquid, the mobile phase.
2. **Carry it through the column** – The pump pushes the mobile phase through a steel column packed with tiny oily (C18-coated) particles.
3. **Separate by stickiness** – Each compound sticks to the particles to a different degree. Compounds that stick more travel slower and exit later.
4. **Detect and record** – The detector draws a peak as each compound exits. The time it exits is its retention time; the plot is the chromatogram.

If two compounds stick to almost the same degree, their peaks overlap and neither can be measured accurately. Method development is about preventing that, without making the run too long.

[Image: HPLC column diagram – inlet frit, outlet frit, column packing, stainless steel tube (0.25 in. o.d.), nut, ferrule, endfitting]
[Chart: Illustrative chromatogram, time 0–20 min]

**Speaker notes:**
The sample is a mixture: the drug (API) plus small amounts of impurities and degradation products. HPLC pulls them apart so each can be measured on its own.
The sample is injected into a column, a steel tube packed with tiny particles coated with oily C18 chains. The mobile phase is pumped through: Solvent A is water with a buffer (holds the pH steady); Solvent B is an organic solvent, usually acetonitrile or methanol.
Each compound is pulled two ways: it sticks to the particles and dissolves in the flowing liquid. Compounds that stick more travel slower and come out later. The detector draws a peak each time a compound comes out; that time is its retention time, and the plot is the chromatogram.
If two compounds stick to almost the same degree, their peaks overlap. Method development is about stopping peaks from overlapping without making the run too long.

---

## Slide 5 – Elution Modes and Experimental Design Concepts

How the mobile phase is run, and the vocabulary used to plan and read experiments

### 1. Mobile phase elution modes

- **Isocratic** – fixed mix, e.g. 70% A / 30% B
- **Gradient** – organic rises, e.g. 5% → 95% B

**Why use a gradient**
- At the start, low organic holds back weakly sticking compounds so they separate from each other.
- As organic rises, it washes off strongly sticking compounds that would otherwise stay on the column for an hour.

**Gradient time (tG): the key trade-off**
tG is how long the organic ramp takes. A long tG spreads peaks apart (higher resolution) but lengthens the run; a short tG is faster but crowds peaks together.

[Chart: Isocratic – %B constant at 30 from 0 to 20 min]
[Chart: Gradient – %B rises linearly from 5 to 95 over 0 to 20 min (4.5% per min)]

### 2. Core experimental design concepts

| Concept | Meaning | In our study |
|---|---|---|
| Factor | A setting we control and change | pH, column temperature, gradient time |
| Level | A specific value chosen for a factor | pH 3.0 (low) and pH 4.0 (high) |
| Response | A result we measure after each run | Resolution, run time, tailing |
| Interaction | When one factor's effect depends on another | pH helps more at higher temperature |

**Key point:** the aim is the shortest gradient that still meets the resolution target

**Speaker notes:**
Isocratic: a fixed mix for the whole run, e.g. 70% A / 30% B. Gradient: the share of organic increases over the run, e.g. 5% B to 95% B.
Why a gradient: at the start, low organic holds back weakly sticking compounds so they separate; as organic rises it washes off strongly sticking compounds that would otherwise stay on the column for an hour.
Gradient time (tG) is how long the ramp takes. Long tG: peaks spread apart, higher resolution, longer run. Short tG: faster, but peaks crowd together. We look for the shortest gradient that still meets the resolution target.
Vocabulary: factor = a setting we control; level = a value of that factor; response = the result we measure; interaction = when one setting's effect depends on another, e.g. pH matters more at high temperature because pKa values shift with temperature.

---

## Slide 6 – Selected Method Parameters – Rationale

Why pH, column temperature and gradient time were chosen as the factors to optimize

### 1. pH
*Strongest lever on selectivity*
- Most drugs and impurities are weak acids or bases; pH decides whether each is charged (elutes early) or neutral (elutes later)
- The API and impurity switch at different pKa values, so pH moves them by different amounts and can open up an overlapping pair
- Precisely set and held by the buffer in solvent A

### 2. Column temperature
*Fine-tunes separation and is linked to pH*
- Shifts retention slightly differently for each compound, refining the gap between close peaks
- pKa values change with temperature, so it interacts with pH and must be studied alongside it
- Adjustable within column limits without changing hardware or chemistry

### 3. Gradient time (tG)
*Controls the separation vs speed trade-off*
- Directly drives two of our three responses: resolution and run time
- Longer tG spreads peaks apart; shorter tG gives a faster run
- A continuous setting that is simple to change in the method

**Together:** pH and temperature control selectivity; gradient time controls the speed–separation balance. Other parameters (flow, initial %B, buffer strength) can be screened later.

**Speaker notes:**
pH: most drugs and impurities are weak acids or bases. Depending on pH each is charged (prefers water, elutes early) or neutral (sticks, elutes later). The switch happens around each molecule's pKa. The API and impurity usually have different pKa values, so changing pH shifts them by different amounts, which can turn an overlapping pair into a clean separation.
Temperature: shifts retention slightly differently for each compound, fine-tuning separation. Because pKa shifts with temperature, it interacts with pH, so the two are studied together.
Gradient time: directly controls resolution vs run time, two of our three responses.

---

## Slide 7 – Optimization Targets – Critical Method Responses

"Best" only has meaning once we decide what to measure; these three responses define it

| Response | What it measures | How it is assessed | Target | Why it matters |
|---|---|---|---|---|
| Resolution (Rs) of the critical pair | How cleanly the two hardest-to-separate peaks are pulled apart | Rs = 2 (t₂ − t₁) / (w₁ + w₂): peaks far apart and narrow | ≥ 2.0 (1.5 = baseline separation) | Overlapping peaks mean impurities cannot be measured accurately |
| Run time | How long one injection takes | Time until the last peak has eluted | As short as possible | More samples per day, less solvent and instrument time |
| Tailing factor | Whether a peak is symmetrical or smeared at the back | Peak symmetry from the chromatogram; 1.0 is ideal | ≤ 2.0 | Poor peak shape reduces accuracy and can hide nearby impurities |

**The critical pair**
A method may give 10 peaks; one pair is always the hardest to separate. The method is only as good as that pair. In our example: API vs Impurity A.

**Resolution vs run time**
The two pull against each other: more separation usually needs a longer run. Optimization finds the best balance.

A "best" setting gives the highest resolution for the critical pair while run time and tailing stay acceptable

**Speaker notes:**
"Best" means nothing until we decide what we measure. We use three responses.
Resolution (Rs): how cleanly two neighbouring peaks are separated, from retention times and widths: Rs = 2(t2 − t1)/(w1 + w2). Rs ≥ 1.5 is baseline separation; many pharma methods aim for ≥ 2.0 as a safety margin.
Run time: shorter means more samples per day and less solvent.
Tailing factor: peak symmetry; 1.0 is ideal, commonly ≤ 2.0.
The critical pair is the hardest pair to separate; the method is only as good as that pair. So the best setting gives the highest resolution for the critical pair while run time and tailing stay acceptable.

---

## Slide 8 – Analytical Target Profile (ATP)

Define what the method must achieve before deciding how to achieve it

**What it is**
A written, up-front summary of what an analytical method must measure and how well it must perform for its intended purpose. It describes the required result, not the method settings.

**What it captures**
- **Intended purpose** – What is measured and why
- **Performance criteria** – How well it must perform
- **Acceptance limits** – The pass / fail thresholds

**Why it matters**
It turns "find a good method" into a measurable goal.
Every experiment, and every design strategy that follows, is judged against it.

**Where it sits in the method lifecycle**
- **ATP** – Defines the goal for every stage
- **Stage 1 · Procedure design** – Develop the method to meet the ATP
- **Stage 2 · Performance qualification** – Show the method meets it (validation)
- **Stage 3 · Ongoing verification** – Confirm it keeps meeting it in routine use

*Per ICH Q14 and USP <1220>*

Our ATP in one line: separate the API from Impurity A with Rs ≥ 2.0, in the shortest run, with acceptable peak shape

**Speaker notes:**
The ATP is written down before any experiment. ICH Q14 describes it as a prospective summary of the performance characteristics describing the intended purpose and anticipated performance criteria of an analytical measurement. In plain words: what the method must measure and how well, not which settings to use.
It captures the intended purpose, the performance criteria (resolution, run time, peak shape) and the acceptance limits (e.g. Rs ≥ 2.0). It turns "find a good method" into a measurable goal that every experiment is judged against.
USP <1220> places the ATP at the centre of three stages: procedure design, performance qualification (validation) and ongoing verification in routine use.
Our working ATP: separate the API from Impurity A with Rs ≥ 2.0, in the shortest run, with acceptable tailing. The real ATP is set per molecule.

---

## Slide 9 – Experimental Design Strategies – Three Families

Strategies that decide which experiments to run, from fully planned to fully adaptive

### Classical Design of Experiments
*Plan first, then analyse*
**What it is:** All runs are planned upfront around an assumed model. Results are then analysed with regression and ANOVA to see which settings matter and how.
**Methods included:**
- OFAT (baseline)
- Full factorial
- Fractional factorial / Plackett–Burman
- Response surface (CCD / Box–Behnken)

### Model-based (mechanistic)
*Predict from theory*
**What it is:** A few scouting runs calibrate known chromatography retention relationships; software then simulates thousands of untested conditions.
**Methods included:**
- Retention modelling
- DryLab · ChromSword · ACD/LC Simulator

### Sequential / adaptive
*Learn as you go*
**What it is:** Each result decides the next experiment. The model is updated after every run, so effort goes where it is most useful.
**Methods included:**
- Simplex
- Bayesian optimization (AAP module)

**This session:** OFAT, full and fractional factorial designs, and retention modelling in depth

**Speaker notes:**
Experimental design strategies decide which experiments to run; statistical tests like ANOVA analyse the data afterwards. Three families.
Classical Design of Experiments: plan all runs upfront around an assumed model, then analyse with regression and ANOVA. Includes OFAT (baseline), full factorial, fractional factorial / Plackett–Burman for screening and robustness, and response surface designs (CCD, Box–Behnken) for mapping curves.
Model-based: a few scouting runs calibrate chromatographic theory; software such as DryLab, ChromSword or ACD/LC Simulator simulates untested conditions. Efficient, but needs reliable peak tracking.
Sequential / adaptive: each result decides the next run. Simplex walks uphill step by step; Bayesian optimization builds a prediction map with uncertainty and picks the next most informative run. This is what the AAP module is built on.

---

## Slide 10 – One-Factor-at-a-Time (OFAT) – Approach and Worked Example

Change one setting while keeping the others fixed; lock the best value, then move to the next

**Flow:** Vary pH → Lock pH 3.5 → Vary temperature → Lock 35 °C → Vary gradient time → Lock tG 25 min

- **Goal (ATP):** Separate API from Impurity A (the critical pair) with Rs ≥ 2.0, in the shortest run time possible
- **Starting method:** pH 3.0 · 30 °C · tG 20 min
- **Runs used:** 15 experiments (5 per factor × 3 factors)

### Step 1: vary pH (30 °C, tG 20 min fixed)

| pH | 2.5 | 3.0 | **3.5** | 4.0 | 4.5 |
|---|---|---|---|---|---|
| Rs (critical pair) | 1.2 | 1.5 | **1.9** | 1.7 | 1.1 |

*Rs rises then falls. At pH 3.5 the pair is charged differently enough to sit furthest apart.*

### Step 2: vary temperature (pH 3.5, tG 20 min fixed)

| Temperature (°C) | 25 | 30 | **35** | 40 | 45 |
|---|---|---|---|---|---|
| Rs | 1.8 | 1.9 | **2.0** | 1.9 | 1.7 |

*Best at 35 °C, so it is locked.*

### Step 3: vary gradient time (pH 3.5, 35 °C fixed)

| tG (min) | 10 | 15 | 20 | **25** | 30 |
|---|---|---|---|---|---|
| Rs | 1.6 | 1.8 | 2.0 | **2.2** | 2.3 |
| Run time (min) | 15 | 20 | 25 | **30** | 35 |

*Longer gradients separate better but take longer; 25 min (Rs 2.2) is the compromise.*

OFAT answer: pH 3.5 · 35 °C · tG 25 min → Rs 2.2 in a 30-minute run. It meets the target, so it looks like success.

**Note:** numbers are illustrative, made up to show the logic; they are not real data

**Speaker notes:**
Change one setting at a time while keeping the others fixed; lock the best value and move on.
Goal (ATP): separate the API from Impurity A with Rs ≥ 2.0 in the shortest run. Start: pH 3.0, 30 °C, tG 20 min.
Step 1: vary pH (5 runs). Rs 1.2, 1.5, 1.9, 1.7, 1.1; best at pH 3.5. Lock it.
Step 2: vary temperature (5 runs). Best Rs 2.0 at 35 °C. Lock it.
Step 3: vary gradient time (5 runs). Longer separates better but takes longer; 25 min (Rs 2.2) is the compromise.
OFAT answer: Rs 2.2 in a 30-minute run after 15 experiments. It looks like success; the next slide shows what it missed.

---

## Slide 11 – One-Factor-at-a-Time (OFAT) – Limitations

OFAT explores one cross-shaped path through the settings; the true best combination sits off that path

| pH \ Temp | 25 °C | 30 °C | 35 °C | 40 °C | 45 °C |
|---|---|---|---|---|---|
| pH 2.5 | | ● | | | |
| pH 3.0 | | ● | | | |
| pH 3.5 | ● | ● | ● | ● | ● |
| pH 4.0 | | ● | | ★ true best | |
| pH 4.5 | | ● | | | |

● tested by OFAT (step 1 = 30 °C column, step 2 = pH 3.5 row)  ★ never tested

**The combination OFAT never reached**
At 40 °C the pKa values shift, so the best pH becomes 4.0. pH 4.0 + 40 °C with a 20-min gradient gives **Rs 2.6 in a 25-min run**, better and faster than OFAT (Rs 2.2, 30 min).

**Why OFAT falls short**
1. **Misses interactions** – It found the best pH for 30 °C only, and assumed it holds at every temperature
2. **Depends on the start** – Begin at 40 °C instead and step 1 may pick pH 4.0: a different final method
3. **Cannot separate noise** – Without repeats and ANOVA, 1.9 vs 1.7 may just be injection variation
4. **No model, no MODR** – Gives single points, not an equation; cannot predict pH 3.7 at 38 °C
5. **No way to balance goals** – Resolution vs run time is traded by eye; no desirability score

**Still acceptable for**
- Independent settings (wavelength)
- Early scouting
- Troubleshooting one cause

**Takeaway:** when one setting's effect depends on another (an interaction), OFAT cannot see it; multivariate designs were built to fix this

**Speaker notes:**
Suppose at 40 °C the pKa values shift, so the best pH becomes 4.0. At pH 4.0 + 40 °C, even a 20-minute gradient gives Rs 2.6 in a 25-minute run: better and faster than OFAT, and OFAT never tested it.
Why: when we scanned pH, temperature was stuck at 30 °C, so we found the best pH for 30 °C only. pH and temperature interact.
Other problems: the answer depends on the start; it cannot separate real effects from noise; there is no model, so no predictions and no MODR; and goals are balanced by eye.
Still fine for independent settings (wavelength), early scouting and troubleshooting one known cause.

---

## Slide 12 – Full Factorial Design – Structure and Run Plan

Each factor gets a low and a high value, and every combination is run: 2 × 2 × 2 = 2³ = 8 runs

### 1. The factors and their levels

| Factor | Low (−1) | High (+1) | Why this range |
|---|---|---|---|
| pH | 3.0 | 4.0 | Where API and Impurity A change charge differently; inside formate buffer range |
| Temperature | 30 °C | 40 °C | Safe for the column; wide enough to shift retention |
| Gradient time (tG) | 15 min | 25 min | Shortest and longest acceptable run times |

**Two extra rules for a factorial**
- **Gap wide enough** – The change in Rs must be bigger than injection-to-injection noise
- **Every corner safe** – The design will run "everything high together"; shrink ranges first if unsafe

**Coded units:** low = −1, high = +1, so pH, °C and minutes share one scale and effects compare fairly.

### 2. The design table (the 8 runs)

| Run | pH | Temp | tG | pH (actual) | Temp (actual) | tG (actual) | Rs |
|---|---|---|---|---|---|---|---|
| 1 | − | − | − | 3.0 | 30 °C | 15 min | 1.4 |
| 2 | + | − | − | 4.0 | 30 °C | 15 min | 1.3 |
| 3 | − | + | − | 3.0 | 40 °C | 15 min | 1.2 |
| 4 | + | + | − | 4.0 | 40 °C | 15 min | 2.2 |
| 5 | − | − | + | 3.0 | 30 °C | 25 min | 1.8 |
| 6 | + | − | + | 4.0 | 30 °C | 25 min | 1.7 |
| 7 | − | + | + | 3.0 | 40 °C | 25 min | 1.6 |
| **8** | **+** | **+** | **+** | **4.0** | **40 °C** | **25 min** | **2.6** |

*Run 8 (pH 4.0, 40 °C, 25 min) is the "high pH + high temperature" corner OFAT never reached.*

**Practice:** randomise the run order, so column ageing and buffer drift during the day do not look like a factor effect

**Speaker notes:**
Full factorial tests settings in combination: each factor gets a low and a high value and every combination is run. 3 factors = 2 × 2 × 2 = 8 runs.
Picture a cube: the 8 runs are the 8 corners. OFAT walked one cross-shaped path; the factorial covers the whole box, including run 8 where the best result sits.
Two extra rules: the low–high gap must be wide enough to see an effect above noise, and every corner must be safe. Coded units: low −1, high +1. Randomise the run order so drift does not look like a factor effect.

---

## Slide 13 – Full Factorial Design – Main Effects and Interactions

Main effect = average Rs at high − average Rs at low

### 1. Main effects

**pH**
- High pH (runs 2, 4, 6, 8): (1.3 + 2.2 + 1.7 + 2.6) / 4 = 1.95
- Low pH (runs 1, 3, 5, 7): (1.4 + 1.2 + 1.8 + 1.6) / 4 = 1.50
- **pH effect = +0.45**

**Temperature**
(1.2 + 2.2 + 1.6 + 2.6)/4 − (1.4 + 1.3 + 1.8 + 1.7)/4 = 1.90 − 1.55 = **+0.35**

**Gradient time**
(1.8 + 1.7 + 1.6 + 2.6)/4 − (1.4 + 1.3 + 1.2 + 2.2)/4 = 1.925 − 1.525 = **+0.40**

**Why this works: orthogonality**
Every factor is high in exactly 4 runs and low in 4, with the other factors evenly balanced inside each group. When you subtract, the other factors cancel out, leaving that factor's effect alone.

### 2. Interaction: pH × temperature

| Average Rs | 30 °C | 40 °C |
|---|---|---|
| pH 3.0 | 1.6 | 1.4 |
| pH 4.0 | 1.5 | **2.4** |

- **At 30 °C,** raising pH barely changes Rs (−0.1).
- **At 40 °C,** raising pH improves Rs a lot (+1.0).
- **The effect of pH depends on temperature.**

| Effect | Value | What it means |
|---|---|---|
| **pH × Temp** | **+0.55** | **The biggest effect: pH and temperature only help together** |
| pH | +0.45 | Higher pH helps on average |
| tG | +0.40 | Longer gradient helps (but costs time) |
| Temp | +0.35 | Higher temperature helps on average |
| pH × tG | 0 | No interaction |
| Temp × tG | 0 | No interaction |
| pH × Temp × tG | 0 | No three-way interaction (usually tiny in practice) |

The largest effect is an interaction, which OFAT cannot detect by design. 8 runs gave all 7 effects, cleanly.

**Speaker notes:**
Main effect = average result at high minus average at low. pH +0.45, temperature +0.35, gradient time +0.40.
Orthogonality: every factor is high in 4 runs and low in 4, with the others balanced inside each group, so they cancel out. Every run contributes to every effect.
Interaction: at 30 °C raising pH slightly lowers Rs (1.6 to 1.5); at 40 °C it raises Rs a lot (1.4 to 2.4). Interaction = (1.0 − (−0.1)) / 2 = +0.55, the biggest effect.
Limits: runs double with each added factor, and two levels only model straight lines.

---

## Slide 14 – Fractional Factorial Design – Principle and Example

Run a planned fraction of the full factorial to screen many factors quickly

### 1. The problem
**Real HPLC methods have 5–8 candidate factors** (pH, temperature, gradient time, initial %B, flow, buffer strength). A full factorial with 6 factors needs 2⁶ = 64 runs: days of instrument time just to find which factors matter.

- **Sparsity** – Only a few factors (often 2–3) really drive the result
- **Hierarchy** – Main effects > two-factor interactions; three-factor ones are usually tiny

### 2. The idea
**Run a planned ½, ¼ or ⅛** of the full factorial, written 2^(k−p): k factors, halved p times. The runs are picked by a rule (the generator) so each factor stays balanced: high in half the runs, low in half.

| Design | Meaning | Runs |
|---|---|---|
| 2^(3−1) | 3 factors, half fraction | 4 |
| 2^(6−2) | 6 factors, quarter fraction | 16 |
| 2^(6−3) | 6 factors, eighth fraction | 8 |

### 3. Same example, half the runs
Keep 4 of the 8 runs using the generator **tG sign = pH sign × Temp sign**

| Run | pH | Temp | tG (= pH × Temp) | Rs |
|---|---|---|---|---|
| 2 | + | − | − | 1.3 |
| 3 | − | + | − | 1.2 |
| 5 | − | − | + | 1.8 |
| 8 | + | + | + | 2.6 |

**Main effects from these 4 runs vs the full factorial**

| Effect | Full factorial (8 runs) | Half fraction (4 runs) |
|---|---|---|
| pH | +0.45 | +0.45 ✓ |
| Temp | +0.35 | +0.35 ✓ |

*pH: high (runs 2, 8) = 1.95, low (runs 3, 5) = 1.50 · Temp: high (3, 8) = 1.90, low (2, 5) = 1.55*

**Best use:** screening 5–8 candidate factors down to the 2–4 that matter, and robustness testing with small deliberate changes

**Speaker notes:**
Real methods have 5–8 candidate factors; a full factorial with 6 needs 64 runs.
Sparsity: only a few factors really drive the result. Hierarchy: main effects are usually bigger than two-factor interactions.
The idea: run a planned half, quarter or eighth, written 2^(k−p), chosen by a generator so each factor stays balanced.
Same example: the generator picks runs 2, 3, 5 and 8, and the pH and temperature effects come out the same as the full factorial (+0.45, +0.35) with half the runs.
Trade-off: some effects can only be estimated together; the design's resolution states how much. Fractional factorials answer which factors matter, not the best setting.

---

## Slide 15 – Retention Modelling – Principle and Workflow

Model when each compound elutes using chromatography theory, then calculate resolution for any condition

### 1. The principle

**Model each peak, not the resolution**
Earlier designs fit an equation to Rs directly. Retention modelling instead predicts when each individual compound elutes, which theory describes well, and then calculates Rs for any setting without running it.

**log k = log kw − S · φ**
- k = retention factor (how long a compound is held back)
- φ = fraction of organic solvent · kw, S = two constants unique to each compound

**Why so few runs are needed**
Retention changes with organic content in a near straight-line way, and a straight line needs only two points. A few scouting runs calibrate every compound; the software then extends each line to conditions that were never run.

### 2. Workflow (five steps)
1. **Scouting runs** – A small set that brackets the settings, e.g. 2 gradient times (20, 60 min) × 2 temperatures (30, 40 °C) = 4 runs
2. **Peak tracking (critical step)** – Identify which peak is which in every run, usually by matching UV or MS spectra; peaks may swap order between runs
3. **Fit each compound** – Calculate kw and S separately for the API, Impurity A and every other peak
4. **Simulate thousands of conditions** – Predict the full chromatogram across the range and find the worst-separated pair at each point: a resolution map
5. **Pick and confirm** – Choose the shortest run where every pair has Rs ≥ 2.0, then run it once in the lab to confirm the prediction

**Software:** DryLab (Molnar Institute), ChromSword (Merck KGaA) and ACD/LC Simulator (ACD/Labs) are built on this approach

**Speaker notes:**
Every design so far models resolution directly: run experiments, measure Rs, fit an equation to Rs. Retention modelling takes a different route. It models when each individual compound comes out, which chromatography theory predicts well, and then calculates Rs for any condition without running it.
The core relationship: log k = log kw − S·φ. k is the retention factor (how long a compound is held back), φ is the organic fraction, and kw and S are two constants specific to each compound. Retention changes in a near straight-line way as organic increases, and a straight line needs only two points, so a few runs are enough to learn each compound's behaviour.
Workflow: (1) a few scouting runs that bracket the settings, e.g. 2 gradient times × 2 temperatures = 4 runs; (2) peak tracking: identify which peak is which in every run, usually by UV or MS spectra; this is critical because peaks can swap order; (3) fit kw and S for every compound; (4) simulate the full chromatogram across the range and build a resolution map of the worst-separated pair; (5) pick the best condition and confirm it once in the lab.
[Sources] Bos, Boelrijk et al., Analytical Chemistry 2022 (Chemometric strategies for fully automated interpretive method development in LC), which names DryLab, ChromSword and ACD/LC Simulator as retention-modelling tools. Numbers are illustrative.

---

## Slide 16 – RSM – Box–Behnken Design (BBD) Run Plan

Three levels per setting, and in every run one setting is held at its middle value

### 1. The levels

| Factor | Low | Middle | High |
|---|---|---|---|
| pH | 3.0 | **3.5** | 4.0 |
| Temperature | 30 °C | **35 °C** | 40 °C |
| Gradient time (tG) | 15 min | **20 min** | 25 min |

### 2. How the 15 runs are built

| Pair varied (low / high) | Held at middle | Runs |
|---|---|---|
| pH × Temperature | tG = 20 min | 4 |
| pH × tG | Temperature = 35 °C | 4 |
| Temperature × tG | pH = 3.5 | 4 |
| Centre (all middle), repeated | — | 3 |
| **Total** | | **15** |

**Never runs** all three settings at an extreme together, e.g. pH 4.0 + 40 °C + 25 min.

### 3. The 15-run table (bold = held at middle)

| Run | Pair varied | pH | Temp (°C) | tG (min) |
|---|---|---|---|---|
| 1 | pH × Temp | 3.0 | 30 | **20** |
| 2 | pH × Temp | 4.0 | 30 | **20** |
| 3 | pH × Temp | 3.0 | 40 | **20** |
| 4 | pH × Temp | 4.0 | 40 | **20** |
| 5 | pH × tG | 3.0 | **35** | 15 |
| 6 | pH × tG | 4.0 | **35** | 15 |
| 7 | pH × tG | 3.0 | **35** | 25 |
| 8 | pH × tG | 4.0 | **35** | 25 |
| 9 | Temp × tG | **3.5** | 30 | 15 |
| 10 | Temp × tG | **3.5** | 40 | 15 |
| 11 | Temp × tG | **3.5** | 30 | 25 |
| 12 | Temp × tG | **3.5** | 40 | 25 |
| 13 | Centre | **3.5** | **35** | **20** |
| 14 | Centre | **3.5** | **35** | **20** |
| 15 | Centre | **3.5** | **35** | **20** |

**Why it works:** each setting appears at 3 levels (captures curves) and every pair is tested in all 4 low/high combinations (captures interactions)

**Speaker notes:**
Box–Behnken is built from scratch rather than from a factorial. Each setting is tested at three values: low, middle and high. The rule: in every run, one setting is held at its middle value, so two settings are varied at a time.
The 15 runs: runs 1–4 vary pH and temperature in all four low/high combinations with gradient time held at 20 minutes. Runs 5–8 vary pH and gradient time with temperature held at 35 °C. Runs 9–12 vary temperature and gradient time with pH held at 3.5. Runs 13–15 are the centre point, all settings at the middle, repeated three times to measure noise and anchor the middle of the curve.
Why it works: each setting appears at low, middle and high, which is enough to trace a hill. Each pair of settings is tested in all four low/high combinations, so interactions like pH × temperature still show up. And it never runs all three settings at an extreme together; on a cube, the runs sit at the middle of each edge, never at the corners. Run order should be randomised in the lab.

---

## Slide 17 – RSM – Why Box–Behnken over Central Composite

For our method, Box–Behnken gives the curved map we need with fewer, safer runs

### 1. Side by side

| | CCD | Box–Behnken |
|---|---|---|
| Built from | Factorial + centre + stars | Edge midpoints + centre |
| Levels per setting | 5 (3 if face-centred) | 3 |
| Runs (3 settings) | ~20 | 15 |
| Tests extreme combinations | Yes | No |
| Stays inside the range | Only if face-centred | Yes |
| Reuses an earlier factorial | Yes | No |
| Accuracy at the corners | Good | Weaker |

*Choose CCD when a factorial is already run at the same levels and extremes are safe.*

### 2. Why we choose Box–Behnken
1. **Avoids risky extremes** – High pH with high temperature can degrade a silica column; BBD never runs all extremes together
2. **Stays within buffer and column limits** – No star points beyond the range, so every run uses conditions we can actually operate
3. **Fewer runs** – 15 instead of ~20 for three settings: less instrument time and solvent
4. **Simpler preparation** – Only 3 pH buffers to prepare (3.0, 3.5, 4.0) instead of 5 for CCD
5. **Corners are not where we work** – Centre the BBD on the promising region from screening, so the optimum sits inside the box

Box–Behnken: curvature and interactions in 15 runs, all within safe operating limits

**Next step:** the fitted map is checked with ANOVA and a lack-of-fit test, using the repeated centre runs as the noise reference

**Speaker notes:**
Side by side: CCD builds on a factorial with centre and star points, gives five levels and about 20 runs for three settings, and tests extremes beyond the range unless face-centred. Box–Behnken uses edge midpoints and a centre, three levels, 15 runs, and stays inside the range, but is weaker at the corners and cannot reuse a factorial.
Why we choose Box–Behnken for our method:
1. It avoids risky extremes: high pH combined with high temperature can degrade a silica column, and BBD never runs all extremes together.
2. It stays within buffer and column limits: there are no star points beyond the range.
3. Fewer runs: 15 instead of about 20.
4. Simpler preparation: only three pH buffers to prepare instead of five.
5. The corners are not where we work: we centre the design on the promising region found in screening, so the optimum sits inside the box, where BBD predicts well.
CCD is still the better choice when a factorial has already been run at the same levels and the extremes are safe, because it reuses those runs.
After fitting, the map is checked with ANOVA and a lack-of-fit test, with the repeated centre runs as the noise reference.
[Sources] Box–Behnken design in HPLC optimisation, Scientific Reports 2019.

---

## Slide 18 – Bayesian Optimization – Step-by-Step Workflow

A learning loop: each run updates the map, and the map chooses the next run

### 1. The workflow (six steps)
1. **Define goal and search space** – From the ATP: Rs ≥ 2.0, short run; pH 3.0–4.5, 25–45 °C, tG 10–30 min
2. **Small starting set (~5 runs)** – Spread across the space so the map has data everywhere
3. **Build the map** – Fit the Gaussian process: prediction and uncertainty everywhere
4. **Pick the next run** – The acquisition function scores every setting; the top one is run next
5. **Run, update, repeat** – Add the result; the map sharpens around the good region
6. **Stop and confirm** – When the best result stops improving, confirm the winner in the lab

*Steps 3–5 repeat as a loop*

### 2. Worked campaign (illustrative)

| Run | pH | Temp | tG | Rs | Why BO chose this run |
|---|---|---|---|---|---|
| 1–5 | spread | spread | spread | 1.2–2.0 | Starting set: covers the whole space |
| 6 | 3.6 | 35 °C | 22 min | 2.1 | Exploit: near the best starting run |
| 7 | 4.2 | 42 °C | 18 min | 2.3 | Explore: high pH + high temp untested, so uncertain |
| 8 | 4.0 | 40 °C | 20 min | **2.6** | Exploit: run 7 looked promising, so it moves closer |
| 9 | 3.9 | 39 °C | 17 min | 2.4 | Tests whether a shorter run still passes |
| 10 | 2.8 | 28 °C | 25 min | 1.3 | Explore: checks no better hill hides in the low corner |
| 11–12 | near 8 | near 8 | ~19–20 | 2.5–2.6 | Refines the optimum; improvement stalls, so stop |

**Result**
pH 4.0 · 40 °C · tG 20 min → **Rs 2.6 in a 25-min run, in ~12 experiments**. The pH × temperature combination OFAT missed, found without testing every corner.

### Several goals at once: the Pareto front

| Option | Fastest | Balanced | Most robust |
|---|---|---|---|
| Rs | 2.0 | 2.4 | 2.8 |
| Run time | 18 min | 22 min | 30 min |

**Speaker notes:**
Step 1: define the goal and search space from the ATP: Rs ≥ 2.0 in a short run with acceptable tailing; ranges pH 3.0–4.5, 25–45 °C, tG 10–30 min. With several goals, combine them into one score or treat them separately (Pareto front).
Step 2: a small starting set of about 5 runs spread across the space.
Step 3: fit the Gaussian process, giving a prediction and uncertainty everywhere.
Step 4: the acquisition function scores every setting; the top one becomes the next experiment.
Step 5: run it, add the result, and go back to step 3. Each run sharpens the map around the good region.
Step 6: stop when the best result stops improving for a few runs, or the budget is reached, then confirm in the lab.
Worked campaign: runs 1–5 cover the space. Run 6 exploits near the best start. Run 7 explores high pH and high temperature because it is uncertain, not because it looked good, and scores 2.3. Run 8 moves closer and hits 2.6. Run 9 tests a shorter run, run 10 checks the low corner, runs 11–12 refine, and improvement stalls. Result: pH 4.0, 40 °C, tG 20 min, Rs 2.6 in a 25-minute run in about 12 experiments: the same combination the factorial revealed and OFAT missed.
Pareto front: resolution and run time pull against each other, so multi-objective BO returns a set of best trade-offs, where you cannot improve one goal without worsening the other. You pick the option that fits the ATP; the weights do not need to be decided in advance.
[Sources] Boelrijk et al., Analytica Chimica Acta 2023 (multi-objective BO and Pareto front in LC). Numbers are illustrative.

---

## Slide 19 – Why Bayesian Optimization

It reaches a near-optimal method in few runs, which is exactly the problem we set out to solve

**Key figures**
- **~13** – experiments to optimal conditions in operator-free HPLC (Leeds / Pfizer, 2024)
- **< 35** – runs to optimize gradients for mixtures of more than 80 compounds (UvA, 2023)
- **Beat experts** – on efficiency and consistency in a Nature 2021 reaction-optimization benchmark

### 1. Why it fits HPLC method development
- **Few experiments:** each run goes where it is most likely to improve the method
- **Searches the whole space:** exploration stops it settling on the first decent result
- **No assumed shape:** copes with irregular surfaces such as peak crossovers
- **No peak tracking needed:** works directly on measured Rs, where retention modelling cannot
- **Handles noise and several goals:** returns a Pareto front of trade-offs
- **Speaks in probabilities:** fits a probability-based MODR (ICH Q14)

### 2. What to keep in mind
- **Best with few factors:** screen first, then optimize the 3–5 that matter
- **No effects table:** robustness and MODR still use DoE and ANOVA
- **Sequential runs:** each run waits for the previous result (unless batched)
- **Not always the winner:** well-run sequential DoE can match or beat it
- **Needs a good objective:** a poorly defined ATP gets optimized efficiently, but wrongly

**Workflow:** Screen → Optimize (BO) → Map MODR → Robustness → Validate

**Speaker notes:**
Why Bayesian optimization: it reaches a near-optimal method in few runs, which is the problem we set out to solve.
Evidence: an operator-free HPLC study (Leeds with Pfizer, Digital Discovery 2024) typically reached optimal conditions within 13 experiments. Gradient programs for mixtures of more than 18 and more than 80 compounds were optimized in under 35 runs (Boelrijk et al., Analytica Chimica Acta 2023). In a Nature 2021 benchmark, BO outperformed expert chemists on average efficiency and consistency in reaction optimization.
Why it fits: few experiments; global search with exploration; no assumed shape, so it copes with irregular surfaces; no peak tracking; it handles noise and several goals; and its probabilistic output fits a probability-based MODR.
What to keep in mind: it works best with a modest number of factors, so screen first; it gives no ANOVA-style effects table, so robustness and MODR justification still use DoE and ANOVA; runs are sequential unless batched; a 2026 comparison found well-run sequential DoE outperformed classical BO in their tests; and it needs a well-defined objective.
Where it fits: screen with fractional factorial or Plackett–Burman, optimize with BO, map the MODR, confirm robustness with DoE and ANOVA, then validate under ICH Q2(R2).
[Sources] Dixon et al., Digital Discovery 2024; Boelrijk et al., Analytica Chimica Acta 2023; Shields et al., Nature 2021; Batista & Reis, ESCAPE-36 2026.

---

## Slide 20 – Comparative Assessment of Experimental Design Strategies

How each strategy plans runs, what it models, and where it fits best

| Criterion | OFAT | Full / fractional factorial | RSM (CCD / BBD) | Retention modelling | Bayesian optimization |
|---|---|---|---|---|---|
| How runs are planned | One factor at a time | All upfront | All upfront | Scouting runs upfront | One by one, adaptively |
| Underlying model | None | Straight lines | Quadratic hill | Chromatography theory | Flexible map + uncertainty |
| Detects interactions | No | Yes | Yes | Yes | Yes (implicitly) |
| Searches the whole space | No | Corners only | Local region | Yes, within the model | Yes |
| Needs peak tracking | No | No | No | Yes, essential | No |
| Typical runs (3 factors) | 15+ | 4–8 | 15–20 | 4–12 | ~10–15 |
| Gives an effects table | No | Yes | Yes | No | No |
| Best suited for | Scouting, single independent settings | Screening; studying 2–4 factors | Mapping the optimum and MODR | Identifiable peaks, theory-covered factors | Expensive, noisy, multi-goal optimization |

No single winner: screen with factorial designs, optimize with Bayesian optimization, then justify robustness and the MODR with DoE and ANOVA

**Speaker notes:**
This table brings all the strategies together.
OFAT changes one factor at a time, has no model, cannot see interactions and only walks one path through the space. Factorial designs plan all runs upfront and model straight-line effects and interactions; fractional versions screen many factors cheaply. Response surface designs (CCD and Box–Behnken) fit a quadratic hill to map the optimum and the MODR, but only within a local region. Retention modelling uses chromatography theory and needs very few runs, but every peak must be tracked. Bayesian optimization plans runs one by one, uses a flexible map with uncertainty, searches the whole space and needs no peak tracking, but gives no effects table.
The point is not that one strategy wins: they work together. Screen with factorial designs, optimize with Bayesian optimization, and justify robustness and the MODR with DoE and ANOVA. Typical run counts are indicative for three factors and illustrative of the worked examples.

---

## Slide 21 – Comparative Table - Statistical Analysis and Test Methods

Methods used to determine significance, quantify factor effects, test assumptions and build predictive relationships

| Method | Question answered | Data / factors | Key output | Strength | Limitation | Use in HPLC study |
|---|---|---|---|---|---|---|
| t-test | Do two conditions have different mean responses? | Two groups; one response | t statistic, p-value, confidence interval | Simple comparison of two conditions | Cannot handle several factors or interactions | Compare a control and one changed condition |
| One-way ANOVA | Do 3+ levels of one factor differ? | One categorical factor; one response | F statistic, p-value; variance components | Tests all levels together without repeated t-tests | Does not explain interactions | Compare several pH levels when other settings are fixed |
| Two-way / factorial ANOVA | Which factors and interactions significantly affect the response? | Two or more factors; one response | Main-effect and interaction F-tests | Separates individual and combined factor effects | Needs an appropriate factorial design and replication | Analyse pH × temperature × gradient-time effects |
| Repeated-measures ANOVA | Do matched measurements change across conditions or time? | Same unit measured repeatedly | Within-unit F-tests | Controls variation between matched units | Requires correlation and sphericity assumptions | Limited use where the same column/system is repeatedly measured |
| MANOVA | Do factors jointly affect several correlated responses? | One or more factors; multiple responses | Wilks' lambda and multivariate p-value | Tests Rs, run time and tailing jointly | Harder to interpret; needs more data | Joint inferential analysis of multiple method responses |
| Multiple regression | How do continuous factors predict a response? | Several continuous/coded factors | Coefficients, R², prediction intervals | Quantifies direction and magnitude; predicts untested points | Model form must match the response surface | Fit linear or interaction models to designed experiments |
| Quadratic regression / RSM | Is there curvature and where is the local optimum? | Continuous factors at 3+ levels | Linear, interaction and squared terms; contours | Supports optimum and MODR estimation | Assumes a smooth local quadratic surface | Analyse CCD or Box–Behnken optimization data |
| Lack-of-fit test | Is model error larger than pure experimental error? | Replicated design points | Lack-of-fit F-test and p-value | Checks whether the chosen model is adequate | Requires replicated points to estimate pure error | Validate linear or quadratic response models |

---

## Slide 22 – Statistical Method Selected for Bayesian Optimization

Gaussian Process Regression was selected as the surrogate model; ANOVA remains a complementary confirmatory method

**METHOD SELECTED: Gaussian Process Regression**
A probabilistic regression model.
For every untested combination of pH, temperature and gradient time, it estimates:
- Predicted method performance
- Uncertainty around that prediction

The acquisition function then uses both values to choose the next experiment.

### Why Gaussian Process Regression fits this module
1. **It provides uncertainty, not only a fitted value** – Bayesian optimization needs to know both where performance looks good and where the model is still unsure. Ordinary regression gives a fitted response, but not the same location-specific uncertainty map used to select the next run.
2. **It works well when experiments are limited** – The model can begin with a small, space-filling initial set and update after every new HPLC result, matching the sequential nature of the proposed application.
3. **It can represent non-linear interaction patterns** – The relationship between pH, temperature and gradient time may not follow one straight line or a single quadratic hill. The Gaussian process can adapt its shape to the observed data.
4. **It supports multi-objective optimization** – Separate models can be fitted for resolution, run time and tailing, after which the acquisition strategy can search for feasible trade-offs or a Pareto front.
5. **It directly enables next-run selection** – Its prediction and uncertainty feed Expected Improvement or a constrained acquisition function, converting statistical modelling into an experimental recommendation.

**Important distinction:** GPR is the optimization model. Factorial ANOVA and quadratic regression are still used later to explain effects, assess robustness and support the MODR.

---

## Appendix B · AAP deck "HPLC Method Optimization – Space-Filling Design" (shared 29 Oct 2026, verbatim)

# HPLC Method Optimization – Space-Filling Design

Source: shared by the user on 29 Oct 2026 ("from a reputed source"). Kept as shared. Review of this deck: `bayesian-improvement-research.md` (part A).

## Slide 1

Advanced Analytical Program  ·  Bayesian Method Optimization

Optimizing HPLC Methods

AAP: Bayesian Module

**Speaker notes:**

Opening: Today I will walk through the foundations behind the Bayesian Method Optimization module in AAP. First, the problem we are solving and how HPLC separates a mixture. Then what we optimize for, which parameters we tune, and how the goal is written down as the Analytical Target Profile. Then the experimental design strategies used to find the best method, from OFAT to full and fractional factorial designs. All numbers in the worked examples are illustrative.

---

## Slide 2

Latin Hypercube Sampling (LHS) – Principle and Run Plan

Divide each factor range into equal intervals, sample every interval once, then combine them into runs

The problem it solves   for our 3 factors

Building the 10 runs   three fixed steps

Pick one value per interval – 10 pH, 10 temperature and 10 tG values

Random starts cluster
Picking 10 runs at random can bunch them together and leave parts of the pH, temperature or tG range untested

Shuffle each factor’s order independently – a random permutation per factor

Match row by row – row 1 of each list forms run 1, and so on

A full grid is too expensive
Testing 10 values of each factor in every combination needs 10 × 10 × 10 = 1,000 runs

| Run | pH interval | Temp interval | tG interval | pH | Temp (°C) | tG (min) |
|---|---|---|---|---|---|---|
| 1 | 1 | 6 | 9 | 3.08 | 36 | 27 |
| 2 | 2 | 1 | 4 | 3.23 | 26 | 17 |
| 3 | 3 | 10 | 1 | 3.38 | 44 | 11 |
| 4 | 4 | 4 | 7 | 3.53 | 32 | 23 |
| 5 | 5 | 8 | 3 | 3.68 | 40 | 15 |
| 6 | 6 | 2 | 10 | 3.83 | 28 | 29 |
| 7 | 7 | 7 | 5 | 3.98 | 38 | 19 |
| 8 | 8 | 5 | 2 | 4.13 | 34 | 13 |
| 9 | 9 | 9 | 8 | 4.28 | 42 | 25 |
| 10 | 10 | 3 | 6 | 4.43 | 30 | 21 |

Factorial and BBD see only 2–3 levels
The Gaussian process sees only the edges and middle of each range

Ranges and intervals   10 runs = 10 intervals per factor

| Factor | Range | Interval width | Intervals |
|---|---|---|---|
| pH | 3.0 – 4.5 | 0.15 | 10 |
| Temperature | 25 – 45 °C | 2 °C | 10 |
| Gradient time (tG) | 10 – 30 min | 2 min | 10 |

pH 3.0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 4.5
Temp 25 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 45 °C
tG 10 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 30 min

Shaded = actual settings; interval midpoints shown for clarity

Why it works : every interval of every factor appears exactly once, so 10 runs cover the full range of pH, temperature and gradient time without testing every combination

**Speaker notes:**

Before Bayesian optimization can recommend anything, the Gaussian process needs a first set of results spread across the search space. LHS decides where those first runs go. For 10 runs, each range is split into 10 equal intervals. Pick one value per interval, shuffle each factor's order independently, then match row by row. Run 1 is pH interval 1, temperature interval 6 and tG interval 9: pH 3.08, 36 °C, 27 min. Values shown are interval midpoints; in practice a random point within each interval is used. Numbers are illustrative.

---

## Slide 3

Latin Hypercube Sampling (LHS) – Role, Rationale and Limitations

LHS decides where the first runs go; Bayesian optimization learns from them and decides what comes next

Where LHS sits   six steps

Why LHS for our 3 factors   10 starting runs

| Criterion | Random | Full grid | Factorial / BBD | LHS |
|---|---|---|---|---|
| Runs | 10 | 1,000 | 8 / 15 | 10 |
| Levels per factor | Uneven | 10 | 2 / 3 | 10 |
| Range coverage | Not guaranteed | Complete | Edges + middle | Every interval once |
| Assumes a model shape | No | No | Linear / quadratic | No |

Define factors and ranges
From the ATP: pH 3.0–4.5, 25–45 °C, tG 10–30 min

Generate the LHS
10 runs, one per interval of each factor

Run the experiments
Measure Rs, run time and tailing for each run

What to keep in mind   limitations

Fit the Gaussian process
Prediction and uncertainty for every setting

Pairing can still cluster
Use maximin LHS: generate many, keep the one with the largest gap between closest runs

Corners not guaranteed
Extremes such as pH 4.5 + 45 °C may never be tested

Pick the next run
Acquisition function scores every setting

No effects table
Does not show which factor matters; screening and ANOVA are still needed

Continuous factors only
Column or organic modifier need a mixed or custom design

Run, update, repeat
Each result sharpens the map

Fixed run count
Adding runs later breaks one-per-interval; Sobol extends more easily

Too few runs, weak map
The first Gaussian process is only as good as its coverage

Steps 1–3 = LHS stage   ·   shaded steps 4–6 = Bayesian loop

Takeaway : LHS is the starting design, not the optimizer. It spreads the first runs; the Gaussian process and acquisition function take over from there

**Speaker notes:**

Steps 1–3 are the LHS stage; Bayesian optimization starts only once those results exist. Random gives uneven coverage; a full grid needs 1,000 runs; factorial and BBD test only 2–3 levels and assume a model shape. LHS gives 10 levels per factor in 10 runs. Limitations: use maximin LHS to avoid clustering; corners not guaranteed; no effects table; continuous factors only; fixed run count; too few runs give a weak map.

---

## Slide 4

Sobol Sequence – Principle: Cutting Every Gap in Half

Each round places a new run in the middle of every gap, so the range stays evenly covered as it grows

The problem it solves   where LHS stops

The method: cut every gap in the middle   pH 3.0 – 4.5

Middle of a gap  =  (left end  +  right end)  ÷  2

LHS is built for a fixed budget
10 runs means 10 intervals per factor, decided up front

| Round | Gaps | Calculation | New runs | Total |
|---|---|---|---|---|
| 0 | – | Start at the low end | 3.0 | 1 |
| 1 | 1 | (3.0 + 4.5) ÷ 2 | 3.75 | 2 |
| 2 | 2 | (3.75 + 4.5) ÷ 2 · (3.0 + 3.75) ÷ 2 | 4.125 · 3.375 | 4 |
| 3 | 4 | Middle of each quarter | 3.56 · 4.31 · 3.94 · 3.19 | 8 |

Adding runs breaks the LHS
6 extra runs no longer fit the 10-interval grid, so it must be rebuilt

Lab work comes in batches
Sobol extends round by round; nothing already run is wasted

Converting to actual values   one formula for every factor

Actual value  =  Low  +  (High − Low)  ×  position

Round 0

3.0

4.5

Round 1

3.0

4.5

Position = how far along the range, from 0 (low end) to 1 (high end)

| Factor | Low | High | Formula |
|---|---|---|---|
| pH | 3.0 | 4.5 | 3.0 + 1.5 × position |
| Temperature | 25 °C | 45 °C | 25 + 20 × position |
| Gradient time (tG) | 10 min | 30 min | 10 + 20 × position |

Round 2

3.0

4.5

Round 3

3.0

4.5

existing runs

new runs this round

Example : position 0.75 → pH 4.13 · 40 °C · 25 min

Halves → quarters → eighths: every round doubles the runs and halves the spacing

Why it works : new runs only ever go into the middle of existing gaps, so coverage gets finer without piling up on one side

**Speaker notes:**

Sobol repeatedly places a new run in the middle of every gap: middle = (left end + right end) ÷ 2. Round 1 cuts 3.0–4.5 at 3.75; round 2 cuts both halves at 4.125 and 3.375; round 3 fills each quarter. Each round doubles the runs, which is why Sobol works in 2, 4, 8, 16. Convert any position to a real setting with Low + (High − Low) × position.

---

## Slide 5

Sobol Sequence – 3-Factor Run Plan and Adding Runs

Each factor visits the gaps in its own order, so runs spread across all three factors and stay balanced as the design grows

The 8-run plan   position → actual value

| Run | pH pos. | Temp pos. | tG pos. | pH | Temp (°C) | tG (min) |
|---|---|---|---|---|---|---|
| 1 | 0 | 0 | 0 | 3.00 | 25.0 | 10.0 |
| 2 | 0.5 | 0.5 | 0.5 | 3.75 | 35.0 | 20.0 |
| 3 | 0.75 | 0.25 | 0.25 | 4.13 | 30.0 | 15.0 |
| 4 | 0.25 | 0.75 | 0.75 | 3.38 | 40.0 | 25.0 |
| 5 | 0.375 | 0.375 | 0.625 | 3.56 | 32.5 | 22.5 |
| 6 | 0.875 | 0.875 | 0.125 | 4.31 | 42.5 | 12.5 |
| 7 | 0.625 | 0.125 | 0.875 | 3.94 | 27.5 | 27.5 |
| 8 | 0.125 | 0.625 | 0.375 | 3.19 | 37.5 | 17.5 |

Adding runs: 8 → 16   next round, no rebuild

pH, 8 runs

3.0

4.5

4.5

pH, 16 runs

3.0

Temp, 16 runs

25

45

existing runs

new runs this round

Runs 9–16 land between runs 1–8, so the 16 runs together are as evenly spread as a fresh 16-run design.

**Speaker notes:**

Each factor uses the same gap-halving idea but visits the gaps in its own fixed order, so pH, temperature and tG are paired into different combinations. After 2, 4, 8 and 16 runs every factor has half its runs in each half of its range. Adding a round places the new runs between the existing ones. Limitations: powers of 2; run 1 on the corner unless scrambled; at 4 runs temperature and tG coincide; no effects table and continuous factors only.

---

## Slide 6

Initial Experimental Data – Method Comparison and Recommendation

Two space-filling designs are viable starts for Bayesian optimization; the rest answer different questions

The two viable options   LHS vs Sobol

Why the others were not taken forward   as the first design

| Criterion | Optimized LHS | Scrambled Sobol |
|---|---|---|
| How runs are placed | One run per interval, shuffled | Middle of every gap, round by round |
| Run count | Any number, fixed up front | Best at 4, 8, 16, 32 |
| Adding runs later | Design must be rebuilt | Next round fills the gaps |
| Range coverage | Every interval once | Even at each round |
| Easy to explain | Yes | Moderate |
| Best when | Budget is fixed | Runs come in batches |

| Method | Why not the first design | Where it still fits |
|---|---|---|
| Random sampling | Runs can cluster; coverage not guaranteed | Baseline comparison only |
| OFAT | Misses interactions; tests a line, not the space | Quick single-factor checks |
| Full factorial | Only 2–3 levels; 3 levels × 3 factors = 27 runs | Small, well-understood problems |
| Fractional factorial / Plackett–Burman | Built to screen effects, not to map the space | Screening before LHS or Sobol |
| CCD / Box–Behnken | Assumes a quadratic hill; edges and centre only | Local RSM and robustness |
| D-optimal / custom | Built for a chosen model; harder to set up and explain | Categorical factors or hard limits |
| Historical data | Not a design; often clustered or outside current ranges | Extra starting data, topped up with Sobol |

Recommendation for AAP   3 continuous HPLC factors

Default: optimized LHS
Fixed starting budget, e.g. 10 runs. Even per-factor coverage, easy to explain.

Batches: scrambled Sobol
Runs come in rounds, e.g. 8 then 8 more. New runs fill the gaps; nothing is wasted.

Before either: screen
Too many candidate factors? Fractional factorial first; keep the 3–5 that matter.

Takeaway : screen if needed, then LHS for a fixed budget or Sobol for batches; Bayesian optimization takes over from the first results

**Speaker notes:**

Only two designs are true like-for-like starting designs for Bayesian optimization: optimized LHS and scrambled Sobol. LHS suits a fixed budget and is easiest to explain; Sobol suits batched lab work. The right-hand table explains why the others were not taken forward as the first design and where each still has a role.

---

## Slide 7

How Many Runs – Initial Design and Total Budget

Factors drive the initial runs; objectives drive the loop; for our 3-factor case expect about 20–30 runs in total

Number of factors   biggest effect

What this means for us

Total run budget   3-factor case

| Active factors | Initial runs | Sobol (2ᵐ) |
|---|---|---|
| 2 | 6–8 | 8 |
| 3 (our case) | 8–12 | 8 or 16 |
| 4 | 10–16 | 16 |
| 5 | 12–20 | 16 |
| 6 | 16–24 | 16 or 32 |

2–4 runs per factor
Minimum of about 8 initial runs

| Stage | Purpose | Runs |
|---|---|---|
| Initial design | First GP map | 8 Sobol · 8–10 LHS |
| Bayesian loop | Guided runs to optimum | ~10–15 (1 objective) |
| Confirmation | Repeat best condition | 2–3 |
| Total |  | ~20–30 |

Screen first
Keeping the 3–5 factors that matter saves the most runs

Narrow the ranges
Edge-of-failure work shrinks the space

Each added factor makes the space larger

Other things that change the run count

Sources for the slide   what is supported

| Factor | Effect on runs | What to do |
|---|---|---|
| Categorical factors | Each level needs its own coverage | Fix from prior knowledge or mixed design |
| Experimental noise | More runs to separate effect from scatter | Add 2–3 repeated centre points |
| Irregular responses | Rs jumps when peaks swap order | Model retention times, calculate Rs |
| Range width | Wider ranges need more runs | Set realistic ranges first |
| Historical data | Reduces initial runs | Check ranges, top up gaps with Sobol |
| Infeasible conditions | Wasted runs if proposed | Build limits into the design |
| Batching | One run at a time is slow | BO proposes 2–4 runs per batch |

| Slide content | Status | Source |
|---|---|---|
| ~20–30 total runs for 3 factors | Supported, roughly | Leeds/Pfizer HPLC study (2024): 3 continuous factors, optimum usually within ~13 runs, sometimes 9 |
| "8 or 16" with Sobol (powers of 2) | Supported | SciPy docs: Sobol keeps its even spread only at 2ᵐ points |
| Each added factor makes the space larger | Supported | Bourne Group software: more variables add dimensions and slow optimization |
| Screen first; factor count drives run count | Supported | Loeppky et al. (2009): sample size depends on how many inputs matter |
| Factor table and 2–4 runs per factor | Not sourced | Practical estimates |
| Loop runs, confirmation, batching | Not sourced | Practical estimates |

Takeaway : fewer factors and tighter ranges cut runs most; keep 1–2 true objectives and set the rest as limits

**Speaker notes:**

Run count depends mainly on the number of factors. For our 3 continuous factors, 8–12 initial runs, or 8 or 16 with Sobol. Total budget about 20–30 runs.
Sources: the total is roughly supported by the Leeds/Pfizer HPLC Bayesian optimization study (2024), where 3 continuous factors typically reached the optimum within about 13 experiments, sometimes 9. The powers-of-2 rule for Sobol comes from the SciPy documentation. The effect of adding factors is noted in the Bourne Group HPLC software documentation. Loeppky, Sacks and Welch (2009, Technometrics) show sample size depends on how many inputs actually matter, which supports screening first. The factor table, runs per factor, loop runs, confirmation runs and batch size are practical estimates, not published figures. Note: Loeppky et al. propose about 10 runs per factor for computer experiments, where runs are cheap; lab HPLC studies reach the optimum with far fewer.

---

## Slide 8

Categorical Factors in Bayesian Optimization – Setup and Balanced Start

Compare combinations by shared levels, then start with a balanced design so every level is tested in different pairings

The problem   column and mobile-phase scouting

Building the balanced start   8 runs, two fixed steps

| Factor | Levels | Count |
|---|---|---|
| Column | C18 · C8 · phenyl-hexyl · polar-embedded | 4 |
| Organic modifier | Acetonitrile (ACN) · methanol (MeOH) | 2 |
| Additive | Formic acid (FA) · TFA · ammonium formate (AmF) | 3 |
| Combinations | 4 × 2 × 3 | 24 |

Cross column × modifier – 4 × 2 = 8 pairings, each used once

Spread the additives – each 2–3 times; each column gets two different ones; each modifier gets all three

| Run | Column | Modifier | Additive | Rs |
|---|---|---|---|---|
| 1 | C18 | ACN | FA | 1.6 |
| 2 | C18 | MeOH | TFA | 1.4 |
| 3 | C8 | ACN | TFA | 1.5 |
| 4 | C8 | MeOH | AmF | 0.9 |
| 5 | Phenyl | ACN | AmF | 1.9 |
| 6 | Phenyl | MeOH | FA | 1.3 |
| 7 | Polar | ACN | FA | 1.2 |
| 8 | Polar | MeOH | TFA | 1.0 |

Fixed : pH, temperature, tG.  Goal : maximize Rs, tailing ≤ 1.5.  Budget : ~14 runs, not all 24

How the model compares combinations   by shared levels

| Combination A | Combination B | Shared | Similarity |
|---|---|---|---|
| Phenyl + ACN + FA | Phenyl + ACN + TFA | 2 of 3 | High |
| Phenyl + ACN + FA | C18 + ACN + TFA | 1 of 3 | Medium |
| Phenyl + ACN + FA | C8 + MeOH + TFA | 0 of 3 | Low |

Why not number them?
C18 = 1, C8 = 2, phenyl = 3 invents an order and a distance that do not exist

Learns what matters
If the additive barely changes Rs, runs differing only in additive count as near-identical

Check : each column twice · each modifier 4 times · FA 3, TFA 3, AmF 2
Why balanced : no level always sits with the same partner, so the model can tell whether a good result came from the column, the modifier or the additive. Software generates this automatically.

When it pays off : one factor with 4 levels? Test all 4. Bayesian optimization helps when combinations multiply faster than you can run them

**Speaker notes:**

All-categorical case: column and mobile-phase scouting, 24 combinations, pH, temperature and gradient time fixed. Combinations are compared by shared levels, not distance; the model also learns which factor matters most. Balanced start: cross column with modifier (8 pairings), then spread additives so no level always sits with the same partner. Results are illustrative.

---

## Slide 9

Categorical Factors in Bayesian Optimization – Scoring, Rounds and Stopping

Score every untested combination, run the top three, update, and stop once nothing left can beat the best

What the model learns   from the 8 starting runs

Round by round   1 round = top 3 run as one batch

| Factor | Average Rs by level | Reading |
|---|---|---|
| Modifier | ACN 1.55 · MeOH 1.15 | ACN clearly better |
| Column | Phenyl 1.60 · C18 1.50 · C8 1.20 · Polar 1.10 | Phenyl and C18 lead |
| Additive | AmF 1.40 · FA 1.37 · TFA 1.30 | Unclear: AmF runs disagree |

| Stage | Runs | Total | What happens |
|---|---|---|---|
| Balanced start | 8 | 8 | ACN beats MeOH; phenyl and C18 lead |
| Round 1 | 3 | 11 | Phenyl + ACN + TFA predicted 1.9, measured 2.3; MeOH stops being proposed |
| Round 2 | 3 | 14 | Best untested picks run; none beat 2.3 |

Uncertainty is high where levels were rarely tested or gave mixed results

Predicted vs measured: the model updates on the 2.3, so phenyl + ACN rises next round

Score every untested combination   16 left, all scored

When to stop   no realistic chance left

Score  =  Predicted Rs  +  Uncertainty

Score = realistic best case
Any untested score above the best (2.3)? It could still win: keep going

Every score below 2.3
e.g. highest remaining 2.2 < 2.3: nothing left is likely to win, so stop

| Candidate | Predicted | Uncertainty | Score | Decision |
|---|---|---|---|---|
| Phenyl + ACN + FA | 2.0 | ± 0.20 | 2.20 | Run: exploit |
| Phenyl + ACN + TFA | 1.9 | ± 0.25 | 2.15 | Run: exploit |
| C18 + ACN + AmF | 1.8 | ± 0.35 | 2.15 | Run: explore |
| C8 + MeOH + FA | 1.0 | ± 0.30 | 1.30 | Skip |

Result : phenyl-hexyl + ACN + TFA, Rs 2.3, tailing within limit
Runs : 14 instead of 24; most MeOH combinations ruled out by the model, not the lab
Confirm : 2 repeat runs of the winner

Next : fix the winning combination, then run continuous Bayesian optimization on pH, temperature and gradient time

**Speaker notes:**

Score every untested combination as predicted Rs plus uncertainty; run the top three as one round. Round 1: phenyl + ACN + TFA predicted 1.9, measured 2.3. Round 2: none beat 2.3; 14 runs total. Stop when every remaining score is below the best. Results are illustrative.

---

## Slide 10

Bayesian Optimization Software – Landscape and Where AAP Fits

Space-filling design places the first runs; the software fits the Gaussian process and recommends what to run next

Software options for HPLC method optimization

| Software | Type | Bayesian optimization? | Relevance to AAP |
|---|---|---|---|
| JMP Pro 19 (Bayesian Optimization platform) | Commercial statistics software | Yes, built in. Fits the GP, recommends the next runs, handles several responses | Closest off-the-shelf benchmark. Can start from as few as 2 runs or messy historical data |
| Fusion QbD (S-Matrix) | Commercial AQbD software for chromatography | No, DoE-based. Builds empirical models, MODR and robustness simulation | Industry-standard comparison. Plans runs up front rather than learning between runs. Has a peptide case study |
| Bourne Group HPLC GUI (Leeds) | Academic, open-source MATLAB | Yes. Closed-loop on the HPLC: writes the method, analyses the chromatogram, picks the next run | Proof that BO works for HPLC. Published with Pfizer |
| DryLab / ChromSword / ACD LC Simulator | Retention modelling | No, theory-based | Separate method family, covered in the Foundations deck |
| BoTorch / bayesian-optimization (Python) | Open-source libraries | Yes, it is the engine | What AAP would be built on |

Space-filling design is used twice   inside BO software

Where AAP fits

Initial runs
LHS or Sobol spreads the first experiments, so the GP gets a fair first map

Candidate pool
Each round, thousands of spread-out virtual settings are scored by the GP; the best few are run

vs Fusion QbD – plans all runs up front; AAP learns after every batch

vs JMP Pro – general-purpose BO; AAP is HPLC-specific: ATP, Rs and tailing limits, robustness handoff

vs Bourne GUI – proves closed-loop BO works, but a research prototype, not a validated GxP tool

Takeaway : benchmark AAP against JMP Pro for what BO software should do, and justify it against Fusion QbD as the incumbent

**Speaker notes:**

Space-filling design is used twice inside BO software: for initial runs and for the candidate pool each round. JMP Pro 19 is the closest off-the-shelf benchmark; Fusion QbD is the DoE-based incumbent; the Bourne Group HPLC GUI proves closed-loop BO works for HPLC; retention-modelling tools are a separate family; BoTorch is the engine AAP would be built on. [Sources] JMP Pro 19 documentation; S-Matrix Fusion QbD; Bourne Group, University of Leeds.

---

---

## Appendix C · Important Statistical Test Methods for HPLC Method Optimization (shared, verbatim)

Previewing Important_Test_Methods_HPLC_Optimization.md
Important Statistical Test Methods for HPLC Method Optimization
Context: AAP Bayesian Method Optimization module Running example: pH, column temperature and gradient time (tG), optimizing resolution (Rs) of the critical pair API vs Impurity A, target Rs ≥ 2.0

Example numbers are illustrative and come from the worked examples in the deck. They are not real data.

1. Where test methods fit
Step	What it does	Example
Experimental design strategy	Decides which experiments to run	OFAT, full factorial, fractional factorial, CCD / Box–Behnken, Bayesian optimization
Statistical test methods	Check what the results mean	ANOVA, lack-of-fit, R², desirability
A design gives you data. A test method tells you whether an effect is real, whether the model can be trusted, and whether the method will work reliably.

2. Overview: the important test methods
#	Test method	Question it answers	Used at stage	What you want
1	ANOVA	Is this factor's effect real, or just noise?	Screening, optimization	p < 0.05 for terms you keep
2	Effect confidence intervals (t-based)	How big is the effect, and how sure are we?	Factorial designs	Interval does not include 0
3	Half-normal plot	Which effects stand out when there are no replicates?	Fractional factorial, screening	Important effects lie well off the line
4	R², adjusted R², predicted R² (Q²)	How well does the model explain and predict the data?	RSM, any model	High; adjusted and predicted R² close together
5	Lack-of-fit test	Is the model the wrong shape?	RSM (needs replicated centre points)	Not significant (p > 0.05)
6	Residual diagnostics	Are the model's assumptions met?	Any regression or ANOVA	Random scatter, no patterns
7	Confirmation runs	Does the predicted optimum work in the lab?	After optimization	Measured result within the prediction interval
8	Desirability function	Which setting best balances several goals?	Multi-response optimization	Overall D as close to 1 as possible
9	Probability-based MODR (Monte Carlo / Bayesian)	Where will the method pass reliably?	Defining the MODR	High probability of meeting all criteria, e.g. ≥ 90%
10	Gaussian process model checks	Can the Bayesian model be trusted?	Bayesian optimization	Good predictions on unseen runs; realistic uncertainty
11	Robustness effect analysis	Do small deliberate changes affect the method?	Robustness (Plackett–Burman / fractional)	No significant effects within the tested ranges
12	ICH Q2(R2) validation statistics	Is the final method fit for purpose?	Validation	Meets the predefined acceptance criteria
3. Is the effect real?
3.1 ANOVA (Analysis of Variance)
What it does: Splits the total variation in a response (e.g. Rs) into:

the part explained by each factor or interaction, and
the part left over: random noise (error).
The key ratio:

F
=
M
S
effect
M
S
error

MS (mean square) = sum of squares ÷ degrees of freedom.
A large F means the effect is much bigger than the noise.
The p-value converts F into a probability. p < 0.05 usually means the effect is real.
From our full factorial (8 runs): for a 2-level design, the sum of squares for an effect is 
S
S
=
N
×
(
effect
/
2
)
2
, with N = 8.

Source	Effect	Sum of squares	Read as
pH × Temp	+0.55	0.605	Largest source of variation
pH	+0.45	0.405	
tG	+0.40	0.320	
Temp	+0.35	0.245	
To get F and p-values you also need an estimate of noise. It comes from replicates or repeated centre points, e.g. injecting pH 3.5, 35 °C, tG 20 min three times.

Assumptions:

An underlying model is assumed.
The error variance is constant.
The errors are normally distributed.
Check these with residual diagnostics (Section 4.3).

Limitation: ANOVA needs a planned design. It can't be applied cleanly to OFAT data, and Bayesian optimization doesn't produce a classical ANOVA table.

3.2 Confidence intervals for effects (t-based)
What it does: Puts an uncertainty range around each effect.

For a 2-level factorial:

s
d
(
effect
)
=
2
σ
n

where σ is the run-to-run noise and n is the total number of runs.

95% interval: effect ± t × sd(effect).
If the interval does not include zero, the effect is significant.
More runs or less noise give narrower intervals, so smaller effects can be trusted.
3.3 Half-normal plot
When to use: Unreplicated screening designs (most fractional factorials), where there's no direct noise estimate.

How it works:

Sort the absolute effects from smallest to largest.
Plot them against half-normal quantiles.
Unimportant effects (noise) fall on a straight line near zero.
Important effects sit well off the line.
Our 6-factor screening example: pH, Temp, tG and the %B / pH × Temp column stand out; flow and buffer concentration sit on the line.

4. Can the model be trusted?
4.1 R², adjusted R² and predicted R² (Q²)
Statistic	Meaning	Watch for
R²	Share of variation the model explains	Always rises when terms are added, even useless ones
Adjusted R²	R² penalised for extra terms	Should be close to R²
Predicted R² (Q²)	How well the model predicts runs it didn't see	Commonly expected within ~0.2 of adjusted R²; a big gap means overfitting
4.2 Lack-of-fit test
Question: Is the model's shape wrong? For example, is a straight-line model being used where the real response is curved?

How it works: It compares two kinds of error:

Model error: how far the data sit from the fitted model.
Pure error: spread among replicated runs, usually repeated centre points.
If model error is much larger than pure error, the model is missing something, such as curvature or an interaction.

What you want: lack-of-fit not significant (p > 0.05).

Why centre points matter: they're the only replicated runs, so they supply the pure error this test needs.

4.3 Residual diagnostics
Residual = measured value − model prediction.

Plot	Checks	Bad sign
Residuals vs predicted	Constant variance	Funnel shape (spread grows with the response)
Normal probability plot	Normal errors	Points curving away from the line
Residuals vs run order	Drift during the day	Trend over time (e.g. column ageing, buffer drift)
Tip: randomising the run order protects against drift being mistaken for a factor effect.

4.4 Confirmation runs
What it is: Run the predicted optimum in the lab, usually in replicate.

Pass: measured Rs, run time and tailing fall within the model's prediction interval.

This is the final practical check that the model reflects reality.

5. Combining goals and defining the operating region
5.1 Desirability function (Derringer–Suich)
Problem: We want high Rs, a short run time and acceptable tailing at the same time.

How it works:

Score each response from 0 (unacceptable) to 1 (ideal).
Combine the scores with the geometric mean:
D
=
(
d
R
s
×
d
t
i
m
e
×
d
t
a
i
l
i
n
g
)
1
/
3

Search for the settings with the highest D.
Key property: if any single response scores 0, D = 0. A very short run can't compensate for failed resolution.

5.2 Probability-based MODR (Monte Carlo / Bayesian predictive)
MODR (Method Operable Design Region): combined ranges of two or more method parameters within which the method is shown to be fit for purpose. Under ICH Q14, moving within an approved MODR doesn't require regulatory notification.

Basic approach: shade the region where the average prediction meets every criterion.

Better approach:

Simulate the model's uncertainty thousands of times (Monte Carlo), or use the Bayesian predictive distribution.
Keep only the region where the probability of meeting all criteria together is high, e.g. ≥ 90%.
Why: a point where the average just passes may fail half the time in routine use. The probability-based region builds in a margin of safety, and it fits naturally with the Bayesian app.

6. Checks specific to Bayesian optimization
Bayesian optimization uses a Gaussian process model instead of a fixed quadratic equation, so it has its own diagnostics:

Check	Question	How
Cross-validation	Does the model predict runs it hasn't seen?	Leave one run out, predict it, and compare with the measured value
Uncertainty calibration	Are the stated uncertainty bands realistic?	About 95% of measured values should fall inside the 95% bands
Convergence	Has the search stopped improving?	Best result found vs number of runs levels off
Pareto front review (multi-objective)	What are the best trade-offs?	Plot resolution against run time and pick a point that meets the ATP
Note: Bayesian optimization finds the optimum efficiently but doesn't give a clean effects table. Classical tests (ANOVA, robustness) are still used afterwards to justify the MODR and robustness.

7. Robustness testing
Definition (ICH): a measure of a method's capacity to remain unaffected by small but deliberate variations in method parameters.

Design: Plackett–Burman or a fractional factorial with narrow ranges, e.g. pH ±0.2, temperature ±5 °C, flow ±10%, column lot, wavelength.

Analysis:

Calculate each factor's effect, the same way as in a factorial.
Estimate error from dummy factors (unused design columns), replicates or intermediate-precision data.
Judge significance graphically (half-normal plot) or statistically (t-test on effects).
Outcome:

No significant effects means the method is robust within the tested ranges.
Significant factors become tightly controlled parameters.
Results are used to set system suitability limits, e.g. a minimum Rs for the critical pair.
8. Method validation statistics (ICH Q2(R2))
After optimization and robustness, the final method is validated. Acceptance criteria are predefined per method and phase.

Characteristic	What it shows	Typical statistic
Specificity	Analyte measured without interference	Resolution from nearest peaks; peak purity
Linearity	Response is proportional to concentration	Linear regression: slope, intercept, correlation, residuals
Range	Interval where linearity, accuracy and precision hold	Defined by the above results
Accuracy	Closeness to the true value	% recovery
Precision	Closeness of repeated results	% RSD (repeatability, intermediate precision)
LOD / LOQ	Smallest amount detected / quantified	Signal-to-noise, or SD of response ÷ slope
Robustness	Reliability under small changes	Section 7
9. Which test at which stage
Stage	Design	Key tests
1. Define the goal	—	ATP sets the criteria every test is judged against
2. Screen	Fractional factorial / Plackett–Burman	Half-normal plot, ANOVA, effect intervals
3. Optimize	Bayesian optimization, or CCD / Box–Behnken	GP checks, or R² / Q² / lack-of-fit / residuals; desirability
4. Confirm	Confirmation runs	Prediction interval check
5. Define MODR	Model from stage 3	Monte Carlo / Bayesian probability of success
6. Robustness	Plackett–Burman (narrow ranges)	Effect analysis with dummy factors; system suitability limits
7. Validate	ICH Q2(R2) protocol	Linearity, accuracy, precision, LOD/LOQ
Sources
NIST/SEMATECH e-Handbook, Statistical significance and ANOVA: https://www.itl.nist.gov/div898/handbook/pri/section5/pri5971.htm
NIST, Multiple response: the desirability approach (Derringer–Suich): https://www.itl.nist.gov/div898/handbook/pri/section5/pri5522.htm
Vander Heyden et al., Guidance for robustness/ruggedness tests in method validation: https://fabi.research.vub.be/sites/default/files/2021-07/robustness_tests.pdf
Lebrun et al., A Bayesian Design Space for analytical methods (J. Biopharm. Stat. 2013): https://orbi.uliege.be/handle/2268/128222
Passerine & Breitkreitz, DoE and data treatment in the AQbD framework (Molecules 2024): https://www.mdpi.com/1420-3049/29/24/6057
ICH Q14 Analytical Procedure Development: https://database.ich.org/sites/default/files/ICH_Q14_Guideline_2023_1116.pdf
Frazier, A Tutorial on Bayesian Optimization (2018): https://arxiv.org/abs/1807.02811
Rasmussen & Williams, Gaussian Processes for Machine Learning: https://mlg.eng.cam.ac.uk/pub/pdf/RasWil06.pdf
Box–Behnken design in HPLC optimization (Scientific Reports 2019): https://www.nature.com/articles/s41598-019-55761-z
