# Choosing the First Runs for Bayesian HPLC Method Optimization

## Instructions for the deck generator (read first)

Use this file with the reference deck `AAP_SpaceFilling_Design` (PowerPoint). Build one slide for each `## Slide N`.

**Look and layout**
- Copy the reference deck's slide master, colours, fonts, header band ("Advanced Analytical Program · Bayesian Method Optimization") and footer style. Widescreen 16:9.
- One message per slide: the **title** line is the message, the **subtitle** line supports it.
- Follow any `Layout:` line. Otherwise put the visual on the left and 3 – 4 short bullets on the right.
- Keep on-slide text short. Detail goes in the speaker notes.

**Charts and images**
- Build every `Chart:` block as a native, editable PowerPoint chart from its data table.
- Use only PowerPoint icons, Microsoft 365 stock images (captioned "Image: Microsoft 365 stock [27]") and diagrams drawn as shapes. Never copy figures or photos from papers or websites.

**Citation rule (mandatory)**
- Every number and claim carries a source. Each slide ends with a small `Sources:` footer.
- `[1]–[27]` are listed on the last slide. Do not add any number, claim or source that is not in this file.
- Example values marked "illustrative" are teaching examples, not data.

---

## Slide 1

Advanced Analytical Program  ·  Bayesian Method Optimization

Choosing the First Runs for Bayesian HPLC Method Optimization

All inputs continuous → Latin hypercube (LHS). Any categorical input or blocked combination → fast flexible filling (FFF).

Layout: title slide from the reference master. Background: Microsoft 365 stock image of an HPLC instrument, darkened, captioned "Image: Microsoft 365 stock [27]".

Sources: [27]

**Speaker notes:**

This deck explains how the first runs of a Bayesian HPLC method optimization are chosen, and why. Our rule is simple: if every input is continuous, such as pH, organic percentage or temperature, we use a Latin hypercube; if any input is a choice from a list, such as the column, or if some combinations of settings are not allowed, we use fast flexible filling. Every claim is backed by a published source.

---

## Slide 2

The Process in Two Stages

First look around, then learn and aim

Layout: two large boxes left to right with an arrow. Box 1 "Stage 1 · Look around (DOE)": icon of scattered dots. Box 2 "Stage 2 · Learn and aim (Bayesian optimization)": icon of a loop. Under each box, the bullets below.

Stage 1 · Look around   a few starting runs spread across the input ranges, chosen before any result is known (the DOE)

Stage 2 · Learn and aim   a model learns from every result and proposes the next run, one run at a time [1]

Stop   when the method meets its targets or the run budget is used

The DOE only sets the first picture; after that, every run is chosen from everything learned so far [1]

Sources: [1]

**Speaker notes:**

Bayesian optimization has two stages. In the first, we know nothing yet, so we spread a few runs across the ranges to get a first picture: that is the design of experiments, or DOE. In the second, a model learns from every result and proposes the next run, again and again, until the method is good enough. This deck is about the first stage: which DOE to use, and how many starting runs.

---

## Slide 3

How the Bayesian Loop Works

A model of the results plus a rule for choosing the next run

Layout: loop diagram drawn with shapes: "Starting runs (DOE)" → "Model: prediction + uncertainty for every setting" → "Choose next run (Expected Improvement)" → "Run it, add the result" → back to "Model".

The model   a Gaussian process predicts the result at every untested setting and says how uncertain it is [1]

The rule   Expected Improvement picks the run most likely to beat the best result so far, balancing "probably good" against "still unknown" [1]

Categorical inputs such as the column are handled with a mixed model for continuous and categorical inputs [2]

Sources: [1, 2]

**Speaker notes:**

The model, usually a Gaussian process, draws a map of the expected result over all settings, together with how sure it is at each point. The rule, Expected Improvement, then picks the setting most likely to improve on the best result so far. Sometimes that is a spot the map says is good; sometimes it is a spot nobody has looked at yet. Each new result redraws the map.

---

