"""K6 readout: gates G1 and G2, primary readout S with its bootstrap interval, and the
quantities prereg v8 reports without a rule.

Prereg: docs/prereg/luca_k6_subsample_v8.md (sealed 2026-11-23). The prereg sealed the pipeline but
not a readout script. This script was written on 2026-12-08 from the prereg text alone and committed
BEFORE the final reweighting over all 800 families ran, so it could not be shaped by the answer.
Its sha256 is recorded in experiments/luca_calib/k6/OPERATIONS.md (OPS-5) at that commit.

Interpretation choices the prereg leaves open, fixed here before the answer exists:
  - "Reconciled by us" = status ok/done in root_pp.tsv and n_genes >= 2. Failed families are excluded
    from the main S and handled by G2's fallback (PP 0 and PP 1).
  - Moody's subsample PP for G1 = mean of the columns test1 and test2_PP, after averaging duplicate KO rows.
  - The bootstrap resamples common families with replacement, 2,000 times, seed 20261208, holding the
    fitted O_R fixed (the per-family PPs are not refitted). In each resample, the per-run 700-genome sums
    are recomputed and their median taken, as in the definition of S.
  - Verdict regions: invariant [0.80, 1.25]; not invariant (< 0.67 or > 1.5); otherwise inconclusive.
    If the 95% interval touches more than one region, the verdict is "inconclusive".

Run from the repo root:  python3 -I experiments/luca_calib/k6/k6_readout.py
Writes experiments/luca_calib/results/k6/k6_readout.json and prints it.
"""
import csv
import json
import math
import os
import random
import sys
from collections import defaultdict
from statistics import median

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # experiments/luca_calib
RUN = os.path.join(ROOT, "results", "k6", "s65_run", "ale_inferred")
SIM = os.path.join(ROOT, "results", "k6", "s65")
MOODY700 = os.path.join(ROOT, "raw", "moody", "COG_OR_reconciliation")
SUBS = os.path.join(ROOT, "raw", "moody_subsample", "Supp_data", "Subsample_test", "subsample_results.csv")
SAMPLE = os.path.join(ROOT, "k6", "family_sample_800.txt")
OUT = os.path.join(ROOT, "results", "k6", "k6_readout.json")
RUNS = (1, 2, 3, 4, 5)
N_BOOT = 2000
SEED = 20261208
OK = ("ok", "done")


def spearman(x, y):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            avg = (i + j) / 2 + 1
            for k in range(i, j + 1):
                r[order[k]] = avg
            i = j + 1
        return r
    rx, ry = ranks(x), ranks(y)
    n = len(x)
    mx, my = sum(rx) / n, sum(ry) / n
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    vx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    vy = math.sqrt(sum((b - my) ** 2 for b in ry))
    return cov / (vx * vy) if vx and vy else float("nan")


def region(s):
    if 0.80 <= s <= 1.25:
        return "invariant"
    if s < 0.67 or s > 1.5:
        return "not invariant"
    return "inconclusive"


def interval_verdict(lo, hi, point):
    """Inconclusive if the interval touches more than one verdict region."""
    regs = {region(lo), region(hi)}
    # an interval can skip over a region boundary pair, e.g. lo in 'not invariant' (<0.67) and hi in
    # 'invariant' passes through the inconclusive band 0.67-0.80; check the bands it crosses
    for edge in (0.67, 0.80, 1.25, 1.5):
        if lo < edge < hi:
            regs.add(region(edge - 1e-9))
            regs.add(region(edge + 1e-9))
    return region(point) if len(regs) == 1 else "inconclusive"


def load_ours():
    ko_of = {}
    with open(os.path.join(SIM, "ko_map.tsv")) as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            ko_of[row["family"]] = row["ko"]
    rows = {}
    with open(os.path.join(RUN, "root_pp.tsv")) as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            rows[row["family"]] = row
    return ko_of, rows


def load_700():
    runs = {}
    for i in RUNS:
        d = {}
        for line in open(os.path.join(MOODY700, "kegg%d_cons.txt" % i)):
            p = line.split()
            if len(p) == 2:
                d[p[0]] = float(p[1])
        runs[i] = d
    return runs


def load_subsample():
    acc = defaultdict(list)
    with open(SUBS) as fh:
        for row in csv.DictReader(fh):
            try:
                val = (float(row["test1"]), float(row["test2_PP"]))
            except (ValueError, KeyError):
                continue
            # OPS-6 fix: parse before touching acc, so an unparseable row does not leave an empty KO entry
            acc[row["KO"]].append(val)
    dups = sum(1 for v in acc.values() if len(v) > 1)
    out = {}
    for ko, vals in acc.items():
        t1 = sum(v[0] for v in vals) / len(vals)
        t2 = sum(v[1] for v in vals) / len(vals)
        out[ko] = (t1 + t2) / 2
    return out, dups


