<!-- made by Akshay Agrawal, intern at DRL -->
# HPLC method optimization: what exists, what works, and what it means for our card

Web research, 25 Nov 2026. It answers one question before backend work starts: **is a space-filling start plus Bayesian optimization (our plan) enough, or are we missing retention modelling, peak tracking, or a tool that already does this?**

**How to read the sources:** vendor claims are marked as vendor claims. Peer-reviewed results are marked. Nothing from our withdrawn October simulations is used.

---

## 0. Verdict

1. **The start (LHS / FFF) is fine. It is not the problem.**
   - The choice of starting design changes results only a little. Space-filling beats random by about 1.4–2 iterations, and LHS ≈ Sobol [S1, S2, S3].
   - FFF is the standard choice for categorical inputs plus blocked regions [S4].
2. **There are three ways to optimize an HPLC method, and our plan uses only one** (black-box Bayesian optimization):
   - **Retention modelling** (DryLab, ACD, ChromSword, Fusion, AutoLC) is the established pharma route and needs fewer runs per column.
   - **Statistical DoE** (Fusion, LabSolutions MD, JMP, the Active Experimentation card) needs more runs but gives a MODR.
   - **Hybrids** (retention model + Bayesian optimization, or mechanistic + data-driven) are the newest and most efficient in tests.
3. **The one direct comparison on the same system:** "retention modeling was found to be more efficient **while depending on peak tracking**, whereas Bayesian optimization was more flexible but limited in scalability" (Bos et al. 2022, AutoLC [P1]). Both reached the optimum within 4–10 iterations.
4. **So yes, we are missing something, but it is a data question first, not a model question.** Retention modelling (or a hybrid) only works if every run gives a **peak table with peak identities** (which peak is which).
   - If DRL's Empower exports give that, a hybrid is the strongest v2.
   - If they don't, our plan (Bayesian optimization on the reported responses) is the right v1, and retention modelling waits.
5. **Biggest business question:** commercial tools already do retention modelling with Empower links and peak tracking (DryLab, Fusion QbD, ACD AutoChrom, ChromSword). **If DRL already licenses one, we should feed it or wrap it, not rebuild it** (the internal AI said the same).
6. **What to do before backend coding** (section 6): three questions, plus one cheap design choice: store peak tables from day one, and make the model swappable.

---

## 1. The three approaches (plus hybrids)

| | A. Retention modelling ("interpretive") | B. Statistical DoE + response surface | C. Black-box adaptive (Bayesian optimization / AI) | D. Hybrids |
|---|---|---|---|---|
| **Idea** | Learn how each peak's retention time moves with %B, temperature and pH (known physics), then simulate any chromatogram and compute resolution | Run a fixed design (factorial, Box–Behnken, CCD), fit a formula, find a robust region | Learn the response (e.g. critical-pair resolution) directly; pick the next run where improvement is likely | Retention model or mechanistic model gives the shape; Bayesian optimization or ML chooses runs and corrects errors |
| **Runs needed** | 2 gradients for gradient time alone; ~4 for pH × temperature; **12 for gradient time × temperature × pH per column** [P2, P3, V1] | Many (e.g. Box–Behnken for 3 factors ≈ 15; more per column) | ~13 for 3 gradient knobs with a fixed column [P4]; up to ~35 on complex dye mixtures [P5] | Fewer iterations than plain Bayesian optimization in tests [P6, P7] |
| **Needs** | **Peak identity in every run** (UV / DAD spectra or MS); dwell volume; buffer pH measured | Statistics skills; many runs | A clear objective (score); not necessarily peak identity, but a changing critical pair makes the score jumpy | Peak tables (most hybrids) or a calibrated mechanistic model |
| **Gives** | Full predicted chromatogram, design space, in-silico robustness (e.g. 729 modelled runs in 30 s [P2]) | Effects, ANOVA, MODR | Best run, likely range, which inputs matter | Best run with fewer runs |
| **Weak spots** | Breaks if peaks are mis-tracked; pH effects less regular; one model per column | Run-heavy; assumes simple curves | Run count grows quickly with inputs; no physics | Newer, less proven in industry |
| **Maturity in pharma** | **High:** regulatory design-space submissions, many published pharma cases | **High** (QbD standard) | Emerging: Pfizer co-authored [P4]; AstraZeneca siRNA (interview) | Research stage (2022–2026) |

