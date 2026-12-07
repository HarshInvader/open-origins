"""K6 family-filter sensitivity (IDEAS #14), reported only. Never changes the sealed K6 verdict.

Why: Tobiasson et al. 2026 vs McInerney & Martin 2026 showed that a soft-core pangenome filter can
reverse an ancestral-content conclusion. K6's S sums root PPs over families; if the verdict depends on
which families are summed, that has to be said alongside it.

Fixed on 2026-12-08, committed BEFORE the final K6 reweighting ran, so no filter could be chosen by
its effect. Occupancy comes from the 65-genome input alignments only (which tips a family contains),
never from any PP.

Filters (all defined on the families common to K6's primary readout):
  F0  all common families                                   (= the primary readout)
  F1  present in both domains (>= 1 archaeal and >= 1 bacterial tip)
  F2  broad: occupancy >= 0.25 in each domain
  F3  patchy removed: present in >= 7 of the 65 tips (10%)
  F4  single-domain families only (the complement of F1), for contrast

Rule, fixed now: K6's headline is called **filter-sensitive** if the point S of any of F1-F3 falls in a
different verdict region from F0's, or if any of F1-F3 has a bootstrap interval that touches a region
F0's interval does not. F4 is a contrast, not a filter, and is not used by the rule. "Filter-sensitive"
does not change the sealed verdict; it is reported next to it.

Run after k6_readout.py:  python3 -I experiments/luca_calib/k6/k6_filter_sensitivity.py
Writes experiments/luca_calib/results/k6/k6_filter_sensitivity.json
"""
import importlib.util
import json
import os
import random
import sys
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("k6_readout", os.path.join(HERE, "k6_readout.py"))
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

FASTA = os.path.join(R.SIM, "sample", "fasta")
TIPS = os.path.join(R.SIM, "tips.tsv")
OUT = os.path.join(R.ROOT, "results", "k6", "k6_filter_sensitivity.json")
SEED = 20261209


def occupancy():
    dom = {}
    for line in open(TIPS).read().splitlines()[1:]:
        t, d = line.split("\t")
        dom[t] = d
    n_a = sum(1 for d in dom.values() if d == "Archaea")
    n_b = sum(1 for d in dom.values() if d == "Bacteria")
    occ = {}
    for fn in os.listdir(FASTA):
        if not fn.endswith(".fasta"):
            continue
        tips = set()
        for line in open(os.path.join(FASTA, fn)):
            if line.startswith(">"):
                tips.add(line[1:].strip().rsplit("_", 1)[0])
        a = sum(1 for t in tips if dom.get(t) == "Archaea")
        b = sum(1 for t in tips if dom.get(t) == "Bacteria")
        unknown = sum(1 for t in tips if t not in dom)
        occ[fn[:-6]] = {"a": a, "b": b, "tips": len(tips), "unknown": unknown,
                        "occ_a": a / n_a, "occ_b": b / n_b}
    return occ, n_a, n_b


def main():
    ko_of, rows = R.load_ours()
    sample = [l.strip() for l in open(R.SAMPLE) if l.strip() and not l.startswith("#")]
    if any(f not in rows for f in sample):
        print("root_pp.tsv does not cover all 800 families; run after the final reweighting", file=sys.stderr)
        return 2
    runs = R.load_700()
    in_all5 = set.intersection(*(set(runs[i]) for i in R.RUNS))
    common = [f for f in sample if int(rows[f]["n_genes"]) >= 2 and rows[f]["status"] in R.OK
              and ko_of.get(f) in in_all5]
    occ, n_a, n_b = occupancy()
    unknown_tips = sum(occ[f]["unknown"] for f in common if f in occ)

    filters = {
        "F0_all": lambda o: True,
        "F1_both_domains": lambda o: o["a"] >= 1 and o["b"] >= 1,
        "F2_broad_25pct_each": lambda o: o["occ_a"] >= 0.25 and o["occ_b"] >= 0.25,
        "F3_patchy_removed_ge7": lambda o: o["tips"] >= 7,
        "F4_single_domain_contrast": lambda o: not (o["a"] >= 1 and o["b"] >= 1),
    }

    def s_of(fams):
        num = sum(float(rows[f]["pp"]) for f in fams)
        den = median(sum(runs[i][ko_of[f]] for f in fams) for i in R.RUNS)
        return num / den if den else float("nan")

    res = {}
    for name, keep in filters.items():
        fams = [f for f in common if f in occ and keep(occ[f])]
        if len(fams) < 10:
            res[name] = {"n": len(fams), "note": "fewer than 10 families; not scored"}
            continue
        rng = random.Random(SEED)
        boots = sorted(s_of([fams[rng.randrange(len(fams))] for _ in fams]) for _ in range(R.N_BOOT))
        lo, hi = boots[int(0.025 * R.N_BOOT)], boots[int(0.975 * R.N_BOOT) - 1]
        s = s_of(fams)
        res[name] = {"n": len(fams), "S": s, "ci95": [lo, hi], "point_region": R.region(s),
                     "interval_verdict": R.interval_verdict(lo, hi, s)}

    def regions_touched(lo, hi):
        regs = {R.region(lo), R.region(hi)}
        for edge in (0.67, 0.80, 1.25, 1.5):
            if lo < edge < hi:
                regs |= {R.region(edge - 1e-9), R.region(edge + 1e-9)}
        return regs

    base = res["F0_all"]
    sensitive, why = False, []
    for name in ("F1_both_domains", "F2_broad_25pct_each", "F3_patchy_removed_ge7"):
        r = res.get(name, {})
        if "S" not in r:
            continue
        if r["point_region"] != base["point_region"]:
            sensitive = True
            why.append("%s point S in '%s' vs F0 '%s'" % (name, r["point_region"], base["point_region"]))
        extra = regions_touched(*r["ci95"]) - regions_touched(*base["ci95"])
        if extra:
            sensitive = True
            why.append("%s interval touches %s, F0's does not" % (name, sorted(extra)))

    out = {"note": "reported only; does not change the sealed K6 verdict", "n_archaea": n_a, "n_bacteria": n_b,
           "unknown_tip_labels_in_common_families": unknown_tips, "filters": res,
           "filter_sensitive": sensitive, "reasons": why}
    with open(OUT, "w") as fh:
        json.dump(out, fh, indent=1)
        fh.write("\n")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
