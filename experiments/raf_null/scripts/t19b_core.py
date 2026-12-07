"""T19b core: one parser with stoichiometry, T17's half-reaction swap adapted to the Xavier 2020 network,
invariants, mixing, and conversion to cnet.CNet.

Prereg: docs/prereg/t19b_raf_half_reaction.md. Nothing in this module computes a maxRAF except
`identity_check`, which reproduces the already-recorded observed value (1,357) through the T19b path.

Design points from the prereg, implemented here:
  - Stubs are (coef, molecule, side). Sides are never set-collapsed until `to_cnet`.
  - Movable units: every reaction except the Pooling rows (a 'Pooling' catalyst token, as run_null.build
    defines them) and reactions that are fully formula-defined but unbalanced. A unit with a molecule on
    both sides is not movable (as T17).
  - Halves: nonempty subsets of the unit's DEFINITE-formula stubs (formula-less stubs always stay in the
    kept part), and never the whole unit. d = products minus reactants over the half.
  - Partners only within the same reversibility class; reversible units may also use the -d flip.
  - Catalysts, reversibility and ids stay with the unit. The food set is not protected.
  - Rejected: empty side, a molecule twice on a side or on both sides, partner in the same unit, stale
    index entry, an equation equal to another unit's (or its reverse), and no-ops.
"""
import re
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP))
import cnet  # noqa: E402
import run_null  # noqa: E402
from load import read  # noqa: E402

SRC = EXP / "raw" / "rspb20192377supp5.txt"
FORMULAS = EXP / "formulas.tsv"
OBSERVED = 1357
CID = re.compile(r"^C\d{5}$")
ELEM = re.compile(r"([A-Z][a-z]?)(\d*)")


# ---------------------------------------------------------------- parsing
def _side_stoich(s):
    """'2 C00001 + C00002' -> [(2, 'C00001'), (1, 'C00002')]; same tokenisation as load._side."""
    out = []
    for term in s.split(" + "):
        parts = term.strip().split()
        if not parts:
            continue
        coef = int(parts[0]) if len(parts) == 2 and parts[0].isdigit() else 1
        out.append((coef, parts[-1]))
    return out


def load_stoich():
    """load.read's reactions, plus coefficients, checked molecule-for-molecule against load.read."""
    food, rxns = read(SRC)
    eqs = []
    sec = None
    for line in SRC.read_text().splitlines():
        if line.startswith("<") and line.endswith(">") and "\t" not in line:
            sec = line.strip("<>")
            continue
        if sec == "reactions" and line.strip():
            eqs.append(line.split("\t")[1])
    assert len(eqs) == len(rxns), "reaction count mismatch between parsers"
    for r, eq in zip(rxns, eqs):
        lhs, rhs = re.split(r"\s*<=>\s*|\s*=>\s*", eq)
        r["lst"], r["rst"] = _side_stoich(lhs), _side_stoich(rhs)
        if [m for _, m in r["lst"]] != r["lhs"] or [m for _, m in r["rst"]] != r["rhs"]:
            raise RuntimeError("parser disagreement on reaction %s" % r["id"])
    return food, rxns


def name_to_kegg():
    out, sec = {}, None
    for line in SRC.read_text(encoding="utf-8", errors="replace").splitlines():
        t = line.strip()
        if t.startswith("<") and t.endswith(">"):
            sec = t
            continue
        if sec == "<molecules>" and t:
            p = line.split("\t")
            if len(p) > 1 and CID.fullmatch(p[1].strip()):
                for nm in p[0].split(";"):
                    out[nm.strip()] = p[1].strip()
    return out


def parse_formula(f):
    """Plain element string -> Counter, or None for generic (R/X/n) or anything else unparseable."""
    if not f or re.search(r"[RXn]", f) or re.search(r"[^A-Za-z0-9]", f):
        return None
    c, pos = Counter(), 0
    for m in ELEM.finditer(f):
        if m.start() != pos:
            return None
        pos = m.end()
        c[m.group(1)] += int(m.group(2)) if m.group(2) else 1
    return c if pos == len(f) else None


def formula_vectors(molecules):
    """{molecule token: tuple over a fixed element order, or None if formula-less}."""
    raw = {}
    for line in FORMULAS.read_text().splitlines():
        p = line.split("\t")
        if len(p) == 2:
            raw[p[0]] = p[1]
    n2k = name_to_kegg()
    parsed = {}
    for m in molecules:
        if m in run_null.PSEUDO:
            parsed[m] = None
            continue
        cid = m if CID.fullmatch(m) else n2k.get(m)
        parsed[m] = parse_formula(raw.get(cid)) if cid else None
    elems = sorted({e for c in parsed.values() if c for e in c})
    vec = {m: (tuple(c.get(e, 0) for e in elems) if c else None) for m, c in parsed.items()}
    return vec, elems


