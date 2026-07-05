import csv
import sys
from pathlib import Path

# Add root folder to python path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.numbers_agent.sec_edgar import SECEdgarClient;
from src.narrative_agent.api_ninjas import APINinjasClient;

def main():
    print("Initializing Data Validation for Week 1...")
    
    # 15 candidate tickers to evaluate
    tickers = [
        "AAPL", "MSFT", "GOOGL", "TSLA", "NVDA", 
        "NFLX", "WMT", "TGT", "JPM", "GS", 
        "GE", "XOM", "CAT", "AMD", "INTC"
    ]
    
    # 4 consecutive quarters to check (2024 quarters)
    quarters = [
        {"label": "Q1_2024", "num": 1, "year": 2024},
        {"label": "Q2_2024", "num": 2, "year": 2024},
        {"label": "Q3_2024", "num": 3, "year": 2024},
        {"label": "Q4_2024", "num": 4, "year": 2024}
    ]
    
    sec_client = SECEdgarClient()
    ninjas_client = APINinjasClient()
    
    results = []
    
    print(f"Validating {len(tickers)} companies over {len(quarters)} quarters...")
    
    for ticker in tickers:
        print(f"Processing ticker: {ticker}")
        # Fetching facts once to populate cache
        sec_client.fetch_company_facts(ticker)
        
        for q in quarters:
            q_label = q["label"]
            q_num = q["num"]
            year = q["year"]
            
            # Check SEC filing availability
            filing_ok = sec_client.check_filing_availability(ticker, q_label)
            # Check API Ninjas Transcript availability
            transcript_ok = ninjas_client.check_transcript_availability(ticker, q_num, year)
            
            results.append({
                "company": ticker,
                "quarter": q_label,
                "transcript_available": "Y" if transcript_ok else "N",
                "filing_available": "Y" if filing_ok else "N"
            })
            
    # Write to CSV
    csv_file = Path(__file__).resolve().parent.parent / "data_availability.csv"
    with open(csv_file, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["company", "quarter", "transcript_available", "filing_available"])
        writer.writeheader()
        writer.writerows(results)
        
    print(f"Data validation complete. Results written to: {csv_file}")

if __name__ == "__main__":
    main()
