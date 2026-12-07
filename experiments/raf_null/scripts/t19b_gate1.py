"""T19b gate G1: mixing only (no maxRAF on any rewired network). Prereg docs/prereg/t19b_raf_half_reaction.md.

20 pilot draws of null B, seeds 919000-919019 (disjoint from every later stream: G2 uses 929xxx, real B 939xxx).
Reports the mixing curve at 1, 2, 5, 10, 20, 40 attempted moves per movable unit, gate 1a/1b at the chosen
length, acceptance, units never moved, stub novelty, half-class sizes, and rewire seconds per draw.
Run after K6 frees the laptop:  nice -n 20 .venv/bin/python -I experiments/raf_null/scripts/t19b_gate1.py
Writes experiments/raf_null/work/t19b_g1.json
"""
import json
import sys
import time
from collections import Counter
from pathlib import Path
from statistics import mean, median

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t19b_core as T  # noqa: E402

SEEDS = range(919000, 919020)
CHECKPOINTS = (1, 2, 5, 10, 20, 40)
OUT = T.EXP / "work" / "t19b_g1.json"


def main():
    sn = T.StubNet()
    size, ok = T.identity_check(sn)
    if not ok:
        print("identity check failed: maxRAF %d != %d; stop" % (size, T.OBSERVED), file=sys.stderr)
        return 2
    drop = T.hub_drop_set(sn)
    curves, gate, times, acc, never, novelty = {c: [] for c in CHECKPOINTS}, [], [], [], [], []
    classes = None
    for seed in SEEDS:
        rng = np.random.default_rng(seed)
        t0 = time.time()
        rw = T.Rewirer(sn)
        if classes is None:
            classes = Counter(len(v) for v in rw.index.values())
        n, done, accepted = len(rw.mov), 0, 0
        for c in CHECKPOINTS:
            while done < c * n:
                accepted += rw.step(rng)
                done += 1
            st = rw.stubs()
            curves[c].append({"a": T.mixing(sn, st), "b": T.mixing(sn, st, drop)})
            if c == 20:
                times.append(time.time() - t0)
                inv = T.invariants(sn, st)
                if not all(inv.values()):
                    print("invariant broken at seed %d: %s" % (seed, inv), file=sys.stderr)
                    return 3
                acc.append(accepted / done)
                never.append(sum(1 for u in rw.mov if sorted(st[u]) == sorted(sn.st0[u])) / n)
                novelty.append(mean(len(set(st[u]) - set(sn.st0[u])) / len(st[u]) for u in rw.mov))

    def summ(c):
        a = [x["a"] for x in curves[c]]
        b = [x["b"] for x in curves[c]]
        return {"share_changed_1a": mean(x["share_changed"] for x in a), "jaccard_1a": mean(x["jaccard"] for x in a),
                "share_changed_1b": mean(x["share_changed"] for x in b)}

    curve = {c: summ(c) for c in CHECKPOINTS}
    length = 40 if curve[40]["share_changed_1a"] - curve[20]["share_changed_1a"] > 0.05 else 20
    g = curve[length]
    res = {
        "identity_maxRAF": size,
        "movable": len(sn.movable()[0]),
        "excluded": dict(sn.movable()[1]),
        "movable_B0": len(sn.movable(True)[0]),
        "hub_drop_set_size": len(drop),
        "mixing_curve": curve,
        "chosen_moves_per_unit": length,
        "gate_1a_pass": bool(g["share_changed_1a"] >= 0.30 and g["jaccard_1a"] < 0.80),
        "gate_1b_pass": bool(g["share_changed_1b"] >= 0.30),
        "acceptance_rate_at_20": mean(acc),
        "share_units_never_moved_at_20": mean(never),
        "mean_stub_novelty_at_20": mean(novelty),
        "half_class_sizes_initial": {"n_classes": sum(classes.values()),
                                     "singletons": classes.get(1, 0),
                                     "median": median(k for k, v in classes.items() for _ in range(v))},
        "rewire_seconds_per_draw_to_20": {"median": median(times), "max": max(times)},
        "note": "no maxRAF computed on any rewired network; no food statistic computed",
    }
    res["G1_pass"] = res["gate_1a_pass"] and res["gate_1b_pass"]
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
