import os
from pathlib import Path
from dotenv import load_dotenv

# Base paths
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# API Keys and headers
API_NINJAS_KEY = os.getenv("API_NINJAS_KEY", "").strip()
SEC_USER_AGENT = os.getenv("SEC_USER_AGENT", "MarketDivergenceAgent/1.0 (anon@example.com)").strip()

# Cache Directory
CACHE_DIR = BASE_DIR / ".cache"
CACHE_DIR.mkdir(exist_ok=True)

# Validate config
if not SEC_USER_AGENT or "your_email" in SEC_USER_AGENT or "tester@example.com" in SEC_USER_AGENT:
    print("Warning: SEC_USER_AGENT is not configured properly. SEC EDGAR requests may be blocked.")

if not API_NINJAS_KEY or "your_api_ninjas_key" in API_NINJAS_KEY or "dummy_key" in API_NINJAS_KEY:
    print("Warning: API_NINJAS_KEY is missing. Narrative transcript requests will fail or use mock data.")
