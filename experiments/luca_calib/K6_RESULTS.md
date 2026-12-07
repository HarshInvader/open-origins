# K6 results: is the LUCA count invariant to taxon sampling on Moody et al.'s own data? (prereg v8)

**Sealed verdict: "not invariant" (confirmatory).** On the same 789 gene families, Moody et al.'s method
run by us on their 65-genome subsample gives an expected root count 1.83 times the one from their 700-genome
runs: S = 1.83, 95% bootstrap interval 1.68-2.02, entirely above the 1.5 threshold. G1 passed, so this is
their subsample reproduced, not a different pipeline. So the two counts cannot both be calibrated.

Numbers from `k6/k6_readout.py` (`results/k6/k6_readout.json`) and `k6/k6_filter_sensitivity.py`
(`results/k6/k6_filter_sensitivity.json`). Both scripts were committed before the final reweighting ran
(OPS-5, OPS-5b). One parse bug in the readout was fixed before it printed anything (OPS-6a). Operations
and pre-read checks: `k6/OPERATIONS.md`, OPS-1 to OPS-6a.

## Gates
- **G1, fidelity to their own subsample run: passed.** 591 families were scored by both. Spearman 0.834
  (needed ≥ 0.80). Our ΣPP 283.3 against their 318.5, a ratio of 0.889 (needed 0.85-1.15). 157 duplicate KO
  rows were averaged. 98 rows had no `test2_PP` and were skipped.
- **G2, completion: failed on enrichment, and the fallback leaves the verdict unchanged.**
  - 2 of 800 families failed: 1169 and 1194. Both crashed ALEobserve on arm64 with a boost `tgamma` overflow,
    reproduced by hand.
  - That is 0.25% overall, but 2 of the 6 families with ≥ 100 sequences, so failures are enriched among large
    families.
  - Neither failed family's KO is scored in all five 700-genome runs, so neither is a common family. S is
    1.825 whether they count as PP 0 or PP 1. Both give "not invariant".

## Primary readout
| | Value |
|---|---|
| Common families | 789 |
| ΣPP at 65 genomes (fitted O_R = 4.52) | 330.9 |
| ΣPP at 700 genomes (median of 5 runs) | 181.3 |
| **S** | **1.825 (95% CI 1.675-2.023)** |
| Same bootstrap, second seed (check) | 1.681-2.022 |
| S without the two degenerate families 1026 and 1188 | 1.830 |

## Family-filter sensitivity (IDEAS #14, reported only): not filter-sensitive
| Filter | Families | S | 95% CI |
|---|---:|---:|---|
| F0, all common | 789 | 1.83 | 1.68-2.02 |
| F1, both domains | 336 | 1.93 | 1.72-2.22 |
| F2, ≥ 25% occupancy in each domain | 104 | 2.16 | 1.83-2.60 |
| F3, present in ≥ 7 of 65 tips | 419 | 1.74 | 1.61-1.97 |
| F4, single-domain (contrast only) | 453 | 1.76 | 1.53-2.01 |

Every filter lands in "not invariant". Broad, two-domain families show the largest inflation.

## Reported without a rule
- **Prior root share.** The fitted O_R is 4.52 (x_root 91.8), with 798 families in the fit. The 2026-11-26 fit
  over 795 families gave 4.51.
- **Prior multiplier.** Under a flat prior the 65-genome ΣPP is 20.4. The fitted prior multiplies it by 16.2.
  - **Treated as a possible artefact until K7 rules on it** (coordinator, 2026-12-08). It is not a finding. Rival
    explanations, listed before any further analysis:
    1. **Tree-size arithmetic.** A flat origination prior gives the root 1/(number of branches): 1/129 at 65
       tips, and about 1/1,399 at 700. So the fitted/flat multiplier grows with tree size by construction, and
       16× may say more about the baseline than about the fit.
    2. **No 700-genome comparator.** The 700-genome runs also use a fitted O_R, and their multiplier is not
       computed here. If it is as large or larger, the prior is not where the 65-vs-700 gap enters.
    3. **Weak identifiability of O_R on 800 families.** The fit is one global parameter on a sample (Δlog L
       181.7). A flat likelihood surface would let O_R absorb noise, and the multiplier would follow it.
    4. **Large or degenerate families.** Families 1026 and 1188 have flat origination likelihoods, so they are
       pure prior. They move S by 0.005, but their effect on the multiplier is not separated.
    5. **Real loss of signal.** With 65 tips, gene trees may not localise origins, so the prior dominates. This
       is the reading the lead suggests, and it is the one K7's regime-matched simulation can test.
  - Checks for rivals 1-2 (a flat-prior and fitted 700-genome multiplier on the same families) need the
    700-genome uml_rec files. K1 could not get them: data.bris refused connections on 2026-11-19 and 2026-11-20.
    A retry is cheap and is queued. Otherwise they wait for K7.
  - S_flat (0.11) compares a flat-prior 65 count with a fitted-prior 700 count, so it is not a like-for-like
    ratio.
- **Per-family agreement.** The Spearman correlation between 65 and 700 is 0.375. The deposited comparison
  made before the seal gave a Pearson correlation of 0.27.
- **Not computed yet:** the Bayes-factor share, the v7 control-set means, and the secondary jackknife J, which
  needs three half-taxa runs of its own.

## Checks before reading (OPS-6), all passed
- **Coverage.** 800 of 800 rows; 798 ok and 2 failed.
- **KO join.** Unique KOs. Family 16 → K00020 → 0.01249 matches `kegg1_cons.txt` by hand.
- **PP range.** Every PP is in [0, 1].
- **O_R.** Not at a bound. It moved 0.2% from the partial fit.
- **One finding: two degenerate families, kept in the readout.** Families 1026 and 1188 reconcile, but ALE's
  ML loss rates come out at 47 and 70, with an identical origination likelihood on every branch. Both
  therefore get pp_flat = 1/129 and pp 0.418.
  - They are the only two of 798 families like this.
  - Family 1179 came through the same tree-salvage path and is normal.
  - We read this as an ALE fit pathology on large families with short alignments, not a pipeline bug.
  - Dropping them changes S by 0.005.
- **Expectation.** The 2.0-2.2 ratio seen in the deposited numbers before the seal predicted roughly this
  result if G1 passed, so the result is not a surprise.

## Reading, as fixed in advance
"Not invariant" does not say which count is wrong. Deciding that needs K7: a simulation matched to this regime
at the 65-genome scale, still waiting on a runner. What K6 does establish: with the method and the families
held fixed, removing 635 of 700 genomes raises the expected LUCA content by about 80%. So the count is not a
property of LUCA alone. Where that sensitivity enters is open. The 16× prior multiplier is a lead with at least
four rival explanations (above), not a result.
