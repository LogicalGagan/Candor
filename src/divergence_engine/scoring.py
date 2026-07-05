from typing import List, Dict, Any, Optional
from src.shared.schemas import ClaimObject
from src.shared.schemas_p3 import VerificationResult, QuarterlyCredibilityReport

class DivergenceEngine:
    def __init__(self, threshold: float = 0.002):
        self.threshold = threshold # 20bps threshold for determining change vs stable

    def evaluate_claim(self, claim: ClaimObject, metrics: dict, previous_metrics: dict) -> VerificationResult:
        """Evaluates a single claim against computed current and previous quarter metrics."""
        metric_key = claim.mapped_metric
        curr_val = metrics.get(metric_key)
        prev_val = previous_metrics.get(metric_key) if previous_metrics else None

        # Special handling for SG&A efficiency which is already a string verdict in the parser
        if metric_key == "sga_efficiency":
            if curr_val is None:
                return VerificationResult(
                    claim=claim,
                    verdict="UNVERIFIABLE"
                )
            # Since sga_efficiency returns "UP", "DOWN", or "STABLE" from parser:
            actual_dir = curr_val
            verdict = "CONFIRMED" if claim.expected_direction == actual_dir else "CONTRADICTED"
            severity = 1.0 if verdict == "CONTRADICTED" else 0.0
            return VerificationResult(
                claim=claim,
                actual_value_current=None,
                actual_value_previous=None,
                actual_trend_direction=actual_dir,
                verdict=verdict,
                severity_score=severity
            )

        # Numerical comparison logic
        if curr_val is None or prev_val is None:
            return VerificationResult(
                claim=claim,
                actual_value_current=curr_val,
                actual_value_previous=prev_val,
                actual_trend_direction="UNKNOWN",
                verdict="UNVERIFIABLE",
                severity_score=0.0
            )

        # Compute actual QoQ trend direction
        diff = curr_val - prev_val
        abs_diff = abs(diff)

        # Standard threshold checks
        if abs_diff < self.threshold:
            actual_dir = "STABLE"
        elif diff > 0:
            actual_dir = "UP"
        else:
            actual_dir = "DOWN"

        # Resolve verdict
        if claim.expected_direction == actual_dir:
            verdict = "CONFIRMED"
        elif (claim.expected_direction == "UP" and actual_dir == "DOWN") or (claim.expected_direction == "DOWN" and actual_dir == "UP"):
            verdict = "CONTRADICTED"
        else:
            # Expected change but was stable, or expected stable but changed
            verdict = "CONTRADICTED"

        # Severity is proportional to the difference size relative to the previous value
        severity = 0.0
        if verdict == "CONTRADICTED" and prev_val != 0:
            severity = abs_diff / abs(prev_val)

        return VerificationResult(
            claim=claim,
            actual_value_current=round(curr_val, 6),
            actual_value_previous=round(prev_val, 6),
            actual_trend_direction=actual_dir,
            verdict=verdict,
            severity_score=round(severity, 4)
        )

    def calculate_credibility_score(self, verdicts: List[VerificationResult]) -> float:
        """Computes the quarterly credibility score from list of verdicts."""
        if not verdicts:
            return 100.0

        # Start score at 100
        score = 100.0
        for v in verdicts:
            if v.verdict == "CONTRADICTED":
                # Double penalty for high-severity contradictions
                penalty = 30.0
                if v.severity_score > 0.05: # more than 5% deviation
                    penalty = 50.0
                score -= penalty
            elif v.verdict == "CONFIRMED":
                # Confirmations support credibility
                score += 5.0
                
        # Clamp between 0.0 and 100.0
        return max(0.0, min(100.0, score))