# ---------------------------------------------------------------- the network in stub form
class StubNet:
    def __init__(self):
        food, rxns = load_stoich()
        self.food, self.rxns = food, rxns
        self.net0, self.fidx, self.names, _, self.pool, _ = run_null.build()
        mols = {m for r in rxns for _, m in r["lst"] + r["rst"]}
        self.vec, self.elems = formula_vectors(mols)
        self.E = len(self.elems)
        self.st0 = [[(c, m, 0) for c, m in r["lst"]] + [(c, m, 1) for c, m in r["rst"]] for r in rxns]
        self.rev = [r["rev"] for r in rxns]

    def net_formula(self, stubs):
        """Net (products minus reactants) over the definite-formula stubs."""
        d = [0] * self.E
        for c, m, side in stubs:
            v = self.vec[m]
            if v is None:
                continue
            sg = c if side else -c
            for i, x in enumerate(v):
                d[i] += sg * x
        return tuple(d)

    def fully_defined(self, stubs):
        return all(self.vec[m] is not None for _, m, _ in stubs)

    def movable(self, restrict_verified=False):
        mov, why = [], Counter()
        for i, st in enumerate(self.st0):
            if i in self.pool:
                why["pooling"] += 1
                continue
            L = {m for _, m, s in st if s == 0}
            R = {m for _, m, s in st if s == 1}
            if L & R:
                why["molecule_on_both_sides"] += 1
                continue
            full = self.fully_defined(st)
            if full and any(self.net_formula(st)):
                why["unbalanced_as_deposited"] += 1
                continue
            if restrict_verified and not full:
                why["formula_less_B0"] += 1
                continue
            if not any(self.vec[m] is not None for _, m, _ in st):
                why["no_definite_stub"] += 1
                continue
            mov.append(i)
        return mov, why


def sig(stubs):
    return (tuple(sorted((m, c) for c, m, s in stubs if s == 0)), tuple(sorted((m, c) for c, m, s in stubs if s == 1)))


def canon(stubs, rev):
    a = sig(stubs)
    return min(a, (a[1], a[0])) if rev else a


class Rewirer:
    """T17's lazy-index half swap (t17_analysis.Rewirer), adapted as described in the module docstring."""

    def __init__(self, sn, restrict_verified=False, no_food_halves=False, start=None):
        """start: optional full stub list (e.g. a draw of B) to rewire from; movability is always judged on
        the real network, so the same units move in nested nulls (G2)."""
        self.sn = sn
        self.mov, self.why = sn.movable(restrict_verified)
        base = start if start is not None else sn.st0
        self.st = {u: list(base[u]) for u in self.mov}
        self.food = set(sn.food)
        self.no_food = no_food_halves
        self.eq = Counter(canon(base[i], sn.rev[i]) for i in range(len(base)))
        self.index, self.inidx, self.halves, self.hmap, self._hc = {}, set(), {}, {}, {}
        for u in self.mov:
            self._add(u)

    def _halves_of(self, stubs):
        key = tuple(stubs)
        hit = self._hc.get(key)
        if hit is not None:
            return hit
        n, full = len(stubs), (1 << len(stubs)) - 1
        dm = sum(1 << i for i, (c, m, s) in enumerate(stubs) if self.sn.vec[m] is not None)
        fm = sum(1 << i for i, (c, m, s) in enumerate(stubs) if m in self.food) if self.no_food else 0
        sv = []
        for c, m, s in stubs:
            v = self.sn.vec[m]
            sg = c if s else -c
            sv.append(tuple(sg * x for x in v) if v is not None else None)
        dl = {0: (0,) * self.sn.E}
        out = []
        # enumerate submasks of the definite-stub mask
        sub = dm
        masks = []
        while sub:
            masks.append(sub)
            sub = (sub - 1) & dm
        for mask in sorted(masks):
            if mask == full or (mask & fm):
                continue
            low = mask & -mask
            prev = dl.get(mask ^ low)
            if prev is None:  # build the chain for masks reached out of order
                prev = (0,) * self.sn.E
                rest = mask ^ low
                while rest:
                    b = rest & -rest
                    prev = tuple(a + x for a, x in zip(prev, sv[b.bit_length() - 1]))
                    rest ^= b
            d = tuple(a + x for a, x in zip(prev, sv[low.bit_length() - 1]))
            dl[mask] = d
            out.append((mask, d))
        res = (out, dict(out))
        self._hc[key] = res
        return res

    def _add(self, u):
        hs, hm = self._halves_of(self.st[u])
        P = self.sn.rev[u]
        for mask, d in hs:
            t = ((P, d), u, mask)
            if t not in self.inidx:
                self.inidx.add(t)
                self.index.setdefault((P, d), []).append((u, mask))
        self.halves[u], self.hmap[u] = hs, hm

    @staticmethod
    def _ok(stubs):
        L = [m for c, m, s in stubs if s == 0]
        R = [m for c, m, s in stubs if s == 1]
        return bool(L) and bool(R) and len(set(L)) == len(L) and len(set(R)) == len(R) and not (set(L) & set(R))

    def step(self, rng):
        u = self.mov[int(rng.integers(len(self.mov)))]
        hs = self.halves[u]
        if not hs:
            return False
        mask, d = hs[int(rng.integers(len(hs)))]
        P = self.sn.rev[u]
        fwd = self.index.get((P, d), [])
        neg = tuple(-x for x in d)
        rev = self.index.get((P, neg), []) if P else []
        n = len(fwd) + len(rev)
        if n <= 1:
            return False
        j = int(rng.integers(n))
        flip = j >= len(fwd)
        lst, jj = (rev, j - len(fwd)) if flip else (fwd, j)
        v, mv = lst[jj]
        if self.hmap[v].get(mv) != (neg if flip else d):
            self.inidx.discard(((P, neg if flip else d), v, mv))
            lst[jj] = lst[-1]
            lst.pop()
            return False
        if v == u:
            return False
        Su, Sv = self.st[u], self.st[v]
        g = [Su[i] for i in range(len(Su)) if mask >> i & 1]
        ku = [Su[i] for i in range(len(Su)) if not mask >> i & 1]
        g2 = [Sv[i] for i in range(len(Sv)) if mv >> i & 1]
        kv = [Sv[i] for i in range(len(Sv)) if not mv >> i & 1]
        if flip:
            g = [(c, m, 1 - s) for c, m, s in g]
            g2 = [(c, m, 1 - s) for c, m, s in g2]
        nu, nv = ku + g2, kv + g
        if not (self._ok(nu) and self._ok(nv)):
            return False
        cu_old, cv_old = canon(Su, P), canon(Sv, P)
        cu_new, cv_new = canon(nu, P), canon(nv, P)
        if {cu_new, cv_new} == {cu_old, cv_old}:          # no-op
            return False
        self.eq[cu_old] -= 1
        self.eq[cv_old] -= 1
        if self.eq[cu_new] > 0 or self.eq[cv_new] > 0 or cu_new == cv_new:   # duplicate equation
            self.eq[cu_old] += 1
            self.eq[cv_old] += 1
            return False
        self.eq[cu_new] += 1
        self.eq[cv_new] += 1
        self.st[u], self.st[v] = nu, nv
        self._add(u)
        self._add(v)
        return True

    def run(self, rng, per_unit):
        acc = 0
        for _ in range(per_unit * len(self.mov)):
            acc += self.step(rng)
        return acc

    def stubs(self):
        out = [list(s) for s in self.sn.st0]
        for u in self.mov:
            out[u] = list(self.st[u])
        return out


