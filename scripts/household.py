"""Universal Credit for a single 22-year-old with limited capability for work and
work-related activity (LCWRA), no earnings and no housing costs, 2026-27.

Runs PolicyEngine UK (policyengine-uk==2.179.2). Three cases:
  1. a claim that included the health element before 6 April 2026 (pre-2026 claimant),
  2. a new claim from 6 April 2026 (Universal Credit Act 2025 s. 2),
  3. the Milburn review's proposal for under-25s: no health element, no replacement.
Case 3 is the award with no LCWRA element; the review's Youth Allowance is paid at
the under-25 standard allowance, so the standard allowance is unchanged.
"""
import json
from policyengine_uk import Simulation

YEAR = 2026  # tax year 2026-27


def uc(new_claim: bool, lcwra: bool) -> dict:
    situation = {
        "people": {"claimant": {
            "age": {YEAR: 22},
            "employment_income": {YEAR: 0},
            "is_disabled_for_benefits": {YEAR: lcwra},
            "uc_limited_capability_for_WRA": {YEAR: lcwra},
        }},
        "benunits": {"benunit": {
            "members": ["claimant"],
            "would_claim_uc": {YEAR: True},
            "uc_receives_new_claimant_health_element": {YEAR: new_claim},
        }},
        "households": {"household": {"members": ["claimant"], "region": {YEAR: "NORTH_WEST"}}},
    }
    sim = Simulation(situation=situation)
    get = lambda v: round(float(sim.calculate(v, YEAR)[0]), 2)
    return {
        "standard_allowance_month": round(get("uc_standard_allowance") / 12, 2),
        "health_element_month": round(get("uc_LCWRA_element") / 12, 2),
        "uc_year": get("universal_credit"),
    }


if __name__ == "__main__":
    out = {
        "pre_2026_claim": uc(new_claim=False, lcwra=True),
        "new_claim_from_april_2026": uc(new_claim=True, lcwra=True),
        "milburn_no_health_element": uc(new_claim=False, lcwra=False),
    }
    print(json.dumps(out, indent=2))
