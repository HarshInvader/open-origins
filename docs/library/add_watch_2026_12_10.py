"""One-off: paper watch 2026-12-10. Adds the paper kept from .local/paperwatch/2026-12-10/origins.md (hub repo).
Only papers actually opened are added. Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-10"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "changes_plan": "", "imported": False,
            "added": TODAY, "touches": [], "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="radrizzani-2026-scarcity-rna-to-dna", relevance="context", topic="RNA world",
  title="Scarcity Made DNA: A Bioenergetic Trigger for the RNA-to-DNA Transition",
  authors="Radrizzani M", year=2026, venue="Journal of Molecular Evolution", doi="10.1007/s00239-026-10374-9", date="2026-12-08",
  read_depth="abstract",
  question="Why did heredity move from RNA to DNA, if chemical stability alone exerts no selective pressure?",
  tried="Once replicators used up a bounded nucleotide supply, compartments switched from net synthesis to hydrolytic recycling. RNA's 2'-OH then became a liability, and a backbone without it gained a specific advantage: invisibility to the nucleases a compartment contained (extending Forterre's viral-camouflage proposal to consortia of replicons that alternate between persistence and lysis).",
  method_data="Theoretical argument; no new data. The transition is placed in an RNA cell that already has ribosomes and a nucleotide metabolism, since ribonucleotide reductase and reverse transcriptase presuppose translation.",
  key_results="No numbers. Proposes three ancestral eukaryotic genome features (multiple linear chromosomes with telomeres, a tolerated load of mobile elements, an anti-parasite defence recruited into gene regulation) as legacies, sets the model against autogenous accounts of the nucleus, and proposes experiments to separate them. (abstract only)",
  limits="(abstract only) A hypothesis paper; the proposed experiments are not described in the abstract. It concerns a stage after translation evolved, later than the steps our pathway map scores.",
  ideas_for_us="Context only. Its premise, that nucleotide scarcity turns a compartment toward hydrolysis, is the same RNA-hydrolysis pressure we treat as a cost in the pond route; it argues that pressure is also a selective force, not only a loss.",
  touches=[],
  source_opened="abstract (Springer landing page and Europe PMC record)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("added", len(added), added)