# ---------------------------------------------------------------- checks and conversion
def invariants(sn, stubs):
    def roles(sts):
        c = Counter()
        for i, st in enumerate(sts):
            for _, m, s in st:
                # a reversible reaction runs both ways, so its stubs have no fixed direction: the -d flip
                # keeps each molecule's count in reversible reactions, and its one-way reactant/product counts
                c[(m, "rev") if sn.rev[i] else (m, s)] += 1
        return c
    net_ok = all(sn.net_formula(a) == sn.net_formula(b) for a, b in zip(sn.st0, stubs))
    pool_ok = all(sorted(sn.st0[i]) == sorted(stubs[i]) for i in sn.pool)
    return {"directed_role_counts_kept": roles(sn.st0) == roles(stubs),
            "net_formula_kept_every_reaction": net_ok, "pooling_rows_unchanged": pool_ok}


def to_cnet(sn, stubs):
    """Same index order and set-collapse as run_null.build; catalysts and reversibility unchanged."""
    ix = sn.names
    lhs = [np.array(sorted({ix[m] for c, m, s in st if s == 0}), np.int64) for st in stubs]
    rhs = [np.array(sorted({ix[m] for c, m, s in st if s == 1}), np.int64) for st in stubs]
    return cnet.CNet(sn.net0.n_mol, lhs, rhs, sn.net0.rev, sn.net0.cats)


def identity_check(sn):
    """The unrewired network through the T19b path must give the recorded maxRAF of 1,357."""
    net = to_cnet(sn, sn.st0)
    fm = np.zeros(net.n_mol, bool)
    fm[sn.fidx] = True
    size = int(cnet.max_raf(net, fm).sum())
    return size, size == OBSERVED


def maxraf_size(sn, stubs):
    """maxRAF size of a stub network. Only G2 and the sealed real run may call this on rewired networks."""
    net = to_cnet(sn, stubs)
    fm = np.zeros(net.n_mol, bool)
    fm[sn.fidx] = True
    return int(cnet.max_raf(net, fm).sum())


def directed_sigs(sn, stubs, drop=frozenset()):
    out = set()
    for i, st in enumerate(stubs):
        kept = [x for x in st if x[1] not in drop]
        a = sig(kept)
        out.add(a)
        if sn.rev[i]:
            out.add((a[1], a[0]))
    return out


def mixing(sn, stubs, drop=frozenset()):
    real, new = directed_sigs(sn, sn.st0, drop), directed_sigs(sn, stubs, drop)
    changed = sum(1 for x in real if x not in new)
    return {"share_changed": changed / len(real), "jaccard": len(real & new) / len(real | new)}


def hub_drop_set(sn):
    """Food molecules plus the top 1% of molecules by substrate degree (gate 1b)."""
    deg = Counter(m for st in sn.st0 for _, m, _ in st)
    k = max(1, int(round(0.01 * len(deg))))
    top = {m for m, _ in deg.most_common(k)}
    return frozenset(top | set(sn.food))
