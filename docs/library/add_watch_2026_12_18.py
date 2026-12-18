"""One-off: paper watch 2026-12-18. Adds the papers kept from .local/paperwatch/2026-12-18/origins.md (hub repo),
and the one news item (Acikgoz, Nisler, Essex & Szostak 2026). Only papers actually opened are added.
Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
NEWS = pathlib.Path(__file__).resolve().parents[2] / "site" / "news.json"
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-18"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "changes_plan": "", "imported": False,
            "added": TODAY, "touches": [], "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="acikgoz-2026-post-mismatch-stalling", relevance="core", topic="RNA world", kind="Preprint", in_news=True,
  title="Post-Mismatch Stalling Suppresses Errors in Nonenzymatic RNA Replication",
  authors="Acikgoz O, Nisler C, Essex J, Szostak JW", year=2026, venue="bioRxiv",
  doi="10.64898/2026.12.15.774282", date="2026-12-16", read_depth="full",
  question="How much does a mismatch at the primer end slow the next step of non-enzymatic RNA copying, and how far does that move the error threshold?",
  tried="Post-mismatch stalling: copies that pick up an error finish later than clean copies, so errors are diluted out over rounds of replication.",
  method_data="Primer extension with 2-aminoimidazolium-bridged cytidine dinucleotides (C*C) on one primer-template-helper construct; Michaelis-Menten kinetics after 4 Watson-Crick and 12 mismatched terminal pairs; melting studies of all 16 end pairs; MD simulations of 6 pairs; follow-up tests without the helper, with other substrates, Mg2+ and temperature. Average stall factors weighted by earlier sequencing data (Duzdevich et al. 2021).",
  key_results="With one exception, the maximum extension rate after a mismatch was 4 to 36 times lower than after a Watson-Crick pair. The exception is U:G: extension after it was faster than after U:A (stalling factor 0.35). Mismatches also weaken substrate binding, with Km up to 26-fold higher. Stalling is stronger at low substrate concentration. With an error rate of 6% (µ=0.06), an average stalling factor of 13 extends the maximum genome length from 17 to 23 nucleotides; at 0.1 mM C*C the average stalling factor is 63, which raises the threshold from 17 to 37 nucleotides. Gel and kinetics data on Zenodo (10.5281/zenodo.25212227).",
  limits="Preprint, not peer reviewed. One substrate (C*C) at one site in one construct; only U:G was tested in other contexts. Measures the rate of the next step, not full-length fidelity. The average stall factor is weighted with sequencing data from a different experiment, which the authors say did not fully match. The length gain assumes clean copies re-enter replication first; stalled copies are still completed eventually. The U:G speed-up works against fidelity.",
  ideas_for_us="Gives measured stall factors for the kinetic error-filtering option we logged with Göppel et al. (copying step of the RNA-world model; news item 'early-mistakes-stall-rna-copies'). Use 13 (10 mM) and 63 (0.1 mM) as two named settings, and keep U:G as a pair that speeds copying instead of stalling it. See IDEAS #18. It does not reopen T18/T18b: those were closed because the threshold was not identifiable from QT45's landscape, not for lack of a stall term.",
  touches=["#2", "#12", "#4", "#5", "T18"],
  source_opened="full text (bioRxiv PDF, CC BY 4.0)"),
 entry(id="schlikker-martin-2026-why-phosphite", relevance="useful", topic="Vents and first cells",
  title="Why nature chose phosphite",
  authors="Schlikker ML, Martin WF", year=2026, venue="Trends in Biochemical Sciences",
  doi="10.1016/j.tibs.2026.12.001", date="2026-12-16", read_depth="abstract",
  question="How did phosphate first enter metabolism, given that phosphate chemistry explains its use in life but not its entry?",
  tried="Hydrothermal, metal-catalysed phosphorylation by phosphite as a biomimetic alternative to wet-dry cycles and non-physiological activating reagents.",
  method_data="Opinion/review article. (abstract only)",
  key_results="(abstract only) Argues that hydrothermal, metal-catalysed phosphorylation by phosphite challenges traditional routes, and that prebiotic phosphorylation must have been compatible with translation and enzymatic metabolism. No new data in the abstract.",
  limits="(abstract only) A short opinion piece from the group whose Pd0/phosphite experiments it promotes; the full text is paywalled.",
  ideas_for_us="Adds a scoring rule to the vent route table of the pathway map: a phosphorylation step must be compatible with translation and enzymatic metabolism. Read with Schlikker et al. 2026 (FEBS J; Pd0/phosphite) and Baidya et al. 2026 (phosphite from mafic rocks), already in the library. Contrast with IDEAS #15 (drying as the route).",
  touches=["#4", "#5"],
  source_opened="abstract (Europe PMC record 43199323; Elsevier page, paywalled)"),
 entry(id="kato-2026-geomagnetic-focusing-freeze-thaw", relevance="context", topic="Building blocks",
  title="Geomagnetic Focusing and Freeze–Thaw Cycling as Coupled Stages for Prebiotic Chemistry on Early Earth",
  authors="Kato S", year=2026, venue="The Science of Nature",
  doi="10.1007/s00114-026-02205-0", date="2026-12-17", read_depth="full",
  question="Could atmospheric chemistry focused by the geomagnetic field, followed by freeze concentration at the surface, jointly raise local precursor concentrations?",
  tried="A sequential mechanism: energetic particles drive atmospheric radiation chemistry, persistent products are deposited, and liquid microphases in ice concentrate and preserve them.",
  method_data="A zero-dimensional linear model (production times a focusing factor, minus first-order loss), daily steps over 30 years with a cold phase of 70% of each year; four scenarios (uniform or focused production, with or without freeze-thaw) and a sensitivity sweep. No new experiments or data.",
  key_results="With the illustrative inputs (focusing factor A = 20, residual liquid fraction 0.03, half-life 120 days liquid and 1200 days cold), freeze concentration alone gives an approximately 33-fold increase by construction, and the combined scenario exceeds either process alone. Sensitivity covers A = 1 to 100 and freeze-concentration factors from approximately 100 to 2.",
  limits="Model only; the focusing factor, half-lives and liquid fraction are assumed, not measured; complete solute exclusion from ice is assumed; atmospheric survival, transport and deposition are not resolved. The author states the claim is conditional and lists tests. Code available only on request.",
  ideas_for_us="Context. A concentration mechanism, not a synthesis route; it adds nothing to score in the pathway map until a product and its measured atmospheric yield are named.",
  touches=[],
  source_opened="full text (link.springer.com, CC BY 4.0)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)

item = {
 "id": "measured-stalls-lengthen-rna-copies",
 "section": "latest",
 "date": "2026-12-16",
 "kind": "Preprint",
 "head": "Measured stalls after copying mistakes could roughly double the RNA length that survives enzyme-free copying (Acikgoz, Szostak et al.)",
 "who": "Acikgoz O, Nisler C, Essex J, Szostak JW",
 "venue": "bioRxiv",
 "url": "https://doi.org/10.64898/2026.12.15.774282",
 "verified": True,
 "gist": "A wrong letter at the end of a growing RNA copy slows the next step 4 to 36 times; at low feedstock that could lift the error limit from 17 to 37 letters, but one wrong pair (U:G) speeds copying up instead.",
 "plain": "Copying RNA without enzymes makes many mistakes, and too many mistakes wipe out any useful sequence. One way out is that a mistake makes the copy pause. Clean copies then finish first and get copied again, so errors thin out over rounds. This lab measured that pause for the first time across all twelve wrong pairings. Most wrong pairs slowed the next step a lot. With little feedstock around, the effect could raise the longest copyable sequence from 17 to 37 letters, near the size of the smallest useful RNA enzymes. One wrong pair, U with G, does the opposite and speeds copying up. It is a preprint and tests one kind of building block.",
 "tech": "Primer extension with 2-aminoimidazolium-bridged C*C dinucleotides on one construct (12-nt primer, 26-nt template, helper strand); Michaelis-Menten kobs,max and Km after 4 Watson-Crick and 12 mismatched terminal pairs, plus melting studies and MD on 6 pairs. Post-mismatch kobs,max 4 to 36 times lower than post-Watson-Crick, except U:G (stalling factor 0.35, faster than U:A). Km up to 26-fold higher after mismatches. With µ=0.06, an average stall factor of 13 (10 mM C*C) moves the maximum genome length from 17 to 23 nt; at 0.1 mM the average factor is 63 and the limit becomes 37 nt. Averages are weighted with earlier sequencing data that, by the authors' account, did not fully match the stall factors. Only the next step's rate is measured, not full-length fidelity. Data on Zenodo (10.5281/zenodo.25212227). Read in full (bioRxiv, CC BY).",
 "borrow": "It gives measured numbers for the kinetic error-filtering option we logged after Göppel et al. ('early-mistakes-stall-rna-copies'): when that option enters the RNA-world copying step, it uses stall factors 13 and 63 as two named substrate settings and treats U:G as a pair that speeds copying. It does not reopen our closed QT45 error-threshold line (T18/T18b), which failed because the threshold could not be identified from the landscape. New test idea in IDEAS #18: how much the U:G exception erodes the gain for G/U-rich sequences.",
 "status": "planned",
 "topic": "RNA world",
 "library_ids": ["acikgoz-2026-post-mismatch-stalling"],
}
news = json.loads(NEWS.read_text())
if not any(i["id"] == item["id"] for i in news["items"]):
    news["items"].insert(0, item)
    NEWS.write_text(json.dumps(news, indent=2, ensure_ascii=False) + "\n"); print("news added", item["id"])
