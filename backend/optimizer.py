"""v1 optimizer for the Bayesian Method Optimization card: a thin wrapper around BayBE.

made by Akshay Agrawal, intern at DRL

v1 = model each reported result directly (no retention model). BayBE (Apache-2.0,
pinned baybe==0.15.0) refits its Gaussian processes on every suggest() call; there is
no training step in advance.

Flow per experiment:
    setup -> starting_design() -> lab -> add_results() -> suggest() -> lab -> ... -> stop_reason()
Save between rounds with campaign.to_json(); reload with Campaign.from_json(text).

Setup format (mirrors screens 2-3):
    inputs:  {"name", "type": "continuous", "lo", "hi", "step"} | {"name", "type": "categorical", "levels"}
    outputs: {"name", "goal": "max"|"min", "lo", "hi", "importance": "H"|"M"|"L"}
             {"name", "goal": "target", "target", "lo", "hi", "importance"}
             {"name", "goal": "must_pass", "max": limit}  or  "min": limit
    rules:   {"all": [[input, ">"|"<"|">="|"<="|"==", value], ...], "reason": str}   # blocked combos
"""

import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.cluster import KMeans

from baybe import Campaign, Settings
from baybe.exceptions import NotEnoughPointsLeftError
from baybe.objectives import DesirabilityObjective
from baybe.parameters import CategoricalParameter, NumericalDiscreteParameter
from baybe.searchspace import SearchSpace
from baybe.targets import NumericalTarget

WEIGHTS = {"H": 3, "M": 2, "L": 1}
MUST_PASS_MARGIN = 0.05  # desirability is 1 at/inside a must-pass limit, ramps to 0 within 5 % past it
# Suggestions below this chance of passing every must-pass limit are dropped. Default OFF: on real data
# (Dixon replay, 30 paired repeats) a 50 % filter cost 0.4 runs (p = 0.03) and 20 % was worse still; a failing
# run already scores 0, so the model avoids likely failures anyway. Set > 0 only for a hard safety cut.
MIN_CHANCE_TO_PASS = 0.0


def _levels(inp):
    if inp["type"] == "categorical":
        return list(inp["levels"])
    n = int(round((inp["hi"] - inp["lo"]) / inp["step"])) + 1
    return list(np.round(inp["lo"] + inp["step"] * np.arange(n), 6))


def _blocked(df, rules):
    ops = {">": np.greater, "<": np.less, ">=": np.greater_equal, "<=": np.less_equal, "==": np.equal}
    mask = np.zeros(len(df), bool)
    for rule in rules:
        hit = np.ones(len(df), bool)
        for name, op, value in rule["all"]:
            hit &= ops[op](df[name].to_numpy(), value)
        mask |= hit
    return mask


def candidates(setup):
    """Every allowed setting: the grid of practical steps minus blocked combinations."""
    inputs = setup["inputs"]
    grid = pd.MultiIndex.from_product([_levels(i) for i in inputs], names=[i["name"] for i in inputs])
    df = grid.to_frame(index=False)
    df = df[~_blocked(df, setup.get("rules", []))].reset_index(drop=True)
    if df.empty:
        raise ValueError("The rules block every setting.")
    return df


def _target(out):
    name, goal = out["name"], out["goal"]
    if goal == "max":
        return NumericalTarget.normalized_ramp(name, cutoffs=(out["lo"], out["hi"]))
    if goal == "min":
        return NumericalTarget.normalized_ramp(name, cutoffs=(out["lo"], out["hi"]), descending=True)
    if goal == "target":
        return NumericalTarget.match_triangular(name, match_value=out["target"], cutoffs=(out["lo"], out["hi"]))
    # must-pass: the ramp sits on the FAILING side, so a run exactly at the limit (it passes) scores 1
    if "max" in out:
        lim = out["max"]
        return NumericalTarget.normalized_ramp(name, cutoffs=(lim, lim + MUST_PASS_MARGIN * abs(lim)), descending=True)
    lim = out["min"]
    return NumericalTarget.normalized_ramp(name, cutoffs=(lim - MUST_PASS_MARGIN * abs(lim), lim))


