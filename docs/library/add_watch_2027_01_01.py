"""One-off: paper watch 2027-01-01. Adds the three papers kept from .local/paperwatch/2027-01-01/origins.md (hub repo):
Maney et al. (UV-irradiated methanol-ammonia ice residues, open data), Schwieterman et al. (HWO science case for an abiotic
O2 control sample) and Wang et al. (N-acyl amino acid self-assembly, abstract only). No news item.
Only papers actually opened are added. Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2027-01-01"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "changes_plan": "", "imported": False,
            "added": TODAY, "touches": [], "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="maney-2026-uv-ice-residue-amino-formulas", kind="Preprint", relevance="useful", topic="From space",
  title="Organic complexity in UV-irradiated CH3OH:NH3 ice residues",
  authors="Maney MA, Rajappan M, Lotem N, Eiler JM, Oberg KI", year=2026,
  venue="arXiv 2612.49240 (astro-ph.EP); the manuscript header says accepted 2026-11-07 in an AAS journal",
  doi="10.48550/arXiv.2612.49240", date="2026-12-30", read_depth="full",
  question="What refractory organics does UV photochemistry make in ammonia-rich interstellar ice analogs, and how do they compare with meteorite and asteroid organics?",
  tried="Interstellar and protostellar ice photochemistry as a source of the nitrogen-rich organics, including amino acids, later found in carbonaceous chondrites and returned asteroid samples.",
  method_data="New SPACEMOUSE setup. Methanol-ammonia ices irradiated with UV (doses of 15-23 photons per molecule), with isotopically labelled mixtures to confirm C and N assignments, then warmed; residues analysed ex situ by high-resolution Orbitrap mass spectrometry, with and without formic acid (FA). Only peaks more than 100 times the blank were kept. Data and scripts are open on Zenodo (10.5281/zenodo.25025560).",
  key_results="About 45% of detected peaks were assigned formulas on average, 1,359 unique formulas across residues S1-S3. Residues were enriched in N and depleted in O relative to the ice (C/O:H/C:N/C 1.0:5.0:0.3 in the ice, 5.1:1.9:0.5 in the residue), dominated by hexamethylenetetramine (HMT) and related compounds. Seventeen formulas were consistent with amino acids, covering fifteen of the twenty proteinogenic amino acids, including arginine, asparagine and a C7 amino acid not reported before in ice analogs; eleven overlap formulas reported from Bennu.",
  limits="Formula-level only: structural isomers cannot be told apart, so 'consistent with an amino acid' is not an identification. No abundances or yields for the amino acid candidates. One ice composition (no water, no HCN). The authors expect parent-body processing to modify any inherited products.",
  ideas_for_us="For #21's 'from space' feedstock list: this widens what an ice route can plausibly supply, but only as formulas, so score it as a qualitative possibility with no yield, as with Hopkinson 2026. The open Zenodo formula lists could be compared with other residue or meteorite formula sets if a study ever needs an ice-versus-parent-body check.",
  touches=["#21"],
  source_opened="full text (arXiv PDF v1)"),
 entry(id="schwieterman-2026-hwo-abiotic-o2-controls", kind="Preprint", relevance="context", topic="Telling life apart",
  title="Testing False Positive Biosignature Scenarios with the Habitable Worlds Observatory",
  authors="Schwieterman EW, Krissansen-Totton J, Lustig-Yaeger J, Ranjan S, Hinkel N, Mamajek E, Arney G, Kopparapu R, Meadows V, Olson S, Parenteau N",
  year=2026, venue="arXiv 2612.48967 (astro-ph.IM); HWO science case, Astronomical Society of the Pacific volume",
  doi="10.48550/arXiv.2612.48967", date="2026-12-30", read_depth="full",
  question="How common are abiotic processes that make detectable O2 or O3 on rocky exoplanets, and how could the Habitable Worlds Observatory find out?",
  tried="Use non-habitable planets (the 'Venus Zone', or planets shown dry by their spectra) as a control sample: if abiotic O2 is rare there, O2 on habitable candidates is more credible; if common, stricter context is needed.",
  method_data="Mission science-case paper from the Living Worlds Working Group; no new observations. States the needed measurements (O3, pO2 via O2-O2 collision-induced absorption, H2O, CO2, surface pressure, albedo, orbit) and a sample-size formula for constraining an occurrence rate at a given confidence.",
  key_results="No data. Identifies near-UV sensitivity (0.25-0.40 micron) as the key capability for detecting O3 on O2-rich Venus Zone planets, because shorter wavelengths give a better inner working angle and so a larger yield. The main sample it supplements is the roughly 25 exoEarth candidates recommended by Astro2020.",
  limits="A proposal for future observations; predictions depend on telescope design choices not yet fixed. Bears on exoplanet oxygen biosignatures, not on molecular life-detection measures.",
  ideas_for_us="The design logic matches ours: measure the false-positive rate of a life signal on a sample that cannot be alive before trusting it on candidates. For #22 (telling life apart by molecular measures), it is one more argument for scoring any marker against abiotic controls drawn from the same kind of sample.",
  touches=["#22"],
  source_opened="full text (arXiv PDF v1)"),
 entry(id="wang-2027-n-acyl-amino-acid-self-assembly", relevance="context", topic="Vents and first cells",
  title="Self-Assembly Versatility of N-Acyl Amino Acids",
  authors="Wang A, Dong S, Zhang M, Lanza A, Liu S, Guo Z, Li Q, Tan J", year=2027,
  venue="Journal of Peptide Science", doi="10.1002/psc.70167", date="2027-01-01", read_depth="abstract",
  question="How do amino acid side chains change the self-assembly of prebiotically plausible N-acyl amino acid amphiphiles?",
  tried="N-acyl amino acids, formed from simple fatty acids and amino acids under abiotic conditions, as hybrid amphiphiles that could have given early assemblies more structural and functional variety.",
  method_data="Self-assembly of three N-octanoyl amino acids (glycine, L-threonine, L-phenylalanine) compared. Abstract only (subscription journal); methods beyond this are not known to us.",
  key_results="(abstract only) The three differ markedly in aggregation propensity and form distinct higher-order structures. No numbers are given in the abstract.",
  limits="Abstract only. Three compounds, one chain length; no test under prebiotic salt, pH or divalent-cation conditions is described in the abstract.",
  ideas_for_us="Context for the membrane compatibility rules in #4/#5: side-chain identity changes assembly, so a single 'fatty acid membrane' entry may hide variation. Check the full text if it becomes open before using it as a rule input.",
  touches=["#4", "#5"],
  source_opened="Europe PMC abstract (PMID 43136047)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)