## Slide 4

What Makes a Good Start

Spread out, a little away from the edges, and small

Layout: three icon cards in a row.

| Card | Principle | Why | Source |
|---|---|---|---|
| Spread | Cover every input across its whole range | The model needs a first picture of the whole space | [3, 4] |
| Away from the edges | Do not spend starting runs on corners | Bayesian optimization already tends to explore corners and faces before the interior; starting runs there add little new information (our reading of [9]) | [9] |
| Small | Few starting runs, so most of the budget is left for the model | Small starting designs are preferable; total runs are U-shaped in the number of starting runs | [8, 9, 10] |

Sources: [3, 4, 8, 9, 10]

**Speaker notes:**

Three principles make a good start. First, spread: every input should be tried across its whole range, so the model's first picture covers everything. Second, avoid the corners: Cheon and colleagues showed that Bayesian optimization itself tends to visit corners early, so starting runs placed there add little. Third, keep the start small: several studies found small starting designs work best, because every starting run is a run the model cannot choose.

---

## Slide 5

Our Rule: LHS or FFF

Decided by the type of inputs and by blocked combinations

Layout: decision-flow diagram drawn with shapes. Diamond 1 "Are all inputs continuous?" → "No (at least one categorical input)" arrow to box "Fast flexible filling (FFF)"; "Yes" arrow to diamond 2 "Any blocked combinations?" → "Yes" arrow to the same FFF box; "No" arrow to box "Latin hypercube (LHS)". Under each box, two short lines from the table.

| | LHS | FFF |
|---|---|---|
| Use when | All inputs are continuous (pH, organic %, temperature, gradient time) and every combination is allowed | At least one input is a choice from a list (column, organic solvent, buffer type), or some combinations are blocked (e.g. high pH with high temperature) |
| How it works | Slices each range and uses every slice once | Clusters a dense cloud of random points and uses the cluster centres |
| Strength | Every input covered across its full range with very few runs | Even, interior coverage with any run count; handles categorical inputs and runs only inside the allowed region |
| Limitation | Slices the full ranges, so it can place a run inside a blocked combination | Not a Latin hypercube: each input is not guaranteed one run per slice |
| Source | McKay et al. 1979 [3]; Morris & Mitchell 1995 [4] | Lekivetz & Jones 2015 [6]; Lekivetz & Morgan 2019 [7] |

Why blocked combinations switch to FFF   LHS slices each full input range, so with blocked combinations it can place runs inside a blocked zone; FFF builds its runs only inside the allowed region (it was designed for non-rectangular regions), so no run is wasted [6]

Sources: [3, 4, 6, 7]

**Speaker notes:**

The rule depends on the type of inputs and on blocked combinations. If every input is a number on a scale, we use a Latin hypercube, which guarantees every input is tried across its whole range. If any input is a choice from a list, such as the column, a Latin hypercube cannot slice it, so we use fast flexible filling, which was extended specifically to handle categorical, or nominal, factors. Blocked combinations also switch to fast flexible filling. A Latin hypercube slices the full range of every input, so it can put a run where, say, high pH meets high temperature. Fast flexible filling builds its runs only inside the allowed region, because it was designed for non-rectangular regions, so no starting run is wasted on a blocked combination.

---

## Slide 6

LHS in Practice: An Example

3 continuous inputs, 4 starting runs (illustrative numbers)

Layout: left, three horizontal bars (one per input) each cut into 4 slices with the slice midpoints marked. Right, the run table. Arrow between them labelled "shuffle and pair".

Step 1   cut each range into 4 equal slices and take the middle of each slice [3, 4]

| Input | Range | Slice middles |
|---|---|---|
| pH | 2.5 – 7.5 | 3.1, 4.4, 5.6, 6.9 |
| Organic % | 30 – 70 | 35, 45, 55, 65 |
| Temperature °C | 25 – 45 | 27.5, 32.5, 37.5, 42.5 |

Step 2   shuffle each list and pair them up, so every slice of every input is used exactly once [3]

