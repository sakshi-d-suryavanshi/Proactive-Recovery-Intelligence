"""Evidence-based four-way recovery verdict engine."""
from dataclasses import dataclass, asdict
from typing import Optional, Literal
Verdict = Literal["effective", "unnecessary", "ineffective", "harmful", "ambiguous"]
@dataclass
class VerdictResult:
    verdict: Verdict
    explanation: str
    slo_met: Optional[bool]
    harmful_evidence: bool
    def to_dict(self): return asdict(self)

def slo_holds(samples, l0_ms: float, latency_multiplier=2.0, error_limit=0.01):
    """Every valid sample must satisfy both limits; missing/invalid telemetry is unknown."""
    if not samples or l0_ms <= 0: return None
    for s in samples:
        if s.get("p95_ms") is None or s.get("error_rate") is None: return None
        if s["p95_ms"] > latency_multiplier*l0_ms or s["error_rate"] > error_limit: return False
    return True

def classify(slo_met: Optional[bool], s_before: Optional[float], s_after: Optional[float],
             new_failures=False, no_action_violation: Optional[bool]=None) -> VerdictResult:
    """Harmful has priority. Unknown evidence is not silently forced into a label."""
    if s_before is not None and s_after is not None and s_after > s_before or new_failures:
        return VerdictResult("harmful", "Post-action SLO violations increased or new failures appeared; rollback is indicated.", slo_met, True)
    if slo_met is None or s_before is None or s_after is None or no_action_violation is None:
        return VerdictResult("ambiguous", "Insufficient telemetry or counterfactual evidence; do not force a four-way verdict.", slo_met, False)
    if slo_met and no_action_violation:
        return VerdictResult("effective", "SLO held throughout the stability window and no-action evidence predicts a violation.", True, False)
    if slo_met and not no_action_violation:
        return VerdictResult("unnecessary", "SLO held and available no-action evidence did not predict a violation.", True, False)
    if not slo_met and s_after <= s_before:
        return VerdictResult("ineffective", "SLO remains violated but is no worse than the equal-duration pre-action window.", False, False)
    return VerdictResult("ambiguous", "Evidence does not satisfy a supported verdict rule.", slo_met, False)
