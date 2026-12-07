"""T19b gate G2: blind calibration. Prereg docs/prereg/t19b_raf_half_reaction.md. Run only after G1 passes.

PRINTS FLAGS AND COUNTS ONLY. Every maxRAF size goes to work/t19b_g2_sizes.jsonl, which must not be opened
before the seal. Nothing is planted into the real network; the real network's maxRAF is never compared here.

  bases      20 draws of B, seeds 929000-929019 (disjoint from G1's 919xxx and the real run's 939xxx)
  nested     for a network X, 39 draws of B started from X (seed = 9290000 + 100*base + k, plants +50/+70);
             X is flagged 'high' / 'low' if its maxRAF is strictly above / below all 39
  FP arm     each base vs its own nested null; pass if <= 3 of 20 flagged
  power arm  bases 1-10 (indices 0-9): hill-climb plants to +30% and -30% with batches of 200 moves kept only if
             maxRAF moves the wanted way, <= 60 batches; a plant that misses its dose counts as a miss;
             pass per direction if >= 8 of 10 flagged the right way and none the wrong way
Moves per unit: read from work/t19b_g1.json (chosen_moves_per_unit). Workers: 3, run under nice 20.
Usage:  nice -n 20 .venv/bin/python -I experiments/raf_null/scripts/t19b_gate2.py
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t19b_core as T  # noqa: E402

WORK = T.EXP / "work"
SIZES = WORK / "t19b_g2_sizes.jsonl"
OUT = WORK / "t19b_g2.json"
N_BASE, N_NEST, N_POWER = 20, 39, 10
DOSE, BATCH, MAX_BATCH = 0.30, 200, 60
_SN = None


def sn():
    global _SN
    if _SN is None:
        _SN = T.StubNet()
    return _SN


def per_unit():
    return json.loads((WORK / "t19b_g1.json").read_text())["chosen_moves_per_unit"]


def draw(seed, start=None):
    rw = T.Rewirer(sn(), start=start)
    rw.run(np.random.default_rng(seed), per_unit())
    return rw.stubs()


def nested_flag(x_stubs, seed0):
    """Return ('high'|'low'|None, x_size, null sizes)."""
    x = T.maxraf_size(sn(), x_stubs)
    null = [T.maxraf_size(sn(), draw(seed0 + k, start=x_stubs)) for k in range(N_NEST)]
    flag = "high" if all(x > v for v in null) else "low" if all(x < v for v in null) else None
    return flag, x, null


def plant(base_stubs, direction, seed):
    """Hill-climb with the legal move from a base; returns (stubs, reached, base_size, final_size, batches)."""
    s = sn()
    rng = np.random.default_rng(seed)
    b0 = T.maxraf_size(s, base_stubs)
    target = b0 * (1 + DOSE) if direction == "high" else b0 * (1 - DOSE)
    cur, cur_size = base_stubs, b0
    for k in range(MAX_BATCH):
        rw = T.Rewirer(s, start=cur)
        for _ in range(BATCH):
            rw.step(rng)
        cand = rw.stubs()
        c = T.maxraf_size(s, cand)
        if (c > cur_size) if direction == "high" else (c < cur_size):
            cur, cur_size = cand, c
            if (cur_size >= target) if direction == "high" else (cur_size <= target):
                return cur, True, b0, cur_size, k + 1
    return cur, False, b0, cur_size, MAX_BATCH


def job(task):
    kind, i = task
    base = draw(929000 + i)
    if kind == "fp":
        flag, x, null = nested_flag(base, 9290000 + 100 * i)
        return {"arm": "fp", "base": i, "flag": flag, "x": x, "null": null}
    direction = kind
    p, reached, b0, final, nb = plant(base, direction, 9390000 + 2 * i + (direction == "low"))
    inv = T.invariants(sn(), p)
    flag, x, null = (None, final, []) if not reached else nested_flag(p, 9290000 + 100 * i + (50 if direction == "high" else 70))
    return {"arm": "power", "direction": direction, "base": i, "reached": reached, "batches": nb,
            "flag": flag, "invariants_ok": all(inv.values()), "base_size": b0, "x": x, "null": null}


def main():
    g1 = json.loads((WORK / "t19b_g1.json").read_text())
    if not g1.get("G1_pass"):
        print("G1 did not pass; G2 does not run", file=sys.stderr)
        return 2
    tasks = [("fp", i) for i in range(N_BASE)] + [(d, i) for i in range(N_POWER) for d in ("high", "low")]
    with Pool(3) as pool, open(SIZES, "w") as fh:
        results = []
        for r in pool.imap_unordered(job, tasks):
            fh.write(json.dumps(r) + "\n")   # sizes: sealed file, not opened before the seal
            fh.flush()
            results.append({k: v for k, v in r.items() if k not in ("x", "null", "base_size")})
            print("done", r["arm"], r.get("direction", ""), r["base"], "flag", r["flag"], flush=True)
    fp = [r for r in results if r["arm"] == "fp"]
    n_fp = sum(1 for r in fp if r["flag"])
    power = {}
    for d in ("high", "low"):
        rs = [r for r in results if r["arm"] == "power" and r["direction"] == d]
        right = sum(1 for r in rs if r["reached"] and r["flag"] == d)
        wrong = sum(1 for r in rs if r["flag"] and r["flag"] != d)
        power[d] = {"n": len(rs), "reached_dose": sum(r["reached"] for r in rs), "flagged_right": right,
                    "flagged_wrong": wrong, "invariants_ok": all(r["invariants_ok"] for r in rs),
                    "pass": right >= 8 and wrong == 0}
    res = {"fp_flagged": n_fp, "fp_pass": n_fp <= 3, "power": power,
           "note": "flags and counts only; sizes in t19b_g2_sizes.jsonl, unopened until the seal"}
    OUT.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
