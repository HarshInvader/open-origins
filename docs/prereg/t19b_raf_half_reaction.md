# Pre-registration T19b: is the Xavier 2020 maxRAF below, inside or above atom-legal rewirings that also preserve degrees?

Status: **written 2026-12-08, not sealed.** Nothing under any null described here has been computed: no rewired
network, no maxRAF, no mixing number. Gates G1 and G2 run first and can only stop the study or demote a null;
they cannot change the decision rule. Sealed only after G1 and G2 have run and their results are recorded below.
Design advice from Fable (2026-12-08), adopted with the changes recorded in `docs/RESEARCH_STATE.md`.

**This is the second and last design in this line.** T19 (`docs/prereg/t19_raf_atom_balanced.md`) stopped at
its mixing gate. If T19b also fails G1, the line stops with no T19c, and the withdrawn reading stays withdrawn
with no replacement.

## Implementation note (2026-12-08, before any gate ran)

Code: `experiments/raf_null/scripts/t19b_core.py` and `t19b_gate1.py`. The identity check passes (maxRAF 1,357
through the T19b parser). Counting with this parser gives 5,588 movable units, not the figure implied above:
45 Pooling rows, 140 unbalanced as deposited (T19 counted 143 because it also scored 3 reactions that are Pooling rows or have a
molecule on both sides), 140 with a molecule on both sides (not movable, as in T17), and 126 with no
definite-formula stub (no half exists). B0 has 4,254 units. The invariant "directed reactant and product
counts" is checked as: per molecule, its reactant and product counts in one-way reactions, and its total count in
reversible reactions (whose stubs have no fixed direction, which is what the -d flip relies on). These are definitional corrections fixed before any
mixing number was computed; no rule changes.

## Why this exists, and what it can and cannot change

`experiments/raf_null/RESULTS.md` reported, from its null N1, that rewired copies give maxRAFs of 3,394-3,583
reactions against the real network's 1,357, and read that as "real metabolism is less autocatalytic than random
wiring with the same degrees". That reading was withdrawn on 2026-11-26, because N1 leaves almost every rewired
reaction chemically impossible (Basler et al. 2011, doi:10.1093/bioinformatics/btr145). T19 tried to replace it
and could not mix the network enough.

- **Unchanged whatever T19b finds:** the `raf_null` verdict ("within null"). It rests on N3m, the degree-matched
  random food set, which rewires nothing.
- **Low stakes, stated plainly.** T19b settles a withdrawn side sentence. Its one newsworthy outcome ("reversed")
  would need replication before being reported as more than one result.

## Data

As T19: Xavier, Hordijk, Kauffman, Steel & Martin 2020, Proc R Soc B 287:20192377, doi:10.1098/rspb.2019.2377,
dataset S4 (sha256 `85fc8b6c…`), and the KEGG formula table from T19 (sha256 `c16698c2…`, gitignored, rebuilt by
`experiments/raf_null/scripts/t19_fetch_formulas.py`). Observed maxRAF: 1,357 reactions, already computed and
recorded by `raf_null`; not recomputed except as the identity check below.

**One parser.** `load.py` and `t19_gate1.py` currently parse dataset S4 separately. T19b uses a single parser that
keeps stoichiometry and side, and converts to `cnet.CNet` only at the end. The unrewired network passed through
the T19b path must give a maxRAF of exactly 1,357; if not, the study stops (a parser or catalyst-attachment bug).
This reveals nothing, because 1,357 is already known.

## The move: T17's half-reaction swap, adapted

- **Stubs.** A reaction is a list of (coefficient, molecule, side) stubs. The move works on these, never on the
  set-collapsed sides that `run_null.build` produces.
- **Movable units.** Every reaction except the 45 Pooling rows and the 143 that are unbalanced as deposited.
- **Halves.** A half is a nonempty proper subset of a unit's stubs, **drawn only from stubs with a definite
  formula**. Formula-less stubs (generic R/X/n formulas, molecules without a KEGG id, Peptide, Protein, and the
  pseudo-tokens) always stay in the kept part. A half's formula difference d = (products in the half) minus
  (reactants in the half), summed over elements with coefficients.
- **Why formula-less reactions can still move.** Exchanging two halves with equal d leaves each reaction's net
  elemental difference unchanged, whether or not that net difference could be verified to be zero. So no balance
  we could check is broken, and part of the 1,632 reactions T19 froze for containing a formula-less molecule
  become movable.
- **One move.** Pick a movable unit uniformly, one of its eligible halves uniformly, and a partner half uniformly
  among the current eligible halves with the same d in other units.
- **Reversibility.** Partners only within the same class. Reversible with reversible may also use the −d flip;
  one-way with one-way may not flip. This preserves every molecule's **directed** reactant and product counts.
- **Catalysts, reversibility flag and reaction id stay with the unit.** This is a substrate-network null. It
  breaks any coincidence of a cofactor being both catalyst and substrate of the same reaction; that is disclosed.
