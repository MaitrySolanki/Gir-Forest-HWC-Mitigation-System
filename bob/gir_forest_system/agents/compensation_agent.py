"""
Agent 4 – Livestock Loss Compensation Assistant Agent
======================================================
Processes livestock loss claims following wildlife attacks, verifies
eligibility, calculates compensation, generates application forms,
and provides Granite-powered guidance to claimants.
"""

import datetime
import random
import string
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from config import VILLAGES, COMPENSATION_RATES
from granite_client import granite


# ---------------------------------------------------------------------------
# Eligibility rules (Gujarat Forest Department norms)
# ---------------------------------------------------------------------------

ELIGIBILITY_RULES = {
    "max_claim_days":   15,    # Claim must be filed within 15 days of incident
    "min_evidence":     ["Veterinary certificate", "FIR / Forest officer complaint"],
    "required_docs": [
        "Veterinary Certificate of death/injury",
        "FIR copy or forest guard complaint",
        "Livestock ownership proof (Pashupalan document)",
        "Bank passbook / account details",
        "Aadhar card of claimant",
        "Witness statement (panchayat member)",
    ],
    "processing_days":  45,
    "appeal_window":    30,
}

WILDLIFE_SPECIES_VERIFIED = [
    "Asiatic Lion", "Indian Leopard", "Striped Hyena", "Sloth Bear", "Wild Dog (Dhole)"
]


# ---------------------------------------------------------------------------
# Agent class
# ---------------------------------------------------------------------------

