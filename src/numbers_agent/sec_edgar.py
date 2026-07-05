import json
import time
import requests
from pathlib import Path
from config.settings import SEC_USER_AGENT, CACHE_DIR

class SECEdgarClient:
    def __init__(self):
        self.headers = {"User-Agent": SEC_USER_AGENT}
        self.ticker_map_path = CACHE_DIR / "ticker_map.json"
        self.ticker_to_cik = {}
        self._load_ticker_map()

    def _load_ticker_map(self):
        """Loads ticker to CIK mapping from SEC or cache."""
        if self.ticker_map_path.exists():
            try:
                with open(self.ticker_map_path, "r") as f:
                    self.ticker_to_cik = json.load(f)
                return
            except Exception:
                pass

        # Fetch from SEC
        try:
            url = "https://www.sec.gov/files/company_tickers.json"
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                data = response.json()
                # Structuring as {ticker: CIK}
                mapping = {}
                for entry in data.values():
                    ticker = entry["ticker"].upper()
                    cik = str(entry["cik_str"]).zfill(10)
                    mapping[ticker] = cik
                
                with open(self.ticker_map_path, "w") as f:
                    json.dump(mapping, f)
                self.ticker_to_cik = mapping
            else:
                print(f"Error fetching ticker map: SEC returned status {response.status_code}")
        except Exception as e:
            print(f"Exception fetching SEC tickers: {e}")

    def get_cik(self, ticker: str) -> str:
        ticker = ticker.upper().strip()
        return self.ticker_to_cik.get(ticker)

    def fetch_company_facts(self, ticker: str) -> dict:
        """Fetches facts for a company from SEC EDGAR API."""
        cik = self.get_cik(ticker)
        if not cik:
            print(f"No CIK found for ticker: {ticker}")
            return None

        cache_file = CACHE_DIR / f"sec_facts_{ticker}.json"
        if cache_file.exists():
            with open(cache_file, "r") as f:
                return json.load(f)

        # Enforce rate-limiting (max 10 requests per second, so sleep 150ms)
        time.sleep(0.15)
        
        url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            if response.status_code == 200:
                facts = response.json()
                with open(cache_file, "w") as f:
                    json.dump(facts, f)
                return facts
            else:
                print(f"Failed to fetch facts for {ticker}: SEC Status {response.status_code}")
                return None
        except Exception as e:
            print(f"Exception fetching facts for {ticker}: {e}")
            return None

    def check_filing_availability(self, ticker: str, quarter_label: str) -> bool:
        """Checks if filing data exists for a specific quarter."""
        facts = self.fetch_company_facts(ticker)
        if not facts:
            return False
        
        # Look for Revenue / Sales/ Interest Income tags to confirm basic financial disclosures exist
        gaap_data = facts.get("facts", {}).get("us-gaap", {})
        if not gaap_data:
            return False

        # Normalize target quarters (e.g. Q4_2024 maps to SEC FY_2024 for 10-K)
        target_labels = [quarter_label]
        if quarter_label.startswith("Q4_"):
            year = quarter_label.split("_")[1]
            target_labels.append(f"FY_{year}")

        # Expand keys to include banking/financial services revenue metrics
        revenue_keys = [
            "RevenueFromContractWithCustomerExcludingAssessedTax", 
            "Revenues", 
            "SalesRevenueNet",
            "InterestAndDividendIncomeOperating",
            "NoninterestIncome"
        ]
        
        for key in revenue_keys:
            if key in gaap_data:
                units = gaap_data[key].get("units", {})
                for unit in units.values():
                    for item in unit:
                        form = item.get("form")
                        fy = item.get("fy")
                        fp = item.get("fp") # e.g. Q1, Q2, Q3, FY
                        if form in ["10-Q", "10-K"] and fy and fp:
                            label = f"{fp}_{fy}"
                            if label in target_labels:
                                return True
        return False
