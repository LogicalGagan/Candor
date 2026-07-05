import sys
import json
from pathlib import Path

# Add root folder to python path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.narrative_agent.claims_extractor import ClaimsExtractor
from src.numbers_agent.financial_parser import FinancialParser
from src.divergence_engine.scoring import DivergenceEngine
from config.settings import CACHE_DIR

def main():
    print("=== Testing Phase 3: Pipeline Integration & Divergence Scoring (AAPL 2024) ===")
    
    extractor = ClaimsExtractor()
    parser = FinancialParser(CACHE_DIR)
    engine = DivergenceEngine()
    
    quarters = ["Q1_2024", "Q2_2024", "Q3_2024", "Q4_2024"]
    # Previous quarters mapping for QoQ comparisons
    prev_quarters = {
        "Q1_2024": "Q4_2023",
        "Q2_2024": "Q1_2024",
        "Q3_2024": "Q2_2024",
        "Q4_2024": "Q3_2024"
    }
    
    history_report = []
    
    for q_label in quarters:
        print(f"\n--- Quarter: {q_label} ---")
        
        # Load transcript
        transcript_file = CACHE_DIR / f"transcript_AAPL_{q_label}.json"
        if not transcript_file.exists():
            print(f"No transcript cache found for {q_label}")
            continue
            
        with open(transcript_file, "r") as f:
            transcript_data = json.load(f)
            
        # 1. Get Claims
        claims = extractor.extract_claims(transcript_data)
        
        # 2. Get Metrics
        metrics = parser.calculate_metrics("AAPL", q_label)
        prev_q = prev_quarters.get(q_label)
        prev_metrics = parser.calculate_metrics("AAPL", prev_q) if prev_q else {}
        
        # 3. Evaluate Claims
        verdicts = []
        for claim in claims:
            res = engine.evaluate_claim(claim, metrics, prev_metrics)
            verdicts.append(res)
            
        # 4. Calculate Score
        score = engine.calculate_credibility_score(verdicts)
        
        history_report.append({
            "quarter": q_label,
            "score": score,
            "verdicts": verdicts
        })
        
        # Display Results
        print(f"Narrative Credibility Score: {score:.1f}/100")
        print("Verdict Breakdown:")
        for idx, v in enumerate(verdicts, 1):
            claim = v.claim
            print(f"  [{v.verdict}] Claim {idx}: \"{claim.claim_text}\"")
            print(f"    Metric: {claim.mapped_metric} | Expected Direction: {claim.expected_direction}")
            if v.verdict != "UNVERIFIABLE":
                print(f"    Actual QoQ Trend: {v.actual_trend_direction} (Current: {v.actual_value_current} vs Previous: {v.actual_value_previous})")
                if v.verdict == "CONTRADICTED":
                    print(f"    [CONTRADICTION] Severity: {v.severity_score:.4f}")
            else:
                print("    Actual QoQ Trend: Unverifiable")
                
    print("\n=== Longitudinal Credibility Trend Summary ===")
    for record in history_report:
        print(f"  {record['quarter']}: Score {record['score']:.1f}/100")
    print("=================================================")

if __name__ == "__main__":
    main()
