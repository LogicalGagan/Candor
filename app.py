import streamlit as st
import json
import pandas as pd
import plotly.graph_objects as go
from pathlib import Path

from src.narrative_agent.claims_extractor import ClaimsExtractor
from src.numbers_agent.financial_parser import FinancialParser
from src.divergence_engine.scoring import DivergenceEngine
from config.settings import CACHE_DIR

# Set page config for a wide layout and clean default title
st.set_page_config(
    page_title="Forensic Financial Narrative Analyst",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom CSS for Premium Professional White Theme
st.markdown("""
<style>
    /* Import modern typography */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    /* Core Layout Adjustments to force pure white background */
    [data-testid="stAppViewContainer"] {
        background-color: #ffffff !important;
        font-family: 'Inter', sans-serif !important;
        color: #0f172a !important;
    }
    
    [data-testid="stHeader"] {
        background-color: #ffffff !important;
    }

    .main .block-container {
        background-color: #ffffff !important;
        padding-top: 2rem !important;
        padding-bottom: 2rem !important;
    }
    
    /* Header styling */
    h1, h2, h3 {
        font-family: 'Inter', sans-serif !important;
        font-weight: 700 !important;
        color: #0f172a !important;
        letter-spacing: -0.03em !important;
    }

    /* Premium Clean Cards */
    .glass-card {
        background: #ffffff !important;
        border: 1px solid #f1f5f9 !important;
        border-radius: 12px !important;
        padding: 24px !important;
        box-shadow: 0 4px 20px -2px rgba(15, 23, 42, 0.04) !important;
        margin-bottom: 24px !important;
    }

    /* Custom Metric Tiles with soft left borders */
    .metric-container {
        display: flex;
        flex-direction: column;
        background: #ffffff !important;
        border-left: 4px solid #6366f1 !important;
        border-top: 1px solid #f1f5f9 !important;
        border-right: 1px solid #f1f5f9 !important;
        border-bottom: 1px solid #f1f5f9 !important;
        padding: 16px 20px !important;
        border-radius: 4px 10px 10px 4px !important;
        box-shadow: 0 2px 8px -1px rgba(0, 0, 0, 0.02) !important;
        transition: all 0.2s ease-in-out !important;
    }

    .metric-container:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 4px 12px -1px rgba(0, 0, 0, 0.04) !important;
    }
    
    .metric-label {
        font-size: 0.72rem !important;
        color: #64748b !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        letter-spacing: 0.06em !important;
    }
    
    .metric-value {
        font-size: 1.7rem !important;
        font-weight: 700 !important;
        color: #0f172a !important;
        margin-top: 4px !important;
    }
    
    /* Custom Styling for Streamlit Native Selectbox */
    [data-testid="stSelectbox"] label {
        font-size: 0.8rem !important;
        font-weight: 600 !important;
        color: #64748b !important;
        text-transform: uppercase !important;
        letter-spacing: 0.05em !important;
        margin-bottom: 6px !important;
    }

    [data-testid="stSelectbox"] div[data-baseweb="select"] {
        border-radius: 8px !important;
        border: 1px solid #e2e8f0 !important;
        background-color: #ffffff !important;
        font-weight: 500 !important;
        color: #0f172a !important;
    }

    [data-testid="stSelectbox"] div[data-baseweb="select"]:hover {
        border-color: #6366f1 !important;
    }

    /* Badges */
    .badge {
        padding: 4px 10px !important;
        border-radius: 4px !important;
        font-size: 0.7rem !important;
        font-weight: 700 !important;
        text-transform: uppercase !important;
        display: inline-block !important;
        letter-spacing: 0.03em !important;
    }
    
    .badge-confirmed {
        background-color: #f0fdf4 !important;
        color: #166534 !important;
        border: 1px solid #bbf7d0 !important;
    }
    
    .badge-contradicted {
        background-color: #fef2f2 !important;
        color: #991b1b !important;
        border: 1px solid #fca5a5 !important;
    }
    
    .badge-unverifiable {
        background-color: #f8fafc !important;
        color: #475569 !important;
        border: 1px solid #e2e8f0 !important;
    }
    
    /* Tables */
    table {
        width: 100% !important;
        border-collapse: collapse !important;
        margin-top: 10px !important;
    }
    
    th {
        background-color: #f8fafc !important;
        color: #475569 !important;
        font-weight: 700 !important;
        text-align: left !important;
        padding: 14px 16px !important;
        border-bottom: 2px solid #e2e8f0 !important;
        font-size: 0.75rem !important;
        text-transform: uppercase !important;
        letter-spacing: 0.04em !important;
    }
    
    td {
        padding: 16px !important;
        border-bottom: 1px solid #f1f5f9 !important;
        color: #334155 !important;
        font-size: 0.88rem !important;
    }
</style>

""", unsafe_allow_html=True)


# App Title & Subtitle
st.markdown("""
<div style="margin-bottom: 32px;">
    <h1 style="font-size: 2.2rem; margin-bottom: 4px;">🕵️‍♂️ Market Narrative Divergence Agent</h1>
    <p style="color: #64748b; font-size: 1.1rem;">Forensic financial analyst mapping corporate narrative claims directly against regulatory SEC EDGAR filings.</p>
</div>
""", unsafe_allow_html=True)

# Setup data processors
extractor = ClaimsExtractor()
parser = FinancialParser(CACHE_DIR)
engine = DivergenceEngine()

# Sidebar / Selector Options
col_select, col_empty = st.columns([1, 3])
with col_select:
    ticker = st.selectbox("Select Target Company", ["AAPL"], index=0)

# Load Available Quarters (2024 Pilot)
quarters = ["Q1_2024", "Q2_2024", "Q3_2024", "Q4_2024"]
prev_quarters = {
    "Q1_2024": "Q4_2023",
    "Q2_2024": "Q1_2024",
    "Q3_2024": "Q2_2024",
    "Q4_2024": "Q3_2024"
}

# Run end-to-end scoring pipeline
history_reports = []
for q in quarters:
    transcript_file = CACHE_DIR / f"transcript_{ticker}_{q}.json"
    if transcript_file.exists():
        with open(transcript_file, "r") as f:
            t_data = json.load(f)
        
        claims = extractor.extract_claims(t_data)
        metrics = parser.calculate_metrics(ticker, q)
        prev_q = prev_quarters.get(q)
        prev_metrics = parser.calculate_metrics(ticker, prev_q) if prev_q else {}
        
        verdicts = []
        for claim in claims:
            verdicts.append(engine.evaluate_claim(claim, metrics, prev_metrics))
            
        score = engine.calculate_credibility_score(verdicts)
        history_reports.append({
            "quarter": q,
            "score": score,
            "verdicts": verdicts,
            "metrics": metrics
        })

# Create DataFrame for trend visualization
df_trend = pd.DataFrame([
    {"Quarter": r["quarter"], "Credibility Score": r["score"]} for r in history_reports
])

# Layout: Main Grid
col_chart, col_score = st.columns([3, 1])

with col_chart:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown("### Longitudinal Credibility Trend (2024)")
    
    # Render premium Plotly trend line chart
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_trend["Quarter"],
        y=df_trend["Credibility Score"],
        mode='lines+markers',
        name='Credibility Score',
        line=dict(color='#3b82f6', width=4),
        marker=dict(size=10, color='#1e3a8a', line=dict(width=2, color='#1e3a8a')),
        hovertemplate="Quarter: %{x}<br>Score: %{y:.1f}/100<extra></extra>"
    ))
    
    fig.update_layout(
        plot_bgcolor='rgba(255,255,255,0)',
        paper_bgcolor='rgba(255,255,255,0)',
        yaxis=dict(range=[-5, 105], gridcolor='#f1f5f9', zeroline=False, title="Score"),
        xaxis=dict(gridcolor='#f1f5f9', title="Quarter"),
        margin=dict(l=40, r=40, t=10, b=40),
        height=320
    )
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

