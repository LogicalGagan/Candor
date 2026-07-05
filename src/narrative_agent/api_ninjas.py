import json
import requests
from pathlib import Path
from config.settings import API_NINJAS_KEY, CACHE_DIR

class APINinjasClient:
    def __init__(self):
        self.api_key = API_NINJAS_KEY
        self.headers = {"X-Api-Key": self.api_key}

    def fetch_transcript(self, ticker: str, quarter: int, year: int) -> dict:
        """Fetches the earnings call transcript for a given company, quarter, and year."""
        ticker = ticker.upper().strip()
        cache_file = CACHE_DIR / f"transcript_{ticker}_Q{quarter}_{year}.json"
        
        if cache_file.exists():
            with open(cache_file, "r") as f:
                return json.load(f)

        if not self.api_key or "dummy_key" in self.api_key or self.api_key == "":
            # Returning mock/simulated availability info to allow pipeline dry-runs without API keys.
            return {"mocked": True, "ticker": ticker, "quarter": quarter, "year": year, "transcript": "Mock transcript content."}

        url = "https://api.api-ninjas.com/v1/earningstranscript"
        params = {"ticker": ticker, "quarter": quarter, "year": year}
        
        try:
            response = requests.get(url, headers=self.headers, params=params, timeout=15)
            if response.status_code == 200:
                data = response.json()
                if data and isinstance(data, list) and len(data) > 0:
                    result = data[0]
                    with open(cache_file, "w") as f:
                        json.dump(result, f)
                    return result
                else:
                    print(f"No transcript data returned from API Ninjas for {ticker} Q{quarter} {year}")
                    return None
            else:
                print(f"API Ninjas returned status {response.status_code}: {response.text}")
                return None
        except Exception as e:
            print(f"Exception calling API Ninjas for {ticker}: {e}")
            return None

    def check_transcript_availability(self, ticker: str, quarter: int, year: int) -> bool:
        """Checks if a transcript is available (either in cache or via API)."""
        ticker = ticker.upper().strip()
        cache_file = CACHE_DIR / f"transcript_{ticker}_Q{quarter}_{year}.json"
        if cache_file.exists():
            return True
            
        data = self.fetch_transcript(ticker, quarter, year)
        if data and ("mocked" not in data or data.get("transcript") != "Mock transcript content."):
            return True
        elif data and data.get("mocked"):
            # If it's mocked, we return True for testing/boilerplate flow.
            return True
        return False
