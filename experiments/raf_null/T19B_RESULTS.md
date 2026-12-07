# T19b result: not distinguishable. The real maxRAF sits inside the atom-legal null, but that null's power check failed.

**Sealed verdict: "not distinguishable (inside B; G2 power failed in both directions)".** The real network's
maxRAF (1,357 reactions) lies inside the 95% range of null B, the atom-legal, degree-preserving half-reaction
swap: median 1,427, range 1,315-1,551, one-sided p (≤ obs) = 0.101. It lies far below N1s, the same frozen set and
catalysts with no atom constraint: median 2,535, range 2,454-2,603. Had G2's power arm passed, this pattern would
have read "artefact confirmed (atom balance)". It did not pass, so the prereg's rule gives "not distinguishable",
and that is the verdict.

Prereg: `docs/prereg/t19b_raf_half_reaction.md`. It was written before any run, and sealed in 63233f0 after
G1 and G2 but before any real-null maxRAF was computed. Scripts are in `scripts/t19b_*.py`. Outputs are copied
to `scripts_out/t19b_{g1,g2,real}.json`.

## What ran
- **G1 mixing: passed.** 63% of directed reactions changed and Jaccard was 0.22. After deleting food molecules
  and the top 1% of molecules by degree, 55% still changed. 20 moves per unit. The R4 re-check on the real draws
  passed with the same numbers.
- **G2 false-positive arm: passed** (1 of 20 flagged).
- **G2 power arm: failed in both directions.** No hill-climbed plant reached ±30% within the pre-registered
  budget of 60 batches of 200 attempted moves. A diagnostic that printed no sizes found no code bug: one plant
  reached about 25% of its dose. The budget was not enlarged after the failure.
- **Real nulls:** B ×999, and B0, N1s and C ×199 each. No draw collapsed to 0. 7.5% of reactions are frozen.

| Null | Role | Median | 2.5-97.5% | p(null ≤ obs) | obs is |
|---|---|---:|---|---:|---|
| **B**, atom-legal half swap | decides | 1,427 | 1,315-1,551 | 0.101 | inside |
| B0, verified-balanced units only | reported | 1,394 | 1,290-1,523 | 0.275 | inside |
| N1s, degree swap, no atom constraint | reported | 2,535 | 2,454-2,603 | 0.005 | below |
| C, no food in any half | reported | 1,425 | 1,286-1,580 | 0.185 | inside |

Observed: 1,357. Distance to the nearer B bound: 42 reactions.

## What this does and does not say
- **Descriptively, atom balance accounts for the old gap.** Without an atom constraint, rewired copies reach
  about 2,500 reactions. N1 earlier gave 3,394-3,583, and also shuffled catalysts. Requiring atom-legal reactions
  brings the null down to about 1,430, and the real 1,357 sits inside that range. Neither the B0 nor the C variant
  changes the picture.
- **But the sealed verdict cannot say "artefact confirmed".** G2 could not show that B would have flagged a ±30%
  departure. As specified, the plant was too weak to get there, so an "inside" reading is not evidence that
  nothing is there.
- **The withdrawn sentence stays withdrawn.** "Real metabolism is less autocatalytic than random wiring with the
  same degrees" is not restored: obs is not below B. This is the second and last design in this line. There is
  no T19c.
- **Unchanged:** the `raf_null` verdict ("within null", from N3m).
- **Limits** (from the prereg): "atom-legal" is not "chemically feasible"; the sampler is not uniform; and
  catalyst-substrate coincidences are broken by construction.
