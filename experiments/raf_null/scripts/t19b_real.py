"""T19b real nulls and decision rule. Prereg docs/prereg/t19b_raf_half_reaction.md (sealed before this ran).

  B    999 draws, seeds 939000+k     (decides)
  B0   199 draws, seeds 949000+k     B restricted to fully formula-defined units
  N1s  199 draws, seeds 959000+k     degree-preserving stub swaps, catalysts fixed, same frozen set as B,
                                     no atom constraint
  C    199 draws, seeds 969000+k     B with no half containing a food molecule
Each draw starts from the real network, 20 attempted moves per movable unit (G1's chosen length).
Also re-checks gate 1a/1b on the first 20 draws of B (prereg's R4 re-check).
Writes work/t19b_real.json and work/t19b_real_sizes.json.
"""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t19b_core as T  # noqa: E402

WORK = T.EXP / "work"
PER_UNIT = 20
PLAN = {"B": (939000, 999), "B0": (949000, 199), "N1s": (959000, 199), "C": (969000, 199)}
_SN = None


def sn():
    global _SN
    if _SN is None:
        _SN = T.StubNet()
    return _SN


def n1s(seed):
    """Swap two stubs of the same side-type (one-way reactant, one-way product, reversible) between movable
    units; reject a duplicate within a side or across sides. Degrees exactly preserved, no atom constraint."""
    s = sn()
    mov = s.movable()[0]
    st = {u: list(s.st0[u]) for u in mov}
    slots = {}
    for u in mov:
        for j, (c, m, side) in enumerate(st[u]):
            key = "rev" if s.rev[u] else side
            slots.setdefault(key, []).append((u, j))
    keys = list(slots)
    w = np.array([len(slots[k]) for k in keys], float)
    w /= w.sum()
    rng = np.random.default_rng(seed)
    for _ in range(PER_UNIT * len(mov)):
        k = keys[rng.choice(len(keys), p=w)]
        L = slots[k]
        (u, i), (v, j) = L[int(rng.integers(len(L)))], L[int(rng.integers(len(L)))]
        if u == v:
            continue
        a, b = st[u][i], st[v][j]
        nu, nv = list(st[u]), list(st[v])
        nu[i] = (a[0], b[1], a[2])
        nv[j] = (b[0], a[1], b[2])
        if T.Rewirer._ok(nu) and T.Rewirer._ok(nv):
            st[u], st[v] = nu, nv
    out = [list(x) for x in s.st0]
    for u in mov:
        out[u] = st[u]
    return out


def job(task):
    null, seed, k = task
    s = sn()
    if null == "N1s":
        stubs = n1s(seed)
    else:
        rw = T.Rewirer(s, restrict_verified=(null == "B0"), no_food_halves=(null == "C"))
        rw.run(np.random.default_rng(seed), PER_UNIT)
        stubs = rw.stubs()
    inv = T.invariants(s, stubs)
    if null != "N1s" and not all(inv.values()):
        raise RuntimeError("invariant broken %s %d %s" % (null, seed, inv))
    mix = None
    if null == "B" and k < 20:
        mix = {"a": T.mixing(s, stubs), "b": T.mixing(s, stubs, T.hub_drop_set(s))}
    return null, k, T.maxraf_size(s, stubs), mix


def pct(v, q):
    return float(np.percentile(v, q))


def main():
    s = sn()
    size, ok = T.identity_check(s)
    if not ok:
        print("identity check failed", file=sys.stderr)
        return 2
    tasks = [(n, s0 + k, k) for n, (s0, cnt) in PLAN.items() for k in range(cnt)]
    sizes = {n: [None] * cnt for n, (_, cnt) in PLAN.items()}
    mixes = []
    with Pool(3) as pool:
        for i, (n, k, v, mix) in enumerate(pool.imap_unordered(job, tasks, chunksize=4)):
            sizes[n][k] = v
            if mix:
                mixes.append(mix)
            if i % 100 == 0:
                print("progress", i, "of", len(tasks), flush=True)
    (WORK / "t19b_real_sizes.json").write_text(json.dumps(sizes) + "\n")
    obs = T.OBSERVED
    summ = {}
    for n, v in sizes.items():
        N = len(v)
        summ[n] = {"n": N, "median": pct(v, 50), "p2.5": pct(v, 2.5), "p97.5": pct(v, 97.5),
                   "min": min(v), "max": max(v), "zero_draws": sum(1 for x in v if x == 0),
                   "p_ge_obs": (1 + sum(1 for x in v if x >= obs)) / (N + 1),
                   "p_le_obs": (1 + sum(1 for x in v if x <= obs)) / (N + 1)}

    def place(n):
        r = summ[n]
        return "below" if obs < r["p2.5"] else "above" if obs > r["p97.5"] else "inside"

    r4a = np.mean([m["a"]["share_changed"] for m in mixes])
    r4j = np.mean([m["a"]["jaccard"] for m in mixes])
    r4b = np.mean([m["b"]["share_changed"] for m in mixes])
    r4_pass = bool(r4a >= 0.30 and r4j < 0.80 and r4b >= 0.30)
    g2 = json.loads((WORK / "t19b_g2.json").read_text())
    power_high, power_low = g2["power"]["high"]["pass"], g2["power"]["low"]["pass"]
    pb, pn = place("B"), place("N1s")
    if not r4_pass:
        verdict = "not decidable (R4 re-check failed)"
    elif not g2["fp_pass"]:
        verdict = "B descriptive only (G2 false-positive arm failed)"
    elif pb == "below":
        verdict = "reading restored"
    elif pb == "above":
        verdict = "reversed"
    elif not (power_high and power_low):
        verdict = "not distinguishable (inside B, but G2 power failed: %s)" % (
            "both directions" if not (power_high or power_low) else ("high" if not power_high else "low"))
    elif pn == "below":
        verdict = "artefact confirmed (atom balance)"
    else:
        verdict = "artefact, not from atom balance"
    b = summ["B"]
    res = {"obs": obs, "verdict": verdict, "placement": {n: place(n) for n in PLAN}, "summary": summ,
           "distance_to_nearer_B_bound": min(abs(obs - b["p2.5"]), abs(obs - b["p97.5"])),
           "R4_recheck": {"share_changed_1a": r4a, "jaccard_1a": r4j, "share_changed_1b": r4b, "pass": r4_pass},
           "frozen_share": 1 - len(s.movable()[0]) / len(s.st0),
           "G2": {"fp_pass": g2["fp_pass"], "power_high": power_high, "power_low": power_low}}
    (WORK / "t19b_real.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