def make_campaign(setup, cands=None):
    """cands: optional fixed list of allowed settings (replay tests); default = the grid."""
    cands = candidates(setup) if cands is None else cands
    params = [
        CategoricalParameter(i["name"], values=i["levels"], encoding="OHE")
        if i["type"] == "categorical"
        else NumericalDiscreteParameter(i["name"], values=sorted(set(cands[i["name"]])))
        for i in setup["inputs"]
    ]
    outs = setup["outputs"]
    targets = [_target(o) for o in outs]
    objective = targets[0].to_objective() if len(targets) == 1 else DesirabilityObjective(  # needs 2+ targets
        targets=targets,
        weights=[WEIGHTS[o.get("importance", "M")] if o["goal"] != "must_pass" else 1 for o in outs],
    )
    # never re-suggest a setting already run: repeats belong to the confirm step
    return Campaign(SearchSpace.from_dataframe(cands, params), objective, allow_recommending_already_measured=False)


def starting_design(setup, n, seed=0, method=None, cands=None):
    """Decided rule: all continuous and no blocked rules -> centred maximin LHS; otherwise FFF.
    method ("lhs" / "fff") overrides the rule; cands = fixed list of allowed settings for FFF (replay tests)."""
    rng = np.random.default_rng(seed)
    inputs = setup["inputs"]
    use_lhs = method == "lhs" if method else all(i["type"] == "continuous" for i in inputs) and not setup.get("rules")
    if use_lhs:
        # Centred maximin LHS (Morris & Mitchell 1995): best of 1000 centred LHS by minimum distance.
        best, best_d = None, -1.0
        for _ in range(1000):
            u = (np.stack([rng.permutation(n) for _ in inputs], axis=1) + 0.5) / n
            d = min(np.linalg.norm(a - b) for k, a in enumerate(u) for b in u[k + 1:]) if n > 1 else 1.0
            if d > best_d:
                best, best_d = u, d
        cols = {}
        for j, i in enumerate(inputs):
            raw = i["lo"] + best[:, j] * (i["hi"] - i["lo"])
            cols[i["name"]] = np.round(i["lo"] + np.round((raw - i["lo"]) / i["step"]) * i["step"], 6)
        return pd.DataFrame(cols)
    # FFF (Lekivetz & Jones 2015): cluster the allowed settings into n groups (k-means here,
    # Ward in JMP), then pick one setting per group by the MaxPro criterion (Joseph et al. 2015),
    # which spreads the runs along every input, not only overall.
    # ponytail: k-means instead of Ward clustering; swap if designs differ from JMP's.
    cands = candidates(setup) if cands is None else cands.reset_index(drop=True)
    x = _scaled(cands, inputs)
    km = KMeans(n_clusters=n, n_init=10, random_state=seed).fit(x)
    cont = [i for i in inputs if i["type"] == "continuous"]
    xc = np.stack([((cands[i["name"]] - i["lo"]) / (i["hi"] - i["lo"])).to_numpy(float) for i in cont], 1)
    cats = [(cands[i["name"]].to_numpy(), len(i["levels"])) for i in inputs if i["type"] == "categorical"]

    def maxpro(rows, others):  # MaxPro cost of each candidate row against the other chosen runs
        cost = np.zeros(len(rows))
        for o in others:
            t = np.prod((xc[rows] - xc[o]) ** 2 + 1e-4, axis=1)
            for codes, n_levels in cats:  # nominal inputs: same level costs more (Joseph et al. 2020)
                t = t * ((codes[rows] != codes[o]) + 1 / n_levels)
            cost += 1 / t
        return cost

    picks = [int(np.argmin(((x - c) ** 2).sum(1))) for c in km.cluster_centers_]
    for _ in range(3):
        for c in range(n):
            members = np.flatnonzero(km.labels_ == c)
            picks[c] = int(members[np.argmin(maxpro(members, picks[:c] + picks[c + 1:]))])
    return cands.iloc[picks].reset_index(drop=True)


def _scaled(df, inputs):
    parts = []
    for i in inputs:
        if i["type"] == "categorical":
            # 0.5 per one-hot column: two columns differ by ~0.7, less than one full input range,
            # so k-means spreads runs over the continuous inputs instead of only splitting by column.
            parts.append(0.5 * pd.get_dummies(df[i["name"]]).reindex(columns=i["levels"], fill_value=0).to_numpy(float))
        else:
            parts.append(((df[i["name"]] - i["lo"]) / (i["hi"] - i["lo"])).to_numpy(float)[:, None])
    return np.hstack(parts)


def add_results(campaign, setup, results):
    """results: one row per finished run, input columns + output columns.
    Settings are snapped to the grid step (earlier OFAT runs may be off-grid)."""
    df = results.copy()
    for i in setup["inputs"]:
        if i["type"] == "continuous":
            df[i["name"]] = np.round(i["lo"] + np.round((df[i["name"]] - i["lo"]) / i["step"]) * i["step"], 6)
    campaign.add_measurements(df)


