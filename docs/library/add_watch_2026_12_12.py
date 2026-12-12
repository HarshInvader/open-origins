"""One-off: paper watch 2026-12-12. Adds the papers kept from .local/paperwatch/2026-12-12/origins.md (hub repo).
Only papers actually opened are added. Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-12"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "changes_plan": "", "imported": False,
            "added": TODAY, "touches": [], "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="sneed-2026-trappist1e-uv-degeneracies", relevance="context", topic="Telling life apart",
  title="Ultraviolet-driven Atmospheric Degeneracies Challenge Conventional Biosignature Frameworks for Terrestrial Planets with Ultracool M Dwarf Hosts: an Archean-analog TRAPPIST-1 e Case Study",
  authors="Sneed E, Schwieterman E, Peacock S, Wogan N, Lyons T", year=2026, venue="The Astrophysical Journal",
  doi="10.3847/1538-4357/aeb937", date="2026-12-10", read_depth="full",
  question="How much does uncertainty in TRAPPIST-1's ultraviolet spectrum change the predicted atmosphere, and the biosignature reading, of an Archean-Earth-like TRAPPIST-1 e with and without a biosphere?",
  tried="Run the same Archean-analog planet under each of four published TRAPPIST-1 UV spectral reconstructions, with abiotic and biotic surface deposition velocities, and compare gas abundances and synthetic transmission spectra.",
  method_data="One-dimensional photochemical model; four TRAPPIST-1 UV spectral energy distribution suites; abiotic versus microbially mediated surface boundary conditions (for example CO uptake); synthetic transmission spectra.",
  key_results="Different stellar UV reconstructions change predicted CH4, CO, O2 and O3 by orders of magnitude. Under one reconstruction an atmosphere with only abiotic deposition and volcanic CH4 keeps spectrally discernible CH4 and O3 together, a potential false-positive disequilibrium biosignature (O3 from abiotic CO2 photolysis). Under every reconstruction, microbial CO consumption alone lets O2 and O3 build up without oxygenic photosynthesis. CO is useful context, not a standalone antibiosignature.",
  limits="Model study of one planet type and one star; no observations. The authors note observability may be hard with current instruments, and that flares, variability and updated photolysis rates are not yet included.",
  ideas_for_us="Context for 'Telling life apart'. It is the atmospheric counterpart of our molecular point: a biosignature reading is only as good as the abiotic baseline it is compared with. If we ever score an atmospheric claim (as with K2-18 b), state the stellar UV input as a named assumption and require the reading to hold across the published reconstructions.",
  touches=[],
  source_opened="full text (iopscience.iop.org, CC BY 4.0)"),
 entry(id="stadler-2026-hd34700a-methanol-formaldehyde", relevance="context", topic="From space", kind="Preprint",
  title="The Circumbinary Disk of HD 34700A: III. Methanol and formaldehyde line detections",
  authors="Stadler J, Hernández-Vera C, Benisty M, Zagaria F, Bae J, Booth AS, Facchini S, et al.", year=2026,
  venue="arXiv 2612.17295 (accepted in Astronomy & Astrophysics)", doi="10.48550/arXiv.2612.17295",
  url="https://arxiv.org/abs/2612.17295v1", date="2026-12-10", read_depth="abstract",
  question="Can oxygen-bearing complex organic molecules be seen in the gas of a Class II protoplanetary disk, and where do they come from?",
  tried="Deep ALMA Band 6 search of the structured transition disk around the Herbig binary HD 34700A, using Keplerian line shifting and stacking plus matched filtering of the visibilities.",
  method_data="ALMA Band 6 observations; rotational-diagram analysis across three emitting regions.",
  key_results="Six lines identified: one methanol (CH3OH) transition and three para-formaldehyde (p-H2CO) transitions, coinciding with the disk's continuum crescent. Peak H2CO column density log N = 13.6 ± 0.2 cm^-2 at T_rot about 100 K, enclosing the methanol peak. Peak CH3OH/H2CO ratio 4.9 (+1.8/-1.3), read as thermal desorption of both from icy grain mantles, though below other Herbig disks. (abstract only)",
  limits="(abstract only) One disk, a single methanol transition, and an assumed common excitation temperature; the authors say more CH3OH lines are needed.",
  ideas_for_us="Context. Formaldehyde is the formose feedstock (T15) and methanol a major ice component; this adds one more disk with both in the gas phase near where planets form. No quantity here feeds a current step table.",
  touches=[],
  source_opened="abstract (arXiv record)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("added", len(added), added)
