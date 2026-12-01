<!-- made by Akshay Agrawal, intern at DRL -->
# Overnight work on v1 (night of 1 Dec 2026)

Goal: keep building and improving v1 (BayBE backend) while you sleep. Nothing gets installed, committed, pushed or published.

## Plan
1. Run sheet download (Excel) and results upload (Excel / CSV file), checked against the planned runs.
2. "Which inputs matter" (early estimate) and accept / edit / skip / add-own-run for suggestions.
3. Test model tweaks on the real-data replays; keep a tweak only if it helps on real data.
4. Finish the Olympus replay (random / LHS / FFF starts).
5. Morning report page with every result, opened in Chrome.

## Status
Updated as work finishes; see the bottom of this file.

### 02:50
- Done: run sheet (Excel) + file upload, planned-vs-actual check, accept / edit / skip / own run, input importance, confirm-best-run step. `backend/test_api.py` passes.
- Dixon (real): v1 reaches the paper's goal within 20 runs in 100 % of repeats with random, LHS and FFF starts.
- Olympus (real, random starts): v1 median 7 runs vs 14 random; 95 % vs 79 % within 30 runs.
- Running: Dixon model tweaks (qLogNEI, qUCB, filter off, single model), batch of 3, Olympus LHS / FFF.

### 03:15
- Model tweaks on real data (Dixon, 30 paired repeats): qUCB and one-model-on-the-score are clearly worse, qLogNEI no different -> kept qLogEI + one model per output.
- CHANGED: must-pass filter now OFF by default (it was never better and cost runs; a failing run already scores 0). Chance to pass is still shown per suggestion.
- Batch of 3 vs one run per round: about 3 more runs, about 1 fewer lab round.
- Olympus had repeated settings (1386 rows, 1007 distinct): now averaged per setting; all three Olympus start types rerunning.

### 03:45 · done
- All replays finished. Olympus (cleaned, 1007 settings): v1 100 % within 30 runs with random / LHS / FFF starts (random picking 79 %); medians 11 / 10 / 14 vs 14.
- Dixon with the new default: 100 % within 20 runs for every start type; median 3 extra runs once the starts missed (random picking about 6).
- Report: `replay-results/report.html` (opened in Chrome). Backend handover notes: `backend/README.md`.
- Checks: `backend/optimizer.py` self-check and `backend/test_api.py` pass.
- Nothing installed, committed or published. Old result files kept in `replay-results/old/`.