def _chance_to_pass(stats, setup):
    p = np.ones(len(stats))
    for o in setup["outputs"]:
        if o["goal"] != "must_pass":
            continue
        mu, sd = stats[f"{o['name']}_mean"].to_numpy(), np.maximum(stats[f"{o['name']}_std"].to_numpy(), 1e-9)
        p *= norm.cdf((o["max"] - mu) / sd) if "max" in o else norm.sf((o["min"] - mu) / sd)
    return p


def suggest(campaign, setup, n, seed=0, cands=None):
    """Next n runs, each with predicted mean and 90 % range per output and the chance to pass.
    Fixed seed: same data + same seed -> same suggestions (audit)."""
    if campaign.measurements.empty:
        raise ValueError("No results yet: use starting_design() first.")
    names = [i["name"] for i in setup["inputs"]]
    cands = candidates(setup) if cands is None else cands
    campaign.toggle_discrete_candidates(cands, exclude=False)  # undo last round's filter
    if MIN_CHANCE_TO_PASS > 0 and any(o["goal"] == "must_pass" for o in setup["outputs"]):
        risky = cands[_chance_to_pass(campaign.posterior_stats(cands), setup) < MIN_CHANCE_TO_PASS]
        campaign.toggle_discrete_candidates(risky, exclude=True)
    with Settings(random_seed=seed):
        try:
            recs = campaign.recommend(batch_size=n)[names].reset_index(drop=True)
        except NotEnoughPointsLeftError:  # every untried setting looks risky: drop the filter this round
            campaign.toggle_discrete_candidates(cands, exclude=False)
            recs = campaign.recommend(batch_size=n)[names].reset_index(drop=True)
    stats = campaign.posterior_stats(recs, stats=["mean", "std", 0.05, 0.95])
    out = recs.copy()
    for o in setup["outputs"]:
        nm = o["name"]
        out[f"{nm}_pred"] = stats[f"{nm}_mean"].to_numpy()
        out[f"{nm}_low"] = stats[f"{nm}_Q_0.05"].to_numpy()
        out[f"{nm}_high"] = stats[f"{nm}_Q_0.95"].to_numpy()
    out["chance_to_pass"] = _chance_to_pass(stats, setup)
    return out


def importance(campaign, setup, max_points=4000, seed=0):
    """Which inputs matter, per output, in % (first-order effect: how much the model's prediction
    moves when only that input changes, averaged over the others). An early estimate with few runs."""
    cands = candidates(setup)
    if len(cands) > max_points:  # ponytail: random subsample, exact on grids up to max_points
        cands = cands.sample(max_points, random_state=seed).reset_index(drop=True)
    stats = campaign.posterior_stats(cands, stats=["mean"])
    out = {}
    for o in setup["outputs"]:
        mu = pd.Series(stats[f"{o['name']}_mean"].to_numpy())
        eff = {i["name"]: float(mu.groupby(cands[i["name"]].to_numpy()).mean().var(ddof=0)) for i in setup["inputs"]}
        total = sum(eff.values()) or 1.0
        out[o["name"]] = {k: round(100 * v / total) for k, v in eff.items()}
    return out


def _passes(row, setup):
    for o in setup["outputs"]:
        v = row[o["name"]]
        if o["goal"] == "must_pass" and not (v <= o["max"] if "max" in o else v >= o["min"]):
            return False
    return True


def _meets_goals(row, setup):
    for o in setup["outputs"]:
        v, g = row[o["name"]], o["goal"]
        if (g == "max" and v < o["hi"]) or (g == "min" and v > o["lo"]):
            return False
        if g == "target" and abs(v - o["target"]) > 0.05 * abs(o["target"]):  # ponytail: 5 % tolerance, make it a setup field if scientists want another
            return False
    return _passes(row, setup)


def _scores(campaign):
    """Desirability (0-1) of every measured run."""
    return campaign.objective.transform(campaign.measurements, allow_extra=True).iloc[:, 0].to_numpy()


def best_run(campaign, setup):
    """Best MEASURED run (never a prediction): highest score among runs that pass every must-pass limit."""
    m = campaign.measurements
    score = _scores(campaign)
    ok = np.array([_passes(r, setup) for _, r in m.iterrows()])
    if not ok.any():
        return None, None
    k = int(np.argmax(np.where(ok, score, -1)))
    return m.iloc[k], float(score[k])


