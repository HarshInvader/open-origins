"""K6 follow-up (reported only, not part of the sealed v8 verdict): rivals 1-2 for the 16x root-prior lead.

Written 2026-12-08 and committed BEFORE the 700-genome reconciliations were downloaded or read.

Input: Moody et al.'s constrained-topology run 1 (`Constrained_KO_1/<COG>/...uml_rec`, data.bris doi
10.5523/bris.405xnm7ei36d2cj65nrirg3ip, Non-Commercial Government Licence; kept under raw/, gitignored) for the
789 KOs common to K6's primary readout; their per-category root weights `KEGG1_OR.csv` (x_root = OR); and
`kegg1_cons.txt`.

Method (their O_R_Optimization.py rell, reimplemented): per file, p_root = exp(ll_root - ML) x_root / sum_e
exp(ll_e - ML) x_e, with x_e = 1 elsewhere. Flat: x_root = 1. Fitted: x_root = the category's OR. A KO in
several categories gets the mean over its files.

Validation, fixed now: the fitted p_root must reproduce kegg1_cons.txt (Spearman >= 0.95 and median absolute
difference <= 0.02). If not, our reading of their files is wrong and nothing below is interpreted.

Quantities and readings, fixed now:
  M700 = sum fitted / sum flat at 700 genomes (compare with M65 = 16.2 from K6).
  S_flat_like = sum PP_65(flat) / sum PP_700(flat, run 1): the like-for-like, prior-free ratio.
  - S_flat_like in [0.80, 1.25]: without priors the counts agree, so the 65-vs-700 gap enters through the
    root prior (supports the lead; rival 1 or 3 then decides why).
  - S_flat_like > 1.5 or < 0.67: the gap is already in the reconciliation likelihoods, so the prior is not
    where it enters (the lead is an artefact of comparing a fitted count with a flat one).
  - otherwise: unresolved.
  M700 >= M65 means a large multiplier is ordinary at 700 genomes too (rival 2).
Run 1 only (one of five bootstrap sets); disclosed.
"""
import csv
import importlib.util
import json
import math
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("k6_readout", os.path.join(HERE, "k6_readout.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)
RECS = os.path.join(R.ROOT, "raw", "moody_recs", "Constrained_KO_1")
OUT = os.path.join(R.ROOT, "results", "k6", "k6_prior_check.json")
M65 = 16.21


def lls(path):
    out = {}
    for line in open(path):
        if "Error" in line:
            return None
        if "branch" in line:
            p = line.split()
            e = p[1].split("(")[1].rstrip(")") if "(" in p[1] else p[1]
            out[int(e)] = float(p[-1])
    return out


def p_root(ll, x_root):
    root = max(ll)
    ml = max(ll.values())
    w = {e: math.exp(v - ml) * (x_root if e == root else 1.0) for e, v in ll.items()}
    return w[root] / sum(w.values())


def main():
    ko_of, rows = R.load_ours()
    runs = R.load_700()
    in_all5 = set.intersection(*(set(runs[i]) for i in R.RUNS))
    sample = [l.strip() for l in open(R.SAMPLE) if l.strip() and not l.startswith("#")]
    common = [f for f in sample if int(rows[f]["n_genes"]) >= 2 and rows[f]["status"] in R.OK and ko_of.get(f) in in_all5]
    kos = {ko_of[f]: f for f in common}
    orx = {r["Category"]: float(r["OR"]) for r in csv.DictReader(open(os.path.join(R.MOODY700, "KEGG1_OR.csv")))}
    flat, fit, missing = defaultdict(list), defaultdict(list), []
    for cat in sorted(os.listdir(RECS)):
        d = os.path.join(RECS, cat)
        if not os.path.isdir(d):
            continue
        for fn in os.listdir(d):
            k = fn.split("tre_")[1].split(".")[0]
            if k not in kos:
                continue
            ll = lls(os.path.join(d, fn))
            if ll is None:
                continue
            flat[k].append(p_root(ll, 1.0))
            fit[k].append(p_root(ll, orx[cat]))
    have = [k for k in kos if k in fit]
    missing = sorted(set(kos) - set(have))
    pf = {k: sum(v) / len(v) for k, v in flat.items()}
    pr = {k: sum(v) / len(v) for k, v in fit.items()}
    rho = R.spearman([pr[k] for k in have], [runs[1][k] for k in have])
    mad = sorted(abs(pr[k] - runs[1][k]) for k in have)[len(have) // 2]
    valid = bool(rho >= 0.95 and mad <= 0.02)
    res = {"n_common": len(kos), "n_with_700_recs": len(have), "missing": missing,
           "validation": {"spearman_fitted_vs_kegg1_cons": rho, "median_abs_diff": mad, "pass": valid}}
    if valid:
        s700_flat, s700_fit = sum(pf[k] for k in have), sum(pr[k] for k in have)
        s65_flat = sum(float(rows[kos[k]]["pp_flat"]) for k in have)
        s65_fit = sum(float(rows[kos[k]]["pp"]) for k in have)
        sfl = s65_flat / s700_flat
        reading = ("gap enters through the root prior" if 0.80 <= sfl <= 1.25 else
                   "gap already in the reconciliation likelihoods; prior is not where it enters"
                   if (sfl > 1.5 or sfl < 0.67) else "unresolved")
        res.update({"sum700_flat": s700_flat, "sum700_fitted_run1": s700_fit, "M700": s700_fit / s700_flat,
                    "M65": s65_fit / s65_flat, "S_flat_like": sfl, "S_fitted_run1": s65_fit / s700_fit,
                    "reading": reading, "M700_ge_M65": s700_fit / s700_flat >= M65})
    with open(OUT, "w") as fh:
        json.dump(res, fh, indent=1)
        fh.write("\n")
    print(json.dumps(res, indent=1))
    return 0 if valid else 3


if __name__ == "__main__":
    sys.exit(main())