- **Food set: no protection.** Unlike T17's tier 0, the food set is an input, not a derived structure. A move may
  make a food molecule a product, and may create or destroy reactions whose reactants are all food. Rejecting
  those would condition the null on exactly the food-adjacency the RAF depends on. Every food molecule's reactant
  and product counts are preserved anyway.

**Rejection rules.** A move is rejected (and still counts as an attempt) if it would give: an empty side; a
molecule twice on one side, or on both sides, where the move creates that; a partner in the same unit; a stale
partner-index entry (T17's lazy index); a reaction equal to another unit's equation or its reverse; or no change.

**Invariants asserted on every draw:** each molecule's directed reactant and product counts; each reaction's net
formula over its definite stubs; catalysts, food set and Pooling rows identical to the real network.

**Chain length.** 20 attempted moves per movable unit, each draw started from the real network with its own seed.
G1 reports the mixing curve at 1, 2, 5, 10, 20 and 40 moves per unit. Rule fixed now: use 40 if the share changed
at 40 exceeds the share at 20 by more than 0.05; otherwise 20.

## Nulls

| Null | Role | Draws |
|---|---|---|
| **B**, as above | **decides** | 999 |
| **B0**, B restricted to the 4,264 verified-balanced reactions | reported only | 199 |
| **N1s**, degree-preserving permutation of reactant and product stubs, catalysts fixed, same frozen set as B, **no atom constraint** | reported only; isolates atom balance | 199 |
| **C**, B with no half containing a food molecule | reported only | 199 |

B and N1s differ only in atom balance. That is what lets the result say *why* the old N1 reading went wrong, if
it did, since N1 also shuffled catalysts.

## Gate G1: mixing (structure only, no maxRAF)

On 20 pilot draws of B, from a seed stream disjoint from every later run:

- **Gate 1a.** Share of directed reactions whose exact reaction no longer exists in the copy ≥ 0.30, and mean
  Jaccard overlap with the real reaction set < 0.80, over the whole network including frozen rows (T19's G1).
- **Gate 1b, new.** The same share ≥ 0.30 after deleting food molecules and the top 1% of molecules by degree from
  every reaction. Without this, swapping H2O, H+ and ATP/ADP halves could pass 1a while the carbon wiring stays
  intact.
- **Reported:** the share of each unit's stubs new to it, the share of units never moved, acceptance rate, the
  half-class size distribution, and rewire seconds per draw.
- **No food statistic** (for example the count of all-food-reactant reactions) is computed in G1; before the seal
  it would be a proxy for the result.

**Pre-stated ladder, decided on structure alone.** If G1 fails with reversibility classes kept separate, one retry
is allowed with cross-class swaps in the same orientation, disclosed as preserving side-degrees only. If that also
fails, the study stops: "not decidable", no T19c.

**Re-check on the real draws (T17's R4).** If the 999 real draws of B fail 1a or 1b, the verdict is "not
decidable" whatever the statistics say.

## Gate G2: blind calibration (flags and ranks only)

**The leak to avoid.** A draw of B is a draw from the very distribution 1,357 will be compared with, so printing
any null draw's maxRAF would show where the real value sits. G2 therefore prints flags and ranks only. Sizes are
written to `work/t19b_g2_sizes.jsonl`, which is not opened until the seal. Nothing is planted into the real
network, because the rank of "real plus a known change" in its own null would reveal the real rank.

- **Bases.** 20 draws of B from a seed stream disjoint from the real run.
- **Nested test.** For a network X, draw 39 copies of B started from X. X is flagged if its maxRAF is strictly
  beyond all 39 in one direction: a two-sided test at exactly 5%.
- **False-positive arm.** Each base is tested against its own nested null. **Pass if at most 3 of 20 are flagged**
  (4 or more at a true 5% rate has probability 1.6%).
- **Power arm.** On bases 1-10, plant a known change with the same legal move: propose batches of 200 moves and
  keep a batch only if the maxRAF moves in the wanted direction, stopping at ±30% of the base value or after 60
  batches. This gives 10 excess and 10 deficit plants, all atom-legal and degree-identical to their base,
  differing only in wiring. **Pass per direction: at least 8 of 10 flagged in the right direction, none in the
  wrong one.** A plant that cannot reach its dose counts as a miss.
- **±10% dose.** Reported only, as the minimum detectable effect. Dropped first if time runs short.

**Consequences, fixed now.** If the false-positive arm fails, B is descriptive only and decides nothing. If power
fails in one direction, an "inside" result cannot be read as "artefact confirmed" against that direction and is
reported as "not distinguishable" for it.

**Disclosed limit.** Hill-climbed plants are fragile by construction; a real pathway-level departure could be more
robust. G2 therefore gives an upper bound on the null's power, not a typical value.

## Decision rule (fixed before any null maxRAF is seen)

95% range = 2.5th to 97.5th percentile of the 999 draws of B; two one-sided empirical p-values,
(1 + #null ≥ obs)/1000 and (1 + #null ≤ obs)/1000. With obs = 1,357:

- **"Artefact confirmed (atom balance)"**: obs inside B's range **and** below N1s's 2.5th percentile. The old low
  reading came from chemically impossible reactions.
- **"Artefact, not from atom balance"**: obs inside both B and N1s. The old low reading came from N1's catalyst
  shuffling or from what it held fixed, not from atom balance.
- **"Reading restored"**: obs below B's 2.5th percentile. Real metabolism is less autocatalytic than atom-legal,
  degree-preserving rewirings too, and the withdrawn sentence is restored with B as its support.
- **"Reversed"**: obs above B's 97.5th percentile. A stronger claim than anything in `raf_null`; reported as a
  single result needing replication.

All are publishable and none can be chosen afterwards. Every outcome reports the B median, the distance from obs to
the nearer bound in reactions, the frozen share and the B0 outcome.

## Time

Draw cost is not measured yet; T17's rewire timing and `raf_null`'s maxRAF timings suggest 20-40 s. G2 would then
take roughly 4-9 hours and the real nulls 3-5 hours, on 3 workers at nice 20, run only when the laptop slot is free
of K6. **F3 carries over from T19:** if G1's median draw cost exceeds 60 s, real B drops to 199 draws, decided from
G1 timing alone. If the study runs past about two days of laptop time, it stops and reports where it stopped.

## What this cannot show

- Topology is not kinetics; nothing here shows a RAF ran prebiotically.
- **"Atom-legal", not "chemically feasible."** KEGG's protonation conventions are inconsistent, which is why 143
  reactions do not balance; the null conserves atoms, not thermodynamics.
- The sampler is not uniform over atom-legal networks: the proposal is not symmetric, as in T17. Disclosed, not
  corrected.
- An "inside" outcome is also what a weak null gives. Gate 1b and the power arm are the only guards against that,
  and they are not to be softened.
- The study tests our own withdrawn reading, not the authors' conclusion about cofactors in the food set.

## G1 result (2026-12-08): passed
20 pilot draws (seeds 919000-919019), `work/t19b_g1.json`, no maxRAF on any rewired network:
- Mixing curve, share of directed reactions changed (1a / 1b): 1 move per unit 0.231 / 0.198; 2: 0.342 / 0.295;
  5: 0.485 / 0.419; 10: 0.571 / 0.495; 20: 0.634 / 0.549; 40: 0.678 / 0.589.
- Chain length by the fixed rule: 20 (gain from 20 to 40 is 0.044 ≤ 0.05).
- **Gate 1a:** share changed 0.634 ≥ 0.30, Jaccard 0.225 < 0.80. **Gate 1b:** 0.549 ≥ 0.30 after deleting food
  and the top 1% of molecules by degree (103 molecules in all). Both pass.
- Reported: acceptance 8.1%; 23.9% of movable units never moved; mean stub novelty 0.555; 39,657 initial half
  classes, 27,514 of them singletons; rewiring 2.3 s per draw (median), so F3's 60 s limit is not triggered by
  rewiring alone.
G2 runs next.

## G2 result (2026-12-08): false-positive arm passed, power arm failed in both directions
`work/t19b_g2.json`. Flags only; `work/t19b_g2_sizes.jsonl` stays unopened until the real run is done.
- **False-positive arm: 1 of 20 bases flagged (≤ 3 needed): pass.** So B can decide.
- **Power arm: 0 of 10 plants reached ±30% in either direction, so 0 of 10 flagged: fail, both directions.**
  Invariants held on every plant.
- **Bug check, no sizes printed:** a separate diagnostic (seeds 5550001-2, not G2's) confirmed that a rewired
  network's CNet differs from the real one (4,066 reactant sets changed) and that maxRAF responds to rewiring.
  One +30% plant reached 25% of its dose in 60 batches: about 39 of each batch's 200 attempted moves are accepted,
  and 20 batches were kept. So the failure is the pre-registered plant budget (200 attempted moves × 60 batches)
  being too small to move maxRAF by 30%, not a code bug.
- **Not changed afterwards.** A larger budget would be a change made after seeing a gate fail, which is the
  post-hoc move that cost T17 its support arm. The rule fixed above applies: an "inside" result is reported as
  **"not distinguishable"** in both directions. "Below" and "above" still decide, since the false-positive arm
  passed. The failure is disclosed as a weakness of the plant as specified, not as evidence that B is weak.

## Seal (2026-12-08)
**Sealed after G1 and G2, before any maxRAF of the real nulls was computed.** Real run:
`experiments/raf_null/scripts/t19b_real.py`, which applies the decision rule above, including the R4 re-check
and the G2 consequences. N1s is implemented as degree-exact stub swaps within side types, rejecting duplicates.
Hashes: 55a033121a2beeb2 experiments/raf_null/scripts/t19b_real.py;52d9fd1006546194 experiments/raf_null/scripts/t19b_core.py;