def stop_reason(campaign, setup, budget, patience=3):
    """Why to stop now, or None to keep going. Confirmation repeats come after a stop."""
    m = campaign.measurements
    if len(m) and any(_meets_goals(r, setup) for _, r in m.iterrows()):
        return "target met: confirm it"
    if len(m) >= budget:
        return "budget used"
    if len(m) > patience:
        s = _scores(campaign)
        if s[-patience:].max() <= s[:-patience].max():
            return f"no gain in the last {patience} runs"
    return None


# ---------------------------------------------------------------- self-check
def _demo():
    setup = {
        "inputs": [
            {"name": "pH", "type": "continuous", "lo": 3.0, "hi": 4.5, "step": 0.1},
            {"name": "Temp", "type": "continuous", "lo": 25, "hi": 45, "step": 1},
            {"name": "tG", "type": "continuous", "lo": 10, "hi": 30, "step": 1},
            {"name": "Column", "type": "categorical", "levels": ["C18", "Phenyl-hexyl", "Polar-embedded"]},
        ],
        "outputs": [
            {"name": "Rs", "goal": "max", "lo": 1.0, "hi": 2.0, "importance": "H"},
            {"name": "RunTime", "goal": "min", "lo": 12, "hi": 30, "importance": "M"},
            {"name": "Tailing", "goal": "must_pass", "max": 2.0},
        ],
        "rules": [{"all": [["pH", ">", 4.2], ["Temp", ">", 40]], "reason": "Column limit"}],
    }

    def lab(df):  # toy HPLC: hidden best near pH 3.6, 38 C, tG 22, Phenyl-hexyl
        col = df["Column"].map({"C18": 0.0, "Phenyl-hexyl": 0.4, "Polar-embedded": 0.15})
        rs = 2.3 - 3 * (df["pH"] - 3.6) ** 2 - 0.002 * (df["Temp"] - 38) ** 2 - 0.004 * (df["tG"] - 22) ** 2 + col - 0.4
        out = df.copy()
        out["Rs"] = rs.clip(0.2)
        out["RunTime"] = df["tG"] + 3
        out["Tailing"] = 1.2 + 0.9 * (df["pH"] - 3.0) - 0.01 * (df["Temp"] - 25)
        return out

    # 0. a run exactly at a must-pass limit passes, so it must not score 0
    t = _target({"name": "Tailing", "goal": "must_pass", "max": 2.0})
    assert float(t.transform(pd.Series([2.0])).iloc[0]) == 1.0 and float(t.transform(pd.Series([2.2])).iloc[0]) == 0.0

    # 1. grid respects the rule
    cands = candidates(setup)
    assert not ((cands["pH"] > 4.2) & (cands["Temp"] > 40)).any()

    # 2. LHS branch: one point per stratum in every input
    lhs_setup = {"inputs": setup["inputs"][:3], "outputs": setup["outputs"]}
    lhs = starting_design(lhs_setup, 5)
    for i in lhs_setup["inputs"]:
        strata = np.floor((lhs[i["name"]] - i["lo"]) / (i["hi"] - i["lo"]) * 5 - 1e-9).clip(0, 4)
        assert sorted(strata) == [0, 1, 2, 3, 4], (i["name"], list(lhs[i["name"]]))

    # 3. FFF branch (categorical + rule): every start is an allowed setting
    start = starting_design(setup, 5)
    assert len(start.merge(cands)) == 5

    # 4. loop: 5 starting runs, then 3 rounds of 1
    campaign = make_campaign(setup)
    add_results(campaign, setup, lab(start))
    for r in range(3):
        nxt = suggest(campaign, setup, 1, seed=r)
        assert len(nxt.merge(cands, on=list(cands.columns))) == 1  # allowed setting
        assert (nxt["Rs_low"] <= nxt["Rs_pred"]).all() and (nxt["Rs_pred"] <= nxt["Rs_high"]).all()
        add_results(campaign, setup, lab(nxt[cands.columns]))
    assert len(campaign.measurements) == 8

    # 5. save / reload keeps the data
    again = Campaign.from_json(campaign.to_json())
    assert len(again.measurements) == 8

    imp = importance(campaign, setup)
    assert all(98 <= sum(v.values()) <= 102 for v in imp.values()), imp
    print("importance %:", imp)
    row, score = best_run(campaign, setup)
    print(campaign.measurements[list(cands.columns) + ["Rs", "RunTime", "Tailing"]].round(2).to_string())
    print("best measured run:", None if row is None else dict(row[list(cands.columns) + ["Rs", "Tailing"]]), "score", score)
    print("stop:", stop_reason(campaign, setup, budget=8))
    print("self-check passed")


if __name__ == "__main__":
    _demo()