| Run | pH | Organic % | Temp °C |
|---|---|---|---|
| 1 | 3.1 | 55 | 42.5 |
| 2 | 4.4 | 35 | 32.5 |
| 3 | 5.6 | 65 | 27.5 |
| 4 | 6.9 | 45 | 37.5 |

Result   4 runs, and every input has been tried across its whole range

Sources: [3, 4]

**Speaker notes:**

Here is a Latin hypercube with four runs. Each range is cut into four slices, and we take the middle of each slice. Then each list is shuffled and the lists are paired row by row, so each slice of each input is used exactly once. With only four runs, pH, organic percentage and temperature have each been tried at four well-spread levels. The numbers are illustrative.

---

## Slide 7

Which LHS? Centred Maximin LHS

Well spread, and away from the edges by construction

Layout: left, two small scatter sketches drawn with dots in a square: "Plain LHS" (two points close together) and "Centred maximin LHS" (points evenly spread, none on the edges). Right, the table.

| LHS variant | What it adds | Why we did or did not choose it | Source |
|---|---|---|---|
| Plain LHS | Random point inside each slice | Two runs can end up close together | [3] |
| **Centred maximin LHS (chosen)** | Points at slice middles; among all LHS, picks the one whose closest two runs are farthest apart | Best spread; the outermost runs sit half a slice inside each bound (12.5% of the range with 4 runs), so no run is on a corner | [4] |
| MaxPro LHS | Also spreads well when only some inputs matter | Good alternative; more complex to explain | [5] |
| Sobol / Halton sequences | Low-discrepancy number sequences | Not LHS; Halton was preferred for small starts in one benchmark | [8, 21, 22] |

Available in software   e.g. the "centermaximin" criterion of the pyDOE3 Python package [26]

Sources: [3, 4, 5, 8, 21, 22, 26]

**Speaker notes:**

Among the Latin hypercube variants we choose the centred maximin version. Maximin means that, among all possible Latin hypercubes, we take the one whose two closest runs are as far apart as possible, which gives the best spread. Centred means each run sits in the middle of its slice, so the outermost runs are always half a slice away from the bounds: with four runs, 12.5% of the range inside each edge. That matches the "away from the edges" principle without any extra rule. MaxPro is a good alternative, and Halton sequences did well in one benchmark, but centred maximin is the simplest to explain and widely available.

---

## Slide 8

FFF in Practice: An Example

2 continuous inputs + 1 column choice (4 columns), 4 starting runs (illustrative)

Layout: left, a square (pH × organic %) filled with many faint grey dots, divided into 4 coloured clusters with a large dot at each cluster centre. Right, the run table.

How FFF builds the runs [6, 7]

1. Scatter thousands of random points over the continuous inputs

2. Group them into as many clusters as there are runs (here 4)

3. Use each cluster's centre as a run, and share the column options out across the runs

| Run | pH | Organic % | Column |
|---|---|---|---|
| 1 | 3.7 | 40 | A |
| 2 | 6.3 | 41 | B |
| 3 | 3.8 | 60 | C |
| 4 | 6.2 | 59 | D |

With 4 runs and 4 columns, every column is tried once; with fewer runs than columns, some columns are not seen in the start

Sources: [6, 7]

**Speaker notes:**

Fast flexible filling works differently. The computer scatters thousands of random points over the continuous inputs, groups them into as many clusters as we want runs, and uses each cluster's centre as a run. Because centres sit inside their clusters, the runs land evenly and away from the corners. The categorical choice, here the column, is shared out across the runs. If we want every column tried in the start, we need at least as many starting runs as columns. The numbers are illustrative.

---

## Slide 9

How Many Starting Runs?

What the sources recommend, converted to runs per input

Chart: dot chart. X axis: "Starting runs per input". One row per source.