---

## 2. Existing applications

| Tool | Approach | What it does | Empower link | Evidence | Strength |
|---|---|---|---|---|---|
| **DryLab** (Molnár-Institute) | A | Retention model on gradient time, temperature, pH, ternary composition, buffer; 2–12 input runs; design space plus a robustness module | Imports chromatograms (AIA files) | Pharma case: API + 13 impurities, gradient time × temperature × pH = 12 runs per cube, retention error 1–3 %, ~16 h total, chosen point predicted robust [P2]; valsartan / nitrosamines (Waters note) 12 runs [V2] | Peer-reviewed but **vendor-authored**; many pharma uses |
| **ACD/Labs AutoChrom + LC Simulator** | A + screening | Column / solvent / buffer screening, peak tracking by UV or MS spectra, simulation-based optimization | **Runs experiments in Empower 2/3**; offline mode | Janssen: "80 % less method-development time" (vendor case study, self-reported) [V3] | Vendor |
| **Fusion QbD** (S-Matrix) | B (+ Rs-map modelling) | DoE designs exported as Empower sample sets; PeakTracker (UV + MS; Waters / Empower only); Monte-Carlo robustness | **Yes**, sample sets out, results in | Vendor / trade press [V4] | Vendor |
| **ChromSword Auto + AutoRobust** | A + "AI" loop | Automated scouting, gradient optimization, robustness; runs the instrument itself | Thermo Chromeleon, Agilent, Hitachi | Vendor and application notes [V5] | Vendor |
| **Shimadzu LabSolutions MD** | B + "AI gradient optimization" | Box–Behnken / CCD designs; AI loop adjusts the gradient until resolution / tailing targets are met | Shimadzu only (Nexera, i-Series) | Vendor application notes (e.g. montelukast impurities) [V6] | Vendor |
| **Agilent Method Scouting Wizard** | Screening only | Builds column × solvent × gradient × temperature screening sequences, ranks results | OpenLab ChemStation | Vendor [V7] | Vendor |
| **Waters Empower tools** | Screening + automation | Sample Set Generator, Method Developer guidance, **MS peak tracking**. AI only for peak integration (2026), not optimization | Native | Vendor [V8] | Vendor |
| **AutoLC** (Amsterdam, open source) | A and C, closed loop | LC-MS peak tracking + retention modelling or Bayesian optimization | Agilent, research setup | **Peer-reviewed:** optimum within 4–10 iterations; retention modelling more efficient but needs peak tracking [P1] | Strong |
| **Dixon / Bourne group GUI** (Leeds + Pfizer, open source, MATLAB) | C | Closed-loop Bayesian optimization of 3 gradient knobs | ChemStation | **Peer-reviewed:** ~13 runs; multi-objective better [P4] | Strong |
| **AutoLC-MTBO** (open source) | D | Multi-task Bayesian optimization: retention model + experiments | Research | **Peer-reviewed:** better optima, fewer iterations than plain Bayesian optimization (LC×LC, simulation + pesticide sample) [P6] | Medium |
| **UCL "Smart HPLC Robot" / hybrid framework** | D (mechanistic + data-driven) | Calibrates a mechanistic model while optimizing, then hands over to a data-driven model; can predict retention from structures (SMILES) | Research | 2025 conference paper; 2026 J Chrom A (in-silico cases: 4 experiments with a well-calibrated model) [P7, P8] | Early |
| **BAGO** (open source, Python) | C | Bayesian optimization of LC-MS gradients | Research | Preprint: optimal gradient within 10 analyses [P9] | Preprint |
| **QSRR / in-silico screening** (Liège, UCL, Genentech) | Prediction from structure | Predicts retention from molecular descriptors before any run; picks starting conditions | Research | Several peer-reviewed papers; accuracy limited by training data [P10, P11, P12] | Medium |
| **Column similarity (Hydrophobic Subtraction Model, USP / PQRI database)** | Column descriptors | Five numbers per column describe selectivity; ~750 columns, free | — | Peer-reviewed; selectivity error ~3 % [P13] | Strong (as descriptors) |

