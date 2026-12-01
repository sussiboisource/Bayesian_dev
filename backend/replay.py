"""Replay v1 on REAL lab data (pool-based): v1 may only pick settings that were really run, and
picking one = reading its real result. Counts runs until the first "good" run, vs random picking.

made by Akshay Agrawal, intern at DRL

Datasets (papers/):
  dixon   Dixon et al. 2024, Digital Discovery 3, 1591 - optimisation 1, 40 HPLC separation runs,
          3 inputs. Good = the paper's goal: 7 peaks, critical Rs >= 2, last peak <= 6 min (4 of 40).
  olympus Roch/Hase et al. (ChemOS) via the Olympus benchmark (MIT) - 1386 robotic HPLC runs,
          6 sampling inputs, maximise peak area. Repeated settings averaged (1007 distinct).
          Good = top 5 % peak area.
Starts: random (5 random real runs), lhs (our centred maximin LHS, each point snapped to the nearest
unused real run), fff (our FFF picking directly from the real runs).
Variants (model tweaks, same starts per repeat so results pair up): base, nei (qLogNEI), ucb (qUCB beta 1),
single (one model on the combined score; compare with nofilter), nofilter (no must-pass filter), f20 (filter at 20 % instead of 50 %).
Run: python -I backend/replay.py dixon|olympus random|lhs|fff [repeats] [variant] [batch]
"""

import os
import sys

import attrs
import numpy as np
import pandas as pd
from baybe.acquisition import qLogNEI, qUCB
from baybe.recommenders import BotorchRecommender, TwoPhaseMetaRecommender

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import optimizer as opt  # noqa: E402

PAPERS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "papers")


def dixon():
    data = pd.read_csv(os.path.join(PAPERS, "dixon2024_optimisation1_runs.csv"))
    setup = {
        "inputs": [  # ranges from the paper
            {"name": "initial_organic_pct", "type": "continuous", "lo": 5, "hi": 60, "step": 0.01},
            {"name": "iso_hold_min", "type": "continuous", "lo": 0, "hi": 10, "step": 0.01},
            {"name": "gradient_time_min", "type": "continuous", "lo": 1, "hi": 10, "step": 0.01},
        ],
        "outputs": [
            {"name": "critical_resolution", "goal": "max", "lo": 0.5, "hi": 2.0, "importance": "H"},
            {"name": "last_peak_min", "goal": "min", "lo": 6, "hi": 16, "importance": "M"},
            {"name": "peaks_found", "goal": "must_pass", "min": 7},
        ],
    }
    return data, setup, data["meets_goal"].eq("yes").to_numpy(), 20


def olympus():
    cols = ["sample_loop", "additional_volume", "tubing_volume", "sample_flow", "push_speed", "wait_time", "peak_area"]
    data = pd.read_csv(os.path.join(PAPERS, "olympus_hplc", "data.csv"), header=None, names=cols)
    data = data.groupby(cols[:-1], as_index=False)["peak_area"].mean()  # repeated settings -> one row, mean result
    top = data["peak_area"].quantile(0.95)
    setup = {
        "inputs": [  # ranges from the Olympus config
            {"name": n, "type": "continuous", "lo": lo, "hi": hi, "step": (hi - lo) / 1000}
            for n, lo, hi in zip(cols[:-1], [0, 0, 0.1, 0.5, 80, 0.5], [0.08, 0.06, 0.9, 2.5, 150, 10])
        ],
        "outputs": [{"name": "peak_area", "goal": "max", "lo": 0.0, "hi": float(top), "importance": "H"}],
    }
    return data, setup, data["peak_area"].ge(top).to_numpy(), 30