| Source | Starting runs | Inputs | Runs per input | Context | Ref |
|---|---|---|---|---|---|
| Dixon et al. 2024 (HPLC) | 7 LHS | 3 continuous | 2.3 | Real HPLC, from scratch | [16] |
| Taylor et al. 2023 | 16 LHS | 2 categorical + 3 continuous | 3.2 | Real flow reactor, from scratch | [17] |
| Ax default | 2 × inputs, at least 5, at most 1/5 of total runs | any | 2 | Software default | [12] |
| SMAC3 default | 10 per input, at most 25% of total runs | any | 10 (capped) | Software default, large budgets | [15] |
| Loeppky et al. 2009 | 10 per input | any | 10 | Building an accurate map of the whole space | [11] |
| Cheon et al. 2026 | Best ≈ 3 (4 inputs); 16 (3 inputs) | 4 / 3 | 0.75 / 5.3 | Best count is problem-dependent; total cost U-shaped | [9] |
| scikit-optimize, Optuna defaults | 10 starting runs | any | – | Software defaults | [13, 14] |

Typical for small budgets   about 2 – 3 runs per input in real from-scratch studies [16, 17]; 2 per input in Ax [12]

Maximum   no more than 20 – 25% of the total budget (Ax, SMAC3) [12, 15]; 10 per input only when the goal is a full map [11]

Too few or too many both waste runs (U-shaped total cost) [9]; small starts are preferable [8, 10]

FFF with a categorical input   at least one starting run per option if every option should be seen (slide 8) [6, 7]

Sources: [6 – 17]

**Speaker notes:**

How many starting runs? Real HPLC and reaction studies that started from scratch used about two to three runs per input. Ax, Meta's optimization library, uses two per input with a minimum of five. The classic ten-per-input rule is meant for mapping the whole space, not for finding the best setting quickly, and software caps the start at a fifth to a quarter of the total budget. Cheon and colleagues show that both too few and too many starting runs cost extra runs overall, and the best number depends on the problem.

---

## Slide 10

Why Not Classic DOE Designs?

Response-surface designs need many runs before the optimizer even starts

Layout: table on the left; on the right a bar chart of the "Example, 3 inputs" column, with a dashed line at 4 runs labelled "small start".

| DOE | Minimum runs (k continuous inputs) | Example, 3 inputs | Source |
|---|---|---|---|
| Latin hypercube | Any n ≥ 2 | 2 | [3] |
| FFF | Any n | any | [6] |
| 2-level full factorial | 2ᵏ | 8 | [20] |
| Plackett–Burman | Multiples of 4, at least k + 1 | 12 | [23] |
| Definitive screening | 2k + 1 (k even) or 2k + 3 (k odd) | 9 | [24] |
| Doehlert | k² + k + 1 | 13 | [25] |
| Central composite | 2ᵏ + 2k + 1 (one centre run) | 15 | [20] |
| Box–Behnken | Needs k ≥ 3; 15 runs for k = 3 | 15 | [20] |

Classic designs are built to fit a quadratic model and use corners and faces [20]; LHS and FFF fit a small budget and keep runs spread [3, 6]

Counts are for continuous inputs; adding a categorical input multiplies classic designs (e.g. a 2² factorial on pH and organic % crossed with 4 columns = 16 runs) [20]

Sources: [3, 6, 20, 23, 24, 25]

**Speaker notes:**

Classic designs such as factorials, central composite and Box–Behnken are excellent for fitting a quadratic model and running ANOVA, but they need 8 to 15 runs for three continuous inputs before the optimizer starts, and they put most runs on corners and faces. With a categorical input such as the column, they multiply further. Latin hypercube and fast flexible filling work with any number of runs, which is why they are the usual starting designs for Bayesian optimization.

---

## Slide 11

What Real Studies Achieved

Published results, read from the original papers

Layout: full-width table; one-line takeaway banner underneath.