**What nobody has published** (searched): human-in-the-loop Bayesian optimization for HPLC with a categorical **column** plus pH / temperature / gradient time. Our exact case is not proven anywhere. It is plausible, not proven.

---

## 3. Our case, run through each approach

Our case: 3 continuous inputs (pH, temperature, gradient time) + Column (3 options); a human in the loop; results from Empower; a budget of about 8–10 runs.

| Approach | Runs it would need for our case | Fits our goal (best run)? | Main blocker |
|---|---|---|---|
| **C. Our plan:** space-filling start + Bayesian optimization on reported responses | Unknown for 3 + column. Closest data: ~13 with no column [P4]. Expect more than 10 from scratch, fewer with earlier runs | Yes | Critical pair may swap → jumpy score; column adds runs |
| **A. Retention modelling per column** (DryLab style) | 12 per column for gradient time × temperature × pH → **36 for 3 columns** (or screen the column first, then 12) | Yes, plus design space and robustness for free | **Peak identity every run**; run count across columns |
| **B. Classical DoE** | ~15+ per column | Gives a MODR (not our goal) | Run-heavy; already in the Active Experimentation card |
| **D. Hybrid:** Bayesian optimization choosing runs + retention model as the predictor | Likely the fewest | Yes | Peak tables with identities; more backend work |

**Plain reading:**
- **If peak identities are available**, D (or A for a fixed column) is clearly better than C, and it is what the pharma industry already trusts.
- **If they are not**, C is the only option of the three. It is a reasonable v1, as long as the scientist confirms the critical pair each run.

---

## 4. What to build (no goal changes)

1. **v1 (as planned): Bayesian optimization on the reported responses** (Approach C) + space-filling start + earlier runs + a critical-pair check. Works with Empower summary numbers.
2. **Design for v2 from day one** (cheap now, expensive later):
   - **Data:** store an optional **peak table per run** (peak name / ID, retention time, width, area, UV/MS match flag) next to the summary responses.
   - **Model module:** one interface (`fit` / `predict` / `suggest`) with two implementations: "response model" (v1) and "retention model" (v2, the hybrid).
   - **Columns:** keep a column table that can later hold HSM descriptors (H, S*, A, B, C), so the model can share information across columns [P13].
3. **v2: hybrid** (retention model per peak inside the Bayesian loop, following AutoLC / MTBO [P1, P6]), switched on only when peak tables are present and identities are confirmed.
4. **Don't build:** our own peak-tracking engine (Empower MS peak tracking, Fusion PeakTracker and ACD already do it [V3, V4, V8]), or our own DoE / MODR (the Active Experimentation card has it).

---

## 5. Frontend changes this implies (small, AAP look)

- **Results:** optional "Peak table" upload or paste (one row per peak per run), plus a "Confirm peak IDs / critical pair" check. This is the only new screen element that v2 needs.
- **Model & Next Runs:** a small "Model: Response model · Retention model (needs peak tables)" label, so the user knows which mode ran.
- Nothing else changes.

---

## 6. Answer these before backend coding

| # | Question | Who | Why it decides things |
|---|---|---|---|
| K1 | Does DRL license **DryLab, Fusion QbD, ACD AutoChrom or ChromSword**, and do scientists use it? | IPDO / AAP owner | If yes, integrate or feed it rather than rebuild retention modelling |
| K2 | Does a typical **Empower export** give a peak table **with peak names / IDs** (e.g. from standards, DAD or MS peak tracking), or only summary numbers? | Scientist + Empower admin | Yes → plan the hybrid (v2). No → v1 only |
| K3 | What does the **existing optimizer code** model (resolution or retention), and what are its input limits? | Backend developer | Reuse vs extend |
| K4 | How often does the critical pair **swap** between runs in real DRL projects? | Scientist (or replay of an MDR case) | How urgent peak identity is |

---

## Sources

