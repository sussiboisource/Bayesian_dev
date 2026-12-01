<!-- made by Akshay Agrawal, intern at DRL -->
# Bayesian optimization in practice: what others did, and what we take from it

Web research, 18 Nov 2026. I searched for Bayesian-optimization (BO) campaigns in HPLC / LC and in pharmaceutical development, giving priority to work with pharma authors or pharma problems. Details come from the papers' abstracts, open full texts or official pages. Where I only saw a summary, the **Check** column says so. The October simulation studies are withdrawn and not used here.

**Codes:** each row has an ID (**R#**) that [INSIGHTS_T1_T2.md](../expert-input/INSIGHTS_T1_T2.md) and the lo-fi model cite. **L#** are the journey changes in that file.

---

## 0. Bottom line

1. **Pharma teams are using BO, mostly as a planner that a scientist drives.**
   - Merck KGaA built BayBE and a self-service planner on top of it for all staff (R9).
   - The Princeton / BMS work beat expert chemists on average (R5).
   - Pfizer co-authored the closest HPLC study (R1).
   - AstraZeneca is applying it to siRNA LC methods (R12).
   - The Liège group's Bayesian "probability of meeting all specs" is an established pharma analytical idea (R10).
2. **The biggest lever in the published work is prior knowledge, not the starting design.**
   - Reusing earlier campaigns, retention models or population priors cut runs sharply (R3, R7, R11).
   - That supports making "start from earlier runs" and "the current method" the main entry (L5, L6).
3. **Every successful tool keeps the human in charge and explains itself.**
   - User-set batch size, an editable search space mid-campaign, and predictions shown with uncertainty (R6).
   - An explanation per suggestion to earn trust (R15).
   - Our suggestion card with reason, edit, skip and own run (L17) follows that pattern.
4. **Published run counts come from automated, closed-loop rigs with no column choice.** About 13 runs (R1); fewer than 35 (R2); within 10 (R4).
   - I found **no published human-in-the-loop BO for HPLC with a categorical column plus 3 continuous inputs**.
   - So do not quote a run count for our case. A user-set budget (L9) and a real-case replay (plan step 5) are the honest route.
5. **"Done" needs a stop rule plus confirmation.** The guides stop on budget used, target met, or an optimum found with enough confidence. They use replicates selectively (R14, R16). Our Confirm step (L2) is how the scientist sees that confidence.

---

## 1. Evidence table

Strength: **High** = peer-reviewed, details seen. **Med** = peer-reviewed, abstract only, or a reputable official page. **Low** = interview, preprint or vendor page.

### 1a. HPLC / LC method development

| R# | Study | Pharma link | What was done | Result | Strength / check |
|---|---|---|---|---|---|
| R1 | Dixon et al., *Digital Discovery* 3, 1591 (2024), "Operator-free HPLC automated method development guided by Bayesian optimization" | Leeds with **Pfizer** co-authors; motivated by impurity methods for APIs | Closed loop; 3 continuous gradient knobs (initial %B, isocratic hold, gradient time); C18 column and temperature fixed; 7 LHS starting runs; single-objective (weighted score) vs multi-objective (Pareto) | Target typically reached in about 13 runs. Multi-objective judged more suitable: acceptance criteria can be changed afterwards **without re-running**. On an 11-compound mix the resolution target was not reachable inside the ranges and was relaxed. An unlucky random start delayed one campaign | High (project PDF + decoded run table, `dixon2024_optimisation1_runs.csv`) |
| R2 | Boelrijk et al., *Anal. Chim. Acta* 1242, 340789 (2023), closed-loop gradient design with BO; plus Boelrijk et al., *J. Chromatogr. A* (2021), BO of LC×LC | Academic (Amsterdam) | GP with a chromatography-specific kernel; single- and multi-objective; dye mixtures of 18+ and 80+ compounds | Satisfactory optima in fewer than 35 measurements. Authors: it suits cases where retention modelling is not possible, but **scales poorly with the number of parameters**. The LC×LC work found similar optima to a grid search with 16–100× fewer experiments | Med (abstracts) |
| R3 | Bos et al., *Anal. Chem.* 94, 16060 (2022), AutoLC (in `papers/`) | Academic | Closed loop using retention modelling from scouting gradients | 3 scouting gradients; optimum within 4–10 iterations; more scouting not needed | High (full text in project) |
| R4 | Yu et al., bioRxiv 2023.09.08.556930, BAGO | Academic (LC-MS metabolomics, not pharma) | BO over more than 100,000 possible gradients | Optimal gradient within ten sample analyses | Low (preprint) |
| R11 | Wiczling, *J. Chromatogr. A* (2025), "Leveraging prior knowledge for improved retention prediction in RP-HPLC"; plus Kamedulska et al., *Anal. Chem.* (2022), 187 compounds | Academic, pharmacy faculty (Gdańsk) | Bayesian multilevel retention models with priors from many compounds | Prior information plus optimal design gives more efficient experiments (shown in simulation) | Med (abstracts) |
| R12 | AstraZeneca, Early Chemical Development (LCGC International interview, 2026), "Bayesian optimization and automation for siRNA method development" | **AstraZeneca** | Automated chromatography plus BO to separate phosphorothioate diastereomers in siRNA | No numbers in the public text | Low (interview; details not public) |
| R13 | Naser Aldine et al., *J. Chromatogr. A* 1722, 464830 (2024), "Improved assay development of pharmaceutical modalities using feedback-controlled LC optimization" | Pharmaceutical modalities: small molecules, peptides, proteins, vaccines; chiral and achiral | AI-based, feedback-controlled LC method optimization on standard instruments | Authors report a drastic cut in analyst time | Med (abstract; algorithm type not confirmed as BO; affiliation not verified) |

### 1b. Pharmaceutical development (not chromatography)

| R# | Study | Pharma link | What was done | Result | Strength / check |
|---|---|---|---|---|---|
| R5 | Shields et al., *Nature* 590, 89 (2021), "Bayesian reaction optimization as a tool for chemical synthesis" | Princeton with **Bristol Myers Squibb** process chemists | Benchmarked BO against expert chemists and engineers (an online game linked to real data); applied to Mitsunobu and deoxyfluorination reactions; open source (EDBO) | BO beat the humans on average efficiency and consistency. The authors still stress that "human expertise is valuable" and let users add their own knowledge | High (Nature; official news) |
| R6 | Torres et al., *JACS* (2022), EDBO+ | Princeton / Doyle group, follow-up to R5 | Web app, no coding; user sets the **batch size per round**; results entered each round; **search space editable mid-campaign**; predictions and uncertainty shown | Beat the earlier human-driven campaign on a Ni/photoredox coupling | Med (paper snippet; full text fetch timed out) |
| R7 | Taylor et al., *ACS Cent. Sci.* 9, 957 (2023), multi-task BO (in `papers/`) | Astex Pharmaceuticals + Cambridge; pharmaceutical intermediates in an automated flow reactor | Reused data from earlier, related campaigns as an extra task | A new campaign from scratch took 23 runs; reusing two earlier campaigns found a high yield in 5 (different substrates, same reaction class, so not a strict head-to-head). Data from a dissimilar reaction can mislead | High (full text in project) |
| R8 | Sin et al., *Nat. Commun.* (2025), Minerva | Two **API syntheses** (Ni Suzuki; Pd Buchwald–Hartwig) in process development | Multi-objective BO with highly parallel automated experiments | Several conditions above 95 area-% yield and selectivity. In one case, better conditions at scale in **4 weeks vs a previous 6-month campaign** | High (open access) |
| R9 | BayBE, Merck KGaA, open source (Apache-2.0), *Digital Discovery* (2025); Merck news, Dec 2023 | **Merck KGaA** | Industrial BO back end. Features the authors say industry needs: categorical / discrete inputs, multiple targets, transfer learning (earlier data), parameter importance, **asynchronous work across several experimenters** | Powers "dozens" of internal use cases, including **BayChem, a self-service planner for all Merck KGaA staff** | Med (official pages; paper fetch blocked) |
| R10 | Lebrun et al., *J. Biopharm. Stat.* (2013), Bayesian design space for analytical methods; Debrus et al. (HPLC); Avohou et al. (review, QbD LC) | Liège group working on pharma analytical QbD | Bayesian predictive model of several critical quality attributes | Design space = settings where the **probability that all specs are met together** is above a chosen level (e.g. 0.85) | Med (abstracts and posters) |

### 1c. Methods and guides

| R# | Study | What was done | Result | Strength / check |
|---|---|---|---|---|
| R14 | "A guide to Bayesian optimization in bioprocess engineering", arXiv 2508.10642 (2025) | Practical guide for lab campaigns | **Initial design:** space-filling, plus expert-chosen points (e.g. a known good pH); about half the budget on the initial set. **Replicates:** use selectively, not by default. **Bounds:** physical limits. **Stop:** budget used, target met, or optimum found with enough confidence; experts set budget and target. If variables were screened out, **re-check them at the optimum**. Few variables: runs grow fast with each extra one | Med (preprint, read in part) |
| R15 | Human-in-the-loop BO: CoExBO, arXiv 2310.17273; human-in-the-loop multi-objective BO, *Chem. Sci.* (2023) | Explains each suggestion and lets the expert's preferences steer | Authors report BO often fails to earn trust because it is opaque; explanations plus preference input help | Low–Med (not pharma) |
| R16 | Stopping rules: Makarova et al., arXiv 2104.08166; Ishibashi et al., AISTATS 2023 | Regret-based stop rules | Simple "no improvement for N runs" rules can be weak; confidence-based rules stop at sensible points | Med (methods) |
| R17 | Konstantinidis et al., *Biotechnol. J.* (2017) | Mixed numeric plus categorical chromatography inputs (bioprocess, Simplex, not BO) | Shows that categorical inputs (e.g. resin or column type) are a known, harder case | Med |

**Searched for, not found:**
- BO with a categorical **column** input for small-molecule HPLC.
- Human-in-the-loop BO for HPLC in a pharma company with published numbers.
- BO for chiral SFC method development.

Vendors and big-pharma teams may do this internally without publishing.

---

## 2. Lessons, and what we build from them

| # | Lesson | From | What it means for the journey | ID |
|---|---|---|---|---|
| 1 | Prior knowledge is the biggest lever: earlier campaigns, scouting runs, retention priors | R3, R7, R11, R9 | "Start from earlier runs" is the first choice; the current method can be run 1. Later: related projects from MDR (backend) | L5, L6 |
| 2 | Prior data from a **dissimilar** case can mislead | R7 | Keep the used / not-used check with a reason on 4b | 4b (built) |
| 3 | Keep raw responses so goals can change later without re-running | R1 | Store every response, not one combined score; allow "Change goals" mid-way | L27, backend D2 |
| 4 | Pharma analysts already think in "probability that all specs are met" | R10; A | Show "chance all must-pass goals are met" next to each prediction | L3 |
| 5 | The human stays in charge; their knowledge adds value | R5, R6, R15 | Accept / edit / skip with a reason; add your own run | L17 |
| 6 | Explain each suggestion | R15 | Plain-words reason ("close to your best run 6" / "tests an area with no runs") | L17 |
| 7 | Batch size is the user's choice | R6, R14 | Runs per round 1 / 2 / 3, set in the plan | L10 |
| 8 | Ranges decide whether the target is reachable; relaxing the target is a legitimate outcome | R1 | Edge warning (widen up to the hard limit); "Relax a goal" on 7b | L16, L22 |
| 9 | BO scales badly with more inputs | R2, R14 | Keep v1 at 3 continuous + 1 column; "pick the most critical" hint | L11 |
| 10 | Categorical column BO for HPLC is barely published | search gap | Warn about runs per extra column; test on a real case before claiming anything | L13, plan step 5 |
| 11 | Replicates: selectively, not by default | R14 | No routine replicates in the loop; "Repeat a run" when in doubt; repeats in Confirm | L17, L2 |
| 12 | Stop on budget, target, or confidence; experts set budget and target | R14, R16 | Budget and goals set up front; "Stop & confirm best" when satisfied; 7b when the budget is used | L9, L2, L22 |
| 13 | Expert-chosen start points plus space-filling | R14 | "Include current method" next to LHS / FFF | L6 |
| 14 | If factors were screened out, re-check them at the optimum | R14 | "Kept fixed" list shown at Finish; robustness is the separate study (link out) | L12, L21 |
| 15 | Value is reported in **calendar time and analyst time**, not just runs | R8, R13 | Finish shows runs and days used; the pilot measures days and analyst hours | L21, plan |
| 16 | Industry planners support asynchronous, multi-person work | R9 | Experiments list, waiting-for-lab states, resume later | L20, L25 |
| 17 | Successful tools need no coding and show uncertainty visually | R6 | Lo-fi charts mark measured vs predicted, with ranges | L1, L4 |

---

## 3. What the evidence does **not** support

1. **A promised run count for our case.**
   - Published counts (13, fewer than 35, within 10) are closed-loop, often with fixed columns and automated scoring of the chromatogram.
   - Our case is human-in-the-loop with a column choice.
2. **"Fewer starting runs is always better."**
   - One guide suggests about half the budget for the initial design (R14), and Dixon used 7 of about 13 (R1).
   - Our rule is "user picks 1–5" and the project note says "about a quarter of the budget or less". That is a tension to note. Not a reason to change the rule now, since the user decided it and earlier runs often fill the start.
3. **Building our own optimizer or peak tracker.** The work that succeeded used existing BO libraries. The value we add is the journey around it (NEED_ANALYSIS).
4. **Vendor capability claims** (Fusion QbD, DryLab, AutoChrom, ReactWise). These come from vendor material; I checked none of them.

---

## Sources

- R1 Dixon et al. 2024: [RSC article](https://pubs.rsc.org/en/content/articlelanding/2024/dd/d4dd00062e) · [open PDF (White Rose)](https://eprints.whiterose.ac.uk/id/eprint/215591/1/d4dd00062e.pdf)
- R2 Boelrijk et al. 2023: [UvA record](https://dare.uva.nl/id/6fd08a1b-0534-49ce-9159-6d4fc352e1e0) · [ChemRxiv](https://chemrxiv.org/engage/chemrxiv/article-details/6398a986e6f9a1b4b5387c22) · Boelrijk et al. 2021 LC×LC: [ScienceDirect](https://www.sciencedirect.com/science/article/pii/S0021967321007524) · thesis: [UvA](https://dare.uva.nl/id/c8eb1c17-d8f3-446d-8ead-1da762b27c1a)
- R3 Bos et al. 2022: doi.org/10.1021/acs.analchem.2c03160 (full text in `papers/`) · review: [PMC9685588](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9685588/)
- R4 BAGO: [bioRxiv](https://www.biorxiv.org/content/10.1101/2023.09.08.556930.full.pdf) · [PyPI](https://pypi.org/project/bago/)
- R5 Shields et al. 2021: [Princeton news](https://www.princeton.edu/news/2021/02/03/chemistry-and-computer-science-join-forces-apply-artificial-intelligence-chemical) · [phys.org](https://phys.org/news/2021-02-chemistry-science-artificial-intelligence-chemical.html) · [author page](https://b-shields.github.io/publication/2021-02-03-Nature-7)
- R6 Torres et al. 2022 (EDBO+): [PDF (Doyle lab)](https://doyle.chem.ucla.edu/wp-content/uploads/2022/10/jacs.2c08592.pdf) · [PDF (Princeton)](https://lips.cs.princeton.edu/pdfs/torres2022multi.pdf)
- R7 Taylor et al. 2023: [PubMed 37252348](https://pubmed.ncbi.nlm.nih.gov/37252348/) · commentary: [PMC10214518](https://pmc.ncbi.nlm.nih.gov/articles/PMC10214518/) (PDF in `papers/`)
- R8 Sin et al. 2025 (Minerva): [PMC12255721](https://pmc.ncbi.nlm.nih.gov/articles/PMC12255721/)
- R9 BayBE: [Digital Discovery 2025](https://pubs.rsc.org/en/content/articlehtml/2025/dd/d5dd00050e) · [Merck KGaA news](https://www.emdgroup.com/en/news/opensource-ai-experimentation-planner-06-12-2023.html) · [Acceleration Consortium](https://acceleration.utoronto.ca/news/merck-collaborates-with-acceleration-consortium-on-open-sourcing-ai-driven-experimentation-planner)
- R10 Lebrun et al. 2013: [ORBi](https://orbi.uliege.be/handle/2268/128222) · poster: [ORBi](https://orbi.uliege.be/handle/2268/79792)
- R11 Wiczling 2025: [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0021967325001359) · Kamedulska et al. 2022: [PMC9756959](https://pmc.ncbi.nlm.nih.gov/articles/PMC9756959)
- R12 AstraZeneca siRNA: [LCGC part 1](https://www.chromatographyonline.com/view/ai-ml-now-bayesian-optimization-and-automation-for-sirna-method-development) · [part 2](https://www.chromatographyonline.com/view/ai-ml-now-bayesian-optimization-and-automation-for-sirna-method-development-part-two-)
- R13 Naser Aldine et al. 2024: [ScienceDirect](https://www.sciencedirect.com/science/article/abs/pii/S0021967324002036) · [AMiner](https://aminer.org/pub/6600fb5913fb2c6cf6bab137/improved-assay-development-of-pharmaceutical-modalities-using-feedback-controlled-liquid-chromatography-optimization)
- R14 Bioprocess BO guide: [arXiv 2508.10642](https://arxiv.org/html/2508.10642v1)
- R15 CoExBO: [arXiv 2310.17273](https://arxiv.org/pdf/2310.17273v4) · human-in-the-loop MOBO: [Chem. Sci. 2023](https://pubs.rsc.org/en/content/articlepdf/2023/sc/d3sc01303k)
- R16 Makarova et al.: [arXiv 2104.08166](https://arxiv.org/abs/2104.08166v3) · Ishibashi et al.: [AISTATS 2023](https://virtual.aistats.org/virtual/2023/poster/5397)
- R17 Konstantinidis et al. 2017: [UCL PDF](https://discovery.ucl.ac.uk/id/eprint/10056950/1/Konstantinidis_et_al-2017-Biotechnology_Journal.pdf)
