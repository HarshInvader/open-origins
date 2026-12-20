"""One-off: paper watch 2026-12-20. Adds the paper kept from .local/paperwatch/2026-12-20/origins.md (hub repo)
and its news item (Kovacs 2026). Only papers actually opened are added. Numbers are quoted from what was opened."""
import json, pathlib
P = pathlib.Path(__file__).with_name("library.json")
NEWS = pathlib.Path(__file__).resolve().parents[2] / "site" / "news.json"
d = json.loads(P.read_text()); by = {e["id"]: e for e in d["papers"]}
TODAY = "2026-12-20"

def entry(**k):
    base = {"kind": "Paper", "in_news": False, "verified": True, "changes_plan": "", "imported": False,
            "added": TODAY, "touches": [], "url": "https://doi.org/" + k["doi"]}
    base.update(k); return base

new = [
 entry(id="kovacs-2026-dilution-problem-revisited", relevance="useful", topic="Building blocks", kind="Preprint", in_news=True,
  title="The dilution problem revisited: steady-state limits on prebiotic synthesis in the Hadean open ocean across early-atmosphere composition scenarios",
  authors="Kovács T", year=2026, venue="Research Square",
  doi="10.21203/rs.3.rs-12078010/v1", date="2026-12-18", read_depth="full",
  question="Could the Hadean open ocean, under any proposed early atmosphere, hold HCN, amino acids and peptides at the concentrations prebiotic synthesis needs?",
  tried="A steady-state mass balance in which atmospheric HCN rainout is balanced by hydrolysis and by hydrothermal cycling of the whole ocean, with every assumption set to favour accumulation.",
  method_data="One well-mixed ocean reservoir. Four atmosphere scenarios (A: H2-rich; B: CH4-CO2; C: weakly reducing; D: neutral CO2-N2) set the HCN flux, sampled log-uniformly (A 20-200, D 1e-4 to 1e-2 nmol cm-2 yr-1). Hydrolysis rate calibrated to earlier published steady states (Miyakawa et al. 2002), not refitted from primary rate data. Monte Carlo over flux, temperature 0-80 °C, pH 6.0-8.5, depth 2.0-4.5 km, vent cycling 1-50 Myr, kinetics, amino-acid yield 0.01-0.1 and peptide ΔG° 12-20 kJ/mol; 200,000 draws per scenario. Equilibrium peptide abundance from glycylglycine thermodynamics. A two-box time-dependent run for a post-impact reducing pulse. Python code and the Monte Carlo summary table are supplementary files.",
  key_results="In none of 800,000 draws did bulk-ocean HCN reach 1e-2 M (the oligomerisation threshold) or 1e-3 M; the highest was 6.3e-4 M (scenario A, 1 °C, pH 6.1). Medians ran from 3.9e-9 M (A) to 6.2e-14 M (D). Holding 1e-2 M needs at least 9.6e3 nmol cm-2 yr-1 even in the most favourable ocean, 48 times the top of scenario A. Temperature dominates (Spearman rho -0.93), then pH (-0.30) and flux (0.16). A 1 or 10 Myr post-impact pulse plateaus at 2.7e-6 M HCN. At equilibrium the longest glycine homo-oligomer present as at least one molecule in the whole ocean is a 7-mer; median n_max 6 (A, B), 5 (C), 4 (D).",
  limits="Preprint, single author, not peer reviewed. One well-mixed box: no surface microlayer, coastal or regional structure. Hydrolysis kinetics calibrated to two earlier model papers, not to primary rate data (a factor-ten error moves all HCN values about tenfold). Salinity, ion effects and mineral catalysis not modelled. It tests only concentration-dependent steps in the bulk ocean and says nothing about ponds, ice, vents or surfaces. The core result extends single-point estimates going back to Stribling & Miller 1987, so it sharpens rather than overturns the field's view. The author reports using Claude for code, figures and drafting.",
  ideas_for_us="A ready constraint for the pathway map step tables: any route step that needs HCN at or above about 1e-3 M cannot take the open ocean as its setting, under any atmosphere. Check that no route in the tables credits bulk sea water for HCN oligomerisation or peptide growth; together with Anslow et al. (comets, IDEAS #7) and Yang et al. (vent copper cyanide, IDEAS #13) it narrows cyanide supply to local, concentrating settings. See IDEAS #19.",
  touches=["#4", "#5", "#17", "#20"],
  source_opened="full text (researchsquare.com HTML, CC BY 4.0)"),
]
added = [e["id"] for e in new if e["id"] not in by]
d["papers"].extend(e for e in new if e["id"] not in by)
d["updated"] = TODAY
P.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n"); print("library added", len(added), added)

