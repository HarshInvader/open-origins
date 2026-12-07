"""K6 secondary readout J (prereg v8, "Secondary readout (jackknife)"). Written 2026-12-08 and committed
BEFORE any half-taxa draw was run.

J = mean over draws (seeds 11, 12, 13) of ΣPP_half / ΣPP_65, summed over the families common to all: matched by
KO, reconciled ok (n_genes >= 2, status ok/done) in s65 and in every draw. Each draw's O_R is refitted on its own
families by the sealed pipeline. Verdict as sealed:
  J > 1.25 and all three ratios > 1  -> "the count rises as taxa are removed"
  J < 0.80 and all three ratios < 1  -> "the count falls as taxa are removed"
  0.80 <= J <= 1.25                   -> "no trend"
  otherwise                           -> "inconclusive"
(If J > 1.25 or J < 0.80 without the all-three condition, the result is inconclusive.)
Run: python -I experiments/luca_calib/k6/k6_jackknife.py   Writes results/k6/k6_jackknife.json
"""
import csv
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K6 = os.path.join(ROOT, "results", "k6")
SEEDS = (11, 12, 13)
OK = ("ok", "done")


def load(run, simdir):
    ko = {r["family"]: r["ko"] for r in csv.DictReader(open(os.path.join(K6, simdir, "ko_map.tsv")), delimiter="\t")}
    out = {}
    for r in csv.DictReader(open(os.path.join(K6, run, "ale_inferred", "root_pp.tsv")), delimiter="\t"):
        if r["status"] in OK and int(r["n_genes"]) >= 2:
            out[ko[r["family"]]] = float(r["pp"])
    return out


def main():
    base = load("s65_run", "s65")
    draws = {}
    for s in SEEDS:
        d = "half%d" % s
        if not os.path.exists(os.path.join(K6, d + "_run", "ale_inferred", "root_pp.tsv")):
            print("draw %d not finished; refusing" % s, file=sys.stderr)
            return 2
        draws[s] = load(d + "_run", d)
    common = sorted(set(base).intersection(*(set(v) for v in draws.values())))
    den = sum(base[k] for k in common)
    ratios = {s: sum(draws[s][k] for k in common) / den for s in SEEDS}
    J = sum(ratios.values()) / len(SEEDS)
    if J > 1.25 and all(r > 1 for r in ratios.values()):
        v = "the count rises as taxa are removed"
    elif J < 0.80 and all(r < 1 for r in ratios.values()):
        v = "the count falls as taxa are removed"
    elif 0.80 <= J <= 1.25:
        v = "no trend"
    else:
        v = "inconclusive"
    o_r = {s: json.load(open(os.path.join(K6, "half%d_run" % s, "ale_inferred", "or_fit.json")))["O_R"] for s in SEEDS}
    res = {"n_common": len(common), "sum_pp65": den, "ratios": ratios, "J": J, "verdict": v, "O_R_per_draw": o_r}
    with open(os.path.join(K6, "k6_jackknife.json"), "w") as fh:
        json.dump(res, fh, indent=1)
        fh.write("\n")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
