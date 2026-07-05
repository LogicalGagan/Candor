import json
from pathlib import Path
from typing import Dict, Any, Optional

class FinancialParser:
    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir

    def _get_sec_fact_value(self, gaap_data: dict, tags: list, fy: int, fp: str, form: str) -> Optional[float]:
        """Helper to fetch a specific period value using a list of fallback SEC tags."""
        for tag in tags:
            if tag in gaap_data:
                units = gaap_data[tag].get("units", {})
                for unit_key, items in units.items():
                    # For Q4, check both forms '10-K' with fp='FY' and standard form
                    target_fp = "FY" if fp == "Q4" else fp
                    target_forms = ["10-K"] if fp == "Q4" else ["10-Q", "10-K"]
                    
                    for item in items:
                        if item.get("fy") == fy and item.get("fp") == target_fp and item.get("form") in target_forms:
                            # Verify if it is a quarterly or period-end value (look at frame or start/end dates if needed)
                            return float(item.get("val"))
        return None

    def _get_ytd_cash_flow(self, gaap_data: dict, tags: list, fy: int, fp: str) -> Optional[float]:
        """Fetches Year-To-Date cash flows since Cash Flow Statements are cumulative in SEC filings."""
        form = "10-K" if fp == "Q4" else "10-Q"
        target_fp = "FY" if fp == "Q4" else fp
        for tag in tags:
            if tag in gaap_data:
                units = gaap_data[tag].get("units", {})
                for items in units.values():
                    for item in items:
                        if item.get("fy") == fy and item.get("fp") == target_fp and item.get("form") == form:
                            return float(item.get("val"))
        return None

    def calculate_metrics(self, ticker: str, quarter_label: str) -> Dict[str, Any]:
        """Calculates and returns core ratios for a given company and quarter (format: Q[1-4]_YYYY)."""
        ticker = ticker.upper().strip()
        cache_file = self.cache_dir / f"sec_facts_{ticker}.json"
        
        if not cache_file.exists():
            print(f"No cached SEC facts found for {ticker}")
            return {}

        with open(cache_file, "r") as f:
            facts = json.load(f)

        gaap_data = facts.get("facts", {}).get("us-gaap", {})
        if not gaap_data:
            return {}

        # Parse quarter and year
        try:
            fp_part, fy_part = quarter_label.split("_")
            year = int(fy_part)
            quarter = fp_part # e.g. Q1, Q2, Q3, Q4
        except ValueError:
            print(f"Invalid quarter label format: {quarter_label}")
            return {}

        # 1. Revenue
        rev_tags = ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet"]
        revenue = self._get_sec_fact_value(gaap_data, rev_tags, year, quarter, "10-Q")
        
        # YoY Revenue (Previous year same quarter)
        prev_revenue = self._get_sec_fact_value(gaap_data, rev_tags, year - 1, quarter, "10-Q")
        
        rev_growth = None
        if revenue and prev_revenue:
            rev_growth = (revenue - prev_revenue) / prev_revenue

        # 2. Gross Margin
        cogs_tags = ["CostOfGoodsAndServicesSold", "CostOfGoodsSold", "CostOfRevenue"]
        cogs = self._get_sec_fact_value(gaap_data, cogs_tags, year, quarter, "10-Q")
        gp_tags = ["GrossProfit", "GrossProfitFromOperations"]
        gross_profit = self._get_sec_fact_value(gaap_data, gp_tags, year, quarter, "10-Q")

        if not gross_profit and revenue and cogs:
            gross_profit = revenue - cogs

        gross_margin = None
        if gross_profit and revenue:
            gross_margin = gross_profit / revenue

        # 3. SG&A Expenses & Efficiency
        sga_tags = ["SellingGeneralAndAdministrativeExpense", "GeneralAndAdministrativeExpense"]
        sga = self._get_sec_fact_value(gaap_data, sga_tags, year, quarter, "10-Q")
        prev_sga = self._get_sec_fact_value(gaap_data, sga_tags, year - 1, quarter, "10-Q")
        
        sga_efficiency = "STABLE"
        if sga and prev_sga and rev_growth is not None:
            sga_growth = (sga - prev_sga) / prev_sga
            # If expenses grew faster than revenue, efficiency is DOWN. Otherwise UP/STABLE
            if sga_growth > rev_growth + 0.02:
                sga_efficiency = "DOWN"
            elif sga_growth < rev_growth - 0.02:
                sga_efficiency = "UP"

        # 4. Receivables & DSO
        rec_tags = ["AccountsReceivableNetCurrent", "ReceivablesNetCurrent"]
        receivables = self._get_sec_fact_value(gaap_data, rec_tags, year, quarter, "10-Q")
        dso = None
        if receivables and revenue:
            dso = (receivables / revenue) * 90

        # 5. Inventory & DIO
        inv_tags = ["InventoryNet", "Inventories"]
        inventory = self._get_sec_fact_value(gaap_data, inv_tags, year, quarter, "10-Q")
        dio = None
        if inventory and cogs:
            dio = (inventory / cogs) * 90
        elif inventory and revenue: # Fallback if COGS is not resolved
            dio = (inventory / (revenue * 0.5)) * 90

        # 6. Operating Cash Flow (deducting YTD for Q2, Q3, Q4)
        ocf_tags = ["NetCashProvidedByUsedInOperatingActivities"]
        
        ytd_ocf = self._get_ytd_cash_flow(gaap_data, ocf_tags, year, quarter)
        prev_ytd_ocf = self._get_ytd_cash_flow(gaap_data, ocf_tags, year - 1, quarter)
        
        # Calculate isolated quarterly cash flow
        ocf = ytd_ocf
        prev_ocf = prev_ytd_ocf
        
        if quarter == "Q2":
            q1_ytd = self._get_ytd_cash_flow(gaap_data, ocf_tags, year, "Q1")
            pq1_ytd = self._get_ytd_cash_flow(gaap_data, ocf_tags, year - 1, "Q1")
            if ytd_ocf and q1_ytd: ocf = ytd_ocf - q1_ytd
            if prev_ytd_ocf and pq1_ytd: prev_ocf = prev_ytd_ocf - pq1_ytd
        elif quarter == "Q3":
            q2_ytd = self._get_ytd_cash_flow(gaap_data, ocf_tags, year, "Q2")
            pq2_ytd = self._get_ytd_cash_flow(gaap_data, ocf_tags, year - 1, "Q2")
            if ytd_ocf and q2_ytd: ocf = ytd_ocf - q2_ytd
            if prev_ytd_ocf and pq2_ytd: prev_ocf = prev_ytd_ocf - pq2_ytd
        elif quarter == "Q4":
            q3_ytd = self._get_ytd_cash_flow(gaap_data, ocf_tags, year, "Q3")
            pq3_ytd = self._get_ytd_cash_flow(gaap_data, ocf_tags, year - 1, "Q3")
            if ytd_ocf and q3_ytd: ocf = ytd_ocf - q3_ytd
            if prev_ytd_ocf and pq3_ytd: prev_ocf = prev_ytd_ocf - pq3_ytd

        ocf_growth = None
        if ocf and prev_ocf:
            ocf_growth = (ocf - prev_ocf) / abs(prev_ocf)

        return {
            "company_ticker": ticker,
            "quarter": quarter_label,
            "revenue": revenue,
            "revenue_growth_percentage": rev_growth,
            "gross_margin_percentage": gross_margin,
            "sga_efficiency": sga_efficiency,
            "days_sales_outstanding": dso,
            "days_inventory_outstanding": dio,
            "operating_cash_flow_growth": ocf_growth
        }
