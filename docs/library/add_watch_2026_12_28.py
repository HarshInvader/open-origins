"""One-off: paper watch 2026-12-28. Adds the paper kept from .local/paperwatch/2026-12-28/origins.md (hub repo):
Lobodenko & Cockell 2026 (forward-modelled 3-sigma detectability of biosignature gases in JWST spectra). No news item this run.
Only papers actually opened are added. Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-28"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "changes_plan": "", "imported": False,
            "added": TODAY, "touches": [], "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="lobodenko-cockell-2026-jwst-detectability", relevance="context", topic="Telling life apart",
  title="A forward-modelling method for estimating biosignature gas detectability in JWST transmission spectra",
  authors="Lobodenko M, Cockell CS", year=2026, venue="Odesa Astronomical Publications 39:157-161",
  doi="10.18524/1810-4215.2026.39.374580", date="2026-12-28", read_depth="full",
  question="What is the lowest concentration of a candidate biosignature gas that an existing JWST transmission spectrum could reveal at 3 sigma?",
  tried="A fast forward-modelling check to run before a full retrieval: inject the gas into a base atmosphere taken from published constraints and ask when the spectrum with the gas differs from the one without it by 3 sigma, using the real JWST error bars.",
  method_data="TauREx 3 radiative transfer (ExoMolOP cross-sections, HITRAN CIA, Rayleigh), fixed Guillot temperature profile, constant mixing ratios. Gas grid 1e-6 to 1e-1 (20 log steps). Matched-filter SNR summed over a fixed band window per gas, against the JWST NIRSpec spectrum of LHS 475b (2.7-5.2 um, 168 bins) from the NASA Exoplanet Archive. Three grey-cloud scenarios: deep clouds (0.1 bar), Venus-like deck (1 mbar), Titan-like haze (0.01 mbar). Two pipeline checks: opacity-inclusion and cloud-invariance.",
  key_results="On LHS 475b with a pure-CO2 base atmosphere, only CH3Cl reaches 3 sigma below 10%: about 61 ppm with deep clouds and about 1700 ppm (1683 ppm) with the Venus-like deck, a factor of about 30; the haze at 0.01 mbar suppresses all four gases. NH3, PH3 and N2O are not detectable in any scenario. PH3 and N2O windows sit under the 4.3 um CO2 band; the NH3 window is only partly covered. Reduced chi-square of the base model changes only between 1.9 and 2.1 across cloud-top pressures, so the data cannot pick the scenario. A silent bug (CO2 opacity file labelled 'CO2-626', so CO2 absorption was dropped without an error) had made PH3 and N2O thresholds too low in early sub-Neptune runs; all runs were repeated.",
  limits="Worked example on one planet only; the K2-18 b and TOI-270 d results and full retrievals are 'in preparation'. Fixed temperature profile, grey uniform clouds, coarse grid (uncertain by up to one grid step), fixed band windows, no photochemistry. Comparing against a known reference spectrum is optimistic, so thresholds are lower limits on what a retrieval needs. Small regional journal.",
  ideas_for_us="Two habits worth copying for #22 claims. (1) Before arguing that a signal is biotic, ask what amount of the marker the data could have shown at all (a detectability floor). (2) The 'silently missing opacity' check generalises: for any pipeline we run, remove each input and confirm the output changes. No study of ours uses exoplanet spectra, so no test is proposed.",
  touches=["#22"],
  source_opened="full text (journal PDF, CC BY-NC 4.0)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)
