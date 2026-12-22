"""One-off: paper watch 2026-12-22. Adds the paper kept from .local/paperwatch/2026-12-22/origins.md (hub repo):
Haqq-Misra 2026 (standards of evidence for life-detection claims). No news item this run.
Only papers actually opened are added. Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-22"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "changes_plan": "", "imported": False,
            "added": TODAY, "touches": [], "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="haqq-misra-2026-standards-of-evidence-claims", relevance="useful", topic="Telling life apart", kind="Preprint",
  title="Comparing the Standards of Evidence for Recent Life Detection Claims",
  authors="Haqq-Misra J", year=2026, venue="arXiv (astro-ph.IM)",
  doi="10.48550/arXiv.2612.31440", date="2026-12-18", read_depth="full",
  question="Do the five 'standards of evidence' questions (Meadows et al. 2022) tell apart life-detection claims that have been refuted, that can still be tested, and that are stranded?",
  tried="Read the five questions as attempts at refutation (Popper) and apply them to eleven biosignature and technosignature claims from 1906 to 2024, then revise the questions so they track how claims get resolved.",
  method_data="Qualitative case review of eleven claims: Mars canals, Viking Labeled Release, the Wow! signal, ALH 84001 microfossils, 1I/'Oumuamua, phosphine on Venus, BLC-1, photographic-plate transients, DMS on K2-18 b, Dyson sphere candidates and spider pulsars. Each is scored yes/no/unsure on the five questions and then on a revised set.",
  key_results="None of the eleven claims has ruled out abiotic sources or been supported by independent lines of evidence. Three were refuted (Mars canals, BLC-1, several Dyson sphere candidates), each because the signal was inauthentic or misidentified, not by testing the life hypothesis. Five remain testable and three are stranded (Wow!, ALH 84001, 'Oumuamua). Claims with identical answers to the original questions had different outcomes. The original Q4 ('would life produce this?') was 'unsure' for six of eleven. Revised questions: Q3' which abiotic sources have been proposed and has each been tested and excluded; Q4' what observation would make you withdraw the claim, and can it be done; Q5' has the life hypothesis made a prediction that could have failed, and did it hold. Q4' and Q5' separate the refuted, testable and stranded claims in all eleven cases.",
  limits="Single-author perspective; the yes/no/unsure scores are the author's judgement, with no second rater. Eleven cases chosen by the author. It concerns remote and historical claims, not laboratory molecular signatures.",
  ideas_for_us="A checklist for any 'biotic vs abiotic' claim we make in #22 (and the assembly-index work in #7): list every proposed abiotic source and whether we tested it (Q3'), and state before running what result would make us withdraw the claim (Q4'). That is the same discipline as our sealed kill tests, applied to the write-up. Pairs with Sneed et al. 2026 and Cleaves et al. 2023 in this topic.",
  touches=["#7", "#22"],
  source_opened="full text (arxiv.org HTML, CC BY 4.0)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)
