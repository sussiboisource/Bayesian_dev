<!-- made by Akshay Agrawal, intern at DRL -->
# After the lo-fi: plan to v1, the backend and a first real result

Drafted 18 Nov 2026 (Wednesday).

**Goal (unchanged):** the card finds the best run inside a run budget. Each response is Maximize, Minimize, Target or Must-pass; HPLC only; the scientist stays in charge; no MODR inside the card.

**Inputs to this plan:**
- [lofi-model.html](lofi-model.html): the lo-fi model.
- [../expert-input/INSIGHTS_T1_T2.md](../expert-input/INSIGHTS_T1_T2.md): change list L1–L27.
- [../papers/BO_PHARMA_EVIDENCE.md](../papers/BO_PHARMA_EVIDENCE.md): the research.
- [../expert-input/DECISION_CHECK.md](../expert-input/DECISION_CHECK.md): the conflicts.

**Dates from the interviews:**
- v1 UI by the end of this week (Fri 20 Nov);
- backend from next week (Mon 23 Nov);
- "something" by the first week of December (Fri 4 Dec).

Earlier notes said ~21 / ~24 Nov / ~5 Dec; these are the matching working days.

---

## 0. At a glance

| Step | When | Output | Done when |
|---|---|---|---|
| 1 Decide | Thu 19 Nov | Decisions V1–V8 below, marked **Decided** in `Bayesian_HPLC_Project.md` | Every Must item has a yes / no |
| 2 Walkthrough test | Thu 19 – Fri 20 Nov | Notes from 2 scientists + the UX owner using the lo-fi | No task fails for both scientists |
| 3 v1 UI | Fri 20 – Mon 23 Nov | AAP-look screens, staging prototype, one Figma batch, updated rebuild guide | v1 links shared with the team |
| 4 Backend handover | Mon 23 – Tue 24 Nov | `BACKEND_HANDOVER.md`: statuses, data per screen, file formats, calls to the optimizer | Backend developer agrees to it |
| 5 Real-case replay | Tue 24 Nov – Wed 2 Dec | One real past case run through the loop on paper and with the existing code | One-page replay note |
| 6 First result | by Fri 4 Dec | v1 front end on the existing optimizer for one path, a demo on the replay case, a pilot proposal | Demo shown; pilot owner named |

---

## Step 1 · Decide (30 minutes with you)

| # | Decision | My recommendation | Why |
|---|---|---|---|
| V1 | **C10**: "best" = a measured run, confirmed by repeats (new step 7c) | Yes | Both interviews read the ending as theoretical (INSIGHTS §3 S1). Goal unchanged |
| V2 | **C1**: v1 factors = up to 3 continuous + 1 column | Yes, if the existing code allows it; ask the backend developer first | Scientist's summary, twice (C-L53, C-L65). Matches today's screens, so no rebuild |
| V3 | **C3**: runs per round | User picks 1 / 2 / 3, default 1 | Scientist asked for a choice (B-L66); EDBO+ does the same (R6) |
| V4 | Do confirmation repeats count toward the budget? | Yes | Keeps the budget honest; the finish shows "9 of 10 incl. 2 repeats" |
| V5 | Budget and runs per round set on step 4, before the first run | Yes | The budget is the promise we can keep (C6) |
| V6 | **C4 / C5**: hard limits only, each with a reason; explore range kept separate | Yes | Interview 1 limits are physical (B-L30–31, B-L107–117) |
| V7 | **C9**: "factors / responses" with the AAP terms in brackets | Test it in step 2, then decide | Low risk either way |
| V8 | Scope of v1 | All **Must** and **Should** items in the L-list; **Could** items later | Should items are small; Could items need more evidence |

Also yours, not blocking:
- When you will do the screen 7 edit. The lo-fi frame 7 is only a proposal.
- Whether the October simulation decks get withdrawn in Teams (C8).

---

## Step 2 · Lo-fi walkthrough test

**Who:**
- one scientist from each interview, if possible;
- the UX owner.

**How:**
- 20–30 minutes each.
- Share `lofi-model.html` on screen.
- Ask them to think aloud. Don't explain the screens first.

| # | Task to give | Pass if they… | Tests |
|---|---|---|---|
| T1 | "You have a method and four OFAT runs. Start an experiment." | choose "start from my earlier runs" without help | L5 |
| T2 | "Your column can't go above pH x. Set that up." | put it as a hard limit, not a blocked area or the explore range | L14, C4 |
| T3 | On step 6: "Which numbers did you measure, and which does the tool predict?" | get all of them right | L1, L4 |
| T4 | "You don't like the suggested run. What do you do?" | find Edit, Skip or Add my own run | L17 |
| T5 | "You're happy with run 6. What now?" | go to Confirm and explain the repeats in their own words | L2 |
| T6 | "Budget used, target not met. What would you do?" | pick an option and know widening stops at the hard limit | L16, L22 |

**Questions to ask at the end:**
1. Do you run new conditions one at a time or as a sequence (C3)?
2. Should confirmation repeats count in the budget (V4)?
3. What do you export from Empower after a run, and in what format (S6)?
4. How would you mark an area that must never be run: a list of rules, or drawing on the map (C-L25)?
5. "Factors / responses" or the AAP terms (C9)?

**Record:** `expert-input/2026-11-xx_D_walkthrough-notes.md`, then update INSIGHTS and DECISION_CHECK.

---

## Step 3 · v1 UI (AAP look)

Apply only what was decided in step 1, through the existing builders. No new tooling.

