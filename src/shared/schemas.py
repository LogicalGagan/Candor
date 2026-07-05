from pydantic import BaseModel, Field
from typing import Literal

class ClaimObject(BaseModel):
    company_ticker: str = Field(..., description="The stock ticker symbol, e.g. AAPL")
    quarter: str = Field(..., description="The target quarter, format Q[1-4]_YYYY, e.g. Q1_2024")
    claim_text: str = Field(..., description="The falsifiable claim text extracted from the transcript")
    mapped_metric: Literal[
        "gross_margin_percentage",
        "revenue_growth_percentage",
        "days_inventory_outstanding",
        "days_sales_outstanding",
        "sga_efficiency",
        "operating_cash_flow_growth"
    ] = Field(..., description="The financial metric category this claim maps to")
    expected_direction: Literal["UP", "DOWN", "STABLE"] = Field(..., description="The expected direction stated by the executive")