| Study | System | Starting runs | Runs to the result | Reported result | Extra knowledge used |
|---|---|---|---|---|---|
| Dixon et al. 2024 [16] | HPLC, 7 compounds, 3 continuous inputs | 7 LHS | 12, 19 and 9 (average 13) incl. starting runs | All 7 peaks, critical Rs ≥ 2, last peak ≤ 6 min | None |
| Dixon et al. 2024 [16] | HPLC, 11 compounds | 7 LHS | Average 29; one repeat needed 68 | Rs ≥ 2 not reachable in the design space; criteria relaxed to Rs ≥ 1.5 | None |
| Taylor et al. 2023 [17] | Flow reactor: 2 categorical + 3 continuous | 16 LHS | 23 total (from scratch) | 74.6% yield | None |
| Taylor et al. 2023 [17] | Same reaction class, new substrate | None (reused 2 earlier campaigns) | 5 total | 98% yield | Data from 2 earlier campaigns |
| Bos et al. 2022, AutoLC [18] | LC–MS / LC-DAD, closed loop | 3 scouting gradients | 4 – 10 iterations incl. scouting | Optimum of a resolution + time objective | Retention model + peak tracking |
| Ramos et al. 2023, BO-ICL [19] | Catalyst choice from 3,700 candidates | – | 6 experiments | CO yield over 20%, approaching the thermodynamic maximum | Pretrained language model |

LHS starts are the norm in real studies [16, 17]; the fastest results added knowledge such as earlier data [17, 18, 19]

Sources: [16, 17, 18, 19]

**Speaker notes:**

Real studies confirm the approach. Dixon and colleagues started HPLC optimization with seven Latin hypercube runs and met all their criteria after 13 runs on average. Taylor and colleagues started from 16 Latin hypercube runs and needed 23 in total, but only five when they could reuse data from two earlier campaigns. The fastest results always added knowledge, which is worth remembering once our own historical data are available.

---

## Slide 12

Summary: How We Choose the First Runs

Four decisions

Layout: four rows, each with an icon, a bold decision and its source tags.

| Icon | Decision | Our choice | Sources |
|---|---|---|---|
| Ruler | All inputs continuous, no blocked combinations | Centred maximin Latin hypercube | [3, 4] |
| List | Any categorical input, or any blocked combination | Fast flexible filling, runs only inside the allowed region, every option seen at least once if the run count allows | [6, 7] |
| Counter | Number of starting runs | Small: about 1 – 3 per input, and no more than a quarter of the budget | [8 – 12, 15, 16] |
| Loop | After the start | Bayesian loop: Gaussian process + Expected Improvement, one run at a time | [1, 2] |

Sources: [1 – 4, 6 – 12, 15, 16]

**Speaker notes:**

To summarise: if every input is continuous and every combination is allowed, we start with a centred maximin Latin hypercube; if any input is categorical or any combination is blocked, we start with fast flexible filling. We keep the start small, about one to three runs per input and no more than a quarter of the budget, and then hand over to the Bayesian loop.

---

## Slide 13

Next Steps

From rule to practice

Layout: three chevrons left to right with icons.

Step 1   build the LHS / FFF choice into the starting-design screen of the card

Step 2   check the rule on real data: Dixon et al. 2024 runs [16] and IPDO historical campaigns

Step 3   reuse past campaigns once available, the largest published saving (23 → 5 runs) [17]

Sources: [16, 17]

**Speaker notes:**

Next, we build this rule into the starting-design screen, check it against real data such as the published Dixon dataset and IPDO's own campaigns, and plan to reuse past campaigns once we have them, because that gave the biggest saving in the literature.

---

## Slide 14

References

Every published number in this deck was checked against the original paper or official document

Layout: two-column small text.

[1] Jones, D. R., Schonlau, M., Welch, W. J. Efficient global optimization of expensive black-box functions. J. Global Optim. 13, 455–492 (1998)

[2] Balandat, M. et al. BoTorch: a framework for efficient Monte-Carlo Bayesian optimization. NeurIPS (2020). arxiv.org/abs/1910.06403

[3] McKay, M. D., Beckman, R. J., Conover, W. J. A comparison of three methods for selecting values of input variables in the analysis of output from a computer code. Technometrics 21, 239–245 (1979)