| Where | What changes |
|---|---|
| `tools/build_aap_screens.py` | Screen 2: Kept fixed card, column hint. Screen 3: Reason column, explore vs hard limit. Screen 4: earlier-runs-first choice, current method as run 1, plan card, guidance text. Screen 5: MEASURED tags, critical-pair tick. Screen 6: chart with measured only, suggestion card (range, chance to pass, reason, Accept / Edit / Skip), own run / repeat, influence wording, edge warning, "Confirm best" button. **New variant 07-confirm** (7c). 7b: sharpened options. Experiments list: "Confirming best" |
| `tools/build_viewer.py` | Gallery entry for 7c; click-through path through Confirm |
| `tools/figma/flow.py` → `figma-preview.html` | New frame 7c, new buttons and dialogs; the Pending list shows the Figma batch |
| Figma | **One** batch publish of the pending list (within the call allowance), then `build_preview.py --mark-published` |
| `wireframes-aap/RECREATE_WIREFRAMES.md` | Add the 16 Nov states and the v1 changes; run the fresh-agent rebuild test (write → fresh agent → pixel diff → fix) |
| Screen 7 | Your edit. If you prefer, I apply the lo-fi proposal instead |

Values stay placeholders. No visual polish: the UI team restyles later (C-L19–20).

---

## Step 4 · Backend handover pack

One file, `BACKEND_HANDOVER.md`, written from the v1 screens. It covers only the journey; the optimizer stays the existing code.

1. **Experiment statuses:**
   - Setting up → Waiting for lab (round n) → Results need checking → Ready for next runs → Confirming best → Finished, or Budget used.
   - What moves an experiment from one status to the next.
2. **Data per screen:** what each screen sends and gets back, field by field.
3. **Files:**
   - run sheet columns (incl. kept-fixed conditions);
   - results template columns (summary numbers per response, and the critical-pair tick);
   - earlier-runs template.
4. **Calls to the optimizer:**
   - create experiment;
   - starting runs (LHS / FFF, current method as run 1);
   - check earlier runs (used / not used + reason);
   - submit results;
   - next runs (n = runs per round), each with predicted value, likely range, chance all must-pass goals are met, and a reason tag (near best / untested area);
   - influence estimate;
   - edge-of-range flag;
   - confirm (predicted vs measured, pass / fail);
   - report.
5. **Open backend decisions** (from DECISION_CHECK §5):
   - model per response or a retention model (project item D1);
   - multi-goal rule (project item D2);
   - how a batch is spread;
   - stop / confidence rule;
   - how "chance to pass" is computed;
   - audit trail.
6. **Existing code:** access, its input limit (V2 above), what it already returns.

---

## Step 5 · Real-case replay (the evidence step)

**Why:** "practical, how is it?" (B-L73) is answered by a real case, not by screens or simulations.

1. **Get the case.** Ask the scientist from interview 1 for the contact with real self-optimizing cases on an API (B-L76). If that fails, pick 1–2 finished projects from MDR that had OFAT / DOE runs and a clear target.
2. **Replay on paper.**
   - Walk the case through the lo-fi / v1 screens: factors, limits, earlier runs, goals.
   - Note where the journey does not fit (missing fields, wrong order).
3. **Replay with the existing code.**
   - Feed it the case's first runs.
   - Compare each suggestion with what the team actually ran next, and with the case's final conditions.
   - A replay can only score suggestions that land near runs that were really made. Say so in the note; don't turn it into a new simulation study.
4. **Write it down:** runs and days the team used; where the tool would have pointed; the journey gaps found.

---

## Step 6 · First result by Fri 4 Dec

- **Demo:** v1 front end connected to the existing optimizer for one path (start from earlier runs → add results → next run → confirm → finish), shown on the replay case. If the connection is not ready, use a recorded walkthrough with real outputs from the code.
- **Pilot proposal (one page):**
  - one live method that is stuck below target;
  - one scientist;
  - a run budget agreed up front.
  - **Measure:** runs, calendar days and analyst hours vs how the team usually works (R8, R13).
  - **Success:** target met and confirmed inside the budget, and the scientist would use it again.

---

## After December (not planned in detail)

- Run the pilot; adjust the journey from what breaks.
- **Empower route** for results (ask who owns the Empower Advisor card and what it does).
- **Earlier projects from MDR** as prior knowledge (R7, R11), with the comparability check.
- Link to the Active Experimentation card for robustness / MODR.
- UI team restyle.

---

## Risks

| Risk | Effect | What we do |
|---|---|---|
| Existing code allows only 3 inputs in total | v1 example changes (drop a factor) | Ask in step 1. If so, apply P1 (pH + temperature + Column) |
| No real case available in time | Step 5 slips; demo on placeholders | Ask on Thu 19 Nov; MDR as the fallback |
| Results can't leave Empower without retyping | The card adds work | Results template + paste in v1; Empower route after December |
| Scientists still read predictions as results | Trust problem stays | Step 2 task T3 is the check; fix the labels before v1 |
| Promising run counts in demos | Lost trust when the count is missed | Talk track in INSIGHTS §8; budget, not promises |
| Figma call allowance | Can't publish twice | One batch, after step 2 fixes |

---

## What I need from you

1. 30 minutes for step 1 (V1–V8).
2. Two scientists and the UX owner for 20–30 minutes each (step 2).
3. Access to the existing optimizer code, or 15 minutes with the backend developer (V2, step 4).
4. A contact for a real case, or permission to look in MDR (step 5).
5. Business questions for whoever owns AAP:
   - Does DRL license Fusion / DryLab / AutoChrom?
   - What do the Digital Twin, Empower Advisor and MDR cards provide?

## Not in this plan

- A new optimizer.
- A peak-tracking engine.
- MODR inside the card.
- Other domains.
- Re-running the October simulations.
- More visual polish before the walkthrough.
