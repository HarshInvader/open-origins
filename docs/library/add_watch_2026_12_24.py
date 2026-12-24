"""One-off: paper watch 2026-12-24. Adds the papers kept from .local/paperwatch/2026-12-24/origins.md (hub repo):
Nanda & Falkowski 2026 (metabolism and replication co-emerged; molecular fossils), Riekeles et al. 2026 (biosignature
qualifiers) and Ernst et al. 2026 (chirality as a biosignature, review). No news item this run.
Only papers actually opened are added. Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-24"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "changes_plan": "", "imported": False,
            "added": TODAY, "touches": [], "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="nanda-falkowski-2026-metabolism-vs-replication", relevance="useful", topic="LUCA and the tree of life", kind="Review",
  title="The primary conundrum in the origin of life: metabolism versus replication",
  authors="Nanda V, Falkowski P", year=2026, venue="Journal of the Royal Society Interface 23(245): 20260249",
  doi="10.1098/rsif.2026.0249", date="2026-12-01", read_depth="full",
  question="Did metabolism and replication arise separately, one first, or together from a shared chemistry?",
  tried="Co-emergence: 'molecular fossils' in modern proteins (peptide nests, shared folds, Fe-S cofactors in genome machinery, redox control of gene expression) point to one chemical root for energy transduction and information processing.",
  method_data="Perspective built on published structural and evolutionary analyses: cationic and anionic nests (backbone amides facing phosphate or Fe-S clusters), the P-loop/Walker-A motif and a proposed beta-alpha-beta phosphate-binding precursor of P-loop NTPases and Rossmann folds, the ferredoxin fold, Fe-S enzymes in RNA modification, DNA repair and translation (e.g. MiaB), and redox-sensitive regulation.",
  key_results="No new data. The argument rests on four levels of continuity: chemical (short nest peptides bind both phosphate and Fe-S clusters), topological (shared folds hold nucleotide cofactors and metal centres), functional (Fe-S clusters in core genome-maintenance enzymes) and regulatory (gene expression coupled to redox state). The authors say no minimal nest peptide has yet shown catalysis, and the proposed common ancestor of ferredoxin and Rossmann folds has not been shown experimentally.",
  limits="A perspective, not a test. Present-day proteins are read as fossils, so the argument depends on inferences of deep homology that are themselves debated; convergence could produce the same motifs.",
  ideas_for_us="A rival to a strict metabolism-first reading of U5 (Goldford 2024, metal enzymes early): if metal-centred and nucleotide-binding functions co-emerged in shared folds, an early-step enrichment of metal enzymes should also show nucleotide-cofactor enrichment at the same steps. That is a second prediction U5 could seal alongside its own, if U5 is reopened. For #32, it is a reminder that Fe-S and nucleotide cofactors in reconstructed LUCA sets are not independent features.",
  touches=["U5", "#32"],
  source_opened="full text (Europe PMC, PMC13895873, CC BY)"),
 entry(id="riekeles-2026-biosignature-qualifiers", relevance="context", topic="Telling life apart",
  title="A new framework for biosignature qualifiers",
  authors="Riekeles M, Dannenmann M, Heinz J, Vilović I, de Vera J, Klenner F", year=2026,
  venue="Communications Earth & Environment (Perspective)", doi="10.1038/s43247-026-04283-4", date="2026-12-22", read_depth="abstract",
  question="What do the qualifiers 'agnostic', 'specific', 'terrestrial', 'non-terrestrial' and 'universal' mean when applied to biosignatures, and how do they relate?",
  tried="Treat agnosticism as a graded, ordinal property along branching abstraction pathways rather than a yes/no label.",
  method_data="Conceptual perspective in two parts: (A) the meaning of and relations between qualifiers; (B) six primary biosignature categories (energy-content complexity, building-block complexity, compartmentalization complexity, generational information transfer, functional activity, thermodynamic disequilibrium) arranged from specific realisations to abstract principles.",
  key_results="(abstract only) No data. Proposes the six categories and a graded scale of agnosticism within each pathway.",
  limits="Abstract only: nature.com returned 502 to our requests; metadata and CC BY licence confirmed through Crossref. A terminology framework; it gives no test.",
  ideas_for_us="Terminology for #22 and #7: assembly index sits under 'building-block complexity', and any claim we make about it should say how agnostic it is on this scale rather than calling it agnostic outright.",
  touches=["#7", "#22"],
  source_opened="Crossref record and abstract (nature.com returned 502)"),
 entry(id="ernst-2026-chirality-biosignature-review", relevance="context", topic="Telling life apart", kind="Review",
  title="Chirality as a signature of life and its origins beyond Earth",
  authors="Ernst AL, Merzougui A, Sajan JK, Banreti A, Leseigneur G, Knak Jensen SJ, Finster K, Meierhenrich UJ", year=2026,
  venue="FEBS Letters", doi="10.1002/1873-3468.70529", date="2026-12-22", read_depth="abstract",
  question="When is chirality a usable biosignature, and when is it not?",
  tried="Evaluate enantiomeric excess as a biosignature for four compound classes: amino acids, sugars, chiral hydrocarbons and chloroalkanes.",
  method_data="Review for mission design.",
  key_results="(abstract only) Large enantiomeric excess or homochirality may indicate biology and a racemic mixture argues against it, but chiral signatures depend on geological context, contamination bias and molecular robustness and cannot be read in isolation.",
  limits="Abstract only (Wiley returned 403; not open access in Europe PMC). A review; no new data.",
  ideas_for_us="Context for the homochirality entries under #4 and for #22: chirality joins assembly index as a signature whose abiotic false-positive routes (meteoritic excesses, contamination) must be listed before any claim.",
  touches=["#22"],
  source_opened="Europe PMC abstract (Wiley returned 403)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)
