# Candor: Forensic Financial Narrative Divergence Agent

**Candor** is an autonomous multi-agent forensic analysis system designed to detect "credibility drift" in public companies. By directly cross-checking executive narrative statements from earnings calls against cold, hard regulatory numbers (SEC EDGAR), Candor automatically flags when a corporate narrative diverges from financial reality.

---

## 🔍 The Problem & Solution

*   **The Problem:** Corporate management teams often mask deteriorating operational performance with optimistic, non-falsifiable rhetoric. Spotting these divergences requires hours of manual transcript reading and cross-referencing against quarterly SEC filings (10-Q/10-K).
*   **The Solution:** **Candor** automates this forensic process. It parses transcripts into structured falsifiable claims, computes matching standard financial ratios, and rates management's alignment as **Confirmed**, **Contradicted**, or **Unverifiable**.

---

## 📐 System Architecture

Candor uses a decoupled, contract-bridged pipeline architecture:

```mermaid
graph TD
    %% Sources
    subgraph DS ["Data Sources"]
        API_Ninjas["API Ninjas Transcript API"]
        SEC_Edgar["SEC EDGAR API (Company Facts)"]
    end

    %% Ingestion
    subgraph IC ["Ingestion & Cache"]
        Transcript_Mgr["Transcript Manager<br>(Local JSON Cache)"]
        Filing_Mgr["SEC Ingestion Engine<br>(User-Agent Compliant)"]
        Local_Db[".cache/ JSON Files"]
    end

    %% Pipelines
    subgraph NA ["Narrative Agent (Workstream A)"]
        Claim_Extractor["Narrative Claim Agent<br>(LLM/Prompt Engine)"]
    end

    subgraph NU ["Numbers Agent (Workstream B)"]
        Math_Engine["Financial Grounding Agent<br>(Time-Series Ratios Calculator)"]
    end

    %% scoring
    subgraph DE ["Divergence Engine"]
        Divergence_Scorer["Scoring & Verdict Engine<br>(Deterministic Matcher)"]
        Scoring_Matrix["Longitudinal Credibility Tracker"]
    end

    %% Presentation
    subgraph PL ["Presentation Layer"]
        Streamlit_App["Streamlit Dashboard UI<br>(Pure White / Indigo Accent)"]
    end


    API_Ninjas --> Transcript_Mgr
    SEC_Edgar --> Filing_Mgr
    Transcript_Mgr --> Local_Db
    Filing_Mgr --> Local_Db
    Local_Db --> Claim_Extractor
    Local_Db --> Math_Engine
    Claim_Extractor -- "Claim Object (Contract)" --> Divergence_Scorer
    Math_Engine -- "Financial Metrics Vector" --> Divergence_Scorer
    Divergence_Scorer --> Scoring_Matrix
    Scoring_Matrix --> Streamlit_App
```

---

## 🤝 The Shared Data Contract (Bridge Interface)

The Narrative Pipeline and the Numbers Pipeline communicate via a strict JSON Claim Object:

```json
{
  "company_ticker": "AAPL",
  "quarter": "Q1_2024",
  "claim_text": "Expect gross margin to be between 46.0% and 47.0% next quarter.",
  "mapped_metric": "gross_margin_percentage",
  "expected_direction": "UP"
}
```

### Supported Metric Categories:
*   `gross_margin_percentage`
*   `revenue_growth_percentage`
*   `days_inventory_outstanding`
*   `days_sales_outstanding`
*   `sga_efficiency`
*   `operating_cash_flow_growth`

---

## 🗂 Project Directory Structure

```
AGENTIC_AI/
│
├── config/
│   └── settings.py          # Environment, key management, and cache directories
│
├── src/
│   ├── narrative_agent/     # Workstream A (Transcripts & claim extraction)
│   │   ├── api_ninjas.py    # Transcript client (with mock fallbacks)
│   │   └── claims_extractor.py # Claim parsing heuristics
│   │
│   ├── numbers_agent/       # Workstream B (SEC facts & calculations)
│   │   ├── sec_edgar.py     # SEC EDGAR client
│   │   └── financial_parser.py # Financial ratio & YTD OCF math
│   │
│   ├── divergence_engine/   # Scoring and aggregation
│   │   └── scoring.py       # Verdict logic & Credibility Score calculator
│   │
│   └── shared/
│       ├── schemas.py       # Pydantic schemas (ClaimObject)
│       └── schemas_p3.py    # Pydantic schemas (VerificationResult)
│
├── scripts/                 # Automated validation tests
│   ├── validate_week1.py
│   ├── test_phase2.py
│   └── test_phase3.py
│
├── .cache/                  # Local cached data (JSON)
├── app.py                   # Streamlit Web Dashboard (Premium UI)
├── requirements.txt         # Core dependencies
└── README.md
```

---

## ⚡ Getting Started & Running Locally

### 1. Prerequisites
Ensure you have Python 3.10+ installed.

### 2. Installation
Clone the workspace and install the required dependencies:
```powershell
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file in the root directory (based on `.env.example`):
```env
# Optional API Ninjas Transcript Key
API_NINJAS_KEY=your_key_here

# Required SEC EDGAR user-agent string
SEC_USER_AGENT=YourNameOrCompany (your_email@example.com)
```

### 4. Run the Verification Test Suite
Run the integration and verification tests in order:
```powershell
# Phase 1: Data availability validation
python scripts/validate_week1.py

# Phase 2: Claims & Financial ratios calculator test
python scripts/test_phase2.py

# Phase 3: Verdict and scoring verification
python scripts/test_phase3.py
```

### 5. Launch the Dashboard UI
Start the interactive Streamlit dashboard:
```powershell
streamlit run app.py
```
Open **`http://localhost:8501`** in your browser to inspect the longitudinal credibility drift charts and narrative ledger!
