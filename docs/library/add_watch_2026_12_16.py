"""One-off: paper watch 2026-12-16. Adds the papers kept from .local/paperwatch/2026-12-16/origins.md (hub repo),
and the one news item (Higgs 2026). Only papers actually opened are added. Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
NEWS = pathlib.Path(__file__).resolve().parents[2] / "site" / "news.json"
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-16"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "changes_plan": "", "imported": False,
            "added": TODAY, "touches": [], "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="higgs-2026-homochirality-rna-templating", relevance="useful", topic="RNA world", in_news=True,
  title="Origin of homochirality from templating of RNA oligomers",
  authors="Higgs P", year=2026, venue="Journal of the Royal Society Interface",
  doi="10.1098/rsif.2026.0580", date="2026-12-01", read_depth="abstract",
  question="Could homochirality arise from non-enzymatic templating of short RNA strands, without a monomer supply that already has an enantiomeric excess?",
  tried="Simulate templated primer extension with D and L forms of A and U, and ask when a racemic system breaks symmetry.",
  method_data="Computer simulations of non-enzymatic RNA templating with two bases (A, U) in both D and L forms; closed and open (monomer influx, dilution or growth and division) settings.",
  key_results="(abstract only) Mixed-chirality strands are quickly eliminated because they do not support efficient primer extension, leaving a segregated mix of all-D and all-L strands. Symmetry then breaks in three cases: in a closed system if monomers can racemize; in an open system with monomer influx if D and L strands inhibit each other through temporary hybrid duplexes that cannot be extended; and in an open system held at constant total strand concentration by dilution or growth and division. In all three, breaking starts from concentration fluctuations, with no initial enantiomeric excess needed. The author concludes short non-functional oligomers became homochiral before functional ribozymes, and that homochirality passed from RNA to other molecules.",
  limits="(abstract only) Simulation, not experiment; two bases only; the kinetic parameters and how they were chosen could not be checked (the publisher page refused our client). Whether the cross-inhibition the model needs matches measured rates is not stated in the abstract.",
  ideas_for_us="Gives a scored alternative to IDEAS #8: chirality as an outcome of copying rather than a required input. Each of the three conditions (monomer racemization, D/L cross-inhibition, constant total strand concentration) can be a named assumption in the copying step. Essex et al. 2026 (heterochiral bridges inhibit, a terminal L stops extension) is the measured side of the second condition. See IDEAS #16.",
  touches=["#4", "#5"],
  source_opened="abstract (Crossref and OpenAlex records; CC BY 4.0; royalsocietypublishing.org returned 403 to our client)"),
 entry(id="ledesma-michaelian-2026-abiogenesis-star-types", relevance="context", topic="Telling life apart",
  title="Abiogenesis on Different Star Types: A Photochemical Dissipative Structuring Perspective",
  authors="Ledesma A, Michaelian K", year=2026, venue="The Planetary Science Journal",
  doi="10.3847/psj/aec394", date="2026-12-01", read_depth="full",
  question="Under the thermodynamic dissipation theory of the origin of life, which main-sequence star types could host carbon-based abiogenesis on an Earth-like planet?",
  tried="Treat abiogenesis as UV-photon-dissipation-driven structuring of pigments, and compare productive soft-UV flux with destructive hard-UV flux at the surface across star types.",
  method_data="Black-body spectra (O7 V to M2 V) normalised to Earth's solar constant; an early Archean Earth-like atmosphere; productive band 205-320 nm and degrading band below 205 nm; stationary concentrations and rise times with chemical degradation rate constants k = 1e-7, 1e-6 and 1e-5 per second.",
  key_results="At k = 1e-6 per second (half-life 8 days), F, G and K stars give the highest stationary concentrations of fundamental molecules, with rise times of weeks to months. Quiescent M stars give about 1e-7 of the G-star concentration and need years; flaring M stars about 1e-6. O stars give about 1e-6 of G and B stars more than five orders of magnitude less; A stars about two orders less. The authors conclude Earth-like carbon life is likely only around F, G and high-mass K stars, intelligent life only around G stars.",
  limits="Conditional on the dissipation theory being right; black-body spectra rather than real stellar spectra; one atmosphere type, and the authors note any atmosphere that blocks soft UV-C would stop the mechanism. No observation tests it.",
  ideas_for_us="Context only. It is a habitability ranking that follows from one origin theory, not evidence for it. Useful as a contrast with Sneed et al. 2026 (stellar UV uncertainty breaks biosignature readings): both make the UV input a first-order assumption for any claim about life around M dwarfs.",
  touches=[],
  source_opened="full text (iopscience.iop.org, CC BY 4.0)"),
 entry(id="bieniawski-2026-general-assembly-spaces", relevance="useful", topic="Telling life apart", kind="Preprint",
  title="General Assembly Spaces of Assembly Theory and Molecular Assembly Index",
  authors="Bieniawski W, Łukaszyk S, Masierak P, Tworz S", year=2026, venue="Preprints.org 202612.1568",
  doi="10.20944/preprints202612.1568.v1", date="2026-12-15", read_depth="abstract",
  question="How should the assembly index be defined for general objects and for molecules that have several valid molecular graphs?",
  tried="Define a general assembly space with a binary set-valued joining operation, and define a molecule's assembly index as the minimum over its molecular graphs.",
  method_data="Mathematical definitions and proofs; no data.",
  key_results="(abstract only) A molecule can have several molecular graphs with different assembly indices, for example its Kekulé structures; the authors define the molecular assembly index as the minimum over them. The collective (joint) index of an ensemble need not be attained on the graphs that give the individual minima. The collective index of m strings or molecular graphs equals the index of one constructed string or graph minus 2(m-1).",
  limits="(abstract only) Preprint, not peer reviewed; the full text did not render for our client. No numbers on how often Kekulé choice changes MA in real molecules.",
  ideas_for_us="Our #7 MA values came from one RDKit molfile per molecule, which fixes a single Kekulé structure. If MA changes across Kekulé forms, ring-rich abiotic scaffolds are the molecules most exposed, and that is where our 'biotic below abiotic' direction came from. Check it: IDEAS #17.",
  touches=["#7", "#22"],
  source_opened="abstract (Crossref record, CC BY 4.0)"),
 entry(id="lukaszyk-2026-ojas-conjectures-disproved", relevance="context", topic="Telling life apart",
  title="A Note on \"Assembly Theory: Optimal Joint Assembly Spaces and Assembly Space Energy\"",
  authors="Łukaszyk S, Masierak P, Newton T, Tworz S", year=2026, venue="IPI Letters",
  doi="10.59973/ipil.482", date="2026-12-15", read_depth="abstract",
  question="Do the three conjectures on optimal joint assembly spaces (SOJAS, MOJAS, COJAS) from the authors' earlier paper hold?",
  tried="Search for counterexamples among unary and binary string pairs.",
  method_data="Exhaustive enumeration of unary pairs up to length 1500, plus worked small cases.",
  key_results="(abstract only) All three conjectures are disproved. The unary pair {382, 1387} admits no singly optimal joint assembly space, and is the only such pair up to length 1500. The pair {77, 83} admits four SOJASs of size 14, four MOJASs of size 13 and a COJAS of size 10.",
  limits="(abstract only) Pure combinatorics on strings; no molecular or biosignature claim.",
  ideas_for_us="Context for #7/#22: joint assembly spaces of ensembles are not unique and the different optimality notions disagree, so any ensemble-level assembly number (as used for mixtures) needs its definition stated.",
  touches=["#7", "#22"],
  source_opened="abstract (Crossref record and ipipublishing.org article page, CC BY 4.0)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)

item = {
 "id": "rna-copying-could-sort-handedness",
 "section": "latest",
 "date": "2026-12-01",
 "kind": "Paper",
 "head": "RNA copying itself could have picked life's handedness, with no head start needed, in simulations (Higgs)",
 "who": "Higgs P",
 "venue": "Journal of the Royal Society Interface",
 "url": "https://doi.org/10.1098/rsif.2026.0580",
 "verified": True,
 "gist": "In simulated template copying, mixed-handed RNA strands die out, and random swings then let one hand take over in three plausible settings.",
 "plain": "Life's RNA is built from only one mirror form of its sugar, but early chemistry would have made both forms equally. Most explanations need some outside push that favours one hand first. This study simulated short RNA strands copying each other without enzymes. Strands that mix both hands copy badly, so they disappear and leave all-left and all-right strands side by side. Then, under any of three conditions, a chance excess of one hand grows until it wins. If this is right, handedness was settled by copying, before RNA did anything useful. It is a computer model; nobody has yet shown it in a test tube.",
 "tech": "Abstract only (publisher page refused our client). Simulations of non-enzymatic templating with A and U in D and L forms. Mixed-chirality strands are eliminated because they do not support efficient primer extension. Symmetry breaking of the segregated D/L mix occurs (1) in a closed system if monomers can racemize, (2) in an open system with monomer influx if D and L strands cross-inhibit through hybrid duplexes that cannot be extended, (3) in an open system at constant total strand concentration (dilution or growth and division). In each case breaking starts from concentration fluctuations, with no initial enantiomeric excess. Two bases only; parameter choices not checked by us.",
 "borrow": "It challenges the assumption behind our IDEAS #8 and the Essex et al. item: that the copying step in the pathway map (#4/#5) needs near-homochiral nucleotides as an input. A sealed variant would score chirality both ways, as an input and as an outcome of copying under Higgs's three conditions, and ask whether any route closes only under one of them (IDEAS #16).",
 "status": "planned",
 "topic": "RNA world",
 "library_ids": ["higgs-2026-homochirality-rna-templating"],
}
n = json.loads(NEWS.read_text())
if item["id"] not in {x["id"] for x in n["items"]}:
    n["items"].insert(0, item)
    NEWS.write_text(json.dumps(n, indent=2, ensure_ascii=False) + "\n"); print("news added", item["id"])
ALT = NEWS.parent / "assets" / "news" / "alt.json"
a = json.loads(ALT.read_text())
a[item["id"]] = ("Illustration: on the left, short strands of mixed light and rust beads fall apart in shallow water; "
                 "on the right, a long all-light strand and a shorter all-rust strand grow along templates, the light one ahead.")
ALT.write_text(json.dumps(a, indent=1, ensure_ascii=False) + "\n")
