from pydantic import BaseModel, Field
from typing import List, Literal, Optional
from src.shared.schemas import ClaimObject

class VerificationResult(BaseModel):
    claim: ClaimObject
    actual_value_current: Optional[float] = Field(None, description="Computed metric value for the current quarter")
    actual_value_previous: Optional[float] = Field(None, description="Computed metric value for the previous comparative quarter")
    actual_trend_direction: Literal["UP", "DOWN", "STABLE", "UNKNOWN"] = Field("UNKNOWN", description="Actual QoQ trend direction of the metric")
    verdict: Literal["CONFIRMED", "CONTRADICTED", "UNVERIFIABLE"] = Field(..., description="Verdict based on comparing claim with actual trend")
    severity_score: float = Field(0.0, description="Divergence magnitude (e.g., scale of contradiction)")

class QuarterlyCredibilityReport(BaseModel):
    company_ticker: str
    quarter: str
    credibility_score: float = Field(..., description="Longitudinal credibility score [0.0 - 100.0]")
    verdicts: List[VerificationResult] = Field(default_factory=list, description="Verdicts for all claims in this quarter")