with col_score:
    st.markdown('<div class="glass-card" style="height: 100%;">', unsafe_allow_html=True)
    st.markdown("### Latest Score")
    
    latest_report = history_reports[-1] if history_reports else None
    if latest_report:
        score_color = "#166534" if latest_report['score'] >= 70 else ("#b45309" if latest_report['score'] >= 40 else "#991b1b")
        st.markdown(f"""
        <div style="text-align: center; padding: 20px 0;">
            <span style="font-size: 5rem; font-weight: 800; color: {score_color};">{latest_report['score']:.0f}</span>
            <span style="font-size: 1.5rem; color: #94a3b8; font-weight: 500;">/100</span>
            <p style="margin-top: 12px; color: #64748b; font-weight: 500;">Quarter: {latest_report['quarter']}</p>
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

# Select Quarter for Detail Analysis
st.markdown("## 🔍 Deep-Dive Quarter Analysis")
selected_q = st.selectbox("Select Quarter to Inspect Details", quarters, index=len(quarters)-1)

q_report = next((r for r in history_reports if r["quarter"] == selected_q), None)

if q_report:
    # Metric cards for the selected quarter
    m = q_report["metrics"]
    st.markdown("### Core Financial Ratios")
    
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    
    with col_m1:
        st.markdown(f"""
        <div class="metric-container">
            <span class="metric-label">Revenue Growth (YoY)</span>
            <span class="metric-value">{m.get('revenue_growth_percentage'):.2%}</span>
        </div>
        """, unsafe_allow_html=True)
        
    with col_m2:
        st.markdown(f"""
        <div class="metric-container">
            <span class="metric-label">Gross Margin</span>
            <span class="metric-value">{m.get('gross_margin_percentage'):.2%}</span>
        </div>
        """, unsafe_allow_html=True)
        
    with col_m3:
        st.markdown(f"""
        <div class="metric-container">
            <span class="metric-label">Days Inventory Outstanding</span>
            <span class="metric-value">{m.get('days_inventory_outstanding'):.1f} Days</span>
        </div>
        """, unsafe_allow_html=True)
        
    with col_m4:
        st.markdown(f"""
        <div class="metric-container">
            <span class="metric-label">Days Sales Outstanding</span>
            <span class="metric-value">{m.get('days_sales_outstanding'):.1f} Days</span>
        </div>
        """, unsafe_allow_html=True)

    # Narrative Claims Table
    st.markdown("<br>### Narrative Verification Ledger", unsafe_allow_html=True)
    st.markdown('<div class="glass-card" style="padding: 0px !important; overflow-x: auto;">', unsafe_allow_html=True)
    
    # HTML Table Construction for strict CSS control
    table_rows = ""
    for idx, v in enumerate(q_report["verdicts"], 1):
        claim = v.claim
        badge_class = f"badge-{v.verdict.lower()}"
        
        current_display = f"{v.actual_value_current:.2%}" if v.actual_value_current is not None else "N/A"
        previous_display = f"{v.actual_value_previous:.2%}" if v.actual_value_previous is not None else "N/A"
        
        # Format metric values
        if "outstanding" in claim.mapped_metric:
            current_display = f"{v.actual_value_current:.1f} days" if v.actual_value_current is not None else "N/A"
            previous_display = f"{v.actual_value_previous:.1f} days" if v.actual_value_previous is not None else "N/A"
            
        sev_display = f"{v.severity_score:.2%}" if v.verdict == "CONTRADICTED" else "-"
        
        table_rows += f"""
        <tr>
            <td style="font-weight: 500;">{idx}</td>
            <td style="font-weight: 500; font-size: 0.95rem;">"{claim.claim_text}"</td>
            <td style="color: #4f46e5; font-family: monospace;">{claim.mapped_metric}</td>
            <td style="text-align: center; font-weight: 600;">{claim.expected_direction}</td>
            <td style="text-align: center; font-weight: 600; color: #475569;">{v.actual_trend_direction}</td>
            <td style="text-align: center;">{current_display} vs {previous_display}</td>
            <td style="text-align: center;"><span class="badge {badge_class}">{v.verdict}</span></td>
            <td style="text-align: center; font-weight: 600; color: #991b1b;">{sev_display}</td>
        </tr>
        """
        
    table_html = f"""
    <table>
        <thead>
            <tr>
                <th style="width: 5%;">#</th>
                <th style="width: 35%;">Executive Claim Text</th>
                <th style="width: 15%;">Mapped Metric</th>
                <th style="width: 8%; text-align: center;">Claimed Dir</th>
                <th style="width: 8%; text-align: center;">Actual Dir</th>
                <th style="width: 12%; text-align: center;">Actual Values (QoQ)</th>
                <th style="width: 10%; text-align: center;">Verdict</th>
                <th style="width: 7%; text-align: center;">Severity</th>
            </tr>
        </thead>
        <tbody>
            {table_rows}
        </tbody>
    </table>
    """.replace("\n", "")
    st.markdown(table_html, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)
else:
    st.info("No report details available for this quarter.")
