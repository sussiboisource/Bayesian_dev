"""End-to-end check of the v1 API on a toy HPLC case.   Run: python -I backend/test_api.py

made by Akshay Agrawal, intern at DRL
"""

import os
import sys
import tempfile

os.environ["BAYES_DB"] = os.path.join(tempfile.mkdtemp(), "test.db")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient  # noqa: E402

from api import app  # noqa: E402

SETUP = {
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


def lab(run):  # toy HPLC, same as optimizer._demo
    col = {"C18": 0.0, "Phenyl-hexyl": 0.4, "Polar-embedded": 0.15}[run["Column"]]
    rs = 2.3 - 3 * (run["pH"] - 3.6) ** 2 - 0.002 * (run["Temp"] - 38) ** 2 - 0.004 * (run["tG"] - 22) ** 2 + col - 0.4
    keep = {k: run[k] for k in ("exp_no", "pH", "Temp", "tG", "Column")}
    return {**keep, "Rs": max(rs, 0.2), "RunTime": run["tG"] + 3, "Tailing": 1.2 + 0.9 * (run["pH"] - 3.0) - 0.01 * (run["Temp"] - 25)}


def main():
    c = TestClient(app)

    # bad setups are refused before anything is stored
    bad = {**SETUP, "inputs": [{**SETUP["inputs"][0], "lo": 5.0}] + SETUP["inputs"][1:]}
    assert c.post("/experiments", json={"name": "x", "setup": bad, "run_budget": 8}).status_code == 422
    block_all = {**SETUP, "rules": [{"all": [["pH", ">=", 3.0]], "reason": "test"}]}
    assert c.post("/experiments", json={"name": "x", "setup": block_all, "run_budget": 8}).status_code == 400

    r = c.post("/experiments", json={"name": "API X related substances", "setup": SETUP, "run_budget": 7})
    assert r.status_code == 200, r.text
    eid = r.json()["id"]
    assert c.post(f"/experiments/{eid}/train", json={}).status_code == 409  # no results yet

    start = c.post(f"/experiments/{eid}/design", json={"n": 5}).json()["runs"]
    assert [s["exp_no"] for s in start] == [1, 2, 3, 4, 5]

    # out-of-range result is refused
    wrong = {**lab(start[0]), "pH": 9.0}
    assert c.post(f"/experiments/{eid}/results", json={"runs": [wrong]}).status_code == 422

    # run sheet -> fill 4 of 5 in Excel -> upload: the empty row is reported as still waiting
    import io
    import pandas as pd
    sheet = pd.read_excel(io.BytesIO(c.get(f"/experiments/{eid}/runsheet").content))
    assert list(sheet.columns) == ["exp_no", "pH", "Temp", "tG", "Column", "Rs", "RunTime", "Tailing", "notes"]
    filled = pd.DataFrame([lab(r) for r in sheet.to_dict("records")[:4]] + [sheet.to_dict("records")[4]])
    filled.loc[0, "Temp"] += 1  # the lab ran exp 1 one degree warmer
    buf = io.BytesIO()
    filled.to_excel(buf, index=False)
    up = c.post(f"/experiments/{eid}/results/file", files={"file": ("sheet.xlsx", buf.getvalue())}).json()
    assert up["runs_done"] == 4 and up["still_waiting"] == [5], up
    assert up["settings_differ"][0]["exp_no"] == 1 and up["settings_differ"][0]["input"] == "Temp"
    csv = pd.DataFrame([lab(start[4])]).to_csv(index=False).encode()
    assert c.post(f"/experiments/{eid}/results/file", files={"file": ("r.csv", csv)}).json()["status"] == "ready to train"

    # suggestion decisions: skip needs a reason; edit must be an allowed setting; own run
    t = c.post(f"/experiments/{eid}/train", json={}).json()
    s = t["suggestions"][0]
    assert s["Rs_low"] <= s["Rs_pred"] <= s["Rs_high"] and 0 <= s["chance_to_pass"] <= 1
    assert not (s["pH"] > 4.2 and s["Temp"] > 40)
    no = s["exp_no"]
    assert no == 6 and t["importance"] is None and "not enough runs" in t["importance_note"]
    assert c.patch(f"/experiments/{eid}/planned/{no}", json={"action": "skip"}).status_code == 422
    blocked = {"pH": 4.4, "Temp": 44, "tG": 20, "Column": "C18"}
    assert c.patch(f"/experiments/{eid}/planned/{no}", json={"action": "edit", "settings": blocked, "reason": "x"}).status_code == 422
    ok = {"pH": 3.62, "Temp": 38, "tG": 21, "Column": "Phenyl-hexyl"}  # 3.62 snaps to the 0.1 step
    run = c.patch(f"/experiments/{eid}/planned/{no}", json={"action": "edit", "settings": ok, "reason": "know this area"}).json()["planned"][0]
    assert run["pH"] == 3.6 and run["decision"] == "edit" and "Rs_pred" not in run
    own = c.post(f"/experiments/{eid}/runs", json={"settings": {**ok, "tG": 25}, "reason": "check longer gradient"}).json()["planned"]
    assert [p["exp_no"] for p in own] == [6, 7] and own[1]["source"] == "own"
    c.post(f"/experiments/{eid}/results", json={"runs": [lab(p) for p in own]})

    assert c.post(f"/experiments/{eid}/train", json={}).json()["suggestions"] == []  # budget 7 used
    exp = c.get(f"/experiments/{eid}").json()
    assert exp["runs_done"] == 7 and exp["stop_reason"] in ("budget used", "target met: confirm it")
    assert exp["best_run"]["Tailing"] <= 2.0
    # confirm the best run with 2 repeats (allowed after the budget): toy lab is noise-free, so it confirms
    plan = c.post(f"/experiments/{eid}/confirm", json={"n": 2}).json()["planned"]
    assert [p["exp_no"] for p in plan] == [8, 9] and all(p["source"] == "confirm" for p in plan)
    done = c.post(f"/experiments/{eid}/results", json={"runs": [lab(p) for p in plan]}).json()
    assert done["confirmation"]["verdict"] == "confirmed" and done["status"] == "finished (best run confirmed)", done
    exp = c.get(f"/experiments/{eid}").json()
    assert [h["action"] for h in exp["history"]][:3] == ["created", "starting design", "results added (lab, file sheet.xlsx)"]
    assert len(c.get("/experiments").json()) == 1
    assert c.get("/experiments/nope").status_code == 404
    print("best:", exp["best_run"], "| stop:", exp["stop_reason"])
    print("api test passed")


if __name__ == "__main__":
    main()