def main():
    sample = [l.strip() for l in open(SAMPLE) if l.strip() and not l.startswith("#")]
    ko_of, rows = load_ours()
    missing_rows = [f for f in sample if f not in rows]
    if missing_rows:
        print("root_pp.tsv lacks %d of the 800 sampled families (e.g. %s): the final reweighting has "
              "not run over all of them; refusing to read out." % (len(missing_rows), missing_rows[:5]),
              file=sys.stderr)
        return 2
    or_fit = json.load(open(os.path.join(RUN, "or_fit.json")))

    # ---------- G2: completion
    reconcilable = [f for f in sample if int(rows[f]["n_genes"]) >= 2]
    failed = [f for f in reconcilable if rows[f]["status"] not in OK]
    big = [f for f in reconcilable if int(rows[f]["n_genes"]) >= 100]
    fail_rate = len(failed) / len(reconcilable)
    fail_rate_big = (sum(1 for f in big if f in failed) / len(big)) if big else 0.0
    enrich = (fail_rate_big / fail_rate) if fail_rate > 0 else (0.0 if not failed else float("inf"))
    g2 = {"n_reconcilable": len(reconcilable), "n_failed": len(failed), "failed": failed,
          "fail_rate": fail_rate, "n_big": len(big), "fail_rate_big": fail_rate_big,
          "enrichment_big": enrich, "pass": bool(fail_rate <= 0.01 and enrich <= 1.5)}

    # ---------- common families
    runs = load_700()
    in_all5 = set.intersection(*(set(runs[i]) for i in RUNS))
    ok_fams = [f for f in reconcilable if rows[f]["status"] in OK]
    common = [f for f in ok_fams if ko_of.get(f) in in_all5]
    kos = [ko_of[f] for f in common]
    if len(set(kos)) != len(kos):
        print("two sampled families share a KO; the KO match is ambiguous: stop", file=sys.stderr)
        return 3

    def s_of(fams, col="pp"):
        num = sum(float(rows[f][col]) for f in fams)
        den = median(sum(runs[i][ko_of[f]] for f in fams) for i in RUNS)
        return num / den if den else float("nan"), num, den

    S, num, den = s_of(common)
    S_flat, num_flat, _ = s_of(common, "pp_flat")

    rng = random.Random(SEED)
    boots = []
    for _ in range(N_BOOT):
        draw = [common[rng.randrange(len(common))] for _ in common]
        boots.append(s_of(draw)[0])
    boots.sort()
    lo, hi = boots[int(0.025 * N_BOOT)], boots[int(0.975 * N_BOOT) - 1]

    verdict = interval_verdict(lo, hi, S)
    g2_alt = None
    if not g2["pass"]:
        # G2 fallback: failed families counted as PP 0 and as PP 1
        f_common = [f for f in failed if ko_of.get(f) in in_all5]
        all_f = common + f_common
        den_all = median(sum(runs[i][ko_of[f]] for f in all_f) for i in RUNS)
        s0 = num / den_all
        s1 = (num + len(f_common)) / den_all
        g2_alt = {"n_failed_common": len(f_common), "S_failed_pp0": s0, "S_failed_pp1": s1,
                  "region_pp0": region(s0), "region_pp1": region(s1)}
        if region(s0) != region(s1):
            verdict = "inconclusive"

    # ---------- G1: fidelity to their own subsample run
    subs, dups = load_subsample()
    g1_fams = [f for f in ok_fams if ko_of.get(f) in subs]
    ours = [float(rows[f]["pp"]) for f in g1_fams]
    theirs = [subs[ko_of[f]] for f in g1_fams]
    rho = spearman(ours, theirs) if len(g1_fams) > 2 else float("nan")
    sum_ratio = (sum(ours) / sum(theirs)) if sum(theirs) else float("nan")
    g1 = {"n_families": len(g1_fams), "duplicate_KO_rows_averaged": dups, "spearman": rho,
          "sum_ours": sum(ours), "sum_theirs": sum(theirs), "sum_ratio": sum_ratio,
          "pass": bool(rho >= 0.80 and 0.85 <= sum_ratio <= 1.15)}

    # ---------- reported without a rule
    mean700 = {f: sum(runs[i][ko_of[f]] for i in RUNS) / len(RUNS) for f in common}
    rho_65_700 = spearman([float(rows[f]["pp"]) for f in common], [mean700[f] for f in common])

    res = {
        "prereg": "docs/prereg/luca_k6_subsample_v8.md",
        "fit": {"O_R": or_fit.get("O_R"), "x_root": or_fit.get("x_root"),
                "n_families_fitted": or_fit.get("n_families")},
        "G1_fidelity": g1,
        "G2_completion": g2,
        "primary": {"n_common": len(common), "sum_pp65": num, "sum_pp700_median_of_runs": den,
                    "S": S, "ci95": [lo, hi], "n_boot": N_BOOT, "point_region": region(S),
                    "verdict": verdict, "G2_fallback": g2_alt,
                    "label": ("confirmatory" if g1["pass"] else
                              "non-confirmatory: G1 failed, so the verdict is 'cannot reproduce their subsample'")},
        "reported_without_rule": {"S_flat_prior": S_flat, "sum_pp65_flat_prior": num_flat,
                                  "multiplier_fitted_over_flat": (num / num_flat) if num_flat else None,
                                  "spearman_65_vs_700_per_family": rho_65_700,
                                  "not_computed_here": ["Bayes-factor share r(N-1) in [0.01, 10]",
                                                        "v7 known-ancient / known-young control means",
                                                        "secondary jackknife J (needs its own runs)"]},
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(res, fh, indent=1)
        fh.write("\n")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