**Peer-reviewed / preprints**
- [P1] Bos et al., Anal. Chem. 2022, AutoLC: full text in `papers/Bos2022_AutoLC_AnalChem_fulltext.xml` · [PMC9685588](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9685588/)
- [P2] Fekete, Kormány, Molnár, LCGC 2014, QbD with DryLab (API + 13 impurities, 12 runs per cube): [chromatographyonline](https://www.chromatographyonline.com/view/quality-design-pharmaceutical-analysis-using-computer-simulation-uhplc-0)
- [P3] Gagliardi et al., pH × temperature retention model from 4 runs: [record](https://bdu.siu.edu.ar/bdu/Record/I19-R120-10915-104803/Description) · den Uijl, PROMISE (two gradients, ~96 % accuracy): [PDF](https://pure.uva.nl/ws/files/54095340/2021_Den_Uijl_PROMISE.pdf) · review of retention modelling: [PMC7821232](https://pmc.ncbi.nlm.nih.gov/articles/PMC7821232)
- [P4] Dixon et al., Digital Discovery 2024 (Leeds + Pfizer): [RSC](https://pubs.rsc.org/en/content/articlelanding/2024/dd/d4dd00062e)
- [P5] Boelrijk et al., Anal. Chim. Acta 2023: [UvA](https://dare.uva.nl/id/6fd08a1b-0534-49ce-9159-6d4fc352e1e0)
- [P6] Boelrijk et al., J. Chromatogr. A 2024, multi-task BO with retention modelling: [PubMed](https://www.pubmed.gov/38749274/) · [ChemRxiv](https://chemrxiv.org/engage/chemrxiv/article-details/65cf665e66c1381729ca26ea) · [code](https://github.com/Jimbo994/AutoLC-MTBO)
- [P7] Chia et al., "Smart HPLC Robot", ESCAPE 35 (2025): [UCL](https://discovery.ucl.ac.uk/id/eprint/10210900) · 2026 hybrid framework (J. Chromatogr. A 467379): [UCL record](https://discovery.ucl.ac.uk/id/eprint/10230352/)
- [P8] LCGC interviews on the hybrid / digital twin (Nov 2026): [1](https://www.chromatographyonline.com/view/ai-ml-now-bringing-autonomous-digital-twin-workflows-into-the-laboratory) · [2](https://www.chromatographyonline.com/view/ai-ml-now-hybrid-machine-learning-for-experiment-efficient-hplc)
- [P9] BAGO, bioRxiv 2023: [PDF](https://www.biorxiv.org/content/10.1101/2023.09.08.556930.full.pdf)
- [P10] Marchetto et al., Anal. Chem. 2025, in-silico HPLC method development via ML: [PMC11983366](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11983366/)
- [P11] Van Laethem et al., Molecules 2022 (Liège + Pharmalex), QSRR in-silico screening: [PMC9735675](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9735675/)
- [P12] Genentech cross-column retention prediction (LCGC, Dec 2025): [chromatographyonline](https://www.chromatographyonline.com/view/a-novel-machine-learning-method-for-predicting-retention-time-of-small-molecule-pharmaceutical-compounds-across-reversed-phase-hplc-columns)
- [P13] Hydrophobic Subtraction Model, 20 years: [LCGC](https://www.chromatographyonline.com/view/selectivity-reversed-phase-liquid-chromatography-20-years-hydrophobic-subtraction-model) · [USP column tool](https://usp.org/node/12526)
- Kensert et al., reinforcement learning for LC method development (2024–2025): [VUB](https://researchportal.vub.be/en/publications/reinforcement-learning-for-automated-method-development-in-liquid/) · [LCGC](https://www.chromatographyonline.com/view/the-column-improving-lc-method-development-using-machine-learning)

**Starting-design evidence**
- [S1] Bossek et al., GECCO 2020: [arXiv](https://arxiv.org/pdf/2003.13826)
- [S2] Cheon et al., "How many initial points does Bayesian optimization need?" (ICML 2026): [arXiv](https://arxiv.org/html/2607.04356v1)
- [S3] mlr3mbo (no substantial effect of initial design): [arXiv](https://arxiv.org/html/2603.29730v1) · informed initialization (2025): [arXiv](https://arxiv.org/html/2510.23681)
- [S4] Lekivetz & Jones 2015, FFF: [JMP community](https://community.jmp.com/t5/Publications/Fast-Flexible-Space-Filling-Designs-for-Nonrectangular-Regions/ta-p/927796) · [JMP help](https://www.jmp.com/support/help/en/16.2/jmp/fast-flexible-filling-designs.shtml)

**Vendor material (claims not independently checked)**
- [V1] DryLab: [Molnár-Institute](https://molnar-institute.com/drylab/) · ADC 3D study (4–6 runs for 2D, 12 for 3D): [press](https://www.pharmaceutical-networking.com/molnar-institute-drylab-applied-to-determine-efficacy-and-safety-of-adc-oncology-products/)
- [V2] Waters, valsartan / nitrosamines AQbD with DryLab: [app note](https://www.waters.com/nextgen/ee/en/library/application-notes/2020/analytical-quality-by-design-based-method-development-for-the-analysis-of-valsartan-and-nitrosamines-impurities-using-uplc-ms.html)
- [V3] ACD/Labs AutoChrom: [product](http://www.acdlabs.com/products/spectrus-platform/autochrom/) · [Janssen case](https://www.acdlabs.com/resource/better-faster-method-development-at-janssen/)
- [V4] S-Matrix Fusion QbD: [LC method development](http://www.smatrix.com/fusion_lc_method_dev.html) · [PeakTracker news](https://www.chromatographytoday.com/news/lc-ms/48/s-matrix-corporation/fusion-qbdsupregsup-now-has-msuv-based-peak-tracking-and-rs-map-modeling/48671)
- [V5] ChromSword Auto: [Thermo app note](https://assets.thermofisher.com/TFS-Assets/CMD/Application-Notes/an-001193-pb-triumeq-vanquish-core-chromswordauto-an001193-na-e.pdf) · [The Analytical Scientist](https://theanalyticalscientist.com/app-notes/automated-method-development-in-accordance-with-qbd-principles)
- [V6] Shimadzu LabSolutions MD: [features](https://www.shimadzu.com/an/products/liquid-chromatography/hplc-system/mss/features.html) · [EPR article](https://www.europeanpharmaceuticalreview.com/wp-content/uploads/EPR_ApplicationArticle_12-25_GS_PDF.pdf)
- [V7] Agilent Method Scouting Wizard: [product](https://www.agilent.com/en/product/liquid-chromatography/hplc-ce-software/application-specific-software/method-scouting-wizard)
- [V8] Waters Empower method development tools: [product](https://www.waters.com/nextgen/xg/en/products/informatics-and-software/chromatography-software/empower-software-solutions/empower-method-development-tools.html) · [MS peak tracking](https://www.waters.com/nextgen/ch/de/library/application-notes/2016/streamline-method-development-with-empower-3-ms-peak-tracking.html) · [Sample Set Generator](https://www.waters.com/nextgen/id/en/library/application-notes/2024/automated-creation-of-chromatographic-methods-for-analytical-method-development-using-an-empower-sample-set-generator.html)

**Could not read** (blocked for automated fetch): the UCL 2026 hybrid paper record, and the PMC page for AutoLC (the full text was read from the local copy instead).

---

## 7. Update, 25 Nov (from the user)

- **DRL's current practice is OFAT.** K1 is answered for daily practice: no retention-modelling or DoE suite is in routine use, so the card is not competing with one. The comparison that matters is **adaptive Bayesian optimization vs OFAT**.
- **Internal practical-phase trials found Bayesian optimization successful for API cases** (before real-life implementation). This matches interview 1 (B-L74–76: "we have that code"; a colleague "has the real case… our API").
- **Consequences:**
  1. **v1 = Bayesian optimization on reported responses is the right call.** It is what was trialled. Retention modelling stays a v2 option (K2 still decides it).
  2. **OFAT results are the usual starting data,** so "Start from earlier runs" is the main entry. OFAT runs lie on lines (one factor changed at a time), so they cover the space poorly. The top-up runs should fill the gaps off those lines, and the coverage map should show that.
  3. **Measure success against OFAT:** runs, days and analyst hours to reach the target. Published support for this comparison: BO beat expert human optimization on average in efficiency and consistency (Shields 2021, with BMS).
  4. **Ask for the internal API trial data.** It is the best validation set for the backend (replay) and answers K4.
