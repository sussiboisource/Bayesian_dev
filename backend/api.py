"""REST API for the Bayesian Method Optimization card (v1), on top of optimizer.py.

made by Akshay Agrawal, intern at DRL

Run:   uvicorn api:app --app-dir backend --reload      (interactive docs: http://127.0.0.1:8000/docs)
Flow:  POST /experiments -> POST /{id}/design -> GET /{id}/runsheet -> lab -> POST /{id}/results/file
       -> POST /{id}/train -> (PATCH /{id}/planned/{no} accept/edit/skip, POST /{id}/runs own run) -> lab -> ...
"""

import datetime
import io
import json
import os
import sqlite3
import uuid
from typing import Literal

import pandas as pd
from baybe import Campaign
from fastapi import FastAPI, HTTPException, Response, UploadFile
from pydantic import BaseModel, Field, model_validator

import optimizer as opt

# ponytail: one SQLite file, one row per experiment; move to Postgres once AAP hosting is known (S5).
DB = os.environ.get("BAYES_DB", os.path.join(os.path.dirname(__file__), "experiments.db"))
MAX_GRID = 200_000  # allowed settings; bigger grids make each round slow


# ------------------------------------------------------------------ request models (trust boundary)
class Input(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    type: Literal["continuous", "categorical"]
    lo: float | None = None
    hi: float | None = None
    step: float | None = None
    levels: list[str] | None = None

    @model_validator(mode="after")
    def check(self):
        if self.type == "continuous":
            if None in (self.lo, self.hi, self.step):
                raise ValueError(f"{self.name}: lower, upper and step are required")
            if not self.lo < self.hi:
                raise ValueError(f"{self.name}: lower must be below upper")
            if not 0 < self.step <= self.hi - self.lo:
                raise ValueError(f"{self.name}: step must be above 0 and within the range")
        elif not self.levels or len(self.levels) < 2 or len(set(self.levels)) != len(self.levels):
            raise ValueError(f"{self.name}: needs at least 2 unique options")
        return self


class Output(BaseModel):
    name: str = Field(min_length=1, max_length=60)
    goal: Literal["max", "min", "target", "must_pass"]
    lo: float | None = None
    hi: float | None = None
    target: float | None = None
    max: float | None = None  # must-pass upper limit
    min: float | None = None  # must-pass lower limit
    importance: Literal["H", "M", "L"] = "M"

    @model_validator(mode="after")
    def check(self):
        if self.goal == "must_pass":
            if (self.max is None) == (self.min is None):
                raise ValueError(f"{self.name}: a must-pass output needs exactly one limit (max or min)")
            return self
        if self.lo is None or self.hi is None or not self.lo < self.hi:
            raise ValueError(f"{self.name}: needs lower < upper")
        if self.goal == "target" and (self.target is None or not self.lo < self.target < self.hi):
            raise ValueError(f"{self.name}: target must sit between lower and upper")
        return self


class Rule(BaseModel):
    all: list[tuple[str, Literal[">", "<", ">=", "<=", "=="], float | str]] = Field(min_length=1, max_length=2)
    reason: str = Field(min_length=1)


class Setup(BaseModel):
    # v1 limits from PLANS.md 3c
    inputs: list[Input] = Field(min_length=1, max_length=4)
    outputs: list[Output] = Field(min_length=1, max_length=6)
    rules: list[Rule] = Field(default_factory=list, max_length=5)

    @model_validator(mode="after")
    def check(self):
        if sum(i.type == "continuous" for i in self.inputs) > 3 or sum(i.type == "categorical" for i in self.inputs) > 1:
            raise ValueError("v1 allows up to 3 continuous inputs and 1 categorical input")
        objectives = [o for o in self.outputs if o.goal != "must_pass"]
        if not 1 <= len(objectives) <= 3 or len(self.outputs) - len(objectives) > 4:
            raise ValueError("v1 needs 1-3 goals (max/min/target) and at most 4 must-pass outputs")
        names = [i.name for i in self.inputs] + [o.name for o in self.outputs]
        if len(set(names)) != len(names):
            raise ValueError("input and output names must be unique")
        known = {i.name for i in self.inputs}
        if any(c[0] not in known for r in self.rules for c in r.all):
            raise ValueError("every rule must name an input")
        size = 1
        for i in self.inputs:
            size *= len(i.levels) if i.type == "categorical" else int(round((i.hi - i.lo) / i.step)) + 1
        if size > MAX_GRID:
            raise ValueError(f"{size} possible settings; use bigger steps (limit {MAX_GRID})")
        return self


class NewExperiment(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    setup: Setup
    run_budget: int = Field(ge=1, le=100)
    runs_per_round: int = Field(default=1, ge=1, le=5)


class DesignRequest(BaseModel):
    n: int = Field(ge=1, le=5)  # decided: user picks 1-5 starting runs
    seed: int = 0


class Results(BaseModel):
    runs: list[dict] = Field(min_length=1)  # each: every input and output by name, optional exp_no
    source: Literal["lab", "earlier"] = "lab"


class TrainRequest(BaseModel):
    n: int | None = Field(default=None, ge=1, le=5)  # default: the experiment's runs per round
    seed: int = 0


# ------------------------------------------------------------------ storage
def _db():
    con = sqlite3.connect(DB)
    con.execute("CREATE TABLE IF NOT EXISTS experiment (id TEXT PRIMARY KEY, doc TEXT, campaign TEXT)")
    return con


def _load(exp_id):
    with _db() as con:
        row = con.execute("SELECT doc, campaign FROM experiment WHERE id = ?", (exp_id,)).fetchone()
    if row is None:
        raise HTTPException(404, "experiment not found")
    return json.loads(row[0]), Campaign.from_json(row[1])


def _save(exp_id, doc, campaign, action, detail=None):
    now = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    doc["updated"] = now
    doc["history"].append({"time": now, "action": action, "detail": detail})  # audit trail, append-only
    with _db() as con:
        con.execute("INSERT OR REPLACE INTO experiment VALUES (?, ?, ?)", (exp_id, json.dumps(doc), campaign.to_json()))


def _records(df):
    df = df.drop(columns=["BatchNr", "FitNr"], errors="ignore")  # BayBE bookkeeping
    return json.loads(df.to_json(orient="records"))


def _summary(doc, campaign):
    setup = doc["setup"]
    done = len(campaign.measurements)
    best, score = opt.best_run(campaign, setup) if done else (None, None)
    return {
        "id": doc["id"], "name": doc["name"], "status": doc["status"],
        "runs_done": done, "run_budget": doc["run_budget"],
        "best_run": None if best is None else {**_records(best.to_frame().T)[0], "score": round(score, 3)},
        "stop_reason": opt.stop_reason(campaign, setup, doc["run_budget"]) if done else None,
        "confirmation": _confirmation(doc, campaign),
    }


def _confirmation(doc, campaign):
    """Repeats of the best run (C10: best = a measured run, confirmed by repeats)."""
    conf = doc.get("confirm")
    if not conf:
        return None
    setup, m = doc["setup"], campaign.measurements
    same = pd.Series(True, index=m.index)
    for i in setup["inputs"]:
        v = conf["settings"][i["name"]]
        same &= (m[i["name"]] == v) if i["type"] == "categorical" else ((m[i["name"]] - v).abs() < 1e-9)
    rows = m[same]
    outs = {o["name"]: {"mean": round(float(rows[o["name"]].mean()), 4), "min": float(rows[o["name"]].min()),
                        "max": float(rows[o["name"]].max())} for o in setup["outputs"]}
    repeats = len(rows) - 1  # the first measurement is the original run
    every_pass = all(opt._passes(r, setup) for _, r in rows.iterrows())
    verdict = "waiting" if repeats < conf["n"] else "confirmed" if every_pass else "not confirmed"
    return {"settings": conf["settings"], "repeats_done": repeats, "repeats_planned": conf["n"],
            "every_run_passes": every_pass, "outputs": outs, "verdict": verdict}


# ------------------------------------------------------------------ endpoints
app = FastAPI(title="Bayesian Method Optimization (v1)")


@app.post("/experiments")
def create(body: NewExperiment):
    setup = body.setup.model_dump(exclude_none=True)
    try:
        campaign = opt.make_campaign(setup)
    except ValueError as e:  # e.g. rules block every setting
        raise HTTPException(400, str(e))
    exp_id = uuid.uuid4().hex[:12]
    doc = {"id": exp_id, "name": body.name, "status": "setting up", "setup": setup,
           "run_budget": body.run_budget, "runs_per_round": body.runs_per_round, "planned": [], "history": []}
    _save(exp_id, doc, campaign, "created")
    return _summary(doc, campaign)


@app.get("/experiments")
def list_experiments():
    with _db() as con:
        rows = con.execute("SELECT id FROM experiment").fetchall()
    return [_summary(*_load(r[0])) for r in rows]


@app.get("/experiments/{exp_id}")
def get_experiment(exp_id: str):
    doc, campaign = _load(exp_id)
    return {**_summary(doc, campaign), "setup": doc["setup"], "planned": doc["planned"],
            "runs": _records(campaign.measurements), "history": doc["history"]}


@app.post("/experiments/{exp_id}/design")
def design(exp_id: str, body: DesignRequest):
    doc, campaign = _load(exp_id)
    if len(campaign.measurements):
        raise HTTPException(409, "results already exist: use /train for the next runs")
    runs = opt.starting_design(doc["setup"], body.n, seed=body.seed)
    runs.insert(0, "exp_no", range(1, len(runs) + 1))
    runs["source"], runs["decision"] = "start", "accept"
    doc["planned"], doc["status"] = _records(runs), "waiting for lab"
    doc["last_exp_no"] = len(runs)
    _save(exp_id, doc, campaign, "starting design", {"n": body.n, "seed": body.seed})
    return {"runs": doc["planned"]}


@app.post("/experiments/{exp_id}/results")
def results(exp_id: str, body: Results):
    return _add_results(exp_id, pd.DataFrame(body.runs), body.source)


@app.post("/experiments/{exp_id}/results/file")
async def results_file(exp_id: str, file: UploadFile, source: Literal["lab", "earlier"] = "lab"):
    """Upload the filled-in run sheet (.xlsx) or a .csv. Rows whose results are still empty are
    skipped and reported as still waiting for the lab."""
    raw = await file.read()
    if len(raw) > 5_000_000:
        raise HTTPException(413, "file over 5 MB")
    name = (file.filename or "").lower()
    try:
        df = pd.read_excel(io.BytesIO(raw), sheet_name=0) if name.endswith((".xlsx", ".xlsm")) else pd.read_csv(io.BytesIO(raw))
    except Exception as e:
        raise HTTPException(422, f"could not read the file: {e}")
    doc, _ = _load(exp_id)
    outs = [o["name"] for o in doc["setup"]["outputs"]]
    if any(o not in df.columns for o in outs):
        raise HTTPException(422, f"missing columns: {[o for o in outs if o not in df.columns]}")
    empty = df[outs].isna().all(axis=1)
    waiting = df.loc[empty, "exp_no"].tolist() if "exp_no" in df.columns else int(empty.sum())
    df = df[~empty].drop(columns=["notes"], errors="ignore")
    if df.empty:
        raise HTTPException(422, "no results filled in yet")
    return {**_add_results(exp_id, df.reset_index(drop=True), source, f"file {file.filename}"), "still_waiting": waiting}


@app.get("/experiments/{exp_id}/runsheet")
def runsheet(exp_id: str):
    """Excel run sheet = results template: settings filled in, result columns empty (U8)."""
    doc, _ = _load(exp_id)
    if not doc["planned"]:
        raise HTTPException(409, "no planned runs")
    setup = doc["setup"]
    cols = ["exp_no"] + [i["name"] for i in setup["inputs"]]
    sheet = pd.DataFrame(doc["planned"])[cols]
    for o in setup["outputs"]:
        sheet[o["name"]] = None
    sheet["notes"] = None
    buf = io.BytesIO()
    sheet.to_excel(buf, index=False, sheet_name="runs")
    fname = f"runsheet_{exp_id}.xlsx"
    return Response(buf.getvalue(), media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="{fname}"'})


def _add_results(exp_id, df, source, via="json"):
    doc, campaign = _load(exp_id)
    setup = doc["setup"]
    needed = [i["name"] for i in setup["inputs"]] + [o["name"] for o in setup["outputs"]]
    missing = [c for c in needed if c not in df.columns]
    if missing:
        raise HTTPException(422, f"missing columns: {missing}")
    for i in setup["inputs"]:
        col = df[i["name"]]
        if i["type"] == "categorical":
            bad = ~col.isin(i["levels"])
        else:
            col = df[i["name"]] = pd.to_numeric(col, errors="coerce")
            bad = col.isna() | (col < i["lo"]) | (col > i["hi"])
        if bad.any():
            raise HTTPException(422, f"{i['name']}: values outside the input range in rows {list(df.index[bad])}")
    for o in setup["outputs"]:
        df[o["name"]] = pd.to_numeric(df[o["name"]], errors="coerce")
        if df[o["name"]].isna().any():
            raise HTTPException(422, f"{o['name']}: every run needs a number")
    # planned vs actual: the actual settings are what count; differences are recorded (A-C14)
    planned = {p["exp_no"]: p for p in doc["planned"]}
    differs = []
    if "exp_no" in df.columns:
        for _, r in df.iterrows():
            p = planned.get(r["exp_no"])
            for i in setup["inputs"] if p else []:
                a, b = p[i["name"]], r[i["name"]]
                if (a != b) if i["type"] == "categorical" else abs(float(a) - float(b)) > 1e-9:
                    differs.append({"exp_no": int(r["exp_no"]), "input": i["name"], "planned": a,
                                    "actual": b.item() if hasattr(b, "item") else b})
    try:
        opt.add_results(campaign, setup, df[needed])
    except Exception as e:  # BayBE rejects settings that are not allowed
        raise HTTPException(422, f"could not add results: {e}")
    doc["planned"] = [p for p in doc["planned"] if p.get("exp_no") not in set(df.get("exp_no", []))]
    doc["status"] = "ready to train" if not doc["planned"] else "waiting for lab"
    if doc.get("confirm") and not doc["planned"]:
        verdict = _confirmation(doc, campaign)["verdict"]
        doc["status"] = {"confirmed": "finished (best run confirmed)", "not confirmed": "confirmation failed: keep optimizing"}.get(verdict, doc["status"])
    _save(exp_id, doc, campaign, f"results added ({source}, {via})", {"runs": _records(df), "settings_differ": differs})
    return {**_summary(doc, campaign), "settings_differ": differs}


@app.post("/experiments/{exp_id}/train")
def train(exp_id: str, body: TrainRequest):
    doc, campaign = _load(exp_id)
    done = len(campaign.measurements)
    if not done:
        raise HTTPException(409, "no results yet: run the starting design first")
    n = min(body.n or doc["runs_per_round"], doc["run_budget"] - done)
    if n <= 0:
        return {**_summary(doc, campaign), "suggestions": []}
    try:
        sug = opt.suggest(campaign, doc["setup"], n, seed=body.seed)
    except ValueError as e:
        raise HTTPException(400, str(e))
    first = _last_no(doc, done) + 1
    sug.insert(0, "exp_no", range(first, first + len(sug)))
    sug["source"], sug["decision"] = "suggested", "open"
    doc["planned"], doc["status"] = _records(sug), "next runs ready"
    _save(exp_id, doc, campaign, "suggested next runs", {"n": n, "seed": body.seed, "baybe": "0.15.0"})
    imp = opt.importance(campaign, doc["setup"]) if done >= 2 * len(doc["setup"]["inputs"]) + 1 else None
    return {**_summary(doc, campaign), "suggestions": doc["planned"],
            "importance": imp, "importance_note": "early estimate, firms up with more runs" if imp
            else f"not enough runs yet (needs {2 * len(doc['setup']['inputs']) + 1})"}


def _last_no(doc, done):
    return max([done] + [p["exp_no"] for p in doc["planned"]] + [doc.get("last_exp_no", 0)])


class ConfirmRequest(BaseModel):
    n: int = Field(default=2, ge=1, le=3)  # repeats of the best run


@app.post("/experiments/{exp_id}/confirm")
def confirm(exp_id: str, body: ConfirmRequest):
    """Plan 1-3 repeats of the best measured run. Allowed even when the budget is used."""
    doc, campaign = _load(exp_id)
    if not len(campaign.measurements):
        raise HTTPException(409, "no results yet")
    best, _ = opt.best_run(campaign, doc["setup"])
    if best is None:
        raise HTTPException(409, "no run passes every must-pass limit yet: nothing to confirm")
    names = [i["name"] for i in doc["setup"]["inputs"]]
    settings = _records(best[names].to_frame().T)[0]
    first = _last_no(doc, len(campaign.measurements)) + 1
    doc["planned"] = [{"exp_no": first + k, **settings, "source": "confirm", "decision": "accept"} for k in range(body.n)]
    doc["last_exp_no"] = first + body.n - 1
    doc["confirm"], doc["status"] = {"settings": settings, "n": body.n}, "confirming best"
    _save(exp_id, doc, campaign, f"confirm best run ({body.n} repeats)", settings)
    return {"planned": doc["planned"]}


class Decision(BaseModel):
    action: Literal["accept", "edit", "skip"]
    settings: dict | None = None  # for edit: the new settings
    reason: str | None = Field(default=None, max_length=300)


class OwnRun(BaseModel):
    settings: dict
    reason: str = Field(min_length=1, max_length=300)


def _check_settings(setup, settings):
    """The scientist's own or edited settings must be an allowed setting (ranges, steps, rules)."""
    names = [i["name"] for i in setup["inputs"]]
    if set(settings) != set(names):
        raise HTTPException(422, f"settings must give exactly: {names}")
    row = pd.DataFrame([settings])
    for i in setup["inputs"]:
        if i["type"] == "continuous":
            v = float(row[i["name"]].iloc[0])
            row[i["name"]] = round(i["lo"] + round((v - i["lo"]) / i["step"]) * i["step"], 6)
    if row.merge(opt.candidates(setup)).empty:
        raise HTTPException(422, "not an allowed setting (outside a range or blocked by a rule)")
    return _records(row)[0]


@app.patch("/experiments/{exp_id}/planned/{exp_no}")
def decide(exp_id: str, exp_no: int, body: Decision):
    """Accept, edit or skip a suggested run (U12). Edit and skip need a reason."""
    doc, campaign = _load(exp_id)
    run = next((p for p in doc["planned"] if p["exp_no"] == exp_no), None)
    if run is None:
        raise HTTPException(404, "no planned run with that number")
    if body.action != "accept" and not body.reason:
        raise HTTPException(422, f"{body.action} needs a reason")
    if body.action == "skip":
        doc["planned"].remove(run)
    elif body.action == "edit":
        run.update(_check_settings(doc["setup"], body.settings or {}))
        for k in [k for k in run if k.endswith(("_pred", "_low", "_high")) or k == "chance_to_pass"]:
            run.pop(k)  # predictions belonged to the old settings
    run["decision"] = body.action
    _save(exp_id, doc, campaign, f"run {exp_no} {body.action}", {"reason": body.reason, "settings": body.settings})
    return {"planned": doc["planned"]}


@app.post("/experiments/{exp_id}/runs")
def add_own_run(exp_id: str, body: OwnRun):
    """Add the scientist's own run to the plan."""
    doc, campaign = _load(exp_id)
    run = {"exp_no": _last_no(doc, len(campaign.measurements)) + 1, **_check_settings(doc["setup"], body.settings),
           "source": "own", "decision": "accept"}
    doc["planned"].append(run)
    doc["last_exp_no"] = run["exp_no"]
    _save(exp_id, doc, campaign, f"own run {run['exp_no']} added", {"reason": body.reason, "settings": run})
    return {"planned": doc["planned"]}