item = {
 "id": "open-ocean-too-dilute-for-cyanide",
 "section": "latest",
 "date": "2026-12-18",
 "kind": "Preprint",
 "head": "Under every proposed early atmosphere, the open ocean stays far too dilute for cyanide chemistry, in 800,000 model runs (Kovács)",
 "who": "Kovács T",
 "venue": "Research Square",
 "url": "https://doi.org/10.21203/rs.3.rs-12078010/v1",
 "verified": True,
 "gist": "Cyanide breaks down in water faster than any plausible sky can supply it, so bulk sea water never got near the concentration cyanide chemistry needs; ponds, ice and other concentrating places are left.",
 "plain": "Many origin stories start with cyanide raining from the sky into the sea and building up there. This study asks whether that build-up could happen. It balances the cyanide arriving against the cyanide breaking down in water, and runs the sums 800,000 times over every early atmosphere that has been proposed. In no run did the open ocean get within a factor of ten of what the chemistry needs. Warm water destroys cyanide quickly, so the temperature of the sea matters more than the make-up of the air. The answer is not that life could not start on early Earth. It is that the open ocean was not the pot; small places that concentrate or dry out are more likely. It is a single-author preprint that extends older estimates.",
 "tech": "Steady-state mass balance, [HCN]ss = (P/V)/(k_h + 1/τ_v), in one well-mixed ocean; k_h calibrated to Miyakawa et al. 2002 steady states (E_a 126 kJ/mol), not refitted from primary rate data. Four atmosphere scenarios, 200,000 Monte Carlo draws each over flux, 0-80 °C, pH 6.0-8.5, depth, vent cycling, kinetics, amino-acid yield and peptide ΔG°. No draw reached 1e-3 M HCN (maximum 6.3e-4 M); medians 3.9e-9 M (H2-rich) to 6.2e-14 M (neutral CO2-N2). The flux needed for 1e-2 M is at least 48 times the largest assumed supply. Temperature dominates (Spearman rho -0.93). A post-impact pulse reaches 2.7e-6 M. At equilibrium no specific glycine oligomer longer than about seven exists as even one molecule in the ocean. Limits: one box, no salinity or mineral effects, a calibrated rather than measured hydrolysis law, and a negative that sharpens Stribling & Miller 1987 rather than overturning it. Read in full (Research Square, CC BY).",
 "borrow": "It gives the pathway map's step tables a clean rule: no step that needs HCN near 1e-3 M or above may use the open ocean as its setting, under any atmosphere. We will check that no scored route credits bulk sea water for cyanide oligomerisation or peptide growth. With the comet result ('comets-probably-did-not-deliver-cyanide', IDEAS #7) and vent copper cyanide ('vent-copper-makes-cyanide', IDEAS #13), it leaves local concentrating settings as the only cyanide sources to score. Step-table check, not a new sealed test (IDEAS #19).",
 "status": "planned",
 "topic": "Building blocks",
 "library_ids": ["kovacs-2026-dilution-problem-revisited"],
}
news = json.loads(NEWS.read_text())
if not any(i["id"] == item["id"] for i in news["items"]):
    news["items"].insert(0, item)
    NEWS.write_text(json.dumps(news, indent=2, ensure_ascii=False) + "\n"); print("news added", item["id"])
