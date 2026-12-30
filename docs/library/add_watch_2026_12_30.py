"""One-off: paper watch 2026-12-30. Adds the paper kept from .local/paperwatch/2026-12-30/origins.md (hub repo):
Podlutsky 2026 (Life; persistence as a distinct explanandum, with an operational persistence-bias test). No news item.
Only papers actually opened are added. Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-30"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "changes_plan": "", "imported": False,
            "added": TODAY, "touches": [], "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="podlutsky-2026-persistence-soft-problem", relevance="context", topic="Vents and first cells",
  title="The Origin of Life as the Origin of Biological Persistence: Molecular Darwinitis, the Category Jump, and the Soft Problem of Life",
  authors="Podlutsky A", year=2026, venue="Life 17(1):40 (Hypothesis)", doi="10.3390/life0004733354",
  date="2026-12-26", read_depth="full",
  question="Is self-maintained persistence a separate thing to explain in the origin of life, rather than something that follows once complex chemistry is assembled?",
  tried="Names two conceptual errors: 'Molecular Darwinitis' (applying survival, fitness and selection to chemistry before biological organisation exists) and the 'Category Jump' (letting improbability or complexity stand in for a missing mechanism). Proposes that self-maintenance (conatus) grew from a measurable 'persistence bias', with an unidentified source it calls aliqon, and that primitive restoration came before replication.",
  method_data="Hypothesis paper, 25 pages, no data. Box 2 gives an operational definition: a system shows persistence bias if, after a standard perturbation, it recovers its prior organisation more often or faster than a matched control with the same components and the coupling between them disrupted. Kinetic, not free-energy, framing (after Pascal and Pross). Illustrative experiments include peptide-polymer assemblies and L-, D- and racemic peptides. Read: abstract, Box 2, predictions and conclusions of the open full text.",
  key_results="No data. Predictions: some chemical systems should recover their prior organisation after perturbation more often than passive or dynamic baselines predict; recovery should depend on internal coupling (disrupting it should reduce or abolish recovery, strengthening it should enhance it). Stated falsifier: a consistent null, with intact coupling and no recovery beyond passive or dynamic persistence.",
  limits="Single author, conceptual. 'Aliqon' is a placeholder with no proposed mechanism. The predictions are qualitative; no effect size or system is specified as decisive.",
  ideas_for_us="Its control is the useful part: score recovery against the same parts with their coupling broken, not only against random networks. See IDEAS 21 for a knock-out recovery score on #8 planted cores, which pairs with Peng 2026 (reversible side reactions). For U5/#32 it is one more voice for restoration or metabolism before replication, but with no data.",
  touches=["#6", "#8", "#23"],
  source_opened="full text (MDPI, CC BY 4.0)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)
