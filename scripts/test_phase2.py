import sys
import json
from pathlib import Path

# Add root folder to python path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.narrative_agent.claims_extractor import ClaimsExtractor
from src.numbers_agent.financial_parser import FinancialParser
from config.settings import CACHE_DIR

def main():
    print("=== Testing Phase 2 Core Pipelines (AAPL 2024 Pilot) ===")
    
    extractor = ClaimsExtractor()
    parser = FinancialParser(CACHE_DIR)
    
    quarters = ["Q1_2024", "Q2_2024", "Q3_2024", "Q4_2024"]
    
    for q_label in quarters:
        print(f"\n--- Processing Quarter: {q_label} ---")
        
        # Load cached transcript
        transcript_file = CACHE_DIR / f"transcript_AAPL_{q_label}.json"
        if not transcript_file.exists():
            print(f"No transcript found for {q_label} at {transcript_file}")
            continue
            
        with open(transcript_file, "r") as f:
            transcript_data = json.load(f)
            
        # 1. Narrative Extraction
        print("[Workstream A] Extracting Claims...")
        claims = extractor.extract_claims(transcript_data)
        for i, claim in enumerate(claims, 1):
            print(f"  Claim {i}:")
            print(f"    Text: \"{claim.claim_text}\"")
            print(f"    Metric: {claim.mapped_metric}")
            print(f"    Expected: {claim.expected_direction}")

        # 2. Financial Parsing
        print("[Workstream B] Computing Financial Metrics...")
        metrics = parser.calculate_metrics("AAPL", q_label)
        if metrics:
            print("  Calculated Metrics:")
            print(f"    Revenue Growth: {metrics.get('revenue_growth_percentage'):.2%}" if metrics.get('revenue_growth_percentage') is not None else "    Revenue Growth: N/A")
            print(f"    Gross Margin: {metrics.get('gross_margin_percentage'):.2%}" if metrics.get('gross_margin_percentage') is not None else "    Gross Margin: N/A")
            print(f"    SG&A Efficiency: {metrics.get('sga_efficiency')}")
            print(f"    DSO: {metrics.get('days_sales_outstanding'):.1f} days" if metrics.get('days_sales_outstanding') is not None else "    DSO: N/A")
            print(f"    DIO: {metrics.get('days_inventory_outstanding'):.1f} days" if metrics.get('days_inventory_outstanding') is not None else "    DIO: N/A")
            print(f"    Operating Cash Flow Growth: {metrics.get('operating_cash_flow_growth'):.2%}" if metrics.get('operating_cash_flow_growth') is not None else "    Operating Cash Flow Growth: N/A")
        else:
            print("  No metrics calculated.")
            
    print("\n=== Phase 2 Pipelines Verification Complete ===")

if __name__ == "__main__":
    main()