def start_runs(kind, setup, pool, seed, n):
    if kind == "random":
        return list(np.random.default_rng(seed).choice(len(pool), n, replace=False))
    if kind == "fff":
        design = opt.starting_design(setup, n, seed=seed, method="fff", cands=pool)
        return [int(pool.reset_index().merge(design)["index"].iloc[k]) for k in range(n)]
    design = opt.starting_design(setup, n, seed=seed, method="lhs")
    xp, xd = opt._scaled(pool, setup["inputs"]), opt._scaled(design, setup["inputs"])
    picked = []
    for row in xd:  # nearest real run not already used
        d = ((xp - row) ** 2).sum(1)
        d[picked] = np.inf
        picked.append(int(np.argmin(d)))
    return picked


def apply_variant(campaign, variant):
    if variant in ("nei", "ucb"):
        acqf = qLogNEI() if variant == "nei" else qUCB(beta=1.0)
        return attrs.evolve(campaign, recommender=TwoPhaseMetaRecommender(recommender=BotorchRecommender(acquisition_function=acqf)))
    if variant == "single" and len(campaign.targets) > 1:
        return attrs.evolve(campaign, objective=attrs.evolve(campaign.objective, as_pre_transformation=True))
    return campaign


def replay(data, setup, good, seed, budget, kind, start=5, variant="base", batch=1):
    """Runs until the first good run. batch > 1: runs are suggested in rounds of `batch` and the count is
    the runs used by the end of the round that found it (the lab runs the whole round)."""
    names = [i["name"] for i in setup["inputs"]]
    outs = [o["name"] for o in setup["outputs"]]
    pool = data[names].reset_index(drop=True)
    campaign = apply_variant(opt.make_campaign(setup, cands=pool), variant)
    picked = start_runs(kind, setup, pool, seed, start)
    assert len(set(picked)) == start
    campaign.add_measurements(data.iloc[picked][names + outs])
    while not good[picked].any():
        if len(picked) >= budget:
            return None
        if variant == "single":  # one model on the score: no per-output predictions, so no must-pass filter
            with opt.Settings(random_seed=seed):
                nxt = campaign.recommend(batch_size=min(batch, budget - len(picked)))
        else:
            nxt = opt.suggest(campaign, setup, min(batch, budget - len(picked)), seed=seed, cands=pool)
        new = [int(k) for k in pool.reset_index().merge(nxt[names])["index"]]
        assert not set(new) & set(picked) and len(set(new)) == len(new), "re-suggested a run"
        picked += new
        campaign.add_measurements(data.iloc[new][names + outs])
    if batch > 1:
        return len(picked)
    return 1 + next(k for k, i in enumerate(picked) if good[i])


def main(name, kind, repeats, variant="base", batch=1):
    if variant in ("nofilter", "f20"):
        opt.MIN_CHANCE_TO_PASS = 0.0 if variant == "nofilter" else 0.2
    data, setup, good, budget = {"dixon": dixon, "olympus": olympus}[name]()
    v1 = []
    for s in range(repeats):  # printed as it goes, so a stopped run keeps what it finished
        v1.append(replay(data, setup, good, s, budget, kind, variant=variant, batch=batch))
        print(f"repeat {s + 1}/{repeats}: first good run at {v1[-1]}", flush=True)
    rng = np.random.default_rng(99)
    rand = np.array([1 + np.argmax(good[rng.permutation(len(data))]) for _ in range(20000)])
    solved = [x for x in v1 if x is not None]

    def line(label, med, runs):
        cuts = " | ".join(f"within {c}: {np.mean([x is not None and x <= c for x in runs]):.0%}" for c in (8, 12, budget))
        print(f"{label:8s} median runs to first good run {med} | {cuts}")

    print(f"{name}: {len(data)} real runs, {good.sum()} good; budget {budget}; {repeats} repeats, 5 {kind} starts, variant {variant}, batch {batch}")
    print(f"starts already contained a good run: {np.mean([x is not None and x <= 5 for x in v1]):.0%}")
    line("v1", np.median(solved) if solved else "-", v1)
    line("random", np.median(rand), list(rand))
    print("v1 per repeat:", v1)


if __name__ == "__main__":
    a = sys.argv + [None] * 5
    main(a[1], a[2], int(a[3] or 30), a[4] or "base", int(a[5] or 1))