[4] Morris, M. D., Mitchell, T. J. Exploratory designs for computational experiments. J. Stat. Plan. Inference 43, 381–402 (1995)

[5] Joseph, V. R., Gul, E., Ba, S. Maximum projection designs for computer experiments. Biometrika 102, 371–380 (2015)

[6] Lekivetz, R., Jones, B. Fast flexible space-filling designs for nonrectangular regions. Qual. Reliab. Eng. Int. 31, 829–837 (2015)

[7] Lekivetz, R., Morgan, J. Fast flexible space-filling designs with nominal factors for nonrectangular regions. Qual. Reliab. Eng. Int. 35, 677–684 (2019)

[8] Bossek, J., Doerr, C., Kerschke, P. Initial design strategies and their effects on sequential model-based optimization. GECCO 2020. arxiv.org/abs/2003.13826

[9] Cheon, M., Odgers, J., Koh, D.-Y., Tsay, C. How many initial points does Bayesian optimization need? arXiv 2607.04356 (2026)

[10] Le Riche, R., Picheny, V. Revisiting Bayesian optimization in the light of the COCO benchmark. Struct. Multidiscip. Optim. (2021). arxiv.org/abs/2103.16649

[11] Loeppky, J. L., Sacks, J., Welch, W. J. Choosing the sample size of a computer experiment: a practical guide. Technometrics 51, 366–376 (2009)

[12] Ax (Meta), source code: calculate_num_initialization_trials, ax/generation_strategy/dispatch_utils.py. github.com/facebook/Ax

[13] scikit-optimize documentation: gp_minimize (n_initial_points = 10)

[14] Optuna documentation: TPESampler (n_startup_trials = 10)

[15] SMAC3 source code: HyperparameterOptimizationFacade.get_initial_design (n_configs_per_hyperparameter = 10, max_ratio = 0.25). github.com/automl/SMAC3

[16] Dixon, T. M., Williams, J., Besenhard, M. et al. Operator-free HPLC automated method development guided by Bayesian optimization. Digital Discovery 3, 1591–1601 (2024)

[17] Taylor, C. J., Felton, K. C., Wigh, D. et al. Accelerated chemical reaction optimization using multi-task learning. ACS Cent. Sci. 9, 957–968 (2023). doi.org/10.1021/acscentsci.3c00050

[18] Bos, T. S., Boelrijk, J., Molenaar, S. R. A. et al. Chemometric strategies for fully automated interpretive method development in liquid chromatography. Anal. Chem. 94, 16060–16068 (2022). doi.org/10.1021/acs.analchem.2c03160



[19] Ramos, M. C., Michtavy, S. S., Porosoff, M. D., White, A. D. Bayesian optimization of catalysis with in-context learning. arXiv 2304.05341 (v2, 2025)

[20] NIST/SEMATECH e-Handbook of Statistical Methods, section 5.3. itl.nist.gov/div898/handbook

[21] SciPy documentation: scipy.stats.qmc.Sobol

[22] Halton, J. H. Numer. Math. 2, 84–90 (1960); Hammersley, J. M. Ann. N. Y. Acad. Sci. 86, 844–874 (1960)

[23] Plackett, R. L., Burman, J. P. The design of optimum multifactorial experiments. Biometrika 33, 305–325 (1946)

[24] Jones, B., Nachtsheim, C. J. A class of three-level designs for definitive screening in the presence of second-order effects. J. Qual. Technol. 43, 1–15 (2011)

[25] Doehlert, D. H. Uniform shell designs. J. R. Stat. Soc. C 19, 231–239 (1970)

[26] pyDOE3 documentation: lhs(), criterion "centermaximin"


[27] Microsoft 365 stock images and icons, used under the Microsoft 365 licence

**Speaker notes:**

The Dixon, Taylor, Bos and Ramos papers are in the `papers/` folder or the project notes. All other sources are standard references or official documentation.