class CompensationAssistantAgent:
    """
    Assists victims with livestock loss compensation claims.
    """

    name = "Livestock Loss Compensation Assistant Agent"

    # ------------------------------------------------------------------
    # Core public method
    # ------------------------------------------------------------------
    def process_claim(self, claim: dict) -> dict:
        """
        Parameters
        ----------
        claim : dict
            {
              "claimant_name": str,
              "village_id":    str,
              "incident_date": "YYYY-MM-DD",
              "species":       str,   # attacking species
              "losses": [
                  {"animal": "cow", "count": 2},
                  {"animal": "goat", "count": 5},
              ],
              "has_vet_cert":  bool,
              "has_fir":       bool,
              "witness":       bool,
            }
        """
        now         = datetime.datetime.now()
        claim_id    = "CLM-" + "".join(random.choices(string.ascii_uppercase + string.digits, k=8))
        village     = next((v for v in VILLAGES if v["id"] == claim.get("village_id")), VILLAGES[0])

        # ── Eligibility check ──────────────────────────────────────────
        eligibility, issues = self._check_eligibility(claim, now)

        # ── Compensation calculation ───────────────────────────────────
        breakdown, total = self._calculate_compensation(claim.get("losses", []))

        # ── Document checklist ────────────────────────────────────────
        docs_present  = []
        docs_missing  = []
        if claim.get("has_vet_cert"):
            docs_present.append("Veterinary Certificate")
        else:
            docs_missing.append("Veterinary Certificate")

        if claim.get("has_fir"):
            docs_present.append("FIR / Forest officer complaint")
        else:
            docs_missing.append("FIR / Forest officer complaint")

        if claim.get("witness"):
            docs_present.append("Witness statement")
        else:
            docs_missing.append("Witness statement")

        docs_missing += [
            d for d in ELIGIBILITY_RULES["required_docs"]
            if d not in docs_present and d not in docs_missing
        ]

        # ── Granite guidance ──────────────────────────────────────────
        guidance = self._build_guidance(claim, village, total, eligibility, docs_missing)

        status = "APPROVED_FOR_PROCESSING" if (eligibility and not docs_missing[:2]) else "PENDING_DOCUMENTS"

        result = {
            "agent":            self.name,
            "claim_id":         claim_id,
            "claimant":         claim.get("claimant_name", "Unknown"),
            "village":          village["name"],
            "incident_date":    claim.get("incident_date"),
            "attacking_species": claim.get("species"),
            "eligibility":      eligibility,
            "eligibility_issues": issues,
            "compensation_breakdown": breakdown,
            "total_compensation_inr": total,
            "documents_present":  docs_present,
            "documents_missing":  docs_missing,
            "required_docs_full": ELIGIBILITY_RULES["required_docs"],
            "processing_days":    ELIGIBILITY_RULES["processing_days"],
            "status":             status,
            "guidance":           guidance,
            "timestamp":          now.isoformat(),
        }

        self._print_report(result)
        return result

    # ------------------------------------------------------------------
    # Demo: generate sample claims
    # ------------------------------------------------------------------
    def run(self, n_claims: int = 2) -> list[dict]:
        """Generate and process n sample claims for demonstration."""
        sample_claims = [
            {
                "claimant_name": "Rambhai Parmar",
                "village_id":    "V001",
                "incident_date": (datetime.datetime.now() - datetime.timedelta(days=3)).strftime("%Y-%m-%d"),
                "species":       "Asiatic Lion",
                "losses":        [{"animal": "cow", "count": 1}, {"animal": "goat", "count": 3}],
                "has_vet_cert":  True,
                "has_fir":       True,
                "witness":       True,
            },
            {
                "claimant_name": "Savitaben Rabari",
                "village_id":    "V003",
                "incident_date": (datetime.datetime.now() - datetime.timedelta(days=20)).strftime("%Y-%m-%d"),
                "species":       "Indian Leopard",
                "losses":        [{"animal": "buffalo", "count": 1}],
                "has_vet_cert":  False,
                "has_fir":       True,
                "witness":       False,
            },
        ]
        results = [self.process_claim(c) for c in sample_claims[:n_claims]]
        return results

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------
    def _check_eligibility(self, claim: dict, now: datetime.datetime) -> tuple[bool, list[str]]:
        issues = []
        try:
            incident_dt = datetime.datetime.strptime(claim["incident_date"], "%Y-%m-%d")
            days_ago    = (now - incident_dt).days
            if days_ago > ELIGIBILITY_RULES["max_claim_days"]:
                issues.append(f"Claim filed {days_ago} days after incident (max {ELIGIBILITY_RULES['max_claim_days']} days)")
        except Exception:
            issues.append("Invalid incident date format")

        if claim.get("species") not in WILDLIFE_SPECIES_VERIFIED:
            issues.append(f"Species '{claim.get('species')}' not in verified list")

        return (len(issues) == 0), issues

    def _calculate_compensation(self, losses: list[dict]) -> tuple[list[dict], int]:
        breakdown = []
        total     = 0
        for item in losses:
            animal = item.get("animal", "").lower()
            count  = int(item.get("count", 1))
            rate   = COMPENSATION_RATES.get(animal, 0)
            amount = rate * count
            total += amount
            breakdown.append({
                "animal":   animal,
                "count":    count,
                "rate_inr": rate,
                "amount":   amount,
            })
        return breakdown, total

    def _build_guidance(self, claim: dict, village: dict, total: int,
                        eligible: bool, missing_docs: list) -> str:
        docs_str = ", ".join(missing_docs[:3]) if missing_docs else "None"
        prompt = (
            f"You are a compassionate Gir Forest Department welfare officer helping a farmer.\n"
            f"Claimant: {claim.get('claimant_name')} from {village['name']}.\n"
            f"Incident: {claim.get('species')} attacked on {claim.get('incident_date')}.\n"
            f"Eligibility: {'Yes' if eligible else 'No'}. "
            f"Estimated compensation: ₹{total:,}.\n"
            f"Missing documents: {docs_str}.\n\n"
            f"Give step-by-step guidance on how to complete the claim, where to submit, "
            f"and any urgent actions needed. Be empathetic and clear. Max 100 words."
        )
        return granite.generate(prompt, max_tokens=200, temperature=0.4)

    # ------------------------------------------------------------------
    def _print_report(self, r: dict) -> None:
        print(f"\n{'='*60}")
        print(f"  {self.name}")
        print(f"{'='*60}")
        print(f"  Claim ID  : {r['claim_id']}")
        print(f"  Claimant  : {r['claimant']} ({r['village']})")
        print(f"  Species   : {r['attacking_species']}")
        print(f"  Eligible  : {'✓ YES' if r['eligibility'] else '✗ NO – ' + '; '.join(r['eligibility_issues'])}")
        print(f"  Status    : {r['status']}")
        print(f"\n  Compensation Breakdown:")
        for b in r["compensation_breakdown"]:
            print(f"    {b['count']}x {b['animal']:10s} @ ₹{b['rate_inr']:,} = ₹{b['amount']:,}")
        print(f"  {'─'*40}")
        print(f"  TOTAL     : ₹{r['total_compensation_inr']:,}")
        print(f"\n  Documents: ✓ {', '.join(r['documents_present']) or 'None'}")
        if r["documents_missing"]:
            print(f"  Missing  : ✗ {', '.join(r['documents_missing'][:3])}")
        print(f"\n  Guidance:\n  {r['guidance']}")
        print(f"{'='*60}\n")


# ---------------------------------------------------------------------------
if __name__ == "__main__":
    CompensationAssistantAgent().run()
