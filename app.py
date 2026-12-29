import streamlit as st
import yfinance as yf
import streamlit.components.v1 as components
# >>> NYZ MERGE nyz_access and nyz_bench imports <<<
import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.express as px
from datetime import datetime
import time
from functools import wraps
from io import BytesIO
import statistics
import math
import re
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor, as_completed
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER

# ============================================================================
# STREAMLIT CONFIGURATION
# ============================================================================.
st.set_page_config(
    page_title="NYZTrade Stock Valuation + Screener Professional dashboard",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ============================================================================
# MOBILE-OPTIMIZED CSS STYLING
# ============================================================================.
st.markdown("""
<style>
    /* Mobile-first responsive design */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp {
        font-family: 'Inter', sans-serif;
    }
    
    /* Main Container Styling */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 1.5rem 1rem;
        border-radius: 12px;
        margin: 0.5rem 0 1rem 0;
        text-align: center;
        box-shadow: 0 8px 25px rgba(102, 126, 234, 0.2);
    }
    
    .main-header h1 {
        font-size: 1.8rem;
        margin-bottom: 0.5rem;
        font-weight: 700;
    }
    
    .main-header h3 {
        font-size: 1.1rem;
        margin-bottom: 0.3rem;
        font-weight: 500;
        opacity: 0.9;
    }
    
    .main-header p {
        font-size: 0.9rem;
        margin: 0;
        opacity: 0.8;
    }
    
    .auth-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 15px;
        padding: 2rem 1rem;
        text-align: center;
        color: white;
        margin: 1rem 0;
        box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
    }
    
    .stats-container {
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
        gap: 0.75rem;
        margin: 1rem 0;
        padding: 0 0.5rem;
    }
    
    .stat-card {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
        padding: 1rem 0.5rem;
        border-radius: 10px;
        text-align: center;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    
    .stat-card h3 {
        font-size: 1.5rem;
        margin: 0 0 0.25rem 0;
        font-weight: 600;
    }
    
    .stat-card p {
        font-size: 0.8rem;
        margin: 0;
        opacity: 0.9;
    }
    
    .highlight-box {
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.1), rgba(59, 130, 246, 0.1));
        border: 2px solid rgba(34, 197, 94, 0.3);
        border-radius: 12px;
        padding: 1rem;
        margin: 1rem 0;
    }
    
    .success-message {
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.15), rgba(16, 185, 129, 0.15));
        border: 1px solid rgba(34, 197, 94, 0.3);
        color: #059669;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    
    .metric-card {
        background: linear-gradient(135deg, #1e1b4b, #312e81);
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
        margin: 0.5rem 0;
        border: 1px solid rgba(124, 58, 237, 0.3);
        box-shadow: 0 6px 20px rgba(124, 58, 237, 0.15);
        min-height: 100px;
        display: flex;
        flex-direction: column;
        justify-content: center;
    }
    
    .metric-value {
        font-size: 1.4rem;
        font-weight: bold;
        color: #a78bfa;
        margin: 0.3rem 0;
        line-height: 1.2;
    }
    
    .metric-label {
        font-size: 0.75rem;
        color: #c4b5fd;
        text-transform: uppercase;
        letter-spacing: 0.5px;
        line-height: 1.3;
    }
    
    .company-header {
        background: linear-gradient(135deg, #1e1b4b, #312e81);
        border-radius: 15px;
        padding: 1.5rem 1rem;
        margin: 1rem 0;
        border: 1px solid rgba(167, 139, 250, 0.3);
        box-shadow: 0 8px 25px rgba(124, 58, 237, 0.15);
    }
    
    .company-title {
        font-size: 1.8rem;
        color: #e2e8f0;
        margin-bottom: 0.5rem;
        font-weight: 700;
        line-height: 1.3;
    }
    
    .company-info {
        color: #a78bfa;
        font-size: 0.9rem;
        margin: 0.15rem 0;
        line-height: 1.4;
    }
    
    .fair-value-card {
        background: linear-gradient(135deg, #059669, #10b981);
        border-radius: 15px;
        padding: 1.5rem 1rem;
        color: white;
        text-align: center;
        box-shadow: 0 8px 25px rgba(16, 185, 129, 0.3);
        margin: 1rem 0;
    }
    
    .fair-value-title {
        font-size: 1rem;
        margin-bottom: 0.5rem;
        opacity: 0.9;
    }
    
    .fair-value-amount {
        font-size: 2.2rem;
        font-weight: bold;
        margin: 1rem 0;
        line-height: 1.2;
    }
    
    .fair-value-details {
        font-size: 0.9rem;
        opacity: 0.8;
        line-height: 1.4;
    }
    
    .section-header {
        font-size: 1.3rem;
        color: #a78bfa;
        margin: 1.5rem 0 1rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid rgba(167, 139, 250, 0.3);
        font-weight: 600;
    }
    
    .recommendation-card {
        border-radius: 12px;
        padding: 1.2rem 1rem;
        text-align: center;
        margin: 1rem 0;
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.1);
    }
    
    .rec-strong-buy {
        background: linear-gradient(135deg, #059669, #10b981);
        color: white;
    }
    
    .rec-buy {
        background: linear-gradient(135deg, #0891b2, #06b6d4);
        color: white;
    }
    
    .rec-hold {
        background: linear-gradient(135deg, #ca8a04, #eab308);
        color: white;
    }
    
    .rec-avoid {
        background: linear-gradient(135deg, #dc2626, #ef4444);
        color: white;
    }
    
    .valuation-box {
        background: rgba(30, 27, 75, 0.6);
        border: 1px solid rgba(167, 139, 250, 0.3);
        border-radius: 12px;
        padding: 1.2rem;
        margin: 1rem 0;
    }
    
    .valuation-method {
        color: #a78bfa;
        font-size: 1.1rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    
    .valuation-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin: 0.4rem 0;
        padding: 0.4rem;
        border-radius: 6px;
        background: rgba(167, 139, 250, 0.05);
        font-size: 0.9rem;
    }
    
    .valuation-label {
        color: #c4b5fd;
        font-weight: 500;
    }
    
    .valuation-value {
        color: #e2e8f0;
        font-weight: 600;
    }
    
    .welcome-section {
        background: linear-gradient(135deg, rgba(124, 58, 237, 0.1), rgba(167, 139, 250, 0.1));
        border-radius: 15px;
        padding: 2rem 1rem;
        text-align: center;
        margin: 2rem 0;
        border: 1px solid rgba(124, 58, 237, 0.2);
    }
    
    .welcome-title {
        font-size: 2rem;
        color: #a78bfa;
        margin-bottom: 1rem;
        font-weight: 700;
        line-height: 1.3;
    }
    
    .welcome-subtitle {
        font-size: 1.1rem;
        color: #c4b5fd;
        margin-bottom: 1.5rem;
        line-height: 1.4;
    }
    
    .feature-list {
        text-align: left;
        max-width: 600px;
        margin: 0 auto;
        color: #e2e8f0;
    }
    
    .feature-list li {
        margin: 0.4rem 0;
        font-size: 1rem;
        line-height: 1.5;
    }
    
    /* 52-week range styling */
    .range-container {
        background: rgba(30, 27, 75, 0.6);
        border-radius: 12px;
        padding: 1.2rem;
        margin: 1rem 0;
        border: 1px solid rgba(167, 139, 250, 0.3);
    }
    
    .range-labels {
        display: flex;
        justify-content: space-between;
        margin-bottom: 1rem;
        font-size: 0.85rem;
        color: #a78bfa;
    }
    
    .range-bar {
        width: 100%;
        height: 18px;
        background: linear-gradient(90deg, #dc2626 0%, #eab308 50%, #059669 100%);
        border-radius: 9px;
        position: relative;
        margin: 1rem 0;
        box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.2);
    }
    
    .range-indicator {
        position: absolute;
        top: -3px;
        width: 4px;
        height: 24px;
        background: #e2e8f0;
        border-radius: 2px;
        box-shadow: 0 2px 6px rgba(0, 0, 0, 0.3);
    }
    
    .range-info {
        text-align: center;
        margin-top: 1rem;
        color: #e2e8f0;
        font-weight: 600;
        font-size: 0.9rem;
        line-height: 1.4;
    }
    
    /* Footer styling */
    .footer {
        background: linear-gradient(135deg, #1e1b4b, #312e81);
        color: #c4b5fd;
        text-align: center;
        padding: 1.5rem 1rem;
        border-radius: 12px;
        margin-top: 2rem;
        border: 1px solid rgba(167, 139, 250, 0.2);
    }
    
    .disclaimer {
        font-size: 0.85rem;
        color: #94a3b8;
        margin-top: 1rem;
        font-style: italic;
        line-height: 1.4;
    }
    
    /* Mobile responsiveness */
    @media (max-width: 768px) {
        .main-header {
            padding: 1rem 0.5rem;
            margin: 0.25rem 0 0.75rem 0;
        }
        
        .main-header h1 {
            font-size: 1.5rem;
        }
        
        .main-header h3 {
            font-size: 1rem;
        }
        
        .main-header p {
            font-size: 0.8rem;
        }
        
        .stats-container {
            grid-template-columns: repeat(2, 1fr);
            gap: 0.5rem;
            padding: 0 0.25rem;
        }
        
        .stat-card {
            padding: 0.75rem 0.5rem;
        }
        
        .stat-card h3 {
            font-size: 1.2rem;
        }
        
        .company-title {
            font-size: 1.4rem;
        }
        
        .fair-value-amount {
            font-size: 1.8rem;
        }
        
        .welcome-title {
            font-size: 1.6rem;
        }
        
        .metric-card {
            padding: 0.75rem;
            min-height: 85px;
        }
        
        .metric-value {
            font-size: 1.2rem;
        }
        
        .metric-label {
            font-size: 0.7rem;
        }
        
        .valuation-row {
            font-size: 0.8rem;
            padding: 0.3rem;
        }
        
        .section-header {
            font-size: 1.1rem;
        }
    }
    
    @media (max-width: 480px) {
        .stats-container {
            grid-template-columns: 1fr;
        }
        
        .main-header h1 {
            font-size: 1.3rem;
        }
        
        .company-title {
            font-size: 1.2rem;
        }
        
        .fair-value-amount {
            font-size: 1.6rem;
        }
        
        .metric-value {
            font-size: 1rem;
        }
    }
    
    /* Ensure proper contrast and visibility */
    .stSelectbox > div > div {
        background-color: rgba(255, 255, 255, 0.05) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
    }
    
    .stButton > button {
        border-radius: 8px !important;
        border: none !important;
        font-weight: 500 !important;
    }
    
    /* Fix potential black screen issues */
    .stApp > div {
        background: transparent !important;
    }
    
    .main > div {
        background: transparent !important;
    }
</style>
""", unsafe_allow_html=True)

# >>> NYZ MERGE nyz_bench, folded in <<<
# ===========================================================================
# INDUSTRY CLASSIFICATION  (was nyz_bench.py)
# ===========================================================================
BENCH_FULL = {
    # --- Financial Services ---
    "Banks — PSU":                       (9, 1.1, 8, 'Financial Services', 'v'),
    "Banks — Private":                   (18, 2.6, 11, 'Financial Services', 'v'),
    "Credit Services":                   (16.0, 2.8, 10.0, 'Financial Services', 'd'),
    "Credit Services / NBFC":            (16, 2.8, 10, 'Financial Services', 'v'),
    "Financial Services":                (15.0, 2.2, 9.0, 'Financial Services', 'd'),
    "Insurance":                         (20, 2.0, 12, 'Financial Services', 'v'),
    "Insurance - Life":                  (20.0, 2.0, 12.0, 'Financial Services', 'd'),
    "Insurance - Property & Casualty":   (18.0, 1.8, 11.0, 'Financial Services', 'd'),
    "Money Center Banks":                (12.0, 1.2, 8.0, 'Financial Services', 'd'),
    # --- Technology ---
    "Information Technology":            (24, 4.2, 16, 'Technology', 'v'),
    "Information Technology Services":   (24.0, 4.2, 16.0, 'Technology', 'd'),
    "Telecom":                           (22, 3.0, 9, 'Technology', 'v'),
    "Wireless Communications":           (18.0, 2.8, 12.0, 'Technology', 'd'),
    # --- Healthcare & Pharma ---
    "Drug Manufacturers - Major":        (26.0, 3.2, 15.0, 'Healthcare & Pharma', 'd'),
    "Drug Manufacturers - Other":        (28.0, 3.5, 16.0, 'Healthcare & Pharma', 'd'),
    "Medical Services":                  (32.0, 3.8, 18.0, 'Healthcare & Pharma', 'd'),
    "Pharmaceuticals":                   (28, 4.2, 17, 'Healthcare & Pharma', 'v'),
    # --- Industrial & Manufacturing ---
    "Air Delivery & Freight":            (20, 2.8, 12, 'Industrial & Manufacturing', 'v'),
    "Auto Manufacturers":                (18, 2.2, 11, 'Industrial & Manufacturing', 'v'),
    "Auto Manufacturers - Major":        (18.0, 2.2, 10.0, 'Industrial & Manufacturing', 'd'),
    "Auto Parts":                        (22.0, 2.8, 12.0, 'Industrial & Manufacturing', 'b'),
    "Diversified Electronics":           (24.0, 3.0, 13.0, 'Industrial & Manufacturing', 'd'),
    "Diversified Machinery":             (20.0, 2.5, 11.0, 'Industrial & Manufacturing', 'd'),
    "Steel & Iron":                      (12.0, 1.0, 6.0, 'Industrial & Manufacturing', 'b'),
    # --- Energy & Utilities ---
    "Electric Utilities":                (14.0, 1.2, 8.0, 'Energy & Utilities', 'b'),
    "Gas Utilities":                     (16.0, 1.5, 9.0, 'Energy & Utilities', 'b'),
    "Oil & Gas":                         (10, 1.4, 7, 'Energy & Utilities', 'v'),
    "Oil & Gas Operations":              (8.0, 0.8, 5.0, 'Energy & Utilities', 'd'),
    "Oil & Gas Refining & Marketing":    (10.0, 1.0, 6.0, 'Energy & Utilities', 'd'),
    "Power Generation":                  (14, 1.8, 9, 'Energy & Utilities', 'v'),
    "Renewable Energy":                  (25.0, 2.0, 12.0, 'Energy & Utilities', 'd'),
    # --- Consumer & Retail ---
    "Beverages":                         (38, 7.0, 24, 'Consumer & Retail', 'v'),
    "Consumer Durables":                 (34, 6.0, 22, 'Consumer & Retail', 'v'),
    "FMCG / Packaged Foods":             (36, 7.5, 24, 'Consumer & Retail', 'v'),
    "Food - Major Diversified":          (35.0, 4.5, 18.0, 'Consumer & Retail', 'd'),
    "Hotels & Leisure":                  (30, 4.0, 18, 'Consumer & Retail', 'v'),
    "Jewelry Stores":                    (25.0, 2.8, 15.0, 'Consumer & Retail', 'd'),
    "Retail":                            (40, 7.0, 25, 'Consumer & Retail', 'v'),
    "Retail - Apparel & Accessories":    (28.0, 3.2, 16.0, 'Consumer & Retail', 'd'),
    # --- Materials & Chemicals ---
    "Agricultural Chemicals":            (20.0, 2.2, 11.0, 'Materials & Chemicals', 'b'),
    "Cement":                            (22, 3.0, 13, 'Materials & Chemicals', 'v'),
    "Cement & Aggregates":               (16.0, 1.8, 8.0, 'Materials & Chemicals', 'd'),
    "Chemicals - Major Diversified":     (22.0, 2.5, 12.0, 'Materials & Chemicals', 'd'),
    "Chemicals — Specialty":             (26, 4.0, 16, 'Materials & Chemicals', 'v'),
    "Metals — Non-ferrous":              (13, 1.6, 8, 'Materials & Chemicals', 'v'),
    "Paints":                            (45, 9.0, 30, 'Materials & Chemicals', 'v'),
    # --- Real Estate & Construction ---
    "Construction & Infra":              (18, 2.2, 11, 'Real Estate & Construction', 'v'),
    "Real Estate":                       (20, 2.0, 13, 'Real Estate & Construction', 'v'),
    "Real Estate Development":           (15.0, 1.2, 12.0, 'Real Estate & Construction', 'd'),
    # --- Textiles ---
    "Textile Industrial":                (18.0, 1.5, 10.0, 'Textiles', 'd'),
    "Textiles":                          (14, 1.6, 9, 'Textiles', 'v'),
    # --- Not listed ---
    "General / not listed":              (20, 2.5, 12, 'Not listed', 'b'),
}

# The sector averages, shown beside an industry so an unusual multiple is
# visible as unusual rather than taken on trust.
SECTOR_AVG = {
    "Financial Services":          (15.0, 2.0, 10.0),
    "Technology":                  (24.0, 4.0, 16.0),
    "Healthcare & Pharma":         (28.0, 3.4, 16.0),
    "Industrial & Manufacturing":  (20.0, 2.5, 11.0),
    "Energy & Utilities":          (12.0, 1.2, 7.0),
    "Consumer & Retail":           (30.0, 3.5, 16.0),
    "Materials & Chemicals":       (18.0, 2.0, 10.0),
    "Real Estate & Construction":  (15.0, 1.2, 12.0),
    "Textiles":                    (18.0, 1.5, 10.0),
    "Not listed":                  (20.0, 2.5, 12.0),
}


IND_SECTOR = {k: v[3] for k, v in BENCH_FULL.items()}
SECTOR_ORDER = list(SECTOR_AVG)
SOURCE_LABEL = {"d": "NYZTrade dashboard", "v": "Valuation Desk",
                "b": "both tables agree on the P/E"}
FALLBACK = "General / not listed"


def industries_in(sector):
    return sorted(k for k, v in BENCH_FULL.items() if v[3] == sector)


# ---------------------------------------------------------------------------
# Mapping a stock-database category onto one of the 52
#
# The stock database labels companies with Yahoo-style industry names, which
# are far more numerous than the 52 benchmarked rows here and often differ only
# in wording ("Specialty Chemicals" against "Chemicals — Specialty"). Rather
# than let a near-miss fall silently to the catch-all, resolve() reports how it
# matched, so the screen can say whether the multiple is this industry's own or
# a stand-in.
# ---------------------------------------------------------------------------
ALIASES = {
    "air delivery freight services": "Air Delivery & Freight",
    "auto manufacturers major": "Auto Manufacturers - Major",
    "specialty chemicals": "Chemicals — Specialty",
    "chemicals major diversified": "Chemicals - Major Diversified",
    "steel": "Steel & Iron",
    "steel iron": "Steel & Iron",
    "aluminum": "Metals — Non-ferrous",
    "copper": "Metals — Non-ferrous",
    "industrial metals minerals": "Metals — Non-ferrous",
    "utilities regulated electric": "Electric Utilities",
    "utilities regulated gas": "Gas Utilities",
    "utilities independent power producers": "Power Generation",
    "solar": "Renewable Energy",
    "oil gas refining marketing": "Oil & Gas Refining & Marketing",
    "oil gas integrated": "Oil & Gas",
    "oil gas exploration production": "Oil & Gas Operations",
    "banks regional": "Banks — Private",
    "banks diversified": "Money Center Banks",
    "capital markets": "Financial Services",
    "asset management": "Financial Services",
    "insurance life": "Insurance - Life",
    "insurance property casualty": "Insurance - Property & Casualty",
    "software application": "Information Technology Services",
    "software infrastructure": "Information Technology Services",
    "information technology services": "Information Technology Services",
    "telecom services": "Telecom",
    "communication equipment": "Wireless Communications",
    "drug manufacturers specialty generic": "Drug Manufacturers - Other",
    "biotechnology": "Drug Manufacturers - Other",
    "healthcare plans": "Medical Services",
    "medical care facilities": "Medical Services",
    "diagnostics research": "Medical Services",
    "packaged foods": "FMCG / Packaged Foods",
    "food distribution": "Food - Major Diversified",
    "beverages non alcoholic": "Beverages",
    "beverages wineries distilleries": "Beverages",
    "household personal products": "FMCG / Packaged Foods",
    "apparel retail": "Retail - Apparel & Accessories",
    "apparel manufacturing": "Textiles",
    "textile manufacturing": "Textiles",
    "luxury goods": "Jewelry Stores",
    "furnishings fixtures appliances": "Consumer Durables",
    "electronic components": "Diversified Electronics",
    "aerospace defense major diversified": "Diversified Machinery",
    "aerospace defense": "Diversified Machinery",
    "farm heavy construction machinery": "Diversified Machinery",
    "specialty industrial machinery": "Diversified Machinery",
    "engineering construction": "Construction & Infra",
    "building materials": "Cement & Aggregates",
    "real estate development": "Real Estate Development",
    "lodging": "Hotels & Leisure",
    "resorts casinos": "Hotels & Leisure",
    "restaurants": "Hotels & Leisure",
    "auto parts": "Auto Parts",
}

_STOP = {"major", "other", "diversified", "services", "service", "and", "the",
         "general", "industrial", "industries", "products", "goods", "inc",
         "ltd", "limited", "regulated", "specialty"}


def _tokens(name):
    out = []
    word = ""
    for ch in (name or "").lower():
        if ch.isalnum():
            word += ch
        else:
            if word:
                out.append(word)
            word = ""
    if word:
        out.append(word)
    return out


def _key(name):
    return " ".join(t for t in _tokens(name) if t not in _STOP)


_ALIAS_BY_KEY = {_key(k): v for k, v in ALIASES.items()}
_BENCH_BY_KEY = {_key(k): k for k in BENCH_FULL}


def resolve(category):
    """
    Map a stock-database category onto one of the 52.

    Returns (industry, how) where how is one of:
      "exact"   the name is one of the 52
      "alias"   a known wording of one of the 52
      "close"   matched on shared words, so it is a stand-in, not a match
      "default" nothing matched; the catch-all row
    """
    if not category:
        return FALLBACK, "default"
    if category in BENCH_FULL:
        return category, "exact"

    k = _key(category)
    if k in _BENCH_BY_KEY:
        return _BENCH_BY_KEY[k], "exact"
    if k in _ALIAS_BY_KEY:
        return _ALIAS_BY_KEY[k], "alias"

    want = set(k.split())
    if not want:
        return FALLBACK, "default"
    best, best_score = None, 0.0
    for name in BENCH_FULL:
        if name == FALLBACK:
            continue
        have = set(_key(name).split())
        if not have:
            continue
        shared = want & have
        if not shared:
            continue
        # Favour sharing most of BOTH names, so "Retail" does not swallow
        # "Retail - Apparel & Accessories" and vice versa.
        score = len(shared) / len(want | have)
        if score > best_score:
            best, best_score = name, score
    if best and best_score >= 0.5:
        return best, "close"
    return FALLBACK, "default"


# Cap-size multipliers, as the Valuation Desk applies them. A smaller company
# in the same industry carries a lower multiple, so the benchmark is scaled
# rather than used flat.
CAP_MULT = {"Large": (1.0, 1.0, 1.0),
            "Mid":   (1.15, 1.10, 1.10),
            "Small": (1.25, 1.20, 1.15)}


def benchmark(industry, cap="Large"):
    """The P/E, P/B and EV/EBITDA to start from, scaled for company size."""
    row = BENCH_FULL.get(industry) or BENCH_FULL[FALLBACK]
    m = CAP_MULT.get(cap, CAP_MULT["Large"])
    return {"pe": round(row[0] * m[0], 1),
            "pb": round(row[1] * m[1], 2),
            "ev_ebitda": round(row[2] * m[2], 1),
            "sector": row[3],
            "source": row[4]}


def sector_pe(industry, cap="Large"):
    """The sector's average P/E, for showing an industry multiple in context."""
    sec = IND_SECTOR.get(industry)
    if not sec:
        return None
    m = CAP_MULT.get(cap, CAP_MULT["Large"])
    return round(SECTOR_AVG[sec][0] * m[0], 1)


# Where the picker starts before anyone chooses. Alphabetical order would put
# Banks — PSU first, whose 9x P/E and 1.1x P/B are about as far from a neutral
# starting point as this table goes. This matches the Valuation Desk's default,
# so the two products open on the same industry.
DEFAULT_INDUSTRY = "Information Technology"
DEFAULT_SECTOR = IND_SECTOR[DEFAULT_INDUSTRY]


# ============================================================================
# VIDEO TUTORIALS
# ----------------------------------------------------------------------------
# Up to three chapters, played from VEED, the same arrangement as the HedGEX
# course. Nothing is uploaded to or stored by this app, so there is no file
# size limit, no storage cost, and no video traffic through Streamlit.
#
# TO ADD A CHAPTER: open the video on VEED, Share -> Embed, and paste what it
# gives you into "embed" below. The plain link works and so does the whole
# <iframe> block; only the video id is read out of it. That matters, because
# the iframe VEED hands you is full of double quotes, and pasting it into a
# double-quoted Python string breaks the file. This is the trap the HedGEX
# config had to warn about in a comment; here it simply cannot happen.
#
# Leave "embed" empty and the chapter is skipped rather than shown blank, so
# chapters can go up one at a time.
#
# These live in the file rather than in an admin screen on purpose: Streamlit
# Cloud gives an app no disk that survives a restart, so anything saved from
# inside the app would disappear the next time it went to sleep.
# ============================================================================
NYZ_VIDEOS = [
    {
        "title":  "1 · Getting started",
        "desc":   "What the platform does, and how to move around it",
        "topics": [
            "The eight modes, and what each one is for",
            "Reading a screener result",
        ],
        "embed":  "",          # <- paste the VEED link here
        "height": 520,         # player height in pixels
    },
    {
        "title":  "2 · Screening",
        "desc":   "Finding candidates worth a closer look",
        "topics": [
            "Industry and earnings screens",
            "Breakouts on the hourly and 15-minute charts",
        ],
        "embed":  "",
        "height": 520,
    },
    {
        "title":  "3 · Valuation",
        "desc":   "Putting a number on a company, nine ways",
        "topics": [
            "Choosing a sector and industry, and what the multiples mean",
            "Reading the spread between the methods",
        ],
        "embed":  "",
        "height": 520,
    },
]

# VEED gives out links in several shapes, and people paste the whole iframe as
# often as the bare link. Read the id out of whatever arrives and build the
# player here rather than injecting the pasted HTML. That sidesteps the quoting
# trap above, and it lets the player be responsive, which VEED's own iframe --
# a fixed 744x504 -- is not: on a phone that fixed width runs off the screen.
_VEED_URL_ID = re.compile(
    r"veed\.io/(?:embed|view|watch|v)/([A-Za-z0-9_-]{6,64})")
_VEED_BARE_ID = re.compile(r"^[A-Za-z0-9_-]{6,64}$")


def _veed_id(raw):
    """The VEED video id, from a link, an <iframe> block, or a bare id."""
    raw = (raw or "").strip()
    if not raw:
        return None
    found = _VEED_URL_ID.search(raw)
    if found:
        return found.group(1)
    return raw if _VEED_BARE_ID.match(raw) else None


def render_video(video):
    """
    One player, sized to the column it lands in.

    The outer box is a fixed height because a Streamlit component cannot
    measure itself. Inside it the player keeps VEED's 744x504 shape and shrinks
    to fit a narrow screen, so it is never cut off on a phone.
    """
    vid = _veed_id(video.get("embed"))
    if not vid:
        st.warning("This chapter has no video link yet.")
        return
    height = int(video.get("height") or 520)

    # Deliberately not html.escape: a function in this file already binds the
    # name "html" locally, and importing the module alongside it is the kind of
    # thing that reads fine now and surprises someone later. The title only has
    # to survive being an HTML attribute.
    safe_title = (str(video.get("title") or "Tutorial")
                  .replace("&", "and").replace('"', "")
                  .replace("<", "").replace(">", ""))

    src = ("https://www.veed.io/embed/" + vid +
           "?watermark=0&color=&sharing=0&title=1")

    st.components.v1.html(
        '<div style="height:%dpx;display:flex;align-items:center;'
        'justify-content:center;">'
        '<div style="position:relative;height:100%%;aspect-ratio:744/504;'
        'max-width:100%%;border-radius:14px;overflow:hidden;background:#0f0f1a;'
        'box-shadow:0 18px 44px -28px rgba(0,0,0,.55);">'
        '<iframe src="%s" title="%s" '
        'style="position:absolute;inset:0;width:100%%;height:100%%;border:0;" '
        'allow="autoplay; fullscreen; picture-in-picture" '
        'allowfullscreen webkitallowfullscreen mozallowfullscreen></iframe>'
        '</div></div>' % (height, src, safe_title),
        height=height + 8, scrolling=False)


# ============================================================================
# COMPREHENSIVE INDIAN STOCKS DATABASE
# ============================================================================
# >>> NYZ MERGE 14/5: stop printing the header twice <<<
# Indian Stocks Database, generated from
# stocks_universe_categorized_enhanced.csv.
#
# These were two bare strings. A bare string in the body of a Streamlit
# script is an expression, and Streamlit's magic writes any top-level
# expression to the page, so both were printed on every screen in every
# mode. The second is a copy of the first, from a regeneration of the
# database. As comments they stay out of the page.
#
# The counts are written by hand rather than computed, so they drift from
# the dictionary as soon as it changes. Trust len(INDIAN_STOCKS).
#   Total Categories: 117
#   Total Stocks: 8984

INDIAN_STOCKS = {
    "Advertising Agencies": {
        "AMMLTD.BO": "Appu Marketing & Manufacturing",
        "GOVMC.BO": "GOOD VALUE MARKETING CO.LTD.",
        "NEERAJ.BO": "NEERAJ PAPER MARKETING LIMITED",
        "PRESSMN.BO": "PRESSMAN ADVERTISING LIMITED",
        "PRESSMN.NS": "Pressman Advertising Limited",
        "SPECMKT.BO": "SPECULAR MARKETING & FINANCING",
        "SURYAMARK.BO": "SURYA MARKETING LTD"
    },

    "Aerospace/Defense - Major Diversified": {
        "ABGSHIP.NS": "ABG Shipyard Limited",
        "BEL.NS": "Bharat Electronics Limited",
        "BHARATIDIL.NS": "Bharati Defence And Infrastructure Limited",
        "RDEL.NS": "Reliance Defence and Engineering Limited",
        "COCHINSHIP.BO": "COCHIN SHIPYARD LTD"
    },

    "Agricultural Chemicals": {
        "AGRITECH.NS": "Agri-Tech (India) Ltd",
        "AGRODUTCH-BE.NS": "AGRO DUTCH INDUSTRIES LTD",
        "AGRODUTCH.BO": "AGRO DUTCH INDUSTRIES LTD.",
        "ARIES.NS": "ARIES AGRO LIMITED",
        "ARIES.BO": "Aries Agro Limited",
        "ARIES.NS": "Aries Agro Limited",
        "ASHAI.BO": "Ashiana Agro Industries Ltd.",
        "ASIANFR.BO": "ASIAN FERTILIZERS LTD.",
        "BAMBINO.BO": "Bambino Agro Industries Ltd.",
        "BAYERCROP.NS": "Bayer CropScience Limited",
        "BELAGRO.BO": "Bell Agromachina Ltd.",
        "BHARATRAS.NS": "Bharat Rasayan Limited",
        "BHASKAGR.BO": "BHASKAR AGROCHEMICALS LTD.",
        "CHAMBLFERT.NS": "Chambal Fertilisers and Chemicals Limited",
        "COROMANDEL.NS": "Coromandel International Limited",
        "CRYPTAG.BO": "CRYPTOGEN AGRO INDUSTRIES LTD.",
        "DEEPAKFERT.NS": "DEEPAK FERTILIZERS AND PETROCHE",
        "DEEPAKFERT.NS": "Deepak Fertilisers And Petrochemicals Corporation Limited",
        "DHANUKA.NS": "Dhanuka Agritech Limited",
        "DHARNAG.BO": "DHARNENDRA AGRO FOOD INDUSTRIE",
        "EXCELCROP.NS": "Excel Crop Care Limited",
        "FACT.NS": "The Fertilisers And Chemicals Travancore Limited",
        "GNFC.NS": "Gujarat Narmada Valley Fertilizers & Chemicals Limited",
        "GOKULAGRO.BO": "Gokul Agro Resources Ltd",
        "GREENFIRE.NS": "Proseed India Limited",
        "GSFC.NS": "Gujarat State Fertilizers & Chemicals Limited",
        "HATSUN.NS": "HATSUN AGRO PRODUC INR1",
        "HATSUN.BO": "Hatsun Agro Product Limited",
        "HERUKAG.BO": "HERUK AGRO FOODS LTD.",
        "IFBAGRO.BO": "IFB AGRO INDUSTRIES LTD.",
        "INSECTICID.NS": "Insecticides (India) Limited",
        "JAYAGROGN.NS": "JAYANT AGRO ORGANICS LIMITED",
        "JAYAGROGN.BO": "JAYANT AGRO-ORGANICS LTD.",
        "JVLAGRO.BO": "JVL Agro Industries Ltd",
        "KGNAGRO.BO": "KGN AGRO INTERNATIONALS LTD.",
        "MADRASFERT.NS": "MADRAS FERTILIZERS INR10(DEMAT)",
        "MADRASFERT.BO": "Madras Fertilizer Limited",
        "MADRASFERT.NS": "Madras Fertilizers Limited",
        "MANGCHEFER.NS": "Mangalore Chemicals & Fertilizers Limited",
        "MAYAGRP.BO": "MAYA AGRO PRODUCTS LTD.",
        "MEGH.NS": "Meghmani Organics Limited",
        "MONESHIA.BO": "MONESHI AGRO INDUSTRIES LTD.",
        "MONSANTO.NS": "Monsanto India Limited",
        "MPAGI.BO": "M. P. Agro Industries Ltd",
        "NAPL.BO": "Naturite Agro Products Limited",
        "NATHBIOGEN.NS": "Nath Bio-Genes (India) Limited",
        "NEAGI.BO": "Neelamalai Agro Industries Ltd.",
        "NEPCAGRO.BO": "NEPC AGRO FOODS LTD.",
        "NFL.BO": "National Fertilizers Ltd.",
        "NFL.NS": "National Fertilizers Limited",
        "NIJJER.BO": "NIJJER AGRO FOODS LTD.",
        "OCEAGRO.BO": "Ocean Agro (India) Limited",
        "OSWALAGRO.BO": "OSWAL AGRO MILLS LTD.",
        "PARKERAC.BO": "Parker Agrochem Exports Ltd.",
        "PICCADIL.BO": "Piccadily Agro Industries Limited",
        "PIIND.NS": "PI Industries Limited",
        "PIONAGR.BO": "Pioneer Agro Extracts Ltd",
        "PRIMAGR.BO": "Prima Agro Limited",
        "RAASHIF.BO": "RAASHI FERTILIZERS LTD.",
        "RAFL.BO": "Raghuvansh Agrofarms Limited",
        "RAJAGRO.BO": "Raj Agro Mills Ltd.",
        "RALLIS.NS": "Rallis India Limited",
        "RATNAMAGRO.BO": "RATNAMANI AGRO INDUSTRIES LTD",
        "RCF.NS": "Rashtriya Chemicals And Fertilizers Limited",
        "REIAGROLTD-BE.NS": "REI AGRO LTD INR1",
        "REIAGROLTD.NS": "REI AGRO LTD INR1",
        "REIAGROLTD.BO": "REI AGRO LTD.",
        "REIAGROLTD6.BO": "REIAGROLTD6.BO",
        "RKB.BO": "RKB AGRO INDUSTRIES LIMITED",
        "SANJAG.BO": "SANJIVANI AGRO INDUSTRIES LTD.",
        "SATGAGR.BO": "SATGURU AGRO INDUSTRIES LTD.",
        "SEASTAG.BO": "SOUTH EAST AGRO INDUSTRIES LTD",
        "SH-ANJY.BO": "SHRI ANJANEY AGRO FOODS LTD.",
        "SHARDACROP.NS": "Sharda Cropchem Limited",
        "SHIVAAGRO.BO": "SHIVA GLOBAL AGRO INDUSTRIES L",
        "SPIC.NS": "Southern Petrochemical Industries Corporation Limited",
        "SPTRSHI.BO": "Saptarishi Agro Industries Limited",
        "SUNILAGR.BO": "Sunil Agro Foods Ltd",
        "SYPAGFD.BO": "SYP AGRO FOODS LTD.",
        "TEEAI.BO": "Teesta Agro Industries Ltd.",
        "UMREAGR.BO": "CIAN AGRO IND & INFRA LTD",
        "UNQAGRO.BO": "UNIQUE AGRO PROCESSORS (INDIA)",
        "UPL.NS": "UPL Limited",
        "USHERAGRO.BO": "USHER AGRO LTD.",
        "VITANAGRO.BO": "VITAN AGRO INDUSTRIES LTD",
        "VRUNAGR.BO": "VARUNA AGROPROTEINS LTD.",
        "ZUARI.BO": "ZUARI AGRO CHEMICALS LTD.",
        "ZUARI.NS": "Zuari Agro Chemicals Limited",
        "ZUARIGLOB.NS": "Zuari Global Limited"
    },

    "Air Delivery & Freight Services": {
        "ALLCARGO.NS": "Allcargo Logistics Limited",
        "ARSHIYA.NS": "Arshiya Limited",
        "BLUEDART.NS": "Blue Dart Express Limited",
        "CONCOR.NS": "Container Corporation of India Limited",
        "GATI.NS": "Gati Limited",
        "GDL.NS": "Gateway Distriparks Limited",
        "NAVKARCORP.NS": "Navkar Corporation Limited",
        "PATINTLOG.NS": "Patel Integrated Logistics Limited",
        "SICAL.NS": "Sical Logistics Limited",
        "SNOWMAN.NS": "Snowman Logistics Limited",
        "TCI.NS": "Transport Corporation of India Limited"
    },

    "Air Services, Other": {
        "GLOBALVECT.NS": "Global Vectra Helicorp Limited",
        "GVKPIL.NS": "GVK Power & Infrastructure Limited"
    },

    "Aluminum": {
        "CENTEXT.NS": "Century Extrusions Limited",
        "HINDALCO.NS": "Hindalco Industries Limited",
        "MAANALU.NS": "Maan Aluminium Limited",
        "NATIONALUM.NS": "National Aluminium Company Limited"
    },

    "Apparel Stores": {
        "FLFL.NS": "Future Lifestyle Fashions Limited",
        "TRENT.NS": "Trent Limited"
    },

    "Asset Management": {
        "AADHAARVEN.BO": "AADHAAR VENTURES INDIA LTD.",
        "ABHIINFRA.BO": "Abhishek Infraventures Limited",
        "ACHAL.BO": "ACHAL INVESTMENTS LTD",
        "AEONIA.BO": "AEONIAN INVESTMENTS CO.LTD.",
        "AQUAPIV.BO": "AQUA PUMPS INFRA VENTURES LTD",
        "ARMAN.BO": "ARMAN HOLDINGS LTD",
        "ARNOLD.BO": "ARNOLD HOLDINGS LTD",
        "ATNINTER.NS": "ATN International Ltd.",
        "AXONVL.BO": "Axon Ventures Limited",
        "BAJAJHLDNG.NS": "Bajaj Holdings & Investment Limited",
        "BERVINL.BO": "Bervin Investment & Leasing Ltd.",
        "BETKAPA.BO": "BETA-KAPPA INVESTMENTS LTD.",
        "BFINVEST.BO": "BF INVESTMENT LTD.",
        "BFINVEST.NS": "BF Investment Limited",
        "BINDALAGRO.NS": "Oswal Greentech Limited",
        "BLIL.BO": "Balmer Lawrie Investments Limited",
        "BVL.BO": "Blueblood Ventures Limited",
        "CENPORT.BO": "Arunjyoti Bio Ventures Limited",
        "CHAMAK.BO": "CHAMAK HOLDINGS LIMITED",
        "CHRTEDCA.BO": "Chartered Capital and Investment Limited",
        "CREST.NS": "Crest Ventures Limited",
        "DCHL.BO": "Deccan Chronicle Holdings Limited",
        "DHUNINV.BO": "DHUNSERI INVESTMENTS LTD.",
        "DOLAT.BO": "Dolat Investments Limited",
        "DSINVEST.BO": "Dalal Street Investments Limited",
        "ELCIDIN.BO": "ELCID INVESTMENTS LTD.",
        "ESSRINV.BO": "ESSAR INVESTMENTS LTD.",
        "GANHOLD.BO": "GANESH HOLDINGS LTD.",
        "GEECEE.NS": "GEECEE VENTURES LIMITED",
        "GEECEE.BO": "GeeCee Ventures Ltd",
        "HBSTOCK.BO": "HB Stockholdings Limited",
        "HEALINV.BO": "HEALTHY INVESTMENTS LTD.",
        "HINDUJAVEN.BO": "HINDUJA VENTURES LTD.",
        "IBVENTURES.BO": "INDIABULLS VENTURES LTD.",
        "IBWSL.NS": "SORIL Holdings and Ventures Limited",
        "IIFL.NS": "IIFL HOLDINGS LTD INR2",
        "IIFL.BO": "IIFL HOLDINGS LIMITED",
        "INDBANK.NS": "Indbank Merchant Banking Services Limited",
        "INDIACO.BO": "Indiaco Ventures Ltd",
        "INOVSYNTH.BO": "INNOVASSYNTH INVESTMENTS LTD.",
        "INTELLCAP.BO": "Intellivate Capital Ventures Ltd",
        "INVPRECQ.BO": "Investment & Precision Castings Ltd",
        "IVC.BO": "IL&FS INVESTMENT MANAGERS LTD.",
        "IVC.NS": "IL&FS Investment Managers Limited",
        "JACKSON.BO": "JACKSON INVESTMENTS LTD",
        "JAYMAHESH.BO": "JAY MAHESH INFRAVENTURES LTD.",
        "JMDTELEFILM.BO": "JMD Ventures Limited",
        "JPOLYINVST.NS": "Jindal Poly Investment and Finance Company Limited",
        "JSWHL.BO": "JSW Holdings Limited",
        "JSWHL.NS": "JSW Holdings Limited",
        "JYOTHI.BO": "JYOTHI INFRAVENTURES LTD.",
        "KAMAHOLD.BO": "KAMA HOLDINGS LIMITED",
        "KARTKIN.BO": "KARTIK INVESTMENTS TRUST LTD.",
        "KBIL.NS": "Kirloskar Brothers Investments Ltd.",
        "KICL.BO": "KALYANI INVESTMENT COMPANY LTD",
        "KICL.NS": "Kalyani Investment Company Limited",
        "KINGSINFR.BO": "KINGS INFRA VENTURES LIMITED",
        "KIRLOSIND.NS": "Kirloskar Industries Limited",
        "KRISHNA.BO": "KRISHNA VENTURES LIMITED",
        "KSHITIJ.BO": "KSHITIZ INVESTMENT LTD.",
        "LANCORHOL.BO": "Lancor Holdings Ltd.",
        "LFIC.NS": "Lakshmi Finance & Industrial Corporation Limited",
        "MCDHOLDING.NS": "MCDOWELL HOLDINGS LIMITED",
        "MCDHOLDING.BO": "MCDOWELL HOLDINGS LTD.",
        "MCX.NS": "Multi Commodity Exchange of India Limited",
        "MERCANTILE.BO": "Mercantile Ventures Limited",
        "MICROSEC.NS": "Sastasundar Ventures Limited",
        "MORGAN.BO": "Morgan Ventures Limited",
        "MOTILALOFS.NS": "Motilal Oswal Financial Services Limited",
        "MULTIIN.BO": "Multiplus Holdings Ltd.",
        "NAHARCAP.NS": "Nahar Capital and Financial Services Limited",
        "NBVENTURES.BO": "NAVA BHARAT VENTURES LTD.",
        "NOUVEAU.BO": "Nouveau Global Ventures Ltd.",
        "NSIL.BO": "NALWA SONS INVESTMENTS LTD.",
        "NSIL.NS": "Nalwa Sons Investments Limited",
        "OSCAR.BO": "Oscar Investments Ltd.",
        "PARSHINV.BO": "Parsharti Investment Ltd",
        "PAWANSUT.BO": "PAWANSUT HOLDINGS LTD.",
        "PEOPLIN.BO": "PEOPLES INVESTMENTS LTD.",
        "PHL.BO": "Pneumatic Holdings Limited",
        "PILANIINVS.NS": "Pilani Investment and Industries Corporation Limited",
        "PNBGILTS.NS": "PNB Gilts Ltd.",
        "PNEUMATIC-BE.NS": "Pneumatic Holdings Ltd",
        "PNEUMATIC.NS": "Pneumatic Holdings Limited",
        "PREMCAPM.BO": "Premium Capital Market & Investment Ltd.",
        "PVP.BO": "PVP Ventures Ltd",
        "QUADRANT.BO": "QUADRANT TELEVENTURES LIMITED",
        "RANEHOLDIN.BO": "RANE HOLDINGS LTD.",
        "RAPIDIN.BO": "RAPID INVESTMENTS LTD.",
        "RELCAPITAL.NS": "Reliance Capital Limited",
        "RELIABVEN.BO": "Reliable Ventures India Ltd.",
        "RICHIRICH.BO": "RICHIRICH INVENTURES LIMITED",
        "ROSEI.BO": "ROSE INVESTMENTS LTD.",
        "SALSAIN.BO": "SHREE SALASAR INVESTMENT LTD.",
        "SEINV.BO": "S.E.INVESTMENTS LTD.",
        "SHARPINV.BO": "SHARP INVESTMENTS LTD",
        "SHKALYN.BO": "SHRI KALYAN HOLDINGS LTD.",
        "SHRENTI.BO": "SHREENATH INVESTMENTS CO.LTD.",
        "SHYMINV.BO": "SHYAMKAMAL INVESTMENTS LTD.",
        "SIDDHA.BO": "Siddha Ventures Ltd",
        "SIGRUN.BO": "SIGRUN HOLDINGS LIMITED",
        "SILINV.BO": "SIL INVESTMENTS LTD.",
        "SILINV.NS": "SIL Investments Ltd.",
        "SOFTRAKV.BO": "SOFTRAK VENTURE INVESTMENT LTD",
        "SOLITIN.BO": "SOLITAIRE INVESTMENTS CO.LTD.",
        "SPECTACLE-BE.NS": "SPEC VENTURES LTD INR1",
        "SPECTACLE.NS": "SPEC VENTURES LTD INR1",
        "SPECTACLE.BO": "Spectacle Ventures Limited",
        "SPECTACLE.NS": "Spectacle Ventures Limited",
        "STEL-BE.NS": "STEL HOLDINGS LTD INR10",
        "STEL.NS": "STEL HOLDINGS LIMITED",
        "STEL.BO": "STEL HOLDINGS LIMITED",
        "SURAJHLD.BO": "SURAJ HOLDINGS LTD.",
        "SVPGLOB.BO": "SVP GLOBAL VENTURES LTD.",
        "SW1.BO": "SW INVESTMENTS LTD",
        "TATAINVEST.BO": "Tata Investment Corporation Ltd.",
        "TIMESGTY.NS": "Times Guaranty Ltd.",
        "TRINETHRA.BO": "Trinethra Infra Ventures Ltd.",
        "TUBEINVEST.BO": "Tube Investments of India Limited",
        "TYPHOON.BO": "TYPHOON HOLDINGS LTD.",
        "UNIJOLL.BO": "UNIJOLLY INVESTMENTS CO.LTD.",
        "VAARAD.BO": "VAARAD VENTURES LTD",
        "VHL.BO": "VARDHMAN HOLDINGS LTD.",
        "VISHINV.BO": "VISHVAKIRTI INVESTMENT LTD.",
        "WILLAMAGOR.NS": "Williamson Magor & Co. Limited",
        "YAMNINV.BO": "YAMINI INVESTMENTS COMPANY LTD",
        "ZBHAVIIN.BO": "BHAVI INVESTMENTS LTD.",
        "ZCHANAIN.BO": "CHANAKYA INVESTMENTS LTD.",
        "ZDOLPINV.BO": "DOLPHIN INVESTMENTS LTD.",
        "ZGOLDINV.BO": "GOLD ROCK INVESTMENTS LTD.",
        "ZODIACVEN.BO": "ZODIAC VENTURES LIMITED",
        "ZPARICIN.BO": "Parichay Investments Limited",
        "ZSAMTULI.BO": "SAM-TUL INVESTMENTS LTD."
    },

    "Auto Manufacturers - Major": {
        "$AUTPA41.BO": "AUTO PAL IND",
        "$AUTPA42.BO": "AUTOPAL IND",
        "ACGL.BO": "Automobile Corp. of Goa Ltd.",
        "AMTEKAUTO.BO": "Amtek Auto Ltd.",
        "AMTEKAUTO4.BO": "AMTEKAUTO4.BO",
        "AMTEKBBPH.BO": "AMTEKAUTO*",
        "ASAL.NS": "AUTOMOTIVE STAMPINGS AND ASSEMB",
        "ASAL.BO": "Automotive Stampings & Assemblies Ltd.",
        "ASHOKLEY.NS": "Ashok Leyland Limited",
        "ATULAUTO.NS": "ATUL AUTO LTD INR5",
        "ATULAUTO.BO": "Atul Auto Limited",
        "ATULAUTO.NS": "Atul Auto Limited",
        "AUTOAXLES.BO": "Automotive Axles Ltd.",
        "AUTOIND.BO": "Autoline Industries Limited",
        "AUTOINT.BO": "AUTORIDERS INTERNATIONAL LTD.",
        "AUTOLITIND.NS": "AUTOLITE (INDIA) LIMITED",
        "AUTOLITIND.BO": "AUTOLITE (INDIA) LTD.",
        "AUTOPAL.BO": "Autopal Industries Limited",
        "AUTOPINS.BO": "AUTO PINS (INDIA) LTD.",
        "AUTOPRD.BO": "AUTOMOBILE PRODUCTS OF INDIA L",
        "BAJAJ-AUTO.NS": "BAJAJ AUTO LTD INR10",
        "BAJAJ-AUTO.BO": "BAJAJ AUTO LTD.",
        "BAJAJ-AUTO.NS": "Bajaj Auto Limited",
        "BGWTATO.BO": "Bhagwati Autocast Ltd.",
        "BOMBCYC.BO": "Bombay Cycle & Motor Agency Ltd.",
        "BRAKAUT.BO": "Brakes Auto (India) Limited",
        "CLUTCHAUTO-BE.NS": "CLUTCH AUTO LTD",
        "CLUTCHAUTO-BZ.NS": "CLUTCH AUTO LTD",
        "CLUTCHAUTO.NS": "CLUTCH AUTO INR10",
        "CLUTCHAUTO.BO": "CLUTCH AUTO LTD.",
        "CLUTCHAUTO.NS": "Clutch Auto Ltd.",
        "COMPEAU.BO": "Competent Automobiles Company Limited",
        "DAEWOO.BO": "DAEWOO MOTORS (INDIA) LTD.",
        "EICHERMOT.BO": "Eicher Motors Ltd.",
        "EICHERMOT.NS": "Eicher Motors Limited",
        "FORCEMOT.BO": "Force Motors Ltd.",
        "GGAUTO.BO": "G.G.AUTOMOTIVE GEARS LTD.",
        "GSAUTO.BO": "GS Auto International Limited",
        "GUJAUTO.BO": "Gujarat Automotive Gears Ltd.",
        "HEROMOTOCO.NS": "Hero MotoCorp Limited",
        "HIMATAUT.BO": "HIMATSINGKA AUTO ENTERPRISES L",
        "HINDMOTORS.NS": "HINDUSTAN MOTORS INR5",
        "HINDMOTORS.BO": "HINDUSTAN MOTORS LTD.",
        "HINDMOTORS.NS": "Hindustan Motors Limited",
        "HIRAUTO.BO": "HIRA AUTOMOBILES LTD.",
        "HONAUT.BO": "HONEYWELL AUTOMATION INDIA LTD",
        "IGARASHI.BO": "IGARASHI MOTORS INDIA LTD.",
        "JAMNAAUTO.NS": "JAMNA AUTO INDUSTRIES LIMITED",
        "JAMNAAUTO.BO": "JAMNA AUTO INDUSTRIES LTD.",
        "JBMA.NS": "JBM AUTO LTD INR5",
        "JBMA.BO": "JBM Auto Limited",
        "JMA.NS": "JULLUNDUR MOTOR AG INR10",
        "JMTAUTOLTD.NS": "JMT AUTO LIMITED",
        "JMTAUTOLTD.BO": "JMT AUTO LTD.",
        "KILBURN.BO": "Kilburn Office Automation Ltd.",
        "LML.NS": "LML Limited",
        "LXMIATO.BO": "Lakshmi Automatic Loom Works Limited",
        "M&M.NS": "Mahindra & Mahindra Limited",
        "MAHINDCIE.NS": "MAHINDRA CIE AUTO INR10",
        "MAHINDCIE.BO": "MAHINDRA CIE AUTOMOTIVE LIMITE",
        "MAJESAUT.BO": "Majestic Auto Ltd.",
        "MARUTI.NS": "Maruti Suzuki India Limited",
        "MOTOGENFIN.NS": "MOTOR & GEN FINANC INR10",
        "MUNJALAU.BO": "Munjal Auto Industries Limited",
        "NATAUTO.BO": "NATAUTO.BO",
        "OMAXAUTO.BO": "OMAX AUTOS LTD.",
        "PAEL.NS": "PREMIER AUTO ELECT INR10",
        "PANAUTO.BO": "PAN AUTO LTD.",
        "PPAP.BO": "PPAP Automotive Limited",
        "RICOAUTO.BO": "Rico Auto Industries Limited",
        "SAPL.BO": "Sar Auto Products Limited",
        "SETCO.BO": "Setco Automotive Limited",
        "SHARDA.BO": "SHARDA MOTOR INDUSTRIES LTD",
        "SHARDAMOTR.NS": "SHARDA MOTOR INDUS INR10",
        "SHARDAMOTR.NS": "SHARDA MOTOR INDUS INR10",
        "SMLISUZU.NS": "SML Isuzu Limited",
        "SREEJAYA.BO": "Sree Jayalakshmi Autospin Ltd",
        "SWARAJAUTO.BO": "SWARAJ AUTOMOTIVES LIMITED",
        "TALBROAUTO.NS": "TALBROS AUTO INR10",
        "TATAMOTORS.BO": "Tata Motors Limited",
        "TATAMOTORS.NS": "Tata Motors Limited",
        "TATAMOTORS6.BO": "TATAMOTORS6.BO",
        "TATAMTRDVR.BO": "TATA MOTORS LTD - DVR",
        "TATAMTRDVR.NS": "Tata Motors Limited",
        "TVSMOTOR.BO": "TVS Motor Company Limited",
        "TVSMOTOR.NS": "TVS Motor Company Limited",
        "UNIAUTO.BO": "Universal Autofoundry Limited",
        "UNIOFFICE.BO": "Universal Office Automation Ltd.",
        "VAL.BO": "Vaksons Automobiles Limited",
        "VYVRAUT.BO": "Vybra Automet Ltd.",
        "ZHIMATMO.BO": "HIMATSINGKA MOTOR WORKS LTD."
    },

    "Auto Parts": {
        "AMTEKAUTO.NS": "Amtek Auto Limited",
        "ANGIND.NS": "ANG Industries Limited",
        "APLOTYRBBPH.BO": "APOLLOTYRE*",
        "APOLLOTYRE.NS": "APOLLO TYRES INR1.00",
        "APOLLOTYRE.BO": "Apollo Tyres Ltd.",
        "ASAHIINDIA.NS": "Asahi India Glass Limited",
        "ASAL.NS": "Automotive Stampings and Assemblies Limited",
        "AUTOAXLES.NS": "Automotive Axles Limited",
        "AUTOIND.NS": "Autoline Industries Limited",
        "AUTOLITIND.NS": "Autolite (India) Limited",
        "BANCOINDIA.NS": "Banco Products (India) Limited",
        "BHARATFORG.NS": "Bharat Forge Limited",
        "BHARATGEAR.NS": "Bharat Gears Limited",
        "BOSCHLTD.NS": "Bosch Limited",
        "CASTEXTECH.NS": "Castex Technologies Limited",
        "DEWNTYR-B.BO": "DEWAN TYRES LTD.",
        "DYNAMATECH.NS": "Dynamatic Technologies Limited",
        "EXIDEIND.NS": "Exide Industries Limited",
        "FALCONTQ.BO": "Falcon Tyres Ltd.",
        "FIEMIND.NS": "Fiem Industries Limited",
        "FMGOETZE.NS": "Federal-Mogul Goetze (India) Limited",
        "GABRIEL.NS": "Gabriel India Limited",
        "HARITASEAT.NS": "Harita Seating Systems Limited",
        "HINDCOMPOS.NS": "Hindustan Composites Limited",
        "HINDUJAFO.NS": "Hinduja Foundries Limited",
        "HITECHGEAR.NS": "The Hi-Tech Gears Limited",
        "IGARASHI.NS": "Igarashi Motors India Limited",
        "IMPAL.BO": "India Motor Parts and Accessories Limited",
        "IMPAL.NS": "India Motor Parts and Accessories Limited",
        "INDNIPPON.NS": "India Nippon Electricals Limited",
        "JAMNAAUTO.NS": "Jamna Auto Industries Limited",
        "JAYBARMARU.NS": "Jay Bharat Maruti Limited",
        "JBMA.NS": "JBM Auto Limited",
        "JKTYRE.BO": "JK TYRE & INDUSTRIES LTD.",
        "JKTYRE.NS": "JK Tyre & Industries Limited",
        "JMA.NS": "Jullundur Motor Agency (Delhi) Limited",
        "JMTAUTOLTD.NS": "JMT Auto Limited",
        "KALYANIFRG.NS": "Kalyani Forge Limited",
        "KONTY.BO": "KONKAN TYRES LTD.",
        "LGBBROSLTD.NS": "L.G. Balakrishnan & Bros Limited",
        "LUMAXAUTO.NS": "Lumax Automotive Systems Limited",
        "LUMAXIND.NS": "Lumax Industries Limited",
        "LUMAXTECH.NS": "Lumax Auto Technologies Limited",
        "MAHSCOOTER.NS": "Maharashtra Scooters Limited",
        "MENONBE.NS": "Menon Bearings Limited",
        "MINDACORP.NS": "Minda Corporation Limited",
        "MOTHERSUMI.NS": "Motherson Sumi Systems Limited",
        "MUNJALAU.NS": "Munjal Auto Industries Limited",
        "MUNJALSHOW.NS": "Munjal Showa Limited",
        "NRBBEARING.NS": "NRB Bearings Limited",
        "OMAXAUTO.NS": "Omax Autos Limited",
        "PORWAL.BO": "Porwal Auto Components Ltd",
        "PPAP.NS": "PPAP Automotive Limited",
        "PRECAM.NS": "Precision Camshafts Limited",
        "RANEENGINE.NS": "Rane Engine Valve Limited",
        "RANEHOLDIN.NS": "Rane Holdings Limited",
        "RBL.NS": "Rane Brake Lining Limited",
        "REMSONSIND.NS": "Remsons Industries Limited",
        "RICOAUTO.NS": "Rico Auto Industries Limited",
        "RML.NS": "Rane (Madras) Limited",
        "SHIVAMAUTO.NS": "Shivam Autotech Limited",
        "SIBARAUT.BO": "Sibar Auto Parts Ltd",
        "SONASTEER.NS": "Sona Koyo Steering Systems Limited",
        "SSWL.NS": "Steel Strips Wheels Limited",
        "SUBROS.NS": "Subros",
        "SUNCLAYLTD.NS": "Sundaram-Clayton Limited",
        "SUNDRMBRAK.NS": "Sundaram Brake Linings Limited",
        "SUNDRMFAST.NS": "Sundram Fasteners Limited",
        "SUPRAJIT.NS": "Suprajit Engineering Limited",
        "SWARAJENG.NS": "Swaraj Engines Limited",
        "TALBROAUTO.BO": "TALBROS AUTOMOTIVE COMPONENTS",
        "TALBROAUTO.NS": "Talbros Automotive Components Limited",
        "TTIL.BO": "Tirupati Tyres Ltd.",
        "TUBEINVEST.NS": "TI Financial Holdings Limited",
        "UCALFUEL.NS": "Ucal Fuel Systems Limited",
        "WABCOINDIA.NS": "Wabco India Limited",
        "WHEELS.NS": "Wheels India Limited"
    },

    "Beverages - Alcoholic": {
        "ASALCBR.BO": "Associated Alcohols & Breweries Limited",
        "MANPASAND.NS": "MANPASAND BEVERAGE INR10",
        "MANPASAND.BO": "Manpasand Beverages Limited",
        "ORIBEVER.BO": "Orient Beverages Ltd.",
        "TATAGLOBAL.BO": "TATA GLOBAL BEVERAGES LIMITED"
    },

    "Beverages - Brewers": {
        "EDL.NS": "Empee Distilleries Limited",
        "SDBL.NS": "Som Distilleries & Breweries Limited",
        "UBHOLDINGS.NS": "United Breweries (Holdings) Limited",
        "UBL.NS": "United Breweries Limited"
    },

    "Beverages - Soft Drinks": {
        "MANPASAND.NS": "Manpasand Beverages Limited",
        "UNITEDTEA.NS": "The United Nilgiri Tea Estates Company Limited"
    },

    "Beverages - Wineries & Distillers": {
        "GLOBUSSPR.NS": "Globus Spirits Limited",
        "GMBREW.NS": "G.M.Breweries Limited",
        "IFBAGRO.NS": "IFB Agro Industries Limited",
        "PIONDIST.NS": "Pioneer Distilleries Limited",
        "RKDL.NS": "Ravi Kumar Distilleries Limited",
        "TI.NS": "Tilaknagar Industries Ltd."
    },

    "Biotechnology": {
        "BONANZAB.BO": "BONANZA BIOTECH LTD.",
        "BRAWN.BO": "Brawn Biotech Limited",
        "CELESTIAL.NS": "Celestial Biolabs Limited",
        "CLASSICB.BO": "CLASSIC BIOTECH & EXPORTS LTD.",
        "DISHMAN.NS": "Dishman Pharmaceuticals and Chemicals Limited",
        "DOCTORBI.BO": "DOCTORS BIOTECH INDIA LTD.",
        "DSQBIO.BO": "DSQ BIOTECH LTD.",
        "EMMESSA.BO": "Emmessar Biotech & Nutrition Limited",
        "GENOMICS.BO": "GENOMICS BIOTECH LTD.",
        "GUFICBIO.BO": "Gufic Biosciences Ltd.",
        "GVBL.BO": "GENOMIC VALLEY BIOTECH LIMITED",
        "HESTERBIO.NS": "HESTER BIOSCIENCES INR10",
        "HESTERBIO.BO": "Hester Biosciences Ltd",
        "HPCBL.BO": "HPC BIOSCIENCES LTD.",
        "INDBF.BO": "INDO BIOTECH FOODS LTD.",
        "INDOFREB.BO": "INDO-FRENCH BIOTECH ENTERPRISE",
        "INDRANIB.BO": "Indrayani Biotech Limited",
        "IVEE.BO": "Vivanza Biosciences Limited",
        "KOLARBIO.BO": "KOLAR BIOTECH LTD.",
        "KOPDRUGS-BZ.NS": "KDL BIOTECH LIMITED",
        "KOPDRUGS.BO": "KDL BIOTECH LTD.",
        "LYKALABS.NS": "Lyka Labs Limited",
        "MAVENSBIO.BO": "Mavens Biotech Limited",
        "MEDICAMEQ.BO": "Medicamen Biotech Ltd.",
        "PANACEABIO.NS": "Panacea Biotec Limited",
        "SAAMYABIO.BO": "Saamya Biotech (India) Limited",
        "SEQUENT.NS": "Sequent Scientific Limited",
        "SHKRISHNAB.BO": "SHREEKRISHNA BIOTECH LTD.",
        "SHREEGANES.BO": "Shree Ganesh Biotech (India) L",
        "STERLINBIO.NS": "STERLING BIOTECH INR1",
        "STERLINBIO.BO": "Sterling Biotech Limited",
        "STERLINBIO.NS": "Sterling Biotech Limited",
        "TITANBIO.BO": "Titan Biotech Limited",
        "VALPLUS.BO": "VALPLUS BIOTECH LTD.",
        "VIVANZA.BO": "Vivanza Biosciences Limited"
    },

    "Broadcasting & Cable TV": {
        "3RDROCK-IT.NS": "3rd Rock Multimedia Ltd",
        "3RDROCK.NS": "3rd Rock Multimedia Limited",
        "BAGFILMS.BO": "B.A.G.FILMS & MEDIA LTD.",
        "BGLOBAL.NS": "BHARATIYA GLOBAL INFOMEDIA LIMI",
        "BGLOBAL.BO": "BHARATIYA GLOBAL INFOMEDIA LTD",
        "CATVISION.BO": "CATVISION LIMITED",
        "CYBERMEDIA.NS": "CYBER MEDIA (INDIA INR10",
        "CYBERMEDIA.BO": "Cyber Media (India) Ltd.",
        "CYBERSC.BO": "Cyberscape Multimedia Ltd.",
        "DISHTV.BO": "Dish TV India Limited",
        "DISHTV6.BO": "DISHTV6.BO",
        "DIVINE.BO": "DIVINE MULTIMEDIA (INDIA) LTD.",
        "EROSMEDIA.BO": "EROS INTERNATIONAL MEDIA LTD.",
        "ESHAMEDIA.BO": "ESHA MEDIA RESEARCH LIMITED",
        "FILME.BO": "Filmcity Media Ltd.",
        "GDRMEDIA.BO": "GDR MEDIA LTD.",
        "HMVL.NS": "HINDUSTAN MEDIA VENTURES LIMITE",
        "HMVL.BO": "Hindustan Media Ventures Limited",
        "HTMEDIA.BO": "HT Media Limited",
        "HTMEDIA6.BO": "HTMEDIA6.BO",
        "HTMEDIBBPH.BO": "HTMEDIA*",
        "INFOMEDIA.NS": "INFOMEDIA PRESS LI INR10",
        "INFOMEDIA.BO": "Infomedia Press Limited",
        "IRISMEDIA.BO": "IRIS MEDIAWORKS LTD.",
        "JUPITERIN.BO": "JUPITER INFOMEDIA LTD.",
        "KHYATI.BO": "Khyati Multimedia Entertainment Ltd.",
        "KIRLMU.BO": "KIRLOSKAR MULTIMEDIA LTD.",
        "LUHARUKA.BO": "Luharuka Media & Infra Limited",
        "MEDIAONE.BO": "Mediaone Global Entertainment Ltd.",
        "MMNL.NS": "MIG MEDIA NEURONS INR10",
        "MMNL-IT.NS": "MIG Media Neurons Limited",
        "MMNL.NS": "Mig Media Neurons Limited",
        "MMWL.BO": "MEDIA MATRIX WORLDWIDE LTD.",
        "NDTV.BO": "New Delhi Television Limited",
        "NETWORK18.BO": "Network18 Media & Investments Limited",
        "NEXTGENT.BO": "NEXTGEN ANIMATION MEDIAA LTD.",
        "NEXTMEDIA.NS": "NEXT MEDIAWORKS LT INR10",
        "NEXTMEDIA.BO": "NEXT MEDIAWORKS LTD.",
        "OASISME.BO": "OASIS MEDIA MATRIX LTD.",
        "ORBIT.BO": "ORBIT MULTIMEDIA LTD.",
        "OYEEEE.BO": "Oyeeee Media Limited",
        "PENTA6.BO": "PENTAMEDIA GRAPHICS LTD",
        "PENTAGRAPH.BO": "Pentamedia Graphics Ltd.",
        "PICTUREHS.BO": "PICTUREHOUSE MEDIA LTD.",
        "RADAAN-BE.NS": "RADAAN MEDIAWORKS (I) LTD",
        "RADAAN.BO": "RADAAN MEDIAWORKS (I) LTD.",
        "RAJTV.BO": "Raj Television Network Ltd.",
        "RAP.BO": "Rap Media Ltd.",
        "SAHARA.BO": "Sahara One Media and Entertainment Limited",
        "SAMBHAAV.NS": "SAMBHAAV MEDIA LTD INR1",
        "SAMBHAAV.BO": "SAMBHAAV MEDIA LTD.",
        "SANGUI.BO": "Sanguine Media Ltd.",
        "SANRAA.BO": "SANRAA MEDIA LTD.",
        "SEATV.BO": "SEA TV NETWORK LTD.",
        "SHREYASI.BO": "Shreyas Intermediates Limited",
        "SIBARMED.BO": "SIBAR MEDIA & ENTERTAINMENT LT",
        "SOWBHAGYA.BO": "Sowbhagya Media Limited",
        "SUNTV.BO": "Sun TV Network Ltd",
        "SUNTV6.BO": "SUNTV6.BO",
        "TOPMEDIA.BO": "TOP MEDIA ENTERTAINMENT LTD.",
        "TOPTELE.BO": "TOP TELEMEDIA LTD.",
        "TV18BRDCST.BO": "TV18 BROADCAST LTD.",
        "TVSELECT.NS": "TVS ELECTRONICS LIMITED",
        "TVSELECT.BO": "TVS ELECTRONICS LTD.",
        "TVSSRICHAK.BO": "TVS Srichakra",
        "TVTODAY.NS": "TV TODAY NETWORK LIMITED",
        "TVTODAY.BO": "TV TODAY NETWORK LTD.",
        "UNIMEDIA.BO": "UNIVERSAL MEDIA NETWORK LTD.",
        "UNISTRMU.BO": "Unistar Multimedia Limited",
        "WARNER.BO": "Warner Multimedia Ltd.",
        "ZEEMEDIA.BO": "ZEE MEDIA CORPORATION LIMITED",
        "ZEEMEDIA6.BO": "ZEEMEDIA6.BO"
    },

    "Broadcasting - Radio": {
        "ENIL.NS": "Entertainment Network (India) Limited"
    },

    "Broadcasting - TV": {
        "DEN.NS": "DEN Networks Limited",
        "JAINSTUDIO.NS": "Jain Studios Limited",
        "NDTV.NS": "New Delhi Television Limited",
        "NETWORK18.NS": "Network18 Media & Investments Limited",
        "RAJTV.NS": "Raj Television Network Limited",
        "SABTN.NS": "Sri Adhikari Brothers Television Network Limited",
        "SUNTV.NS": "Sun TV Network Limited",
        "TV18BRDCST.NS": "TV18 Broadcast Limited",
        "TVTODAY.NS": "T.V. Today Network Limited",
        "ZEEL.NS": "Zee Entertainment Enterprises Limited",
        "ZEEMEDIA.NS": "Zee Media Corporation Limited"
    },

    "Building Materials & Fixtures": {
        "ASAHIINDIA.NS": "ASAHI INDIA GLASS INR1",
        "ASAHIINDIA.BO": "ASAHI INDIA GLASS LTD.",
        "ASSOCER.BO": "ASSOCIATED CERAMICS LTD.",
        "BOROSIL.BO": "Borosil Glass Works Limited",
        "CANAGLS.BO": "CANA GLASS LTD.",
        "DECOLIGHT-BE.NS": "DECOLIGHT CERAMICS INR10",
        "DECOLIGHT.BO": "Decolight Ceramics Ltd.",
        "DECOLIGHT.NS": "Decolight Ceramics Ltd.",
        "DYNALMP.BO": "DYNA LAMPS & GLASS WORKS LTD.",
        "EUROCERA.BO": "Euro Ceramics Ltd.",
        "HALDYNGL.BO": "Haldyn Glass Ltd",
        "HARYANSHET.BO": "HARYANA SHEET GLASS LTD.",
        "HINDNATGLS.BO": "HINDUSTHAN NATIONAL GLASS & IN",
        "HOTLINGLAS.BO": "HOTLINE GLASS LTD.",
        "JAIMATAG.BO": "Jai Mata Glass Ltd.",
        "KAJARIACER.BO": "KAJARIA CERAMICS LTD.",
        "MURUDCERA.BO": "MURUDESHWAR CERAMICS LTD.",
        "PRACERA.BO": "PRAKASH CERAMICS LTD.",
        "REGENCERAM-BE.NS": "REGENCYCERAMICS-LTD",
        "REGENCERAM.NS": "REGENCY CERAMICS INR10",
        "REGENCERAM.BO": "REGENCY CERAMICS LTD.",
        "RESTILE.BO": "Restile Ceramics Ltd.",
        "SEZAL-BE.NS": "SEZAL GLASS INR10",
        "SEZAL.NS": "SEZAL GLASS INR10",
        "SEZAL.BO": "SEZAL GLASS LIMITED",
        "SOMANYCERA.NS": "SOMANY CERAMICS LD INR2",
        "SOMANYCERA.BO": "SOMANY CERAMICS LTD.",
        "SPACI.BO": "SPARTEK CERAMICS INDIA LTD.",
        "SUNEARTH.BO": "SUN EARTH CERAMICS LTD.",
        "TRIVENIGQ.BO": "Triveni Glass",
        "XCLGLASS.BO": "Excel Glasses Limited"
    },

    "Business Equipment": {
        "KOKUYOCMLN.NS": "Kokuyo Camlin Limited",
        "TODAYS.NS": "Todays Writing Instruments Limited"
    },

    "Business Services": {
        "ALANKIT.NS": "Alankit Limited",
        "ALLSEC.NS": "Allsec Technologies Limited",
        "BODHTREE.BO": "Bodhtree Consulting Limited",
        "CURATECH.NS": "CURA Technologies Limited",
        "DATAMATICS.NS": "Datamatics Global Services Limited",
        "ECLERX.NS": "eClerx Services Limited",
        "FSL.NS": "Firstsource Solutions Limited",
        "GKWLIMITED.NS": "GKW Limited",
        "GROMOTRADE.BO": "Gromo Trade & Consultancy Ltd.",
        "HEXATRADEX.NS": "Hexa Tradex Limited",
        "HUSYS.NS": "Husys Consulting Limited",
        "ISLCONSUL.BO": "ISL CONSULTING LTD.",
        "KTIL.NS": "Kesar Terminals & Infrastructure Limited",
        "NESCO.NS": "Nesco Limited",
        "POLARIS.BO": "Polaris Consulting & Services Limited",
        "RANCC.BO": "RANE COMPUTERS CONSULTANCY LTD",
        "REPRO.NS": "Repro India Limited",
        "TCS.BO": "Tata Consultancy Services Limited",
        "ZLEENCON.BO": "LEENA CONSULTANCY LTD."
    },

    "Business Software & Services": {
        "3IINFOTECH-BE.NS": "3I INFOTECH LTD.",
        "3IINFOTECH.NS": "3I INFOTECH LTD INR10",
        "3IINFOTECH.BO": "3I INFOTECH LTD.",
        "8KMILES.NS": "8K MILES SOFTWARE INR5 (DEMAT)",
        "8KMILES.BO": "8K MILES SOFTWARE SERVICES LTD",
        "AASHEE.BO": "AASHEE INFOTECH LTD.",
        "ACESOFT.BO": "Ace Software Exports Limited",
        "AGCNET.NS": "AGC Networks Limited",
        "AGSINFO.BO": "AGS INFOTECH LIMITED",
        "AURIONPRO.NS": "aurionPro Solutions Limited",
        "B2BSOFT.BO": "B2B Software Technologies Ltd.",
        "BARONINF.BO": "Baron Infotech Limited",
        "BLSINFOTE.BO": "BLS Infotech Ltd.",
        "BLUESTINFO.NS": "BLUE STAR INFOTECH LIMITED",
        "BLUESTINFO.BO": "Blue Star Infotech Ltd.",
        "BLUESTINFO.NS": "Blue Star Infotech Ltd.",
        "BOSTON.BO": "BOSTON EDUCATION AND SOFTWARE",
        "CALSOFT-BE.NS": "CALIFORNIA SOFTWARE CO LT",
        "CALSOFT.BO": "CALIFORNIA SOFTWARE CO.LTD.",
        "CAUVERSOFT.BO": "CAUVERY SOFTWARE ENGINEERING S",
        "CCSIN.BO": "CCS Infotech Ltd.",
        "CGVAK.BO": "CG-VAK Software and Exports Limited",
        "CHISO.BO": "CHICAGO SOFTWARE INDUSTRIES LT",
        "CLIOINFO.BO": "Clio Infotech Limited",
        "CMSINFO.BO": "CMS INFOTECH LTD.",
        "COMPUSOFT.NS": "COMPUCOM SOFTWARE LIMITED",
        "COMPUSOFT.BO": "COMPUCOM SOFTWARE LTD.",
        "CRANESSOFT.BO": "CRANES SOFTWARE INTERNATIONAL",
        "CRAZYINF.BO": "Crazy Infotech Ltd.",
        "CRYSS.BO": "CRYSTAL SOFTWARE SOLUTIONS LTD",
        "CYBERTECH.NS": "CYBERTECH SYSTEMS AND SOFTWARE",
        "CYBERTECH.BO": "CYBERTECH SYSTEMS AND SOFTWARE",
        "DATASOFT.BO": "Datasoft Application Software India Ltd.",
        "DSQSOFT.BO": "DSQ SOFTWARE LTD.",
        "ECOM.BO": "E.com Infotech India Ltd.",
        "ENCORE.BO": "Encore Software Ltd.",
        "ESTAR.BO": "E.STAR INFOTECH LTD.",
        "EUROSOFTAL.BO": "EUROPEAN SOFTWARE ALLIANCES LT",
        "FCSSOFT.NS": "FCS SOFTWARE SOLUT INR1",
        "FCSSOFT.BO": "FCS Software Solutions Limited",
        "FUNNY.BO": "Funny Software Limited",
        "GOPLEEIN.BO": "Goplee Infotech Ltd.",
        "GSS-BE.NS": "GSS INFOTECH LTD INR10",
        "GSS.BO": "GSS INFOTECH LTD.",
        "IBINFO.BO": "IB Infotech Enterprises Limited",
        "INDINFO.BO": "Indian Infotech & Software Ltd.",
        "INDOCITY.BO": "Indo-City Infotech Limited",
        "INFODRIVE.BO": "INFO-DRIVE SOFTWARE LTD.",
        "INSOE.BO": "Innovation Software Exports Ltd.",
        "IQINF.BO": "IQ INFOTECH LTD.",
        "KEDIN.BO": "KEDIA INFOTECH LTD.",
        "KELLTONTEC.NS": "Kellton Tech Solutions Limited",
        "LCCINFOTEC-BE.NS": "LCC INFOTECH INR2",
        "LCCINFOTEC.NS": "LCC INFOTECH INR2",
        "LCCINFOTEC.BO": "LCC INFOTECH LTD.",
        "LEENEE.BO": "Lee & Nee Softwares (Exports) Ltd.",
        "MAARSOFTW.BO": "MAARS SOFTWARE INTERNATIONAL L",
        "MELSTAR.NS": "Melstar Information Technologies Limited",
        "MONINFO.BO": "MONALISA INFOTECH LTD.",
        "NEXUSSOF.BO": "NEXUS SOFTWARE LTD.",
        "NUCLEUS.BO": "NUCLEUS SOFTWARE EXPORTS LTD.",
        "OFSS.NS": "Oracle Financial Services Software Limited",
        "OMNIAX.BO": "Omni Ax's Software Limited",
        "PARLESOFT.BO": "Parle Software Limited",
        "PERSISTENT.NS": "Persistent Systems Limited",
        "PFLINFOTC.BO": "PFL Infotech Ltd",
        "POLARIS.NS": "Polaris Consulting & Services Limited",
        "QPRO.BO": "QPRO INFOTECH LTD.",
        "RANSISOF.BO": "RANSI SOFTWARE (INDIA) LTD.",
        "RSSOFTWARE.BO": "R.S.SOFTWARE INDIA LTD.",
        "SANKHYAIN.BO": "Sankhya Infotech Ltd.",
        "SANVAN.BO": "SANVAN SOFTWARE LTD.",
        "SARITASO.BO": "SARITA SOFTWARE & INDUSTRIES L",
        "SCINTSOFT.BO": "SCINTILLA SOFTWARE TECHNOLOGY",
        "SHELLIN.BO": "SHELL INFOTECH LTD.",
        "SIBARSOF.BO": "SIBAR SOFTWARE SERVICES (INDIA",
        "SILICON.BO": "Silicon Valley Infotech Limited",
        "SOFTTECHGR.NS": "SOFTWARE TECH GP INR10",
        "SOFTTECHGR.BO": "SOFTWARE TECHNOLOGY GROUP INTE",
        "SONATSOFTW.NS": "SONATA SOFTWARE INR1",
        "SONATSOFTW.BO": "SONATA SOFTWARE LTD.",
        "SONATSOFTW.NS": "Sonata Software Limited",
        "SRGINFOTEC-BE.NS": "SRGINFOTECH (INDIA) LTD.",
        "SSLFINANCE.BO": "ARCHANA SOFTWARE LTD.",
        "SVAMSOF.BO": "Svam Software Ltd.",
        "SYSTELIN.BO": "SYSTEL INFOTECH LTD.",
        "TELESYS.BO": "TELESYS SOFTWARE LTD.",
        "TERASOFT.BO": "Tera Software Ltd.",
        "TRANSCON.BO": "TRANSCON RESEARCH & INFOTECH L",
        "UNISH.BO": "Unisys Softwares & Holdings Industries Limited",
        "VALUEMART.BO": "Valuemart Info Technologies Ltd.",
        "WASHISOF.BO": "WASHINGTON SOFTWARES LTD.",
        "WATSSOFT.BO": "WATSON SOFTWARE LTD.",
        "ZENITHINFO.BO": "ZENITH INFOTECH LTD.",
        "ZIGMASOF.BO": "ZIGMA SOFTWARE LTD."
    },

    "CATV Systems": {
        "DISHTV.NS": "Dish TV India Limited",
        "HATHWAY.NS": "Hathway Cable & Datacom Limited",
        "HINDUJAVEN.NS": "Hinduja Ventures Limited",
        "ORTEL.NS": "Ortel Communications Limited"
    },

    "Cement & Aggregates": {
        "AMBUJACEM.BO": "AMBUJA CEMENTS LTD.",
        "ANDHRACEMT.NS": "ANDHRA CEMENTS INR10",
        "ANDHRACEMT.BO": "ANDHRA CEMENTS LTD.",
        "BHEEMACEM.BO": "Bheema Cements Ltd",
        "BURNPUR.NS": "BURNPUR CEMENT LTD INR10",
        "BURNPUR.BO": "Burnpur Cement Ltd.",
        "BVCL.BO": "Barak Valley Cement Ltd.",
        "DECCANCE.BO": "Deccan Cements Ltd.",
        "FEROCON.BO": "FERRO CONCRETE CO.(INDIA) LTD.",
        "GANGCEM.BO": "GANGOTRI CEMENT LTD.",
        "GSCLCEMENT.BO": "GUJARAT SIDHEE CEMENT LTD.",
        "HEIDELBERG.NS": "HEIDELBERGCEMENT INDIA LIMITED",
        "HEIDELBERG.BO": "HEIDELBERGCEMENT INDIA LTD.",
        "HEMACEM.BO": "HEMADRI CEMENTS LTD.",
        "INDCEMCAP.BO": "India Cements Capital Ltd.",
        "INDIACEM.BO": "The India Cements Limited",
        "ITDCEM.BO": "ITD Cementation India Limited",
        "JKCEMENT.NS": "JK CEMENT LIMITED",
        "JKCEMENT.BO": "J.K.CEMENT LTD.",
        "JKLAKSHMI.BO": "JK Lakshmi Cement Limited",
        "KATWAUD.BO": "Shri Keshav Cements and Infra Limited",
        "KLYNCEM.BO": "Kalyanpur Cements Ltd.",
        "LKSMCEM.BO": "LAKSHMI CEMENT & CERAMICS LTD.",
        "MAHNDCM.BO": "MAHENDRA CEMENTS LTD.",
        "MANGLMCEM.BO": "MANGALAM CEMENT LTD.",
        "NIRAJ.BO": "Niraj Cement Structurals Ltd",
        "NIRMANC.BO": "NIRMAN CEMENTS LTD.",
        "ORIENTCEM.NS": "ORIENT CEMENT LTD INR1",
        "ORIENTCEM.BO": "ORIENT CEMENT LTD",
        "PANCHCE.BO": "PANCHAMAHAL CEMENT LTD.",
        "PRCEM.BO": "P.R.CEMENTS LTD.",
        "PRISMCEM.BO": "Prism Cement Limited",
        "RAMCOCEM.NS": "RAMCO CEMENTS(THE) INR1",
        "RAMCOCEM.BO": "THE RAMCO CEMENTS LIMITED",
        "RAMCOCEM.NS": "The Ramco Cements Limited",
        "RCCEMEN.BO": "RCC CEMENTS LTD.",
        "SAGCEM.NS": "SAGAR CEMENTS LIMITED",
        "SAGCEM.BO": "SAGAR CEMENTS LTD.",
        "SAGCEM.NS": "Sagar Cements Limited",
        "SANGHAS.BO": "SANGHVI ASBESTOS CEMENTS LTD.",
        "SAURASHCEM.BO": "Saurashtra Cement Ltd.",
        "SFCL.BO": "STAR FERRO AND CEMENT LTD",
        "SHIVACEM.BO": "Shiva Cement Ltd.",
        "SHREDIGCEM.BO": "SHREE DIGVIJAY CEMENT CO.LTD.",
        "SHREECEM.BO": "Shree Cement Limited",
        "SOMANCM.BO": "SOMANI CEMENT COMPANY LTD.",
        "SRICC.BO": "Sri Chakra Cement Limited",
        "TRINETRA.BO": "TRINETRA CEMENT LTD.",
        "UDAICEMENT.BO": "UDAIPUR CEMENT WORKS LTD.",
        "VAICC.BO": "Vaishno Cement Company Limited",
        "VARDHMAN.BO": "VARDHMAN CONCRETE LIMITED"
    },

    "Chemicals - Major Diversified": {
        "ABCIL.NS": "ADITYA BIRLA CHEMICALS (INDIA)",
        "ABCIL.BO": "Aditya Birla Chemicals (India) Limited",
        "ABCIL.NS": "Aditya Birla Chemicals (India) Limited",
        "ADARCHM.BO": "ADARSH CHEMICALS & FERTILIZERS",
        "ADVPETR-B.BO": "Advance Petrochemicals Ltd.",
        "ALKYLAMINE.BO": "ALKYL AMINES CHEMICALS LTD.",
        "ANDHRAPET.BO": "ANDHRA PETROCHEMICALS LTD.",
        "ANDHRSUGAR.NS": "The Andhra Sugars Limited",
        "ASAHISONG.NS": "Asahi Songwon Colors Limited",
        "ASIANPAINT.BO": "Asian Paints Limited",
        "ASSAPET.BO": "ASSAM PETROCHEMICALS LTD.",
        "ASTEC.NS": "Astec LifeSciences Limited",
        "ATUL.NS": "Atul Ltd",
        "BARIUMC.BO": "BARIUM CHEMICALS LTD.",
        "BASF.NS": "BASF India Limited",
        "BEPL.NS": "Bhansali Engineering Polymers Limited",
        "BERGEPAINT.NS": "BERGER PAINTS (I) LIMITED",
        "BERGEPAINT.BO": "Berger Paints India Limited",
        "BHAGCHEM.BO": "Bhagiradha Chemicals & Industries Ltd.",
        "BODALCHEM.NS": "BODAL CHEMICALS INR2.00",
        "BODALCHEM.BO": "Bodal Chemicals Ltd.",
        "BOMDYEING.NS": "BOMBAY DYEING & MFG COMPANY LIM",
        "BOMDYEING.BO": "BOMBAY DYEING & MFG.CO.LTD.",
        "CANVYCH.BO": "CANVAY CHEMICALS LTD.",
        "CAPRO.BO": "Caprolactam Chemicals Limited",
        "CHAMBLFERT.BO": "CHAMBAL FERTILISERS & CHEMICAL",
        "CHDCHEM.BO": "CHD Chemicals Limited",
        "CHEMBOND.BO": "Chembond Chemicals Ltd.",
        "CHIPLUN.BO": "CHIPLUN FINE CHEMICALS LTD.",
        "CITURGIA.BO": "CITURGIA BIOCHEMICALS LTD.",
        "CLNINDIA.BO": "CLARIANT CHEMICALS (INDIA) LTD",
        "CNOVAPETRO.BO": "CIL NOVA PETROCHEMICALS LTD.",
        "CONTCHM.BO": "Continental Chemicals Limited",
        "DAIKAFFI.BO": "Daikaffil Chemicals India Limited",
        "DCW.NS": "DCW Limited",
        "DEEPAKFERT.BO": "Deepak Fertilisers And Petrochemicals Corporation Limited",
        "DHARAMSI.BO": "Dharamsi Morarji Chemical Co. Ltd.",
        "DHARSUGAR.NS": "DHARANI SUGARS & CHEMICALS LIMI",
        "DHARSUGAR.BO": "DHARANI SUGARS & CHEMICALS LTD",
        "DIAMINESQ.BO": "Diamines & Chemicals Ltd",
        "DICIND.NS": "DIC India Limited",
        "DRAVIND.BO": "DRAVYA INDUSTRIAL CHEMICALS LT",
        "DUJODPPR.BO": "Dujodwala Paper Chemicals Ltd.",
        "EMPEESUG.BO": "EMPEE SUGARS & CHEMICALS LTD.",
        "FACT.NS": "FERTILIZERS AND CHEMICALS TRAVA",
        "FACT.BO": "FERTILIZERS & CHEMICALS TRAVAN",
        "FCL.NS": "FINEOTEX CHEMICAL INR2",
        "FCL.BO": "FINEOTEX CHEMICAL LTD.",
        "FCL.NS": "Fineotex Chemical Limited",
        "FOSECOIND.NS": "Foseco India Limited",
        "GARODCH.BO": "GARODIA CHEMICALS LTD.",
        "GHCL.NS": "GHCL Limited",
        "GNFC.BO": "Gujarat Narmada Valley Fertilizers & Chemicals Limited",
        "GOODYEAR.BO": "GOODYEAR INDIA LTD.",
        "GSFC.BO": "Gujarat State Fertilizers & Chemicals Ltd.",
        "GSLNOVA.BO": "GSL Nova Petrochemicals Limited",
        "GUJALKALI.BO": "Gujarat Alkalies and Chemicals Limited",
        "GUJALKALI.NS": "Gujarat Alkalies and Chemicals Limited",
        "GUJFLUORO.BO": "Gujarat Fluorochemicals Limited",
        "GUJFLUORO.NS": "Gujarat Fluorochemicals Limited",
        "GULPOLY.NS": "Gulshan Polyols Limited",
        "HARLETH.BO": "Haryana Leather Chemicals, Ltd.",
        "HARSCHM.BO": "HARSHVARDHAN CHEMICALS & MINER",
        "HCIL.NS": "HIMADRI CHEMICALS AND INDUSTRIE",
        "HCIL.NS": "Himadri Speciality Chemical Limited",
        "HIKAL.NS": "Hikal Limited",
        "HOCL.NS": "HINDUSTAN ORGANIC CHEMICALS LIM",
        "HOCL.BO": "HINDUSTAN ORGANIC CHEMICALS LT",
        "HOCL.NS": "Hindustan Organic Chemicals Limited",
        "IGPL.NS": "IG PETROCHEMICALS LIMITED",
        "IGPL.BO": "I G PETROCHEMICALS LTD.",
        "INDELTC.BO": "INDIAN ELECTRO CHEMICALS LTD.",
        "INDGELA.BO": "India Gelatine & Chemicals Ltd.",
        "INDIAGLYCO.NS": "India Glycols Limited",
        "INDOBORAX.BO": "Indo Borax & Chemicals Ltd.",
        "INDUNISS.BO": "INDU NISSAN OXO-CHEMICAL INDUS",
        "ISHANCH.BO": "ISHAN DYES & CHEMICALS LTD.",
        "JAYCH.BO": "Jayshree Chemicals Ltd.",
        "JAYSYN.BO": "Jaysynth Dyestuff India Ltd.",
        "JOCIL.NS": "Jocil Limited",
        "KAMAR.BO": "KAMAR CHEMICALS & INDUSTRIES L",
        "KANORICHEM.BO": "KANORIA CHEMICALS & INDUSTRIES",
        "KANORICHEM.NS": "Kanoria Chemicals & Industries Limited",
        "KANSAINER.NS": "KANSAI NEROLAC PAINTS LIMITED",
        "KANSAINER.BO": "KANSAI NEROLAC PAINTS LTD.",
        "KEDIACHE.BO": "KEDIA CHEMICAL INDUSTRIES LTD.",
        "KHAICHEM.BO": "Khaitan Chemicals & Fertilizers Ltd.",
        "KILBURNC.BO": "Kilburn Chemicals Limited",
        "KINGCHD.BO": "KINGS CHEMICALS & DISTILLERIES",
        "KOTHARIPET.NS": "Kothari Petrochemicals Limited",
        "KREBSBIO.BO": "Krebs Biochemicals & Industries Ltd",
        "LAFFANSQ.BO": "Laffans Petrochemicals Limited",
        "LIMECHM.BO": "Lime Chemicals Limited",
        "LORDSCH.BO": "LORDS CHEMICALS LTD.",
        "MAFATDY.BO": "MAFATLAL DYES & CHEMICALS LTD.",
        "MAHENPET.BO": "MAHENDRA PETROCHEMICALS LTD.",
        "MANALIPETC.BO": "MANALI PETROCHEMICAL LTD.",
        "MANALIPETC.NS": "Manali Petrochemicals Limited",
        "MASCH.BO": "MASTER CHEMICALS LTD.",
        "MEHTARB.BO": "MEHTA RUBBER CHEMICALS LTD.",
        "MUNKCHM.BO": "MUNAK CHEMICALS LTD.",
        "NAVINFLUOR.NS": "Navin Fluorine International Limited",
        "NOCIL.NS": "NOCIL Limited",
        "NPNTCHM.BO": "NARIMAN POINT CHEMICAL INDUSTR",
        "OMKARCHEM.NS": "OMKAR SPECIALITY CHEMICALS LIMI",
        "OMKARCHEM.BO": "OMKAR SPECIALITY CHEMICALS LTD",
        "OMNDE.BO": "OMNI DYE-CHEM EXPORTS LTD.",
        "ORGCOAT.BO": "Organic Coatings Ltd.",
        "ORIACID.BO": "ORION ACIDS & CHEMICALS LTD.",
        "ORIENTCQ.BO": "Oriental Carbon & Chemicals Limited",
        "PACL.BO": "Punjab Alkalies and Chemicals Ltd.",
        "PHILIPCARB.NS": "Phillips Carbon Black Limited",
        "PINKCHM.BO": "PINKY CHEMICALS LTD.",
        "PNTXCHM.BO": "PAINTEX CHEMICALS (BOMBAY) LTD",
        "PODARPIGQ.BO": "Poddar Pigments Limited",
        "PONDYOXIDE.BO": "PONDY OXIDES & CHEMICALS LTD.",
        "PRATIKSH.BO": "Pratiksha Chemicals Limited",
        "PUNJABCHEM.BO": "PUNJAB CHEMICALS AND CROP PROT",
        "PUNJABCHEM.NS": "Punjab Chemicals and Crop Protection Limited",
        "RAIN.NS": "Rain Industries Limited",
        "RAJSREESUG.BO": "RAJSHREE SUGARS & CHEMICALS LT",
        "RAMAPETRO.BO": "RAMA PETROCHEMICALS LTD.",
        "RCF.BO": "Rashtriya Chemicals And Fertilizers Limited",
        "REFEX.NS": "Refex Industries Limited",
        "REFNOL.BO": "Refnol Resins & Chemicals Ltd.",
        "RENCHEM.BO": "RENCAL CHEMICALS (INDIA) LTD.",
        "RGNTCHM.BO": "REGENT CHEMICALS LTD.",
        "RMCHEM.BO": "RAM MINERALS AND CHEMICALS LIM",
        "ROCKHARD.BO": "ROCK HARD PETROCHEMICAL INDUST",
        "RSPETRO.BO": "R.S.PETROCHEMICALS LTD.",
        "SAPANCHEM.BO": "Sapan Chemicals Ltd.",
        "SARCHEM.BO": "SARANG CHEMICALS LTD.",
        "SARIPNT.BO": "SARIKA PAINTS LTD.",
        "SATALMS.BO": "SAATAL KATTHA & CHEMICALS LTD.",
        "SHABCHM.BO": "SHABA CHEMICALS LTD.",
        "SHACIDS.BO": "SHREE ACIDS & CHEMICALS LTD.",
        "SHALPAINTS.NS": "SHALIMAR PAINTS LIMITED",
        "SHALPAINTS.BO": "SHALIMAR PAINTS LTD.",
        "SHALPAINTS.NS": "Shalimar Paints Limited",
        "SHDYECH.BO": "SHREEJI DYE-CHEM LTD.",
        "SHENTRA.BO": "SHENTRACON CHEMICALS LTD.",
        "SHHARICH.BO": "Shree Hari Chemicals Export Limited",
        "SHREEPUSHK.BO": "Shree Pushkar Chemicals & Fert",
        "SHREEPUSHK.NS": "Shree Pushkar Chemicals & Fertilisers Limited",
        "SHRISHM.BO": "SHRISHMA FINE CHEMICALS & PHAR",
        "SMDYECH.BO": "SM DYECHEM LTD.",
        "SOUTHMG.BO": "Southern Magnesium and Chemicals Limited",
        "SPANDYE.BO": "SPAN DYESTUFF INDUSTRIES LTD.",
        "SPIC.NS": "SOUTHERN PETROCHEMICALS INDUSTR",
        "SPIC.BO": "SOUTHERN PETROCHEMICALS LTD.",
        "SREERAYA.BO": "Sree Rayalaseema Alkalies & Allied Chemicals Ltd.",
        "SRHHYPOLTD.NS": "Sree Rayalaseema Hi-Strength Hypo Limited",
        "SUDARSCHEM.BO": "SUDARSHAN CHEMICAL INDUSTRIES",
        "SUKHJITS.BO": "Sukhjit Starch & Chemicals Ltd.",
        "SUMEXCH.BO": "SUMEX CHEMICALS LTD.",
        "SUNITEE.BO": "Sunitee Chemicals Ltd.",
        "SUNSHIEL.BO": "Sunshield Chemicals Ltd.",
        "SUPPETRO.NS": "Supreme Petrochem Limited",
        "SURCHIN.BO": "Surabhi Chemicals and Investments Ltd.",
        "SYNTHCHEM.BO": "SYNTHETICS & CHEMICALS LTD.",
        "TAINWALCHM.BO": "TAINWALA CHEMICALS & PLASTICS",
        "TATACHEM.BO": "Tata Chemicals Limited",
        "TATACHEM.NS": "Tata Chemicals Limited",
        "TIRUMALCHM.BO": "THIRUMALAI CHEMICALS LTD.",
        "TIRUSTA.BO": "Tirupati Starch & Chemicals Ltd.",
        "TNPETRO.NS": "Tamilnadu Petroproducts Limited",
        "TUTIALKA.BO": "Tuticorin Alkali Chemicals and Fertilisers Limited",
        "ULTRAMAR.BO": "Ultramarine & Pigments Ltd.",
        "VIDHIDYE.BO": "Vidhi Dyestuffs Manufacturing Ltd.",
        "VINATIORGA.NS": "Vinati Organics Limited",
        "VINYLINDIA.NS": "VINYL CHEMICALS(IN INR1",
        "VINYLINDIA.BO": "VINYL CHEMICALS (INDIA) LTD.",
        "VIPULDYE.BO": "Vipul Dye Chem Ltd.",
        "VISHNU.NS": "VISHNU CHEMICALS L INR10",
        "VISHNU.BO": "Vishnu Chemicals Limited",
        "VITACHM-B.BO": "VITARA CHEMICALS LTD.",
        "ZSAMPACH.BO": "SAMPADA CHEMICALS LTD.",
        "ZSOMESCE.BO": "SOMESHWARA CEMENTS & CHEMICALS"
    },

    "Communication Equipment": {
        "AKSHOPTFBR.NS": "Aksh Optifibre Limited",
        "ASTRAMICRO.NS": "Astra Microwave Products Limited",
        "DLINKINDIA.NS": "D-Link (India) Limited",
        "GEMINI.NS": "Gemini Communication Limited",
        "GTLINFRA.NS": "GTL Infrastructure Limited",
        "HFCL.NS": "Himachal Futuristic Communications Limited",
        "ITI.NS": "ITI Limited",
        "KAVVERITEL.NS": "Kavveri Telecom Products Limited",
        "MRO-TEK.NS": "MRO-TEK Realty Limited",
        "NELCO.NS": "Nelco Limited",
        "PARACABLES.NS": "Paramount Communications Limited",
        "SHYAMTEL.NS": "Shyam Telecom Limited",
        "SMARTLINK.NS": "Smartlink Network Systems Limited",
        "SPICEMOBI.NS": "Spice Mobility Limited",
        "STRTECH.NS": "Sterlite Technologies Limited",
        "TNTELE.NS": "Tamilnadu Telecommunications Limited",
        "VINDHYATEL.NS": "Vindhya Telelinks Limited"
    },

    "Communication Technology": {
        "AISHWARYA.BO": "Aishwarya Technologies and Telecom Limited",
        "FINCOM.BO": "Fintech Communication Limited",
        "SASKEN.BO": "Sasken Communication Technologies Limited"
    },

    "Computer Based Systems": {
        "CEREBRAINT.NS": "Cerebra Integrated Technologies Limited",
        "HCL-INSYS.NS": "HCL Infosystems Limited",
        "TVSELECT.NS": "TVS Electronics Limited"
    },

    "Confectioners": {
        "BAJAJHIND.NS": "Bajaj Hindusthan Sugar Limited",
        "BALRAMCHIN.NS": "Balrampur Chini Mills Limited",
        "BANARISUG.NS": "Bannari Amman Sugars Limited",
        "DALMIASUG.NS": "Dalmia Bharat Sugar and Industries Limited",
        "DWARKESH.NS": "Dwarikesh Sugar Industries Limited",
        "EIDPARRY.NS": "E.I.D.-Parry (India) Limited",
        "KCPSUGIND.NS": "K.C.P. Sugar and Industries Corporation Limited",
        "KHAITANLTD.NS": "Khaitan (India) Limited",
        "KMSUGAR.NS": "K M Sugar Mills Limited",
        "KOTARISUG.NS": "Kothari Sugars and Chemicals Limited",
        "MAWANASUG.NS": "Mawana Sugars Limited",
        "OUDHSUG.NS": "The Oudh Sugar Mills Limited",
        "PARRYSUGAR.NS": "Parrys Sugar Industries Limited",
        "PONNIERODE.NS": "Ponni Sugars (Erode) Limited",
        "RAJSREESUG.NS": "Rajshree Sugars and Chemicals Limited",
        "RANASUG.NS": "Rana Sugars Limited",
        "RENUKA.NS": "Shree Renuka Sugars Limited",
        "SAKHTISUG.NS": "Sakthi Sugars Limited",
        "SIMBHALS.NS": "Simbhaoli Sugars Limited",
        "SKMEGGPROD.NS": "SKM Egg Products Export (India) Limited",
        "THIRUSUGAR.NS": "Thiru Arooran Sugars Limited",
        "TRIVENI.NS": "Triveni Engineering & Industries Limited",
        "UGARSUGAR.NS": "The Ugar Sugar Works Limited",
        "UPERGANGES.NS": "Upper Ganges Sugar & Industries Limited"
    },

    "Conglomerates": {
        "3MINDIA.NS": "3M India Limited",
        "ABIRLANUVO.NS": "Aditya Birla Nuvo Limited",
        "ALCHEM.NS": "Alchemist Limited",
        "BALMLAWRIE.NS": "Balmer Lawrie & Co. Limited",
        "DCMSHRIRAM.NS": "DCM Shriram Limited",
        "HOTELRUGBY.NS": "Hotel Rugby Limited",
        "MANAKSIA.NS": "Manaksia Limited",
        "SHK.NS": "S H Kelkar and Company Limited",
        "WELENT.NS": "Welspun Enterprises Limited"
    },

    "Copper": {
        "CUBEXTUB.NS": "Cubex Tubings Limited",
        "HINDCOPPER.NS": "Hindustan Copper Limited",
        "PRECWIRE.NS": "Precision Wires India Ltd."
    },

    "Credit Services": {
        "ALFL.BO": "Abhinav Leasing & Finance Limi",
        "AMULEAS.BO": "Amulya Leasing & Finance Ltd.",
        "ANANDCR.BO": "ANAND CREDIT LTD.",
        "APOORVA.BO": "Apoorva Leasing Finance & Inve",
        "APPLECREDT.BO": "APPLE CREDIT CORPORATION LTD.",
        "ARIAC.BO": "Arihant Avenues & Credit Limited",
        "ASHIKACR.BO": "ASHIKA CREDIT CAPITAL LTD.",
        "BAJFINANCE.NS": "Bajaj Finance Limited",
        "BALFC.BO": "Baid Leasing & Finance Co Ltd",
        "BHAGYFN.BO": "Bhagyashree Leasing & Finance Ltd",
        "BLFL.BO": "Boston Leasing and Finance Ltd",
        "BRIJLEAS.BO": "Brijlaxmi Leasing & Finance Ltd.",
        "CAPF.NS": "Capital First Limited",
        "CARERATING.NS": "CREDIT ANALYSIS AND RESEARCH LI",
        "CGCL.NS": "Capri Global Capital Limited",
        "CHOLAFIN.NS": "Cholamandalam Investment and Finance Company Limited",
        "CONCRETE.BO": "CONCRETE CREDIT LIMITED",
        "DELTALTD.BO": "DELTA LEASING & FINANCE LTD.",
        "DEVKI.BO": "Devki Leasing & Finance Ltd",
        "EKAMLEA.BO": "Ekam Leasing & Finance Company Ltd",
        "EMERALD.BO": "Emerald Leasing Finance & Inve",
        "FINCR.BO": "Finalysis Credit & Guarantee Co. Ltd.",
        "GANDLEA.BO": "GANDHINAGAR LEASING & FINANCE",
        "GDLLEAS.BO": "GDL Leasing & Finance Ltd",
        "GEETANJ.BO": "Geetanjali Credit And Capital",
        "GLFL.NS": "Gujarat Lease Financing Limited",
        "GOLDLEG.BO": "Golden Legand Leasing and Finance Limited",
        "GOWRALE.BO": "Gowra Leasing & Finance Ltd.",
        "GUJCCPP.BO": "GUJ CREDITPP",
        "GUJCRED.BO": "Gujarat Credit Corporation Limited",
        "HBLEAS.BO": "HB Leasing & Finance Co. Ltd.",
        "IDFC.NS": "IDFC Limited",
        "IFCI.NS": "IFCI Limited",
        "IITL.NS": "Industrial Investment Trust Limited",
        "INDIAHOME.BO": "India Home Loan Limited",
        "INDOCRED.BO": "Indo Credit Capital Ltd",
        "JAGSONFI.BO": "Jagsonpal Finance & Leasing Ltd",
        "JAYBHCR.BO": "Jayabharat Credit Ltd",
        "JHACC.BO": "Jhaveri Credits & Capital Ltd.",
        "KWALITY.BO": "Kwality Credit & Leasing Ltd",
        "KWALITYCL.BO": "KWALITY CREDIT & LEASING LTD.",
        "KZLFIN.BO": "KZ Leasing & Finance Ltd.",
        "L&TFH.NS": "L&T Finance Holdings Limited",
        "LKSMITR.BO": "LAKSHMI TRADE CREDITS LTD.",
        "M&MFIN.NS": "Mahindra & Mahindra Financial Services Limited",
        "MAGMA.NS": "Magma Fincorp Limited",
        "MANAPPURAM.NS": "Manappuram Finance Limited",
        "MANCREDIT.BO": "MANGAL CREDIT AND FINCORP LTD.",
        "MUTHOOTFIN.NS": "Muthoot Finance Limited",
        "NICCOUCO.BO": "Nicco Uco Alliance Credit Limited",
        "OCTAL.BO": "Octal Credit Capital Ltd.",
        "ORACLECR.BO": "Oracle Credit Limited",
        "PALCRED.BO": "Pal Credit & Capital Limited",
        "PARNAMI.BO": "PARNAMI CREDITS LTD",
        "PFC.NS": "Power Finance Corporation Limited",
        "RECLTD.NS": "Rural Electrification Corporation Limited",
        "RLFL.BO": "RAMCHANDRA LEASING & FINANCE L",
        "SATIN-.NS": "SATIN CREDIT CARE NETWORK LTD S",
        "SATIN-BE.NS": "Satin Credit Net Ltd",
        "SATIN-BL.NS": "SATIN CREDIT CARE INR10",
        "SATIN-BT.NS": "SATIN CREDIT CARE INR10",
        "SATIN.NS": "SATIN CREDIT CARE INR10",
        "SATIN-IL.NS": "SATIN CREDIT CARE INR10",
        "SATIN-IQ.NS": "SATIN CREDIT CARE INR10",
        "SATIN-RL.NS": "SATIN CREDIT CARE INR10",
        "SATIN.BO": "SATIN CREDITCARE NETWORK LIMIT",
        "SATIN.NS": "Satin Creditcare Network Limited",
        "SCC.BO": "Scintilla Commercial & Credit",
        "SEINV.NS": "S.E. Investments Limited",
        "SHRINIWAS.BO": "Shri Niwas Leasing and Finance",
        "SHRIRAMCIT.NS": "Shriram City Union Finance Limited",
        "SHUBHRA.BO": "SHUBHRA LEASING FINANCE AND IN",
        "SHVFL.BO": "SHREEVATSAA FINANCE & LEASING",
        "SMCREDT.BO": "SMC CREDITS LTD.",
        "SRTRANSFIN.NS": "Shriram Transport Finance Company Limited",
        "SUNDARMFIN.NS": "Sundaram Finance Limited",
        "TCIFINANCE.NS": "TCI Finance Limited",
        "TFCILTD.NS": "Tourism Finance Corporation of India Limited",
        "UNITDCR.BO": "United Credit Ltd",
        "VHL.NS": "Vardhman Holdings Limited",
        "VOLLF.BO": "Voltaire Leasing & Finance Ltd."
    },

    "Data Storage Devices": {
        "EUROMULTI.NS": "Euro Multivision Limited",
        "MOSERBAER.NS": "Moser Baer India Limited"
    },

    "Department Stores": {
        "SHOPERSTOP.NS": "Shoppers Stop Limited",
        "V2RETAIL.NS": "V2 Retail Limited",
        "VMART.NS": "V-Mart Retail Limited"
    },

    "Diversified Electronics": {
        "ALACRIEL.BO": "ALACRITY ELECTRONICS LTD.",
        "APARINDS.NS": "Apar Industries Limited",
        "ASIANELEC-BZ.NS": "ASIAN ELECTRONIC LTD",
        "ASIANELEC.BO": "ASIAN ELECTRONICS LTD.",
        "BEELE.BO": "BEE ELECTRONIC MACHINES LTD.",
        "BEL.BO": "Bharat Electronics Limited",
        "BHAGYNAGAR.NS": "Bhagyanagar India Limited",
        "CENTUM.NS": "CENTUM ELECTRONICS INR10",
        "CENTUM.BO": "Centum Electronics Limited",
        "CENTUM.NS": "Centum Electronics Limited",
        "CORDSCABLE.NS": "Cords Cable Industries Limited",
        "DENORA.NS": "De Nora India Limited",
        "DLTNCBL.BO": "Delton Cables Limited",
        "ELITE-IT.NS": "Elite Conductors Limited",
        "EVEREADY.NS": "Eveready Industries India Limited",
        "FINCABLES.NS": "FINOLEX CABLES LIMITED",
        "FINCABLES.BO": "Finolex Cables Ltd.",
        "FINCABLES.NS": "Finolex Cables Limited",
        "FINCABLES6.BO": "FINCABLES6.BO",
        "GEMCABLE.BO": "GEM CABLES & CONDUCTORS LTD.",
        "GENUSPOWER.NS": "Genus Power Infrastructures Limited",
        "GRCABLE.BO": "GR Cables Ltd.",
        "GUJPE.BO": "GUJARAT PERSTORP ELECTRONICS L",
        "GUJPOLYA.BO": "Gujarat Poly Avx Electronics Ltd.",
        "HBLPOWER.NS": "HBL Power Systems Limited",
        "HEG.NS": "HEG Limited",
        "HINDWRS.BO": "Hindustan Wires Limited",
        "HIRECT.NS": "Hind Rectifiers Limited",
        "INDOTECH.NS": "Indo Tech Transformers Limited",
        "JCTEL.NS": "JCT ELECTRONICS INR1.00",
        "JCTEL.BO": "JCT ELECTRONICS LTD.",
        "JCTEL.NS": "JCT Electronics Limited",
        "KEI.NS": "KEI Industries Limited",
        "KHNDHER.BO": "KHANDELWAL HERMANN ELECTRONICS",
        "LALITPL.BO": "LALIT POLYMERS & ELECTRONICS L",
        "LINAKS.BO": "Linaks Microelectronics Ltd.",
        "MIC.BO": "MIC Electronics Limited",
        "MIC.NS": "MIC Electronics Limited",
        "MIRCELECTR.NS": "MIRC ELECTRONICS INR1",
        "MIRCELECTR.BO": "MIRC ELECTRONICS LTD.",
        "MONEL.BO": "MONICA ELECTRONICS LTD.",
        "NIPPOBATRY.NS": "Indo National Limited",
        "PANELEC.BO": "Pan Electronics India Ltd.",
        "PEARLELEC.BO": "MYSTIC ELECTRONICS LIMITED",
        "PELTD.BO": "Positive Electronics Limited",
        "PRECISIO.BO": "Precision Electronics Ltd.",
        "PRECWIRE.BO": "Precision Wires India Ltd.",
        "PROCAL.BO": "Procal Electronics India Ltd",
        "PSCABLE.BO": "PASHUPATI CABLES LTD.",
        "RAMRAT.BO": "Ram Ratna Wires Ltd",
        "REXNORD.BO": "Rexnord Electronics and Controls Limited",
        "SALZER.BO": "Salzer Electronics Limited",
        "SALZERELEC.NS": "SALZER ELECTRONICS INR10",
        "SALZERELEC.NS": "SALZER ELECTRONICS INR10",
        "SAMTEL.NS": "Samtel Color Limited",
        "SATKAR.BO": "SATKAR ELECTRONICS LTD.",
        "SHARODW.BO": "SHAKTI RODS & WIRES LTD.",
        "SHWALEL.BO": "SHAW WALLACE ELECTRONICS LTD.",
        "STARELE.BO": "STAR PRECISION ELECTRONICS (IN",
        "TELECABL.BO": "TELEPHONE CABLES LTD.",
        "TRENDELEC.BO": "Trend Electronics Ltd",
        "UNIVCABLES-BE.NS": "UNIVCABLES NPP130599 DEPO",
        "UNIVCABLES.NS": "UNIVERSAL CABLES INR10",
        "UNIVCABLES.BO": "UNIVERSAL CABLES LTD.",
        "UNIVCABLES6.BO": "UNIVCABLES6.BO",
        "VARDWIR.BO": "VARDHAMAN WIRES & POLYMERS LTD",
        "VETO.BO": "VETO SWITCHGEARS AND CABLES LI",
        "VETO.NS": "Veto Switchgears and Cables Limited",
        "WIREFABR.BO": "Wires & Fabriks (S.A.) Limited",
        "ZICOM.NS": "ZICOM ELECTRONIC SECURITY SYSTE"
    },

    "Diversified Machinery": {
        "ABB.NS": "ABB India Limited",
        "ADORWELD.NS": "Ador Welding Limited",
        "AIAENG.NS": "AIA Engineering Limited",
        "AKARTOOL.BO": "Akar Tools Ltd.",
        "AMARAJABAT.NS": "Amara Raja Batteries Limited",
        "BBL.NS": "Bharat Bijlee Limited",
        "BEML.NS": "BEML Limited",
        "BHEL.NS": "Bharat Heavy Electricals Limited",
        "BILPOWER.NS": "Bilpower Limited",
        "CUMMINSIND.NS": "Cummins India Limited",
        "DELTAMAGNT.NS": "Delta Magnets Limited",
        "DIAPOWER.NS": "Diamond Power Infrastructure Limited",
        "EASUNREYRL.NS": "Easun Reyrolle Limited",
        "ECEIND.NS": "ECE Industries Limited",
        "EIMCOELECO.NS": "Eimco Elecon (India) Limited",
        "EKC.NS": "Everest Kanto Cylinder Limited",
        "ELECON.NS": "Elecon Engineering Company Limited",
        "ELGIEQUIP.BO": "ELGI Equipments Limited",
        "ELGIEQUIP.NS": "ELGI Equipments Limited",
        "EMCO.NS": "EMCO Limited",
        "EON.NS": "Eon Electric Limited",
        "GEINDSYS.NS": "GEI Industrial Systems Limited",
        "GOLDINFRA.NS": "Goldstone Infratech Limited",
        "GRAPHITE.NS": "Graphite India Limited",
        "GREAVESCOT.NS": "Greaves Cotton Limited",
        "HAVELLS.NS": "Havells India Limited",
        "HERCULES.NS": "Hercules Hoists Limited",
        "HINDEVER.BO": "Hindustan Everest Tools Limited",
        "HITTCO.BO": "Hittco Tools Limited",
        "HONAUT.NS": "Honeywell Automation India Limited",
        "HONDAPOWER.NS": "Honda Siel Power Products Limited",
        "IFBIND.NS": "IFB Industries Limited",
        "INDLMETER.NS": "IMP Powers Limited",
        "INGERRAND.NS": "Ingersoll-Rand (India) Limited",
        "INOXWIND.NS": "Inox Wind Limited",
        "KABRAEXTRU.NS": "Kabra Extrusiontechnik Limited",
        "KCP.NS": "The KCP Limited",
        "KECL.NS": "Kirloskar Electric Company Limited",
        "KIRLOSBROS.NS": "Kirloskar Brothers Limited",
        "KIRLOSENG.NS": "Kirloskar Oil Engines Limited",
        "KOATOOLIN.BO": "KOA Tools India Limited",
        "KSBPUMPS.NS": "KSB Pumps Limited",
        "LAXMIMACH.NS": "Lakshmi Machine Works Limited",
        "LOKESHMACH.NS": "Lokesh Machines Limited",
        "LOYAL.BO": "Loyal Equipments Limited",
        "LYNMC.BO": "Lynx Machinery & Commercials Ltd",
        "MANUGRAPH.NS": "Manugraph India Limited",
        "MINTAGE.BO": "MINTAGE ELECTRO EQUIPMENTS LTD",
        "MIVENMACH.BO": "Miven Machine Tools Ltd",
        "NEPCMICON.NS": "NEPC India Limited",
        "NICCO.NS": "Nicco Corporation Limited",
        "OTOKLIN.BO": "OTOKLIN PLANTS & EQUIPMENTS LT",
        "PAEL.NS": "PAE Limited",
        "PREMIER.NS": "Premier Limited",
        "REMIPRO.BO": "REMI PROCESS PLANT & MACHINERY",
        "REVATHI.NS": "REVATHI EQUIPMENT INR10",
        "REVATHI.BO": "REVATHI EQUIPMENT LTD.",
        "SANGHVIFOR.NS": "Sanghvi Forging & Engineering Limited",
        "SCHNEIDER.NS": "Schneider Electric Infrastructure Limited",
        "SHAKTIPUMP.NS": "Shakti Pumps (India) Limited",
        "SHANTIGEAR.NS": "Shanthi Gears Limited",
        "SIEMENS.NS": "Siemens Limited",
        "SKFINDIA.NS": "SKF India Limited",
        "SOLCT.BO": "Solid Carbide Tools Ltd",
        "SOLIMAC.BO": "Solitaire Machine Tools Limited",
        "STERTOOLS.NS": "STERLING TOOLS LIMITED",
        "STERTOOLS.BO": "STERLING TOOLS LTD.",
        "SUZLON.NS": "Suzlon Energy Limited",
        "SWISSGLA.BO": "Swiss Glasscoat Equipments Limited",
        "TAPARIA.BO": "TAPARIA TOOLS LTD.",
        "TARAPUR.NS": "Tarapur Transformers Limited",
        "TDPOWERSYS.NS": "TD Power Systems Limited",
        "TEXRAIL.NS": "Texmaco Rail & Engineering Limited",
        "THERMAX.NS": "Thermax Limited",
        "TIL.NS": "TIL Limited",
        "TIMKEN.NS": "Timken India Limited",
        "TODAYS.BO": "Today's Writing Instruments Limited",
        "TRF.NS": "TRF Limited",
        "TRIDETOOL.BO": "TRIDENT TOOLS LTD.",
        "TRIL.NS": "Transformers & Rectifiers (India) Limited",
        "TRITURBINE.NS": "Triveni Turbine Limited",
        "UNIDT.BO": "United Drilling Tools Ltd",
        "VESUVIUS.NS": "Vesuvius India Limited",
        "VOLTAMP.NS": "Voltamp Transformers Limited",
        "VXLINSTR.BO": "VXL INSTRUMENTS LTD.",
        "WINDMACHIN.NS": "Windsor Machines Limited",
        "ZJEETMAC.BO": "JEET MACHINE TOOLS LTD."
    },

    "Diversified Utilities": {
        "ADANIPOWER.NS": "Adani Power Limited",
        "BFUTILITIE.BO": "BF UTILITIES LTD.",
        "CESC.NS": "CESC Limited",
        "INDOSOLAR.NS": "Indosolar Limited",
        "JPPOWER.NS": "Jaiprakash Power Ventures Limited",
        "JSWENERGY.NS": "JSW Energy Limited",
        "KEC.NS": "KEC International Limited",
        "LITL.NS": "Lanco Infratech Limited",
        "NTPC.NS": "NTPC Limited",
        "PTC.NS": "PTC India Limited",
        "RPOWER.NS": "Reliance Power Limited",
        "RTNINFRA.NS": "RattanIndia Infrastructure Limited",
        "SURANASOL.NS": "Surana Solar Limited",
        "SURANAT&P.NS": "Surana Telecom and Power Limited",
        "SWELECTES.NS": "Swelect Energy Systems Limited",
        "TATAPOWER.NS": "The Tata Power Company Limited",
        "UJAAS.NS": "Ujaas Energy Ltd.",
        "WEBELSOLAR.NS": "Websol Energy System Limited",
        "XLENERGY.NS": "XL Energy Limited"
    },

    "Drug Manufacturers - Major": {
        "AARTIDRUGS.NS": "AARTI DRUGS LTD INR10",
        "AARTIDRUGS.BO": "AARTI DRUGS LTD.",
        "AARTIDRUGS.NS": "Aarti Drugs Limited",
        "ABBOTINDIA.NS": "Abbott India Limited",
        "ADDLP.BO": "ADD-LIFE PHARMA LTD.",
        "AJANTPHARM.BO": "AJANTA PHARMA LTD.",
        "AJANTPHARM.NS": "Ajanta Pharma Limited",
        "ANKURDRUGS.BO": "ANKUR DRUGS & PHARMA LTD.",
        "ANUHPHR.BO": "Anuh Pharma Ltd.",
        "APLLTD.BO": "ALEMBIC PHARMACEUTICALS LTD.",
        "AREYDRG.BO": "Aarey Drugs & Pharmaceuticals Ltd.",
        "ASTRAZEN.BO": "AstraZeneca Pharma India Limited",
        "ASTRAZEN.NS": "AstraZeneca Pharma India Limited",
        "AUROPHARMA.BO": "AUROBINDO PHARMA LTD.",
        "BACPHAR.BO": "Bacil Pharma Ltd",
        "BAFNAPHARM.BO": "BAFNA PHARMACEUTICALS LTD.",
        "BAFNAPHARM.NS": "Bafna Pharmaceuticals Limited",
        "BALPHARMA.BO": "BAL PHARMA LTD.",
        "BERLDRG.BO": "Beryl Drugs Ltd.",
        "BIOFILCHEM.BO": "BIOFIL CHEMICALS & PHARMACEUTI",
        "BLISSGVS.BO": "Bliss Gvs Pharma Limited",
        "BLISSGVS.NS": "Bliss Gvs Pharma Limited",
        "BROOKS.NS": "Brooks Laboratories Limited",
        "CHEMOPH.BO": "Chemo Pharma Laboratories Ltd.",
        "CIPLA.NS": "Cipla Limited",
        "COMBDRG.BO": "Combat Drugs Limited",
        "CONCORD.BO": "Concord Drugs Limited",
        "DISHMAN.BO": "Dishman Pharmaceuticals and Chemicals Ltd.",
        "EBEPH.BO": "EBERS PHARMACEUTICALS LTD.",
        "ELDERPHARM.NS": "ELDER PHARMA LTD.",
        "ELDERPHARM.BO": "Elder Pharmaceuticals Limited",
        "ELDERPHARM.NS": "Elder Pharmaceuticals Limited",
        "ELEGNPH.BO": "ELEGANT PHARMACEUTICALS LTD.",
        "EPICENZY.BO": "EPIC ENZYMES PHARMACEUTICALS",
        "EUPHARMLAB.BO": "EUPHARMA LABORATORIES LTD.",
        "FDC.NS": "FDC Limited",
        "FREDUN.BO": "Fredun Pharmaceuticals Limited",
        "GANGAPHARM.BO": "Ganga Pharmaceuticals Limited",
        "GLAXO.BO": "GLAXOSMITHKLINE PHARMACEUTICAL",
        "GLAXO.NS": "GlaxoSmithkline Pharmaceuticals Limited",
        "GLENMARK.NS": "GLENMARK PHARMACEUTICALS LIMITE",
        "GLENMARK.BO": "Glenmark Pharmaceuticals Ltd.",
        "GODAVARI.BO": "Godavari Drugs Ltd.",
        "GRANHPH.BO": "GRAN HEAL PHARMA LTD.",
        "GRANULES.NS": "Granules India Limited",
        "HESTERBIO.NS": "Hester Biosciences Limited",
        "HITCHDR.BO": "HI-TECH DRUGS LTD.",
        "INDSWFTLAB.NS": "Ind-Swift Laboratories Limited",
        "IOLCP.NS": "IOL CHEMICALS AND PHARMACEUTICA",
        "IOLCP.BO": "IOL CHEMICALS & PHARMACEUTICAL",
        "ISHITADR.BO": "Ishita Drugs & Industries Ltd",
        "JAGSNPHARM.NS": "JAGSONPAL PHARMACE INR5",
        "JAGSNPHARM.BO": "JAGSONPAL PHARMACEUTICALS LTD.",
        "JAGSNPHARM.NS": "Jagsonpal Pharmaceuticals Limited",
        "JBCHEPHARM.NS": "JB CHEMICALS & PHARMACEUTICALS",
        "JBCHEPHARM.BO": "J.B.CHEMICALS & PHARMACEUTICAL",
        "JBCHEPHARM.NS": "J. B. Chemicals & Pharmaceuticals Limited",
        "JENBURPH.BO": "Jenburkt Pharmaceuticals Ltd.",
        "JINDONL.BO": "Kashyap Tele-Medicines Limited",
        "JKPHARMA.BO": "J.K.PHARMACHEM LTD.",
        "JUBILANT.NS": "Jubilant Life Sciences Limited",
        "KABRADG.BO": "Kabra Drugs Limited",
        "KAPPH.BO": "Kappac Pharma Ltd.",
        "KAPRIPH.BO": "KAPRINAS PHARMACEUTICALS & CHE",
        "KILITCH.NS": "KILITCH DRUGS (INDIA) LIMITED",
        "KILITCH.BO": "KILITCH DRUGS (INDIA) LTD.",
        "KILITCH.NS": "Kilitch Drugs (India) Limited",
        "KOPDRLT.BO": "KOPRAN DRUGS",
        "KOPRAN.NS": "Kopran Limited",
        "LIFELINE.BO": "LIFELINE DRUGS & PHARMA LTD.",
        "LINCOLN.NS": "LINCOLN PHARMA LTD INR10",
        "LINCOLN.NS": "LINCOLN PHARMA LTD INR10",
        "LINCOPH.BO": "Lincoln Pharmaceuticals Ltd.",
        "LINKPH.BO": "Link Pharma Chem Ltd.",
        "MANGALAM.NS": "MANGALAM DRUGS & O INR10",
        "MANGALAM.BO": "Mangalam Drugs & Organics Limited",
        "MARKSANS.BO": "Marksans Pharma Ltd.",
        "MARKSANS.NS": "Marksans Pharma Limited",
        "MESPHAR-B.BO": "MESCO PHARMACEUTICALS LTD.",
        "MHNAVPH.BO": "MANAV PHARMA LTD.",
        "MOONDRUG.BO": "MOON DRUGS LTD.",
        "MOREPENLAB.NS": "Morepen Laboratories Limited",
        "NAGDRUG.BO": "NAGARJUNA DRUGS LTD.",
        "NATCOPHARM.NS": "NATCO PHARMA LTD INR2",
        "NATCOPHARM.BO": "NATCO PHARMA LTD.",
        "NATCOPHARM.NS": "Natco Pharma Limited",
        "NECLIFE.NS": "Nectar Lifesciences Limited",
        "NORRIS.BO": "NORRIS MEDICINES LTD.",
        "OMKARPH.BO": "OMKAR PHARMACHEM LTD.",
        "ORCHIDCHEM.NS": "ORCHID CHEMICALS & PHARMACEUTIC",
        "ORCHIDCHEM.BO": "Orchid Pharma Limited",
        "ORCHIDPHAR.NS": "ORCHID PHARMA LTD INR10",
        "ORCHIDPHAR.BO": "Orchid Pharma Limited",
        "ORCHIDPHAR.NS": "Orchid Pharma Limited",
        "PANDRUG.BO": "PAN DRUGS LTD.",
        "PARABDRUGS.NS": "PARABOLIC DRUGS INR10(DEMAT)",
        "PARABDRUGS.BO": "PARABOLIC DRUGS LTD",
        "PARENTLD.BO": "Parenteral Drugs (India) Limited",
        "PCICHEM.BO": "P.C.I.CHEMICALS AND PHARMACEUT",
        "PDPL.NS": "Parenteral Drugs (India) Limited",
        "PEL.NS": "Piramal Enterprises Limited",
        "PENTAPH.BO": "PENTA PHARMADYES LTD.",
        "PFIZER.NS": "Pfizer Limited",
        "PHARMAID.BO": "Pharmaids Pharmaceuticals Ltd.",
        "PLETHICO-BE.NS": "PLETHICO PHARMA INR10",
        "PLETHICO-BZ.NS": "PLETHICO PHARMACE LIMITED",
        "PLETHICO.BO": "Plethico Pharmaceuticals Limited",
        "PLETHICO.NS": "Plethico Pharmaceuticals Limited",
        "POLARPH.BO": "POLAR PHARMA INDIA LTD.",
        "PRISMMEDI.BO": "PRISM MEDICO AND PHARMACY LTD.",
        "RELISH.BO": "Relish Pharmaceuticals Limited",
        "RICHLNP.BO": "RICHLINE PHARMA LTD.",
        "RINADRG.BO": "RATNA DRUGS LTD.",
        "SAMRATPH.BO": "Samrat Pharmachem Limited",
        "SANDUPHQ.BO": "Sandu Pharmaceuticals Limited",
        "SHARONBIO.BO": "Sharon Bio Medicine Limited",
        "SHARONBIO.NS": "Sharon Bio-Medicine Ltd.",
        "SHASUNPHAR.NS": "SHASUN PHARMACEUTICALS LIMITED",
        "SHYAAXPH.BO": "SHREE YAAX PHARMA & COSMETICS",
        "SMSPHABBPH.BO": "SMSPHARMA*",
        "SMSPHARMA.NS": "SMS PHARMACEUTICALS LIMITED",
        "SMSPHARMA.BO": "SMS Pharmaceuticals Limited",
        "SMSPHARMA.NS": "SMS Pharmaceuticals Limited",
        "STDMDCH.BO": "STANDARD MEDICAL & PHARMACEUTI",
        "SUNPHARMA.NS": "SUN PHARMACEUTICALS INDUSTRIES",
        "SUNPHARMA.BO": "Sun Pharmaceutical Industries Limited",
        "SUNPHARMA4.BO": "SUNPHARMA4.BO",
        "SUPHA.BO": "SUPRIYA PHARMACEUTICALS LTD.",
        "SURYAPHARM-BZ.NS": "SURYA PHARMACEUTICAL LTD.",
        "SURYAPHARM.BO": "SURYA PHARMACEUTICAL LTD.",
        "SWORDNSH.BO": "SWORD & SHIELD PHARMA LTD.",
        "TOHELPH.BO": "TOHEAL PHARMACHEM LTD.",
        "TORNTPHARM.NS": "TORRENT PHARMACEUTICALS LIMITED",
        "TORNTPHARM.BO": "TORRENT PHARMACEUTICALS LTD.",
        "TORNTPHARM.NS": "Torrent Pharmaceuticals Limited",
        "TWILITAKA.BO": "Twilight Litaka Pharma Limited",
        "UNICHEMLAB.NS": "Unichem Laboratories Limited",
        "VELVINT.BO": "VELVETTE INTERNATIONAL PHARMA",
        "VENKPHR.BO": "Venkat Pharma Ltd",
        "VENMAX.BO": "VENMAX DRUGS AND PHARMACEUTICA",
        "VENUSREM.NS": "Venus Remedies Limited",
        "VISTAPH.BO": "Vista Pharmaceuticals Limited",
        "VYSLIPH.BO": "VYSALI PHARMACEUTICALS LTD.",
        "WANBURY.NS": "Wanbury Limited",
        "WELCURE.BO": "Welcure Drugs & Pharmaceuticals Ltd.",
        "WOCKPHARMA.NS": "Wockhardt Limited",
        "ZILLOPH.BO": "ZILLION PHARMACHEM LTD."
    },

    "Drugs - Generic": {
        "ALEMBICLTD.NS": "Alembic Limited",
        "ALKEM.NS": "Alkem Laboratories Limited",
        "ALPA.NS": "Alpa Laboratories Limited",
        "AMRUTANJAN.NS": "Amrutanjan Health Care Limited",
        "APLLTD.NS": "Alembic Pharmaceuticals Limited",
        "AUROPHARMA.NS": "Aurobindo Pharma Limited",
        "BALPHARMA.NS": "Bal Pharma Limited",
        "CADILAHC.NS": "Cadila Healthcare Limited",
        "DIVISLAB.NS": "Divi's Laboratories Limited",
        "DRREDDY.NS": "Dr. Reddy's Laboratories Limited",
        "GLENMARK.NS": "Glenmark Pharmaceuticals Limited",
        "GUFICBIO.NS": "Gufic Biosciences Limited",
        "INDOCO.NS": "Indoco Remedies Limited",
        "INDSWFTLTD.NS": "Ind-Swift Limited",
        "IOLCP.NS": "IOL Chemicals and Pharmaceuticals Limited",
        "IPCALAB.NS": "Ipca Laboratories Limited",
        "LUPIN.NS": "Lupin Limited",
        "MANGALAM.NS": "Mangalam Drugs & Organics Limited",
        "MERCK.NS": "Merck Limited",
        "NEULANDLAB.NS": "Neuland Laboratories Limited",
        "PARABDRUGS.NS": "Parabolic Drugs Limited",
        "PIRPHYTO.NS": "Piramal Phytocare Limited",
        "RPGLIFE.NS": "RPG Life Sciences Limited",
        "SHILPAMED.NS": "Shilpa Medicare Limited",
        "SPARC.NS": "Sun Pharma Advanced Research Company Limited",
        "STAR.NS": "Strides Shasun Limited",
        "SUNPHARMA.NS": "Sun Pharmaceutical Industries Limited",
        "SUVEN.NS": "Suven Life Sciences Limited",
        "SYNCOM.NS": "Syncom Healthcare Limited",
        "THEMISMED.NS": "Themis Medicare Limited"
    },

    "Education & Training Services": {
        "APTECHT.NS": "Aptech Limited",
        "CAREERP.NS": "Career Point Limited",
        "COMPUSOFT.NS": "Compucom Software Limited",
        "DMCEDU.BO": "DMC EDUCATION LTD",
        "EDUCOMP.NS": "Educomp Solutions Limited",
        "EVERONN.NS": "EVERONN EDUCATION LIMITED",
        "EVERONN.BO": "Everonn Education Limited",
        "EVERONN.NS": "Everonn Education Limited",
        "GREYCELLS.BO": "Greycells Education Ltd",
        "IECEDU.BO": "IEC Education Ltd",
        "JOINTECAED.BO": "JOINTECA EDUCATION SOLUTIONS L",
        "LCCINFOTEC.NS": "LCC Infotech Limited",
        "MTEDUCARE.NS": "MT Educare Limited",
        "NAVNETEDUL.NS": "NAVNEET EDUCATION INR2",
        "NAVNETEDUL.BO": "NAVNEET EDUCATION LIMITED",
        "SESL.BO": "Sylph Education Solutions Limi",
        "TREEHOUSE.BO": "TREE HOUSE EDUCATION & ACCESSO",
        "TREEHOUSE.NS": "Tree House Education & Accessories Limited",
        "UMESLTD.NS": "Usha Martin Education & Solutions Limited",
        "VATSAEDU.BO": "VATSA EDUCATIONS LTD.",
        "VIRTUALG.BO": "VIRTUAL GLOBAL EDUCATION LTD.",
        "VISUINTL.NS": "Ed & Tech international Limited",
        "ZEELEARN.NS": "Zee Learn Limited",
        "ZENTEC.NS": "Zen Technologies Limited"
    },

    "Electric Utilities": {
        "ADANIPOWER.BO": "Adani Power Limited",
        "ADANIPOWER6.BO": "ADANIPOWER6.BO",
        "ADANITRANS.NS": "Adani Transmissions Limited",
        "AIL.NS": "GE Power India Limited",
        "AMALGAM.BO": "AMALGAMATED ELECTRICITY CO.LTD",
        "AMTL.NS": "Advance Metering Technology Limited",
        "ANKITMETAL.BO": "ANKIT METAL & POWER LTD.",
        "BAJAJELEC.BO": "BAJAJ ELECTRICALS LTD.",
        "BAROELE.BO": "BARODA ELECTRIC METERS LTD.",
        "BCP.BO": "B.C. POWER CONTROLS LTD",
        "BHEL.BO": "Bharat Heavy Electricals Ltd.",
        "BILPOWER-BE.NS": "BILPOWER LTD INR10(DEMAT)",
        "BILPOWER.NS": "BILPOWER LIMITED",
        "BILPOWER.BO": "BILPOWER LTD.",
        "BIRLAPOWER-BZ.NS": "BIRLA POWER SOL. LTD",
        "BIRLAPOWER.BO": "Birla Power Solutions Limited",
        "CLASELE.BO": "CLASSIC ELECTRICALS LTD.",
        "CROMPGREAV.BO": "CG POWER AND INDUSTRIAL SOLNS L",
        "CROMPGREAV.NS": "CG Power and Industrial Solutions Limited",
        "DIAPOWER.BO": "DIAMOND POWER INFRASTRUCTURE L",
        "DPSCLTD.NS": "India Power Corporation Limited",
        "ECGIL.BO": "ELECTRIC CONTROL GEAR (INDIA)",
        "EMPOWER.BO": "EMPOWER INDIA LTD.",
        "ENERGYDEV.NS": "Energy Development Company Limited",
        "EON.NS": "EON ELECTRIC LTD INR5",
        "EON.BO": "EON ELECTRIC LTD.",
        "FEDDERLOYD.BO": "FEDDERS ELECTRIC AND ENG LTD",
        "FEDDERLOYD.NS": "Fedders Electric and Engineering Limited",
        "GALADA.BO": "Galada Power And Telecommunication Limited",
        "GENUSPOWER.NS": "GENUS POWER INFRA INR1",
        "GENUSPOWER.BO": "GENUS POWER INFRASTRUCTURES LT",
        "GIPCL.BO": "Gujarat Industries Power Co. Ltd.",
        "GIPCL.NS": "Gujarat Industries Power Company Limited",
        "GPIL.NS": "GODAWARI POWER AND ISPAT LIMITE",
        "GPIL.BO": "Godawari Power & Ispat Ltd.",
        "GREENPOWER.NS": "ORIENT GREEN POWER INR10",
        "GREENPOWER.BO": "ORIENT GREEN POWER COMPANY LTD",
        "GREENPOWER.NS": "Orient Green Power Company Limited",
        "GVKPIL.NS": "GVK POWER & INFRASTRUCTURE LIMI",
        "GVKPIL.BO": "GVK Power & Infrastructure Limited",
        "HONDAPOWER.BO": "HONDA SIEL POWER PRODUCTS LTD.",
        "INDLMETER.BO": "IMP POWERS LTD.",
        "INDNIPPON.BO": "INDIA NIPPON ELECTRICALS LTD.",
        "INDOWIND.NS": "Indowind Energy Limited",
        "INDSILHYD.BO": "Indsil Hydro Power and Manganese Ltd.",
        "IPOWER.BO": "I Power Solutions India Ltd",
        "JINDALSTEL.BO": "JINDAL STEEL & POWER LTD.",
        "JPPOWER.BO": "Jaiprakash Power Ventures Limited",
        "JPPOWER6.BO": "JPPOWER6.BO",
        "JYOTISTRUC.NS": "Jyoti Structures Limited",
        "KALPATPOWR.BO": "KALPATARU POWER TRANSMISSION L",
        "KALPATPOWR.NS": "Kalpataru Power Transmission Limited",
        "KANIKAIN.BO": "Kanika Infrastructure & Power Ltd.",
        "KARMAENG.NS": "Karma Energy Limited",
        "KAYPOWR.BO": "Kay Power And Paper Limited",
        "KECL.NS": "KIRLOSKAR ELECTRIC COMPANY LIMI",
        "KECL.BO": "KIRLOSKAR ELECTRIC COMPANY LTD",
        "KHAITANELE.NS": "KHAITAN ELECTRICAL INR10",
        "KHAITANELE.BO": "KHAITAN ELECTRICALS LTD.",
        "KLKELEC.BO": "KLK Electrical Ltd",
        "KSK.NS": "KSK Energy Ventures Limited",
        "KULKPOWT.BO": "Kulkarni Power Tools Ltd.",
        "KUSUMEL.BO": "KUSAM ELECTRICAL INDUSTRIES LT",
        "LLOYDELENG.BO": "LEEL ELECTRICALS LIMITED",
        "LLOYDELENG.NS": "LEEL Electricals Limited",
        "MSPL.BO": "MSP STEEL & POWER LTD.",
        "NAGPI.BO": "Nagpur Power & Industries Ltd.",
        "NBVENTURES.NS": "Nava Bharat Ventures Limited",
        "NHPC.NS": "NHPC Limited",
        "POWERGRID.NS": "POWER GRID CORPORATION OF INDIA",
        "POWERGRID-IL.NS": "POWER GRID CORP INR10",
        "POWERGRID.BO": "Power Grid Corporation of India Limited",
        "POWERGRID.NS": "Power Grid Corporation of India Limited",
        "POWERGRID4.BO": "POWERGRID4.BO",
        "POWERMECH.NS": "POWER MECH PROJECT INR10",
        "POWERMECH.BO": "Power Mech Projects Limited",
        "POWERSOF.BO": "POWERSOFT GLOBAL SOLUTIONS LTD",
        "RATHIST.BO": "Rathi Steel and Power Ltd",
        "REILELEC.BO": "REIL ELECTRICALS INDIA LTD.",
        "RELINFRA.NS": "Reliance Infrastructure Limited",
        "RPOWER.BO": "Reliance Power Limited",
        "RPOWER4.BO": "RPOWER4.BO",
        "RTNPOWER.NS": "RATTANINDIA POWER INR10",
        "RTNPOWER.BO": "RATTANINDIA POWER LTD.",
        "RTNPOWER.NS": "RattanIndia Power Limited",
        "RTSPOWR.BO": "RTS Power Corporation Ltd.",
        "S&SPOWER.BO": "S&S POWER SWITCHGEAR LTD.",
        "SCHNEIDER.NS": "SCHNEIDER ELECTRIC INFRASTRUCTU",
        "SCHNEIDER.BO": "SCHNEIDER ELECTRIC INFRASTRUCT",
        "SEPOWER.NS": "S.E. POWER LIMITED",
        "SEPOWER.BO": "S.E. POWER LTD.",
        "SEPOWER.NS": "S. E. Power Limited",
        "SJVN.NS": "SJVN Limited",
        "STERPOW.BO": "STERLING POWERGENSYS LTD",
        "STERS.BO": "Sterling Powergensys Limited",
        "SURANAT&P.BO": "SURANA TELECOM AND POWER LIMIT",
        "SURYACHAKRA.BO": "Suryachakra Power Corporation Limited",
        "TATAPOWER.BO": "The Tata Power Company Limited",
        "THAES.BO": "Thana Electric Supply Company Ltd.",
        "TORNTPOWER.BO": "TORRENT POWER LTD.",
        "TORNTPOWER.NS": "Torrent Power Limited",
        "TORNTPOWER6.BO": "TORNTPOWER6.BO",
        "TOYAMAQ.BO": "TOYAMA ELECTRIC LTD.",
        "TRELCHE-B.BO": "TECIL CHEMICALS & HYDRO POWER",
        "TRNSPEN.BO": "TRANSPOWER ENGINEERING LTD.",
        "TUMUSEL.BO": "TUMUS ELECTRIC CORPORATION LTD",
        "VENUSPOWR.BO": "VENUS POWER VENTURES (INDIA) L",
        "VIKASHMET.BO": "VIKASH METAL & POWER LTD."
    },

    "Electronic Equipment": {
        "BAJAJELEC.NS": "Bajaj Electricals Limited",
        "BPL.NS": "BPL Limited",
        "BUTTERFLY.NS": "Butterfly Gandhimathi Appliances Limited",
        "KHAITANELE.NS": "Khaitan Electricals Limited",
        "MIRCELECTR.NS": "MIRC Electronics Limited",
        "NOESISIND.NS": "Noesis Industries Limited",
        "PGEL.NS": "PG Electroplast Limited",
        "PHOENIXLL.NS": "Phoenix Lamps Limited",
        "SALORAINTL.NS": "Salora International Limited",
        "SYMPHONY.NS": "Symphony Limited",
        "VALUEIND.NS": "Value Industries Limited",
        "VGUARD.NS": "V-Guard Industries Limited",
        "VIDEOIND.NS": "Videocon Industries Limited",
        "WHIRLPOOL.NS": "Whirlpool of India Limited"
    },

    "Electronics Wholesale": {
        "SHILPI.NS": "Shilpi Cable Technologies Limited"
    },

    "Entertainment - Diversified": {
        "ADLABS.BO": "Adlabs Entertainment Limited",
        "ADLABS.NS": "Adlabs Entertainment Limited",
        "ASIANFILMS.BO": "ASIAN FILMS PRODUCTION & DISTR",
        "BAGFILMS.NS": "B.A.G. Films and Media Limited",
        "BALAJITELE.BO": "Balaji Telefilms Ltd.",
        "BALAJITELE.NS": "Balaji Telefilms Limited",
        "CINEVISTA.NS": "Cinevista Limited",
        "CNEL.BO": "CHANNEL NINE ENTERTAINMENT LTD",
        "COSMOFILMS.BO": "Cosmo Films Limited",
        "CREATIVEYE.NS": "Creative Eye Limited",
        "CREATIVW.BO": "CREATIVE WORLD TELEFILMS LTD.",
        "DIVINEENT.BO": "DIVINE ENTERTAINMENT LTD",
        "DQE.NS": "DQ ENTERTAINMENT (INTERNATIONAL",
        "DQE.BO": "DQ Entertainment (International) Limited",
        "ENCASH.BO": "Encash Entertainment Limited",
        "ENIL.BO": "Entertainment Network (India) Ltd.",
        "EROSMEDIA.NS": "Eros International Media Limited",
        "FASTRAENT.BO": "Fast Track Entertainment Ltd.",
        "GLOBALFIL.BO": "GLOBAL FILMS & BROADCASTING LT",
        "GLORY.BO": "GLORY POLYFILMS LTD.",
        "GLXYENT.BO": "Galaxy Entertainment Corporation Limited",
        "GVFILM.BO": "GV Films Limited",
        "HINPHOT.BO": "HINDUSTAN PHOTO FILMS MFG.CO.L",
        "INOXLEISUR.NS": "Inox Leisure Limited",
        "JINDALPOLY.NS": "JINDAL POLY FILMS LIMITED",
        "JINDALPOLY.BO": "JINDAL POLY FILMS LTD.",
        "KSERASERA.NS": "KSS Limited",
        "MIDVAL.BO": "MIDVALLEY ENTERTAINMENT LTD.",
        "MTZPOLY.BO": "MTZ POLYFILMS LTD.",
        "MUKTAARTS.NS": "Mukta Arts Limited",
        "NAHARPOLY.NS": "NAHAR POLY FILMS LIMITED",
        "NAHARPOLY.BO": "NAHAR POLYFILMS LTD.",
        "PADMALAYAT.BO": "PADMALAYA TELEFILMS LTD.",
        "PBFL.BO": "P. B. Films Limited",
        "PFOCUS.NS": "Prime Focus Limited",
        "PNC.NS": "Pritish Nandy Communications Ltd",
        "POOJAENT.BO": "POOJA ENTERTAINMENT AND FILMS",
        "PVR.NS": "PVR Limited",
        "RADAAN.NS": "Radaan Mediaworks India Limited",
        "REGAL.BO": "Regal Entertainment & Consultants Ltd.",
        "SAREGAMA.NS": "Saregama India Limited",
        "SHEMAROO.BO": "SHEMAROO ENTERTAINMENT LIMITED",
        "SHEMAROO.NS": "Shemaroo Entertainment Limited",
        "TIPSINDLTD.NS": "Tips Industries Limited",
        "UFO.NS": "UFO MOVIEZ INDIA INR10",
        "UFO.BO": "UFO Moviez India Limited",
        "UFO.NS": "UFO Moviez India Limited",
        "VISIONCINE.BO": "VISION CINEMAS LTD.",
        "ZEEL.BO": "ZEE ENTERTAINMENT ENTERPRISES"
    },

    "Farm & Construction Machinery": {
        "ACE.NS": "Action Construction Equipment Limited",
        "ESCORTS.NS": "Escorts Limited",
        "GOVAI.BO": "GOOD VALUE IRRIGATION LTD.",
        "GUJAPOLLO.NS": "Gujarat Apollo Industries Limited",
        "HMT.NS": "HMT Limited",
        "JISLDVREQS.NS": "Jain Irrigation Systems Limited",
        "JISLJALEQS.NS": "JAIN IRRIGATION INR2",
        "JISLJALEQS.NS": "Jain Irrigation Systems Limited",
        "MOVILEX.BO": "MOVILEX IRRIGATION LTD.",
        "RAIPF.BO": "Raj Irrigation Pipes & Fittings Ltd.",
        "REVATHI.NS": "Revathi Equipment Limited",
        "RUNGTAIR.BO": "Rungta Irrigation Limited",
        "SANGHVIMOV.NS": "Sanghvi Movers Limited",
        "VSTTILLERS.BO": "V.S.T.TILLERS TRACTORS LTD.",
        "VSTTILLERS.NS": "V.S.T. Tillers Tractors Limited"
    },

    "Farm Products": {
        "AGRIMONY.BO": "AGRIMONY COMMODITIES LTD",
        "AGRODUTCH.NS": "Agro Dutch Industries Limited",
        "AMRAAGRI.BO": "Amraworld Agrico Ltd.",
        "ANANDAMRUB.NS": "The Anandam Rubber Company Limited",
        "ANDHRSUGAR.NS": "THE ANDHRA SUGARS LIMITED",
        "ANDHRSUGAR.BO": "ANDHRA SUGARS LTD.",
        "ASHOKCT.BO": "ASHOKA COTSEEDS LTD.",
        "ASIANTNE.BO": "Asian Tea & Exports Ltd.",
        "ASSAMCO.NS": "Assam Company India Limited",
        "BAJAJHIND.BO": "Bajaj Hindusthan Sugar Limited",
        "BANARISUG.BO": "BANNARI AMMAN SUGARS LTD.",
        "BANSTEA.BO": "BANSISONS TEA INDUSTRIES LTD.",
        "BBTC.NS": "The Bombay Burmah Trading Corporation, Limited",
        "CHOWGULSTM.BO": "CHOWGULE STEAMSHIPS LTD.",
        "COFFEEDAY.NS": "COFFEE DAY ENTERPR INR10",
        "COFFEEDAY.BO": "Coffee Day Enterprises Limited",
        "DALMIASUG.NS": "DALMIA BHARAT SUGAR AND INDUSTR",
        "DALMIASUG.BO": "DALMIA BHARAT SUGAR AND INDUST",
        "DHAMPURE.BO": "Dhampure Speciality Sugars Ltd.",
        "DHAMPURSUG.BO": "DHAMPUR SUGAR MILLS LTD.",
        "DHAMPURSUG.NS": "Dhampur Sugar Mills Limited",
        "DHAMSUGR.BO": "DHAMPUR SUGAR (KASHIPUR) LTD.",
        "DHARSUGAR.NS": "Dharani Sugars and Chemicals Limited",
        "DHUNTEAIND.BO": "Dhunseri Tea & Industries Ltd",
        "DIANATEA.BO": "Diana Tea Company Limited",
        "DTIL-BE.NS": "Dhunseri Tea & Ind. Ltd.",
        "DTIL.NS": "DHUNSERI TEA & IND INR10",
        "DTIL.NS": "DHUNSERI TEA & IND INR10",
        "DWARKESH-BE.NS": "DWARIKESH SUGAR IN INR10",
        "DWARKESH.NS": "DWARIKESH SUGAR INDUSTRIES LIMI",
        "DWARKESH.BO": "Dwarikesh Sugar Industries Limited",
        "EASTSUGIND.BO": "EASTERN SUGAR & INDUSTRIES LTD",
        "GAYATRI.BO": "Gayatri Sugars Ltd.",
        "GENERAAGRI.BO": "GENERA AGRI CORP LTD.",
        "GESHIPBBPH.BO": "GREATEAST*",
        "GIRDSGA.BO": "GIRDHARILAL SUGAR & ALLIED IND",
        "GREENFIRE.NS": "GREEN FIRE AGRI CO INR1",
        "GREENFIRE.BO": "GREEN FIRE AGRI COMMODITIES LT",
        "GWALSUG.BO": "GWALIOR SUGAR CO.LTD.",
        "HANSUGAR.BO": "SHREE HANUMAN SUGAR & INDUSTRI",
        "HANUMAN.BO": "HANUMAN TEA CO.LTD.",
        "HARRMALAYA.NS": "Harrisons Malayalam Limited",
        "HINDUST.BO": "HINDUSTAN AGRIGENETICS LTD.",
        "INDSUGA.BO": "INDIA SUGARS & REFINERIES LTD.",
        "JAMESWARREN.BO": "JAMES WARREN TEA LTD",
        "JAYSHREETEA.BO": "Jay Shree Tea & Industries Ltd.",
        "JAYSREETEA.NS": "JAYSHREE TEA INR5",
        "JAYSREETEA.NS": "JAYSHREE TEA INR5",
        "JOONKTOLL.BO": "Joonktollee Tea & Industries Limited",
        "KAKATCEM.BO": "KAKATIYA CEMENT SUGAR & INDUST",
        "KAMALAT.BO": "KAMALA TEA CO.LTD.",
        "KANCOTEA.BO": "KANCO TEA & INDUSTRIES LTD.",
        "KCPSUGIND.BO": "KCP Sugar & Industries Corp Ltd.",
        "KGL.NS": "Karuturi Global Limited",
        "KMSUGAR-BE.NS": "KM SUGAR MILLS LTD INR2",
        "KMSUGAR.NS": "KM SUGAR MILLS LTD INR2",
        "KMSUGAR.BO": "KM Sugar Mills Ltd.",
        "KSCL.NS": "Kaveri Seed Company Limited",
        "LEDOTEA.BO": "Ledo Tea Company Ltd.",
        "LONTE.BO": "Longview Tea Company Ltd.",
        "MAWANASUG.BO": "Mawana Sugars Limited",
        "MSL.BO": "Mangalam Seeds Limited",
        "MUKTA.BO": "Mukta Agriculture Limited",
        "NAGAAGRI.BO": "Nagarjuna Agrichem Limited",
        "NARSM.BO": "NARAINGARH SUGAR MILLS LTD.",
        "NKIND.NS": "N.K Industries Limited",
        "NORBTEAEXP-BE.NS": "NORBEN TEA &EXPORTS LTD",
        "NORBTEAEXP.BO": "NORBEN TEA & EXPORTS LTD.",
        "NORBTEAEXP.NS": "Norben Tea & Exports Ltd",
        "OMEAG.BO": "Omega Ag-Seeds (Punjab) Ltd.",
        "OUDHSUG.BO": "OUDH SUGAR MILLS LTD.",
        "PARRYSUGAR.NS": "PARRYS SUGAR INDUS INR10",
        "PARRYSUGAR.BO": "PARRYS SUGAR INDUSTRIES LTD.",
        "PERIATEA-BE.NS": "PERIATEA-BE.NS",
        "PERIATEA.NS": "Peria Karamalai Tea & Produce Co. Ltd.",
        "PICCASUG.BO": "Piccadily Sugar & Allied Industries Limited",
        "PKTEA-BE.NS": "The P K Tea Prod Co Ltd",
        "PKTEA.NS": "The Peria Karamalai Tea and Produce Company Limited",
        "POCHIRAJU.NS": "Pochiraju Industries Limited",
        "PONNIERODE.NS": "PONNI SUGARS ERODE INR10.00",
        "PONNIERODE.BO": "PONNI SUGARS (ERODE) LTD.",
        "PRUDMOULI.BO": "PRUDENTIAL SUGAR CORPORATION L",
        "RANASUG.BO": "Rana Sugars Ltd.",
        "RAVALSUGAR.BO": "RAVALGAON SUGAR FARM LTD.",
        "RENUKA.NS": "SHREE RENUKA SUGARS LIMITED",
        "RENUKA.BO": "Shree Renuka Sugars Limited",
        "RIGASUG.BO": "Riga Sugar Co. Ltd.",
        "RUCHINFRA.NS": "Ruchi Infrastructure Limited",
        "SAKHTISUG.NS": "SAKTHI SUGARS LIMITED",
        "SAKHTISUG.BO": "SAKTHI SUGARS LTD.",
        "SAKUMA.NS": "Sakuma Exports Limited",
        "SANWARIA.NS": "Sanwaria Agro Oils Limited",
        "SBECSUG.BO": "SBEC Sugar Limited",
        "SCINDIA.BO": "SCINDIA STEAM NAVIGATION CO.LT",
        "SHIVAGR.BO": "Shivagrico Implements Ltd.",
        "SIMBHALS.BO": "Simbhaoli Sugars Limited",
        "SIMBHSUGAR.NS": "SIMBHAOLI SUGARS LIMITED",
        "SITASHREE.NS": "Sita Shree Food Products Limited",
        "SKSUGAR.BO": "SAKTHISUGAR",
        "SMADL.BO": "Shri Mahalaxmi Agricultural De",
        "STEL.NS": "STEL Holdings Limited",
        "TATACOFFEE.BO": "Tata Coffee Ltd.",
        "TEAMLEASE.BO": "TeamLease Services Limited",
        "TEATIME.BO": "TEA TIME LTD.",
        "TERAI.BO": "Terai Tea Company Limited",
        "THIRUSUGAR.BO": "THIRU AROORAN SUGARS LTD.",
        "TYROON.BO": "Tyroon Tea Co. Ltd.",
        "UGARSUGAR-BE.NS": "UGAR SUGAR WORKS INR1",
        "UGARSUGAR.BO": "UGAR SUGAR WORKS LTD.",
        "UNITEDTEA.NS": "UNITED NILGIRI TEA INR10",
        "UPERGANGES.BO": "UPPER GANGES SUGAR & INDUSTRIE",
        "USHERAGRO.NS": "Usher Agro Limited",
        "UTTAMSUGAR.NS": "UTTAM SUGAR MILLS INR10",
        "UTTAMSUGAR.BO": "UTTAM SUGAR MILLS LTD.",
        "UTTAMSUGAR.NS": "Uttam Sugar Mills Limited",
        "VENUSUG.BO": "VENUS SUGAR LTD.",
        "WARRENTEA.BO": "WARREN TEA LTD."
    },

    "Financial Services": {
        "ABIRAFN.BO": "Abirami Financial Services India Ltd",
        "ACFSL.BO": "AMRAPALI CAPITAL AND FINANCE S",
        "ACTIONFI.BO": "Action Financial Services India Ltd",
        "ADMANUM.BO": "Ad-Manum Finance Ltd",
        "ALPSMOTOR.BO": "ALPS MOTOR FINANCE LTD",
        "AMARNATH.BO": "SRI AMARNATH FINANCE LIMITED",
        "ANJANIFIN.BO": "Anjani Finance Ltd.",
        "APPLEFIN.BO": "Apple Finance Limited",
        "ARAVALIS.BO": "Aravali Securities & Finance Ltd.",
        "ARMANFIN.BO": "Arman Financial Services Ltd",
        "ARYAMAN.BO": "Aryaman Financial Services Limited",
        "ASITCFIN.BO": "Asit C Mehta Financial Services Limited",
        "ATHENA.BO": "ATHENA FINANCIAL SERVICES LTD.",
        "AUTORIDFIN.BO": "AUTORIDERS FINANCE LTD.",
        "AVAILFC.BO": "Available Finance Ltd",
        "BAJFINANCE.BO": "BAJAJ FINANCE LIMITED",
        "BAJRFIN.BO": "BAJRANG FINANCE LTD.",
        "BANASFN.BO": "BANAS FINANCE LTD.",
        "BHARAT.BO": "Bharat Bhushan Finance & Commodity Brokers Ltd.",
        "BIRLACAP.BO": "Birla Capital & Financial Services Limited",
        "CAPMANFI.BO": "Capman Financials Ltd.",
        "CCFCL.BO": "CLASSIC GLOBAL FINANCE & CAPIT",
        "CEEJAY.BO": "Ceejay Finance Ltd.",
        "CIFCO.BO": "CIFCO FINANCE LTD.",
        "CINDRELL.BO": "Cindrella Financial Services Ltd",
        "CITIPOR.BO": "Citi Port Financial Services Limited",
        "CNSDSEC.BO": "CSL Finance Limited",
        "CONFINT.BO": "CONFIDENCE FINANCE AND TRADING",
        "CREDNFN.BO": "CREDENTIAL FINANCE LTD.",
        "CSLFINANCE.BO": "CSL Finance Limited",
        "CUBIFIN.BO": "Cubical Financial Services Ltd.",
        "CUPIDTR.BO": "Cupid Trades & Finance Ltd.",
        "DATABASE.BO": "DATABASE FINANCE LTD.",
        "DCMFINSERV.BO": "DCM FINANCIAL SERVICES LTD.",
        "DFL.BO": "Decillion Finance Ltd.",
        "DFLINFRA.BO": "DFL INFRASTRUCTURE FINANCE LTD",
        "DHARFIN.BO": "Dharani Finance Ltd.",
        "DHOOTIN.BO": "Dhoot Industrial Finance Ltd.",
        "DKARTAV.BO": "DEE KARTAVYA FINANCE LTD.",
        "EDELWEISS.NS": "EDELWEISS FINANCIAL SERVICES LI",
        "EDELWEISS.BO": "Edelweiss Financial Services Limited",
        "EFSLBBPH.BO": "Edelweiss Financial Services L",
        "EMKAY.BO": "EMKAY GLOBAL FINANCIAL SERVICE",
        "ENBETRD.BO": "ENBEE TRADE & FINANCE LTD.",
        "ESCORTSFIN.BO": "ESCORTS FINANCE LTD.",
        "EXPLICITFIN.BO": "Explicit Finance Limited",
        "FINANTECH.NS": "FINANCIAL TECHNOLOGIES (INDIA)",
        "FINKURVE.BO": "FINKURVE FINANCIAL SERVICES LT",
        "FIRFIN.BO": "First Financial Services Limited",
        "FIVEX.BO": "FIVE X FINANCE & INVESTMENT LT",
        "FLFININ.BO": "PL FINANCE & INVESTMENT LTD.",
        "FMEC.BO": "F MEC INTERNATIONAL FINANCIAL",
        "FORTUNEF.BO": "Fortune Financial Services (India) Limited",
        "FRONTFN.BO": "FRONTLINE FINANCIAL SERVICES L",
        "GALADAFIN.BO": "Galada Finance Limited",
        "GALAXCP.BO": "Galaxy Consolidated Finance Limited",
        "GANONTR.BO": "GANON TRADING FINANCE CO.LTD.",
        "GAZIFIN.BO": "GAZI FINANCIAL SERVICES & INVE",
        "GBFL.BO": "Goenka Business & Finance Limi",
        "GBLINFRA.BO": "GLOBAL INFRATECH & FINANCE LIM",
        "GEEFC.BO": "Geefcee Finance Limited",
        "GEOJITBNPP.BO": "GEOJIT BNP PARIBAS FINANCIAL S",
        "GEOJITBNPP.NS": "Geojit Financial Services Limited",
        "GFLFIN.BO": "GFL FINANCIALS INDIA LIMITED",
        "GILADAFINS.BO": "Gilada Finance & Investments L",
        "GLANCE.BO": "Glance Finance Ltd.",
        "GOLECHA.BO": "Golechha Global Finance Ltd.",
        "GREENCREST.BO": "GREENCREST FINANCIAL SERVICES",
        "GRUH.BO": "GRUH FINANCE LTD.",
        "GSBFIN.BO": "Gsb Finance Ltd",
        "GUJSTATFIN-BT.NS": "GUJARAT STATE FINANCIAL CORPORA",
        "GUJSTATFIN.BO": "GUJARAT STATE FINANCIAL CORPOR",
        "HARAFIN.BO": "HARYANA FINANCIAL CORPORATION",
        "HASTIFIN.BO": "Hasti Finance Ltd.",
        "IFINSER.BO": "INTERACTIVE FINANCIAL SERVICES",
        "IFSL.BO": "Integrated Financial Services Limited",
        "IMCFINA.BO": "IMC FINANCE LTD.",
        "INCFS.BO": "INCAP FINANCIAL SERVICES LTD.",
        "INDERGR.BO": "Indergiri Finance Ltd.",
        "INDOASIAF.BO": "Indo Asia Finance Limited",
        "INSTAF.BO": "INSTA FINANCE LIMITED",
        "INTEGFIN.BO": "INTEGRATED FINANCE COMPANY LTD",
        "INTERFAC.BO": "Interface Financial Services Limited",
        "INTRGLB.BO": "Inter Globe Finance Ltd.",
        "JJFINCOR.BO": "JJ Finance Corporation Ltd",
        "JMFINANCIL.NS": "JM FINANCIAL INR1",
        "JMFINANCIL.BO": "JM FINANCIAL LTD.",
        "JUMBFNL.BO": "JUMBO FINANCE LTD.",
        "KAILASH.BO": "Kailash Auto Finance Ltd",
        "KAPILRAJ.BO": "Kapil Raj Finance Ltd.",
        "KARAFIN.BO": "KARAN FINANCE LTD.",
        "KARNAVATI.BO": "Karnavati Finance Limited",
        "KENFIN.BO": "Ken Financial Services Ltd",
        "KIEVFIN.BO": "KIEV FINANCE LTD.",
        "KIFS.BO": "KIFS FINANCIAL SERVICES LTD.",
        "KJMCFIN.BO": "KJMC Financial Services Ltd.",
        "KOTHARIFIN.BO": "KOTHARI WORLD FINANCE LTD.",
        "KUBERFN.BO": "KUBER AUTO GENERAL FINANCE & L",
        "KUMPFIN.BO": "Kumbhat Financial Services Ltd.",
        "L&TFH.NS": "L&T FINANCE HOLDINGS LIMITED",
        "L&TFH.BO": "L&T FINANCE HOLDINGS LTD.",
        "LADDERUP.BO": "Ladderup Finance Limited",
        "LEADFIN.BO": "Lead Financial Services Ltd.",
        "LFIC.NS": "LAKSHMI FINANCE & INR10",
        "LIBORDFIN.BO": "LIBORD FINANCE LTD",
        "LIVERPO.BO": "LIVERPOOL FINANCE LTD.",
        "LKPFIN.BO": "LKP Finance Limited",
        "LKPFINABBPH.BO": "LKPFINANCE*",
        "LLOYDFIN.BO": "LLOYDS FINANCE LTD.",
        "LLOYDFIN.NS": "LLOYDS FINANCE INR10",
        "M&MFIN.BO": "MAHINDRA & MAHINDRA FINANCIAL",
        "MADHURC.BO": "Madhur Capital & Finance Limited",
        "MAFATLAFIN.BO": "MAFATLAL FINANCE CO.LTD.",
        "MAGANTR.BO": "MAGNANIMOUS TRADE & FINANCE LT",
        "MANAPPURAM.NS": "MANAPPURAM FINANCE LIMITED",
        "MANAPPURAM.BO": "MANAPPURAM FINANCE LTD.",
        "MANGIND.BO": "MANGALAM INDUSTRIAL FINANCE LT",
        "MANSIFIN.BO": "Mansi Finance (Chennai) Ltd.",
        "MARGOFIN.BO": "MARGO FINANCE LIMITED",
        "MARVEL.BO": "Marvel Capital & Finance (India) Ltd.",
        "MAX.BO": "Max Financial Services Limited",
        "MAX.NS": "Max Financial Services Limited",
        "MEHIF.BO": "Mehta Integrated Finance Limited",
        "MFSL.BO": "Max Financial Services Limited",
        "MICROSEC.NS": "MICROSEC FINANCIAL SERVICES LIM",
        "MINDAFIN.BO": "Minda Finance Limited",
        "MINOLTAF.BO": "MINOLTA FINANCE LTD.",
        "MISHKAFIN.BO": "MISHKA FINANCE AND TRADING LTD",
        "MNPLFIN.BO": "Manipal Finance Corp Ltd.",
        "MODFC.BO": "MODEL FINANCIAL CORPORATION LT",
        "MONGIPA.BO": "MOONGIPA CAPITAL FINANCE LTD.",
        "MORARKFI.BO": "Morarka Finance Limited",
        "MOTILALOFS.BO": "MOTILAL OSWAL FINANCIAL SERVIC",
        "MOTOGENFIN-BE.NS": "MOTOR & GENERAL FINANCE L",
        "MOTOGENFIN.BO": "MOTOR & GENERAL FINANCE LTD.",
        "MUKESHB.BO": "Mukesh Babu Financial Services Limited",
        "MUKUIND.BO": "MUKUNDA INDUSTRIAL FINANCE LTD",
        "MUNOTHFI.BO": "Munoth Financial Services Limited",
        "MUTHOOTFIN.BO": "MUTHOOT FINANCE LTD.",
        "NAHARCAP.BO": "Nahar Capital and Financial Services Limited",
        "NALINLEA.BO": "Nalin Lease Finance Ltd.",
        "NCCFIN.BO": "NCC Finance Limited",
        "NCLRESE.BO": "NCL Research and Financial Services Limited",
        "NFIL.BO": "Nishtha Finance And Investment",
        "NGRJFIN-B.BO": "NAGARJUNA FINANCE LTD.",
        "NIKKIGL.BO": "Nikki Global Finance Limited",
        "NPRFIN.BO": "Npr Finance Ltd.",
        "OFSS.NS": "ORACLE FINANCIAL SERVICES SOFTW",
        "OFSS.BO": "ORACLE FINANCIAL SERVICES SOFT",
        "OLYMTFI.BO": "OLYMPIC MANAGEMENT & FINANCIAL",
        "OPTIFIN.BO": "Optimus Finance Limited",
        "PARAGONF.BO": "Paragon Finance Ltd.",
        "PFC.NS": "POWER FINANCE CORPORATION LIMIT",
        "PFC.BO": "Power Finance Corporation Limited",
        "PFS.BO": "PTC INDIA FINANCIAL SERVICES L",
        "PLUSFIN.BO": "PLUS FINANCE LTD.",
        "PREMINT.BO": "PREMIUM INTERNATIONAL FINANCE",
        "PRESOFI.BO": "PREM SOMANI FINANCIAL SERVICES",
        "PRISMFN.BO": "PRISM FINANCE LTD.",
        "PROLINSO.BO": "PROLINE SOFTWARE & FINANCE LTD",
        "RAHILIN.BO": "RAHIL INVESTMENT & FINANCE LTD",
        "RAJATH.BO": "RAJATH FINANCE LIMITED",
        "RAUNAFI.BO": "RAUNAQ FINANCE LTD.",
        "RBGUPTA.BO": "R.B.GUPTA FINANCIALS LTD.",
        "RFSL.BO": "Richfield Financial Services L",
        "RISHABFIN.BO": "Rishab Financial Services Ltd",
        "ROSELABS.BO": "Roselabs Finance Limited",
        "RRFIN.BO": "RR Financial Consultants Limited",
        "RTFL.BO": "Real Touch Finance Limited",
        "SAHLIBHFI.BO": "Shalibhadra Finance Limited",
        "SAIJEEV.BO": "SAI JEEVADHARA FINANCE LIMITED",
        "SAINIK.BO": "Sainik Finance & Industries Ltd.",
        "SAKTHIFIN.BO": "SAKTHI FINANCE LTD.",
        "SAVFI.BO": "Savani Financials Ltd.",
        "SHRIRAMCIT.NS": "SHRIRAM CITY UNION FINANCE LIMI",
        "SHRIRAMCIT.BO": "SHRIRAM CITY UNION FINANCE LTD",
        "SICAPIT.BO": "SI CAPITAL & FINANCIAL SERVICE",
        "SIELFNS.BO": "Siel Financial Services Ltd.",
        "SKSMICRO.BO": "SKS MICROFINANCE LTD.",
        "SKSMICRO.NS": "Bharat Financial Inclusion Limited",
        "SODFC.BO": "Som Datt Finance Corp Ltd",
        "SREINFRA.BO": "SREI Infrastructure Finance Limited",
        "SRGSFL.BO": "S R G SECURITIES FINANCE LTD",
        "SRSFIN.BO": "SRS FINANCE LTD",
        "SRTRANSFI.NS": "Shriram Transport Finance Co. Ltd.",
        "SRTRANSFIN.BO": "SHRIRAM TRANSPORT FINANCE CO.L",
        "SSPNFIN.BO": "SSPN Finance Limited",
        "STERHFN.BO": "STERLING HOLIDAY FINANCIAL SER",
        "STRLGUA.BO": "STERLING GUARANTY & FINANCE LT",
        "SUCHITRA.BO": "Suchitra Finance & Trading Com",
        "SUNDARMFIN.NS": "SUNDARAM FINANCE LIMITED",
        "SUNDARMFIN.BO": "Sundaram Finance Limited",
        "SUNFI.BO": "SUNFLEX FINANCE & INVESTMENTS",
        "SURYAKR.BO": "SURYAKRIPA FINANCE LTD.",
        "TARCF.BO": "TARRIF CINE & FINANCE LTD.",
        "TCFCFINQ.BO": "TCFC Finance Ltd.",
        "TCIFINANCE.NS": "TCI FINANCE LTD INR10",
        "TCIFINANCE.BO": "TCI FINANCE LTD.",
        "TFCILTD.BO": "TOURISM FINANCE CORPORATION OF",
        "TFL.BO": "Transwarranty Finance Limited",
        "TFSL.BO": "Typhoon Financial Services Lim",
        "THIRDFIN.BO": "Thirdwave Financial Intermediaries Limited",
        "TOKYOFIN.BO": "Tokyo Finance Ltd.",
        "TRANSFIN.BO": "Trans Financial Resources Limited",
        "TRANSPEKF.BO": "Optimus Finance Limited",
        "TRCFIN.BO": "TRC Financial Services Ltd.",
        "TRIUMPIN.BO": "TRIUMPH INTERNATIONAL FINANCE",
        "UPASAFN.BO": "Upasana Finance Ltd",
        "UPSURGE.BO": "Upsurge Investment and Finance Limited",
        "USHAKIRA.BO": "Ushakiran Finance Limited",
        "VARAHI.BO": "VARAHI DIAMONDS & FINANCE LTD.",
        "VBDESAI.BO": "V. B. Desai Financial Services Limited",
        "VFL.BO": "VIJI FINANCE LTD",
        "VISAGAR.BO": "VISAGAR FINANCIAL SERVICES LTD",
        "VISHWAFIN.BO": "VISHWAMITRA FINANCIAL SERVICES",
        "VLSFINANCE.BO": "VLS FINANCE LTD.",
        "WALLFORT.BO": "Wallfort Financial Services Limited",
        "WILLIMFI.BO": "Williamson Financial Services Limited",
        "WSFIN.BO": "Wall Street Finance Ltd.",
        "YASTF.BO": "YASH TRADING & FINANCE LTD.",
        "ZGOLDHOL.BO": "SRI CHAKRA FINANCIAL SERVICES",
        "ZMILGFIN.BO": "MILGRAY FINANCE & INVESTMENT L",
        "ZSAMPKTR.BO": "SAMPARK TRADING & FINANCE LTD.",
        "ZSANCHTR.BO": "SANCHANA TRADING & FINANCE LTD",
        "ZSHERAPR.BO": "SHERATON PROPERTIES & FINANCE",
        "ZSIMCOTR.BO": "SIMCO TRADING & FINANCE CO.LTD",
        "ZSIYARPO.BO": "SIYARAM PODDAR FINANCE & TRADI",
        "ZSUBWAYF.BO": "Subway Finance & Investment Co., Ltd.",
        "ZWARDENC.BO": "WARDEN CONSTRUCTION & FINANCE"
    },

    "Food - Major Diversified": {
        "AAYUSH.BO": "Aayush Food And Herbs Limited",
        "ADFFOODS.NS": "ADF FOODS LIMITED",
        "ADFFOODS.BO": "ADF FOODS LTD.",
        "ADFFOODS.NS": "ADF Foods Limited",
        "AMISNFD.BO": "AMISON FOODS LTD.",
        "ASIFOOD.BO": "ASIAN FOOD PRODUCTS LTD.",
        "ATFL.NS": "Agro Tech Foods Limited",
        "BRITANNIA.NS": "Britannia Industries Limited",
        "CCL.NS": "CCL Products (India) Limited",
        "CHORDIA.BO": "Chordia Food Products Limited",
        "DAAWAT.BO": "LT Foods Limited",
        "DAAWAT.NS": "LT Foods Limited",
        "DFM.BO": "DFM Foods Limited",
        "EBFL.BO": "ESTEEM BIO ORGANIC FOOD PROCES",
        "EFPL.BO": "ECO FRIENDLY FOOD PROCESSING P",
        "ENKTEXFOOD.BO": "ENKAY TEXFOODS INDUSTRIES LTD.",
        "FARMAXIND.NS": "Farmax India Limited",
        "FLEXFO.BO": "Flex Foods Ltd.",
        "FOODSIN.BO": "Foods & Inns Ltd.",
        "FORFOOD.BO": "FORTUNE FOODS LTD.",
        "GAEL.NS": "Gujarat Ambuja Exports Limited",
        "GOKUL.NS": "Gokul Refoils & Solvent Ltd",
        "GOKULAGRO.NS": "Gokul Agro Resources Limited",
        "GOLDCOINHF.BO": "GOLD COIN HEALTH FOODS LTD",
        "GSKCONS.NS": "GlaxoSmithKline Consumer Healthcare Limited",
        "HATSUN.NS": "Hatsun Agro Product Limited",
        "HERITGFOOD.NS": "HERITAGE FOODS LTD INR10",
        "HERITGFOOD.BO": "Heritage Foods Limited",
        "HIMALFD.BO": "Himalchuli Food Products Limited",
        "HMGRFOD.BO": "HIMGIRI FOODS LTD.",
        "HNDFDS.BO": "Hindustan Foods Limited",
        "INDOASIAP.BO": "Indo-Asian Foods and Commodities Limited",
        "JRFOODS.BO": "JR Foods Ltd.",
        "JUBLFOOD.BO": "Jubilant FoodWorks Limited",
        "JVLAGRO.NS": "JVL Agro Industries Limited",
        "KMGMILK.BO": "KMG MILK FOOD LTD.",
        "KOHINOOR.NS": "KOHINOOR FOODS LIMITED",
        "KOHINOOR.BO": "Kohinoor Foods Ltd.",
        "KOHINOOR.NS": "Kohinoor Foods Limited",
        "KRBL.NS": "KRBL Limited",
        "KWALITY.NS": "Kwality Limited",
        "LANYARD.BO": "LANYARD FOODS LTD.",
        "MAHAANF.BO": "Mahaan Foods Limited",
        "MCLEODRUSS.NS": "McLeod Russel India Limited",
        "MILKSPL.BO": "MILK SPECIALITIES LTD.",
        "MISHTANN.BO": "Mishtann Foods Limited",
        "MLKFOOD.BO": "Milkfood Ltd.",
        "MLKPIL.BO": "MILK PARTNERS INDIA LIMITED",
        "NESTLEIND.NS": "Nestlé India Limited",
        "NHCFOODS.BO": "NHC FOODS LTD.",
        "NIMBUSFOO.BO": "Nimbus Foods Industries Ltd",
        "OVOBELE.BO": "OVOBEL FOODS LTD.",
        "PRABHAT.NS": "PRABHAT DAIRY LTD INR10",
        "PRABHAT.BO": "Prabhat Dairy Limited",
        "PRABHAT.NS": "Prabhat Dairy Limited",
        "PRESTIG.BO": "PRESTIGE FOODS LTD.",
        "RAASIENT.BO": "Anjani Foods Limited",
        "RAJOIL.NS": "Raj Oil Mills Limited",
        "RASOYPR.NS": "Rasoya Proteins Limited",
        "RCLFOODS.BO": "RCL FOODS LIMITED",
        "REIAGROLTD.NS": "REI Agro Limited",
        "RIVERDAL.BO": "RIVERDALE FOODS LTD.",
        "RMIFOOD.BO": "RMI FOODS LTD.",
        "ROSSELLIND.NS": "Rossell India Limited",
        "RUCHISOYA.NS": "Ruchi Soya Industries Limited",
        "SHAHFOOD.BO": "Shah Foods Limited",
        "SITASHREE-BE.NS": "SITA SHREE FOOD PR INR10",
        "SITASHREE.NS": "SITA SHREE FOOD PRODUCTS LIMITE",
        "SITASHREE.BO": "Sita Shree Food Products Ltd.",
        "SOURCENTRL.BO": "SOURCE NATURAL FOODS & HERBAL",
        "SPARKFD.BO": "SPARKLE FOODS LTD.",
        "SPECFOOD.BO": "Spectrum Foods Ltd.",
        "SUPDF.BO": "SUPERSTAR DISTILLERIES & FOODS",
        "SURFI.BO": "Suryo Foods & Industries Ltd",
        "TARAI.BO": "Tarai Foods Ltd",
        "TATACOFFEE.NS": "Tata Coffee Limited",
        "TATAGLOBAL.NS": "Tata Global Beverages Limited",
        "TEMPTFD.BO": "TEMPTATION FOODS LTD.",
        "TRANSFD.BO": "TRANSGLOBE FOODS LTD.",
        "VADIDAI.BO": "Vadilal Dairy International Ltd.",
        "VADILALIND.NS": "Vadilal Industries Limited",
        "VGPRFOO.BO": "VEGEPRO FOODS & FEEDS LTD.",
        "VIDHIDYE.NS": "Vidhi Specialty Food Ingredients Limited",
        "VIMALOIL.NS": "Vimal Oil & Foods Limited",
        "VINTAFD.BO": "VINTAGE FOODS & INDUSTRIES LTD"
    },

    "Food Wholesale": {
        "ANIKINDS.NS": "Anik Industries Limited",
        "HERITGFOOD.NS": "Heritage Foods Limited"
    },

    "Gas Utilities": {
        "ABCGAS.BO": "ABC Gas (International) Ltd.",
        "ALANGIND.BO": "Alang Industrial Gases Limited",
        "ALERPTR.BO": "ALERT PETROGAS LTD.",
        "BHAGGAS.BO": "Bhagawati Gas Ltd",
        "EASTERNGAS.BO": "Eastern Gases Limited",
        "ELLENBARR.BO": "Ellenbarrie Industrial Gases Ltd.",
        "EXPOGAS.BO": "Expo Gas Containers Ltd.",
        "GAGAN.BO": "Gagan Gases Limited",
        "GAIL.NS": "GAIL (India) Limited",
        "GSPL.NS": "Gujarat State Petronet Limited",
        "GUJGAS.BO": "Gujarat Gas Limited",
        "GUJGASLTD-BE.NS": "Gujarat Gas Limited",
        "GUJGASLTD.NS": "GUJARAT GAS LIMITE INR10 NEW",
        "GUJGASLTD.NS": "GUJARAT GAS LIMITE INR10 NEW",
        "GUJRATGAS.BO": "Gujarat Gas Company Limited",
        "GUJRATGAS6.BO": "GUJRATGAS6.BO",
        "IGL.BO": "Indraprastha Gas Limited",
        "IGL.NS": "Indraprastha Gas Limited",
        "MEGASOFT.NS": "MEGASOFT LIMITED",
        "MEGASOFT.BO": "Megasoft Ltd.",
        "RAJGASES.BO": "Rajasthan Gases Limited",
        "ZSOUTGAS.BO": "SOUTHERN GAS LTD."
    },

    "General Building Materials": {
        "ACC.NS": "ACC Limited",
        "AMBUJACEM.NS": "Ambuja Cements Limited",
        "ANDHRACEMT.NS": "Andhra Cements Limited",
        "AROGRANITE.NS": "Aro Granite Industries Limited",
        "ASIANTILES.NS": "Asian Granito India Limited",
        "BEARDSELL.NS": "Beardsell Limited",
        "BINANIIND.NS": "Edayar Zinc Limited",
        "BIRLACORPN.NS": "Birla Corporation Limited",
        "BURNPUR.NS": "Burnpur Cement Limited",
        "BVCL.NS": "Barak Valley Cements Limited",
        "CARBORUNIV.NS": "Carborundum Universal Limited",
        "CENTURYTEX.NS": "Century Textiles and Industries Limited",
        "CERA.NS": "Cera Sanitaryware Limited",
        "DALMIABHA.NS": "Dalmia Bharat Limited",
        "DECCANCE.NS": "Deccan Cements Limited",
        "ELECTCAST.NS": "Electrosteel Castings Limited",
        "EUROCERA.NS": "Euro Ceramics Limited",
        "EVERESTIND.NS": "Everest Industries Limited",
        "GRASIM.NS": "Grasim Industries Limited",
        "GREENPLY.NS": "Greenply Industries Limited",
        "GRINDWELL.NS": "Grindwell Norton Limited",
        "GSCLCEMENT.NS": "Gujarat Sidhee Cement Limited",
        "HEIDELBERG.NS": "HeidelbergCement India Limited",
        "HIL.NS": "HIL Limited",
        "HSIL.NS": "HSIL Limited",
        "IFGLREFRAC.NS": "IFGL Refractories Limited",
        "INDIACEM.NS": "The India Cements Limited",
        "JENSONICOL.NS": "Jenson & Nicholson (India) Limited",
        "JKCEMENT.NS": "J.K. Cement Limited",
        "JKLAKSHMI.NS": "JK Lakshmi Cement Limited",
        "KAJARIACER.NS": "Kajaria Ceramics Limited",
        "KAKATCEM.NS": "Kakatiya Cement Sugar and Industries Limited",
        "MADHAV.NS": "Madhav Marbles and Granites Limited",
        "MANGLMCEM.NS": "Mangalam Cement Limited",
        "MURUDCERA.NS": "Murudeshwar Ceramics Limited",
        "NCLIND.NS": "NCL Industries Limited",
        "NITCO.NS": "Nitco Limited",
        "OCL.NS": "OCL India Limited",
        "ORIENTALTL.NS": "Oriental Trimex Limited",
        "ORIENTBELL.NS": "Orient Bell Limited",
        "ORIENTCEM.NS": "Orient Cement Limited",
        "PRISMCEM.NS": "Prism Cement Limited",
        "RAMCOIND.NS": "Ramco Industries Limited",
        "REGENCERAM.NS": "Regency Ceramics Limited",
        "SANGHIIND.NS": "Sanghi Industries Limited",
        "SEZAL.NS": "Sejal Glass Limited",
        "SFCL.NS": "Star Ferro and Cement Limited",
        "SHREECEM.NS": "Shree Cement Limited",
        "SICAGEN.NS": "Sicagen India Limited",
        "SINTEX.NS": "Sintex Industries Limited",
        "SOMANYCERA.NS": "Somany Ceramics Limited",
        "ULTRACEMCO.NS": "UltraTech Cement Limited",
        "VISAKAIND.NS": "Visaka Industries Limited"
    },

    "General Contractors": {
        "A2ZINFRA.BO": "A2Z INFRA ENGINEERING LIMITED",
        "A2ZINFRA.NS": "A2Z Infra Engineering Limited",
        "AAKARENG.BO": "AAKAR ENGINEERING & MANUFACTUR",
        "ACE.BO": "Action Construction Equipment Ltd",
        "AHLUCONT.NS": "Ahluwalia Contracts (India) Limited",
        "AIAENG.BO": "AIA Engineering Ltd.",
        "ANNTHMS.BO": "ANANTHI CONSTRUCTIONS LTD.",
        "ANSALHSG.BO": "Ansal Housing & Construction Ltd.",
        "ARTSONEN.BO": "Artson Engineering Ltd.",
        "ASHOKA.NS": "Ashoka Buildcon Limited",
        "ATHCON.BO": "Athena Constructions Limited",
        "AUSTENG.BO": "Austin Engineering Company Limited",
        "AXISCADES.NS": "AXISCADES Engineering Technologies Limited",
        "BAFEG.BO": "BAFFIN ENGINEERING PROJECTS LT",
        "BCHL.BO": "BHANOT CONSTRUCTION & HOUSING",
        "BEPL.NS": "BHANSALI ENGINEERING POLYMERS L",
        "BEPL.BO": "Bhansali Engineering Polymers Ltd.",
        "BFUTILITIE.NS": "BF Utilities Limited",
        "BGRENERGY.NS": "BGR Energy Systems Limited",
        "BHAGEENG.BO": "BHAGHEERATHA ENGINEERING LTD.",
        "BLKASHYAP.NS": "B.L. Kashyap and Sons Limited",
        "BRADYM.BO": "Brady & Morris Engineering Company Limited",
        "BSLIMITED.NS": "BS Limited",
        "CANDC.NS": "C & C CONSTRUCTIONS LIMITED",
        "CANDC.BO": "C & C Constructions Limited",
        "CANDC.NS": "C & C Constructions Limited",
        "CCCL.BO": "Consolidated Construction Consortium Limited",
        "CCCL.NS": "Consolidated Construction Consortium Limited",
        "CONCON.BO": "CONTINENTAL CONSTRUCTION LTD.",
        "COROENGG.BO": "COROMANDEL ENGINEERING COMPANY",
        "COVENSP-B.BO": "COVENTRY SPRING & ENGINEERING",
        "CRIMSON.BO": "CRIMSON METAL ENGINEERING COMP",
        "ELECON.NS": "ELECON ENGINEERING INR2 (POST S",
        "ELECON.BO": "Elecon Engineering Company Limited",
        "ENGINERSIN.NS": "Engineers India Limited",
        "ERAINFRA.BO": "Era Infra Engineering Limited",
        "ERAINFRA.NS": "Era Infra Engineering Limited",
        "EXCEL.NS": "Excel Realty N Infra Limited",
        "GAMMONIND.NS": "Gammon India Limited",
        "GARNET.BO": "Garnet Construction Ltd.",
        "GAYAPROJ.NS": "Gayatri Projects Limited",
        "GCCL.BO": "GCCL CONSTRUCTION & REALITIES",
        "GISOLUTION-BE.NS": "GI ENGINEERING SOLUTIONS LTD IN",
        "GISOLUTION.NS": "GI ENGINEERING SOL INR10",
        "GISOLUTION.BO": "GI ENGINEERING SOLUTIONS LTD.",
        "GISOLUTION.NS": "GI Engineering Solutions Limited",
        "GTV.BO": "GTV Engineering Limited",
        "HCC.BO": "Hindustan Construction Company Limited",
        "HCC.NS": "Hindustan Construction Company Limited",
        "HINDDORROL.NS": "Hindustan Dorr-Oliver Limited",
        "IL&FSENGG.BO": "IL&FS ENGINEERING AND CONSTRUC",
        "IL&FSENGG.NS": "IL&FS Engineering and Construction Company Limited",
        "INDIANHUME.NS": "The Indian Hume Pipe Company Limited",
        "INTEGRAEN.BO": "INTEGRA ENGINEERING INDIA LTD.",
        "ISGEC.BO": "ISGEC HEAVY ENGINEERING LTD.",
        "ITDCEM.NS": "ITD Cementation India Limited",
        "IVRCLINFRA.NS": "IVRCL Limited",
        "JAIHINDPRO.NS": "Jaihind Projects Limited",
        "JKIL.NS": "J. Kumar Infraprojects Limited",
        "JMCPROJECT.NS": "JMC Projects (India) Limited",
        "JOGENG.BO": "JOG ENGINEERING LTD.",
        "JOSTS.BO": "Josts Engineering Company Ltd",
        "JPASSOCIAT.NS": "Jaiprakash Associates Limited",
        "KAMANWALA.BO": "Kamanwala Housing Construction Limited.",
        "KAUSHALYA.NS": "Kaushalya Infrastructure Development Corporation Limited",
        "KEDIACN.BO": "Kedia Construction Co., Ltd.",
        "KINETICENG.BO": "KINETIC ENGINEERING LTD.",
        "KLBRENG-B.BO": "Kilburn Engineering Limited",
        "KNRCON.BO": "KNR Constructions Limited.",
        "KNRCON.NS": "KNR Constructions Limited",
        "KRISHNAENG.NS": "KRISHNA ENGINEERING WORKS LTD.",
        "KRISHNAENG.BO": "KRISHNA ENGINEERING WORKS LTD.",
        "KRISHNAENG.NS": "KRISHNA ENGINEERING WORKS LTD.",
        "LABHCON.BO": "LABH CONSTRUCTION LTD.",
        "LOKHSG.BO": "Lok Housing & Constructions Ltd.",
        "LT.NS": "Larsen & Toubro Limited",
        "MADHUCON.NS": "Madhucon Projects Limited",
        "MALVICAE.BO": "MALVICA ENGINEERING LTD.",
        "MANINFRA.BO": "Man Infraconstruction Limited",
        "MANINFRA.NS": "Man Infraconstruction Limited",
        "MANJEERA.BO": "Manjeera Constructions Ltd.",
        "MBECL.BO": "MCNALLY BHARAT ENGINEERING COM",
        "MBECL.NS": "McNally Bharat Engineering Company Limited",
        "MBLINFRA.NS": "MBL Infrastructures Limited",
        "MUKANDENGG.NS": "Mukand Engineers Limited",
        "NAVBLDR.BO": "Navkar Builders Ltd.",
        "NBCC.NS": "NBCC (India) Limited",
        "NCC.NS": "NCC Limited",
        "NOIDATOLL.NS": "Noida Toll Bridge Company Limited",
        "OJASASSET.BO": "OJAS ASSET RECONSTRUCTION COMP",
        "OMMETALS.NS": "Om Metals Infraprojects Limited",
        "PATELENG.BO": "PATEL ENGINEERING LTD.",
        "PATELENG.NS": "Patel Engineering Limited",
        "PBAINFRA.NS": "PBA Infrastructure Limited",
        "PEPL.BO": "PEARL ENGINEERING POLYMERS LTD",
        "PETRONENGG.BO": "PETRON ENGINEERING CONSTRUCTIO",
        "PETRONENGG.NS": "Petron Engineering Construction Limited",
        "POWERMECH.NS": "Power Mech Projects Limited",
        "PRAJIND.NS": "Praj Industries Limited",
        "PRAKASHCON.NS": "Prakash Constrowell Limited",
        "PRATIBHA.NS": "Pratibha Industries Limited",
        "PUNJLLOYD.NS": "Punj Lloyd Limited",
        "PUROHITCON.BO": "Purohit Construction Limited",
        "PURVA.NS": "Puravankara Limited",
        "RAMKY.NS": "Ramky Infrastructure Limited",
        "RASANDIK.BO": "Rasandik Engineering Industries India Ltd.",
        "REMISIN.BO": "REMI SALES & ENGINEERING LTD.",
        "RIIL.NS": "Reliance Industrial Infrastructure Limited",
        "ROLCOEN.BO": "Rolcon Engineering Company Limited",
        "RPPINFRA.NS": "RPP Infra Projects Limited",
        "SADBHAV.BO": "Sadbhav Engineering, Ltd.",
        "SADBHAV.NS": "Sadbhav Engineering Limited",
        "SADBHIN.NS": "Sadbhav Infrastructure Project Limited",
        "SATELENG.BO": "Satellite Engineering Ltd.",
        "SHAHCON.BO": "SHAH CONSTRUCTION CO.LTD.",
        "SHAILY.BO": "Shaily Engineering Plastics Limited",
        "SHRIRAMEPC.NS": "Shriram EPC Limited",
        "SHUKUN.BO": "SHUKUN CONSTRUCTION LTD.",
        "SIMPLEX.NS": "Simplex Projects Limited",
        "SIMPLEXINF.NS": "Simplex Infrastructures Limited",
        "SKC.BO": "Sri Krishna Constructions (Ind",
        "SKIL.NS": "SKIL Infrastructure Limited",
        "SKIPPER.NS": "Skipper Limited",
        "SPMLINFRA.NS": "SPML Infra Limited",
        "SSFORMT.BO": "S.S. Forgings & Engineering Limited",
        "SUNILHITEC.NS": "Sunil Hitech Engineers Limited",
        "SUPRAJIT.NS": "SUPRAJIT ENGINEERING LIMITED",
        "SUPRAJIT.BO": "SUPRAJIT ENGINEERING LTD.",
        "SUPREMEINF.NS": "Supreme Infrastructure India Limited",
        "TALBROSENG.BO": "TALBROS ENGINEERING LIMITED",
        "TANTIACON.NS": "Tantia Constructions Limited",
        "TANTIACONS.NS": "TANTIA CONSTRUCTIONS LIMITED",
        "TANTIACONS.BO": "TANTIA CONSTRUCTIONS LTD.",
        "TANTIACONS.NS": "Tantia Constructions Limited",
        "TARMAT.NS": "Tarmat Limited",
        "TECHNO.NS": "Techno Electric & Engineering Company Limited",
        "TECHNOFAB.NS": "Technofab Engineering Limited",
        "TEXRAIL.BO": "TEXMACO RAIL & ENGINEERING LTD",
        "THEJO-SM.NS": "THEJO ENGINEERING INR10",
        "TRIVENI.BO": "TRIVENI ENGINEERING & INDUSTRI",
        "TVOLCON.BO": "TIVOLI CONSTRUCTION LTD.",
        "UBENGG-BZ.NS": "UB ENGINEERING LTD",
        "UBENGG.BO": "UB ENGINEERING LTD.",
        "UNITY.NS": "Unity Infraprojects Limited",
        "VALECHAENG.BO": "VALECHA ENGINEERING LTD.",
        "VALECHAENG.NS": "Valecha Engineering Limited",
        "VIJSHAN.BO": "Vijay Shanthi Builders Limited",
        "VIKSHEN.BO": "VIKSIT ENGINEERING LTD.",
        "VISWVIS.BO": "VISHVA VISHAL ENGINEERING LTD.",
        "VJLAXMIE.BO": "Veejay Lakshmi Engineering Works Limited",
        "VKSPL.NS": "VKS Projects Limited",
        "VOLTAS.NS": "Voltas Limited",
        "VORACON.BO": "VORA CONSTRUCTIONS LTD.",
        "WALCHANNAG.NS": "Walchandnagar Industries Limited",
        "WELPLACE.BO": "GENERIC ENGINEERING CONSTR&PROJ",
        "ZBHILENG.BO": "BHILAI ENGINEERING CORPORATION",
        "ZGOLKOND.BO": "GOLKONDA ENGINEERING ENTERPRIS",
        "ZNILKENG.BO": "NILKANTH ENGINEERING LTD.",
        "ZSNEHCON.BO": "SNEH CONSTRUCTION LTD."
    },

    "Gold": {
        "SHIRPUR-G.NS": "Shirpur Gold Refinery Limited"
    },

    "Grocery Stores": {
        "REISIXTEN.NS": "REI Six Ten Retail Limited"
    },

    "Heavy Construction": {
        "ADHBHUTIN.BO": "Adhbhut Infrastructure Ltd.",
        "AINFRA.BO": "A Infrastructure Limited",
        "ANANDPROJ.BO": "ANAND PROJECTS LTD",
        "ANNAINFRA.BO": "Anna Infrastructure Ltd",
        "ANUBHAV.BO": "Anubhav Infrastructure Limited",
        "ARAMUSK.BO": "ARAMUSK INFRASTRUCTURE INVESTM",
        "ARSSINFRA.BO": "ARSS Infrastructure Projects Limited",
        "ARSSINFRA.NS": "ARSS Infrastructure Projects Limited",
        "ARTEFACT.BO": "Artefact Projects Ltd",
        "ASAHINFRA.BO": "Asahi Infrastructure & Projects Ltd.",
        "ATLANTA.NS": "Atlanta Limited",
        "ATLINFRA.BO": "ATLANTA INFRASTRUCTURE AND FIN",
        "ATVPR.BO": "ATV Projects India, Ltd.",
        "AUSTRAL.BO": "Greenearth Resources and Projects Ltd",
        "BASILINF.BO": "Basil Infrastructure Projects Ltd.",
        "BIDL.BO": "BHAGYODAYA INFRASTRUCTURE DEVE",
        "BRAHMINFRA.BO": "BRAHMAPUTRA INFRASTRUCTURE LTD",
        "CRANEINFRA.BO": "Crane Infrastructure Limited",
        "DELINFRA.BO": "DELMA INFRASTRUCTURE LIMITED",
        "DIAMANT.BO": "DIAMANT INFRASTRUCTURE LIMITED",
        "ELDERPG.BO": "Elder Projects Ltd.",
        "EMAMIINFRA.BO": "EMAMI INFRASTRUCTURE LTD.",
        "EMPORIS.BO": "EMPORIS PROJECTS LIMITED",
        "EXELON.BO": "Exelon Infrastructure Ltd",
        "GAMMNINFRA.BO": "GAMMON INFRASTRUCTURE PROJECTS",
        "GAMMNINFRA.NS": "Gammon Infrastructure Projects Limited",
        "GAYAPROJ.BO": "Gayatri Projects Limited",
        "GCCLINP.BO": "GCCL INFRASTRUCTURE & PROJECTS",
        "GLOBALCA.BO": "Global Capital Market & Infrastructures Ltd",
        "GMRINFRA.NS": "GMR INFRASTRUCTURE LIMITED",
        "GMRINFRA.BO": "GMR Infrastructure Limited",
        "GMRINFRA.NS": "GMR Infrastructure Limited",
        "GPTINFRA.BO": "GPT INFRAPROJECTS LTD.",
        "GTLINFRA.BO": "GTL Infrastructure Ltd.",
        "HAZOOR.BO": "Hazoor Multi Projects Ltd",
        "HECINFRA-IT.NS": "HEC Infra Projects Ltd",
        "HECPROJECT-SM.NS": "HEC INFRA PROJECTS INR10",
        "IITLPROJ.BO": "IITL PROJECTS LIMITED",
        "IL&FSTRANS.NS": "IL&FS Transportation Networks Limited",
        "INDOPACIF.BO": "Indo Pacific Projects Limited",
        "INDOPACIFIC.BO": "INDO PACIFIC PROJECTS LIMITED",
        "IRB.NS": "IRB Infrastructure Developers Limited",
        "JAIHINDPRO.NS": "JAIHIND PROJECTS LIMITED",
        "JAIHINDPRO.BO": "JAIHIND PROJECTS LTD.",
        "JAINCO.BO": "Jainco Projects (India) Limited",
        "JKIL.BO": "J.Kumar Infraprojects Limited",
        "JMCPROJECT.BO": "JMC PROJECTS (INDIA) LTD.",
        "JPINFRATEC.NS": "Jaypee Infratech Limited",
        "JTAPARIA.BO": "J. TAPARIA PROJECTS LTD",
        "KAUSHALYA.NS": "KAUSHALYA INFRASTRUCTURE DEVELO",
        "KCLINFRA.BO": "KCL Infra Projects Limited",
        "MADHUCON.BO": "MADHUCON PROJECTS LTD.",
        "MAINFRA.BO": "Maruti Infrastructure Limited",
        "MAPLLEINF.BO": "MAPLLE INFRAPROJECTS LTD.",
        "MARGPROIN.BO": "Marg Projects And Infrastructure Ltd.",
        "MAXHEIGHTS.BO": "MAXHEIGHTS INFRASTRUCTURE LTD.",
        "MBLINFRA.NS": "MBL INFRASTRUCTURES LIMITED",
        "MBLINFRA.BO": "MBL Infrastructures Limited",
        "MEFCOM.BO": "Vishvas Projects Limited",
        "MEP.NS": "MEP INFRASTRUCTURE INR10",
        "MEP.NS": "MEP Infrastructure Developers Limited",
        "MMSINFRA.BO": "MMS INFRASTRUCTURE LTD",
        "NAKSHTRINF.BO": "NAKSHATRA INFRASTRUCTURE LTD.",
        "NEWINFRA.BO": "NEWTIME INFRASTRUCTURE LIMITED",
        "NILA.BO": "Nila Infrastructures Ltd",
        "NIMBSPROJ.BO": "NIMBUS PROJECTS LTD.",
        "NIVINFRA.BO": "NIVYAH INFRASTRUCTURE & TELECO",
        "NORTHPR.BO": "NORTHERN PROJECTS LTD.",
        "NUMUP.BO": "NUMERO UNO PROJECTS LTD.",
        "OCENINFR.BO": "OCEAN INFRASTRUCTURE LTD.",
        "OCTAVE.BO": "PERFECT-OCTAVE MEDIA PROJECTS",
        "OMMETALS.NS": "OM METALS INFRAPROJECTS LIMITED",
        "OMMETALS.BO": "OM METALS INFRAPROJECTS LTD.",
        "PBAINFRA.BO": "Pba Infrastructure Ltd.",
        "PITHMST.BO": "Nardhana Infrastructure Limited",
        "PNCINFRA.NS": "PNC Infratech Limited",
        "PRESTIGE-IL.NS": "PRESTIGE ESTATES PROJECTS LIMIT",
        "PRESTIGE.BO": "PRESTIGE ESTATES PROJECTS LTD.",
        "PSITINFRA.BO": "PS IT INFRASTRUCTURE & SERVICE",
        "PURVA.NS": "PURAVANKARA PROJECTS LIMITED",
        "PURVA.BO": "Puravankara Projects Limited",
        "RAJINFRA.BO": "RAJESWARI INFRASTRUCTURE LIMIT",
        "RAMKY.NS": "RAMKY INFRASTRUCTURE LIMITED",
        "RAMKY.BO": "RAMKY INFRASTRUCTURE LTD.",
        "RAMSONS.BO": "Ramsons Projects Limited",
        "RELINFRA.BO": "Reliance Infrastructure Ltd",
        "RIIL.BO": "Reliance Industrial Infrastructure Limited",
        "ROCPROJ.BO": "ROCKLINE PROJECT LTD.",
        "RPPINFRA.BO": "RPP INFRA PROJECTS LTD.",
        "RTNINFRA.BO": "RATTANINDIA INFRASTRUCTURE LTD",
        "RUCHINFRA-BE.NS": "RUCHI INFRASTRUCTURE LTD",
        "RUCHINFRA.BO": "RUCHI INFRASTRUCTURE LTD.",
        "SADBHIN.BO": "Sadbhav Infrastructure Project",
        "SANCIA.BO": "SANCIA GLOBAL INFRAPROJECTS LI",
        "SCANPRO.BO": "SCAN PROJECTS LTD.",
        "SEAGOLD.BO": "Sea Gold Infrastructure Limited",
        "SFPIL.BO": "SQUARE FOUR PROJECTS INDIA LIM",
        "SHREERAM.BO": "Shree Ram Urban Infrastructure, Ltd.",
        "SIMPLEX.BO": "Simplex Projects Ltd.",
        "SIMPLEXINF.BO": "SIMPLEX INFRASTRUCTURES LTD.",
        "SIPL.BO": "SHELTER INFRA PROJECTS LTD.",
        "SIPROJECTS.BO": "South India Projects Ltd.",
        "SIPTL.BO": "SHARANAM INFRAPROJECT AND TRAD",
        "SKIL-BE.NS": "SKIL INFRASTRUCTURE LTD.",
        "SKIL.BO": "SKIL Infrastructure Limited",
        "SOFTBPO.BO": "IDream Film Infrastructure Company Ltd",
        "SRSREAL.BO": "SRS REAL INFRASTRUCTURE LTD.",
        "STLSTRINF.BO": "Steel Strips Infrastructures Limited",
        "SUPREMEINF.BO": "Supreme Infrastructure India Ltd",
        "SWAGRUHA.BO": "SWAGRUHA INFRASTRUCTURE LTD.",
        "TARANG.BO": "TARANG PROJECTS & CONSULTANT L",
        "TEXINFRA.BO": "TEXMACO INFRASTRUCTURE & HOLDI",
        "TPROJECT.BO": "THIRANI PROJECTS LTD",
        "UNITY.NS": "UNITY INFRAPROJECTS LIMITED",
        "UNITY.BO": "Unity Infraprojects Limited",
        "VASINFRA.BO": "Vas Infrastructure Limited",
        "VKSPL.NS": "VKS PROJECTS LTD INR1",
        "VKSPL.BO": "VKS PROJECTS LTD.",
        "VSFPROJ.BO": "VSF Projects Limited",
        "YOGISUNG.BO": "Yogi Infra Projects Limited",
        "YURANUS.BO": "YURANUS INFRASTRUCTURE LTD"
    },

    "Home Furnishings & Fixtures": {
        "BLUESTARCO.NS": "Blue Star Limited",
        "JIKIND.NS": "JIK Industries Limited",
        "LAOPALA.NS": "La Opala RG Limited",
        "ORIENTPPR.NS": "Orient Paper & Industries Limited",
        "PILITA.NS": "PIL ITALICA LIFESTYLE LIMITED",
        "RUSHIL.NS": "Rushil Décor Limited",
        "TTKPRESTIG.NS": "TTK Prestige Limited"
    },

    "Hospitals": {
        "APOLLOHOSP.NS": "Apollo Hospitals Enterprise Limited",
        "FORTIS.NS": "Fortis Healthcare Limited",
        "HCG.NS": "HealthCare Global Enterprises Limited",
        "INDRAMEDCO.NS": "Indraprastha Medical Corporation Limited",
        "NH.NS": "Narayana Hrudayalaya Limited",
        "PTL.NS": "PTL Enterprises Limited"
    },

    "Independent Oil & Gas": {
        "HINDOILEXP.NS": "Hindustan Oil Exploration Company Limited",
        "OIL.NS": "Oil India Limited",
        "SELAN.NS": "Selan Exploration Technology Limited",
        "SVOGL.NS": "SVOGL Oil Gas and Energy Limited"
    },

    "Industrial Equipment Wholesale": {
        "LGBFORGE.NS": "LGB Forge Limited",
        "RKFORGE.NS": "Ramkrishna Forgings Limited",
        "UNIVCABLES.NS": "Universal Cables Limited"
    },

    "Industrial Metals & Minerals": {
        "20MICRONS.NS": "20 Microns Limited",
        "ABAN.BO": "ABAN OFFSHORE LTD.",
        "ADANIENT.NS": "Adani Enterprises Limited",
        "ADHUNIK.NS": "ADHUNIK METALIKS LIMITED",
        "ADHUNIK.BO": "Adhunik Metaliks Limited",
        "AHMEDFORG.NS": "Metalyst Forgings Limited",
        "AIML.BO": "ALLIANCE INTEGRATED METALIKS L",
        "AKASHDEEP.BO": "AKASHDEEP METAL INDUSTRIES LIM",
        "ALCOBMT-B.BO": "ALCOBEX METALS LTD.",
        "ALICON.BO": "ALICON CASTALLOY LIMITED",
        "ALKALI.NS": "ALKALI METALS LIMITED",
        "ALKALI.BO": "Alkali Metals Ltd.",
        "ALLMEPR.BO": "ALL METAL PROCESS INDUSTRIES L",
        "ALMONDZ.BO": "Avonmore Capital & Management Services Limited",
        "ALUMECO.BO": "Golkonda Aluminium Extrusions Limited",
        "ARCUTTIP.BO": "Arcuttipore Tea Co Ltd",
        "ASHAPURMIN.NS": "Ashapura Minechem Limited",
        "ASIANAL-B.BO": "ASIAN ALLOYS LTD.",
        "AUSTRAL.NS": "Greenearth Resources & Projects Limited",
        "AVONMORE.BO": "AVONMORE CAPITAL & MANAGEMENT",
        "BALASORE.BO": "Balasore Alloys Limited",
        "BFFL.BO": "Bangalore Fort Farms Limited",
        "BHAGWNME.BO": "Bhagwandas Metals Ltd.",
        "BHRKALM.BO": "Bhoruka Aluminium Limited",
        "BIMETAL.BO": "Bimetal Bearings Limited",
        "BMAL.BO": "BOTHRA METALS & ALLOYS LTD.",
        "BOMSS.BO": "Bombay Swadeshi Stores Ltd.",
        "COALINDIA.BO": "COAL INDIA LTD.",
        "COALINDIA.NS": "Coal India Limited",
        "COREEDUTEC6.BO": "COREEDUTEC6.BO",
        "DOLPHINOFF.NS": "DOLPHIN OFFSHORE ENTERPRISES (I",
        "DOLPHINOFF.BO": "DOLPHIN OFFSHORE ENTERPRISES (",
        "DRLCOME.BO": "LA TIM Metal & Industries Ltd.",
        "DUKEOFS.BO": "Duke Offshore Ltd",
        "EMETALSI.BO": "E-METALS INDIA LTD.",
        "ENNORE.BO": "Ennore Coke Limited",
        "ESSDEE.BO": "Ess Dee Aluminium Limited",
        "EXOTICCOAL.BO": "EXOTIC COAL LTD.",
        "FACORALL.BO": "Facor Alloys Ltd.",
        "FERROALL.BO": "Ferro Alloys Corp. Ltd.",
        "FOSCL.BO": "FUTURISTIC OFFSHORE SERVICES &",
        "GAL.NS": "GYSCOAL ALLOYS LIMITED",
        "GAL.BO": "GYSCOAL ALLOYS LTD.",
        "GALLANTT.NS": "GALLANTT METAL LIMITED",
        "GALLANTT.BO": "Gallantt Metal Ltd.",
        "GALORE.BO": "GALORE PRINTS INDUSTRIES LTD.",
        "GLOBOFFS.BO": "GLOBAL OFFSHORE SERVICES LTD.",
        "GMDCLTD.NS": "Gujarat Mineral Development Corporation Limited",
        "GMETCOAL.BO": "GUJARAT METALLIC COAL & COKE L",
        "GOLKONDA.BO": "Golkonda Aluminium Extrusions",
        "GTOFFSHORE.BO": "GOL OFFSHORE LTD.",
        "GUJNRECOKE.NS": "Gujarat NRE Coke Ltd.",
        "HARME.BO": "HARIYANA METALS LTD.",
        "HILTON.BO": "Hilton Metal Forging Limitied",
        "HINDALUMI.BO": "Hind Aluminium Industries Ltd",
        "HINDCOPPER.NS": "HINDUSTAN COPPER LIMITED",
        "HINDCOPPER.BO": "HINDUSTAN COPPER LTD.",
        "HINDZINC.NS": "HINDUSTAN ZINC LIMITED",
        "HINDZINC.BO": "Hindustan Zinc Ltd.",
        "HINDZINC.NS": "Hindustan Zinc Limited",
        "HINDZINC4.BO": "HINDZINC4.BO",
        "HISARMET.BO": "Hisar Metal Industries Ltd.",
        "IMFA.NS": "INDIAN METALS & FERRO ALLOYS LI",
        "IMFA.BO": "Indian Metals & Ferro Alloys Limited",
        "IMPEXFERRO.NS": "Impex Ferro Tech Limited",
        "INDWIRE-B.BO": "INDORE WIRE CO.LTD.",
        "JEYPORE.BO": "Jeypore Sugar Company Ltd.",
        "JEYPORE.NS": "Jeypore Sugar Company Ltd.",
        "JHAGCOP.BO": "JHAGADIA COPPER LTD.",
        "KAJARIR.BO": "KIC Metaliks Ltd.",
        "KENNAMET.BO": "Kennametal India Limited",
        "KORE.BO": "Kore Foods Limited",
        "KOTHARIPRO.NS": "Kothari Products Limited",
        "LATIMMETAL.BO": "La Tim Metal & Industries Limi",
        "MAANALU.BO": "MAAN ALUMINIUM LTD.",
        "MAITHANALL.BO": "MAITHAN ALLOYS LTD.",
        "MANAKALUCO-BE.NS": "Manak Aluminium Co. Ltd.",
        "MANAKALUCO.NS": "MANAKSIA ALUMINIUM INR1",
        "MANAKALUCO.NS": "MANAKSIA ALUMINIUM INR1",
        "MANAKCOAT-BE.NS": "Man Coat Metal & Ind Ltd",
        "MANGCHEFER.NS": "MANGALORE CHEMICALS & FERTILIZE",
        "MANGCHEFER.BO": "MANGALORE CHEMICALS & FERTILIZ",
        "MERCATOR.NS": "Mercator Limited",
        "MERMETL.BO": "Mercury Metals Limited",
        "METAI.BO": "METALMAN INDUSTRIES LTD.",
        "METALCO.BO": "Metal Coatings (india) Ltd",
        "METALFORGE.NS": "METALYST FORGINGS INR10",
        "METALFORGE.BO": "METALYST FORGINGS LIMITED",
        "METKORE.NS": "METKORE ALLOYS & INDUSTRIES LIM",
        "METKORE.BO": "METKORE ALLOYS & INDUSTRIES LT",
        "METKORE.NS": "Metkore Alloys & Industries Limited",
        "MEWATZI.BO": "Mewat Zinc Ltd.",
        "MMTC.NS": "MMTC Limited",
        "MNKALCOLTD.BO": "Manaksia Aluminium Company Ltd",
        "MNKCMILTD.BO": "Manaksia Coated Metals & Indus",
        "MODISNME.BO": "Modison Metals Ltd.",
        "MOIL.NS": "MOIL Limited",
        "MOREPENLAB.NS": "MOREPEN LABORATORI INR2",
        "MOREPENLAB.BO": "Morepen Laboratories Ltd.",
        "MRPL.NS": "MANGALORE REFINERY AND PETROCHE",
        "MRPL.BO": "Mangalore Refinery and Petrochemicals Limited",
        "MYSORPETRO.BO": "MYSORE PETRO CHEMICALS LTD.",
        "MYSPAPE.BO": "The Mysore Paper Mills Limited",
        "NATIONALUM.BO": "NATIONAL ALUMINIUM CO.LTD.",
        "NCOPPER-BE.NS": "NISSAN COPPER LTD INR10",
        "NCOPPER-BZ.NS": "NISSAN COPPER LIMITED",
        "NCOPPER.BO": "NISSAN COPPER LTD.",
        "NCOPPER.NS": "Nissan Copper Limited",
        "NDMETAL.BO": "ND Metal Industries Ltd",
        "NITINALOY.BO": "Nitin Alloys Global Ltd.",
        "OMMETALS6.BO": "OMMETALS6.BO",
        "ORISSAMINE.NS": "The Orissa Minerals Development Company Limited",
        "PADALPO.BO": "PADMANABH ALLOYS & POLYMERS LT",
        "PALCO.BO": "Palco Metals Limited",
        "PENNARALUM.BO": "PENNAR ALUMINIUM CO.LTD.",
        "PHILCORP.BO": "Kore Foods Limited",
        "PRADPME.BO": "Pradeep Metals Limited",
        "PRESHAMET.BO": "PRESHA METALLURGICAL LTD.",
        "RAJMINC.BO": "RAJENDRA MINING SPARES CO.LTD.",
        "RANJEEV.BO": "Ranjeev Alloys Ltd",
        "RATNAMANI.BO": "RATNAMANI METALS & TUBES LTD.",
        "RMMIL.NS": "Resurgere Mines & Minerals India Limited",
        "ROSEZIN.BO": "ROSE ZINC LTD.",
        "RUCHISTR.BO": "Ruchi Strips & Alloys Ltd.",
        "SACHEMT.BO": "Sacheta Metals Limited",
        "SHAHALLOYS-BE.NS": "SHAH ALLOYS INR10",
        "SHAHALLOYS.NS": "SHAH ALLOYS INR10",
        "SHAHALLOYS.BO": "SHAH ALLOYS LTD.",
        "SHAQUAK.BO": "SHANTANU SHEOREY AQUAKULT LTD.",
        "SHBAJRG.BO": "Shri Bajrang Alloys Ltd.",
        "SHBCLQ.BO": "Shivalik Bimetal Controls Limited",
        "SHNALUM.BO": "SHREE NARMADA ALUMINIUM INDUST",
        "SHPOMMT.BO": "SHREE POMANI METALS & ALLOYS L",
        "SHREMETAL.BO": "SHREE METALLOYS LTD.",
        "SIDVIME.BO": "SIDDHI VINAYAK METAL COMPANY L",
        "SILCAL.BO": "SILCAL METALLURGICAL LTD.",
        "SMPL.NS": "SPLENDID METAL PRO INR10",
        "SMPL.BO": "Splendid Metal Products Limite",
        "SRMCL.BO": "Sri Ramakrishna Mills (Coimbatore) Limited",
        "STCINDIA.NS": "The State Trading Corporation of India Limited",
        "STOREONE.NS": "STORE ONE RETAIL INR10",
        "STOREONE.BO": "Store One Retail India Ltd",
        "SUNZI.BO": "SUNRISE ZINC LTD.",
        "SURYODAL.BO": "SURYODAYA ALLO-METAL POWDERS L",
        "TATAMETALI.NS": "TATA METALIKS LIMITED",
        "TATAMETALI.BO": "Tata Metaliks Limited",
        "TENTIMETAL.BO": "Tentiwala Metal Products Limit",
        "UNIABEXAL.BO": "Uni Abex Alloy Products Ltd.",
        "UNIMETA.BO": "UNI-METAL ALLOYS LTD.",
        "UNISON.BO": "UNISON METALS LTD",
        "UNIVPRIM.BO": "Universal Prime Aluminium Ltd.",
        "VBCFERROQ.BO": "VBC Ferro Alloys Limited",
        "VEDL.NS": "Vedanta Limited",
        "WEIZFOREX.BO": "WEIZMANN FOREX LTD.",
        "XOINFO.BO": "Saral Mining Limited",
        "ZWINMOTR.BO": "WINMORE SILK MILLS LTD."
    },

    "Industrial Products": {
        "AADIIND.BO": "Aadi Industries Limited",
        "AARTIIND.NS": "AARTI INDUSTRIES LIMITED",
        "AARTIIND.BO": "AARTI INDUSTRIES LTD.",
        "ACCLAIM.BO": "ACCLAIM INDUSTRIES LIMITED",
        "ACKNIT.BO": "Acknit Industries Limited",
        "ADDIND.BO": "Addi Industries Limited",
        "ADHUNIKIND.BO": "ADHUNIK INDUSTRIES LTD",
        "ADVIK.BO": "ADVIK INDUSTRIES LIMITED",
        "AGARIND.NS": "AGARWAL INDUSTRIAL INR10",
        "AGARIND.BO": "Agarwal Industrial Corporation Ltd",
        "AGIOPAPER.BO": "Agio Paper & Industries Ltd",
        "AHIMSA-SI.NS": "AHIMSA INDUSTRIES INR10",
        "AHIMSA-SL.NS": "AHIMSA INDUSTRIES INR10",
        "AHIMSA-SM.NS": "AHIMSA INDUSTRIES INR10",
        "AHIMSA-SO.NS": "AHIMSA INDUSTRIES INR10",
        "AHIMSA-SP.NS": "AHIMSA INDUSTRIES INR10",
        "AHIMSA-SQ.NS": "AHIMSA INDUSTRIES INR10",
        "AHIMSA-ST.NS": "AHIMSA INDUSTRIES INR10",
        "AICHAMP.BO": "AI CHAMPDANY INDUSTRIES LTD.",
        "AIRL.BO": "Anubhav Industrial Resources L",
        "ALANSCOTT.BO": "Alan Scott Industries Ltd.",
        "ALOKTEXT.NS": "ALOK INDUSTRIES LIMITED",
        "ALOKTEXT.BO": "ALOK INDUSTRIES LTD.",
        "ALPININ-B.BO": "ALPINE INDUSTRIES LTD.",
        "ALPSINDUS.NS": "ALPS INDUSTRIES LIMITED",
        "ALPSINDUS.BO": "ALPS INDUSTRIES LTD.",
        "AMARDEE.BO": "Amradeep Industries Ltd",
        "AMBARPIL.BO": "Ambar Protein Industries Limit",
        "AMDIND.BO": "AMD INDUSTRIES LTD.",
        "AMFORG.BO": "Amforge Industries Limited",
        "AMRAPLIN.BO": "Amrapali Industries Ltd.",
        "ANARINDUS.BO": "ANAR INDUSTRIES LTD.",
        "ANGIND.NS": "ANG INDUSTRIES LTD INR10",
        "ANGIND.BO": "ANG INDUSTRIES LIMITED",
        "ANIKINDS-BE.NS": "ANIK INDUSTRIES INR10",
        "ANIKINDS.BO": "Anik Industries Limited",
        "ANSINDUS.BO": "ANS INDUSTRIES LTD",
        "APARINDS.BO": "APAR INDUSTRIES LTD.",
        "APCOTEXIND.NS": "APCOTEX INDUSTRIES LIMITED",
        "APCOTEXIND.BO": "APCOTEX INDUSTRIES LTD.",
        "APMIN.BO": "APM Industries",
        "ARCEEIN.BO": "Arcee Industries Ltd.",
        "ARCHIDPLY.BO": "Archidply Industries Limited",
        "ARENTERP.BO": "RAJDARSHAN INDUSTRIES LTD.",
        "AREXMIS.BO": "Arex Industries Ltd.",
        "ARHTIND.BO": "ARHAT INDUSTRIES LTD.",
        "ARIHANTIND.BO": "ARIHANT INDUSTRIES LTD.",
        "AROGRANITE.BO": "ARO GRANITE INDUSTRIES LTD.",
        "ASAHIIND.BO": "ASAHI INDUSTRIES LIMITED",
        "ASHCONIUL.BO": "ASHCO NIULAB INDUSTRIES LTD.",
        "ASIANVE.BO": "ASIAN VEGPRO INDUSTRIES LTD.",
        "ASINSTR.BO": "ASEAN INDUSTRIAL STRUCTURES LT",
        "ASSOSTNB.BO": "Associated Stone Industries (Kotah) Ltd.",
        "AVIVA.BO": "Aviva Industries Limited",
        "AVNCPRN.BO": "AVON INDUSTRIES LTD.",
        "AXTEL.BO": "Axtel Industries Ltd",
        "BALAJIIND.BO": "BALAJI INDUSTRIAL CORPORATION",
        "BALKRISIND-BE.NS": "BALKRISHNA INDUSTRIES LTD",
        "BALKRISIND.NS": "BALKRISHNA INDUSTRIES LIMITED",
        "BALKRISIND.BO": "BALKRISHNA INDUSTRIES LTD.",
        "BALLARPUR.BO": "BALLARPUR INDUSTRIES LTD.",
        "BCL.BO": "BCL Industries and Infrastruct",
        "BDH.BO": "BDH Industries Ltd.",
        "BECKONIN.BO": "Beckons Industries Ltd.",
        "BEDMUTHA.NS": "BEDMUTHA INDUSTRIES LIMITED",
        "BEDMUTHA.BO": "BEDMUTHA INDUSTRIES LTD.",
        "BELAIND.BO": "BELAPUR INDUSTRIES LTD.",
        "BHAGERIA.BO": "Bhageria Industries Limited",
        "BHAGIL.BO": "Bhageria Industries Limited",
        "BHORIND.BO": "BHOR INDUSTRIES LTD.",
        "BHUTI.BO": "BHUVAN TRIPURA INDUSTRIES LTD.",
        "BILINDU.BO": "BIL INDUSTRIES LTD.",
        "BINANIIND.BO": "BINANI INDUSTRIES LTD.",
        "BKV.BO": "BKV Industries Ltd.",
        "BLACKROSE.BO": "Black Rose Industries Ltd",
        "BLJIGAL.BO": "BALAJI GALVANISING INDUSTRIES",
        "BLOIN.BO": "Bloom Industries Limited",
        "BLUECHIPT.BO": "Blue Chip Tex Industries Ltd",
        "BONINDL.BO": "Bonanza Industries Limited",
        "BRITANNIA.BO": "Britannia Industries Limited",
        "CARNATIN.BO": "Carnation Industries Limited",
        "CEETAIN.BO": "CEETA INDUSTRIES LTD.",
        "CENLUB.BO": "Cenlub Industries Limited",
        "CETHARI.BO": "CETHAR INDUSTRIES LTD.",
        "CHARMS.BO": "Charms Industries Ltd",
        "CHENFERRO.BO": "CHENNAI FERROUS INDUSTRIES LIM",
        "CHHATTIND.BO": "Chhattisgarh Industries Limited",
        "CHPLIND.BO": "CHPL Industries Ltd.",
        "CORDSCABLE.BO": "CORDS CABLE INDUSTRIES LTD.",
        "COSBOARD.BO": "Cosboard Industries Ltd.",
        "CTRNIND.BO": "CENTRON INDUSTRIAL ALLIANCE LT",
        "CYBELEIND.BO": "Cybele Industries Ltd",
        "DALMIAIN.BO": "DALMIA INDUSTRIES LTD.",
        "DAMOINDUS.BO": "DAMODAR INDUSTRIES LTD.",
        "DCMSRMIND.BO": "DCM SHRIRAM INDUSTRIES LTD.",
        "DEEPIND.BO": "Deep Industries Ltd",
        "DELTA.BO": "Delta Industrial Resources Lim",
        "DETRIND.BO": "DETROIT INDUSTRIES LTD.",
        "DEWRUBB-B.BO": "DEWAN RUBBER INDUSTRIES LTD.",
        "DHARI.BO": "DHARNENDRA INDUSTRIES LTD.",
        "DHOOTIND.BO": "Dhoot Industries Ltd.",
        "DILIGENT.BO": "DILIGENT INDUSTRIES LTD.",
        "DIVYAJYQ.BO": "Divya Jyoti Industries Ltd",
        "DOLLEX.BO": "Dollex Industries Ltd.",
        "DONEAR.NS": "DONEAR INDUSTRIES INR2",
        "DONEAR.BO": "Donear Industries Limited",
        "DRIND.BO": "D.R.INDUSTRIES LTD.",
        "DUNCANSLTD-BE.NS": "DUNCANS INDUSTRIES INR10",
        "DUNCANSLTD.NS": "DUNCANS INDUSTRIES INR10",
        "DUNCANSLTD.BO": "DUNCANS INDUSTRIES LTD.",
        "DUNCANSLTD.NS": "Duncans Industries Limited",
        "DYNAMIND.BO": "Dynamic Industries Ltd.",
        "DYNIDUS-B.BO": "DYNAVOX INDUSTRIES LTD.",
        "EASTSILK.BO": "Eastern Silk Industries Ltd.",
        "ECEIND.NS": "ECE INDUSTRIES LIMITED",
        "ECOBOAR.BO": "Ecoboard Industries, Ltd.",
        "EIDRELE.BO": "EIDER ELECTRONICS INDUSTRIES L",
        "ELANGO.BO": "Elango Industries Ltd.",
        "ELDEHSG.BO": "Eldeco Housing and Industries Limited",
        "ELEMARB.BO": "Elegant Marbles & Grani Industries Ltd.",
        "EMMBI.BO": "EMMBI INDUSTRIES LTD",
        "EMPIND.BO": "Empire Industries Limited",
        "EMTEXIND.BO": "EMTEX INDUSTRIES (I) LTD.",
        "ESTER.NS": "ESTER INDUSTRIES LIMITED",
        "ESTER.BO": "ESTER INDUSTRIES LTD.",
        "EUREKAI.BO": "Eureka Industries Ltd.",
        "EUROTEXIND.NS": "EUROTEX INDUSTRIES INR10",
        "EVEREADY.BO": "EVEREADY INDUSTRIES INDIA LTD.",
        "EVERESTIND.BO": "EVEREST INDUSTRIES LTD.",
        "EXCELINDUS.BO": "EXCEL INDUSTRIES LTD.",
        "EXIDEIND.NS": "EXIDE INDUSTRIES LIMITED",
        "EXIDEIND.BO": "Exide Industries Limited",
        "EXIDEIND6.BO": "EXIDE INDUSTRIES LTD",
        "FARRYIND.BO": "Farry Industries Limited",
        "FIEMIND.NS": "FIEM INDUSTRIES LIMITED",
        "FIEMIND.BO": "Fiem Industries Ltd.",
        "FINOLEXIND.BO": "Finolex Industries Limited",
        "FINPIPE.NS": "Finolex Industries Limited",
        "FIRSTWIN.BO": "First Winner Industries Limited",
        "FOCUSIRL.BO": "FOCUS INDUSTRIAL RESOURCES LTD",
        "GARLNIN.BO": "GARLON POLYFAB INDUSTRIES LTD.",
        "GARWAMAR.BO": "Garware Marine Industries Ltd.",
        "GBL.BO": "GBL INDUSTRIES LIMITED",
        "GEOLOGI.BO": "GEOLOGGING INDUSTRIES LTD.",
        "GJTAQFD.BO": "GUJARAT AQUA INDUSTRIES LTD.",
        "GLOBALI.BO": "GLOBAL INDUSTRIES LTD.",
        "GODREJIND.BO": "Godrej Industries Ltd.",
        "GODREJIND.NS": "Godrej Industries Limited",
        "GOMIND.BO": "GOM INDUSTRIES LTD.",
        "GORANIN.BO": "Gorani Industries Ltd",
        "GRASIM.NS": "GRASIM INDUSTRIES LIMITED",
        "GRASIM-IL.NS": "GRASIM INDUSTRIES INR2",
        "GRASIM.BO": "Grasim Industries Limited",
        "GRATEXI.BO": "Gratex Industries Limited",
        "GREENLAM-BE.NS": "Greenlam Industries Ltd.",
        "GREENPLY.BO": "Greenply Industries Limited",
        "GRNLAMIND.BO": "Greenlam Industries Ltd",
        "GRWESIN.BO": "GREAT WESTERN INDUSTRIES LTD.",
        "GTNIND.NS": "GTN Industries Limited",
        "GTNINDS.BO": "GTN Industries Limited",
        "GUJAPOLLO-.BO": "GUJARAT APOLLO INDUSTRIES LTD.",
        "GUJAPOLLO.BO": "GUJARAT APOLLO INDUSTRIES LTD.",
        "GUJCARB.BO": "Gujarat Carbon & Industries Ltd.",
        "GUJCRAFT.BO": "Gujarat Craft Industries Ltd.",
        "GUJRAFIA.BO": "Gujarat Raffia Industries Ltd.",
        "HARDCAS.BO": "Hardcastle & Waud Manufacturing Company Ltd",
        "HEMINDI.BO": "HEMAKUTA INDUSTRIAL INVESTMENT",
        "HIGHL.BO": "HIGHLAND INDUSTRIES LTD.",
        "HINDALCO.BO": "Hindalco Industries Ltd.",
        "HINDIND.BO": "Hind Industries Ltd",
        "HITKARIIN.BO": "HITKARI INDUSTRIES LTD.",
        "ICIL.BO": "INDO COUNT INDUSTRIES LTD.",
        "IFBIND.BO": "IFB Industries Ltd.",
        "IGLFXPL-B.BO": "INDO GULF INDUSTRIES LTD.",
        "IITL.NS": "INDUSTRIAL INVESTMENT TRUST LIM",
        "IITL.BO": "Industrial Investment Trust Limited",
        "INANI.BO": "Inani Marbles & Industries Limited",
        "INCORPI.BO": "INTERCORP INDUSTRIES LTD.",
        "INDPRUD.BO": "Industrial & Prudential Investment Company Ltd.",
        "INDRAIND.BO": "Indra Industries Ltd.",
        "INFRAIND.BO": "Infra Industries Ltd.",
        "INNOIND.BO": "INNOVENTIVE INDUSTRIES LTD.",
        "INNOIND.NS": "Innoventive Industries Limited",
        "ISPLIND.BO": "ISPL INDUSTRIES LTD.",
        "ITL.BO": "ITL Industries Limited",
        "JAGAJITIND.BO": "JAGATJIT INDUSTRIES LTD.",
        "JAIBALAJI.NS": "JAI BALAJI INDUSTRIES LIMITED",
        "JAIBALAJI.BO": "Jai Balaji Industries Ltd.",
        "JAIDIND.BO": "JAIDKA INDUSTRIES LTD.",
        "JAIMI.BO": "JAI MATA INDUSTRIES LTD.",
        "JAINMARMO.BO": "Jain Marmo Industries Ltd.",
        "JAIPAN.BO": "Jaipan Industries Ltd",
        "JASCH.BO": "Jasch Industries Ltd.",
        "JAYNECOIND.BO": "JAYASWAL NECO INDUSTRIES LTD.",
        "JBFIND.BO": "JBF Industries Limited",
        "JEMINDU.BO": "JEM INDUSTRIES LTD.",
        "JIKIND-BE.NS": "JIK INDUSTRIES INR10",
        "JIKIND.BO": "JIK INDUSTRIES LTD.",
        "JINDRILL.BO": "Jindal Drilling & Industries Limited",
        "JOLYPLS.BO": "Jolly Plastic Industries Ltd.",
        "JPTRLES.BO": "JUPITER INDUSTRIES & LEASING L",
        "JRIIIL.BO": "JRI INDUSTRIES & INFRASTRUCTUR",
        "JSLINDL.BO": "JSL INDUSTRIES LTD.",
        "JUBLINDS.BO": "JUBILANT INDUSTRIES LTD.",
        "KABSON.BO": "Kabsons Industries Limited",
        "KALPVIND.BO": "KALPAVRIKSHA INDUSTRIES LTD.",
        "KANANIIND.NS": "KANANI INDUSTRIES LIMITED",
        "KANANIIND.BO": "Kanani Industries Ltd",
        "KANELIND.BO": "KANEL INDUSTRIES LIMITED",
        "KARANWO.BO": "Manor Estates and Industries Limited",
        "KARMA.BO": "KARMA INDUSTRIES LTD.",
        "KAVITIND.BO": "KAVIT INDUSTRIES LIMITED",
        "KAYCEEI.BO": "Kaycee Industries Ltd.",
        "KEERTHI.BO": "Keerthi Industries Limited",
        "KEI.BO": "KEI INDUSTRIES LTD.",
        "KEMROCK.NS": "KEMROCK INDUSTRIES INR10",
        "KESORAMIND-BE.NS": "KESORAM INDUSTRIES INR10",
        "KESORAMIND-BZ.NS": "KESORAM INDUSTRIES LTD",
        "KESORAMIND.NS": "KESORAM INDUSTRIES LIMITED",
        "KESORAMIND.BO": "Kesoram Industries Ltd.",
        "KESWASY.BO": "KESWANI SYNTHETICS INDUSTRIES",
        "KEWIND.BO": "Kew Industries Ltd.",
        "KGNIND.BO": "KGN Industries Ltd.",
        "KHODIYAR.BO": "KHODIYAR INDUSTRIES LTD.",
        "KIRIINDUS.BO": "KIRI INDUSTRIES LTD.",
        "KIRLFER.BO": "Kirloskar Ferrous Industries Limited",
        "KIRLOSIND.NS": "KIRLOSKAR INDUSTRIES LIMITED",
        "KIRLOSIND.BO": "KIRLOSKAR INDUSTRIES LTD",
        "KITPLYIND-BZ.NS": "KITPLY INDUSTRIES LTD",
        "KKALPANAIND.BO": "KKALPANA INDUSTRIES (INDIA) LT",
        "KLIFESTYL.BO": "K-LIFESTYLE & INDUSTRIES LIMIT",
        "KOTIC.BO": "KOTHARI INDUSTRIAL CORPORATION",
        "KRIPIND.BO": "KRIPTOL INDUSTRIES LTD.",
        "KRITIIND.BO": "Kriti Industries (India) Ltd.",
        "KRYPTONQ.BO": "Krypton Industries Ltd.",
        "KSLIND.BO": "KSL and Industries Ltd",
        "KUMARWI.BO": "Kumar Wire Cloth Manufacturing Co. Ltd.",
        "KUNSTOFF.BO": "Kunststoffe Industries",
        "KUTCSAL.BO": "KUTCH SALT & ALLIED INDUSTRIES",
        "KUWERIN.BO": "Kuwer Industries Limited",
        "LANESEDA.BO": "LAN ESEDA INDUSTRIES LTD.",
        "LESHAIND.BO": "LESHA INDUSTRIES LTD.",
        "LINEARPO.BO": "Linear Industries Limited",
        "LINKH.BO": "LINKHOUSE INDUSTRIES LTD.",
        "LNIND.BO": "LN INDUSTRIES INDIA LTD.",
        "LSIND.BO": "LS INDUSTRIES LTD.",
        "LUMAXIND.NS": "LUMAX INDUSTRIES LIMITED",
        "LUMAXIND.BO": "Lumax Industries Limited",
        "LUXIND.NS": "LUX INDUSTRIES LTD INR2",
        "LUXIND.BO": "LUX Industries Limited",
        "MADHUDIN.BO": "Madhusudan Industries Ltd.",
        "MADHURIND.BO": "Madhur Industries Ltd",
        "MAFATIND.BO": "Mafatlal Industries Limited",
        "MAGIN.BO": "MAGAN INDUSTRIES LTD.",
        "MAGNSRB.BO": "MAGNUS RUBBER INDUSTRIES LTD.",
        "MAHANIN.BO": "Mahan Industries Ltd.",
        "MAHAVIRIND.BO": "MAHAVIR INDUSTRIES LIMITED",
        "MAISF.BO": "Archon Industries Limited",
        "MAJESIN.BO": "MAJESTIC INDUSTRIES LTD.",
        "MANAKINDLTD.BO": "Manaksia Industries Limited",
        "MANAKINDST-BE.NS": "Manaksia Industries Ltd",
        "MANDHANA.BO": "Mandhana Industries Limited",
        "MANINDS.NS": "MAN INDUSTRIES (INDIA) LIMITED",
        "MANINDS.BO": "MAN INDUSTRIES (INDIA) LTD.",
        "MANPAIN.BO": "MANSAROVER PAPER & INDUSTRIES",
        "MAPROIN.BO": "Mapro Industries Ltd.",
        "MARIN.BO": "MARVEL INDUSTRIES LTD.",
        "MARTELI.BO": "MARUTI TELSTAR INDUSTRIES LTD.",
        "MAVIIND.BO": "Mavi Industries Ltd",
        "MAXWELL.NS": "MAXWELL INDUSTRIES INR2",
        "MHMLIND.BO": "MH MILLS & INDUSTRIES LTD.",
        "MIDFIELD.BO": "MIDFIELD INDUSTRIES LTD.",
        "MIDINDIA.BO": "MID INDIA INDUSTRIES LTD.",
        "MIHIKA.BO": "Mihika Industries Ltd.",
        "MINALIND.BO": "MINAL INDUSTRIES LIMITED",
        "MINDAIND.NS": "MINDA INDUSTRIES LIMITED",
        "MINDAIND.BO": "MINDA INDUSTRIES LTD.",
        "MINDAIND.NS": "Minda Industries Limited",
        "MNIL.BO": "Mega Nirman & Industries Limit",
        "MODECEM.BO": "MODERN CEMENT INDUSTRIES LTD.",
        "MOHITE.BO": "MOHITE INDUSTRIES LIMITED",
        "MOHITIND.NS": "MOHIT INDUSTRIES INR10",
        "MOHITIND.BO": "Mohit Industries Limited",
        "MONNETIN.BO": "Monnet Industries Ltd",
        "MONTA.BO": "MONTARI INDUSTRIES LTD.",
        "MOONB.BO": "MOONBEAM INDUSTRIES LTD.",
        "MORINOV.BO": "MORINDA OVERSEAS INDUSTRIES LT",
        "MORYOIND.BO": "MORYO INDUSTRIES LTD.",
        "MOTMIND.BO": "MOTHER MIRA INDUSTRIES LTD.",
        "MOUNTSHIQ.BO": "Mount Shivalik Industries Ltd",
        "MRGNIND.BO": "MORGAN INDUSTRIES LTD.",
        "MSLIND.BO": "MSL INDUSTRIES LTD.",
        "MTZIND.BO": "MTZ INDUSTRIES LTD.",
        "MURLIIND.NS": "MURLI INDUSTRIES INR2",
        "MURLIIND.BO": "MURLI INDUSTRIES LTD.",
        "MURLIIND.NS": "Murli Industries Ltd.",
        "NAHARINDUS.BO": "NAHAR INDUSTRIAL ENTERPRISES L",
        "NARANGIN.BO": "NARANG INDUSTRIES LTD.",
        "NATFLASK.BO": "NATIONAL FLASK INDUSTRIES LTD.",
        "NATGENI.BO": "National General Industries Limited",
        "NATPLAS.BO": "National Plastic Industries Ltd.",
        "NATPLY.BO": "NATIONAL PLYWOOD INDUSTRIES LT",
        "NCLIND.NS": "NCL INDUSTRIES LIMITED",
        "NCLIND.BO": "NCL Industries Limited",
        "NEIL.BO": "Neil Industries Ltd.",
        "NGIND.BO": "N.G. Industries Limited",
        "NIBL-BE.NS": "NRB INDUSTRIAL BEA INR2",
        "NIBL.NS": "NRB INDUSTRIAL BEA INR2",
        "NIBL.BO": "NRB INDUSTRIAL BEARINGS LTD.",
        "NIMBUSI.BO": "NIMBUS INDUSTRIES LTD.",
        "NITINFIRE.BO": "Nitin Fire Protection Industries Limited",
        "NITININ.BO": "NITIN INDUSTRIES LTD.",
        "NKIND.BO": "NK Industries Ltd.",
        "NOESISIND.NS": "NOESIS INDUSTRIES INR10",
        "NOESISIND.BO": "NOESIS INDUSTRIES LIMITED",
        "NRAGRINDQ.BO": "NR Agarwal Industries Ltd",
        "NTCIND.BO": "NTC INDUSTRIES LTD.",
        "NVCMIND.BO": "NAVCOM INDUSTRIES LTD.",
        "OBIL.BO": "OCEANAA BIOTEK INDUSTRIES LTD",
        "OLYMPTX.BO": "Olympia Industries Ltd.",
        "OMNITEX.BO": "Omnitex Industries (India) Limited",
        "ORIENTPPR.NS": "ORIENT PAPER & INDUSTRIES LIMIT",
        "ORIENTPPR.BO": "ORIENT PAPER & INDUSTRIES LTD.",
        "ORINTIN.BO": "ORIENTAL INDUSTRIAL INVESTMENT",
        "OSIAIND.BO": "OSIAN INDUSTRIES LTD.",
        "OXFORDIN.BO": "Oxford Industries Ltd",
        "PACIFICI.BO": "Pacific Industries Limited",
        "PACT.BO": "Pact Industries Ltd.",
        "PADMAIND.BO": "Padmanabh Industries Ltd",
        "PAGEIND.BO": "Page Industries Limited",
        "PANAFIC.BO": "PANAFIC INDUSTRIALS LTD",
        "PANCM.BO": "Panyam Cements & Mineral Industries Ltd.",
        "PANIDPR.BO": "Panther Industrial Products Ltd",
        "PARTIND.BO": "Parth Industries Limited",
        "PDUMJEIND.BO": "PUDUMJEE INDUSTRIES LTD.",
        "PENIND.BO": "PENNAR INDUSTRIES LTD.",
        "PGIL.BO": "PEARL GLOBAL INDUSTRIES LIMITE",
        "PIDILITIND.BO": "Pidilite Industries Limited",
        "PIIND.BO": "P.I.INDUSTRIES LTD.",
        "POCHIRAJU.BO": "Pochiraju Industries Ltd.",
        "POLARIND.BO": "POLAR INDUSTRIES LTD.",
        "PRABHAVIN.BO": "Prabhav Industries Ltd.",
        "PRAJIND.BO": "Praj Industries Ltd.",
        "PRAKASH.NS": "PRAKASH INDUSTRIES LIMITED",
        "PRAKASH.BO": "PRAKASH INDUSTRIES LTD.",
        "PRATIBHA.NS": "PRATIBHA INDUSTRIES LIMITED",
        "PRATIBHA.BO": "Pratibha Industries Ltd.",
        "PREMRIN.BO": "PREMIER INDUSTRIES (INDIA) LTD",
        "PRETLEA.BO": "PRETTO LEATHER INDUSTRIES LTD.",
        "PRIMAIN.BO": "PRIMA INDUSTRIES LTD.",
        "PRIMIND.BO": "Prime Industries Ltd.",
        "PROTCHEM.BO": "PROTCHEM INDUSTRIES (INDIA) LT",
        "PRSRIND.BO": "PARASRAMPURIA INDUSTRIES LTD.",
        "PTCIL.BO": "PTC Industries Ltd.",
        "PUSHPIN.BO": "PUSHPSONS INDUSTRIES LTD.",
        "RADIXIND.BO": "RADIX INDUSTRIES (INDIA) LIMIT",
        "RAGHAVIN.BO": "RAGHAV INDUSTRIES LTD.",
        "RAIN.NS": "RAIN INDUSTRIES LT INR2",
        "RAIN.BO": "Rain Industries Limited",
        "RAJLXIN.BO": "RAJLAXMI INDUSTRIES LTD.",
        "RAJPACK.BO": "Raj Packaging Industries Ltd.",
        "RAJRAYON.BO": "RAJ RAYON INDUSTRIES LIMITED",
        "RAJTUBE.BO": "Rajasthan Tube Manufacturing Company Ltd",
        "RAJVIR.BO": "Rajvir Industries Ltd",
        "RAMCOIND.BO": "Ramco Industries Limited",
        "RAMSARUP.BO": "Ramsarup Industries Ltd.",
        "RATANGLI.BO": "RATAN GLITTER INDUSTRIES LTD.",
        "REFEX.NS": "REFEX INDUSTRIES L INR10",
        "REFEX.BO": "Refex Industries Limited",
        "RELCHEMQ.BO": "Reliance Chemotex Industries Limited",
        "RELIANCE.BO": "RELIANCE INDUSTRIES LTD.",
        "RELICAB.BO": "Relicab Cable Manufacturing Li",
        "REMSONSIN.NS": "Remsons Industries Limited",
        "REMSONSIND.BO": "REMSONS INDUSTRIES LTD.",
        "RESPONIND.BO": "Responsive Industries Limited",
        "RICHAIND.BO": "Richa Industries Ltd",
        "RIIL.NS": "RELIANCE INDUSTRIAL INFRASTRUCT",
        "RNBIND.BO": "RNB INDUSTRIES LTD.",
        "ROOFITIND.BO": "ROOFIT INDUSTRIES LTD.",
        "ROOPAIND.BO": "Roopa Industries Ltd.",
        "RPIL.BO": "Ritesh Properties and Industries Ltd.",
        "RUCHISOYA.BO": "Ruchi Soya Industries Limited",
        "SAB.BO": "SAB INDUSTRIES LIMITED",
        "SAFARIND.BO": "Safari Industries India Ltd.",
        "SAFFRON.BO": "SAFFRON INDUSTRIES LIMITED",
        "SAGRSLK.BO": "SAGAR SILK INDUSTRIES LTD.",
        "SAHYADRI.BO": "Sahyadri Industries Ltd",
        "SAINDUS.BO": "SAI INDUSTRIES LTD.",
        "SALGUTI.BO": "Salguti Industries Limited",
        "SAMINDUS.NS": "SAM Industries Limited",
        "SAMINDUS.BO": "SAM INDUSTRIES LTD.",
        "SAMINDUS.NS": "Sam Industries Ltd",
        "SANGHIIND.BO": "SANGHI INDUSTRIES LTD.",
        "SARDAPLY.BO": "Sarda Plywood Industries",
        "SARTHAKIND.NS": "Sarthak Industries Ltd",
        "SARTHAKIND.BO": "SARTHAK INDUSTRIES LTD.",
        "SARUPINDUS.BO": "SARUP INDUSTRIES LTD.",
        "SATIA.BO": "SATIA INDUSTRIES LIMITED",
        "SATINDLTD.BO": "Sat Industries Limited",
        "SAVERA.BO": "SAVERA INDUSTRIES LTD.",
        "SAVERA.NS": "Savera Industries Limited",
        "SCOPEIND.BO": "SCOPE INDUSTRIES (INDIA) LIMIT",
        "SELMCL.NS": "SEL MANUFACTURING COMPANY LIMIT",
        "SELMCL.BO": "SEL Manufacturing Company Limited",
        "SENBO.BO": "Senbo Industries Limited",
        "SERIND.BO": "Ser Industries Ltd",
        "SEVENHILL.BO": "SEVEN HILL INDUSTRIES LIMITED",
        "SEYAIND.BO": "SEYA INDUSTRIES LTD.",
        "SHALIWIR.BO": "Shalimar Wires Industries Ltd",
        "SHAMROIN.BO": "SHAMROCK INDUSTRIAL CO.LTD.",
        "SHARPIND.BO": "Sharp Industries Ltd.",
        "SHBENZO.BO": "SHREE BENZOPHEN INDUSTRIES LTD",
        "SHERVANI.BO": "Shervani Industrial Syndicate Ltd",
        "SHESHAINDS.BO": "SHESHADRI INDUSTRIES LIMITED",
        "SHINDL.BO": "SHARAT INDUSTRIES LTD.",
        "SHREEIN.BO": "SHREE INDUSTRIES LTD.",
        "SHREGRN.BO": "SHREEJI INDUSTRIES LTD.",
        "SHREYANIND.NS": "SHREYANS INDUSTRIES LIMITED",
        "SHREYANIND.BO": "SHREYANS INDUSTRIES LTD.",
        "SHRICON.BO": "Shricon Industries Ltd.",
        "SHRIGANG.BO": "SHRI GANG INDUSTRIES AND ALLIE",
        "SHRMFGC.BO": "Shree Manufacturing Company Limited",
        "SHRUBER.BO": "SHREE RUBBER INDUSTRIES LTD.",
        "SHVFERT.BO": "SFL INDUSTRIES LTD.",
        "SIEL.BO": "SUPERIOR INDUSTRIAL ENTERPRISE",
        "SIGNET.NS": "SIGNET INDUSTRIES INR1",
        "SIGNET.NS": "SIGNET INDUSTRIES INR1",
        "SIGNETIND.BO": "SIGNET INDUSTRIES LIMITED",
        "SIICL.BO": "Shreenath Industrial Investmen",
        "SIL.BO": "STANDARD INDUSTRIES LTD.",
        "SIMCOIN.BO": "SIMCO INDUSTRIES LTD.",
        "SINTEX.BO": "Sintex Industries Limited",
        "SIPIND.BO": "SIP Industries Ltd.",
        "SKPMIL.BO": "Shree Krishna Paper Mills & Industries Ltd.",
        "SKYIND.BO": "Sky Industries Limited",
        "SMILAX.BO": "SMILAX INDUSTRIES LIMITED",
        "SOMAPPR.BO": "Soma Papers and Industries Limited",
        "SOMPLAST.BO": "SOMPLAST LEATHER INDUSTRIES LT",
        "SOURCEIND.BO": "SOURCE INDUSTRIES (INDIA) LTD.",
        "SPECTRA.BO": "Spectra Industries Ltd.",
        "SPENTEX.BO": "Spentex Industries Limited",
        "SPLIL.NS": "SPL INDUSTRIES LTD INR10",
        "SPLIL.BO": "Spl Industries Ltd",
        "SRIKAND.BO": "SRI SKANDAN INDUSTRIES LTD.",
        "SRIKPRIND.BO": "SRI KPR INDUSTRIES LTD.",
        "SRIND.BO": "S R Industries Limited",
        "SRIVASAV.BO": "SRI VASAVI INDUSTRIES LTD.",
        "SRK.BO": "S R K INDUSTRIES LTD.",
        "SRNEDYE.BO": "SERENE INDUSTRIES LTD.",
        "SSIND-B1.BO": "S&S INDUSTRIES & ENTERPRISES L",
        "STOVACQ.BO": "Stovec Industries, Ltd.",
        "STURDY.BO": "Sturdy Industries Ltd",
        "STYLAMIND.BO": "STYLAM INDUSTRIES LIMITED",
        "SUDAI.BO": "Sudal Industries Limited",
        "SUDAR-BE.NS": "SUDAR INDUSTRIES L INR10",
        "SUDAR.BO": "SUDAR INDUSTRIES LTD.",
        "SUDIN.BO": "Sudev Industries Ltd.",
        "SUDTIND-B.BO": "Suditi Industries Ltd.",
        "SUJANAUNI.BO": "SUJANA UNIVERSAL INDUSTRIES LT",
        "SUMEETINDS.NS": "SUMEET INDUSTRIES INR10",
        "SUMEETINDS.BO": "SUMEET INDUSTRIES LTD.",
        "SUMERUIND.BO": "Sumeru Industries Ltd.",
        "SUNCITY.BO": "SUNCITY INDUSTRIES LTD.",
        "SUNILTX.BO": "Sunil Industries Limited",
        "SUNRINV.BO": "SUNRISE INDUSTRIAL TRADERS LTD",
        "SUPERTEX.BO": "Supertex Industries Ltd.",
        "SUPREMEIND.NS": "SUPREME INDUSTRIES INR2",
        "SUPREMEIND.BO": "The Supreme Industries Limited",
        "SURANAIND-BE.NS": "SURANA INDUSTRIES INR10",
        "SURANAIND.BO": "SURANA INDUSTRIES LTD.",
        "SURBHIN.BO": "SURBHI INDUSTRIES LTD.",
        "SURINDL.BO": "SURYA INDUSTRIAL CORPORATION L",
        "SURJIND.BO": "SURAJ INDUSTRIES LTD.",
        "SWADEIN.BO": "Swadeshi Industries & Leasing Ltd.",
        "SYBLY.BO": "Sybly Industries Ltd.",
        "TAIIND.BO": "Tai Industries Limited",
        "TANFACIND.BO": "TANFAC INDUSTRIES LTD.",
        "TCIIND.BO": "TCI Industries Ltd.",
        "TEXELIN.BO": "TEXEL INDUSTRIES LTD.",
        "TEXPI.BO": "Texplast Industries Ltd.",
        "TI.BO": "TILAKNAGAR INDUSTRIES LTD.",
        "TIPSINDLTD.NS": "TIPS INDUSTRIES LIMITED",
        "TIPSINDLTD.BO": "TIPS INDUSTRIES LTD.",
        "TIRIN.BO": "Tirupati Industries (India) Limited",
        "TRIJAL.BO": "Trijal Industries Limited",
        "TRISHAKT.BO": "Trishakti Electronics & Industries Ltd.",
        "TRPATFB.BO": "TIRUPATI FIBRES & INDUSTRIES L",
        "TSL.BO": "TSL Industries Limited",
        "TWINSTAR.BO": "Twinstar Industries Ltd.",
        "TYCHE.BO": "Tyche Industries Ltd",
        "UBEINDL.BO": "UBE INDUSTRIES LTD.",
        "UFMINDL.BO": "UFM INDUSTRIES LTD.",
        "UNIPLY.NS": "UNIPLY INDUSTRIES INR10",
        "UNIPLY.BO": "Uniply Industries Ltd.",
        "UNIROYAL.BO": "Uniroyal Industries Limited",
        "UNOINDL.BO": "UNNO INDUSTRIES LTD.",
        "UNTTEMI.BO": "United Leasing & Industries Ltd",
        "UTLINDS.BO": "UTL INDUSTRIES LIMITED",
        "VADILALIND.BO": "VADILAL INDUSTRIES LTD.",
        "VALSONQ.BO": "Valson Industries Ltd.",
        "VALUEIND.NS": "VALUE INDUSTRIES LIMITED",
        "VALUEIND.BO": "VALUE INDUSTRIES LTD.",
        "VAMA.BO": "Vama Industries Ltd.",
        "VARDHINDQ.BO": "Vardhman Industries Limited",
        "VARUN.BO": "Varun Industries Limited",
        "VASWANI-BE.NS": "VASWANI INDUSTRIES LTD INR10",
        "VASWANI.BO": "VASWANI INDUSTRIES LTD.",
        "VBCIND.BO": "VBC Industries Ltd.",
        "VBIND.BO": "V B INDUSTRIES LIMITED",
        "VERTICLIND.BO": "VERTICAL INDUSTRIES LTD",
        "VGUARD.BO": "V-Guard Industries Limited",
        "VHCLINDUS.BO": "VHCL INDUSTRIES LTD.",
        "VIAANINDUS.BO": "Viaan Industries Limited",
        "VIDEOIND.NS": "VIDEOCON INDUSTRIES LIMITED",
        "VIDEOIND.BO": "VIDEOCON INDUSTRIES LTD.",
        "VIPIND.BO": "VIP Industries Limited",
        "VIRAT.BO": "Virat Industries Ltd",
        "VIRATCRA.BO": "Virat Crane Industries Ltd.",
        "VIRTIND.BO": "VIRTUAL INDUSTRIES LTD.",
        "VISAKAIND.BO": "VISAKA INDUSTRIES LTD.",
        "VIVIDIND.BO": "Vivid Global Industries Limited",
        "VMS.BO": "VMS INDUSTRIES LTD.",
        "VSTIND.BO": "VST INDUSTRIES LTD.",
        "VTXIND.BO": "VTX INDUSTRIES LIMITED",
        "VYAPAR.BO": "Vyapar Industries Ltd.",
        "WALCHANNAG.NS": "WALCHANDNAGAR INDUSTRIES LIMITE",
        "WALCHANNAG.BO": "WALCHANDNAGAR INDUSTRIES LTD.",
        "WERTERNIN.BO": "WESTERN INDUSTRIES LTD.",
        "WSI.NS": "WS Industries (India)",
        "WSIND.BO": "WS Industries (India)",
        "YKMIND.BO": "YKM INDUSTRIES LTD."
    },

    "Information Technology Services": {
        "3IINFOTECH.NS": "3i Infotech Limited",
        "7SEAS.BO": "7SEAS TECHNOLOGIES LTD",
        "7TEC.BO": "Saven Technologies Limited",
        "ABLBIO.BO": "ABL Bio-Technologies Ltd.",
        "ACCELYA.NS": "Accelya Kale Solutions Limited",
        "ACCENTECH.BO": "Accentia Technologies, Ltd.",
        "ACROPETAL-BE.NS": "ACROPETAL TECHNOLO INR10",
        "ACROPETAL.NS": "ACROPETAL TECHNOLOGIES LIMITED",
        "ACROPETAL.BO": "ACROPETAL TECHNOLOGIES LTD.",
        "ACROPETAL.NS": "Acropetal Technologies Limited",
        "ADORFO.BO": "Ador Fontech Ltd.",
        "ADSL.NS": "ALLIED DIGITAL SER INR5",
        "ADSL.BO": "Allied Digital Services Ltd.",
        "ADSL.NS": "Allied Digital Services Ltd",
        "ADVMULT.BO": "ADVANCE MULTITECH LTD.",
        "ADVPOWER.BO": "ADVANCE POWERINFRA TECH LIMITE",
        "AFL.NS": "Accel Frontline Limited",
        "AGRITECH-BE.NS": "Agri-Tech (India) Limited",
        "AGRITECH.NS": "AGRI-TECH (INDIA) INR10",
        "AGRITECH.BO": "AGRI- TECH (INDIA) LTD",
        "ALLSEC.NS": "ALLSEC TECHNOLOGIE INR10",
        "ALLSEC.BO": "Allsec Technologies Limited",
        "ALPHA.BO": "Alpha Hi-Tech Fuel Ltd.",
        "AMTEKINDI.NS": "Castex Technologies Limited",
        "AMTL.BO": "ADVANCE METERING TECHNOLOGY LT",
        "APEXINT.BO": "APEX INTERTECH LTD.",
        "APTECHBBPH.BO": "APTECHLTD*",
        "APTECHT.BO": "APTECH LTD.",
        "APTECHT6.BO": "APTECHT6.BO",
        "ARCOTECH.NS": "ARCOTECH LTD INR10",
        "ARCOTECH.BO": "Arcotech Ltd",
        "ARCPR.BO": "Arrow Greentech Limited",
        "ARROWCOAT.NS": "ARROW GREENTECH LI INR10",
        "ARROWCOAT.NS": "ARROW GREENTECH LI INR10",
        "ASMTEC.BO": "ASM Technologies Ltd.",
        "ASTRAL.BO": "Astral Poly Technik Limited",
        "ATCOM.BO": "ATCOM TECHNOLOGIES LTD.",
        "ATFL.NS": "AGRO TECH FOODS LIMITED",
        "ATFL.BO": "AGRO TECH FOODS LTD.",
        "ATHENAGLO.BO": "Athena Global Technologies Lim",
        "AURUMSOFT.BO": "AURUM SOFT SYSTEMS LIMITED",
        "AVANCE.BO": "Avance Technologies Limited",
        "AVINF.BO": "AVINASH INFORMATION TECHNOLOGI",
        "BALATECGL.BO": "Bala Techno Global Ltd.",
        "BALATECIN.BO": "Bala Techno Industries Limited .",
        "BALTE.BO": "Balurghat Technologies Ltd.",
        "BASANTGL.BO": "Basant Agro Tech (India) Limited",
        "BATHINAT.BO": "BATHINA TECHNOLOGIES (INDIA) L",
        "BGIL.BO": "Bgil Films & Technologies Limited",
        "BGRENERGY.NS": "BGR ENERGY SYSTEMS LIMITED",
        "BGRENERGY.BO": "BGR Energy Systems Limited",
        "BILENERGY.NS": "BIL ENERGY SYSTEMS INR1",
        "BILENERGY.BO": "BIL ENERGY SYSTEMS LTD.",
        "BINDALAGRO.NS": "OSWAL GREENTECH LI INR10",
        "BINDALAGRO.BO": "Oswal Greentech Limited",
        "BIRLAPREC.BO": "Birla Precision Technologies Ltd",
        "BIRMT.BO": "BIRMINGHAM THERMOTECH LTD.",
        "BIRSHLEDU.BO": "Birla Shloka Edutech Ltd",
        "BITL.BO": "BRONZE INFRA-TECH LTD.",
        "BLUECLOUDS.BO": "Blue Cloud Softech Solutions L",
        "BOSTONBIO.BO": "BOSTON BIO SYSTEMS LTD.",
        "BTTL.BO": "Bhilwara Technical Textiles Ltd",
        "CAMSONBIO.BO": "Camson Bio Technologies Limited",
        "CAPRICORN.BO": "CAPRICORN SYSTEMS GLOBAL SOLUT",
        "CASTEXTECH-BE.NS": "CASTEX TECHNOLOGIES LTD.",
        "CASTEXTECH.NS": "CASTEX TECHNOLOGIE INR2",
        "CASTEXTECH.BO": "CASTEX TECHNOLOGIES LIMITED",
        "CASTRON.BO": "CASTRON TECHNOLOGIES LTD.",
        "CATECH.BO": "Cat Technologies Ltd.",
        "CENTERAC.BO": "CENTERAC TECHNOLOGIES LTD.",
        "CEREBRAINT.BO": "CEREBRA INTEGRATED TECHNOLOGIE",
        "CHEMCEL.BO": "CHEMCEL BIO-TECH LTD.",
        "CHEMTECH.BO": "CHEMTECH INDUSTRIAL VALVES LTD",
        "CIGNITI.BO": "CIGNITI TECHNOLOGIES LTD.",
        "CIGNITITEC.NS": "CIGNITI TECHNOLOGI INR10",
        "CIGNITITEC.NS": "CIGNITI TECHNOLOGI INR10",
        "COMFINTE.BO": "Comfort Intech Ltd",
        "COMMEXTECH.BO": "COMMEX TECHNOLOGY LIMITED",
        "COMPUDYNE.BO": "COMPUDYNE WINFOSYSTEMS LTD.",
        "COMPUTECH.BO": "COMPUTECH INTERNATIONAL LTD.",
        "COREEDUTEC-BZ.NS": "CORE EDUCATION & TECH LTD",
        "COREEDUTEC.NS": "CORE EDUCATION & TECHNOLOGIES L",
        "COREEDUTEC.BO": "CORE EDUCATION & TECHNOLOGIES",
        "COREEDUTEC.NS": "CORE Education and Technologies Limited",
        "CSIL.BO": "Circuit Systems India Ltd",
        "CSJTEC.BO": "CSJ TECHNOLOGIES LTD.",
        "CTE-BE.NS": "CAMBRIDGE TECH ENT INR10",
        "CTE.NS": "CAMBRIDGE TECHNOLOGY ENTERPRISE",
        "CTE.BO": "Cambridge Technology Enterprises Limited",
        "CTE.NS": "Cambridge Technology Enterprises Limited",
        "CURATECH.NS": "CURA TECHNOLOGIES INR10",
        "CURATECH.BO": "CURA TECHNOLOGIES LTD.",
        "CYBERTECH.NS": "CyberTech Systems and Software Limited",
        "CYIENT.NS": "Cyient Limited",
        "DANLAW.BO": "Danlaw Technologies India Limited",
        "DATAPRO.BO": "DATAPRO INFORMATION TECHNOLOGY",
        "DESIGNAU.BO": "DESIGN AUTO SYSTEMS LTD.",
        "DHANUKA.BO": "Dhanuka Agritech Ltd",
        "DHANUS.BO": "Dhanus Technologies Limited",
        "DIAMOND.BO": "DIAMOND INFOSYSTEMS LTD.",
        "DIGIMULT.BO": "DIGITAL MULTIFORMS LTD.",
        "DSSL.BO": "DYNACONS SYSTEMS & SOLUTIONS L",
        "DSSL.NS": "Dynacons Systems & Solutions Limited",
        "DYNAMATECH.NS": "DYNAMATIC TECHNOLO INR10",
        "DYNAMATECH.BO": "DYNAMATIC TECHNOLOGIES LTD.",
        "DYNATECH-BE.NS": "DYNACONS TECHNOLOG INR1",
        "DYNATECH.NS": "DUCON INFRATECHNOL INR1",
        "DYNATECH.BO": "DUCON INFRATECHNOLOGIES LTD",
        "DYNATECH.NS": "Ducon Infratechnolgies Limited",
        "EASTBUILD.BO": "EAST BUILDTECH LTD.",
        "EDSERV.BO": "EDSERV SOFTSYSTEMS LTD.",
        "ELEFLOR.BO": "Elegant Floriculture & Agrotech (India) Limited",
        "ELNET.BO": "Elnet Technologies Ltd.",
        "EMEDTECH.BO": "EMED.COM TECHNOLOGIES LTD",
        "ENVCLEN.BO": "ENVIRO-CLEAN SYSTEMS LTD.",
        "EONOUR.BO": "EONOUR TECHNOLOGIES LTD.",
        "ERPSOFT.BO": "ERP Soft Systems Ltd",
        "FCSSOFT.NS": "FCS Software Solutions Limited",
        "FINANTECH.BO": "63 MOONS TECHNOLOGIES LTD",
        "FINANTECH6.BO": "FINANTECH6.BO",
        "FIRSTOBJ.BO": "Firstobject Technologies Ltd",
        "FLORENCE.BO": "FLORENCE INVESTECH LIMITED",
        "GEINDSYS.BO": "GEI Industrial Systems Ltd.",
        "GEMOIL.BO": "GEMMIA OILTECH (INDIA) LTD.",
        "GENESYS.NS": "Genesys International Corporation Limited",
        "GLOBT.BO": "GLOBAL INFRASTRUCTURE & TECHNO",
        "GLODYNE-BZ.NS": "GLODYNE TECHNOSERVE LTD.",
        "GLODYNE.BO": "Glodyne Technoserve Limited",
        "GLODYNE.NS": "Glodyne Technoserve Limited",
        "GOLDINFRA.NS": "GOLDSTONE INFRATECH LIMITED",
        "GOLDINFRA.BO": "Goldstone Infratech Ltd.",
        "GOLDTECH.NS": "GOLDSTONE TECHNOLOGIES LT",
        "GOLDTECH.BO": "Goldstone Technologies Ltd.",
        "GOLDTECH.NS": "Goldstone Technologies Limited",
        "GSS.NS": "GSS Infotech Limited",
        "GTCLM.BO": "GTCL MOBILE-COM TECHNOLOGY LTD",
        "GTEIT.BO": "G-Tech Info-Training Ltd.",
        "GTL.NS": "GTL Limited",
        "GUJMEDI.BO": "GUJARAT MEDITECH LTD.",
        "HARBORNE.BO": "HARBOR NETWORK SYSTEMS LTD.",
        "HARITASEAT.NS": "HARITA SEATING SYSTEMS LIMITED",
        "HARITASEAT.BO": "HARITA SEATING SYSTEMS LTD.",
        "HBLPOWER.BO": "HBL POWER SYSTEMS LTD.",
        "HCL-INSYS.NS": "HCL INFOSYSTEMS INR2",
        "HCL-INSYS.BO": "HCL INFOSYSTEMS LTD.",
        "HCLTECH.BO": "HCL Technologies Ltd.",
        "HCLTECH.NS": "HCL Technologies Limited",
        "HEALTHTECH.BO": "HEALTHFORE TECHNOLOGIES LTD.",
        "HELIOSMATH-BE.NS": "HELIOS & MATHINFTECH LTD.",
        "HELIOSMATH-BZ.NS": "HELIOS & MATHINFTECH LTD.",
        "HELIOSMATH.NS": "helios and matheson information technology limited",
        "HEXAWARE.NS": "HEXAWARE TECHNOLOGIES LIMITED",
        "HEXAWARE.BO": "Hexaware Technologies Limited",
        "HEXAWARE.NS": "Hexaware Technologies Limited",
        "HITECH-SM.NS": "HI TECH PIPES LTD INR10",
        "HITECHGEAR.BO": "The Hi-Tech Gears Ltd",
        "HITECHIJEW.BO": "HITECHI JEWELLERY INDUSTRIES L",
        "HITECHPLAS.BO": "HITECH CORPORATION LTD",
        "HITECHPLAS.NS": "Hitech Corporation Limited",
        "HOVS.NS": "HOV Services Limited",
        "HYPERSOFT.BO": "HYPERSOFT TECHNOLOGIES LIMITED",
        "IDISL.BO": "INTERGRATED DIGITAL INFO SERVI",
        "IKFTECH.BO": "IKF Technologies Ltd.",
        "IMPEXFERRO.BO": "IMPEX FERRO TECH LTD.",
        "INDOTECH.NS": "INDO TECH TRANSFORMERS LIMITED",
        "INDOTECH.BO": "Indo Tech Transformers Limited",
        "INDOVATION.BO": "INDOVATION TECHNOLOGIES LTD.",
        "INFINITE.NS": "Infinite Computer Solutions (India) Limited",
        "INFOBEANS-IT.NS": "InfoBeans Tech Ltd",
        "INFORTEC.BO": "Informed Technologies India Ltd",
        "INFRONICS.BO": "INFRONICS SYSTEMS LTD",
        "INFY.NS": "Infosys Limited",
        "INNOVTEC.BO": "Innovative Tech Pack Ltd.",
        "INTECH.BO": "Integrated Technologies Ltd",
        "INTEGHIT.BO": "Integrated Hitech Ltd.",
        "INTELLECT.NS": "Intellect Design Arena Limited",
        "INTENTECH.BO": "Intense Technologies Ltd.",
        "INTERDIGI.BO": "Interworld Digital Ltd.",
        "ISFT.BO": "Intrasoft Technologies Ltd.",
        "ITIL.BO": "INFORMATION TECHNOLOGIES (INDI",
        "IYKOTHITE.BO": "Iykot Hitech Toolroom Limited",
        "IZMO.NS": "IZMO Limited",
        "JARITEX.BO": "Kintech Renewables Limited",
        "JISLDVREQS.BO": "JAIN IRRIGATION SYSTEMS LTD.",
        "JISLJALEQS.BO": "JAIN IRRIGATION SYSTEMS LTD.",
        "JKAGRI.BO": "Florence Investech Limited",
        "JPINFRATEC.BO": "Jaypee Infratech Limited",
        "JSTL.BO": "Jeevan Scientific Technology L",
        "KAASHYAP.BO": "KAASHYAP TECHNOLOGIES LTD.",
        "KABRAEXTRU.BO": "KABRA EXTRUSIONTECHNIK LTD.",
        "KELENRG.BO": "Keltech Energies Limited",
        "KELLTONTEC.BO": "KELLTON TECH SOLUTIONS LTD.",
        "KERNEX.BO": "Kernex Microsystems India Ltd",
        "KINGFA.BO": "Kingfa Science & Technology (I",
        "KNDENGT.BO": "KND ENGINEERING TECHNOLOGIES L",
        "KOHINOORT.BO": "Kohinoor Techno Engineers Limited",
        "KPIT.BO": "KPIT TECHNOLOGIES LIMITED",
        "KPIT.NS": "KPIT Technologies Limited",
        "KRISOEL.BO": "KRISONS ELECTRONIC SYSTEMS LTD",
        "KUBERFL.BO": "KUBER FLORITECH LTD.",
        "LAKSELEC.BO": "Lakshmi Electrical Control Systems Ltd",
        "LIPPISYS.BO": "Lippi Systems Ltd.",
        "LITL.BO": "Lanco Infratech Limited",
        "LUMAXAUTO.BO": "LUMAX AUTOMOTIVE SYSTEMS LTD.",
        "LUMAXTECH.NS": "LUMAX AUTO TECHNOLOGIES LIMITED",
        "LUMAXTECH.BO": "Lumax Auto Technologies Limited",
        "LUMITECH.BO": "Luminaire Technologies Ltd.",
        "M3GLOBAL.BO": "NIYOGIN FINTECH LIMITED",
        "MAESTROM.BO": "Maestros Mediline Systems Ltd",
        "MANGASOF.BO": "Mangalya Soft-Tech Ltd.",
        "MANNA.BO": "MANNA GLASS-TECH INDUSTRIES LT",
        "MARSONS.BO": "Advance Powerinfra Tech Ltd",
        "MASL.BO": "MAX ALERT SYSTEMS LTD.",
        "MASTEK.NS": "Mastek Limited",
        "MAXIMAA.BO": "Maximaa Systems Limited",
        "MDHITCH.BO": "MADRAS HI-TECH CIRCUITS LTD.",
        "MELSTAR-BE.NS": "MELSTAR INFORMATION TECH",
        "MELSTAR.BO": "Melstar Information Technologies Ltd.",
        "MHLXMIRU.BO": "Mahalaxmi Rubtech Ltd",
        "MICROTECH.BO": "MICRO TECHNOLOGIES (INDIA) LTD",
        "MILLENCY.BO": "MILLENNIUM CYBERTECH LTD.",
        "MINDTREE.NS": "Mindtree Limited",
        "MIRCH.BO": "Mirch Technologies Ltd.",
        "MOLDTEK.BO": "Mold Tek Technologies Ltd",
        "MOSCHIP.BO": "MosChip Semiconductor Technology Limited",
        "MOTHERSUMI.BO": "Motherson Sumi Systems Ltd.",
        "MPFSL.BO": "MPF Systems Limited",
        "MPHASIS.NS": "MphasiS Limited",
        "MYMTECH.BO": "MYM TECHNOLOGIES LTD.",
        "NAGTECH.BO": "Nagarjuna Agri Tech Ltd",
        "NAISARG.BO": "NAISARGIK AGRITECH (INDIA) LTD",
        "NAMTECHELE.BO": "NAMTECH ELECTRONIC DEVICES LTD",
        "NARMP.BO": "Narmada Macplast Drip Irrigation Systems Limited",
        "NATPLASTI.BO": "National Plastic Technologies Ltd",
        "NAVALTC.BO": "NAVAL TECHNOPLAST INDUSTRIES L",
        "NEELKATEC.BO": "Neelkanth Technologies Ltd.",
        "NETVIS.BO": "NETVISION WEB TECHNOLOGIES LTD",
        "NETVISTAIT.BO": "NETVISTA INFORMATION TECHNOLOG",
        "NEXCEN.BO": "NEXCEN SOFTECH LTD.",
        "NEXUSCOMMO.BO": "Nexus Commodities & Technologi",
        "NGCT-BE.NS": "NORTHGATE COM TECH INR10",
        "NGCT.NS": "NORTHGATE COM TECH INR10",
        "NIITLTD.NS": "NIIT Limited",
        "NIITTECH.BO": "NIIT Technologies Limited",
        "NIITTECH.NS": "NIIT Technologies Limited",
        "NNTL.BO": "N2N TECHNOLOGIES LIMITED",
        "NOELA.BO": "NOEL AGRITECH LTD.",
        "NUCLEUS.NS": "Nucleus Software Exports Limited",
        "NUTECGLOB.BO": "Nutech Global Ltd.",
        "NUTECH.BO": "Nu Tech Corporate Services Ltd",
        "ODYSSEY.BO": "Odyssey Technologies Limited",
        "OFSTECH.BO": "OFS Technologies Limited",
        "OMEGAIN.BO": "Omega Interactive Technologies Limited",
        "OMNITECH.BO": "Omnitech Infosolutions Limited",
        "OMNITECH.NS": "Omnitech Infosolutions Ltd",
        "ONTRACK.BO": "Ontrack Systems Limited",
        "ONWARDTEC.BO": "ONWARD TECHNOLOGIES LTD.",
        "ONWARDTEC.NS": "Onward Technologies Limited",
        "OONE.BO": "OBJECTONE INFORMATION SYSTEMS",
        "OTML.BO": "ONESOURCE TECHMEDIA LTD.",
        "PACKTEC.BO": "PACKTECH INDUSTRIES LTD.",
        "PADMINIT.BO": "PADMINI TECHNOLOGIES LTD.",
        "PALRED.BO": "PALRED TECHNOLOGIES LIMITED",
        "PALRED.NS": "Palred Technologies Limited",
        "PALREDTECH-BE.NS": "Palred Technologies Ltd",
        "PALREDTECH.NS": "PALRED TECHNOLOGIE INR10",
        "PALREDTECH.NS": "PALRED TECHNOLOGIE INR10",
        "PALSOFT.BO": "Palsoft Infosystems Ltd.",
        "PANORAMUNI.NS": "Panoramic Universal Limited",
        "PCS.BO": "PCS Technology Limited",
        "PERSISTENT.BO": "Persistent Systems Limited",
        "PNCINFRA.NS": "PNC INFRATECH LTD INR2",
        "PNCINFRA.BO": "PNC Infratech Limited",
        "PNTASOL-B.BO": "PENTAFOUR SOLEC TECHNOLOGY LTD",
        "POLTC.BO": "Polygenta Technologies Limited",
        "PRESSURS.BO": "Pressure Sensitive Systems (India) Ltd.",
        "PRITHVISO.NS": "Prithvi Softech Limited",
        "PRITHVISOF.NS": "PRITHVI SOFTECH LTD INR10",
        "PROTODEV.BO": "Proto Developers & Technologies Limited",
        "QUANTBUILD.BO": "QUANTUM BUILD-TECH LTD",
        "QUANTDIA.BO": "Quantum Digital Vision India Ltd.",
        "QUEST.BO": "QUEST SOFTECH (INDIA) LTD",
        "QUICKHEAL.BO": "Quick Heal Technologies Limite",
        "QUICKHEAL.NS": "Quick Heal Technologies Limited",
        "QUINTEGRA.NS": "Quintegra Solutions Limited",
        "RACLGEAR.BO": "RACL Geartech Limited",
        "RAMCOSYS.BO": "Ramco Systems Limited",
        "RAMCOSYS.NS": "Ramco Systems Limited",
        "RASHELAG.BO": "Rashel Agrotech Limited",
        "RATHIGRA.BO": "Rathi Graphic Technologies Ltd.",
        "RAUNAQAU.BO": "RACL Geartech Limited",
        "RCIIND.BO": "RCI INDUSTRIES & TECHNOLOGIES",
        "RDEVCAB.BO": "Rishabhdev Technocable Limited",
        "REDEXPR.BO": "Redex Protech Ltd.",
        "REDINGTON.NS": "Redington (India) Limited",
        "RELICTEC.BO": "Relic Technologies Ltd.",
        "REMIELEK.BO": "REMI ELEKTROTECHNIK LIMITED",
        "RISHITECH.BO": "RISHI TECHTEX LTD.",
        "RJBIOTECH.BO": "R J BIO-TECH LTD",
        "ROHITFERRO.NS": "ROHIT FERRO-TECH INR10",
        "ROHITFERRO.BO": "Rohit Ferro-Tech Limited",
        "ROLTA.NS": "Rolta India Limited",
        "RSYSTEMBBPH.BO": "R Systems International Limite",
        "RSYSTEMINT.BO": "R SYSTEMS INTERNATIONAL LTD.",
        "RSYSTEMS.NS": "R Systems International Limited",
        "RUDRAKSH.BO": "RUDRAKSH CAP-TECH LTD.",
        "SAGARSYST.BO": "SAGAR SYSTECH LTD.",
        "SAKSOFT.NS": "Saksoft Limited",
        "SANTETX.BO": "SANRHEA TECHNICAL TEXTILES LTD",
        "SARDAINF.BO": "SARDA INFORMATION TECHNOLOGY L",
        "SASHWAT.BO": "SASHWAT TECHNOCRATS LIMITED",
        "SBECSYS.BO": "SBEC SYSTEMS (INDIA) LTD.",
        "SBTL.BO": "Southern Online Bio Technologies Ltd.",
        "SCAGRO.BO": "SC Agrotech Limited",
        "SECEARTH.BO": "SECURE EARTH TECHNOLIGIES LTD.",
        "SELAN.BO": "Selan Exploration Technology Limited",
        "SERVOTEC.BO": "Servotech Engineering Industries Ltd.",
        "SESHACHAL.BO": "Seshachal Technologies Ltd",
        "SHEETALB.BO": "SHEETAL BIO-AGRO TECH LTD.",
        "SHELINT.BO": "SC Agrotech Limited",
        "SHILCTECH.BO": "Shilchar Technologies Limited",
        "SHILPI.BO": "SHILPI CABLE TECHNOLOGIES LTD.",
        "SHIVAMAUTO.BO": "SHIVAM AUTOTECH LTD.",
        "SHOTI.BO": "SHONKH TECHNOLOGIES INTERNATIO",
        "SHREERAMA.BO": "Shree Rama Multi-Tech Ltd.",
        "SHUKDTA.BO": "SHUKLA DATA TECHNICS LTD.",
        "SIKA.BO": "Sika Interplant Systems Ltd.",
        "SILINFRA.BO": "SILVERPOINT INFRATECH LTD",
        "SILVERLINE.BO": "SILVERLINE TECHNOLOGIES LTD.",
        "SINDUVA.BO": "SINDU VALLEY TECHNOLOGIES LTD.",
        "SMARTLINK.BO": "Smartlink Network Systems Limited",
        "SMSTECH.BO": "SMS TECHSOFT (INDIA) LIMITED",
        "SOFCOM.BO": "SOFCOM SYSTEMS LIMITED",
        "SOFTECH.BO": "Softech Infinium Solutions Limited",
        "SOFTRAKT.BO": "SOFTRAK TECHNOLOGY EXPORTS LTD",
        "SOFTTECHGR-BE.NS": "SOFTTECHGRNPP070100",
        "SOFTTECHGR.NS": "STG Lifecare Limited",
        "SOFTTECHGR6.BO": "SOFTTECHGR6.BO",
        "SONASTEER.BO": "SONA KOYO STEERING SYSTEMS LTD",
        "SOTL.NS": "SAVITA OIL TECHNOLOGIES LIMITED",
        "SOTL.BO": "Savita Oil Technologies Limited",
        "SPARC.BO": "Sparc Systems Ltd.",
        "SPARCSYS.BO": "SPARC SYSTEMS LTD.",
        "SPHEREGSL.NS": "Sphere Global Services Limited",
        "SPLTECHNO.BO": "SPL TECHNOCHEM LTD.",
        "SRIMT.BO": "SRIVEN MULTI-TECH LTD.",
        "STARCOM.BO": "STARCOM INFORMATION TECHNOLOGY",
        "STARLIT.BO": "Starlit Power Systems Limited",
        "STNPP.BO": "SOFT TECH PP",
        "STRTECH.NS": "STERLITE TECHNOLOGIES LIMITED",
        "STRTECH.BO": "Sterlite Technologies Limited",
        "SUNILHITEC.NS": "SUNIL HITECH ENGIN INR1",
        "SUNILHITEC.BO": "Sunil Hitech Engineers Ltd.",
        "SUNTECHNO.BO": "SUN TECHNO OVERSEAS LTD.",
        "SWAGRO.BO": "SWARNAJYOTHI AGROTECH & POWER",
        "SWELECTES.BO": "SWELECT ENERGY SYSTEMS LIMITED",
        "SWITCHTE.BO": "Switching Technologies Gunther Ltd.",
        "SYLPH.BO": "Sylph Technologies Ltd.",
        "TAKE.NS": "TAKE Solutions Limited",
        "TCS.NS": "Tata Consultancy Services Limited",
        "TDPOWERSYS.BO": "T D POWER SYSTEMS LTD.",
        "TECHCON.BO": "TECHNOJET CONSULTANTS LTD.",
        "TECHFOR.BO": "Techno Forge Limited",
        "TECHIN-BE.NS": "TECHINDIA NIRMAN LIMITED",
        "TECHIN.NS": "TECHINDIA NIRMAN L INR10",
        "TECHIN.BO": "TECHIN",
        "TECHM.BO": "Tech Mahindra Limited",
        "TECHM.NS": "Tech Mahindra Limited",
        "TECHNO.NS": "TECHNO ELECTRIC & ENGINEERING C",
        "TECHNO.BO": "TECHNO ELECTRIC AND ENGINEERIN",
        "TECHNOFAB.NS": "TECHNOFAB ENGINEERING LIMITED",
        "TECHNOFAB.BO": "Technofab Engineering Limited",
        "TECHNVISN.BO": "TECHNVISION VENTURES LTD.",
        "TECHTREK.BO": "TECHTREK INDIA LTD.",
        "TECPO.BO": "Techtran Polylenses Ltd.",
        "TECPRO-BE.NS": "TECPRO SYSTEMS LTD INR10",
        "TECPRO-BZ.NS": "TECPRO SYSTEMS LTD",
        "TECPRO.NS": "TECPRO SYSTEMS LIMITED",
        "TECPRO.BO": "TECPRO SYSTEMS LTD.",
        "TECPRO.NS": "Tecpro Systems Limited",
        "TELEDATAIT.BO": "TELEDATA TECHNOLOGY SOLUTIONS",
        "TIIL.NS": "TECHNOCRAFT INDUSTRIES (INDIA)",
        "TIIL.BO": "Technocraft Industries (India) Ltd.",
        "TIMETECHNO.BO": "TIME TECHNOPLAST LTD.",
        "TIMETECHNO6.BO": "TIMETECHNO6.BO",
        "TPLPLAST.BO": "TPL Plastech Limited",
        "TPLPLASTEH.NS": "TPL PLASTECH LTD. INR10",
        "TPLPLASTEH.NS": "TPL PLASTECH LTD. INR10",
        "TRANSAG.BO": "TRANS AGRO TECH LTD.",
        "TRATF.BO": "TRANS TECHNO FOODS LTD.",
        "TRICOM.NS": "Tricom India Limited",
        "TRIGYN.NS": "TRIGYN TECHNOLOGIE INR10",
        "TRIGYN.BO": "TRIGYN TECHNOLOGIES LTD.",
        "TRILLENT.BO": "TRILLENIUM TECHNOLOGIES LTD.",
        "TRILOGIC.BO": "TRILOGIC DIGITAL MEDIA LTD.",
        "TRINITY.BO": "TRINITY BIO-TECH LTD.",
        "TURBO.BO": "TURBOTECH ENGINEERING LTD.",
        "TUTIS.BO": "Tutis Technologies Ltd",
        "UCALFUEL.BO": "Ucal Fuel Systems Ltd.",
        "ULTRACEMCO.BO": "ULTRATECH CEMENT LTD.",
        "UNITECH.NS": "UNITECH LIMITED",
        "UNITECH.BO": "Unitech Ltd.",
        "UNITINT.BO": "Unitech International Ltd",
        "USGTECH.BO": "USG TECH SOLUTIONS LTD.",
        "VAGHANI.BO": "Vaghani Techno-Build Limited",
        "VANTECH-B.BO": "VANTECH INDUSTRY LTD.",
        "VANTEL.BO": "VANTEL TECHNOLOGIES LTD.",
        "VEDAVAAG.BO": "VEDAVAAG SYSTEMS LTD.",
        "VIKASECO.NS": "VIKAS ECOTECH LIMI INR1",
        "VIKASECO.BO": "Vikas EcoTech Limited",
        "VIKASGLOB.NS": "Vikas EcoTech Limited",
        "VINSFRJ.BO": "VINSARI FRUITECH LTD.",
        "VIRTUALS.BO": "Virtualsoft Systems Ltd",
        "VISESHINFO.NS": "MPS Infotecnics Limited",
        "VISHPAP.BO": "VISHAL PAPERTECH (INDIA) LTD.",
        "VISUINTL.BO": "Ed & Tech international Limited",
        "VIVOBIOT.BO": "VIVO BIO TECH LTD.",
        "VJIL.BO": "Athena Global Technologies Limited",
        "VOLGAAIR.BO": "VOLGA AIR TECHNICS LTD.",
        "WABAG.BO": "VA TECH WABAG LTD.",
        "WIPRO.NS": "Wipro Limited",
        "WWTECHHOL.BO": "W W TECHNOLOGY HOLDINGS LTD.",
        "XCHANGING.NS": "Xchanging Solutions Limited",
        "ZDIGIELE.BO": "DIGITAL ELECTRONICS LTD.",
        "ZENOTECH.BO": "Zenotech Laboratories Limited",
        "ZENSARTEC.NS": "Zensar Technologies Limited",
        "ZENSARTECH.BO": "ZENSAR TECHNOLOGIES LTD.",
        "ZENSARTECH.NS": "Zensar Technologies Limited",
        "ZENTEC-BE.NS": "Zen Technologies Limited",
        "ZENTEC.NS": "ZEN TECHNOLOGIES INR1",
        "ZENTEC.BO": "Zen Technologies Ltd.",
        "ZENTECBBPH.BO": "ZEN TECH*",
        "ZENTECHBBPH.BO": "ZENTECH*",
        "ZICOM.BO": "Zicom Electronic Security Systems Limited",
        "ZYLOG.BO": "Zylog Systems Limited"
    },

    "Internet Information Providers": {
        "ISFT.NS": "IntraSoft Technologies Limited",
        "LYCOS.NS": "Lycos Internet Limited",
        "NAUKRI.NS": "Info Edge (India) Limited",
        "NET4.NS": "Net 4 India Limited"
    },

    "Investment Brokerage - National": {
        "AASHEESH.BO": "AASHEESH SECURITIES LTD.",
        "ABHIJIT.BO": "Abhijit Trading Co. Ltd.",
        "ALKASEC.BO": "Alka Securities Ltd.",
        "ALMONDZ.NS": "Almondz Global Securities Limited",
        "ALNATRD.BO": "ALNA TRADING & EXPORTS LTD.",
        "ALORA.BO": "Alora Trading Company Limited",
        "ALSL.BO": "ALACRITY SECURITIES LTD",
        "AMANITRA.BO": "Amani Trading & Exports Ltd.",
        "AMARSEC.BO": "AMARNATH SECURITIES LTD",
        "AMITSEC.BO": "Amit Securities Limited",
        "ARISE.BO": "Arihant's Securities Limited",
        "ARTKPOW.BO": "Artech Power & Trading Limited",
        "ASWTR.BO": "AASWA TRADING & EXPORTS LTD.",
        "AUSOMENT.NS": "Ausom Enterprise Limited",
        "BAMPSL.BO": "Bampsl Securities Ltd.",
        "BBTC.NS": "BOMBAY BURMAH TRADING CORPORATI",
        "BBTC.BO": "BOMBAY BURMAH TRADING CORP.LTD",
        "BERYLSE.BO": "Beryl Securities Ltd",
        "BETALA.BO": "BETALA GLOBAL SECURITIES LTD.",
        "BIRLAMONEY.NS": "Aditya Birla Money Limited",
        "BLBLIMITED.NS": "BLB Limited",
        "BLUECHIP.NS": "Blue Chip India Limited",
        "BNRSEC.BO": "BN Rathi Securities Ltd.",
        "BRIDGESE.BO": "Bridge Securities Limited",
        "BRINDHL.BO": "BRINDABAN HOLDINGS & TRADING L",
        "CARERATING.NS": "CARE Ratings Limited",
        "CHOKSEC.BO": "Chokhani Securities Ltd.",
        "CILSEC.BO": "CIL Securities Limited",
        "CONSOFINVT.NS": "Consolidated Finvest & Holdings Limited",
        "CRISIL.NS": "CRISIL Limited",
        "CSL.BO": "Continental Securities Limited",
        "DAULAT.BO": "Daulat Securities Ltd",
        "DBSTOCKBRO.NS": "DB (International) Stock Brokers Ltd",
        "DEVITRD.BO": "DEVINSU TRADING LTD.",
        "DHUNINV.NS": "Dhunseri Investments Limited",
        "DPL.NS": "Dhunseri Petrochem Limited",
        "DWITIYA.BO": "DWITIYA TRADING LTD",
        "EDELWEISS.NS": "Edelweiss Financial Services Limited",
        "EFFTXT.BO": "EFFINGO TEXTILE & TRADING LIMI",
        "EMKAY.NS": "Emkay Global Financial Services Limited",
        "ESSARSEC.BO": "ESSAR SECURITIES LTD",
        "FRONTSEC.BO": "Frontline Securities Ltd.",
        "FUTURSEC.BO": "Futuristic Securities Limited",
        "GAJANANSEC.BO": "GAJANAN SECURITIES SERVICES LT",
        "GCMCOMM.BO": "GCM COMMODITY & DERIVATIVES LT",
        "GCMSECU.BO": "GCM SECURITIES LTD",
        "GDTRAGN.BO": "G.D.TRADING & AGENCIES LTD.",
        "GLOBSEC.BO": "Global Securities Ltd",
        "GRANDMA.BO": "GRANDMA TRADING & AGENCIES LTD",
        "GSLSEC.BO": "Gsl Securities Ltd",
        "HBSTOCK.NS": "HB Stockholdings Limited",
        "HINDSECR.BO": "Hind Securities & Credits Limi",
        "IBVENTURES.NS": "Indiabulls Ventures Limited",
        "ICRA.NS": "ICRA Limited",
        "IIFL.NS": "IIFL Holdings Limited",
        "IKAB.BO": "Ikab Securities & Investment Limited",
        "INANISEC.BO": "Inani Securities Ltd.",
        "INDOTHAI.NS": "INDO THAI SECURITIES LIMITED",
        "INDOTHAI.BO": "INDO THAI SECURITIES LTD.",
        "INDOTHAI.NS": "Indo Thai Securities Limited",
        "INVENTURE.NS": "INVENTURE GROWTH & SECURITIES L",
        "INVENTURE.BO": "INVENTURE GROWTH & SECURITIES",
        "INVENTURE.NS": "Inventure Growth & Securities Limited",
        "JMFINANCIL.NS": "JM Financial Limited",
        "JPTSEC.BO": "JPT Securities Ltd.",
        "KAYEL.BO": "Kayel Securities Ltd.",
        "KEYCORPSER.NS": "Keynote Corporate Services Limited",
        "KHANDSE.BO": "Khandwala Securities Limited",
        "KHANDSE.NS": "Khandwala Securities Limited",
        "KRISHNACAP.BO": "Krishna Capital And Securities",
        "LIBORD.BO": "LIBORD SECURITIES LTD.",
        "LOHIASEC.BO": "Lohia Securities Ltd.",
        "MACK.BO": "MACK TRADING CO.LTD.",
        "MADHUSE.BO": "Madhusudan Securities Ltd.",
        "MAHSHRE.BO": "MAHASHREE TRADING LTD.",
        "MALTC.BO": "Malabar Trading Company Ltd.",
        "MARUTISE.BO": "Maruti Securities Ltd",
        "MATHEWE.BO": "Mathew Easow Research Securities Ltd.",
        "MCDHOLDING.NS": "McDowell Holdings Limited",
        "MCX-IL.NS": "MULTI COMMODITY EX INR10",
        "MCX.BO": "MULTI COMMODITY EXCHANGE OF IN",
        "MEHSECU.BO": "MEHTA SECURITIES LTD.",
        "MODEX.BO": "MODEX INTERNATIONAL SECURITIES",
        "MOONGIPASEC.BO": "Moongipa Securities Ltd.",
        "MRUTR.BO": "MRUGESH TRADING LTD.",
        "MSECURI.BO": "MS SECURITIES LTD.",
        "MYMONEY.BO": "My Money Securities Ltd.",
        "NAM.BO": "NAM SECURITIES LTD",
        "NAYSAA.BO": "Naysaa Securities Limited",
        "NDASEC.BO": "NDA Securities Ltd.",
        "OASISEC.BO": "Oasis Securities Ltd.",
        "ONELIFECAP.NS": "Onelife Capital Advisors Limited",
        "PEETISEC.BO": "Peeti Securities Ltd",
        "PHTRADING.BO": "PH TRADING LTD.",
        "PRECTRA.BO": "PRECIOUS TRADING & INVESTMENTS",
        "PRIMESECU.BO": "PRIME SECURITIES LTD.",
        "PRIMESECU.NS": "Prime Securities Limited",
        "PUNCTRD.BO": "PUNCTUAL TRADING LTD.",
        "RANJITSE.BO": "RANJIT SECURITIES LTD.",
        "RAVINDT.BO": "RAVINDRA TRADING & AGENCIES LT",
        "RELIGARE.NS": "Religare Enterprises Limited",
        "REMITR.BO": "REMI SECURITIES LTD.",
        "RRSECUR.BO": "R. R. Securities Ltd",
        "SAFALSEC.BO": "SAFAL SECURITIES LTD",
        "SARLCRD.BO": "SARLA CREDIT & SECURITIES LTD.",
        "SHARDUL.BO": "Shardul Securities Ltd.",
        "SHIKHARLETR.BO": "SHIKHAR LEASING & TRADING LTD.",
        "SHREESEC.BO": "Shree Securities Ltd.",
        "SHYAMHO.BO": "SHYAMAL HOLDINGS & TRADING LTD",
        "SKPSEC.BO": "SKP Securities Limited",
        "SMPLXTR.BO": "Simplex Trading & Agencies Ltd.",
        "SOUTHPO.BO": "SOUTH POLE SECURITIES LTD.",
        "STCINDIA.NS": "THE STATE TRADING CORPORATION O",
        "STCINDIA.BO": "STATE TRADING CORPORATION OF I",
        "STELLANT.BO": "STELLANT SECURITIES (INDIA) LT",
        "SUCHTRD.BO": "SUCHAK TRADING LTD.",
        "SUJALA.BO": "Sujala Trading & Holding Ltd.",
        "SUMMITSEC.BO": "SUMMIT SECURITIES LTD.",
        "SUMMITSEC.NS": "Summit Securities Limited",
        "SUNBRIGHT.BO": "SUNBRIGHT STOCK BROKING LTD.",
        "SWAGTAM.BO": "Swagatam Trading & Services Li",
        "SWRNASE.BO": "Swarna Securities Limited",
        "SYMBIOX.BO": "Symbiox Investment & Trading C",
        "SYTIXSE.BO": "SYSTEMATIX SECURITIES LTD.",
        "TATAINVEST.NS": "Tata Investment Corporation Limited",
        "TITANSEC.BO": "Titan Securities Limited",
        "TRIOMERC.BO": "TRIO MERCANTILE & TRADING LTD.",
        "UNICRSE.BO": "Universal Credit and Securities Limited",
        "UNIWSEC.BO": "UNIWORTH SECURITIES LTD.",
        "VERTEX.BO": "Vertex Securities Limited",
        "VIKALPS.BO": "Vikalp Securities Limited",
        "VINTAGES.BO": "Vintage Securities Ltd.",
        "VISJYTR.BO": "VISHVJYOTI TRADING LTD.",
        "VISTR.BO": "VISHVPRABHA TRADING LTD.",
        "VLSFINANCE.NS": "VLS Finance Limited",
        "WEIZFOREX.NS": "Weizmann Forex Limited",
        "WORTH.BO": "WORTH INVESTMENT & TRADING CO",
        "ZARDIINV.BO": "ARDI INVESTMENT & TRADING LTD.",
        "ZEXDONTR.BO": "Exdon Trading Company Limited",
        "ZHEMHOLD.BO": "HEM HOLDINGS & TRADING LTD.",
        "ZKOVALIN.BO": "KOVALAM INVESTMENT & TRADING C",
        "ZMANSOON.BO": "MANSOON TRADING CO.LTD.",
        "ZMULTIPU.BO": "MULTIPURPOSE TRADING & AGENCIE",
        "ZNEWSAGA.BO": "NEW SAGAR TRADING CO.LTD.",
        "ZNIVITRD.BO": "NIVI TRADING LTD.",
        "ZSURYODI.BO": "SURYODAYA INVESTMENT & TRADING",
        "ZSVARAJT.BO": "SVARAJ TRADING & AGENCIES LTD.",
        "ZSVTRADI.BO": "S.V.TRADING & AGENCIES LTD.",
        "ZVINADTR.BO": "VINADITYA TRADING CO.LTD."
    },

    "Jewelry Stores": {
        "AJIL.BO": "ATLAS JEWELLERY INDIA LIMITED",
        "ALKADIA.BO": "Alka Diamond Industries Limited",
        "CLASSIC-BE.NS": "CLASSIC DIAMONDS (I) LTD",
        "CLASSIC-BZ.NS": "CLASSIC DIAMONDS (I) LTD",
        "CLASSIC.NS": "CLASSIC DIAMONDS (INDIA) LIMITE",
        "CLASSIC.BO": "CLASSIC DIAMONDS (INDIA) LTD.",
        "CLASSIC.NS": "Classic Diamonds (India)",
        "DDIL.BO": "Deep Diamond India Limited",
        "ENCHANTE.BO": "ENCHANTE JEWELLERY LTD.",
        "FLAWLESD.BO": "FLAWLESS DIAMOND (INDIA) LTD.",
        "GEMSI.BO": "Gemstone Investments Limited",
        "GITANJALI.NS": "GITANJALI GEMS LIMITED",
        "GITANJALI.BO": "Gitanjali Gems Ltd.",
        "GITANJALI.NS": "Gitanjali Gems Limited",
        "GOENKA-BZ.NS": "GOENKA DIAMOND&JEWELS LTD",
        "GOENKA.BO": "GOENKA DIAMOND & JEWELS LTD.",
        "GOENKA.NS": "Goenka Diamond and Jewels Limited",
        "GOLDIAM.NS": "Goldiam International Limited",
        "GOLKUNDIA.BO": "Golkunda Diamonds & Jewellery Limited",
        "INTERDIA.BO": "INTERNATIONAL DIAMOND SERVICES",
        "KDDL.NS": "KDDL Limited",
        "LADIAMO.BO": "Laser Diamonds Ltd",
        "LYPSAGEMS.NS": "LYPSA GEMS & JEWEL INR10",
        "LYPSAGEMS.BO": "LYPSA GEMS & JEWELLERY LTD",
        "LYPSAGEMS.NS": "Lypsa Gems & Jewellery Limited",
        "MINID.BO": "Mini Diamonds (India) Limited",
        "NARBADA.BO": "Narbada Gems And Jewellery Ltd",
        "PCJEWELLER.NS": "PC Jeweller Limited",
        "PJL.BO": "Patdiam Jewellery Limited",
        "PROFDIA.BO": "PROFESSIONAL DIAMONDS LTD.",
        "RAJESHEXPO.NS": "Rajesh Exports Limited",
        "RJL.BO": "Renaissance Jewellery Ltd.",
        "RJL.NS": "Renaissance Jewellery Limited",
        "SGJHL.BO": "Shree Ganesh Jewellery House (I) Limited",
        "SGJHL.NS": "Shree Ganesh Jewellery House (I) Limited",
        "SHEETAL.BO": "Sheetal Diamonds Ltd",
        "SHRENUJ.NS": "Shrenuj & Company Limited",
        "SHUKJEW.BO": "Shukra Jewellery Limited",
        "SOVERDIA.BO": "Sovereign Diamonds Ltd",
        "SRSLTD.NS": "SRS Limited",
        "SUNRAJDI.BO": "Sunraj Diamond Exports Ltd.",
        "SURANACORP.NS": "Surana Corporation Limited",
        "SWARNSAR.BO": "Swarnsarita Gems Limited",
        "TARAJEWELS.NS": "Tara Jewels Limited",
        "TBZ.NS": "Tribhovandas Bhimji Zaveri Limited",
        "THANGAMAYL.BO": "THANGAMAYIL JEWELLERY LTD",
        "THANGAMAYL.NS": "Thangamayil Jewellery Limited",
        "TITAN.NS": "Titan Company Limited",
        "UDAYJEW.BO": "Uday Jewellery Industries Limi",
        "VAIBHAVGBL.NS": "Vaibhav Global Limited",
        "WHITEDIA.BO": "White Diamond Industries Ltd.",
        "WINSOMEDJ.BO": "WINSOME DIAMONDS AND JEWELLERY",
        "ZODJRDMKJ.NS": "Zodiac-JRD-MKJ Limited"
    },

    "Life Insurance": {
        "MFSL.NS": "Max Financial Services Limited"
    },

    "Lodging": {
        "ADVANIHOTR.NS": "ADVANI HOTELS & RE INR2.00",
        "ADVANIHOTR.BO": "ADVANI HOTELS & RESORTS (INDIA",
        "ADVANIHOTR.NS": "Advani Hotels & Resorts (India) Limited",
        "AHLEAST.BO": "ASIAN HOTELS (EAST) LTD.",
        "AHLEAST.NS": "Asian Hotels (East) Limited",
        "AHLWEST.BO": "ASIAN HOTELS (WEST) LTD.",
        "AHLWEST.NS": "Asian Hotels (West) Limited",
        "APOLSINHOT-BE.NS": "Apollo Sindoori Hotels Li",
        "APOLSINHOT.NS": "Apollo Sindoori Hotels Limited",
        "ARUNAHTEL.BO": "ARUNA HOTELS LTD.",
        "ASIANHOTNR.NS": "ASIAN HOTELS(NORTH INR10",
        "ASIANHOTNR.BO": "ASIAN HOTELS (NORTH) LIMITED",
        "ASIANHOTNR.NS": "Asian Hotels (North) Limited",
        "BALAJHOTEL.BO": "BALAJI HOTELS & ENTERPRISES LT",
        "BENARAS.BO": "Benares Hotels Limited",
        "BESTEAST.BO": "Best Eastern Hotels Ltd.",
        "BLUECOAST-BE.NS": "BLUE COAST HOTELS INR10",
        "BLUECOAST.NS": "BLUE COAST HOTELS INR10",
        "BLUECOAST.BO": "BLUE COAST HOTELS LTD.",
        "BLUECOAST.NS": "Blue Coast Hotels Limited",
        "CINDHO.BO": "Cindrella Hotels Ltd.",
        "DOLPHOT.BO": "DOLPHIN HOTELS LTD.",
        "EIHAHOTELS.BO": "EIH ASSOCIATED HOTELS LTD.",
        "EIHAHOTELS.NS": "EIH Associated Hotels Limited",
        "EIHOTEL.NS": "EIH Limited",
        "FOMEHOT.BO": "Fomento Resorts & Hotels Limited",
        "GUJHOTE.BO": "Gujarat Hotels Ltd.",
        "HOTELEELA.NS": "Hotel Leelaventure Limited",
        "HOWARHO.BO": "Howard Hotels Limited",
        "IDHOTIN.BO": "IDEAL HOTELS & INDUSTRIES LTD.",
        "INDHOTEL.BO": "INDIAN HOTELS CO.LTD.",
        "INDHOTEL.NS": "The Indian Hotels Company Limited",
        "JAMEHOT.BO": "James Hotels Ltd",
        "JINDHOT.BO": "Jindal Hotels Ltd",
        "KAMATHOTEL.NS": "KAMAT HOTELS (I) LIMITED",
        "KAMATHOTEL.BO": "KAMAT HOTELS (INDIA) LTD.",
        "KAMATHOTEL.NS": "Kamat Hotels (India) Limited",
        "LEWATERIN.BO": "LE WATERINA RESORTS & HOTELS L",
        "LORDSHOTL.BO": "LORDS ISHWAR HOTELS LIMITED",
        "NEELKNT.BO": "NEELKANTH MOTELS & HOTELS LTD.",
        "ORIENTHOT.NS": "ORIENTAL HOTELS LIMITED",
        "ORIENTHOT.BO": "Oriental Hotels Limited",
        "ORIENTHOT.NS": "Oriental Hotels Limited",
        "PECOS.BO": "PECOS Hotels And Pubs Limited",
        "POLOHOT.BO": "Polo Hotels Ltd.",
        "RASRESOR.BO": "Ras Resorts & Apart Hotels Ltd",
        "RAYALEMA.BO": "Royale Manor Hotels & Industries Ltd.",
        "ROHLTD.BO": "Royal Orchid Hotels Limited",
        "ROHLTD.NS": "Royal Orchid Hotels Limited",
        "SAYAJIHOTL.BO": "SAYAJI HOTELS LTD.",
        "SINCLAIR.BO": "Sinclairs Hotels Limited",
        "SUNLAKE.BO": "SUNLAKE RESORTS & HOTELS LTD.",
        "TAJGVK.BO": "TAJGVK Hotels & Resorts Limited",
        "TAJGVK.NS": "TAJGVK Hotels & Resorts Limited",
        "TGBHOTELS.BO": "TGB BANQUETS AND HOTELS LTD.",
        "TGBHOTELS.NS": "TGB Banquets And Hotels Limited",
        "TGBHOTELS6.BO": "TGBHOTELS6.BO",
        "THEBYKE.NS": "The Byke Hospitality Limited",
        "TULIPSTA.BO": "Tulip Star Hotels Ltd",
        "UGHOR.BO": "U G Hotels & Resorts Ltd.",
        "UPHOT.BO": "UP Hotels Ltd.",
        "VELHO.BO": "Velan Hotels Ltd",
        "VICEROY.BO": "VICEROY HOTELS LTD.",
        "VICEROY.NS": "Viceroy Hotels Limited"
    },

    "Lumber, Wood Production": {
        "ARCHIDPLY.NS": "Archidply Industries Limited",
        "CENTURYPLY.NS": "Century Plyboards (India) Limited",
        "MANGTIMBER.NS": "Mangalam Timber Products Limited",
        "UNIPLY.NS": "Uniply Industries Limited"
    },

    "Machine Tools & Accessories": {
        "ESABINDIA.NS": "ESAB India Limited",
        "LAKPRE.NS": "Lakshmi Precision Screws Limited",
        "NIBL.NS": "NRB Industrial Bearings Limited",
        "STERTOOLS.NS": "Sterling Tools Limited",
        "TIIL.NS": "Technocraft Industries (India) Limited",
        "WENDT.NS": "Wendt (India) Limited"
    },

    "Major Airlines": {
        "INDIGO.BO": "InterGlobe Aviation Limited",
        "INDIGO.NS": "InterGlobe Aviation Limited",
        "JAGSONAI.BO": "Jagson Airlines Ltd.",
        "JETAIRWAYS.BO": "Jet Airways (India) Ltd.",
        "JETAIRWAYS.NS": "Jet Airways (India) Limited",
        "KFA-BZ.NS": "KINGFISHER AIRLINES LTD",
        "KFA.BO": "Kingfisher Airlines Limited",
        "TANAA.BO": "Taneja Aerospace and Aviation Limited"
    },

    "Major Integrated Oil & Gas": {
        "CAIRN.NS": "Cairn India Limited",
        "ONGC.NS": "Oil and Natural Gas Corporation Limited"
    },

    "Medical Appliances & Equipment": {
        "OPTOCIRCUI.NS": "Opto Circuits (India) Ltd"
    },

    "Medical Instruments & Supplies": {
        "POLYMED.NS": "Poly Medicure Limited"
    },

    "Medical Laboratories & Research": {
        "LALPATHLAB.NS": "Dr. Lal PathLabs Limited",
        "VIMTALABS.NS": "Vimta Labs Limited"
    },

    "Medical Services": {
        "APOLLOHOSP.NS": "APOLLO HOSPITALS INR5",
        "APOLLOHOSP.BO": "Apollo Hospitals Enterprise Ltd.",
        "BYKE.NS": "THE BYKE HOSPITALI INR10",
        "BYKE.NS": "THE BYKE HOSPITALI INR10",
        "CADILAHC.BO": "Cadila Healthcare Limited",
        "CBCSL.BO": "ARAMBHAN HOSPITALITY SERVICES L",
        "CCHHL.BO": "COUNTRY CLUB HOSPITALITY AND H",
        "CDRMEDI.BO": "CDR MEDICAL INDUSTRIES LTD.",
        "CMMHOSP.BO": "Chennai Meenakshi Multispeciality Hospital Ltd.",
        "COREPARENT.BO": "CORE HEALTHCARE LTD.",
        "DOLPHMED.BO": "Dolphin Medical Services Ltd.",
        "DRAGARWQ.BO": "Dr. Agarwal's Eye Hospital Limited",
        "FORTIS.NS": "FORTIS HEALTHCARE LIMITED",
        "FORTIS.BO": "Fortis Healthcare Limited",
        "FORTISMLR.BO": "FORTIS MALAR HOSPITALS LIMITED",
        "GRAVISSHO.BO": "Graviss Hospitality Limited",
        "HCG.BO": "HealthCare Global Enterprises",
        "INDRAMEDCO.NS": "INDRAPRASTHA MEDICAL CORPORATIO",
        "INDRAMEDCO.BO": "Indraprastha Medical Corp. Ltd.",
        "ISHMS.BO": "ISHWAR MEDICAL SERVICES LTD.",
        "KMCSHIL.BO": "KMC Speciality Hospitals (India) Ltd.",
        "KOVAI.BO": "KOVAI MEDICAL CENTER & HOSPITA",
        "KOVAI.NS": "Kovai Medical Center & Hospital Ltd.",
        "LOTUSEYE.NS": "LOTUS EYE CARE HOSPITAL LIMITED",
        "LOTUSEYE.BO": "Lotus Eye Hospital and Institute Limited",
        "LOTUSEYE.NS": "Lotus Eye Hospital and Institute Limited",
        "RGNYMIS.BO": "Regency Hospital Limited",
        "SECHE.BO": "Secunderabad Healthcare Ltd.",
        "SHARMEH.BO": "SHARMA EAST INDIA HOSPITALS &",
        "STGUJHS.BO": "STERLING (GUJARAT) HOSPITALS L",
        "SUNLOC.BO": "SUNIL HEALTHCARE LTD",
        "SUPREME.BO": "SUPREME HOLDINGS & HOSPITALITY",
        "SYNCOM.NS": "SYNCOM HEALTHCARE LIMITED",
        "TEJNAKSH.BO": "Tejnaksh Healthcare Limited",
        "THEBYKE.BO": "THE BYKE HOSPITALITY LTD.",
        "TOTEX.BO": "Total Hospitality Limited",
        "TTKHEALTH.BO": "TTK HEALTHCARE LTD.",
        "TTKHLTCARE.NS": "TTK HEALTHCARE INR10",
        "TTKHLTCARE.NS": "TTK HEALTHCARE INR10",
        "ZENITHHE.BO": "Zenith Healthcare Ltd"
    },

    "Metal Fabrication": {
        "ALICON.NS": "Alicon Castalloy Limited",
        "ARCOTECH.NS": "Arcotech Limited",
        "BILENERGY.NS": "Bil Energy Systems Limited",
        "ELECTHERM.NS": "Electrotherm (India) Limited",
        "GANDHITUBE.NS": "Gandhi Special Tubes Limited",
        "GOODLUCK.NS": "Goodluck India Limited",
        "GRAVITA.NS": "Gravita India Limited",
        "HILTON.NS": "Hilton Metal Forging Limited",
        "MAHINDCIE.NS": "Mahindra CIE Automotive Limited",
        "METALFORGE.NS": "Metalyst Forgings Limited",
        "MMFL.NS": "MM Forgings Limited",
        "NELCAST.NS": "Nelcast Limited",
        "ORIENTREF.NS": "Orient Refractories Limited",
        "PENPEBS.NS": "Pennar Engineered Building Systems Limited",
        "PSL.NS": "PSL Limited",
        "ROHITFERRO.NS": "Rohit Ferro-Tech Limited",
        "SGFL.NS": "Shree Ganesh Forgings Limited",
        "SRIPIPES.NS": "Srikalahasthi Pipes Limited",
        "ZENITHBIR.NS": "Zenith Birla (India) Limited"
    },

    "Miscellaneous - BSE Listed": {
        "$ARLABNC.BO": "ARLABS(80NC)",
        "$BURRB51.BO": "BURR BROWN I",
        "$DCMTOYN.BO": "DCM TOYOTA N",
        "$MODWONC.BO": "MOD.WOOL(CIS",
        "$PENTFCD.BO": "PENTAF PR-FC",
        "$PHOEQWA.BO": "PHOENIX-E-W",
        "$SHENTCH.BO": "SHENTR CHEMI",
        "$SHRAM89.BO": "SHREE RAM 19",
        "$THAPA41.BO": "THAPAR ISP-B",
        "$THAPA42.BO": "THAPAR IS-BP",
        "$THISP42.BO": "THAPAR ISPAT",
        "1STCUS.BO": "FIRST CUSTODIAN FUND (INDIA) L",
        "20MICRONS.BO": "20 MICRONS LTD.",
        "21STCENMGM.BO": "TWENTYFIRST CENTURY MANAGEMENT",
        "3MINDIA.BO": "3M INDIA LTD.",
        "3MINDIA6.BO": "3MINDIA6.BO",
        "4THGEN.BO": "FOURTH GENERATION INFORMATION",
        "A2ZMES6.BO": "A2ZMES6.BO",
        "AAGAMCAP.BO": "AAGAM CAPITAL LTD.",
        "AANCHALISP.BO": "Aanchal Ispat Limited",
        "AARCOM.BO": "AAR COMMERCIAL COMPANY LIMITED",
        "AARYAGLOBL.BO": "AARYA GLOBAL SHARES AND SECURI",
        "ABACUS.BO": "ABACUS COMPUTERS LTD.",
        "ABB.BO": "ABB India Limited",
        "ABB4.BO": "ABB4.BO",
        "ABBOTINDIA.BO": "ABBOTT INDIA LTD.",
        "ABCBEARS.BO": "ABC Bearings Ltd.",
        "ABCINDQ.BO": "ABC India Limited",
        "ABEEINF.BO": "ABEE INFO-CONSUMABLES LTD.",
        "ABG.BO": "Starlog Enterprises Limited",
        "ABGSHIP.BO": "ABG Shipyard Limited",
        "ABHICAP.BO": "Abhinav Capital Services Ltd",
        "ABHIFIN.BO": "Abhishek Finlease limited",
        "ABHISHEK.BO": "ABHISHEK CORPORATION LTD.",
        "ABIRLANUVO.BO": "ADITYA BIRLA NUVO LTD.",
        "ABMKNO.BO": "ABM Knowledgeware Limited",
        "ACC.BO": "ACC Limited",
        "ACC4.BO": "ACC4.BO",
        "ACCEL.BO": "Accel Transmatic Ltd.",
        "ACCELYA.BO": "ACCELYA KALE SOLUTIONS LIMITD",
        "ACCURATE.BO": "Accurate Transformers Ltd.",
        "ACEEDU.BO": "ACE EDUTREND LTD.",
        "ACEMEN.BO": "ACE MEN ENGG WORKS LIMITED",
        "ACIASIA.BO": "Allied Computers International (Asia) Ltd.",
        "ACIIN.BO": "ACI Infocom Ltd",
        "ACME.BO": "Acme Resources Limited",
        "ACROW.BO": "Acrow India Ltd.",
        "ACRYSIL.BO": "Acrysil Ltd.",
        "ADAMCO.BO": "ADAM COMSOF LTD.",
        "ADANIENT.BO": "ADANI ENTERPRISES LTD.",
        "ADANITRANS.BO": "Adani Transmission Limited",
        "ADARSH.BO": "ADARSH MERCANTILE LTD",
        "ADARSHPL.BO": "Adarsh Plant Protect Ltd.",
        "ADCC.BO": "ADCC Infocad Limited",
        "ADCON.BO": "Adcon Capital Services Limited",
        "ADHARSHILA.BO": "ADHARSHILA CAPITAL SERVICES LI",
        "ADHUSYN.BO": "ADHUNIK SYNTHETICS LTD.",
        "ADIEXRE.BO": "Adinath Exim Resources Ltd",
        "ADIFINCHM.BO": "ADI FINECHEM LTD.",
        "ADINATHBI.BO": "Adinath Bio-labs Ltd.",
        "ADIRASA.BO": "Adi Rasayan Limited",
        "ADITYA.BO": "Aditya Ispat Ltd.",
        "ADITYAINF.BO": "ADITYA INFO-SOFT LTD.",
        "ADITYASP.BO": "Aditya Spinners Limited",
        "ADITYPL.BO": "ADITYPL.BO",
        "ADORMUL.BO": "Ador Multiproducts Ltd",
        "ADORWELD.BO": "ADOR WELDING LTD.",
        "ADSDIAG.BO": "Ahluwalia Contracts (India) Limited",
        "ADSLBBPH.BO": "ALLIEDDIG*",
        "ADTYFRG.BO": "Aditya Forge Ltd",
        "ADVANTA.BO": "Advanta Limited",
        "ADVENT.BO": "Advent Computer Services Ltd.",
        "ADVIKLA.BO": "Advik Laboratories Ltd.",
        "ADVLIFE.BO": "ADVANCE LIFESTYLES LTD.",
        "ADVNCMIC.BO": "Advanced Micronic Devices Ltd.",
        "AECENTP.BO": "AEC ENTERPRISES LTD.",
        "AEGISLOBBPH.BO": "AEGIS LOGIS*",
        "AEGISLOGBB.BO": "AEGIS LOGIS",
        "AEL.BO": "Amba Enterprises Ltd.",
        "AFEL.BO": "A.F. ENTERPRISES LTD",
        "AFL.BO": "Accel Frontline Limited",
        "AFTEK.BO": "AFTEK LTD.",
        "AFTEK6.BO": "AFTEK6.BO",
        "AGCNET.BO": "AGC NETWORKS LIMITED",
        "AGIIL.BO": "AGI Infra Limited",
        "AHLUCONT.BO": "Ahluwalia Contracts (India) Limited",
        "AHURAWE.BO": "AHURA WELDING ELECTRODE MANUFA",
        "AIIL.BO": "Authum Investment & Infrastruc",
        "AIL6.BO": "AIL6.BO",
        "AIMCOPEST.BO": "AIMCO PESTICIDES LTD.",
        "AIMLBBPH.BO": "AIML*",
        "AIPCL.BO": "AIPCL",
        "AJANTSOY.BO": "Ajanta Soya Limited",
        "AJBRO.BO": "A.J.BROTHERS LTD.",
        "AJCON.BO": "Ajcon Global Services Ltd.",
        "AJEL.BO": "Ajel Limited",
        "AJWAFUN.BO": "Ajwa Fun World & Resort Ltd",
        "AKARLAMIN.BO": "AKAR LAMINATORS LTD.",
        "AKASAGC.BO": "AKASH AGENCIES LTD.",
        "AKCAPIT.BO": "A. K. Capital Services Limited",
        "AKSCHEM.BO": "AksharChem India Ltd",
        "AKSHOPTFBR.BO": "Aksh Optifibre Limited",
        "AKSPINTEX.BO": "A.K. Spintex Ltd.",
        "AKZOINDIA.BO": "AKZO NOBEL INDIA LIMITED",
        "AKZOINDIA6.BO": "AKZOINDIA6.BO",
        "ALACRIHS.BO": "ALACRITY HOUSING LTD.",
        "ALANGMR-B.BO": "ALANG MARINE LTD.",
        "ALANKIT.BO": "ALANKIT",
        "ALBERTDA.BO": "Albert David Limited",
        "ALBK6.BO": "ALBK6.BO",
        "ALCHCORP.BO": "Alchemist Corporation Limited",
        "ALCHEM.BO": "ALCHEMIST LTD.",
        "ALEMBICBBPH.BO": "ALEMBIC LTD*",
        "ALEMBICLTD.BO": "Alembic Ltd.",
        "ALEXCON.BO": "ALEXCON FOAMCAST LTD.",
        "ALFAICA.BO": "Alfa ICA (India) Ltd.",
        "ALFATRAN.BO": "Alfa Transformers Limited",
        "ALFAVIO.BO": "Alfavision Overseas (India) Limited",
        "ALFREDHE.BO": "Alfred Herbert India Ltd.",
        "ALKA.BO": "Alka India Ltd.",
        "ALKEM.BO": "Alkem Laboratories Limited",
        "ALLSOFT.BO": "ALLSOFT CORPORATION LTD.",
        "ALOKTEXT6.BO": "ALOKTEXT6.BO",
        "ALPA.BO": "Alpa Laboratories Ltd",
        "ALPGRAPH.BO": "Alpha Graphic India Ltd.",
        "ALPHAGEO.BO": "Alphageo (India) Limited",
        "ALPICFIN.BO": "ALPICFIN.BO",
        "ALPINFN.BO": "ALPINE CAPITAL SERVICES LTD.",
        "ALPSINFO.BO": "ALPS INFOSYS LTD.",
        "ALSAMRN-B.BO": "ALSA MARINE & HARVESTS LTD.",
        "ALUFLUOR.BO": "Alufluoride Ltd",
        "AMAL.BO": "Amal Ltd",
        "AMAR.BO": "AMAR REMEDIES LTD.",
        "AMAR6.BO": "AMAR6.BO",
        "AMARAJABAT.BO": "AMARA RAJA BATTERIES LTD.",
        "AMARAJABAT6.BO": "AMARAJABAT6.BO",
        "AMBALALSA.BO": "Ambalal Sarabhai Enterprises Ltd.",
        "AMBICAAGAR.BO": "AMBICA AGARBATHIES & AROMA IND",
        "AMBIT.BO": "Ambitious Plastomac Co. Ltd.",
        "AMBITION.BO": "Ambition Mica Limited",
        "AMBJELE.BO": "AMBJELE.BO",
        "AMCOIND.BO": "Amco India Ltd.",
        "AMICOMP.BO": "AMI COMPUTERS (I) LTD.",
        "AMITINT.BO": "Amit International Ltd.",
        "AMRAFIN.BO": "Amrapali Fincap Limited",
        "AMRITCORP.BO": "Amrit Corp. Ltd",
        "AMRUTANJAN.BO": "AMRUTANJAN HEALTH CARE LTD.",
        "ANANROT.BO": "ANANT ROTOSPIN LTD.",
        "ANANTRAJ.BO": "Anant Raj Limited",
        "ANDREWYU.BO": "Andrew Yule & Company Ltd.",
        "ANGL.BO": "ANGELS ENTERPRISES LTD",
        "ANILLTD.BO": "ANIL LTD.",
        "ANISHAIMPEX.BO": "ANISHA IMPEX LTD",
        "ANJANI.BO": "Anjani Synthetics Ltd.",
        "ANKIN.BO": "Anka India Ltd",
        "ANKUSHFI.BO": "Ankush Finstock Ltd.",
        "ANSALAPI.BO": "ANSAL PROPERTIES & INFRASTRUCT",
        "ANSALAPI6.BO": "ANSALAPI6.BO",
        "ANSALBU.BO": "Ansal Buildwell Ltd.",
        "ANSALHBBPH.BO": "ANSALH*",
        "ANSHNCO.BO": "Anshuni Commercials Limited",
        "ANUJEWL.BO": "ANUGRAHA JEWELLERS LTD.",
        "ANULABS.BO": "Ameya Laboratories Ltd",
        "ANUPMAL.BO": "ANUP MALLEABLE LTD.",
        "APCOTEXBBPH.BO": "APCOTEX IND*",
        "APIS.BO": "APIS INDIA LTD.",
        "APLAB.BO": "APLAB Ltd.",
        "APLAPOLLO.BO": "APL APOLLO TUBES LTD.",
        "APLAYA.BO": "Aplaya Creations Limited",
        "APOLLOFI.BO": "Apollo Finvest (India) Limited",
        "APOLLOHOSP4.BO": "APOLLOHOSP4.BO",
        "APOWERTOOL.BO": "CONSORTEX KARL DOELITZCH (INDI",
        "APTANN.BO": "ANDHRA PRADESH TANNERIES LTD.",
        "APTEAML.BO": "APTE AMALGAMATIONS LTD.",
        "APUNKA.BO": "Apunka Invest Commercial Limit",
        "AQUA6.BO": "AQUA6.BO",
        "ARCHIES.BO": "Archies Ltd.",
        "ARCHIES6.BO": "ARCHIES6.BO",
        "ARCHITORG.BO": "ARCHIT ORGANOSYS LTD.",
        "ARFIN.BO": "Arfin India Limited",
        "ARHNTTO.BO": "ARIHANT TOURNESOL LTD.",
        "ARIHANT.BO": "ARIHANT FOUNDATIONS & HOUSING",
        "ARIHANT6.BO": "ARIHANT6.BO",
        "ARIHANTCOT.BO": "ARIHANTCOT.BO",
        "ARIHANTRED.BO": "ARIHANT THREADS LTD.",
        "ARIHCAPM.BO": "Arihant Capital Markets Limited",
        "ARISINT.BO": "ARIS INTERNATIONAL LTD.",
        "ARLABS.BO": "ARLABS.BO",
        "ARNAVCORP.BO": "ARNAV CORPORATION LTD.",
        "ARNMNTX.BO": "ARNMNTX.BO",
        "ARNPROC.BO": "ARUN PROCESSORS LTD.",
        "AROCSIL.BO": "AROCHEM SILVASSA LTD.",
        "AROGRANBBPH.BO": "ARO GRANITE*",
        "AROMAENT.BO": "AROMA ENTERPRISES (INDIA) LTD.",
        "ARONICOMM.BO": "Aroni Commercials Limited",
        "ARORAFIB.BO": "Arora Fibres",
        "ARSHIYA.BO": "Arshiya Ltd",
        "ARSPP.BO": "ARCHANA S PP",
        "ARTIBIOIN.BO": "ARTILLEGENCE BIO-INNOVATIONS L",
        "ARUMUGA.BO": "SRI ARUMUGA ENTERPRISE LIMITED",
        "ARUNODAY.BO": "ARUNODAY MILLS LTD.",
        "ARVIND.BO": "Arvind Limited",
        "ARVINDIN.BO": "Arvind International Ltd.",
        "ARVINDREM.BO": "Arvind Remedies Ltd",
        "ARVRTRI.BO": "AVTIL ENTERPRISE LTD",
        "ARYACAPM.BO": "Aryaman Capital Markets Limite",
        "ASAHIINDIA6.BO": "ASAHIINDIA6.BO",
        "ASAHISONG.BO": "ASAHI SONGWON COLORS LTD.",
        "ASBUSIN.BO": "ASBUSIN.BO",
        "ASCENTEX.BO": "ASCENT EXIM (INDIA) LTD.",
        "ASEEMG.BO": "ASEEM GLOBAL LTD.",
        "ASFLORA.BO": "ASIAN FLORA LTD.",
        "ASHAPURMIN.BO": "ASHAPURA MINECHEM LTD.",
        "ASHCAP.BO": "Ashirwad Capital Limited",
        "ASHIANA.BO": "ASHIANA HOUSING LTD.",
        "ASHIMASYN.BO": "ASHIMA LTD.",
        "ASHIS.BO": "Ashiana Ispat Ltd",
        "ASHISHPO.BO": "Ashish Polyplast Ltd",
        "ASHOKA.BO": "ASHOKA BUILDCON LTD.",
        "ASHOKALC.BO": "Ashok Alco-Chem Ltd",
        "ASHOKLEY.BO": "Ashok Leyland Limited",
        "ASHOKLEY4.BO": "ASHOKLEY4.BO",
        "ASHOKRE.BO": "Ashoka Refineries Limited",
        "ASHRAM.BO": "Ashram Online.com Ltd.",
        "ASHUTPM.BO": "Tridev InfraEstates Ltd",
        "ASIACAP.BO": "ASIA CAPITAL LIMITED",
        "ASIANBRG.BO": "ASIAN BEARINGS LTD.",
        "ASIANTILES.BO": "Asian Granito India Limited",
        "ASIAPAK.BO": "ASIA PACK LTD.",
        "ASL.BO": "ARIHANT SUPERSTRUCTURES LIMITE",
        "ASSAMBR.BO": "ASSAMBROOK LTD.",
        "ASSAMCO.BO": "Assam Company India Ltd",
        "ASSMRMO.BO": "ASSOCIATED MARMO & GRANITES LT",
        "ASTAR.BO": "Asian Star Company Limited",
        "ASTEC.BO": "Astec LifeSciences Limited",
        "ASTRAMICRO.BO": "ASTRA MICROWAVE PRODUCTS LTD.",
        "ASUTENT.BO": "ASUTOSH ENTERPRISES LTD.",
        "ASYAINFO.BO": "ASYA INFOSOFT LIMITED",
        "ATHARVENT.BO": "Atharv Enterprises Limited",
        "ATISHAY.BO": "Atishay Limited",
        "ATLANTA.BO": "Atlanta Ltd.",
        "ATLANTADEV.BO": "ATLANTA DEVCON LIMITED",
        "ATLANTSP.BO": "ATLANTSP.BO",
        "ATLASCYCLE.BO": "ATLAS CYCLES (HARYANA) LTD.",
        "ATNINTER.BO": "ATN INTERNATIONAL LTD.",
        "ATUL.BO": "ATUL LTD.",
        "ATWL.BO": "ACE TOURS WORLDWIDE LTD",
        "AUNDEIND.BO": "AUNDE INDIA LIMITED",
        "AURIONPRO.BO": "aurionPro Solutions Limited",
        "AUROCOK.BO": "Auroma Coke Ltd.",
        "AUROLAB.BO": "Auro Laboratories Ltd.",
        "AUSOMENT.BO": "Ausom Enterprise Ltd",
        "AUSTENGBBPH.BO": "AUSTIN ENGG*",
        "AVANTBBPH.BO": "AVANTEL*",
        "AVANTEBBPH.BO": "AVANTE LTD*",
        "AVANTEL.BO": "Avantel Ltd",
        "AVANTI.BO": "AVANTI FEEDS LTD.",
        "AVIPHOT.BO": "AVI Photochem Ltd",
        "AVONCORP.BO": "Avon Corporation Ltd",
        "AVONLIFE.BO": "Avon Lifesciences Limited",
        "AVONMERC.BO": "AVON MERCANTILE LTD.",
        "AVONORG.BO": "Avon Lifesciences Limited",
        "AVTNPL.BO": "AVT Natural Products Limited",
        "AXISCADES.BO": "AXISCADES",
        "AXISCAP.BO": "Elixir Capital Limited",
        "AXISGOLD.BO": "AXIS MUTUAL FUND - AXIS GOLD E",
        "AXONFIN.BO": "AXONFIN.BO",
        "AYMSYNTEX.BO": "AYM Syntex Limited",
        "AYOME.BO": "AYOKI MERCANTILE LTD.",
        "AYPLAMI.BO": "AYEPEE LAMITUBES LTD.",
        "AZUREEXIM.BO": "AZURE EXIM SERVICES LTD.",
        "BABA.BO": "Baba Arts Ltd.",
        "BAGADIA.BO": "Bagadia Colourchem Ltd.",
        "BAGALKOT.BO": "BAGALKOT UDYOG LTD.",
        "BAJAJCORP.BO": "Bajaj Corp Limited",
        "BAJAJFINSV.BO": "BAJAJ FINSERV LTD.",
        "BAJAJHLDNG.BO": "BAJAJ HOLDINGS & INVESTMENT LT",
        "BAJGLOB.BO": "BAJAJ GLOBAL LTD.",
        "BALAMINES.BO": "BALAJI AMINES LTD.",
        "BALJHOT.BO": "BALJ HOT ENT",
        "BALLARPUR6.BO": "BALLARPUR6.BO",
        "BALMLAWRIE.BO": "BALMER LAWRIE & CO.LTD.",
        "BALRAMCHIN.BO": "Balrampur Chini Mills Limited",
        "BALRAMCHIN6.BO": "BALRAMCHIN6.BO",
        "BANARBEADS.BO": "BANARAS BEADS LTD.",
        "BANCOINDIA.BO": "BANCO PRODUCTS (INDIA) LTD.",
        "BANG.BO": "Bang Overseas Ltd.",
        "BANSWRAS.BO": "Banswara Syntex Ltd.",
        "BARODARY.BO": "BARODA RAYON CORPORATION LTD.",
        "BAROEXT.BO": "BARODA EXTRUSION LTD.",
        "BARTRONICS.BO": "Bartronics India Limited",
        "BASF.BO": "BASF India Limited",
        "BASF6.BO": "BASF6.BO",
        "BATAINDIA.BO": "BATA INDIA LTD.",
        "BATAINDIA4.BO": "BATAINDIA4.BO",
        "BATLIBOI.BO": "Batliboi Ltd.",
        "BAYERCROP.BO": "BAYER CROPSCIENCE LTD.",
        "BAYERCROP6.BO": "BAYERCROP6.BO",
        "BBL.BO": "Bharat Bijlee Limited",
        "BCBFL.BO": "PYXIS FINVEST LIMITED",
        "BCCFIN.BO": "Hemang Resources Limited",
        "BCCFUBA.BO": "Bcc Fuba India Ltd",
        "BCLENTERPR.BO": "BCL Enterprises Limited",
        "BCLFRG---.BO": "BCL FORGINGS LTD.",
        "BCMLBBPH.BO": "BALRAMCHIN*",
        "BCPAL.BO": "BIRDHI CHAND PANNALAL AGENCIES",
        "BEARDSELL.BO": "BEARDSELL LIMITED",
        "BECREL.BO": "BEST & CROMPTON ENGG.LTD.",
        "BEEYU.BO": "Beeyu Overseas Ltd.",
        "BELLGRP.BO": "GRAPHIC CHARTS LTD.",
        "BEMHY.BO": "Bemco Hydraulics Ltd.",
        "BEML.BO": "BEML Limited",
        "BENGALASM.BO": "Bengal & Assam Company Ltd.",
        "BENTCOM.BO": "BENTLEY COMMERCIAL ENTERPRISES",
        "BENZOCH.BO": "Benzo Petro International Ltd.",
        "BESCOLT.BO": "BESCO LTD.",
        "BETACOR.BO": "BETA CORPORATION LTD.",
        "BETXIND.BO": "BETEX INDIA LTD.",
        "BHAGWOX.BO": "BHAGWATI OXYGEN LTD.",
        "BHAGYINBBPH.BO": "BHAGYA INL*",
        "BHAGYNAGAR.BO": "BHAGYANAGAR INDIA LTD.",
        "BHANDERI.BO": "BHANDERI INFRACON LTD",
        "BHARATFORG.BO": "Bharat Forge Limited",
        "BHARATGEAR.BO": "BHARAT GEARS LTD.",
        "BHARATIDIL.BO": "Bharati Defence and Infrastruc",
        "BHARATRAS.BO": "BHARAT RASAYAN LTD.",
        "BHARATSE.BO": "Bharat Seats Ltd.",
        "BHARATWIRE.BO": "Bharat Wire Ropes Limited",
        "BHARLIN.BO": "BHARAT LINE LTD.",
        "BHARTIARTL.BO": "Bharti Airtel Limited",
        "BHARTIARTL6.BO": "BHARTIARTL6.BO",
        "BHARTISHIP.BO": "BHARTISHIP.BO",
        "BHEL6.BO": "BHEL6.BO",
        "BHILSPIN.BO": "Bhilwara Spinners Ltd.",
        "BHILTEX.BO": "Bhilwara Tex-Fin Ltd.",
        "BHUSANSTL6.BO": "BHUSANSTL6.BO",
        "BI.BO": "Bilcare Ltd.",
        "BIBCL.BO": "Bharat Immunologicals & Biologicals Corp. Ltd.",
        "BIHRFOC.BO": "BIHAR FOUNDRY & CASTINGS LTD.",
        "BIJHANS.BO": "BIJOY HANS LTD.",
        "BIL.BO": "Bhartiya International Ltd.",
        "BILATOR.BO": "BILATI (ORISSA) LTD.",
        "BILCARE6.BO": "BILCARE6.BO",
        "BILCONTI.BO": "BILCONTI.BO",
        "BILINDS.BO": "BHUPENDRAIND",
        "BINASYN.BO": "BINACA SYNTHETIC RESINS LTD.",
        "BINNY.BO": "Binny Limited",
        "BINNYMILLS.BO": "BINNY MILLS LTD.",
        "BIOCON.BO": "Biocon Limited",
        "BIOPAC.BO": "Biopac India Corp. Ltd.",
        "BIOWIN.BO": "BIOWIN.BO",
        "BIRLACORPN.BO": "BIRLA CORPORATION LTD.",
        "BIRLACOT.BO": "Birla Cotsyn (India) Limited",
        "BIRLAMONEY.BO": "ADITYA BIRLA MONEY LTD.",
        "BIRLAPAC.BO": "BIRLA PACIFIC MEDSPA LTD.",
        "BIRLATR.BO": "Birla Transasia Carpets Limited",
        "BISIL.BO": "Bisil Plast Limited",
        "BITS.BO": "Bits Ltd.",
        "BJDUP.BO": "B.J.DUPLEX BOARDS LTD.",
        "BKDUPLEX.BO": "B.K.DUPLEX BOARD LTD.",
        "BLAZONMRB.BO": "BLAZON MARBLES LIMITED",
        "BLBLEND.BO": "BLUE BLENDS",
        "BLBLIMITED.BO": "BLB LTD.",
        "BLBLNDS.BO": "BLUE BLENDS",
        "BLCISER.BO": "BLUE CIRCLE SERVICES LTD.",
        "BLCISER6.BO": "BLCISER6.BO",
        "BLEBLNI.BO": "BLUBLEND IND",
        "BLKASHYAP.BO": "B L Kashyap & Sons Limited",
        "BLOOM.BO": "Bloom Dekor Limited",
        "BLUBLND-B.BO": "Blue Blends (India) Ltd.",
        "BLUCHIP.BO": "Bluechip Stockspin Ltd.",
        "BLUEBIRD.BO": "BLUE BIRD (INDIA) LTD.",
        "BLUECHIP.BO": "BLUE CHIP INDIA LTD.",
        "BLUEDART.BO": "Blue Dart Express Ltd.",
        "BLUEDART6.BO": "BLUEDART6.BO",
        "BLUESTARCO.BO": "BLUE STAR LTD.",
        "BLUESTARCO6.BO": "BLUESTARCO6.BO",
        "BMBMUMG.BO": "BMB Music & Magnetics Limited",
        "BNALTD.BO": "B&A Ltd.",
        "BNANJEN.BO": "B.nanji Enterprises Ltd",
        "BNKCAP.BO": "BNK Capital Markets Ltd.",
        "BNL.BO": "Beekay Niryat Limited",
        "BNRUDY.BO": "BNR Udyog Ltd.",
        "BOBSHELL.BO": "BOBSHELL ELECTRODES LTD.",
        "BOMBPOT.BO": "BOMBAY POTTERIES & TILES LTD.",
        "BOMBWIR.BO": "BOMBAY WIRE ROPES LTD.",
        "BOMOXY-B1.BO": "Bombay Oxygen Corporation Limited",
        "BORAX.BO": "Borax Morarji Limited",
        "BOROSILBBPH.BO": "BOROSIL*",
        "BOSCHBBPH.BO": "BOSCH LTD*",
        "BOSCHLTD.BO": "BOSCH LTD.",
        "BOSCHLTD4.BO": "BOSCHLTD4.BO",
        "BOSTONTEK.BO": "BOSTON TEKNOWSYS (INDIA) LTD",
        "BPCAP.BO": "B. P. CAPITAL LTD",
        "BPL.BO": "BPL Limited",
        "BPTEX.BO": "BLUE PEARL TEXSPIN LIMITED",
        "BRAHMANAN.BO": "Brahmanand Himghar Ltd.",
        "BRANDHOUSE6.BO": "BRANDHOUSE6.BO",
        "BRFL6.BO": "BRFL6.BO",
        "BRIGADE.BO": "Brigade Enterprises Ltd.",
        "BRIGHTBR.BO": "Bright Brothers Limited",
        "BRITANNIA6.BO": "BRITANNIA6.BO",
        "BRITBRBBPH.BO": "BRIGHT BRO*",
        "BROADCAST.BO": "Broadcast Initiatives Ltd.",
        "BROOKS.BO": "BROOKS LABORATORIES LTD.",
        "BRPL.BO": "BANSAL ROOFING PRODUCTS LTD",
        "BRUSHMAN.BO": "Brushman (India) Limited",
        "BSILTD.BO": "BSI LTD.",
        "BSL.BO": "BSL Limited",
        "BSLFEFS1DG.BO": "BIRLA SUN LIFE MUTUAL FUND - B",
        "BSLFEFS1DN.BO": "BIRLA SUN LIFE MUTUAL FUND - B",
        "BSLFEFS1RG.BO": "BIRLA SUN LIFE MUTUAL FUND- BI",
        "BSLFEFS1RN.BO": "BIRLA SUN LIFE MUTUAL FUND- BI",
        "BSLFEFS2DG.BO": "BIRLA SUN LIFE MUTUAL FUND- B",
        "BSLFEFS2DN.BO": "BIRLA SUN LIFE MUTUAL FUND- B",
        "BSLFEFS2RG.BO": "BIRLA SUN LIFE MUTUAL FUND- BI",
        "BSLFEFS2RN.BO": "BIRLA SUN LIFE MUTUAL FUND- BI",
        "BSLFEFS3DG.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS3DN.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS3RG.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS3RN.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS4DG.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS4DN.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS4RG.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS4RN.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS5DG.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS5DN.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS5RG.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS5RN.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS6DG.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS6DN.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS6RG.BO": "Birla Sun Life Mutual Fund",
        "BSLFEFS6RN.BO": "Birla Sun Life Mutual Fund",
        "BSLGOLDETF.BO": "BIRLA SUN LIFE MUTUAL FUND - B",
        "BSLIMITED.BO": "BS LTD.",
        "BUDGEBUDGE.BO": "BUDGE BUDGE COMPANY LIMITED",
        "BUTTERFLY.BO": "BUTTERFLY GANDHIMATHI APPLIANC",
        "BWLLTD.BO": "BWL LTD.",
        "CADILAHC6.BO": "CADILAHC6.BO",
        "CAIRN.BO": "Cairn India Limited",
        "CAIRN4.BO": "CAIRN4.BO",
        "CAIRNBBPH.BO": "CAIRN*",
        "CALCOM.BO": "Calcom Visions Ltd.",
        "CALSREF.BO": "Cals Refineries Limited",
        "CAMEXLTD.BO": "Camex Ltd.",
        "CAMLINFIN.BO": "CAMLIN FINE SCIENCES LTD.",
        "CAMPHOR.BO": "Camphor & Allied Products Ltd.",
        "CANFINHOME.BO": "Can Fin Homes Ltd.",
        "CAPF.BO": "CAPITAL FIRST LTD.",
        "CAPFIN.BO": "Capfin India Limited",
        "CAPITALT.BO": "Capital Trust Ltd.",
        "CAPPIPES.BO": "Captain Pipes Limited",
        "CAPPL.BO": "Caplin Point Laboratories Ltd",
        "CAPRIHANS.BO": "CAPRIHANS INDIA LTD.",
        "CARBORUNIV.BO": "Carborundum Universal Limited",
        "CARBORUNIV6.BO": "CARBORUNIV6.BO",
        "CAREERP.BO": "CAREER POINT LTD.",
        "CARERATING.BO": "CARE Ratings Limited",
        "CAREWELL.BO": "CAREWELL.BO",
        "CARONA.BO": "CARONA LTD.",
        "CASTROLIND.BO": "CASTROL INDIA LTD.",
        "CCL.BO": "CCL PRODUCTS (INDIA) LTD.",
        "CCLINTER.BO": "CCL International Limited",
        "CDRHLTH.BO": "CDR HEALTH CARE LTD.",
        "CEATFIN.BO": "CEATFIN.BO",
        "CEATLTD.BO": "CEAT LTD.",
        "CEBBCO.BO": "COMMERCIAL ENGINEERS & BODY BU",
        "CELESTIAL.BO": "Celestial Biolabs Ltd.",
        "CELUPRO.BO": "CELLULOSE PRODUCTS OF INDIA LT",
        "CENTENKA.BO": "Century Enka Ltd.",
        "CENTEXT.BO": "CENTURY EXTRUSIONS LTD.",
        "CENTPROV.BO": "The Central Provinces Railways Company Limited",
        "CENTRUM.BO": "Centrum Capital Limited",
        "CENTURYPLY.BO": "CENTURY PLYBOARDS (I) LTD.",
        "CERA.BO": "CERA SANITARYWARE LTD.",
        "CESC.BO": "CESC Limited",
        "CESC4.BO": "CESC4.BO",
        "CESL.BO": "CES LIMITED",
        "CGCL.BO": "CAPRI GLOBAL CAPITAL LIMITED",
        "CGIMPEX.BO": "C.G.IMPEX LTD.",
        "CHABRASP.BO": "CHHABRA SPINNERS LTD.",
        "CHAININ.BO": "CHAIN IMPEX LTD.",
        "CHAMPFIN.BO": "CHAMPION FINSEC LTD.",
        "CHANDRAP.BO": "Chandra Prabhu International Ltd.",
        "CHBRE51.BO": "CHAM BR DIST",
        "CHEMFALKAL.BO": "CHEMFAB ALKALIS LTD.",
        "CHEMIESYNT.BO": "Chemiesynth (Vapi) Limited",
        "CHEMXSC.BO": "CHEMXSC.BO",
        "CHENNPETRO6.BO": "CHENNPETRO6.BO",
        "CHETAKS.BO": "CHETAK SPINTEX LTD.",
        "CHEVIOT.BO": "Cheviot Co. Ltd.",
        "CHISEL.BO": "CHISEL & HAMMER (MOBEL) LIMITE",
        "CHITRTX.BO": "Chitradurga Spintex Limited",
        "CHLLTD.BO": "CHL Ltd.",
        "CHMBBRW.BO": "Chambal Breweries & Distilleries Ltd",
        "CHOICEIN.BO": "Choice International Limited",
        "CHOKGLB.BO": "CHOKHANI GLOBAL EXPRESS LTD.",
        "CHOKINT.BO": "CHOKHANI INTERNATIONAL LTD.",
        "CHOKSI.BO": "Choksi Imaging Ltd.",
        "CHOKSILA.BO": "Choksi Laboratories Ltd",
        "CHOKSITUQ.BO": "CHOKSI TUBE CO.LTD.",
        "CHOLAFIN.BO": "CHOLAMANDALAM INVESTMENT AND F",
        "CHROMATIC.BO": "CHROMATIC INDIA LTD.",
        "CIL.BO": "Citizen Infoline Ltd.",
        "CIMMCO.BO": "Cimmco Ltd",
        "CINELINE.BO": "CINELINE INDIA LIMITED",
        "CINEVISTA.BO": "CINEVISTA LTD.",
        "CIPLA.BO": "Cipla Limited",
        "CIPLA6.BO": "CIPLA6.BO",
        "CISTRO.BO": "Cistro Telelink Ltd",
        "CITL.BO": "Consecutive Investments & Trad",
        "CITYLIF.BO": "CITY LIFTS (INDIA) LTD.",
        "CITYMAN.BO": "Cityman Ltd",
        "CITYONLINE.BO": "City Online Services Limited",
        "CJGEL.BO": "C.J. Gelatine Products Ltd.",
        "CLARICH.BO": "CLARICH.BO",
        "CLARIND.BO": "CLARO INDIA LTD.",
        "CLARIS.BO": "CLARIS LIFESCIENCES LTD.",
        "CLASPRS.BO": "CLASSIC PRESS (INTERNATIONAL)",
        "CLLIMITED.BO": "Crescent Leasing Limited",
        "CMAHENDRA6.BO": "CMAHENDRA6.BO",
        "CMC.BO": "CMC Limited",
        "CMI.BO": "CMI Limited",
        "CMIFPE.BO": "CMI FPE Ltd",
        "CML.BO": "CREATIVE MERCHANTS LTD",
        "CMMQ.BO": "CMM BROADCASTING NETWORK LTD.",
        "CNIRESLTD.BO": "CNI Research Ltd",
        "CNSDSECBBPH.BO": "CONSOL SEC*",
        "COARO.BO": "Coastal Roadways Limited",
        "COASTCORP.BO": "COASTAL CORPORATION LTD.",
        "COCHINM.BO": "Cochin Minerals & Rutile Ltd.",
        "COCHMAL.BO": "COCHIN MALABAR ESTATES & INDUS",
        "COLINZ.BO": "Colinz Laboratories Ltd.",
        "COLPAL.BO": "COLGATE-PALMOLIVE (INDIA) LTD.",
        "COLPAL4.BO": "COLGATE-PALMOLIVE (INDIA) LTD",
        "COMCL.BO": "COMFORT COMMOTRADE LTD.",
        "COMDI.BO": "CDI International Limited",
        "COMFINCAP.BO": "COMFORT FINCAP LTD.",
        "COMPSKIL.BO": "COMPUTERSKILL LTD.",
        "COMPUAGE.BO": "Compuage Infocom Ltd.",
        "COMPUPN.BO": "Computer Point Ltd.",
        "CONART.BO": "Conart Engineers Limited",
        "CONCOR.BO": "Container Corporation of India Ltd.",
        "CONCOR4.BO": "CONCOR4.BO",
        "CONCURINF.BO": "CONCURRENT (INDIA) INFRASTRUCT",
        "CONEQUE.BO": "CONDEQUIP ENGINEERS (INDIA) LT",
        "CONTICON.BO": "Continental Controls Ltd.",
        "CONTILI.BO": "Contil India Ltd",
        "CONTROLPR.BO": "Control Print Ltd",
        "CORAL-HUB.BO": "CORAL HUB LIMITED",
        "CORALAB.BO": "Coral Laboratories Limited",
        "COROMANDEL.BO": "COROMANDEL INTERNATIONAL LTD.",
        "COSCO.BO": "Cosco (India) Limited",
        "COSMOFE.BO": "Cosmo Ferrites Limited",
        "COUNCODOS.BO": "Country Condo'S Limited",
        "COVIDH.BO": "COVIDH",
        "COX&KINGS.BO": "COX & KINGS LIMITED",
        "CPECLTD.BO": "CPEC LTD.",
        "CPL.BO": "CAPTAIN POLYPLAST LTD",
        "CPSEETF.BO": "CPSE ETF",
        "CRANESSOFT6.BO": "CRANESSOFT6.BO",
        "CRANEX.BO": "Cranex Limited",
        "CRAVATEX.BO": "Cravatex Limited",
        "CRBARIH.BO": "ARIHANT MANGAL GROWTH SCHEME-C",
        "CRBSHAR.BO": "CRB SHARE CUSTODIAN SERVICES L",
        "CRDFINL.BO": "CREDENTI FIN",
        "CREATIVE.BO": "Creative Eye Ltd.",
        "CREATIVEYE.BO": "CREATIVE EYE LTD.",
        "CREDENCE.BO": "CREDENCE SOUND & VISION LTD.",
        "CRESSAN.BO": "Cressanda Solutions Ltd.",
        "CREST.BO": "CREST",
        "CRESTANI.BO": "Crest Animation Studios Limited",
        "CREWBOS.BO": "Crew B.O.S. Products Limited",
        "CREWBOS6.BO": "CREWBOS6.BO",
        "CRISIL.BO": "CRISIL Limited",
        "CRISIL6.BO": "CRISIL6.BO",
        "CRISILBBPH.BO": "CRISIL*",
        "CRMFGETF.BO": "CANARA ROBECO MUTUAL FUND - CA",
        "CROMAKM.BO": "CROMAKEM LTD.",
        "CROMPGREAV6.BO": "CROMPGREAV6.BO",
        "CROMPTBBPH.BO": "CROMPTONGRE*",
        "CROWNTOURS.BO": "CROWN TOURS LTD",
        "CRSTCHM.BO": "Crestchem Limited",
        "CSSTECH.BO": "COSYN Limited",
        "CSURGSU.BO": "Centenial Surgical Suture, Ltd.",
        "CTIL.BO": "CTIL LTD.",
        "CTL.BO": "CAPITAL TRADE LINKS LTD",
        "CUB6.BO": "CUB6.BO",
        "CUBEXTUB.BO": "CUBEX TUBINGS LTD.",
        "CUMMINSIND.BO": "CUMMINS INDIA LTD.",
        "CUPID.BO": "Cupid Ltd.",
        "CURESPEC.BO": "CURE SPECTS LASERS LTD.",
        "CVILINFRA.BO": "CVIL INFRA LTD.",
        "CYBERMAT.BO": "CybermateInfotek Limited",
        "CYBERSPACE.BO": "CYBERSPACE INFOSYS LTD.",
        "CYIENT.BO": "CYIENT LIMITED",
        "D3YRCEEDDP.BO": "DSP BlackRock Mutual Fund",
        "D3YRCEEDG.BO": "DSP BlackRock Mutual Fund",
        "D3YRCEERDP.BO": "DSP BlackRock Mutual Fund",
        "D3YRCEERG.BO": "DSP BlackRock Mutual Fund",
        "DABUR.BO": "Dabur India Ltd.",
        "DAICHI.BO": "Dai-Ichi Karkaria Limited",
        "DAICHIBBPH.BO": "DAI ICH KAR*",
        "DAL.BO": "dynamic Archistructures Limite",
        "DALMIABHA.BO": "DALMIA BHARAT LTD.",
        "DARJEELING.BO": "Darjeeling Ropeway Company Lim",
        "DATAMATICS.BO": "DATAMATICS GLOBAL SERVICES LTD",
        "DATARSW-B.BO": "DATAR SWITCHGEAR LTD.",
        "DAZZEL.BO": "Dazzel Confindive Ltd.",
        "DBCORP.BO": "D. B. Corp Limited",
        "DBSTOCKBRO.BO": "DB (INTERNATIONAL) STOCK BROKE",
        "DCHL6.BO": "DCHL6.BO",
        "DCHLBBPH.BO": "DECCAN CHR*",
        "DCM.BO": "DCM Ltd.",
        "DCMSHRIRAM.BO": "DCM SHRIRAM LIMITED",
        "DCMSLBBPH.BO": "DCMSL*",
        "DCW.BO": "DCW Limited",
        "DECANBRG.BO": "Deccan Bearings Ltd",
        "DECNGOLD.BO": "Deccan Gold Mines Ltd",
        "DECOMIC.BO": "Deco-Mica Limited",
        "DECPO.BO": "Deccan Polypacks Ltd.",
        "DEEPAKFERT6.BO": "DEEPAKFERT6.BO",
        "DEEPAKNI.BO": "Deepak Nitrite Ltd.",
        "DEEPAKSP.BO": "Deepak Spinners Limited",
        "DELTACORP.BO": "Delta Corp Limited",
        "DELTAMAGNT.BO": "DELTA MAGNETS LTD.",
        "DELTAPO.BO": "DELTA POLYSTERS LTD.",
        "DELTRON.BO": "Deltron Ltd.",
        "DEN.BO": "DEN Networks Limited",
        "DEN6.BO": "DEN6.BO",
        "DENISCHEM.BO": "DENIS CHEM LAB LTD",
        "DENORA.BO": "De Nora India Limited",
        "DERPC.BO": "Mitshi India Limited",
        "DESHRAK.BO": "Desh Rakshak Aushdhalaya Limited",
        "DEVFA.BO": "DEV FASTENERS LTD.",
        "DEVIKA.BO": "Dharti Proteins Ltd",
        "DEVINE.BO": "Devine Impex Limited",
        "DHABRIYA.BO": "Dhabriya Polywood Limited",
        "DHANADACO.BO": "DHANADA CORPORATION LTD.",
        "DHANCOT.BO": "Dhanlaxmi Cotex Ltd.",
        "DHANLEELA.BO": "DHANLEELA INVESTMENTS & TRADIN",
        "DHANROTO.BO": "Dhanalaxmi Roto Spinners Ltd",
        "DHANUKACOM.BO": "DHANUKA COMMERCIAL LTD",
        "DHENUBUILD.BO": "DHENU BUILDCON INFRA LTD.",
        "DHINDIA.BO": "D&H INDIA LTD",
        "DHPIND.BO": "DHP India Ltd",
        "DHRUVCA.BO": "Dhruva Capital Services Ltd.",
        "DHRUVES.BO": "Dhruv Estates Ltd.",
        "DHTUFRG.BO": "DHATU FORGE LTD.",
        "DHYANAFIN.BO": "DHYANA FINSTOCK LTD",
        "DICIND.BO": "DIC INDIA LTD.",
        "DIGJAM.BO": "Digjam Ltd",
        "DIL.BO": "Dil Ltd.",
        "DION.BO": "DION GLOBAL SOLUTIONS LTD.",
        "DISAQ.BO": "Disa India Ltd",
        "DITCO.BO": "Decorous Investment and Tradin",
        "DIVISLAB.BO": "Divi's Laboratories Limited",
        "DIVISLAB4.BO": "DIVISLAB4.BO",
        "DIVSHKT.BO": "Divyashakti Granites Ltd.",
        "DJSSS.BO": "Djs Stock & Shares Ltd",
        "DLF.BO": "DLF Limited",
        "DLF4.BO": "DLF4.BO",
        "DLINKINDIA.BO": "D-LINK (INDIA) LTD",
        "DOONVAL.BO": "DOON VALLEY RICE LTD.",
        "DOTCOM.BO": "DOT COM GLOBAL LTD.",
        "DOWELWE.BO": "DOWELLS ELEKTRO WERKE LTD.",
        "DPL.BO": "DPL",
        "DRDATSONS.BO": "DR.DATSONS LABS LIMITED",
        "DREDGECORP.BO": "DREDGING CORPORATION OF INDIA",
        "DRREDDY.BO": "Dr. Reddy's Laboratories Ltd.",
        "DRSABHP.BO": "DR. SABHARWALS MFG. LABS. LTD",
        "DSKULKARNI6.BO": "DSKULKARNI6.BO",
        "DUCTA.BO": "DUCK TARPAULINS LTD.",
        "DUJOHN.BO": "DUJOHN LABORATORIES LTD.",
        "DUNE.BO": "Dune Mercantile Ltd.",
        "DUNLOP-B1.BO": "DUNLOP India Ltd.",
        "DUROPACK.BO": "Duro Pack Limited",
        "DYNAVSN.BO": "Dynavision Ltd.",
        "DYNMICR.BO": "DYNAMIC MICROSTEPPERS LTD.",
        "DYNPRO.BO": "Dynemic Products Limited",
        "EASTRED.BO": "Eastern Treads Ltd.",
        "EASUNREYRL.BO": "EASUN REYROLLE LTD.",
        "ECLERX.BO": "eClerx Services Limited",
        "ECLERX6.BO": "ECLERX6.BO",
        "ECLERXBBPH.BO": "ECLERX*",
        "ECOPLAST.BO": "Ecoplast Limited",
        "ECORECO.BO": "ECO RECYCLING LTD.",
        "EDDYCUR.BO": "EDDY CURRENT CONTROLS (I) LTD.",
        "EDL.BO": "Empee Distilleries Limited",
        "EDSL.BO": "EDYNAMICS SOLUTIONS LTD.",
        "EDUCOMP.BO": "Educomp Solutions Limited",
        "EDUEXEL.BO": "EDUEXEL INFOTAINMENT LIMITED",
        "EICHERMOT6.BO": "EICHERMOT6.BO",
        "EIDPARRY.BO": "E.I.D.- Parry (India) Limited",
        "EIDPARRY6.BO": "EIDPARRY6.BO",
        "EIHOTEL.BO": "EIH LTD.",
        "EIMCOELECO.BO": "EIMCO ELECON (INDIA) LTD.",
        "EKC.BO": "Everest Kanto Cylinder Limited",
        "ELANTAS.BO": "ELANTAS Beck India Limited",
        "ELBEE.BO": "ELBEE SERVICES LTD.",
        "ELCONFN.BO": "ELCONFN.BO",
        "ELDERHCL.BO": "Elder Health Care Limited",
        "ELDERPHARM6.BO": "ELDERPHARM6.BO",
        "ELECTCAST6.BO": "ELECTCAST6.BO",
        "ELECTHERM.BO": "ELECTROTHERM (INDIA) LTD.",
        "ELEXT.BO": "ELECTREX (INDIA) LTD.",
        "ELFORGE.BO": "El Forge Ltd.",
        "ELIXIR.BO": "Elixir Capital Limited",
        "ELPROINTL.BO": "ELPRO INTERNATIONAL LTD.",
        "ELQPO.BO": "ELQUE POLYESTERS LTD.",
        "ELTROL.BO": "ELTROL LTD.",
        "EMAINDIA.BO": "EMA India Ltd.",
        "EMAMILTD.BO": "EMAMI LTD.",
        "EMCO.BO": "EMCO Limited",
        "EMERGY.BO": "EMERGY PHAARMA LTD.",
        "EMKAR.BO": "EMKAY AROMATICS LTD.",
        "EMMSONS.BO": "Emmsons International Limited",
        "EMPHOTR.BO": "EMPHOTR.BO",
        "ENGINERSIN.BO": "ENGINEERS INDIA LTD.",
        "ENGINERSIN6.BO": "ENGINERSIN6.BO",
        "ENJNATF.BO": "ENJAYES NATURAL FLAVOURS LTD.",
        "ENKEIWHEL.BO": "ENKEI WHEELS (INDIA) LTD.",
        "ENSOSECUT.BO": "ENSO SECUTRACK LTD.",
        "ENTEGRA.BO": "Entegra Ltd",
        "ENTRINT.BO": "Enterprise International Limited",
        "ENVAIREL.BO": "Envair Electrodyne Ltd.",
        "EONBBPH.BO": "EONELEC*",
        "EPCIN.BO": "EPC Industrie Ltd.",
        "EPSOMPRO.BO": "Epsom Properties Ltd",
        "ERABUILD.BO": "ERA BUILDSYS LIMITED",
        "ERAINFRA6.BO": "ERAINFRA6.BO",
        "ESABINDIA.BO": "ESAB India Limited",
        "ESARIND.BO": "Esaar India Ltd",
        "ESCORTS.BO": "Escorts Limited",
        "ESCORTS6.BO": "ESCORTS6.BO",
        "ESKAY.BO": "Eskay K'n'IT (India) Limited",
        "ESQRMON.BO": "ESQUIRE MONEY GUARANTEES LTD.",
        "ESSDEE6.BO": "ESSDEE6.BO",
        "ESSELPRO.BO": "Essel Propack Limited",
        "ESSJSYN.BO": "ESSJAY SYNTHETICS LTD.",
        "ESSMCAT.BO": "ESSEM CATALYST LTD.",
        "ESTPP.BO": "ESTAR INFOPP",
        "ETIL.BO": "Econo Trade (India) Limited",
        "ETPCORP.BO": "ETP CORPORATION LTD.",
        "ETT.BO": "ETT LTD",
        "EUROMULTI.BO": "EURO MULTIVISION LTD.",
        "EVERESTO.BO": "Everest Organics Limited",
        "EVERLON.BO": "Everlon Synthetics Ltd",
        "EVINIX.BO": "EVINIX ACCESSORIES LTD.",
        "EXCAST.BO": "EXCEL CASTRONICS LIMITED",
        "EXCELCROP.BO": "EXCEL CROP CARE LTD.",
        "EXTCO.BO": "Extol Commercial Ltd",
        "FABWRT.BO": "FABWRTH IND",
        "FACTENT.BO": "Fact Enterprise Ltd",
        "FAGBEARING.BO": "Fag Bearings India Ltd.",
        "FAIRDSY.BO": "Fairdeal Filaments Ltd",
        "FARMAXIND.BO": "Farmax India Limited",
        "FAZE3Q.BO": "Faze Three Ltd.",
        "FDC.BO": "FDC Limited",
        "FDC6.BO": "FDC6.BO",
        "FDCLTDBBPH.BO": "FDC LIMITED*",
        "FEDERALBNK6.BO": "FEDERALBNK6.BO",
        "FEINDIALTD.BO": "FE (INDIA) LTD",
        "FENOPLAS.BO": "Fenoplast Ltd.",
        "FERVENTSYN.BO": "FERVENT SYNERGIES LTD.",
        "FFPL.BO": "Foundry Fuel Products Ltd.",
        "FGP.BO": "FGP Ltd.",
        "FIBERWEB.BO": "Fiberweb (India) Ltd.",
        "FILAMENT.BO": "FILAMENTS INDIA LTD.",
        "FILATEX.BO": "Filatex India Ltd.",
        "FILTRA.BO": "Filtra Consultants and Enginee",
        "FILTRON.BO": "FILTRON ENGINEERS LTD.",
        "FINAVENT.BO": "Finaventure Capital Limited",
        "FINELINE.BO": "Fine-Line Circuits Limited",
        "FINPIPE6.BO": "FINPIPE6.BO",
        "FIRSTLEASE.BO": "First Leasing Company of India Ltd.",
        "FISCHER.BO": "Fischer Chemic Ltd.",
        "FLEETWL.BO": "FLEETWELD (INDIA) LTD.",
        "FLEXITUFF.BO": "FLEXITUFF INTERNATIONAL LTD.",
        "FLUIDOM.BO": "Fluidomat Ltd.",
        "FMGOETZE.BO": "FEDERAL-MOGUL GOETZE (INDIA) L",
        "FMNL.BO": "FUTURE MARKET NETWORKS LTD.",
        "FORBESCO.BO": "Forbes & Company Limited",
        "FORINTL.BO": "FORTUNE INTERNATIONAL LTD.",
        "FOSECOIND.BO": "FOSECO INDIA LTD.",
        "FRASER.BO": "Fraser And Company Limited",
        "FRL4.BO": "FRL4.BO",
        "FRL6.BO": "FRL6.BO",
        "FRLDVR.BO": "FUTURE ENTERPRISES LTD",
        "FRONTCAP.BO": "FRONTIER CAPITAL LIMITED",
        "FRONTCORP.BO": "Frontline Corporation Limited",
        "FRONTIER.BO": "Frontier Informatics Limited",
        "FRONTSP.BO": "Frontier Springs Ltd.",
        "FRSHTRP.BO": "Freshtrop Fruits Limited",
        "FRUTION.BO": "FRUITION VENTURE LTD",
        "FSL.BO": "Firstsource Solutions Limited",
        "FUFITIN.BO": "Fusion Fittings (I) Limited",
        "FUTSOL.BO": "FUTURISTIC SOLUTIONS LTD.",
        "FUTURAPOLY.BO": "FUTURA POLYESTERS LTD.",
        "GABRIEL.BO": "Gabriel India Limited",
        "GAGANPO.BO": "GAGAN POLYCOT INDIA LTD.",
        "GAIL.BO": "GAIL (India) Limited",
        "GAIL4.BO": "GAIL4.BO",
        "GAILBBPH.BO": "GAIL*",
        "GAJRA.BO": "Gajra Bevel Gears Ltd.",
        "GALLISPAT.BO": "GALLANTT ISPAT LTD.",
        "GALLOPENT.BO": "GALLOPS ENTERPRISE LTD.",
        "GALXBRG.BO": "GALAXY BEARINGS LTD.",
        "GAMIE.BO": "Gamma Infoway Exalt Ltd.",
        "GAMMONIND.BO": "Gammon India Limited",
        "GAMMONIND6.BO": "GAMMONIND6.BO",
        "GANDHHO.BO": "Gandhinagar Enterprise Limited",
        "GANDHITUBE.BO": "GANDHI SPECIAL TUBES LTD.",
        "GANECOS.BO": "GANESHA ECOSPHERE LTD.",
        "GANESHBE.BO": "Ganesh Benzoplast",
        "GANESHHOUC.BO": "GANESH HOUSING CORPORATION LTD",
        "GANFNDR.BO": "GANESH FOUNDRY & CASTINGS LTD.",
        "GARDENSILK.BO": "Garden Silks Mills Ltd.",
        "GARGFUR.BO": "Garg Furnace Ltd",
        "GARNETINT.BO": "Garnet International Limited",
        "GARWALLROP.BO": "Garware-Wall Ropes Ltd.",
        "GARWARBBPH.BO": "GARWAREWAL*",
        "GARWARPOLY.BO": "Garware Polyester Limited",
        "GARWSYN.BO": "Garware Synthetics Limited",
        "GATI.BO": "Gati Ltd",
        "GAYATRIBI.BO": "Gayatri BioOrganics Limited",
        "GCMCAPI.BO": "GCM CAPITAL ADVISORS LTD",
        "GCVSERV.BO": "GCV SERVICES LIMITED",
        "GDL.BO": "Gateway Distriparks Limited",
        "GDL6.BO": "GDL6.BO",
        "GEE.BO": "GEE Limited",
        "GEECEEBBPH.BO": "GEECEEVEN*",
        "GEMINIBBPH.BO": "GEMINI COM*",
        "GEMSPIN.BO": "Gem Spinners India Ltd.",
        "GENELEC.BO": "GENELEC LTD.",
        "GENESYS.BO": "Genesys International Corporation Limited",
        "GENIUSCO.BO": "Genus Commu Trade Ltd",
        "GENNEX.BO": "Gennex Laboratories Limited",
        "GEODESIC.BO": "GEODESIC LTD.",
        "GEODESIC6.BO": "GEODESIC6.BO",
        "GEODLTDBBPH.BO": "GEOD LTD*",
        "GEOMETRIC.BO": "Geometric Limited",
        "GEOMETRIC6.BO": "GEOMETRIC6.BO",
        "GGDANDE.BO": "GG Dandekar Machine Works Ltd.",
        "GGGRAN.BO": "Gee Gee Granites Ltd.",
        "GHCL.BO": "GHCL Limited",
        "GILLANDERS.BO": "GILLANDERS ARBUTHNOT & CO.LTD.",
        "GILLETTE.BO": "Gillette India Limited",
        "GILTPKG.BO": "GILT PACK LTD.",
        "GINISILK.BO": "Gini Silk Mills Limited",
        "GINNIFILA.BO": "GINNI FILAMENTS LTD.",
        "GIRIRAJ.BO": "GIRIRAJ PRINT PLAST LTD.",
        "GIRNFIB.BO": "GIRNAR FIBRES LTD.",
        "GITNJLIBBPH.BO": "GITANJALI GE",
        "GKB.BO": "GKB Ophthalmics Ltd",
        "GKCONS.BO": "G.K. Consultants Limited",
        "GLDTORE.BO": "GOLDEN TOURIST RESORTS AND DEV",
        "GLEITLAI.BO": "GLEITLAGER (INDIA) LTD.",
        "GLFL.BO": "Gujarat Lease Financing Limited",
        "GLITTEKG.BO": "Glittek Granites Ltd.",
        "GLOBAL.BO": "GLOBAL LAND MASTERS CORPORATIO",
        "GLOBALVECT.BO": "GLOBAL VECTRA HELICORP LTD.",
        "GLOBSYN.BO": "GLOBAL SYNTEX (BHILWARA) LTD.",
        "GLOBUSCON.BO": "GLOBUS CONSTRUCTORS & DEVELOPE",
        "GLOBUSSPR.BO": "Globus Spirits Ltd.",
        "GLODYNE6.BO": "GLODYNE6.BO",
        "GLOKNIT.BO": "GLOBAL KNITFAB LTD.",
        "GLOSTER.BO": "GLOSTER LTD",
        "GMBREW.BO": "GM Breweries Ltd",
        "GMDCLTD6.BO": "GMDCLTD6.BO",
        "GMLM.BO": "Gaurav Mercantile Limited",
        "GMM.BO": "GMM Pfaudler Ltd.",
        "GMRINFRA4.BO": "GMRINFRA4.BO",
        "GNRL.BO": "GUJARAT NATURAL RESOURCES LIMI",
        "GOACARBON.BO": "GOA CARBON LTD.",
        "GOAFRUT.BO": "GOA FRUIT SPECIALITIES LTD.",
        "GOCLCORP.BO": "GOCL Corporation Limited",
        "GODFRYPHLP.BO": "Godfrey Phillips India Limited",
        "GODFRYPHLP6.BO": "GODFRYPHLP6.BO",
        "GODREJIND4.BO": "GODREJIND4.BO",
        "GODREJPROP.BO": "GODREJ PROPERTIES LTD",
        "GOGIACAP.BO": "Gogia Capital Services Ltd.",
        "GOLCA.BO": "Golden Carpets Ltd",
        "GOLDBEES.BO": "GOLDMAN SACHS GOLD EXCHANGE TR",
        "GOLDCORP.BO": "GOLDCREST CORPORATION LIMITED",
        "GOLDENGOEN.BO": "GOLDEN GOENKA FINCORP LIMITED",
        "GOLDENPROP.BO": "GOLDENPROP.BO",
        "GOLDENTOBC.BO": "GOLDEN TOBACCO LTD.",
        "GOLDIAM.BO": "GOLDIAM INTERNATIONAL LTD.",
        "GOLDIMBBPH.BO": "GOLDIAM INT*",
        "GOLDLINE.BO": "GOLD LINE INTERNATIONAL FINVES",
        "GOLDMUL.BO": "GOLD MULTIFAB LTD.",
        "GOLDSHARE.BO": "UTI Mutual Fund - UTI-Gold Exchange Traded Fund",
        "GONTER.BO": "Gontermann-Peipers (India) Limited",
        "GOODLUC.BO": "Goodluck India Limited",
        "GOODRICKE.BO": "GOODRICKE GROUP LTD.",
        "GOPALA.BO": "Gopala Polyplast Ltd.",
        "GOTHIPL.BO": "Gothi Plascon (India) Limited",
        "GOYALASS.BO": "GOYAL ASSOCIATES LTD.",
        "GPCL.BO": "Gala Print City Limited",
        "GPL.BO": "Grandeur Products Limited",
        "GRADBBPH.BO": "GRADIENTE",
        "GRADIENTE.BO": "GRADIENTE INFOTAINMENT LTD.",
        "GRANDFONRY.BO": "GRAND FOUNDRY LTD.",
        "GRANULES.BO": "Granules India Limited",
        "GRAPHITE.BO": "Graphite India Ltd.",
        "GRAUWEIL.BO": "Grauer & Weil (India) Ltd.",
        "GRAVITA.BO": "GRAVITA INDIA LTD.",
        "GRAVITY.BO": "Gravity (India) Limited",
        "GREAVESCOT6.BO": "GREAVESCOT6.BO",
        "GREENFIELD.BO": "MUDUNURU LIMITED",
        "GRFLDCO.BO": "GREENFIELD CORP.LTD.",
        "GRINDWELL.BO": "GRINDWELL NORTON LTD.",
        "GRMOVER.BO": "GRM Overseas Ltd.",
        "GROVY.BO": "Grovy India Limited",
        "GRPLTD.BO": "GRP LTD.",
        "GSFC6.BO": "GSFC6.BO",
        "GSKCONS6.BO": "GSKCONS6.BO",
        "GSLINDL.BO": "GSL (INDIA) LTD.",
        "GSPL.BO": "Gujarat State Petronet Limited",
        "GSPL4.BO": "GSPL4.BO",
        "GTL.BO": "GTL Ltd.",
        "GUJARTH.BO": "GUJARAT ARTH LTD.",
        "GUJBOROS.BO": "Gujarat Borosil Limited",
        "GUJBP.BO": "GUJARAT BULK PACKS LTD.",
        "GUJCMDS.BO": "Gujchem Distillers India Ltd",
        "GUJCONT.BO": "GUJARAT CONTAINERS LTD.",
        "GUJCOTEX.BO": "Gujarat Cotex Ltd.",
        "GUJCYPROM.BO": "GUJARAT CYPROMET LTD.",
        "GUJFILA.BO": "GUJARAT FILAMENTS LTD.",
        "GUJFISC.BO": "GUJARAT FISCON LTD.",
        "GUJFLUORO6.BO": "GUJFLUORO6.BO",
        "GUJINJEC.BO": "GUJARAT INJECT (KERALA) LTD.",
        "GUJINTRX.BO": "Gujarat Intrux Limited",
        "GUJINV.BO": "Gujarat Investa Ltd.",
        "GUJNFLY.BO": "Gujarat Narmada Flyash Company Limited",
        "GUJNRECOKE.BO": "GUJARAT NRE COKE LTD.",
        "GUJNRECOKE6.BO": "GUJNRECOKE6.BO",
        "GUJNREDVR.BO": "GUJARAT NRE COKE LTD",
        "GUJPETR.BO": "Gujarat Petrosynthese Ltd.",
        "GUJRFTO.BO": "GUJARAT REFRACTORIES LTD.",
        "GUJTERC.BO": "Gujarat Terce Laboratories Ltd.",
        "GUJTEXSP.BO": "GUJARAT TEXSPIN LTD.",
        "GUJTHEM.BO": "Gujarat Themis Biosyn Ltd.",
        "GUJTLRM.BO": "Gujarat Toolroom Limited",
        "GUJWDGE.BO": "GUJARAT WEDGE WIRE SCREENS LTD",
        "GULCHEM.BO": "Genus Prime Infra Limited",
        "GULPOLY.BO": "Gulshan Polyols Limited",
        "GUPTCIN.BO": "AXIS RAIL INDIA LTD",
        "GUPTSYN.BO": "Gupta Synthetics Ltd.",
        "GVKPIL6.BO": "GVKPIL6.BO",
        "GWPLPIP.BO": "GWALIOR POLYPIPES LTD.",
        "HANJFIB.BO": "HANJER FIBRES LTD.",
        "HANSFLN.BO": "HANSAFLON PLASTO CHEM LTD.",
        "HARCR.BO": "HARIG CRANKSHAFTS LTD.",
        "HARI.BO": "HARI.BO",
        "HARIGOV.BO": "HARI GOVIND INTERNATIONAL LTD.",
        "HARRMALAYA.BO": "HARRISONS MALAYALAM LTD.",
        "HARTNCO.BO": "HARTNCO.BO",
        "HARVIC.BO": "HARVIC MANAGEMENT SERVICES (IN",
        "HARYANATEX.BO": "HARYANA TEXPRINTS (OVERSEAS) L",
        "HARYNACAP.BO": "Haryana Capfin Limited",
        "HATHWAY.BO": "Hathway Bhawani Cabletel and Datacom Ltd.",
        "HATHWAYB.BO": "HATHWAY BHAWANI CABLETEL & DAT",
        "HAVELLS.BO": "Havells India Ltd.",
        "HAWAENG.BO": "Hawa Engineers ltd.",
        "HAWKINCOOK.BO": "HAWKINS COOKERS LTD.",
        "HCLTD.BO": "HIND COMMERCE LIMITED",
        "HDBK.BO": "HDBK.BO",
        "HDFCMFGETF.BO": "HDFC MUTUAL FUND - HDFC GOLD E",
        "HDFCNIFETF.BO": "HDFC Mutual Fund",
        "HDFNFTYINAV.BO": "i-NAV HDFC NIFTY",
        "HDFSNSXINAV.BO": "i-NAV HDFC SENSEX",
        "HDIL4.BO": "HDIL4.BO",
        "HDIL6.BO": "HDIL6.BO",
        "HEERAISP.BO": "Heera Ispat Ltd",
        "HEG.BO": "HEG Limited",
        "HEG6.BO": "HEG6.BO",
        "HEGLTDBBPH.BO": "HEGLTD*",
        "HELIOSMATH.BO": "HELIOS & MATHESON INFORMATION",
        "HELPAGE.BO": "Helpage Finlease Ltd.",
        "HEMANG.BO": "HEMANG RESOURCES LIMITED",
        "HEMORGANIC.BO": "HEMO ORGANIC LIMITED",
        "HERCULES.BO": "Hercules Hoists Limited",
        "HEROMOTOCO.BO": "HERO MOTOCORP LTD.",
        "HEXATRADEX.BO": "HEXA TRADEX LTD.",
        "HFEFBDD.BO": "HDFC Mutual Fund",
        "HFEFBDG.BO": "HDFC Mutual Fund",
        "HFEFBRD.BO": "HDFC Mutual Fund",
        "HFEFBRG.BO": "HDFC Mutual Fund",
        "HFEFDD.BO": "HDFC Mutual Fund",
        "HFEFDG.BO": "HDFC Mutual Fund",
        "HFEFRD.BO": "HDFC Mutual Fund",
        "HFEFRG.BO": "HDFC Mutual Fund",
        "HGS.BO": "HINDUJA GLOBAL SOLUTIONS LTD.",
        "HIGHGROUND.BO": "HIGH GROUND ENTERPRISE LTD",
        "HIGHSTREE.BO": "HIGH STREET FILATEX LTD.",
        "HIKAL.BO": "Hikal Limited",
        "HIL.BO": "HIL LTD.",
        "HIMATSEIDE.BO": "Himatsingka Seide Ltd.",
        "HIMFIBP.BO": "Himachal Fibres Ltd.",
        "HIMFINC.BO": "HIMGIRI FINCAP LTD.",
        "HIMGRANI.BO": "Himalaya Granites Ltd.",
        "HIMIN.BO": "Himalya International Ltd.",
        "HINAFIL.BO": "HINAFIL INDIA LTD.",
        "HINCOMBBPH.BO": "HINDUST COM*",
        "HINDADH.BO": "Hindustan Adhesives Limited",
        "HINDALCO6.BO": "HINDALCO6.BO",
        "HINDAPL.BO": "HINDUSTAN APPLIANCES LTD.",
        "HINDBIO.BO": "Hindustan Bio Sciences Ltd.",
        "HINDCOMPOS.BO": "HINDUSTAN COMPOSITES LTD.",
        "HINDDORROL.BO": "HINDUSTAN DORR-OLIVER LTD.",
        "HINDHARD.BO": "Hindustan Hardy Spicer Ltd.",
        "HINDMILL.BO": "HINDOOSTAN MILLS LTD.",
        "HINDSYNTEX.BO": "HIND SYNTEX LTD.",
        "HINDTIN.BO": "Hindustan Tin Works Ltd.",
        "HINDUJAFO.BO": "Hinduja Foundries Limited",
        "HINDUNILVR.BO": "HINDUSTAN UNILEVER LTD.",
        "HINFLUR.BO": "Hindustan Fluorocarbons Ltd.",
        "HIPOLIN.BO": "Hipolin Limited",
        "HIRAN.BO": "Hiran Orgochem Ltd",
        "HIRECT.BO": "HIND RECTIFIERS LTD.",
        "HITACHIHOM.BO": "HITACHI HOME AND LIFE SOLUTION",
        "HITKARICH.BO": "HITKARI CHINA LTD.",
        "HITKITGLO.BO": "Hit Kit Global Solutions Ltd.",
        "HKT.BO": "H.K.Trade International Limite",
        "HMT.BO": "HMT Ltd.",
        "HNDTRAN.BO": "HNDTRAN.BO",
        "HNGSNGBEES.BO": "GOLDMAN SACHS MUTUAL FUND",
        "HOTELEELA.BO": "Hotel Leelaventure Limited",
        "HOTELEELA6.BO": "HOTELEELA6.BO",
        "HOTELRUGBY.BO": "HOTEL RUGBY LTD.",
        "HOTLINET.BO": "HOTLINE TELETUBE & COMPONENTS",
        "HOTLSILV.BO": "HS India Limited",
        "HOVBBPH.BO": "HOV SERV ICES*",
        "HOVS.BO": "HOV Services Limited",
        "HRBFLOR.BO": "HRB FLORICULTURE LTD.",
        "HRGESSDD2.BO": "HDFC MUTUAL FUND - HDFC RAJIV",
        "HRGESSDG2.BO": "HDFC MUTUAL FUND - HDFC RAJIV",
        "HRGESSRD2.BO": "HDFC MUTUAL FUND - HDFC RAJIV",
        "HRGESSRG2.BO": "HDFC MUTUAL FUND - HDFC RAJIV",
        "HRMNYCP.BO": "Harmony Capital Services Limited",
        "HRYNSHP.BO": "Hariyana Ship Breakers Ltd.",
        "HSIL.BO": "HSIL Limited",
        "HUBTOWN.BO": "HUBTOWN LTD.",
        "HULTDBBPH.BO": "HIND UNI LT*",
        "HYDROSBBPH.BO": "HYDRO S&S*",
        "HYTONE.BO": "HYTONE TEXSTYLES LTD.",
        "IAG.BO": "IAG COMPANY LTD.",
        "IBWSL.BO": "SORIL HOLDINGS AND VENTURES LIM",
        "ICDSLTD.BO": "ICDS LTD.",
        "ICIBBPH.BO": "ICI INDIA",
        "ICL.BO": "Indo Cotspin Limited",
        "ICRA.BO": "ICRA Limited",
        "ICRA6.BO": "ICRA6.BO",
        "ICSA.BO": "ICSA (INDIA) LTD.",
        "ICSILBBPH.BO": "ICSIL*",
        "ICSL.BO": "Integrated Capital Services Lt",
        "IDBIGOLD.BO": "IDBI MUTUAL FUND - IDBI GOLD E",
        "IDEA.BO": "Idea Cellular Ltd.",
        "IDEA6.BO": "IDEA6.BO",
        "IDEALCAR.BO": "IDEAL CARPETS LTD.",
        "IDEAOPT.BO": "IDEAL TEXBUILD LIMITED",
        "IDFC.BO": "IDFC Limited",
        "IDFC6.BO": "IDFC6.BO",
        "IDFCEOS2DD.BO": "IDFC MUTUAL FUND - IDFC EQUITY",
        "IDFCEOS2RD.BO": "IDFC MUTUAL FUND- IDFC EQUITY",
        "IDFCEOS3DD.BO": "IDFC MUTUAL FUND - IDFC EQUITY",
        "IDFCEOS3RD.BO": "IDFC MUTUAL FUND- IDFC EQUITY",
        "IDI.BO": "IDI LTD.",
        "IDM.BO": "International Data Management Ltd",
        "IFCI.BO": "IFCI Limited",
        "IFGLREFRAC.BO": "IFGL REFRACTORIES LTD.",
        "IFINSEC.BO": "INDIA FINSEC LTD.",
        "IFLPROMOT.BO": "IFL Promoters Limited",
        "IFMIMPX.BO": "IFM Impex Global Limited",
        "IFSLLTD.BO": "IFSL LTD.",
        "IIFL6.BO": "IIFL6.BO",
        "IIFLBBPH.BO": "IIFL*",
        "IMCAP.BO": "IM+ CAPITALS LIMITED",
        "INCAP.BO": "Incap Ltd.",
        "INCEN.BO": "INCEN.BO",
        "INCON.BO": "Incon Engineers Ltd",
        "INDAGEVIN.BO": "INDAGE VINTNERS LTD.",
        "INDAGIV.BO": "Ind Agiv Commerce Ltd",
        "INDBULBBPH.BO": "INDBULL*",
        "INDECOM.BO": "INDIA E-COMMERCE LTD.",
        "INDHOTEL6.BO": "INDHOTEL6.BO",
        "INDIAGLYCO.BO": "INDIA GLYCOLS LTD.",
        "INDIANACRY.BO": "INDIAN ACRYLICS LTD.",
        "INDIANB6.BO": "INDIANB6.BO",
        "INDIANHUME.BO": "INDIAN HUME PIPE CO.LTD.",
        "INDIANVSH.BO": "IndiaNivesh Ltd.",
        "INDICAP.BO": "INDITRADE CAPITAL LIMITED",
        "INDINFRA.BO": "INDIA INFRASPACE LTD.",
        "INDITALIA.BO": "INDITALIA REFCON LTD.",
        "INDOAMIN.BO": "Indo Amines Ltd.",
        "INDOBCLBBPH.BO": "INDOBCL*",
        "INDOBONIT.BO": "Indo Bonito Multinational Ltd.",
        "INDOBRIT.BO": "INDOBRIT.BO",
        "INDOCO.BO": "Indoco Remedies Limited",
        "INDOEURO.BO": "INDO EURO INDCHEM LTD.",
        "INDOGLOBAL.BO": "Indo-Global Enterprises Limite",
        "INDOKEM.BO": "Indokem Limited",
        "INDORAMA.BO": "INDO RAMA SYNTHETICS (INDIA) L",
        "INDPLYF.BO": "INDPLYF.BO",
        "INDPOLYS.BO": "INDIA POLYSPIN LTD.",
        "INDRUBR.BO": "INDRUBR.BO",
        "INDSOYA.BO": "INDSOYA LTD.",
        "INDSUCR.BO": "Indian Sucrose Ltd.",
        "INDSWFTLAB.BO": "IND-SWIFT LABORATORIES LTD.",
        "INDSWFTLTD.BO": "IND-SWIFT LTD.",
        "INDUSFILA.BO": "Indus Fila Limited",
        "INDUSINDBK6.BO": "INDUSINDBK6.BO",
        "INDUSNET.BO": "INDUS NETWORKS LTD.",
        "INDXTRA.BO": "Indian Extractions Ltd",
        "INFINITBBPH.BO": "INFINITE*",
        "INFINITE.BO": "Infinite Computer Solutions (India) Ltd.",
        "INFRAQUEST.BO": "INFRAQUEST INTERNATIONAL LTD.",
        "INFRAQUESTP.BO": "INFRAQUEST",
        "INFRATEL.BO": "BHARTI INFRATEL LTD.",
        "INFY.BO": "Infosys Limited",
        "INFY4.BO": "INFY4.BO",
        "INFY6.BO": "INFY6.BO",
        "INGERMS.BO": "INGERMS.BO",
        "INGERRAND.BO": "INGERSOLL-RAND (INDIA) LTD.",
        "INGERRAND6.BO": "INGERRAND6.BO",
        "INHOUPROD.BO": "In House Productions Limited",
        "INIFTY.BO": "ICICI PRUDENTIAL MUTUAL FUND -",
        "INLACGR.BO": "INLAC GRANSTON LTD.",
        "INLANPR.BO": "INLAND PRINTERS LTD.",
        "INLCM.BO": "The Indian Link Chain Manufactures Ltd.",
        "INNOCORP.BO": "Innocorp Ltd",
        "INNOVENT.BO": "INNOVENTIVE VENTURE LTD.",
        "INNOVIS.BO": "INNOVISION E-COMMERCE LTD.",
        "INOXLEISUR.BO": "Inox Leisure Limited",
        "INRADIA.BO": "INDIA RADIATORS LTD.",
        "INSECTICID.BO": "INSECTICIDES (INDIA) LTD.",
        "INSILCO.BO": "Insilco Ltd.",
        "INTCAPM.BO": "Integra Capital Management Ltd.",
        "INTECCAP.BO": "Intec Capital Ltd.",
        "INTEGFD.BO": "Integrated Proteins Ltd.",
        "INTEGRAL.BO": "INTEGRAL KNIT CO.LTD.",
        "INTEGSW.BO": "INTEGRA SWITCHGEAR LTD.",
        "INTELLADV.BO": "INTELLIVATE CAPITAL ADVISORS L",
        "INTELLECT.BO": "INTELLECT DESIGN ARENA LIMITED",
        "INTLCOMBQ.BO": "International Combustion (India) Ltd.",
        "INTLCONV.BO": "International Conveyors Ltd",
        "INTLHOME.BO": "INTERNATIONAL HOMETEX LTD.",
        "INTRA.BO": "Indtradeco Limited",
        "INTRCRF.BO": "INTERCRAFT LTD.",
        "INVICTA.BO": "Invicta Meditek Limited",
        "IOB4.BO": "IOB4.BO",
        "IOLN.BO": "IOL NETCOM LTD.",
        "IOLN6.BO": "IOLN6.BO",
        "IONEXCHANG.BO": "ION EXCHANGE (INDIA) LTD.",
        "IOSYSTEM.BO": "IO System Limited",
        "IPCALAB.BO": "Ipca Laboratories Limited",
        "IPCALABBBPH.BO": "IPCA LAB*",
        "IPPL.BO": "KOTIA ENTERPRISES LTD",
        "IPRINGLTD.BO": "IP RINGS LTD.",
        "IPRU2262.BO": "ICICI PRUDENTIAL MUTUAL FUND -",
        "IPRU2263.BO": "ICICI PRUDENTIAL MUTUAL FUND -",
        "IPRU2296.BO": "IPRU2296.BO",
        "IPRU2365.BO": "ICICI Prudential Mutual Fund",
        "IPRU2366.BO": "IPRU2366.BO",
        "IPRU2401.BO": "ICICI PRUDENTIAL GROWTH FUND S",
        "IPRU2428.BO": "ICICI PRUDENTIAL GROWTH FUND S",
        "IPRU2487.BO": "ICICI PRUDENTIAL VALUE FUND SE",
        "IPRU2488.BO": "ICICI PRUDENTIAL VALUE FUND SE",
        "IPRU2511.BO": "ICICI Prudential Mutual Fund",
        "IPRU2530.BO": "ICICI Prudential Mutual Fund",
        "IPRU2586.BO": "IPRU2586.BO",
        "IPRU2591.BO": "ICICI Prudential Mutual Fund",
        "IPRU2598.BO": "ICICI Prudential Mutual Fund",
        "IPRU2619.BO": "ICICI Prudential Mutual Fund",
        "IPRU2626.BO": "IPRU2626.BO",
        "IPRU2639.BO": "ICICI Prudential Mutual Fund",
        "IPRU2640.BO": "ICICI Prudential Mutual Fund",
        "IPRU2670.BO": "ICICI Prudential Mutual Fund",
        "IPRU2693.BO": "ICICI Prudential Mutual Fund",
        "IPRU2708.BO": "ICICI Prudential Mutual Fund",
        "IPRU2715.BO": "ICICI Prudential Mutual Fund",
        "IPRU2721.BO": "ICICI Prudential Mutual Fund",
        "IPRU2722.BO": "ICICI Prudential Mutual Fund",
        "IPRU2735.BO": "ICICI Prudential Mutual Fund",
        "IPRU2755.BO": "ICICI Prudential Mutual Fund",
        "IPRU2767.BO": "ICICI Prudential Mutual Fund",
        "IPRU8462.BO": "ICICI PRUDENTIAL MUTUAL FUND -",
        "IPRU8463.BO": "ICICI PRUDENTIAL MUTUAL FUND -",
        "IPRU8496.BO": "IPRU8496.BO",
        "IPRU8565.BO": "ICICI Prudential Mutual Fund",
        "IPRU8566.BO": "IPRU8566.BO",
        "IPRU8601.BO": "ICICI PRUDENTIAL GROWTH FUND S",
        "IPRU8628.BO": "ICICI PRUDENTIAL GROWTH FUND S",
        "IPRU8687.BO": "ICICI PRUDENTIAL VALUE FUND SE",
        "IPRU8688.BO": "ICICI PRUDENTIAL VALUE FUND SE",
        "IPRU8711.BO": "ICICI Prudential Mutual Fund",
        "IPRU8730.BO": "ICICI Prudential Mutual Fund",
        "IPRU8788.BO": "ICICI Prudential Mutual Fund",
        "IPRU8793.BO": "ICICI Prudential Mutual Fund",
        "IPRU8800.BO": "ICICI Prudential Mutual Fund",
        "IPRU8821.BO": "ICICI Prudential Mutual Fund",
        "IPRU8828.BO": "ICICI Prudential Mutual Fund",
        "IPRU8841.BO": "ICICI Prudential Mutual Fund",
        "IPRU8842.BO": "ICICI Prudential Mutual Fund",
        "IPRU8872.BO": "ICICI Prudential Mutual Fund",
        "IPRU8895.BO": "ICICI Prudential Mutual Fund",
        "IPRU8910.BO": "ICICI Prudential Mutual Fund",
        "IPRU8917.BO": "ICICI Prudential Mutual Fund",
        "IPRU8923.BO": "ICICI Prudential Mutual Fund",
        "IPRU8937.BO": "ICICI Prudential Mutual Fund",
        "IPRU8938.BO": "ICICI Prudential Mutual Fund",
        "IPRU8957.BO": "ICICI Prudential Mutual Fund",
        "IPRU8958.BO": "ICICI Prudential Mutual Fund",
        "IPRU8968.BO": "ICICI Prudential Mutual Fund",
        "IPRU8969.BO": "ICICI Prudential Mutual Fund",
        "IRB4.BO": "IRB4.BO",
        "ISFL.BO": "ISF LIMITED",
        "ISGECBBPH.BO": "ISGECBBPH",
        "ISHWATR.BO": "ISHWARSHAKTI HOLDINGS & TRADER",
        "ISMTLTD.BO": "ISMT LTD.",
        "ISPATPROF.BO": "ISPAT PROFILES INDIA LTD.",
        "ISTLTD.BO": "IST Limited",
        "ISTRNETWK.BO": "ISTREET NETWORK LIMITED",
        "ITC.BO": "ITC Limited",
        "ITC4.BO": "ITC4.BO",
        "ITHL.BO": "International Travel House Limited",
        "ITI.BO": "ITI Limited",
        "IVP.BO": "IVP Ltd.",
        "IVRCLINFRA.BO": "IVRCL Limited",
        "IZMO.BO": "IZMO Limited",
        "JAGANLAM.BO": "Jagan Lamps Ltd.",
        "JAGDAMD.BO": "JAGDAMD.BO",
        "JAGPRO.BO": "VERONICA PRODUCTION LTD",
        "JAGRAN.BO": "Jagran Prakashan Ltd",
        "JAICORPLTD.BO": "JAI CORP LTD.",
        "JAICORPLTD6.BO": "JAICORPLTD6.BO",
        "JAIHINDS.BO": "Jaihind Synthetics Limited",
        "JAINEX.BO": "Jainex Aamcol Ltd.",
        "JAINSTUDIO.BO": "JAIN STUDIOS LTD.",
        "JALPAC.BO": "JALPAC INDIA LTD.",
        "JATTAINDUS.BO": "JATTASHANKAR INDUSTIES LTD.",
        "JAVNTPR.BO": "Jayavant Products Limited",
        "JAYAMEL.BO": "Jayant Mercantile Co. Ltd.",
        "JAYATMA.BO": "Jayatma Spinners Limited",
        "JAYBARMARU.BO": "JAY BHARAT MARUTI LTD.",
        "JAYKAY.BO": "JAYKAY ENTERPRISES LTD.",
        "JAYUSH.BO": "Jay Ushin Limited",
        "JBFIND6.BO": "JBFIND6.BO",
        "JBFINDBBPH.BO": "JBFIND*",
        "JCLLITD.BO": "JCL LTD.",
        "JCTLTD.BO": "JCT Ltd.",
        "JDORGOCHEM.BO": "JD ORGOCHEM LTD.",
        "JEL.BO": "Jyotirgamya Enterprises Limite",
        "JENSONICOL.BO": "JENSON & NICHOLSON (INDIA) LTD",
        "JETINFRA.BO": "Jet Infraventure Limited",
        "JETKINGQ.BO": "Jetking Infotrain Limited",
        "JFLABS.BO": "JFLABS.BO",
        "JHS.BO": "JHS Svendgaard Laboratories Ltd.",
        "JINDALPHOT.BO": "JINDAL PHOTO LTD.",
        "JINDALSAW.BO": "JINDAL SAW LTD.",
        "JINDALSTEL4.BO": "JINDALSTEL4.BO",
        "JINDCAP.BO": "Jindal Capital Ltd.",
        "JINDCOT.BO": "JINDAL COTEX LTD.",
        "JINDLPOBBPH.BO": "JINDAL POLY*",
        "JINDWORLD.BO": "JINDAL WORLDWIDE LTD.",
        "JISLJALEQS6.BO": "JISLJALEQS6.BO",
        "JIYAECO.BO": "Jiya Eco-Products Limited",
        "JKLAKBBPH.BO": "JKLAKSHMI*",
        "JKLAKSHMI6.BO": "JKLAKSHMI6.BO",
        "JLMORI.BO": "J. L. Morison (India) Limited",
        "JMFINANCIL6.BO": "JMFINANCIL6.BO",
        "JMGCORP.BO": "JMG Corporation Limited",
        "JMPCAST.BO": "JMP CASTINGS LTD.",
        "JOINDRE.BO": "Joindre Capital Services Ltd.",
        "JOLLYRID.BO": "JOLLY RIDES LTD.",
        "JOLYMER.BO": "JOLLY MERCHANDISE LTD.",
        "JPASSOCIAT.BO": "JAIPRAKASH ASSOCIATES LTD.",
        "JPASSOCIAT6.BO": "JPASSOCIAT6.BO",
        "JPOLYINVST.BO": "JINDAL POLY INVESTMENT AND FIN",
        "JSHL.BO": "JLA Infraville Shoppers Limite",
        "JSL.BO": "Jindal Stainless Limited",
        "JSL6.BO": "JSL6.BO",
        "JSLHISAR.BO": "Jindal Stainless (Hisar) Limit",
        "JSPLBBPH.BO": "JSPL*",
        "JTLINFRA.BO": "JTL INFRA LTD.",
        "JUBILANT.BO": "JUBILANT LIFE SCIENCES LIMITED",
        "JUMBO.BO": "JUMBO BAG LTD.",
        "JUNIORBEES.BO": "Goldman Sachs Mutual Fund - Goldman Sachs Nifty Junior Exchange Traded Scheme",
        "JUPITER.BO": "JUPITER BIOSCIENCE LTD.",
        "JUSTDIAL.BO": "JUST DIAL LTD.",
        "JYOTHYLAB.BO": "Jyothy Laboratories Limited",
        "JYOTI.BO": "Jyoti Ltd.",
        "JYOTIOVR.BO": "Jyoti Overseas Ltd",
        "JYOTIRES.BO": "Jyoti Resins & Adhesives Ltd.",
        "JYOTISTRUC.BO": "JYOTI STRUCTURES LTD.",
        "JYOTPOL.BO": "JYOTI POLY VINYL LTD.",
        "KACHCHH.BO": "Kachchh Minerals Ltd.",
        "KACL.BO": "KAISER CORPORATION LIMITED",
        "KAIRA.BO": "Kaira Can Company Limited",
        "KAJALSY.BO": "KAJAL SYNTHETICS & SILK MILLS",
        "KALECONBBPH.BO": "KALECONSUL*",
        "KALINDEE.BO": "KALINDEE RAIL NIRMAN (ENGINEER",
        "KALINDEE6.BO": "KALINDEE6.BO",
        "KALPACOMME.BO": "Kalpa Commercial Limited",
        "KALYANIFRG.BO": "KALYANI FORGE LTD.",
        "KAMAOVR.BO": "KAMAL OVERSEAS LTD.",
        "KAMDHENU.BO": "Kamdhenu Limited",
        "KAMRLAB.BO": "Kamron Laboratories Ltd.",
        "KANCHAN.BO": "KANCHAN INTERNATIONAL LTD.",
        "KANCHI.BO": "Kanchi Karpooram Ltd.",
        "KANCOENT.BO": "Kanco Enterprises Ltd.",
        "KANOPLA.BO": "KANORIA PLASCHEM LTD.",
        "KANORIABBPH.BO": "KANORIA*",
        "KANPRPLA.BO": "Kanpur Plastipack Ltd",
        "KANSAFB.BO": "KANSAL FIBRES LTD.",
        "KAPASHI.BO": "KAPASHI COMMERCIALS LTD.",
        "KAPILCO.BO": "Kapil Cotex Ltd.",
        "KARNAALF.BO": "KARNAVATI ALFA INTERNATIONAL L",
        "KARTAVYA.BO": "KARTAVYA.BO",
        "KARUNACAB.BO": "GLOBUS CORPORATION LTD.",
        "KARURKCP.BO": "KARUR K.C.P.PACKKAGINGS LTD.",
        "KASHIRAM.BO": "Kashiram Jain and Company Limi",
        "KAUSAMBI.BO": "KAUSAMBI VANIJYA LTD",
        "KAYA.BO": "Kaya Limited",
        "KBSINDIA.BO": "KBS INDIA LIMITED",
        "KCL.BO": "Kabra Commercial Limited",
        "KCP.BO": "The KCP Limited",
        "KCSL.BO": "KARNIMATA COLD STORAGE LTD",
        "KDDL.BO": "KDDL Limited",
        "KDJHRL.BO": "KDJ HOLIDAYSCAPES AND RESORTS",
        "KDML.BO": "Khemani Distributors & Marketi",
        "KEC.BO": "KEC INTERNATIONAL LTD.",
        "KEDIAVA.BO": "KEDIA VANASPATI LTD.",
        "KELVINFIN.BO": "KELVIN FINCAP LTD",
        "KEMISTAR.BO": "KEMISTAR CORPORATION LIMITED",
        "KEMP.BO": "Kemp & Co. Ltd",
        "KEMROCK6.BO": "KEMROCK6.BO",
        "KENGI.BO": "KENGOLD (INDIA) LTD.",
        "KERALAYUR.BO": "Kerala Ayurveda Ltd.",
        "KESARENT.BO": "KESAR ENTERPRISES LTD.",
        "KESARPE.BO": "Kesar Petroproducts Limited",
        "KESORAMIND6.BO": "KESORAMIND6.BO",
        "KEYCORP.BO": "KEY CORP LTD.",
        "KEYCORPSER.BO": "KEYNOTE CORPORATE SERVICES LTD",
        "KFA6.BO": "KFA6.BO",
        "KFBL.BO": "Kothari Fermentation & Biochem Limited",
        "KGDENIM.BO": "KG Denim Ltd.",
        "KGL.BO": "KARUTURI GLOBAL LTD.",
        "KGNENT.BO": "KGN ENTERPRISES LTD.",
        "KGNIND6.BO": "KGNIND6.BO",
        "KGPETRO.BO": "K G Petrochem Ltd",
        "KHAITANLTD.BO": "Khaitan (India) Ltd.",
        "KHATAU.BO": "KHATAU MAKANJI SPG.& WVG.CO.LT",
        "KHEMGLB.BO": "KHEMSONS GLOBAL LTD.",
        "KHODAY.BO": "Khoday India Limited",
        "KHOOBSURAT.BO": "KHOOBSURAT LTD",
        "KIDUJA.BO": "Kiduja India Ltd",
        "KIL.BO": "Kamdhenu Limited",
        "KILLICK.BO": "KILLICK NIXON LTD.",
        "KILPEST.BO": "Kilpest India Ltd.",
        "KINETRU.BO": "KINETIC TRUST LTD.",
        "KIRANPR.BO": "Kiran Print Pack Ltd",
        "KIRANSY-B.BO": "KIRAN SYNTEX LTD.",
        "KIRANVYPAR.BO": "KIRAN VYAPAR LTD",
        "KIRLOSBROS.BO": "KIRLOSKAR BROTHERS LTD.",
        "KIRLPNU.BO": "Kirloskar Pneumatic Company Ltd",
        "KIROILBBPH.BO": "KIRLOSKAR*",
        "KISAN.BO": "Kisan Mouldings Limited",
        "KJINTFD.BO": "K.J.INTERNATIONAL LTD.",
        "KJMCCORP.BO": "KJMC CORPORATE ADVISORS (INDIA",
        "KKFIN.BO": "K K Fincorp Limited",
        "KKUMTFN.BO": "KMF LTD.",
        "KLBRENGBBPH.BO": "KILBURN ENG*",
        "KLGCAP.BO": "Klg Capital Services Ltd",
        "KLGSYSTEL.BO": "KLG SYSTEL LTD.",
        "KLRF.BO": "KLRF LTD.",
        "KMCAPIT.BO": "KM CAPITAL LTD.",
        "KOFFBREAK.BO": "Koffee Break Pictures Limited",
        "KOHINOORBRO.BO": "Kohinoor Broadcasting Corporation Ltd.",
        "KOKUYOCMLN.BO": "KOKUYO CAMLIN LTD.",
        "KONARKSY.BO": "Konark Synthetic, Ltd.",
        "KONGINT.BO": "KONGARAR INTEGRATED FIBRES LTD",
        "KOPRAN.BO": "Kopran Limited",
        "KOPRAN6.BO": "KOPRAN6.BO",
        "KOTAKGOLD.BO": "Kotak Mahindra Mutual Fund - Kotak Gold ETF",
        "KOTAKNIFTY.BO": "Kotak Mahindra Mutual Fund - Kotak Nifty ETF",
        "KOTAKNIFTY2.BO": "KOTAKNIFTY2.BO",
        "KOTHARIPRO.BO": "Kothari Products Ltd",
        "KOTHSOY.BO": "KOTHSOY.BO",
        "KPIT4.BO": "KPIT4.BO",
        "KPRMILL.BO": "K.P.R. Mill Limited",
        "KRBL.BO": "KRBL Limited",
        "KRBLBBPH.BO": "KRBL*",
        "KREMSPN.BO": "KAREEMS SPUN SILK LTD.",
        "KREONFIN.BO": "Kreon Finnancial Services Ltd",
        "KRIINFRA.BO": "KRIDHAN INFRA LIMITED",
        "KRISFEP.BO": "Krishna Ferro Products Limited",
        "KRISSYN.BO": "KRISHNA SYNTHETICS LTD.",
        "KRITINUT.BO": "Kriti Nutrients Ltd",
        "KRMINT-.BO": "KRM INTERNATIONAL LTD.",
        "KSBPUMPS.BO": "KSB Pumps Limited",
        "KSCL.BO": "Kaveri Seed Company Limited",
        "KSE.BO": "KSE LTD.",
        "KSERASERA.BO": "KSS LIMITED",
        "KSERASERA6.BO": "KSERASERA6.BO",
        "KSK6.BO": "KSK6.BO",
        "KTIL.BO": "KESAR TERMINALS & INFRASTRUCTU",
        "KTKKIGFD.BO": "Kotak Mahindra Mutual Fund",
        "KTKKIGFDD.BO": "Kotak Mahindra Mutual Fund",
        "KTKKIGFG.BO": "Kotak Mahindra Mutual Fund",
        "KTKKIGFGD.BO": "Kotak Mahindra Mutual Fund",
        "KTKSENSEX.BO": "Kotak Mahindra Mutual Fund - Kotak Sensex ETF",
        "KUBERJI.BO": "Kuber Udyog Limited",
        "KUMAKAIND.BO": "KUMAKA INDUSTIES LTD.",
        "KUMARCO.BO": "KUMARS COTEX LTD.",
        "KUNALOVE.BO": "KUNAL OVERSEAS LTD.",
        "KUSHAL.BO": "KUSHAL TRADELINK LTD",
        "KYRALANDS.BO": "KYRA LANDSCAPES LIMITED",
        "LACTOSE.BO": "Lactose (India) Ltd.",
        "LAHOTIOV.BO": "Lahoti Overseas Limited",
        "LAKHANI.BO": "LAKHANI INDIA LTD.",
        "LAKHOTIA.BO": "LAKHOTIA POLYESTERS (INDIA) LT",
        "LAKPRE.BO": "LAKSHMI PRECISION SCREWS LTD.",
        "LAKSHMIMIL.BO": "LAKSHMI MILLS COMPANY LTD.",
        "LALPATHLAB.BO": "Dr. Lal Pathlabs Limited",
        "LANDMARC.BO": "Landmarc Leisure Corporation Limited",
        "LAOPALA.BO": "La Opala RG Limited",
        "LAURLOR.BO": "LAUREL ORGANICS LTD.",
        "LAXMIMACH.BO": "LAKSHMI MACHINE WORKS LTD.",
        "LAXMIMACH6.BO": "LAXMIMACH6.BO",
        "LEAFIN.BO": "LEAFIN INDIA LTD.",
        "LGBBROSLTD.BO": "L.G.BALAKRISHNAN & BROS.LTD.",
        "LGBFORGE.BO": "LGB FORGE LTD.",
        "LIBERAL.BO": "LIBERAL FINLEASE LTD.",
        "LIBERTSHOE.BO": "LIBERTY SHOES LTD.",
        "LICNETFN50.BO": "LIC MF EXHGE TRADED FUND-NIFTY",
        "LICNETFSEN.BO": "LIC MF EXCHNG TRADED FUND-SENS",
        "LICNFNHGP.BO": "LIC MF EXHNGE TRADED FUND NIFT",
        "LICNFR2D1.BO": "LIC MF RGESS FUND SR-2 DRT PL",
        "LICNFR2DP.BO": "LIC MF RGESS FUND SR-2 REG PL",
        "LICNFR2G1.BO": "LIC MF RGESS FUND SR-2 DRT PLN",
        "LICNFR2GP.BO": "LIC MF RGESS FUND SR- 2 REG PL",
        "LICNFR3D.BO": "LIC MF RGESS SR-3 RG PLN-DVD P",
        "LICNFR3D1.BO": "LIC MF RGESS FUND SR-3 DRT PL-",
        "LICNFR3G.BO": "LIC MF RGESS FUND SR-3-REG PL",
        "LICNFR3G1.BO": "LIC MF RGESS FUND SR-3-DRT PL",
        "LINDEINDIA.BO": "LINDE INDIA LIMITED",
        "LINDEINDIA6.BO": "LINDEINDIA6.BO",
        "LINKSONI.BO": "Linkson International Limited",
        "LINTAS.BO": "LINTAS MERCANTILE LTD.",
        "LIQUIDBEES.BO": "GOLDMAN SACHS LIQUID EXCHANGE",
        "LITL6.BO": "LITL6.BO",
        "LLORF.BO": "LLOYD ROCKFIBRES LTD.",
        "LLOYDELENG6.BO": "LLOYDELENG6.BO",
        "LML.BO": "LML Ltd.",
        "LOGIXMICRO6.BO": "LOGIXMICRO6.BO",
        "LOHIAPL.BO": "LOHIA POLYESTER LTD.",
        "LOKESHMACH.BO": "LOKESH MACHINES LTD.",
        "LOOKS.BO": "LOOKS HEALTH SERVICES LIMITED",
        "LORDSCHLO.BO": "Lords Chloro Alkali Limited",
        "LOTUSCHO.BO": "Lotus Chocolate Company Limited",
        "LOVABLE.BO": "LOVABLE LINGERIE LTD.",
        "LT.BO": "LARSEN & TOUBRO LTD.",
        "LUDLOWJUT.BO": "Ludlow Jute & Specialities Ltd.",
        "LUPIN$QF.BO": "LUPIN LTD",
        "LUPIN.BO": "Lupin Limited",
        "LUSTRTI.BO": "LUSTRE TILES LTD.",
        "LWSKNIT.BO": "LWS KNITWEAR LTD.",
        "LYCOS.BO": "Lycos Internet Limited",
        "LYKALABS.BO": "LYKA LABS LTD.",
        "LYKISLTD.BO": "LYKIS LIMITED",
        "LYONSCO.BO": "LYONS CORPORATE MARKET LTD.",
        "M&M.BO": "MAHINDRA & MAHINDRA LTD.",
        "M100.BO": "MOTILAL OSWAL MUTUAL FUND - MO",
        "M50.BO": "MOTILAL OSWAL MUTUAL FUND",
        "MAAJTL.BO": "MAA JAGDAMBE TRADELINKS LIMITE",
        "MAALFNC.BO": "MAA LEAFIN & CAPITAL LTD.",
        "MAARSOFTW6.BO": "MAARSOFTW6.BO",
        "MACKINN.BO": "MACKINNON MACKENZIE & CO.LTD.",
        "MADHAV.BO": "MADHAV MARBLES & GRANITES LTD.",
        "MAESTROBBPH.BO": "Maestros Medi*",
        "MAFLU.BO": "MAFATLAL LUBRICANTS LTD.",
        "MAGMA.BO": "MAGMA FINCORP LTD.",
        "MAGMA6.BO": "MAGMA6.BO",
        "MAGNACOL.BO": "MAGNA COLORS LTD.",
        "MAGNAELQ.BO": "Magna Electro Castings Ltd.",
        "MAGNUM.BO": "Magnum Limited",
        "MAGNUML.BO": "MAGNUM LTD.",
        "MAHABIR.BO": "SVP HOUSING LTD",
        "MAHACORP.BO": "MAHARASHTRA CORPORATION LTD.",
        "MAHAINV.BO": "Millennium Online Solutions (India) Limited",
        "MAHALXSE.BO": "Mahalaxmi Seamless Ltd.",
        "MAHAN.BO": "Mahanivesh (India) Limited",
        "MAHAPEXLTD.BO": "MAHA RASHTRA APEX CORPORATION",
        "MAHAPOL.BO": "Maharashtra Polybutenes Ltd.",
        "MAHAREM.BO": "MAHAVIR ADVANCED REMEDIES LTD.",
        "MAHAV.BO": "Mahavir Impex Ltd.",
        "MAHAXPO.BO": "MAHARASHTRA EXPLOSIVES LTD.",
        "MAHSCOOTER.BO": "Maharashtra Scooters Ltd.",
        "MAHSEAMBBPH.BO": "MAHSEAM*",
        "MAHSEAMLES.BO": "Maharashtra Seamless Limited",
        "MAKERSL.BO": "Makers Laboratories Limited",
        "MALLCOM.BO": "MALLCOM (INDIA) LTD.",
        "MANAKSIA.BO": "Manaksia Limited",
        "MANGALW.BO": "MANGALWEDHA SUN-SOYA LTD.",
        "MANGTIMBER.BO": "MANGALAM TIMBER PRODUCTS LTD.",
        "MANORG.BO": "MANGALAM ORGANICS LIMITED",
        "MANSCRP.BO": "MANSAROVARPA",
        "MANUGRAPH.BO": "MANUGRAPH INDIA LTD.",
        "MARALOVER.BO": "MARAL OVERSEAS LTD.",
        "MARATHR.BO": "Marathwada Refractories Ltd.",
        "MARG.BO": "MARG LTD.",
        "MARICO.BO": "Marico Limited",
        "MARIS.BO": "Maris Spinners Ltd.",
        "MARUTI.BO": "Maruti Suzuki India Limited",
        "MARVINY.BO": "MARVEL VINYLS LTD.",
        "MASCONGLO.BO": "MASCON GLOBAL LTD.",
        "MASTEK.BO": "Mastek Limited",
        "MASTEK6.BO": "MASTEK6.BO",
        "MASTEKLBBPH.BO": "MASTEKLTD*",
        "MASTERTR.BO": "Master Trust Limited",
        "MATRUTR.BO": "ABANS ENTERPRISES LIMITED",
        "MAYARAS.BO": "MAYA RASAYAN LTD.",
        "MAYASPN.BO": "MAYA SPINNERS LTD.",
        "MAYHO.BO": "MAYHO.BO",
        "MAYUKH.BO": "Mayukh Dealtrade Limited",
        "MAYUR.BO": "Mayur Leather Products Ltd.",
        "MAYURFL.BO": "MAYUR FLOORINGS LTD.",
        "MAYURUNIQ.BO": "MAYUR UNIQUOTERS LTD.",
        "MAZDALTD.BO": "Mazda Ltd",
        "MAZDAPR.BO": "MAZDA PROPERTIES LTD.",
        "MBPARIKH.BO": "M.B. Parikh Finstocks Limited",
        "MCCHRLS-B.BO": "Mac Charles (India) Ltd.",
        "MCCIL.BO": "M.C.C.INVESTMENT & LEASING CO.",
        "MCLEODRUSS.BO": "MCLEOD RUSSEL INDIA LTD.",
        "MCSLTD.BO": "MCS Limited",
        "MCX6.BO": "MCX6.BO",
        "MDINDUCTO.BO": "M.D. Inducto Cast Limited",
        "MDRNSUT-B.BO": "MODERN DENIM LTD.",
        "MDRNSYN-B.BO": "MODERN SYNTEX (INDIA) LTD.",
        "MDRNTHR-B.BO": "MODERN THREADS (INDIA) LTD.",
        "MDRPTRO.BO": "MADRAS PETRO-CHEM LTD.",
        "MDTERYT-B.BO": "MODERN TERRY TOWELS LTD.",
        "MEDICAPQ.BO": "Medi-Caps Limited",
        "MEDINOV.BO": "Medinova Diagnostic Services Limited",
        "MEFCOMCAP.BO": "Mefcom Capital Markets Limited",
        "MEGACOR.BO": "Mega Corporation Ltd.",
        "MEGFI.BO": "MEGA FIN (INDIA) LTD.",
        "MEGH.BO": "Meghmani Organics Limited",
        "MEGLON.BO": "MEGLON INFRA-REAL (INDIA) LTD.",
        "MEGRISOFT.BO": "Megri Soft Limited",
        "MEL.BO": "Meenakshi Enterprises Ltd.",
        "MENNPIS.BO": "Menon Pistons Ltd.",
        "MENONBE.BO": "Menon Bearings Ltd.",
        "MERCATOR.BO": "MERCATOR LTD.",
        "MERCATOR6.BO": "MERCATOR6.BO",
        "MERCK.BO": "Merck Ltd.",
        "MERCKBBPH.BO": "MERCKLTD*",
        "MERCTRD.BO": "MERCURY TRADE LINKS LTD.",
        "MERCURYLAB.BO": "Mercury Laboratories Limited",
        "METROGLOBL.BO": "METROGLOBAL LIMITED",
        "METROOV.BO": "METROPOLI OVERSEAS LTD.",
        "MEUSEKARA.BO": "MEUSE KARA & SUNGRACE MAFATLAL",
        "MEWARPOL.BO": "Mewar Polytex Limited",
        "MFLINDIA.BO": "MFL INDIA LTD.",
        "MFSINTRCRP.BO": "MFS INTERCORP LTD.",
        "MGOLD.BO": "MOTILAL OSWAL MOST SHARES GOLD",
        "MHECKMT.BO": "MOHATTA & HECKEL LTD.",
        "MHGTCXT.BO": "MAHAGANESH TEXPRO LTD.",
        "MHRIL.BO": "Mahindra Holidays and Resorts India Ltd.",
        "MHSGRMS.BO": "Mahasagar Travels Ltd.",
        "MHTSULF-B.BO": "MEHTA SULFITES (INDIA) LTD.",
        "MICROMT.BO": "MICRO FORGE (INDIA) LTD.",
        "MICROPL-B.BO": "MICRO PLANTAE LTD.",
        "MICROSE.BO": "MICROSE INDIA LTD.",
        "MIDESTI-B.BO": "MIDEAST (INDIA) LTD.",
        "MIDINFRA.BO": "MIDAS INFRA TRADE LIMITED",
        "MIDWEST.BO": "MIDWEST GOLD LTD.",
        "MIHIJAM.BO": "MIHIJAM VANASPATI LTD.",
        "MILESTONE.BO": "Milestone Global Ltd",
        "MINDACORP.BO": "Minda Corporation Limited",
        "MINDTECK.BO": "Mindteck (India) Limited",
        "MINDTREE.BO": "MindTree Limited",
        "MINDTREE4.BO": "MINDTREE LTD",
        "MINDVISCAP.BO": "MINDVISION CAPITAL LTD",
        "MINFY.BO": "Mahaveer Infoway Limited",
        "MINISOFT.BO": "MINI SOFT LTD.",
        "MIRZAINT.BO": "MIRZA INTERNATIONAL LTD.",
        "MISHKA.BO": "Mishka Exim Limited",
        "MITL.BO": "MAHADUSHI INTERNATIONAL TRADE",
        "MITSHI.BO": "Mitshi India Limited",
        "MJCO.BO": "MAJESCO LIMITED",
        "MKEL.BO": "MATRA KAUSHAL ENTERPRISE LIMIT",
        "MKEXIM.BO": "M.K. Exim (India) Limited",
        "MKTCREAT.BO": "Market Creators Limited",
        "MMFL.BO": "M.M.FORGINGS LTD.",
        "MMLF.BO": "MONEY MASTERS LEASING & FINANC",
        "MMTC.BO": "MMTC Ltd.",
        "MMTC4.BO": "MMTC4.BO",
        "MNAKSIABBPH.BO": "MANAKSIA LT*",
        "MNYRPLA-B.BO": "MANIYAR PLAST LTD.",
        "MODAIRY.BO": "Modern Dairies Limited",
        "MODERN.BO": "Modern India Ltd",
        "MODI.BO": "PINCON LIFESTYLE LTD",
        "MODIHOOV.BO": "MODI HOOVER INTERNATIONAL LTD.",
        "MODINATUR.BO": "MODI NATURALS LIMITED",
        "MODINSU.BO": "MODERN INSULATORS LTD.",
        "MODIPON.BO": "Modipon Ltd.",
        "MODISTO.BO": "MODISTO.BO",
        "MODITHR.BO": "MODI TELE FIBRES LTD.",
        "MODMA.BO": "MODERN MALLEABLES LTD.",
        "MODRNSH.BO": "Modern Shares & Stockbrokers Ltd",
        "MODWOOL.BO": "Modella Woollens Limited",
        "MOH.BO": "MOH LTD.",
        "MONARCH.BO": "Monarch Networth Capital Limit",
        "MONETBBPH.BO": "MONNETISP*",
        "MONEYCF.BO": "MONEYCF.BO",
        "MONNETISPA6.BO": "MONNETISPA6.BO",
        "MONOT.BO": "Monotype India Ltd.",
        "MONOZYM.BO": "MONOZYME INDIA LTD.",
        "MONSANTO.BO": "Monsanto India Limited",
        "MONSANTO6.BO": "MONSANTO6.BO",
        "MORGANITE.BO": "Morganite Crucible India Ltd",
        "MOSERBAER.BO": "Moser-Baer India Ltd.",
        "MOTILALBBPH.BO": "MOTILALOFS*",
        "MOVINGPI.BO": "Moving Picture Co. (India) Ltd.",
        "MPCOSEMB.BO": "MIPCO SEAMLESS RINGS (GUJARAT)",
        "MPHASIS.BO": "MphasiS Limited",
        "MPHASIS6.BO": "MPHASIS6.BO",
        "MPILCORPL.BO": "MPIL Corporation Limited",
        "MPSLTD.BO": "MPS Limited",
        "MPTELE.BO": "M.P.TELELINKS LTD.",
        "MRF.BO": "MRF Ltd.",
        "MRPL6.BO": "MRPL6.BO",
        "MRSS.BO": "Majestic Research Services and",
        "MRUTIOR--.BO": "MARUTI ORGANICS LTD.",
        "MSCTC.BO": "Mardia Samyoung Capillary Tubes Company Ltd.",
        "MSRINDIA.BO": "MSR INDIA LTD.",
        "MTEDUCARE.BO": "MT EDUCARE LTD.",
        "MTNL.BO": "Mahanagar Telephone Nigam Limited",
        "MUDITFN.BO": "Mudit Finlease Ltd.",
        "MUKANDENGG.BO": "MUKAND ENGINEERS LTD.",
        "MUKANDLTD.BO": "Mukand Limited",
        "MUKATPIP.BO": "Mukat Pipes Ltd",
        "MUKPP.BO": "MUKTA ART PP",
        "MUKSTRI.BO": "Mukesh Strips Ltd",
        "MUKSYNT.BO": "MUKUND SYNTEX LTD.",
        "MUKTAARTS.BO": "Mukta Arts Ltd",
        "MUL.BO": "MAURIA UDYOG LIMITED",
        "MULCOFF.BO": "MULTICOLOUR OFFSET LTD.",
        "MULLER.BO": "Muller & Phipps (India) Limited",
        "MULTIARC.BO": "MULTI-ARC INDIA LTD.",
        "MULTIBASE.BO": "Multibase India Ltd",
        "MUNCAPM.BO": "Munoth Capital Market Limited",
        "MUNISFG.BO": "MUNIS FORGE LTD.",
        "MUNJALSHOW.BO": "MUNJAL SHOWA LTD.",
        "MURABLK.BO": "MURABLACK INDIA LTD.",
        "MUTHTFN.BO": "Muthoot Capital Services Ltd.",
        "MVCOTSP.BO": "MV COTSPIN LTD.",
        "MVL.BO": "MVL Limited",
        "MWTEXX.BO": "MW UNITEXX LTD.",
        "N100.BO": "MOTILAL OSWAL MOST SHARES NASD",
        "NACHKNIT.BO": "NACHMO KNITEX LTD.",
        "NAGREEKCAP.BO": "NAGREEKA CAPITAL & INFRASTRUCT",
        "NAINAMS.BO": "NAINA SEMICONDUCTOR LTD.",
        "NAKODA.BO": "NAKODA LIMITED",
        "NARPROP.BO": "Narendra Properties Ltd.",
        "NATCAPSUQ.BO": "Natural Capsules Ltd.",
        "NATECO.BO": "Natco Economicals Limited",
        "NATFIT.BO": "NATIONAL FITTINGS LIMITED",
        "NATHBIOGEN.BO": "NATH BIO-GENES (INDIA) LTD",
        "NATHUEC.BO": "Natura Hue Chem Ltd.",
        "NATIONALUM6.BO": "NATIONALUM6.BO",
        "NATIONSTD.BO": "NATIONAL STANDARD (INDIA) LTD.",
        "NATNSWI.BO": "NATIONAL SWITCHGEARS LTD.",
        "NATPEROX.BO": "National Peroxide Limited",
        "NATRAJPR.BO": "Natraj Proteins Ltd.",
        "NAUKRI.BO": "Info Edge (India) Limited",
        "NAUKRI6.BO": "NAUKRI6.BO",
        "NAVIGANT.BO": "Navigant Corporate Advisors Li",
        "NAVINFLUOR.BO": "NAVIN FLUORINE INTERNATIONAL L",
        "NAVKARCORP.BO": "Navkar Corporation Limited",
        "NAVKETAN.BO": "Navketan Merchants Limited",
        "NBCC.BO": "NBCC (India) Limited",
        "NBFOOT.BO": "NB Footwear Limited",
        "NCC.BO": "NCC LIMITED",
        "NCJINPP.BO": "NCJ INTER PP",
        "NDL.BO": "NANDAN DENIM LIMITED",
        "NECCLTD.BO": "NORTH EASTERN CARRYING CORPORA",
        "NECLIFE.BO": "Nectar Lifesciences Limited",
        "NEELKAN.BO": "Neelkanth Rockminerals Ltd.",
        "NEHAINT.BO": "NEHA INTERNATIONAL LTD.",
        "NELCAST.BO": "Nelcast Limited",
        "NELCO.BO": "Nelco Limited",
        "NEOCORP.BO": "Neo Corp International Ltd",
        "NEOINFRA.BO": "NEO INFRACON LTD.",
        "NEPCMICON.BO": "NEPC INDIA LTD.",
        "NESCO.BO": "NESCO LTD.",
        "NESTLEIND.BO": "NESTLE INDIA LTD.",
        "NESTLEIND6.BO": "NESTLEIND6.BO",
        "NET4.BO": "NET4.BO",
        "NETLINK.BO": "Netlink Solutions India Ltd",
        "NETTLINX.BO": "Nettlinx Ltd",
        "NETWORK.BO": "Network Limited",
        "NETWORK186.BO": "NETWORK186.BO",
        "NETWORTH.BO": "Monarch Networth Capital Limited",
        "NEULANDLAB.BO": "NEULAND LABORATORIES LTD.",
        "NEWEVER.BO": "NEWEVER TRADE WINGS LTD",
        "NEWMKTADV.BO": "NEW MARKETS ADVISORY LTD.",
        "NEXXOFT.BO": "Nexxoft Infotel Ltd",
        "NEYCERI.BO": "NEYCER INDIA LTD.",
        "NEYVELILIG.BO": "Neyveli Lignite Corporation Limited",
        "NGARJNG.BO": "NAGARJUNA GRANITES LTD.",
        "NGLFINE.BO": "NGL Fine-Chem Ltd.",
        "NH.BO": "Narayana Hrudayalaya Limited",
        "NHPC.BO": "NHPC Ltd.",
        "NICCO.BO": "NICCO CORPORATION LTD.",
        "NICCOPAR.BO": "Nicco Parks & Resorts Limited",
        "NIDHGRN.BO": "Nidhi Granites Limited",
        "NIFTYBEES.BO": "Goldman Sachs Mutual Fund - Goldman Sachs Nifty Exchange Traded Scheme",
        "NIFTYEES.BO": "Edelweiss ETF- Nifty 50",
        "NIHARINF.BO": "Nihar Info Global Ltd",
        "NIITLTD.BO": "NIIT LTD.",
        "NIKHILAD.BO": "Nikhil Adhesives Ltd.",
        "NILACHAL.BO": "NILACHAL REFRACTORIES LTD.",
        "NILE.BO": "Nile Ltd.",
        "NILKAMAL.BO": "Nilkamal Limited",
        "NIPPOBATRY.BO": "INDO-NATIONAL LTD.",
        "NIRAVCOM.BO": "Nirav Commercials Limited",
        "NIRLON.BO": "Nirlon Ltd.",
        "NITCO.BO": "Nitco Limited",
        "NITESHEST.BO": "NITESH ESTATES LTD",
        "NITINBBPH.BO": "NITINFIRE*",
        "NITINFIRE6.BO": "NITINFIRE6.BO",
        "NITINSPIN.BO": "Nitin Spinners Ltd.",
        "NITTAGELA.BO": "Nitta Gelatin India Limited",
        "NMDC.BO": "NMDC LTD.",
        "NOBLEXP.BO": "Noble Explochem Ltd.",
        "NOCIL.BO": "NOCIL Limited",
        "NOGMIND.BO": "Neogem India Ltd.",
        "NOIDATOLL.BO": "NOIDA TOLL BRIDGE COMPANY LTD.",
        "NOIMC.BO": "Noida Medicare Centre Ltd",
        "NOL.BO": "NATIONAL OXYGEN LTD.",
        "NORTHLINK.BO": "Northlink Fiscal And Capital S",
        "NOVAGOLD.BO": "NovaGold Petro Resources Ltd",
        "NOVARTIND.BO": "NOVARTIS INDIA LTD.",
        "NOVARTIND6.BO": "NOVARTIND6.BO",
        "NRBBEARING.BO": "NRB BEARINGS LTD.",
        "NRC.BO": "NRC Ltd.",
        "NRINTER.BO": "NR International Ltd.",
        "NTPC.BO": "NTPC Ltd.",
        "NUBALIN.BO": "NUBAL (INDIA) LTD.",
        "NUCHEM.BO": "NUCHEM LTD.",
        "NUMEM.BO": "NUMECH EMBALLAGE LTD.",
        "NUTEK.BO": "Nu Tek India Ltd",
        "NUTRA.BO": "NUTRAPLUS INDIA LTD",
        "NUTRICIRCLE.BO": "Nutricircle Limited",
        "NUWAY.BO": "NUWAY ORGANIC NATURALS INDIA L",
        "NYLOFIL.BO": "NYLOFIL.BO",
        "NYSSACORP.BO": "NYSSA CORPORATION LIMITED",
        "OASIS.BO": "OASIS TRADELINK LTD",
        "OBRSESY.BO": "Overseas Synthetics Ltd.",
        "OCL.BO": "OCL India Limited",
        "ODYCORP.BO": "Odyssey Corporation Ltd",
        "OFSS6.BO": "OFSS6.BO",
        "OKPLA.BO": "OK Play India Limited",
        "OLPCL.BO": "OLYMPIC CARDS LTD.",
        "OLYCAP.BO": "OLYMPIA CAPITALS LTD.",
        "OMANSH.BO": "OMANSH ENTERPRISES LTD",
        "OMAXE.BO": "Omaxe Ltd.",
        "OMEGALAB.BO": "OMEGALAB.BO",
        "OMKAR.BO": "Omkar Overseas Ltd",
        "ONELIFECAP.BO": "ONELIFE CAPITAL ADVISORS LTD.",
        "ONGC4.BO": "ONGC4.BO",
        "ONIDA.BO": "ONIDA.BO",
        "ONIDSAK.BO": "ONIDA SAKA LTD.",
        "ONMOBBBPH.BO": "ONMOBGLO",
        "OPCHAINS.BO": "O. P. Chains Limited",
        "OPTIEMUS.BO": "OPTIEMUS INFRACOM LTD",
        "OPTOCIRCUI.BO": "OPTO CIRCUITS (INDIA) LTD.",
        "OPTOCIRCUI6.BO": "OPTOCIRCUI6.BO",
        "ORBITCORP.BO": "ORBIT CORPORATION LTD.",
        "ORBITPL.BO": "ORBIT POLYESTER LTD.",
        "OREXTR.BO": "ORISSA EXTRUSIONS LTD.",
        "ORGINFO.BO": "ORG INFORMATICS LTD.",
        "ORICON.BO": "Oricon Enterprises Limited",
        "ORIENTABRA.BO": "ORIENT ABRASIVES LTD.",
        "ORIENTALTL.BO": "ORIENTAL TRIMEX LTD.",
        "ORIENTBELL.BO": "ORIENT BELL LIMITED",
        "ORIENTLTD.BO": "ORIENT PRESS LTD.",
        "ORIENTREF.BO": "ORIENT REFRACTORIES LTD.",
        "ORIENTTR.BO": "ORIENT TRADELINK LTD.",
        "ORIQUAL.BO": "ORIQUAL.BO",
        "ORIREME.BO": "ORIENTAL REMEDIES & HERBALS LT",
        "ORNTSYN.BO": "ORNTSYN.BO",
        "OROSMITHS.BO": "OROSIL SMITHS INDIA LTD.",
        "ORTIN.BO": "Ortin Laboratories Ltd.",
        "ORTINLAABS.BO": "ORTIN LABORATORIES LTD",
        "ORVENPR.BO": "Oriental Veneer Products Ltd.",
        "OSCARGLO.BO": "Oscar Global Ltd.",
        "OSEASPR.BO": "OSEASPRE CONSULTANTS LTD.",
        "OSWALEA.BO": "OSWAL LEASING LTD.",
        "OSWALOR.BO": "Oswal Overseas Limited",
        "OTCO.BO": "OTCO International Ltd.",
        "OXIDE.BO": "OXIDES & SPECIALITIES LTD.",
        "OZONEWORLD.BO": "Ozone World Limited",
        "PAEL.BO": "PAE Ltd.",
        "PANACEABBPH.BO": "PANACEA BIO*",
        "PANACEABIO.BO": "Panacea Biotec Ltd.",
        "PANAMABBPH.BO": "PANAMA*",
        "PANAMAPET.BO": "PANAMA PETROCHEM LTD.",
        "PANASONIC.BO": "Panasonic Appliances India Company Limited",
        "PANCARBON.BO": "PANASONIC CARBON INDIA CO.LTD.",
        "PANCHSHEEL.BO": "PANCHSHEEL ORGANICS LTD.",
        "PANINDIAC.BO": "PAN India Corporation Ltd.",
        "PANJON.BO": "PANJON LTD.",
        "PANKAJPIYUS.BO": "Pankaj Piyush Trade & Inv. Ltd",
        "PANKAJPOLY.BO": "PANKAJ POLYPACK LTD.",
        "PANORAMUNI.BO": "PANORAMIC UNIVERSAL LTD.",
        "PAPERPROD.BO": "Huhtamaki PPL Limited",
        "PARAL.BO": "Parekh Aluminex Limited",
        "PARASPETRO.BO": "PARAS PETROFILS LTD.",
        "PARDI.BO": "PAREKH DISTRIBUTORS LTD.",
        "PAREKHPLAT.BO": "PAREKH PLATINUM LTD.",
        "PARHOSG.BO": "PARTH HOUSING AND ESTATE DEVEL",
        "PARIKSHA.BO": "Pariksha Fin-Invest-Lease Limi",
        "PARINFRA.BO": "PARAB INFRA LIMITED",
        "PARMCOS-B.BO": "Paramount Cosmetics (India) Limited",
        "PARNAXLAB.BO": "PARNAX LAB LTD.",
        "PARSHWANA.BO": "PARSHWANATH CORPORATION LTD.",
        "PARSOLI.BO": "PARSOLI CORPORATION LTD.",
        "PARTANI.BO": "Partani Appliances Limited",
        "PARTHAL.BO": "Parth Alluminium Limited",
        "PASCHIM.BO": "PASCHIM PETROCHEM LTD.",
        "PASHUSEO.BO": "PASHUPATI SEOHUNG LTD.",
        "PASUFIN.BO": "Pasupati Fincap Ltd.",
        "PASUPTAC.BO": "Pasupati Acrylon Ltd.",
        "PATELSAI.BO": "Patels Airtemp (India) Limited",
        "PATIDAR.BO": "PATIDAR BUILDCON LIMITED",
        "PATSPINLTD.BO": "PATSPIN INDIA LTD.",
        "PAUSHAKLTD.BO": "Paushak Limited",
        "PBMPOLY.BO": "PBM Polytex Limited",
        "PCCOSMA.BO": "Pee Cee Cosma Sope Ltd.",
        "PCJEWELLER.BO": "PC JEWELLER LTD.",
        "PCPROD.BO": "PC Products India Limited",
        "PEL.BO": "PIRAMAL ENTERPRISES LTD.",
        "PENARINBBPH.BO": "PENNAR IND*",
        "PENINLAND.BO": "PENINSULA LAND LTD.",
        "PENINLAND6.BO": "PENINLAND6.BO",
        "PENNARBBPH.BO": "PENNARIND*",
        "PENPEBS.BO": "Pennar Engineered Building Sys",
        "PENTAGLO.BO": "PENTAGON GLOBAL SOLUTIONS LTD.",
        "PENTFOR-B.BO": "PENTAFOUR PRODUCTS LTD.",
        "PERFEPA.BO": "Perfectpac Ltd.",
        "PERMAGN.BO": "Permanent Magnets Limited",
        "PERVASIVE.BO": "Pervasive Commodities Limited",
        "PETRONET.BO": "Petronet LNG Ltd.",
        "PFIZER.BO": "Pfizer Limited",
        "PFIZER6.BO": "PFIZER6.BO",
        "PFOCUS.BO": "Prime Focus Limited",
        "PGEL.BO": "PG ELECTROPLAST LTD.",
        "PGHH.BO": "PROCTER & GAMBLE HYGIENE & HEA",
        "PGHH6.BO": "PGHH6.BO",
        "PGINDST.BO": "PG INDUSTRY LTD.",
        "PHCAP.BO": "PH Capital Ltd.",
        "PHELAPP.BO": "PHELIX APPLIANCES LTD.",
        "PHILIPCARB.BO": "PHILLIPS CARBON BLACK LTD.",
        "PHOENIXLL.BO": "PHOENIX LAMPS LIMITED",
        "PHOENIXLTD.BO": "THE PHOENIX MILLS LTD",
        "PHOENIXTN.BO": "PHOENIX TOWNSHIP LTD",
        "PHOENXINTL.BO": "PHOENIX INTERNATIONAL LTD.",
        "PHOTON.BO": "Photon Capital Advisors Ltd.",
        "PHOTOQUP.BO": "Photoquip India Ltd.",
        "PHRMASI.BO": "Phaarmasia Limited",
        "PHYTO.BO": "Phyto Chem (India) Limited",
        "PILITA.BO": "Pil Italica Lifestyle Limited",
        "PINCON.BO": "Pincon Spirit Limited",
        "PINEANIM.BO": "PINE ANIMATION LIMITED",
        "PIONDIST.BO": "PIONEER DISTILLERIES LTD.",
        "PIONEEREMB.BO": "PIONEER EMBROIDERIES LTD.",
        "PIONRINV.BO": "Pioneer Investcorp Limited",
        "PIPAVAVDOC.BO": "RELIANCE DEFENCE AND ENGINEERIN",
        "PIPAVAVDOC6.BO": "PIPAVAVDOC6.BO",
        "PIRPHYTO.BO": "PIRAMAL PHYTOCARE LIMITED",
        "PITHP.BO": "Pithampur Poly Products Ltd",
        "PITTILAM.BO": "PITTI LAMINATIONS LTD.",
        "PIXTRANS.BO": "Pix Transmissions Ltd.",
        "PLASTIBLEN.BO": "PLASTIBLENDS INDIA LTD.",
        "PLATINUM.BO": "PLATINUM CORPORATION LTD.",
        "PMCFIN.BO": "PMC FINCORP LIMITED",
        "PML.BO": "Paul Merchants Ltd.",
        "PMTELELIN.BO": "PM Telelinnks Ltd",
        "PNBGILTS.BO": "PNB Gilts Ltd.",
        "PNC6.BO": "PNC6.BO",
        "PNTKYOR.BO": "Pentokey Organy (India) Limited",
        "PNTSF6.BO": "PNTSF6.BO",
        "PODDARBBPH.BO": "PODDAR PIG*",
        "POEL.BO": "POCL ENTERPRISES LTD",
        "POKARNA.BO": "Pokarna Ltd.",
        "POLSON.BO": "Polson Ltd.",
        "POLYCHEM.BO": "Polychem Ltd.",
        "POLYCHMP.BO": "Polymechplast Machines, Ltd.",
        "POLYCON.BO": "Polycon International Ltd.",
        "POLYMAC.BO": "POLYMAC THERMOFORMERS LTD",
        "POLYMED.BO": "POLY MEDICURE LTD.",
        "POLYPLEX.BO": "Polyplex Corporation Limited",
        "POLYTEX.BO": "POLYTEX INDIA LTD.",
        "POPULARES.BO": "Popular Estate Management Ltd.",
        "PRADIP.BO": "Pradip Overseas Limited",
        "PRAENG.BO": "PRAJAY ENGINEERS SYNDICATE LTD",
        "PRAGBOS.BO": "Prag Bosimi Synthetics Ltd.",
        "PRAJIND6.BO": "PRAJIND6.BO",
        "PRAJINDBBPH.BO": "PRAJIND",
        "PRAKASHCON.BO": "PRAKASH CONSTROWELL LTD.",
        "PRAKSOV.BO": "PRAKASH SOLVENT EXTRACTIONS LT",
        "PRALE.BO": "PRAKASH LEASING LTD.",
        "PRAMANC.BO": "PRAMAN CAPITAL MARKET SERVICES",
        "PRAMFIN.BO": "PRAMADA FINVEST LTD.",
        "PRATIK.BO": "Pratik Panels Ltd.",
        "PRAVEEN.BO": "PRAVEEN PROPERTIES LTD.",
        "PRECAM.BO": "Precision Camshafts Limited",
        "PRECISION.BO": "Precision Containeurs Limited",
        "PREMCAP.BO": "Premier Capital Services Limited",
        "PREMCO.BO": "Premco Global Ltd.",
        "PREMEXPLQ.BO": "Premier Explosives Limited",
        "PREMIER.BO": "Premier Ltd.",
        "PREMIERPOL.BO": "PREMIER POLYFILM LTD.",
        "PREMIND.BO": "PREMIND.BO",
        "PREMKUT.BO": "PREM KUTIR ESTATES & PROPERTIE",
        "PREMPIPES.BO": "PREMIER PIPES LTD.",
        "PREMSYN.BO": "Premier Synthetics Ltd.",
        "PRERINFRA.BO": "Prerna Infrabuild Limited",
        "PRESISH.BO": "PRESISH.BO",
        "PRESYNT.BO": "PREMIER SYNT",
        "PRICOL.BO": "Pricol Ltd.",
        "PRIMECAPM.BO": "PRIME CAPITAL MARKET LTD.",
        "PRIMEPT.BO": "PRIME PETRO PRODUCTS LTD.",
        "PRIMSOL.BO": "PRIME SOLVENT EXTRACTIONS LTD.",
        "PRISMER.BO": "PRISMER.BO",
        "PRISMINFO.BO": "Prism Informatics Ltd.",
        "PRITHVI.BO": "Prithvi Information Solutions Limited",
        "PRITHVISOF.BO": "PRITHVI EXCHANGE(INDIA) LTD",
        "PRIYADSP.BO": "Priyadarsini Limited",
        "PRIYALT.BO": "Priya Ltd.",
        "PRIYANK.BO": "PRIYANKA UDYOG LTD.",
        "PRIYFAB.BO": "PRIYADARSHINI FABS LTD.",
        "PRMRPRT.BO": "PREMIER PROTEINS LTD.",
        "PRMRVNY-B.BO": "PREMIER VINYL FLOORING LTD.",
        "PROAIMENT.BO": "Proaim Enterprises Limited",
        "PROFINC.BO": "Pro Fin Capital Services Ltd.",
        "PROVEST.BO": "PROVESTMENT SERVICES LTD.",
        "PROVOGE.BO": "PROVOGUE (INDIA) LTD.",
        "PROVOGUBBPH.BO": "PROVOGUEIND*",
        "PROZONINTU.BO": "PROZONINTU",
        "PRSNTIN.BO": "PRASHANT INDIA LTD.",
        "PRSRSYN-B.BO": "PARASRAMPURIA SYNTHETICS LTD.",
        "PRSYNLT.BO": "PARAS SYN LT",
        "PRSYNP1.BO": "PARAS SYN PP",
        "PRWOLEN.BO": "Prakash Woollen & Synthetic Mills Limited",
        "PSL.BO": "PSL LTD.",
        "PSTL.BO": "PYRAMID SAIMIRA THEATRE LTD.",
        "PTC.BO": "PTC India Limited",
        "PTC6.BO": "PTC INDIA LTD",
        "PTL.BO": "PTL Enterprises Limited",
        "PULSRIN.BO": "PULSAR INTERNATIONAL LTD.",
        "PUNEETRE.BO": "Rishiroop Limited",
        "PUNFIBR.BO": "PUNJAB FIBRES LTD.",
        "PUNITCO.BO": "Punit Commercials Ltd.",
        "PUNJLLOYD.BO": "Punj Lloyd Ltd.",
        "PUNJLLOYD4.BO": "PUNJLLOYD4.BO",
        "PUNSUMI.BO": "PUNSUMI INDIA LTD.",
        "PUNWOOLC.BO": "Punjab Woolcombers Limited",
        "PURITY.BO": "Purity Flex Pack Ltd",
        "PURSHOTTAM.BO": "PURSHOTTAM INVESTOFIN LTD",
        "PURVA6.BO": "PURVA6.BO",
        "PUSHPA.BO": "PUSHPANJALI FLORICULTURE LTD.",
        "PVR.BO": "PVR Limited",
        "PVRBBPH.BO": "PVR LTD*",
        "PVVINFRA.BO": "PVV Infra Limited",
        "PWASML.BO": "Prakash Woollen & Synthetic Mi",
        "PYXISFIN.BO": "Pyxis Finvest Limited",
        "QGOLDHALF.BO": "Quantum Mutual Fund - Quantum Gold Fund",
        "QNIFTY.BO": "Quantum Mutual Fund - Quantum Index Fund",
        "QUASAR.BO": "QUASAR INDIA LTD",
        "QUINTEGRA.BO": "Quintegra Solutions Limited",
        "RAAJMEDI.BO": "RAAJ MEDISAFE INDIA LTD.",
        "RADGLOBAL.BO": "RADFORD GLOBAL LIMITED",
        "RADICO.BO": "Radico Khaitan Ltd.",
        "RADICO6.BO": "RADICO6.BO",
        "RADRO.BO": "RADIANT ROTOGRAVURE LTD.",
        "RAGHAVAEPL.BO": "RAGHAVA ESTATES AND PROPERTIES",
        "RAGHUNAT.BO": "Raghunath International Ltd.",
        "RAGHUSYN.BO": "Raghuvir Synthetics Ltd.",
        "RAGHUTOB.BO": "R T C L Limited",
        "RAHME.BO": "Rahul Merchandising Limited",
        "RAIN6.BO": "RAIN6.BO",
        "RAINBOWDQ.BO": "Rainbow Denim Ltd.",
        "RAINBOWF.BO": "Rainbow Foundations Limited",
        "RAINBRE.BO": "RAINBRE.BO",
        "RAINCOBBPH.BO": "RAIN",
        "RAIREKMOH.BO": "RAI SAHEB REKHCHAND MOHOTA SPG",
        "RAJABAH.BO": "RAJA BAHADUR INTERNATIONAL LTD",
        "RAJDHNIL.BO": "Allied Herbals Limited",
        "RAJESHEXPO4.BO": "RAJESHEXPO4.BO",
        "RAJGLOWIR.BO": "Rajratan Global Wire Limited",
        "RAJKOTINV.BO": "Rajkot Investment Trust Limite",
        "RAJKSYN.BO": "Rajkamal Synthetics Ltd.",
        "RAJMALL.BO": "RAJESH MALLEABLES LTD.",
        "RAJOOENG.BO": "Rajoo Engineers Ltd.",
        "RAJPALAYAM.BO": "RAJAPALAYAM MILLS LTD.",
        "RAJPOLY.BO": "RAJASTHAN POLYESTERS LTD.",
        "RAJPUTANA.BO": "Rajputana Investment and Finan",
        "RAJSOLV.BO": "RAJESH SOLVEX LTD.",
        "RAJSPTR.BO": "Rajasthan Petro Synthetics Limited",
        "RALEGRA.BO": "Ravileela Granites Ltd.",
        "RALLIS.BO": "Rallis India Limited",
        "RAMAPHO.BO": "Rama Phosphates Limited",
        "RAMAVISION.BO": "RAMA VISION LTD.",
        "RAMCOSUP.BO": "RAMCO SUPER LEATHERS LTD.",
        "RAMGOPOLY.BO": "RAMGOPAL POLYTEX LTD.",
        "RAMINFO.BO": "Raminfo Limited",
        "RAMMA.BO": "Rammaica (India) Ltd.",
        "RAMSTEL.BO": "RAMS TRANSFORMERS LTD.",
        "RANBAXY.BO": "Ranbaxy Laboratories Ltd.",
        "RANDER.BO": "Rander Corporation Ltd.",
        "RANEENGINE.BO": "RANE ENGINE VALVE LTD.",
        "RANKLIN.BO": "Ranklin Solutions Ltd.",
        "RAPICUT.BO": "Rapicut Carbides Ltd.",
        "RASIELEC.BO": "Rasi Electrodes Ltd.",
        "RASOI.BO": "Rasoi Ltd.",
        "RASOYPR.BO": "Rasoya Proteins Limited",
        "RASSIREF.BO": "Raasi Refractories Ltd.",
        "RATHIBAR.BO": "Rathi Bars Limited",
        "RATHISPA.BO": "RATHI ISPAT LTD.",
        "RATVA.BO": "RATTAN VANASPATI LTD.",
        "RAUNAQEPC.BO": "Raunaq EPC International Limit",
        "RAUNAQINTL.BO": "RAUNAQINTL.BO",
        "RAVRAJI.BO": "RAVRAJ IMPEX LTD.",
        "RAYLA.BO": "Raymed Labs Ltd.",
        "RAYMOND.BO": "Raymond Limited",
        "RAYMOND6.BO": "RAYMOND6.BO",
        "RBL.BO": "RANE BRAKE LINING LTD.",
        "RCAPBUILAD.BO": "RELIANCE MUTUAL FUND- RELIANCE",
        "RCAPBUILAG.BO": "RELIANCE MUTUAL FUND- RELIANCE",
        "RCAPBUILBD.BO": "RELIANCE MUTUAL FUND- RELIANCE",
        "RCAPBUILBG.BO": "RELIANCE MUTUAL FUND- RELIANCE",
        "RCAPBUILCD.BO": "Reliance Mutual Fund",
        "RCAPBUILCG.BO": "Reliance Mutual Fund",
        "RCAPBULADD.BO": "RELIANCE MUTUAL FUND - RELIANC",
        "RCAPBULADG.BO": "RELIANCE MUTUAL FUND- RELIANCE",
        "RCAPBULBDD.BO": "RELIANCE MUTUAL FUND - RELIANC",
        "RCAPBULBDG.BO": "RELIANCE MUTUAL FUND- RELIANCE",
        "RCAPBULCDD.BO": "Reliance Mutual Fund",
        "RCAPBULCDG.BO": "Reliance Mutual Fund",
        "RCBFIIAD.BO": "Reliance Mutual Fund",
        "RCBFIIADD.BO": "Reliance Mutual Fund",
        "RCBFIIADG.BO": "Reliance Mutual Fund",
        "RCBFIIAG.BO": "Reliance Mutual Fund",
        "RCBFIIBD.BO": "Reliance Mutual Fund",
        "RCBFIIBDD.BO": "Reliance Mutual Fund",
        "RCBFIIBDG.BO": "Reliance Mutual Fund",
        "RCBFIIBG.BO": "Reliance Mutual Fund",
        "RCBFIICD.BO": "Reliance Mutual Fund",
        "RCBFIICDD.BO": "Reliance Mutual Fund",
        "RCBFIICDG.BO": "Reliance Mutual Fund",
        "RCBFIICG.BO": "Reliance Mutual Fund",
        "RCBFIIIAD.BO": "Reliance Mutual Fund",
        "RCBFIIIAG.BO": "Reliance Mutual Fund",
        "RCBFIIIAX.BO": "Reliance Mutual Fund",
        "RCBFIIIAZ.BO": "Reliance Mutual Fund",
        "RCCL.BO": "Rajasthan Cylinders & Containe",
        "RCL.BO": "Radhagobind Commercial Limited",
        "RCLEDIIADD.BO": "RELIANCE CLOSE ENDED EQUITY FU",
        "RCLEDIIADG.BO": "RELIANCE CLOSE ENDED EQUITY FU",
        "RCLEDPLADD.BO": "RELIANCE MUTUAL FUND - RELIANC",
        "RCLEDPLADG.BO": "RELIANCE MUTUAL FUND- RELIANCE",
        "RCLEDPLBDD.BO": "RELIANCE MUTUAL FUND - RELIANC",
        "RCLEDPLBDG.BO": "RELIANCE MUTUAL FUND- RELIANCE",
        "RCLENDIIAD.BO": "RELIANCE CLOSE ENDED EQUITY FU",
        "RCLENDIIAG.BO": "RELIANCE CLOSE ENDED EQUITY FU",
        "RCLENDPLAD.BO": "RELIANCE MUTUAL FUND- RELIANCE",
        "RCLENDPLAG.BO": "RELIANCE MUTUAL FUND- RELIANCE",
        "RCLENDPLBD.BO": "RELIANCE MUTUAL FUND- RELIANCE",
        "RCLENDPLBG.BO": "RELIANCE MUTUAL FUND- RELIANCE",
        "RDBRL.BO": "RDB RASAYANS LTD.",
        "RDEL.BO": "Reliance Defence and Engineeri",
        "REALSTR.BO": "Real Strips Limited",
        "RECLTD.BO": "Rural Electrification Corporation Limited",
        "RECLTD4.BO": "RECLTD4.BO",
        "REDINGTON.BO": "Redington (India) Ltd.",
        "REGENTRP.BO": "Regent Enterprises Limited",
        "REGTRUS.BO": "Regency Trust Ltd.",
        "RELAXO.BO": "Relaxo Footwears Limited",
        "RELCAPITAL.BO": "Reliance Capital Limited",
        "RELCNX100.BO": "RELIANCE MUTUAL FUND - R SHARE",
        "RELCNXINAV.BO": "i-NAV RELIANCE CNX100",
        "RELGOLD.BO": "Reliance Mutual Fund - R* Shares Gold ETF",
        "RELGOLDINAV.BO": "i-NAV RELIANCE GOLD",
        "RELIANCE4.BO": "RELIANCE4.BO",
        "RELIGARE.BO": "Religare Enterprises Limited",
        "RELINDBBPH.BO": "RELIANCIND*",
        "RELINFBBPH.BO": "RELINFBBPH*",
        "RELNFTYINAV.BO": "i-NAV RELIANCE NIFTY",
        "RELNIFTY.BO": "RELIANCE MUTUAL FUND - R SHARE",
        "RELSENSEX.BO": "Reliance Mutual Fund",
        "RELSIND.BO": "RELSON INDIA LTD.",
        "RELSNSXINAV.BO": "i-NAV RELIANCE SENSEX",
        "REMIEDEL.BO": "Remi Edelstahl Tubulars Ltd",
        "RENUKA6.BO": "RENUKA6.BO",
        "REPRO.BO": "Repro India Limited",
        "RESONANCE.BO": "Resonance Specialties Limited",
        "RESPONSINF.BO": "RESPONSE INFORMATICS LTD",
        "RETIFNL.BO": "REALTIME FINLEASE LTD.",
        "REVAORG.BO": "REVATI ORGANICS LTD.",
        "RFLINT.BO": "RFL International Ltd",
        "RGCEL.BO": "Real Growth Commercial Enterpr",
        "RGF.BO": "RGF Capital Markets Limited",
        "RHNISTR.BO": "ROHINI STRIPS LTD.",
        "RHUTUDY.BO": "RHUTU UDYOG (INDIA) LTD.",
        "RICHUNV.BO": "RICH UNIVERSE NETWORK LTD.",
        "RICOHQ.BO": "Ricoh India Limited",
        "RIDDHI.BO": "Riddhi Siddhi Gluco Biols Limited",
        "RIDHISYN.BO": "RIDHI SYNTHETICS LTD.",
        "RIR.BO": "Ruttonsha International Rectifier Ltd.",
        "RISAINTL.BO": "RISA INTERNATIONAL LTD.",
        "RISHILASE.BO": "Rishi Laser Ltd",
        "RISHIROOP.BO": "Rishiroop Limited",
        "RITESHIN.BO": "Ritesh International Ltd.",
        "RJKMRFR.BO": "Rajkumar Forge Ltd.",
        "RJNIEXT.BO": "TROMBO EXTRACTIONS LTD",
        "RJSHAH.BO": "R.J.SHAH & CO.LTD.",
        "RKDL.BO": "RAVI KUMAR DISTILLERIES LTD.",
        "RKFORGE.BO": "Ramkrishna Forgings Limited",
        "RLF.BO": "RLF Ltd.",
        "RLL.BO": "ROSELABS LTD.",
        "RMCL.BO": "Radha Madhav Corp. Ltd.",
        "RML.BO": "RANE (MADRAS) LTD.",
        "RMMIL.BO": "RESURGERE MINES & MINERALS IND",
        "RNBDENIMS.BO": "R&B DENIMS LTD",
        "RNRL.BO": "RELIANCE NATURAL RESOURCES LTD",
        "ROCKONENT.BO": "Rockon Enterprises Limited",
        "ROCKONFIN.BO": "ROCKONFIN.BO",
        "ROCKTHR.BO": "ROCKLAND THERMIONICS LTD.",
        "ROLLT.BO": "Rollatainers Limited",
        "ROLTA.BO": "Rolta India Limited",
        "ROPLAS.BO": "ROPLAS (INDIA) LTD.",
        "ROSEMER.BO": "ROSE MERC.LTD.",
        "ROSSELLIND.BO": "ROSSELL INDIA LTD.",
        "ROTO.BO": "Roto Pumps Limited",
        "ROYALCU.BO": "Royal Cushion Vinyl Products",
        "ROYALIND.BO": "ROYAL INDIA CORPORATION LIMITE",
        "RPGLIFE.BO": "RPG LIFE SCIENCES LTD.",
        "RSCINT.BO": "RSC International Ltd",
        "RSCORP.BO": "R.S CORPORATION LTD.",
        "RSWM.BO": "RSWM LTD.",
        "RUBFILA.BO": "Rubfila International Limited",
        "RUBRAME.BO": "RUBRA MEDICAMENTS LTD.",
        "RUBYMILLS.BO": "RUBY MILLS LTD.",
        "RUBYTEL.BO": "PANACHE INNOVATIONS LIMITED",
        "RUIAAQA.BO": "RUIA AQUACULTURE FARMS LTD.",
        "RUPA.BO": "RUPA & COMPANY LTD.",
        "RUPALAM.BO": "RUPAL LAMINATES LTD.",
        "RUSHIL.BO": "RUSHIL DECOR LTD.",
        "RUSODAY.BO": "RUSODAY.BO",
        "RUTRINT.BO": "RUTRON INTERNATIONAL LTD.",
        "SAAGRR.BO": "SAAG RR INFRA LTD.",
        "SABOOBR.BO": "Saboo Brothers Limited",
        "SABOOSOD.BO": "Saboo Sodium Chloro Ltd.",
        "SABTN.BO": "SRI ADHIKARI BROTHERS TELEVISI",
        "SACHI.BO": "SACHS INDIA LTD.",
        "SADBHAV6.BO": "SADBHAV6.BO",
        "SADHNANIQ.BO": "Sadhana Nitro Chem Ltd.",
        "SAENTER.BO": "South Asian Enterprises Limited",
        "SAFALHBS.BO": "SAFAL HERBS LIMITED",
        "SAGARPROD.BO": "SAGAR PRODUCTIONS LIMITED",
        "SAGRSOY-B.BO": "SAGAR SOYA PRODUCTS LTD.",
        "SAHARAHOUS.BO": "Sahara Housingfina Corporation Limited",
        "SAIBABA.BO": "SAI BABA INVESTMENT AND COMMER",
        "SAICAPI.BO": "SAI CAPITAL LTD.",
        "SAICOM.BO": "SAIANAND COMMERCIAL LIMITED",
        "SAINTGOBAIN.BO": "Saint-Gobain Sekurit India Limited",
        "SAKSOFT.BO": "Saksoft Limited",
        "SAL.BO": "SANGAM ADVISORS LTD.",
        "SALONACOT.BO": "SALONA COTSPIN LTD.",
        "SALORAINTL.BO": "SALORA INTERNATIONAL LTD.",
        "SAMKRG.BO": "Samkrg Pistons and Rings Limited",
        "SAMLEPU.BO": "SAM LEASECO LTD.",
        "SAMPRE.BO": "Sampre Nutritions Ltd.",
        "SAMSPIN.BO": "SAMRAT SPINNERS LTD.",
        "SAMTEL.BO": "Samtel Color Ltd.",
        "SAMTELIN.BO": "Samtel India Limited",
        "SAMYAKINT.BO": "Samyak International Limited",
        "SANBLUE.BO": "SANBLUE CORPORATION LTD.",
        "SANCF.BO": "SANCHAY FINVEST LTD.",
        "SANCTRN.BO": "Sanco Trans Ltd.",
        "SANDESH.BO": "The Sandesh Limited",
        "SANDESHBBPH.BO": "SANDESH LTD*",
        "SANDPLAST.BO": "Sand Plast India Ltd",
        "SANDURL.BO": "SANDUR LAMINATES LTD.",
        "SANGAMIND.BO": "SANGAM (INDIA) LTD.",
        "SANGFROID.BO": "Sang Froid Labs (India) Limite",
        "SANGHCO.BO": "Sanghi Corporate Services Limited",
        "SANGHIPOLY.BO": "SANGHI POLYESTERS LTD.",
        "SANGHVIFOR.BO": "SANGHVI FORGING AND ENGINEERIN",
        "SANGHVIMOV.BO": "SANGHVI MOVERS LTD.",
        "SANHP.BO": "SANGAM HEALTH CARE PRODUCTS LT",
        "SANIM.BO": "SANYO IMPEX LTD.",
        "SANINFRA.BO": "SANMIT INFRA LIMITED",
        "SANJIVIN.BO": "Sanjivani Paranteral Ltd.",
        "SANOFI.BO": "SANOFI INDIA LTD",
        "SANTASPN.BO": "Santaram Spinners Ltd.",
        "SANTOSHF.BO": "Santosh Fine Fab Ltd",
        "SANTOWIN.BO": "SANTOWIN CORPORATION LTD.",
        "SARAFSO.BO": "SARAF SONS (TRADERS) LTD.",
        "SAREGAMA.BO": "Saregama India Ltd",
        "SARLAPOLY.BO": "SARLA PERFORMANCE FIBERS LTD.",
        "SARTHAKGL.BO": "Sarthak Global Ltd.",
        "SARVODYA.BO": "SARVODAYA LABS LTD.",
        "SARVOTTAM.BO": "Sarvottam Finvest Limited",
        "SASKNBBPH.BO": "SASKEN COM*",
        "SATELINFO.BO": "SATELLITE INFOCONCEPTS LTD",
        "SATHAISPAT.BO": "SATHAVAHANA ISPAT LTD.",
        "SATRAPROP.BO": "Satra Properties India Ltd",
        "SAUMYA.BO": "Saumya Consultants Ltd.",
        "SAUMYACAP.BO": "SAUMYA CAPITAL LIMITED",
        "SAVINFOCO.BO": "Savant Infocomm Ltd.",
        "SAWABUSI.BO": "Sawaca Business Machines Limited",
        "SB&TINTL.BO": "SB & T INTERNATIONAL LTD.",
        "SB&TINTL6.BO": "SB&TINTL6.BO",
        "SBBJ6.BO": "SBBJ6.BO",
        "SBCL.BO": "Synergy Bizcon Limited",
        "SBIGETS.BO": "SBI Mutual Fund - SBI-ETF Gold",
        "SBISENSEX.BO": "SBI MUTUAL FUND - SBI ETF SENS",
        "SBL.BO": "SIDDARTH BUSINESSES LTD",
        "SBT6.BO": "SBT6.BO",
        "SCANDENT.BO": "SCANDENT IMAGING LIMITED",
        "SCANORG.BO": "SCAN ORGANICS LTD.",
        "SCANPGEOM.BO": "Scanpoint Geomatics Ltd",
        "SCFL.BO": "Shyam Century Ferrous Limited",
        "SCHABLON.BO": "Schablona India Ltd",
        "SCI4.BO": "SCI4.BO",
        "SCI6.BO": "SCI6.BO",
        "SCL.BO": "Sunshine Capital Ltd.",
        "SCOOTER.BO": "Scooters India Ltd.",
        "SCTL.BO": "Suncare Traders Limited",
        "SDBL.BO": "SOM DISTILLERIES & BREWERIES L",
        "SEAGUL.BO": "SEAGULL LEAFIN LTD.",
        "SEAMECLTD.BO": "Seamec Limited",
        "SEASONF.BO": "Seasons Furnishings Ltd",
        "SECALS.BO": "SECALS LTD.",
        "SEL.BO": "SANATHNAGAR ENTERPRISES LIMITE",
        "SELANBBPH.BO": "SELAN EXPLO*",
        "SELLWIN.BO": "SELLWIN TRADERS LIMITED",
        "SENINFO.BO": "SENTHIL INFOTEK LTD",
        "SEOFIDD.BO": "SBI Mutual Fund",
        "SEOFIDR.BO": "SBI Mutual Fund",
        "SEOFIGD.BO": "SBI Mutual Fund",
        "SEOFIGR.BO": "SBI Mutual Fund",
        "SEOFIIDD.BO": "SBI Mutual Fund",
        "SEOFIIDR.BO": "SBI Mutual Fund",
        "SEOFIIGD.BO": "SBI Mutual Fund",
        "SEOFIIGR.BO": "SBI Mutual Fund",
        "SEPSL.BO": "SEPSL.BO",
        "SEQPP.BO": "SEQ SOFT PP",
        "SEQSOFT.BO": "SEQUELSOFT INDIA LTD.",
        "SEQUELE.BO": "Sequel e-Routers Ltd.",
        "SEQUENT.BO": "SEQUENT SCIENTIFIC LTD.",
        "SETFBSE100.BO": "SBI ETF BSE 100 ETF",
        "SFLINTER.BO": "SFL International Limited",
        "SGARRES.BO": "SAGAR TOURIST RESORTS LTD.",
        "SGFL.BO": "SHREE GANESH FORGINGS LTD.",
        "SGL.BO": "STL GLOBAL LTD.",
        "SHAILJA.BO": "Shailja Commercial Trade Frenz",
        "SHAKTIGAS.BO": "SHRI SHAKTI LPG LTD.",
        "SHAKTIPR.BO": "Shakti Press Limited",
        "SHAKTIPUMP.BO": "SHAKTI PUMPS (INDIA) LTD.",
        "SHALIINF.BO": "SHALIBHADRA INFOSEC LTD.",
        "SHALPRO.BO": "Shalimar Productions Limited",
        "SHAMKENC.BO": "SHAMKEN COTSYN LTD.",
        "SHAMKMUL.BO": "SHAMKEN MULTIFAB LTD.",
        "SHAMKNSPIN.BO": "SHAMKEN SPINNERS LTD.",
        "SHANINT.BO": "SHAAN INTERWELL (INDIA) LTD.",
        "SHANTIGEAR.BO": "SHANTHI GEARS LTD.",
        "SHARDACROP.BO": "Sharda Cropchem Limited",
        "SHARIABEES.BO": "Goldman Sachs Mutual Fund - Goldman Sachs CNX Nifty Shariah Index Exchange Traded Scheme",
        "SHARP.BO": "Sharp India Ltd.",
        "SHARPRIN.BO": "Sharp Scan & Prints Limited",
        "SHASUNPHAR.BO": "SHASUNPHAR.BO",
        "SHAWGELTIN.BO": "NARMADA GELATINES LTD.",
        "SHAYONA.BO": "SHAYONA PETROCHEM LTD.",
        "SHBEARI.BO": "SHRAM BEARIN",
        "SHBEREN.BO": "SHRIRAM BEARINGS LTD.",
        "SHBHAGV.BO": "SHRI BHAGAVATI BRIGHT BARS LTD",
        "SHEENA.BO": "SHEENA.BO",
        "SHELMER.BO": "SHELL MERCANTILE CORP.LTD.",
        "SHETR.BO": "Shetron Ltd.",
        "SHGANEL.BO": "SHREE GANESH ELASTOPLAST LTD.",
        "SHGANES.BO": "SHREE GANESH KNIT (INDIA) LTD.",
        "SHGOVTR.BO": "SHREE SURGOVIND TRADELINK LTD.",
        "SHIKHAR.BO": "SHIKHAR CONSULTANTS LTD.",
        "SHILGRAVQ.BO": "Shilp Gravures Limited",
        "SHILPAMED.BO": "SHILPA MEDICARE LTD.",
        "SHILPLA.BO": "SHILPAX LABORATORIES LTD.",
        "SHIRPUR-G.BO": "SHIRPUR GOLD REFINERY LTD.",
        "SHIVA.BO": "Shivansh Finserv Limited",
        "SHIVALIK.BO": "Shivalik Rasayan Ltd.",
        "SHIVANA.BO": "SHIVANI VANASPATI LTD.",
        "SHIVGAR.BO": "SHIVGARH RESORTS LTD.",
        "SHIVKAMAL.BO": "Shivkamal Impex Limited",
        "SHIVKRUPA.BO": "Shivkrupa Machineries and Engi",
        "SHIVMED.BO": "Shiva Medicare Limited",
        "SHK.BO": "S H Kelkar and Company Limited",
        "SHLAKSHMI.BO": "Shri Lakshmi Cotsyn Limited",
        "SHOPERSTOP.BO": "Shoppers Stop Limited",
        "SHRAJSYNQ.BO": "Shree Rajasthan Syntex Ltd.",
        "SHRDAIS.BO": "Sharda Ispat Limited",
        "SHREEASHTA.BO": "SHREE ASHTAVINAYAK CINE VISION",
        "SHREEASHTA6.BO": "SHREEASHTA6.BO",
        "SHREEJAL.BO": "Shreejal Info Hubs Ltd",
        "SHREEJIPHOS.BO": "SHREEJI PHOSPHATE LTD.",
        "SHREEPAC.BO": "Shree Pacetronix Ltd",
        "SHREETULSI.BO": "SHREE TULSI ONLINE.COM LTD.",
        "SHRENTH.BO": "Proaim Enterprises Limited",
        "SHRENUJ.BO": "Shrenuj & Company Limited",
        "SHRGLTR.BO": "Shree Global Tradefin Limited",
        "SHRIASTER.BO": "SHRI ASTER SILICATES LIMITED",
        "SHRIBCL.BO": "Shri Bholanath Carpets Limited",
        "SHRIDINBBPH.BO": "SHRIDIN*",
        "SHRIDINE.BO": "Shri Dinesh Mills Limited",
        "SHRIKRISH.BO": "Shri Krishna Devcon Limited",
        "SHRIRAMEPC.BO": "Shriram EPC Limited",
        "SHRUSYN.BO": "SHRUTI SYNTHETIC LTD.",
        "SHSAINA.BO": "SHRI SAINATH PROTEINS LTD.",
        "SHVSUIT.BO": "SHIVA SUITINGS LTD.",
        "SHYAM.BO": "VENTURA GUARANTY LTD.",
        "SHYAMAINFO.BO": "SHYAMA INFOSYS LTD.",
        "SICAGEN.BO": "Sicagen India Limited",
        "SICL.BO": "SUVIDHA INFRAESTATE CORPORATIO",
        "SIDDHATUBE.BO": "SIDDHARTHA TUBES LTD.",
        "SIEMENS.BO": "Siemens Limited",
        "SIKOZY.BO": "Sikozy Realtors Ltd",
        "SILKTEX.BO": "SILKTEX LTD.",
        "SILSPL.BO": "SILSPL",
        "SILVERO.BO": "SILVER OAK COMMERCIAL LTD.",
        "SILVOAK.BO": "Silver Oak India Ltd.",
        "SIMMOND.BO": "Simmonds-Marshall Ltd",
        "SIMPLEXCAS.BO": "SIMPLEX CASTINGS LTD.",
        "SIMPLXMIL.BO": "Simplex Mills Company Limited",
        "SIMRAN.BO": "Simran Farms Ltd",
        "SINDHUTRAD.BO": "SINDHU TRADE LINKS LIMITED",
        "SINGER.BO": "Singer India Ltd.",
        "SINNAR.BO": "Sinnar Bidi Udyog Ltd.",
        "SIRISLT-B.BO": "SIRIS LTD.",
        "SIROHIA.BO": "Sirohia & Sons Limited",
        "SITAENT.BO": "Sita Enterprises Limited",
        "SITICABLE.BO": "SITI CABLE NETWORK LTD.",
        "SIYSIL.BO": "SIYARAM SILK MILLS LTD.",
        "SJCORP.BO": "SJ Corporation Ltd.",
        "SJVN.BO": "SJVN Limited",
        "SKFINDIA.BO": "SKF INDIA LTD.",
        "SKFL.BO": "SATKAR FINLEASE LTD",
        "SKIPPER.BO": "SKIPPER LTD",
        "SKP.BO": "SHRI KRISHNA PRASADAM LTD",
        "SKRABUL.BO": "Shukra Bullions Ltd.",
        "SKSMICRO6.BO": "SKSMICRO6.BO",
        "SKSNFAB.BO": "S KUMAR SNFB",
        "SKSYNFA.BO": "SKUMAR SYNFA",
        "SKSYNFB.BO": "S KUM SYN",
        "SKUMAR.BO": "S. Kumars Online Ltd.",
        "SKUMARF.BO": "S KUMARSYNFB",
        "SKUMARN.BO": "S. Kumars Nationwide Ltd.",
        "SKUMARN6.BO": "SKUMARN6.BO",
        "SKUMSNB.BO": "S KUMAR SNFB",
        "SKUMSNF.BO": "SKUMAR SYNFA",
        "SKUMSYF.BO": "S KUMARSNFAB",
        "SKUMSYN.BO": "SKUMARSYNFAB",
        "SKYLMILAR.BO": "Skyline Millars Ltd.",
        "SKYSS.BO": "Skypak Service Specialists Ltd.",
        "SMFIL.BO": "SMITHS & FOUNDERS (INDIA) LIMI",
        "SMIFS.BO": "SMIFS Capital Markets Limited",
        "SML.BO": "Soni Medicare Limited",
        "SMLISUZU.BO": "SML ISUZU LIMITED",
        "SMRUTHI.BO": "Smruthi Organics Limited",
        "SNGHLSW-B.BO": "SINGHAL SWAROOP ISPAT LTD.",
        "SNL.BO": "SNL Bearings Ltd.",
        "SNOWCEMIND.BO": "SNOWCEM INDIA LTD.",
        "SOASMUS.BO": "SOUTH ASIAN MUSHROOMS LTD.",
        "SOBHA.BO": "Sobha Limited",
        "SOBME.BO": "SOBHAGYA MERCHANTILE LTD.",
        "SOCRUSBIO.BO": "SOCRUS BIO SCIENCES LIMITED",
        "SOFTSOL.BO": "Softsol India Ltd.",
        "SOFTSOLBBPH.BO": "SOFTSOL IND*",
        "SOLIDCO.BO": "SOLID CONTAINERS LTD.",
        "SOLIDSTON.BO": "Solid Stone Company Limited",
        "SOMICONV.BO": "Somi Conveyor Beltings Ltd.",
        "SONAL.BO": "Sonal Mercantile Limited",
        "SONALAD.BO": "Sonal Adhesives Ltd",
        "SONCLOC.BO": "SONELL CLOCKS & GIFTS LTD.",
        "SONUSYN.BO": "SONU SYNTHETICS LTD.",
        "SOUNDCRAFT.BO": "SOUNDCRAFT.BO",
        "SOUTHFUEL.BO": "SOUTHERN FUEL LTD.",
        "SOUTLAT.BO": "SOUTHERN LATEX LTD.",
        "SPACEAGE.BO": "Spaceage Products Limited",
        "SPANCO.BO": "Spanco Ltd",
        "SPANCOPP.BO": "SPANC TELESY",
        "SPANDIAQ.BO": "Span Divergent Limited",
        "SPCAPIT.BO": "S P Capital Financing Ltd.",
        "SPELS.BO": "SPEL Semiconductor Limited",
        "SPENTA.BO": "Spenta International Limited",
        "SPHEREGSL.BO": "Sphere Global Services Ltd",
        "SPICEJET.BO": "SpiceJet Limited",
        "SPICEMBBPH.BO": "SPICEMBBPH",
        "SPICEMOBI.BO": "SPICE MOBILITY LIMITED",
        "SPICEMOBI6.BO": "SPICEMOBI6.BO",
        "SPISYS.BO": "Spisys Limited",
        "SPMLINFRA.BO": "SPML INFRA LIMITED",
        "SPRMPETBBPH.BO": "SUPREME PET*",
        "SPS.BO": "SPS FINQUEST LTD",
        "SPSINT.BO": "SPS International Ltd.",
        "SQL.BO": "SQL STAR INTERNATIONAL LTD.",
        "SQLST6.BO": "SQLST6.BO",
        "SQSBFSI.BO": "SQSBFSI",
        "SRAMSET.BO": "Shriram Asset Management Company Ltd",
        "SRANGMARK.BO": "Shree Rang Mark Travels Limited",
        "SRDAPRT.BO": "Sarda Proteins Ltd.",
        "SRECR.BO": "SREECHEM RESINS LTD.",
        "SREEL.BO": "SREELEATHERS LTD.",
        "SREEL2.BO": "SREEL2.BO",
        "SREIFPP.BO": "SREI PP2.5PD",
        "SREINFRA6.BO": "SREINFRA6.BO",
        "SRESTHA.BO": "Srestha Finvest Limited",
        "SRF.BO": "SRF LTD.",
        "SRFBBPH.BO": "SRF LIMITED*",
        "SRHHYPOLTD.BO": "SREE RAYALASEEMA HI-STRENGTH H",
        "SRHSYNT.BO": "SRH SYNTHETICS LTD.",
        "SRIMSPG.BO": "SRI MALINI S",
        "SRINANDAA.BO": "SRI NANDAA SPINNERS LTD.",
        "SRINF51.BO": "SREI INTERNA",
        "SRINIHAT.BO": "Srinivasa Hatcheries Limited",
        "SRIOMTR.BO": "Emergent Global Edu and Services Limited",
        "SRIPIPES.BO": "Srikalahasthi Pipes Limited",
        "SRIVAJRA.BO": "Sri Vajra Granites Limited",
        "SROGNGM.BO": "SRI GANAPATHY MILLS CO.LTD.",
        "SRSLTD.BO": "SRS LTD.",
        "SSDUNC.BO": "Schrader Duncan Limited",
        "SSK.BO": "SSK Lifestyles Limited",
        "SSLEL.BO": "Sir Shadi Lal Enterprises Limited",
        "SSORGS.BO": "S.S. Organics Limited",
        "SSPDL.BO": "SSPDL Ltd",
        "STAMPEDE.BO": "STAMPEDE CAPITAL LIMITED",
        "STAN.BO": "STANDARD CHARTERED PLC",
        "STANCAP.BO": "Standard Capital Markets Limited",
        "STANPACK.BO": "Stanpacks (India) Limited",
        "STANROS.BO": "STANROSE MAFATLAL INVESTMENTS",
        "STAR.BO": "Strides Shasun Limited",
        "STARDELTA.BO": "STAR DELTA TRANSFORMERS LIMITE",
        "STARLITE.BO": "Starlite Components Ltd.",
        "STARLOG.BO": "Starlog Enterprises Limited",
        "STARVOX.BO": "STARVOX.BO",
        "STCINDIA6.BO": "STCINDIA6.BO",
        "STCORP.BO": "S & T Corporation Limited",
        "STDBAT.BO": "STANDARD BATTERIES LTD.",
        "STDSFAC.BO": "STANDARD SURFACTANTS LTD.",
        "STDSHOE.BO": "STANDARD SHOE SOLE AND MOULD (",
        "STEERINTER.BO": "Sterling International Enterprises Ltd.",
        "STELCOST.BO": "STELCO STRIPS LTD.",
        "STELLAR.BO": "STELLAR CAPITAL SERVICES LTD",
        "STEP2COR.BO": "Step Two Corporation Limited",
        "STERLINH.BO": "Sterling Holiday Resorts (India) Limited",
        "STERLINH6.BO": "STERLINH6.BO",
        "STERSPN.BO": "STERLING SPINNERS LTD.",
        "STERWEB.BO": "STERLING WEBNET LTD.",
        "STEWARTQ.BO": "Stewarts & Lloyds Of India Ltd.",
        "STIGRAN.BO": "STI GRANITE INDIA LTD.",
        "STILESI.BO": "STILES INDIA LTD.",
        "STINDIA.BO": "STI INDIA LTD.",
        "STIPROD.BO": "STI PRODUCTS INDIA LTD.",
        "STOCKNET.BO": "STOCKNET INTERNATIONAL LTD.",
        "STONEIN.BO": "Stone India Ltd.",
        "STOTZBL.BO": "STOTZ-BLACKSMITHS LTD.",
        "STRGRENWO.BO": "Sterling Green Woods Limited",
        "STRLKAL.BO": "STERLING KALKSAND BRICKS LTD.",
        "STSERV.BO": "S.T. SERVICES LIMITED",
        "SUBEX.BO": "SUBEX LTD.",
        "SUBHTEX.BO": "SUBH TEX (INDIA) LTD",
        "SUBROS.BO": "Subros",
        "SUBSM.BO": "Subhash Silk Mills Limited",
        "SUCROSA.BO": "Super Crop Safe Ltd",
        "SUGALDAM.BO": "Sugal & Damani Share Brokers Ltd",
        "SUJANATWR.BO": "Sujana Towers Limited",
        "SUJANATWR6.BO": "SUJANATWR6.BO",
        "SULABEN.BO": "SULABH ENGINEERS & SERVICES LT",
        "SUMANMOTEL.BO": "SUMAN MOTELS LTD.",
        "SUMEDHA.BO": "Sumedha Fiscal Services Limited",
        "SUNASIAN.BO": "SUNRISE ASIAN LIMITED",
        "SUNCITYSY.BO": "Suncity Synthetics Ltd.",
        "SUNCLAYLTD.BO": "SUNDARAM-CLAYTON LTD.",
        "SUNDARAM.BO": "Sundaram Multi Pap Ltd.",
        "SUNDRMBRAK.BO": "Sundaram Brake Linings Ltd.",
        "SUNDRMFAST.BO": "Sundram Fasteners Limited",
        "SUNDRMFAST6.BO": "SUNDRMFAST6.BO",
        "SUNGOLD.BO": "Sungold Capital Ltd.",
        "SUNINFO.BO": "SUN INFOWAYS LTD.",
        "SUNKU.BO": "SUNKU.BO",
        "SUNSHINE.BO": "SUN AND SHINE WORLDWIDE LTD.",
        "SUNSOUI.BO": "Sun Source (india) Ltd",
        "SUPER.BO": "SUPER SALES INDIA LTD.",
        "SUPERBAK.BO": "Super Bakers (India) Ltd.",
        "SUPERHOUSE.BO": "SUPERHOUSE LTD.",
        "SUPERIA.BO": "SUPERIA.BO",
        "SUPERSYN.BO": "SUPER SYNCOTEX (INDIA) LTD.",
        "SUPPETRO.BO": "SUPREME PETROCHEM LTD.",
        "SUPRATRE.BO": "SUPRA TRENDS LIMITED",
        "SUPRDOM.BO": "SUPER DOMESTIC MACHINES LTD.",
        "SUPSOXL.BO": "SUPERIOR SOX LTD.",
        "SUPTANERY.BO": "SUPER TANNERY LIMITED",
        "SURAJ.BO": "Suraj Products Ltd.",
        "SURAJLTD.BO": "SURAJ LTD.",
        "SURANACORP.BO": "SURANA CORPORATION LTD.",
        "SURFUNC.BO": "SURYA FUN CITY LTD.",
        "SURYAINDIA.BO": "Surya India Limited",
        "SURYAROSNI.BO": "Surya Roshni Limited",
        "SURYNGRF.BO": "SFL International Limited",
        "SUVEN.BO": "Suven Life Sciences Limited",
        "SUYOG.BO": "SUYOG TELEMATICS LTD",
        "SVAINDIA.BO": "SVA INDIA LTD.",
        "SVARTCORP.BO": "SWASTI VINAYAKA ART AND HERITA",
        "SVCRES.BO": "SVC Resources Ltd.",
        "SVCSUPE.BO": "SVC Superchem Limited",
        "SVGLOBAL.BO": "S V GLOBAL MILL LTD.",
        "SWADPOL.BO": "Swadeshi Polytex Ltd.",
        "SWARAJENG.BO": "Swaraj Engines Ltd.",
        "SWASTIVI.BO": "Swasti Vinayaka Synthetics Limited",
        "SWASURF.BO": "SWASTIK SURFACTANTS LTD.",
        "SWORDEDGE.BO": "SWORD-EDGE COMMERCIALS LIMITED",
        "SWSURFC.BO": "SW SURFACTNT",
        "SXETF.BO": "HDFC Mutual Fund",
        "SYMPHONY.BO": "Symphony Limited",
        "SYNCOM.BO": "Syncom Formulations India Ltd",
        "SYNCOMF.BO": "SYNCOM FORMULATIONS (INDIA) LT",
        "SYNERGY.BO": "SYNERGY COSMETICS (EXIM) LTD.",
        "SYNGENE.BO": "Syngene International Limited",
        "SYSCHEM.BO": "Syschem India Ltd.",
        "SYSTMTXC.BO": "Systematix Corporate Services Limited",
        "TAAZAINT.BO": "Taaza International Ltd",
        "TAKE.BO": "Take Solutions Ltd.",
        "TAKSHEEL.BO": "TAKSHEEL SOLUTIONS LTD.",
        "TALWALKARS.BO": "TALWALKARS BETTER VALUE FITNES",
        "TAMBOLI.BO": "Tamboli Capital Limited",
        "TAMJAIM.BO": "Tamilnadu Jai Bharath Mills Ltd.",
        "TAMO.BO": "TAMO.BO",
        "TAMRMIL.BO": "TAMARAI MILLS LTD.",
        "TANLA.BO": "Tanla Solutions Limited",
        "TARAJEWELS.BO": "TARA JEWELS LTD.",
        "TARAPUR.BO": "TARAPUR TRANSFORMERS LTD",
        "TARINI.BO": "TARINI INTERNATIONAL LTD",
        "TARMAT.BO": "TARMAT LTD.",
        "TASHIND.BO": "Tashi India Limited",
        "TASTYBIT.BO": "Tasty Bite Eatables Ltd.",
        "TATAELXSI.BO": "Tata Elxsi Limited",
        "TATAGLOBAL4.BO": "TATAGLOBAL4.BO",
        "TATAYODOGA.BO": "TAYO ROLLS LTD.",
        "TATIAGLOB.BO": "Tatia Global Venture Ltd.",
        "TAVERNIER.BO": "TAVERNIER RESOURCES LIMI",
        "TBZ.BO": "TRIBHOVANDAS BHIMJI ZAVERI LTD",
        "TCMLMTD.BO": "TCM Limited",
        "TCS6.BO": "TCS6.BO",
        "TEEM.BO": "TEEM LABORATORIES LTD.",
        "TEJINFOWAY.BO": "TEJ INFOWAYS LIMITED",
        "TELECANOR.BO": "TeleCanor Global Ltd",
        "TELEDATAGL.BO": "TELEDATA INFORMATICS LTD.",
        "TELEMARINE.BO": "TELEDATA MARINE SOLUTIONS LTD.",
        "TERRAFORM.BO": "TERRAFORM MAGNUM LTD.",
        "TERRAREAL.BO": "TERRAFORM REALSTATE LIMITED",
        "TERRUZZI.BO": "TERRUZZI",
        "TERRYFB.BO": "TERRYFAB (INDIA) LTD.",
        "TERRYGOL.BO": "TERRYGOLD (INDIA) LTD.",
        "TEXMOPIPES.BO": "Texmo Pipes and Products Limited",
        "TFLL.BO": "Tirupati Fin-Lease Ltd.",
        "THACKER.BO": "THACKER & CO.LTD.",
        "THAKRAL.BO": "Thakral Services India Ltd.",
        "THAPARC.BO": "THAPAR CONCAST LTD.",
        "THEMISMED.BO": "THEMIS MEDICARE LTD.",
        "THERMAX.BO": "Thermax Ltd.",
        "THERMAX6.BO": "THERMAX6.BO",
        "THOMASCOOK.BO": "Thomas Cook (India) Limited",
        "THOMASCOOK6.BO": "THOMASCOOK6.BO",
        "THOMASCOTT.BO": "THOMAS SCOTT (INDIA) LIMITED",
        "THPRISP-B.BO": "THAPAR ISPAT LTD.",
        "TIGLOB.BO": "T & I Global Limited",
        "TIJARIA.BO": "TIJARIA POLYPIPES LTD.",
        "TIL.BO": "TIL Limited",
        "TILAKFIN.BO": "TILAKFIN.BO",
        "TIMBOR.BO": "TIMBOR HOME LTD.",
        "TIMESGTY.BO": "TIMES GUARANTY LTD.",
        "TIMEX.BO": "Timex Group India Limited",
        "TIMEXPS.BO": "TIMEX NCRPS",
        "TIMKEN.BO": "Timken India Limited",
        "TINNAFN.BO": "TINNA FINEX LTD.",
        "TINPLATE.BO": "The Tinplate Company Of India Limited",
        "TIPSBBPH.BO": "TIPS INDUST",
        "TIRFOAM.BO": "Tirupati Foam Limited",
        "TIRSARJ.BO": "Tirupati Sarjan Limited",
        "TIRUFIN.BO": "Tirupati Fincorp Limited",
        "TIRUPATIINK.BO": "TIRUPATI INKS LTD.",
        "TITAN.BO": "Titan Company Limited",
        "TITAN6.BO": "TITAN6.BO",
        "TKNOMIN.BO": "TKNOMIN.BO",
        "TMTIND-B1.BO": "TMT (INDIA) LTD.",
        "TNPETRO.BO": "Tamilnadu Petroproducts Ltd.",
        "TOBUENT.BO": "Justride Enterprises Limited",
        "TOKYOPLAST.BO": "TOKYO PLAST INTERNATIONAL LTD.",
        "TOPCAPP.BO": "TOP CASSE PP",
        "TORNTPHARM6.BO": "TORNTPHARM6.BO",
        "TORRCABS.BO": "TORRCABS.BO",
        "TOWASOK.BO": "TOWA SOKKI LTD.",
        "TPINDIA.BO": "TPI INDIA LTD.",
        "TRABI.BO": "Transgene Biotek Ltd.",
        "TRADWIN.BO": "Trade Wings Limited",
        "TRAMEDI.BO": "Trans Medicare Limited",
        "TRANOCE.BO": "TRANSOCEANIC PROPERTIES LTD.",
        "TRANSASIA.BO": "Trans Asia Corporation Ltd",
        "TRANSCHEM.BO": "TRANSCHEM LTD.",
        "TRANSCOR.BO": "Transcorp International Limited",
        "TRANSPEK.BO": "Transpek Industry Limited",
        "TRANSRIN.BO": "TRANSTREAM INDIA.COM LTD.",
        "TRENT.BO": "Trent Ltd.",
        "TRF.BO": "TRF Limited",
        "TRIAFIN.BO": "TRIA FINE-CHEM LTD.",
        "TRIBHSG.BO": "Tribhuvan Housing Limited",
        "TRICOM.BO": "Tricom India Limited",
        "TRICOMFRU.BO": "TRICOM FRUIT PRODUCTS LIMITED",
        "TRIDENT.BO": "TRIDENT LTD.",
        "TRIL.BO": "Transformers & Rectifiers (India) Limited",
        "TRIMURTHI.BO": "Trimurthi Limited",
        "TRINITYLEA.BO": "TRINITY LEAGUE INDIA LTD.",
        "TRIPEXO.BO": "TRIPEXO.BO",
        "TRIPR.BO": "Triochem Products Limited",
        "TRITON.BO": "Triton Corp Limited",
        "TRITONV.BO": "Triton Valves Ltd",
        "TRITRADE.BO": "TRINITY TRADELINK LIMITED",
        "TRITURBINE.BO": "TRIVENI TURBINE LTD.",
        "TRIVENIENT.BO": "TRIVENI ENTERPRISES LTD",
        "TRUPTWI.BO": "TRUPTI TWISTERS LTD.",
        "TSPIRITUAL.BO": "T Spiritual World Ltd",
        "TTIENT.BO": "TTI ENTERPRISE LTD",
        "TTKHEBBPH.BO": "TTK HEALTH*",
        "TTKPRESTIG.BO": "TTK PRESTIGE LTD.",
        "TTL.BO": "TT Limited",
        "TTML.BO": "Tata Teleservices (Maharashtra) Limited",
        "TUBEINVEST6.BO": "TUBEINVEST6.BO",
        "TULASEEBIOE.BO": "TULASEE BIO-ETHANOL LTD.",
        "TULSI.BO": "Tulsi Extrusions Limited",
        "TULSYAN.BO": "Tulsyan NEC Ltd.",
        "TWIROST.BO": "TWIN ROSES TRADES & AGENCIES L",
        "TWL.BO": "TITAGARH WAGONS LTD.",
        "TWPL.BO": "TWPL.BO",
        "UBHOLDINGS.BO": "UNITED BREWERIES (HOLDINGS) LT",
        "UBHOLDINGS6.BO": "UBHOLDINGS6.BO",
        "UBL.BO": "UNITED BREWERIES LTD.",
        "UBL6.BO": "UBL6.BO",
        "UCILLEA.BO": "UCIL LEASING LTD.",
        "UFLEX.BO": "Uflex Limited",
        "UFLEX6.BO": "UFLEX6.BO",
        "ULTRACAB.BO": "Ultracab (India) Limited",
        "UMAMAHM.BO": "UMA MAHESWARI MILLS LTD.",
        "UMANGDAIR.BO": "Umang Dairies Ltd",
        "UMIYA.BO": "Umiya Tubes Limited",
        "UNICHEMLAB.BO": "Unichem Laboratories Limited",
        "UNICHEMLAB6.BO": "UNICHEM LABORATORIES LTD",
        "UNICORN.BO": "UNICORN.BO",
        "UNIIN.BO": "UNIWORTH INTERNATIONAL LTD.",
        "UNIMERQ.BO": "Unimers India Ltd.",
        "UNIMININ.BO": "Unimin India Limited",
        "UNIMOVR.BO": "Unimode Overseas Limited",
        "UNIONBE.BO": "UNION BEARINGS (INDIA) LTD.",
        "UNIPHOS.BO": "Uniphos Enterprises Ltd.",
        "UNIQUEO.BO": "Unique Organics Ltd.",
        "UNIRLEA.BO": "UNIROLL LEATHER INDIA LTD.",
        "UNISHIRE.BO": "UNISHIRE URBAN INFRA LTD",
        "UNITDSPR.BO": "United Spirits Limited",
        "UNITEDINT.BO": "UNITED INTERACTIVE LTD.",
        "UNIVARTS.BO": "Universal Arts Ltd.",
        "UNIVSTAR.BO": "Universal Starch Chem Allied Ltd.",
        "UNIWORTH.BO": "Uniworth Ltd.",
        "UNJHAFOR.BO": "Unjha Formulations Limited",
        "UPL.BO": "UPL LIMITED",
        "UPLBBPH.BO": "UPL*",
        "UPLIMEC.BO": "U.P.LIME-CHEM LTD.",
        "UPMINRL.BO": "U.P.MINERAL PRODUCTS LTD.",
        "URJAGLOBA.BO": "Urja Global Ltd",
        "USHAINDIA.BO": "USHA (INDIA) LTD.",
        "USHAIRN.BO": "USHAIRN.BO",
        "USHAISPAT.BO": "USHAISPAT.BO",
        "USHDI.BO": "Ushdev International Limited",
        "UTINIFTETF.BO": "UTI Mutual Fund",
        "UTISENSETF.BO": "UTI Mutual Fund",
        "UTLTD.BO": "UT Ltd.",
        "UVBOARDS.BO": "UV Boards Ltd.",
        "UVDRHOR.BO": "UNITED VAN DER HORST LTD.",
        "VADILENT.BO": "Vadilal Enterprises Ltd",
        "VAIBHAVGBL.BO": "VAIBHAV GLOBAL LTD",
        "VAISHNAVI.BO": "VAISHNAVI GOLD LIMITED",
        "VAJRABE.BO": "VAJRA BEARINGS LTD.",
        "VAKRANGEE.BO": "VAKRANGEE LIMITED",
        "VALCOMBBPH.BO": "VALIANTCOM*",
        "VALLABH.BO": "VALLABH POLY-PLAST INTERNATION",
        "VALLEY.BO": "Valley Magnesite Company Limit",
        "VALLYAB.BO": "VALLEY ABRASIVES LTD.",
        "VANDANA.BO": "VANDANA KNITWEAR LTD.",
        "VANICOM.BO": "Vani Commercials Limited",
        "VANTAGE.BO": "Vantage Corporate Services Ltd.",
        "VAPIPPR.BO": "Vapi Enterprise Limited",
        "VARDHCH.BO": "Vardhaman Laboratories Ltd.",
        "VARDMNPOLY.BO": "VARDHMAN POLYTEX LTD.",
        "VARUNME.BO": "VARUN MERCANTILE LTD.",
        "VARUNPP.BO": "VARUN SHIPNG",
        "VASCONEQ.BO": "VASCON ENGINEERS LTD",
        "VATCO.BO": "VATSA CORPORATIONS LTD.",
        "VATSAMUS.BO": "VATSA MUSIC LTD.",
        "VCCLLTD.BO": "VCCL Ltd.",
        "VCKCAP.BO": "VCK Capital Market Services Limited",
        "VCU.BO": "VCU DATA MANAGEMENT LTD",
        "VEDL.BO": "VEDANTA LIMITED",
        "VEERHEALTH.BO": "VEERHEALTH CARE LIMITED",
        "VEGETABLE.BO": "Vegetable Products Limited.",
        "VELJAN.BO": "Veljan Denison Limited",
        "VENKYS.BO": "Venky's (India) Limited",
        "VENLONENT.BO": "Venlon Enterprises Limited",
        "VENUSREM.BO": "VENUS REMEDIES LTD.",
        "VENUSUNI.BO": "Venus Universal Ltd",
        "VERITAS.BO": "Veritas (India) Ltd.",
        "VEROLAB.BO": "VERONICA LABORATORIES LTD.",
        "VESUVIUS.BO": "Vesuvius India Limited",
        "VGCL.BO": "Vibrant Global Capital Limited",
        "VIBROSO.BO": "VIBROS ORGANICS LTD.",
        "VICTENT.BO": "VICTORIA ENTERPRISES LTD.",
        "VICTMILL.BO": "The Victoria Mills Limited",
        "VIJSOLX.BO": "Vijay Solvex Ltd",
        "VIKASGRAN.BO": "Vikas Granaries Ltd",
        "VIKASWSP.BO": "Vikas WSP Limited",
        "VIKRAMTH.BO": "Vikram Thermo (India) Ltd",
        "VIMTALABS.BO": "VIMTA LABS LTD.",
        "VINATIORGA.BO": "VINATI ORGANICS LTD.",
        "VINAYAKPOL.BO": "VINAYAK POLYCON INTERNATIONAL",
        "VINCARDS.BO": "VINTAGE CARDS & CREATIONS LTD.",
        "VINDHYATEL.BO": "VINDHYA TELELINKS LTD.",
        "VINRKLB.BO": "Rekvina Laboratories Limited",
        "VINTRON.BO": "Vintron Informatics Ltd",
        "VINVANI.BO": "VINAYAK VANIJYA LTD.",
        "VINYOFL.BO": "Vinyoflex Ltd.",
        "VIPCORP.BO": "VIPCORP.BO",
        "VIPPYSP.BO": "Vippy Spinpro Ltd.",
        "VIPUL.BO": "Vipul Ltd",
        "VIRALSYN.BO": "VIRALSYN.BO",
        "VIRGOGLOB.BO": "Virgo Global Limited",
        "VIRINCHI.BO": "Virinchi Limited",
        "VIRNICHIQ.BO": "Virinchi Limited",
        "VIRPP.BO": "VIRINCHI PP",
        "VISESHINFO.BO": "VISESH INFOTECNICS LTD.",
        "VISHALBL.BO": "Vishal Bearings Limited",
        "VISHCHR.BO": "VISHAL CHAIRS LTD.",
        "VISHMEL.BO": "Vishal Malleables Ltd.",
        "VISIONCO.BO": "Vision Corporation Ltd.",
        "VISIONLTD.BO": "VISION ORGANICS LTD.",
        "VIVIDHA.BO": "Visagar Polytex Ltd.",
        "VIVIMEDLAB.BO": "VIVIMED LABS LTD.",
        "VJTFEDU.BO": "VJTF EDUSERVICES LTD.",
        "VJYKMCT.BO": "VIJAYKUMAR MILLS LTD.",
        "VKAL.BO": "Vantage Knowledge Academy Limi",
        "VKSPP.BO": "V K SOFT PP",
        "VLL.BO": "Virat Leasing Limited",
        "VMV.BO": "VMV Holidays Limited",
        "VOLPLAST.BO": "VOLPLAST LTD.",
        "VOLTAMP.BO": "Voltamp Transformers Limited",
        "VOLTAS.BO": "Voltas Ltd.",
        "VOLTAS6.BO": "VOLTAS6.BO",
        "VRL.BO": "VASUNDHARA RASAYANS LTD",
        "VRWODAR.BO": "VR Woodart Ltd.",
        "VSDCONF.BO": "VSD CONFIN LTD.",
        "VTMLTD.BO": "VTM LTD.",
        "WABCOINDIA.BO": "WABCO INDIA LTD.",
        "WAGEND.BO": "WAGEND INFRA VENTURE LIMITED",
        "WALCHPF.BO": "Walchand Peoplefirst Limited",
        "WANBURY.BO": "Wanbury Ltd.",
        "WEBELSE.BO": "WEBEL SEN CAPACITORS LTD.",
        "WEIZFIN.BO": "WEIZMANN FINCORP LTD.",
        "WEIZMANIND.BO": "WEIZMANN LTD.",
        "WELCORP.BO": "WELSPUN CORP LIMITED",
        "WELENT.BO": "WELSPUN ENTERPRISES LIMTED",
        "WELINV.BO": "WELSPUN INVESTMENTS AND COMMER",
        "WELLESLEY.BO": "WELLESLEY CORPORATION LTD.",
        "WELLNESS.BO": "WELLNESS NONI LTD.",
        "WELLWININD.BO": "WELLWIN INDUSTRY LTD.",
        "WELSPSY.BO": "AYM Syntex Limited",
        "WELSPUNIND.BO": "Welspun India Ltd.",
        "WELTI.BO": "Welterman International Limited",
        "WENDT.BO": "Wendt (India) Limited",
        "WEPSOLN.BO": "WEP SOLUTIONS LTD.",
        "WESTE.BO": "Western India Shipyard Limited",
        "WESTLEIRES.BO": "WEST LEISURE RESORTS LTD",
        "WHBRADY.BO": "WH Brady & Company Limited",
        "WHEELS.BO": "Wheels India Limited",
        "WHIRLPOOL.BO": "Whirlpool of India Limited",
        "WHITELIO.BO": "Bombay Talkies Ltd",
        "WHITHAL.BO": "WHITE HALL COMMERCIAL CO.LTD.",
        "WILFI.BO": "WILWAYFORT INDIA LTD.",
        "WILLAMAGOR.BO": "WILLIAMSON MAGOR & COMPANY LTD",
        "WILLARD.BO": "WILLARD INDIA LTD.",
        "WIMPLAST.BO": "WIM PLAST LTD.",
        "WINROC.BO": "WINRO COMMERCIAL (INDIA) LTD.",
        "WINSOMBR.BO": "Winsome Breweries Limited",
        "WINTAC.BO": "Wintac Ltd.",
        "WINYCOMM.BO": "WINY COMMERCIAL AND FISCAL SER",
        "WIPRO.BO": "Wipro Ltd.",
        "WIPRO6.BO": "WIPRO6.BO",
        "WISEC.BO": "Wisec Global Limited",
        "WMINIMT.BO": "WESTERN MINISTIL LTD.",
        "WOCKPHARMA.BO": "WOCKHARDT LTD.",
        "WOMENSNEXT.BO": "WOMENS NEXT LOUNGERIES LTD",
        "WONDERLA.BO": "WONDERLA HOLIDAYS LTD",
        "WOODSVILA.BO": "WOODSVILLA LTD.",
        "WOOLWAY.BO": "WOOLWAYS (INDIA) LTD.",
        "WPIL.BO": "WPIL Limited",
        "XCHANGING.BO": "XCHANGING SOLUTIONS LTD.",
        "XPROINDIA.BO": "XPRO INDIA LTD.",
        "YANTRA.BO": "YANTRA NATURAL RESOURCES LTD.",
        "YASHMGM.BO": "Yash Management and Satellite Ltd.",
        "YASHRAJC.BO": "Yashraj Containeurs Ltd",
        "YNPYMN.BO": "YENEPOYA MINERALS & GRANITES L",
        "YOGIPLY.BO": "YOGI POLYESTERS LTD.",
        "YOGYA.BO": "Yogya Enterprises Limited",
        "YUKEN.BO": "Yuken India Limited",
        "YULEFIN.BO": "YULE FINANCING & LEASING CO.LT",
        "YUVINTL.BO": "YUVRAJ INTERNATIONAL LTD.",
        "YUVRAAJHPL.BO": "YUVRAAJ HYGIENE PRODUCTS LTD.",
        "ZAMBISLK.BO": "AMBIKA SILK MILLS LTD.",
        "ZANUKCOM.BO": "Anukaran Commercial Enterprises Ltd.",
        "ZARCOLEA.BO": "ARCO LEASING LTD.",
        "ZBALGHOL.BO": "BALGOPAL HOLDING & TRADERS LTD",
        "ZBIHAAIR.BO": "BIHAR AIR PRODUCTS LTD.",
        "ZBINTXPP.BO": "Binayak Tex Processors Limited",
        "ZDHJERK.BO": "Dhanvantri Jeevan Rekha Ltd",
        "ZEEENTBBPH.BO": "ZEE ENT*",
        "ZEELEARN.BO": "ZEE LEARN LTD.",
        "ZENCAP.BO": "ZENITH CAPITALS LTD.",
        "ZENIFIB.BO": "Zenith Fibres Ltd.",
        "ZENITHBIR.BO": "ZENITH BIRLA (INDIA) LTD.",
        "ZENITHCOMP.BO": "ZENITH COMPUTERS LTD.",
        "ZENITHSTL.BO": "ZENITHSTL.BO",
        "ZFSTEERING.BO": "Z.F.STEERING GEAR (INDIA) LTD.",
        "ZGAEKWAR.BO": "GAEKWAR MILLS LTD.",
        "ZGOVPOOX.BO": "GOVIND POY OXYGEN LTD.",
        "ZHINDBRE.BO": "ZHINDBRE.BO",
        "ZHINDHSG.BO": "HINDUSTAN HOUSING CO.LTD.",
        "ZHINUDYP.BO": "HINDUSTHAN UDYOG LTD.",
        "ZINDUCIN.BO": "INDUCON INDIA LTD.",
        "ZKHANDEN.BO": "Khandelwal Extractions Ltd.",
        "ZKHATAUE.BO": "KHATAU EXIM LTD.",
        "ZNIVEMER.BO": "Nivedita Mercantile & Financing Ltd.",
        "ZODJRDMKJ.BO": "ZODIAC-JRD-MKJ LTD.",
        "ZPARAPLY.BO": "PARASRAMPURIA POLYAMIDES LTD.",
        "ZPESTICI.BO": "PESTICIDES & BREWERIES LTD.",
        "ZPPOLYSA.BO": "Planter's Polysacks Limited",
        "ZSANMCOM.BO": "SANMITRA COMMERCIAL LTD.",
        "ZSARACOM.BO": "SARASWATI COMMERCIAL (INDIA) L",
        "ZSARVAMA.BO": "SARVAMANGAL MERCANTILE CO.LTD.",
        "ZSATYASL.BO": "SATYAM SILK MILLS LTD.",
        "ZSOMAIYO.BO": "SOMAIYA ORGANICS (INDIA) LTD.",
        "ZSPEEDCO.BO": "SPEEDAGE COMMERCIALS LTD.",
        "ZSWASTSA.BO": "SWASTIK SAFE DEPOSIT & INVESTM",
        "ZUARIGLOB.BO": "ZUARI GLOBAL LTD.",
        "ZVVNMFG.BO": "VVN MFG.& INVESTA LTD.",
        "ZYDEN.BO": "Zyden Gentec Ltd.",
        "ZYDUSWELL.BO": "Zydus Wellness Limited",
        "ZYDUSWELL6.BO": "ZYDUSWELL6.BO"
    },

    "Miscellaneous - NSE Listed": {
        "3RDROCK.NS": "3RD ROCK MULTIMEDI INR10",
        "549-MF.NS": "SUNDARAM ASSET MAN TOP 100 III(",
        "A2ZINFRA.NS": "A2Z INFRA ENGINEER INR10",
        "ABHISHEK.NS": "Abhishek Corporation Ltd",
        "ABIRLANUVO.NS": "ADITYA BIRLA NUVO LIMITED",
        "ACCELYA.NS": "ACCELYA KALE SOLUT INR10",
        "ADANITRANS-BE.NS": "Adani Transmission Ltd",
        "ADANITRANS.NS": "ADANI TRANSMISS.IN INR1",
        "ADI.NS": "ADI FINECHEM LTD INR10",
        "ADI.NS": "ADI FINECHEM LTD INR10",
        "ADLABS.NS": "ADLABS ENTERTAINME INR10",
        "ADVANTA.NS": "Advanta Limited",
        "AFL.NS": "ACCEL FRONTLINE LIMITED",
        "AFTEK-BE.NS": "AFTEK-BE.NS",
        "AFTEK-BZ.NS": "AFTEK LIMITED",
        "AFTEK.NS": "Aftek Limited",
        "AICHAMP.NS": "AI CHAMPDANY INDUS INR5",
        "AIFL.NS": "ASHAPURA INTIMATES INR10",
        "AKZOINDIA.NS": "AKZO NOBEL INDIA LIMITED",
        "ALANKIT.NS": "ALANKIT LIMITED INR1",
        "ALKEM.NS": "ALKEM LAB LTD INR2",
        "ALMONDZ.NS": "ALMONDZ GLOBAL SEC INR6",
        "ALPA-BE.NS": "ALPA LABORATORIES INR10",
        "ALPA.NS": "ALPA LABORATORIES INR10",
        "ALPHAGEO.NS": "ALPHAGEO (INDIA) LIMITED",
        "ALPINEHOU-BE.NS": "ALPINEHOU-BE.NS",
        "ALSTOMT&D.NS": "GE T&D India Limited",
        "AMARAJABAT.NS": "AMARA RAJA BATTERI INR1",
        "AMRUTANJAN-BE.NS": "AMRUTANJAN HEALTH INR2",
        "AMRUTANJAN.NS": "AMRUTANJAN HEALTH CARE LIMITED",
        "AMTEKINDIA-BE.NS": "AMTEK INDIA LIMITED",
        "AMTL.NS": "ADVANCE METERING T INR5",
        "ANSALAPI.NS": "ANSAL PROPERTIES & INFRASTRUCTU",
        "ANTGRAPHIC-BE.NS": "ANTARCTICA LIMITED",
        "ANTGRAPHIC.NS": "ANTARCTICA LIMITED INR1",
        "APLAB-BE.NS": "APLAB-BE.NS",
        "APOLSINHOT.NS": "APOLLO SINDOORI HO INR10",
        "ARCHIES.NS": "ARCHIES LIMITED",
        "ARIHANT.NS": "ARIHANT FOUNDATION INR10(DEMAT)",
        "AROGRANITE.NS": "ARO GRANITE INDUS INR10",
        "ARVINDREM-BZ.NS": "ARVIND REMEDIES LIMITED",
        "ARVINDREM.NS": "ARVIND REMEDIES LIMITED",
        "ARVINDREM.NS": "Arvind Remedies Limited",
        "ARVINFRA-BE.NS": "ARVIND INFRASTRUCT INR10",
        "ARVINFRA.NS": "ARVIND INFRASTRUCT INR10",
        "ASAHISONG-BE.NS": "ASAHI SONGWON COLO INR10",
        "ASHAPURMIN.NS": "ASHAPURA MINE CHEM INR2",
        "ASHIMASYN.NS": "ASHIMA INR10",
        "ASIL-BE.NS": "ASIL-BE.NS",
        "ASTEC.NS": "ASTEC LIFESCIENCES LIMITED",
        "ATNINTER-BE.NS": "ATNINTER-BE.NS",
        "ATNINTER.NS": "ATN INTERNATIONAL INR4.00",
        "AURIONPRO.NS": "AURIONPRO SOLUTIONS LIMITED",
        "AUSOMENT-BE.NS": "AUSOM ENTERPRISE INR10",
        "AVANTIFEED.NS": "AVANTI FEEDS INR2",
        "AVANTIFEED.NS": "AVANTI FEEDS INR2",
        "AVTNPL.NS": "AVT NATURAL PRODUCTS LIMITED",
        "AXISCADES.NS": "AXISCADES ENGINEER INR10",
        "AXISGOLD.NS": "Axis Gold ETF",
        "BAJAJFINS.NS": "BAJAJ FINSERV LIMITED",
        "BALRAMCHIN.NS": "BALRAMPUR CHINI MI INR1",
        "BANARBEADS.NS": "BANARAS BEADS LTD INR10",
        "BANG-BE.NS": "BANG OVERSEAS LTD INR10",
        "BANKBARODA-IL.NS": "BK OF BARODA INR2",
        "BARTRONICS.NS": "BARTRONICS INDIA L INR10",
        "BASML.NS": "BANNARI AMMAN SPIN INR10",
        "BBL.NS": "BHARAT BIJLEE LIMITED",
        "BDR.NS": "BDR BUILDCON LTD INR10",
        "BDR-IT.NS": "BDR Buildcon Limited",
        "BEARDSELL-BE.NS": "BEARDSELL LTD INR10",
        "BEARDSELL-BL.NS": "BEARDSELL LTD INR10",
        "BEARDSELL-BT.NS": "BEARDSELL LTD INR10",
        "BEARDSELL.NS": "BEARDSELL LTD INR2",
        "BEARDSELL-IL.NS": "BEARDSELL LTD INR10",
        "BEARDSELL-RL.NS": "BEARDSELL LTD INR10",
        "BEML.NS": "BEML LIMITED",
        "BGLOBAL-BE.NS": "BHARATIYA GLOBAL I INR10",
        "BHAGERIA.NS": "BHAGERIA INDUSTRIE INR5",
        "BHAGYNAGAR.NS": "BHAGYANAGAR INDIA INR2",
        "BHARTISHIP-BZ.NS": "BHARATI SHIPYARD LTD.",
        "BHARTISHIP.NS": "BHARATI SHIPYARD LTD.",
        "BIL.NS": "BHARTIYA INTERNATIONAL LIMITED",
        "BINDALAGRO-BE.NS": "OSWAL CHEM & FERT-DEP SET",
        "BIOCON.NS": "BIOCON LIMITED",
        "BIOCON.NS": "Biocon Limited",
        "BIRLACOT-BE.NS": "BIRLA COTSYN (INDI INR1",
        "BIRLAERIC-BE.NS": "BIRLA ERICSON LTD.",
        "BIRLAERIC.NS": "Birla Cable Limited",
        "BIRLAMONEY.NS": "ADITYA BIRLA MONEY INR1",
        "BLBLIMITED.NS": "BLB INR1",
        "BLUEBLENDS-BE.NS": "BLUE BLENDS (I) LTD",
        "BLUEBLENDS.NS": "BLUE BLENDS (INDIA INR10",
        "BLUEBLENDS.NS": "BLUE BLENDS (INDIA INR10",
        "BLUECHIP-BE.NS": "BLUE CHIP INDIA LTD.",
        "BNPCPGII-MF.NS": "BNP PARIBAS MF CAPITAL PRT ORIE",
        "BODHTREE-BE.NS": "BODHTREE-BE.NS",
        "BOSCHLTD.NS": "BOSCH LIMITED",
        "BPL.NS": "BPL LIMITED",
        "BROADCAST.NS": "BROADCAST INITIATI INR10",
        "BROADCAST.NS": "Broadcast Initiatives Limited",
        "BSL.NS": "BSL LIMITED",
        "BSLCAP19RG-MF.NS": "BIRLA SUN LIFE ASS CAPITAL PRT",
        "BSLCAP21RG-MF.NS": "BIRLA SUN LIFE MUT CAPITAL PR O",
        "BSLELFS5RG-MF.NS": "BIRLA SUN LIFE MUT EMERGING LEA",
        "BSLFEFS2RG-MF.NS": "BIRLA SUN LIFE MUT FOCUSED EQ 2",
        "BSLFTPLLRG-MF.NS": "BIRLA SUN LIFE ASS FIXED TERM P",
        "BSLFTPLVDG-MF.NS": "BIRLA SUN LIFE MUT FTP LV 1099D",
        "BSLGOLDETF.NS": "Birla Sun Life Gold ETF",
        "BSLNIFTY.NS": "BIRLA SUN LIFE ASS NIFTY GROWTH",
        "BSLNIFTY.NS": "Birla Sun Life Nifty ETF",
        "BSLRGES1RD-MF.NS": "BIRLA SUN LIFE ASS SERIES 1-REG",
        "BSLRGES1RG-MF.NS": "BIRLA SUN LIFE ASS SERIES 1-REG",
        "BVCL.NS": "BARAK VALLEY CEMEN INR10",
        "CAIRN.NS": "CAIRN INDIA LIMITED",
        "CAMLINFINE.NS": "CAMLIN FINE SCIENC INR1",
        "CAMLINFINE.NS": "CAMLIN FINE SCIENC INR1",
        "CANFINHOME.NS": "CANFIN HOMES INR10",
        "CAPLIPOINT.NS": "CAPLIN POINT LABOR INR2",
        "CAPLIPOINT.NS": "CAPLIN POINT LABOR INR2",
        "CARBORUNIV.NS": "CARBORUNDUM UNIVERSAL LIMITED",
        "CASTROLIND.NS": "CASTROL INDIA INR5",
        "CCHHL.NS": "COUNTRY CLUB HOSPI INR2",
        "CEBBCO.NS": "COMMERCIAL ENGINEERS & BODY BUI",
        "CELESTIAL.NS": "CELESTIAL BIOLABS LIMITED",
        "CENTEXT.NS": "CENTURY EXTRUSIONS LIMITED",
        "CERA.NS": "CERA SANITARYWARE LIMITED",
        "CEREBRAINT.NS": "CEREBRA INTEGRATED INR10",
        "CGCL.NS": "CAPRI GLOBAL CAPIT INR2",
        "CHEMFALKAL.NS": "CHEMFAB ALKALIS LIMITED",
        "CHOLAFIN.NS": "CHOLAMANDALAM INVESTMENT AND FI",
        "CHROMATIC.NS": "CHROMATIC INDIA LIMITED",
        "CIMMCO.NS": "Cimmco Limited",
        "CIPLA.NS": "CIPLA LIMITED",
        "CMC.NS": "CMC Limited",
        "CNOVAPETRO-BE.NS": "CIL NOVA PETROCHEM INR10",
        "CNOVAPETRO.NS": "CIL NOVA PETROCHEM INR10",
        "CONSOFINVT.NS": "CONSOLIDATED FINVE INR10",
        "CORDSCABLE.NS": "CORDS CABLE INDUST INR10",
        "COROMANDEL.NS": "COROMANDEL INTERNATIONAL LIMITE",
        "CPSEETF.NS": "RELIANCE NIPPON LI CPSE ETF*",
        "CPSEETF.NS": "Goldman Sachs CPSE ETF",
        "CREATIVEYE.NS": "CREATIVE EYE LTD INR10",
        "CREST.NS": "CREST VENTURES INR10",
        "CRESTANI-BZ.NS": "CREST COMM NPP251099DEPO",
        "CRMFGETF.NS": "CANARA ROBECO MF GOLD ETF",
        "CRMFGETF.NS": "Canara Robeco Gold ETF",
        "CUBEXTUB-BE.NS": "CUBEXTUBINGS-ROLLSETT",
        "CUBEXTUB.NS": "CUBEX TUBINGS INR10",
        "CUMMINSIND.NS": "CUMMINS INDIA INR2",
        "CYIENT.NS": "CYIENT LIMITED INR5",
        "DATAMATICS.NS": "DATAMATICS GLOBAL INR5",
        "DBCORP-IL.NS": "D B CORP LTD INR10",
        "DCMSHRIRAM.NS": "DCM SHRIRARM LTD INR2",
        "DEEPAKNTR.NS": "DEEPAK NITRITE INR2",
        "DELTACORP.NS": "DELTA CORP LIMITED",
        "DELTAMAGNT.NS": "DELTA MAGNETS LTD INR10",
        "DENORA.NS": "DE NORA INDIA INR10",
        "DICIND.NS": "DIC INDIA LIMITED",
        "DIGJAM.NS": "Digjam Limited",
        "DPL.NS": "DHUNSERI PETROCHEM INR10(DEMAT",
        "DPSCLTD.NS": "DPSC LIMITED",
        "DRDATSONS.NS": "DR.DATSONS LABS LT INR10",
        "DRDATSONS.NS": "Dr.Datsons Labs Limited",
        "DREDGECORP.NS": "DREDGING CORPORATION OF INDIA L",
        "DRREDDY.NS": "DR. REDDY'S LABORATORIES LIMITE",
        "DSKULKARNI.NS": "D.S. KULKARNI DEVE INR10",
        "DSSL.NS": "DYNACONS SYS SOLUT INR10",
        "DWSFMP66RG-MF.NS": "DEUTSCHE ASSET MGM DWS FMP SR 6",
        "DWSHYD13GP-MF.NS": "DEUTSCHE ASSET MGM DWS HYBRID F",
        "DWSMIDRD-MF.NS": "DEUTSCHE MUTUAL FU MID CAP 1 RE",
        "EASTSILK.NS": "EASTERN SILK IND INR2",
        "EASUNREYRL.NS": "EASUN REYROLLE LTD INR2",
        "ECLERX.NS": "ECLERX SERVICES LIMITED",
        "EIDPARRY.NS": "EID PARRY INDIA LIMITED",
        "EIMCOELECO-BE.NS": "EIMCO ELECON(I)LTD",
        "EIMCOELECO.NS": "EIMCO ELECON INDIA INR10 (100%",
        "EKC.NS": "EVEREST KANTO CYLINDER LIMITED",
        "ELDERPHARM-BE.NS": "ELDER PHARM INR10(DEMAT)",
        "ELDERPHARM-BZ.NS": "ELDER PHARM INR10(DEMAT)",
        "ELECTHERM.NS": "ELECTROTHERM (INDI INR10",
        "ELFORGE-BE.NS": "ELFORGE-BE.NS",
        "EMAMIINFRA.NS": "EMAMI INFRASTRUCTU INR2",
        "EMCO.NS": "EMCO LIMITED",
        "EMKAY.NS": "EMKAY GLOBAL FIN INR10",
        "EMKAYTOOLS-SM.NS": "EMKAY TAPS AND CUT INR10",
        "ENGINERSIN.NS": "ENGINEERS INDIA LIMITED",
        "ENTEGRA-BE.NS": "ENTEGRA INFRASTRUC INR10",
        "ENTEGRA.NS": "ENTEGRA INFRASTRUC INR10",
        "ENTEGRA.NS": "Entegra Limited",
        "ERAINFRA-BE.NS": "ERAINFRA-BE.NS",
        "ERAINFRA-BZ.NS": "ERA INFRA ENGINEER INR2(DEMAT)",
        "ESSELPACK.NS": "Essel Propack Limited",
        "EUROCERA-BE.NS": "EUROCERA-BE.NS",
        "EUROMULTI-BE.NS": "EURO MULTIVISION L INR10",
        "EUROMULTI.NS": "EURO MULTIVISION L INR10",
        "FAGBEARING.NS": "FAG BEARINGS INDIA LIMITED",
        "FAGBEARING.NS": "Schaeffler India Limited",
        "FARMAXIND-BE.NS": "FARMAX INDIA LTD INR1",
        "FDC.NS": "FDC LIMITED",
        "FIRSTLEASE-BZ.NS": "FIRST LEASING CO OF INDIA",
        "FLFL.NS": "FUTURE LIFESTYLE F INR2",
        "FMNL.NS": "FUTURE MKT NETWORK INR10",
        "FOURTHDIM-SM.NS": "FOURTH DIMENSION S INR10",
        "FRL.NS": "FUTURE ENTERPRISES INR2",
        "FRL.NS": "Future Enterprises Limited",
        "FRLDVR.NS": "FUTURE ENTERPRISES INR2 'B' (BO",
        "FRLDVR.NS": "FUTURE ENTERPRISES INR2 'B' (BO",
        "GAIL.NS": "GAIL (INDIA) LIMITED",
        "GALLISPAT.NS": "GALLANTT ISPAT LIMITED",
        "GAMMNINFRA.NS": "GAMMON INFRASTRUCT INR2",
        "GANECOS.NS": "GANESHA ECOSPHERE INR10",
        "GANESHHOUC.NS": "GANESH HOUSING CP INR10(DEMAT)",
        "GARDENSIL.NS": "Garden Silks Mills Ltd.",
        "GARWALLROP.NS": "GARWARE WALL ROPES INR10",
        "GEMINI.NS": "GEMINI COMM LTD INR1",
        "GENUSPAPER-BE.NS": "Genus P&B Limited",
        "GEOJITBNPP.NS": "GEOJIT BNP PARIBAS INR1",
        "GEOMETRIC.NS": "GEOMETRIC LIMITED",
        "GEOMETRIC.NS": "Geometric Limited",
        "GHCL.NS": "GHCL LIMITED",
        "GILLANDERS.NS": "GILLANDERS ARBUTHN INR10",
        "GILLETTE.NS": "GILLETTE INDIA LIMITED",
        "GINNIFILA.NS": "GINNI FILAMENTS LIMITED",
        "GIRRESORTS.NS": "GIR NATUREVIEW RES INR10",
        "GIRRESORTS-IT.NS": "GIR Natureview Resort Ltd",
        "GKWLIMITED.NS": "GKW LIMITED INR10",
        "GLFL.NS": "GUJARAT LEASE INR10",
        "GLOBALVECT-BE.NS": "GLOBAL VECTRA HELI INR10",
        "GLOBALVECT.NS": "GLOBAL VECTRA HELI INR10",
        "GLODYNE-BE.NS": "GLODYNE-BE.NS",
        "GOACARBON.NS": "GOA CARBON LIMITED",
        "GOCLCORP.NS": "GOCL CORPORATION L INR2",
        "GOCLCORP.NS": "GOCL CORPORATION L INR2",
        "GOLDBEES.NS": "GOLDMAN SACHS GOLD GOLD EXCH TR",
        "GOLDBEES.NS": "Goldman Sachs Gold BeES ETF",
        "GOLDENTOBC.NS": "GOLDEN TOBACCO LTD INR10 (DEMAT",
        "GOLDIAM.NS": "GOLDIAM INTERNATIONAL LIMITED",
        "GOLDSHARE.NS": "UTI Gold ETF",
        "GOODLUCK.NS": "GOODLUCK INDIA LTD INR2",
        "GRAVITA.NS": "GRAVITA INDIA LIMITED",
        "GREENLAM.NS": "GREENLAM INDUSTRIE INR5",
        "GREENLAM.NS": "GREENLAM INDUSTRIE INR5",
        "GRPLTD.NS": "GRP LTD INR10 (DEMAT)",
        "GSCLCEMENT.NS": "GUJARAT SIDHEE CEM INR10 (NEW)",
        "GSFC-IL.NS": "GUJARAT STATE FER INR2(POST SUB",
        "GTL.NS": "GTL LIMITED",
        "GUJNREDVR.NS": "GUJARAT NRE COKE LIMITED",
        "GUJNREDVR.NS": "Gujarat NRE Coke Ltd.",
        "GULFCORP.NS": "GULFCORP.NS",
        "H37027ARG4-MF.NS": "HDFC ASSET MANAGEM FMP 370D AUG",
        "H37131JDG2-MF.NS": "HDFC ASSET MANAGEM FMP 371D JUN",
        "HATHWAY-IL.NS": "HATHWAY CABLE & DA INR2",
        "HAVELLS.NS": "HAVELLS INDIA LIMITED",
        "HBSTOCK.NS": "HB STOCKHOLDINGS INR10",
        "HCPO36MORG-MF.NS": "HDFC MUTUAL FUND SR I-36M OCT 2",
        "HCPO36MSRG-MF.NS": "HDFC MUTUAL FUND CAP PRO 36M RE",
        "HDFCMFGETF.NS": "HDFC Gold ETF",
        "HDFCNIFETF.NS": "HDFC MUTUAL FUND NIFTY ETF",
        "HDFCNIFETF.NS": "HDFC Nifty ETF",
        "HDFCSENETF.NS": "HDFC MUTUAL FUND SENSEX ETF",
        "HDFCSENETF.NS": "HDFC Sensex ETF",
        "HELIOSMATH.NS": "HELIOS AND MATHESON INFORMATION",
        "HERCULES.NS": "HERCULES HOISTS LIMITED",
        "HEXATRADEX.NS": "HEXA TRADEX LTD INR2",
        "HGS.NS": "HINDUJA GLOBAL SOLUTIONS LIMITE",
        "HIKAL.NS": "HIKAL LIMITED",
        "HINDSYNTEX.NS": "HIND SYNTEX INR10",
        "HINDUNILVR.NS": "HINDUSTAN UNILEVER INR1",
        "HITACHIHOM.NS": "HITACHI HOME AND LIFE SOLUTIONS",
        "HITACHIHOM.NS": "Johnson Controls - Hitachi Air Conditioning India Limited",
        "HNGSNGBEES.NS": "RELIANCE NIPPON LI RELIANCE ETF",
        "HNGSNGBEES.NS": "Goldman Sachs Hang Seng BeES ETF",
        "HOTELRUGBY.NS": "HOTEL RUGBY LTD INR10",
        "HRGESSRD1-MF.NS": "HDFC ASSET MANAGEM SR 1-FEB 201",
        "HRGESSRG1-MF.NS": "HDFC ASSET MANAGEM SR 1-FEB 201",
        "HRGESSRG2-MF.NS": "HDFC MUTUAL FUND HDFC-RAJ GANDH",
        "HSIL.NS": "HSIL LIMITED",
        "IBULHSGFIN.NS": "INDIABULLS HOUSING INR2",
        "IBVENTURES.NS": "INDIABULLS VENTURE INR2",
        "IBWSL.NS": "INDIABULLS WHOLESALE SERVICES L",
        "ICNX100.NS": "ICICI PRUDENTIAL A ICICI PRUDEN",
        "ICNX100.NS": "ICICI Prudential Nifty100 ETF",
        "ICSA.NS": "ICSA (INDIA) LIMITED",
        "IDBIGOLD.NS": "IDBI MUTUAL FUND IDBI GOLD ETF",
        "IDBIGOLD.NS": "IDBI Gold ETF",
        "IDEA.NS": "IDEA CELLULAR LIMITED",
        "IDFC-IL.NS": "IDFC LIMITED INR10",
        "IDR1ADP-MF.NS": "IDBI ASSET MGMT SR I PLAN A-DIV",
        "IDR1AGD-MF.NS": "IDBI ASSET MGMT SR I PLAN A-GRO",
        "IFCI.NS": "IFCI LIMITED",
        "IGOLD.NS": "ICICI PRUDENTIAL A GOLD EXCHANG",
        "IGOLD.NS": "ICICI Prudential GOLD ETF",
        "INDIGO.NS": "INTERGLOBE AVIATIO INR10",
        "INDORAMA.NS": "INDO RAMA SYNTHETICS (INDIA) LI",
        "INDSWFTLAB.NS": "IND-SWIFT LABORATORIES LIMITED",
        "INDSWFTLTD-BE.NS": "IND-SWIFT LIMITED",
        "INDSWFTLTD.NS": "IND SWIFT LTD INR2",
        "INDTERRAIN.NS": "INDIAN TERRAIN FAS INR2",
        "INDUSFILA-BE.NS": "INDUS FILA LIMITED",
        "INDUSFILA-BZ.NS": "INDUS FILA LIMITED",
        "INDUSFILA.NS": "Indus Fila Limited",
        "INFRABEES.NS": "RELIANCE NIPPON LI RELIANCE ETF",
        "INFRATEL.NS": "BHARTI INFRATEL LIMITED",
        "INIFTY.NS": "ICICI PRUDENTIAL A NIFTY",
        "INIFTY.NS": "ICICI Prudential Nifty ETF",
        "INNOIND-BZ.NS": "INNOVENTIVE IND LTD",
        "INOXLEISUR.NS": "INOX LEISURE LIMITED",
        "INOXWIND.NS": "INOX INDIA LIMITED INR10",
        "INSECTICI.NS": "Insecticides (India) Limited",
        "INSECTICID.NS": "INSECTICIDES (INDIA) LIMITED",
        "INTELLECT.NS": "INTELLECT DESIGN A INR5",
        "IPAPPM.NS": "INTERNATIONAL PAPE INR10",
        "IPCALAB.NS": "IPCA LABORATORIES LIMITED",
        "IPCALAB-IL.NS": "IPCA LABORATORIES INR2",
        "IPGETF.NS": "ICICI Prudential GOLD ETF",
        "IPRU-8484-MF.NS": "ICICIPRAMC - IPRU-8484",
        "IPRU2262-MF.NS": "ICICI PRUDENTIAL A EQUITY SAVIN",
        "IPRU2317-MF.NS": "ICICI PRUDENTIAL A 73 830D J RE",
        "IPRU2580-MF.NS": "ICICI PRUDENTIAL A CAP PRO ORIE",
        "ISENSEX.NS": "ICICI PRUDENTIAL A ICICI PRUDEN",
        "ISENSEX.NS": "ICICI PRUDENTIAL A ICICI PRUDEN",
        "ISFT-BE.NS": "ISFT-BE.NS",
        "ISMTLTD.NS": "ISMT LTD INR5",
        "ITC.NS": "ITC LIMITED",
        "IVC.NS": "IL&FS INVESTMENT MANAGERS LIMIT",
        "IVRCLINFRA.NS": "IVRCL LIMITED",
        "IZMO.NS": "IZMO LIMITED INR10",
        "JAICORPLTD.NS": "JAI CORP LIMITED",
        "JAINSTUDIO-BE.NS": "JAIN STUDIOS LTD",
        "JAINSTUDIO.NS": "JAIN STUDIOS INR10",
        "JAYNECOIND.NS": "JAYASWAL NECO IND INR10",
        "JENSONICOL.NS": "JENSON & NICHOLSON INR2",
        "JHS-BZ.NS": "JHS SVEND. LAB. LTD",
        "JHS.NS": "JHS SVEND. LAB. LTD",
        "JINDALSAW.NS": "JINDAL SAW LTD INR2(DEMAT)",
        "JINDCOT.NS": "JINDAL COTEX LIMITED",
        "JPOLYINVST.NS": "JINDAL POLY INV & INR10",
        "JSL-BE.NS": "JINDAL STAINLESS INR2",
        "JSWHL.NS": "JSW HOLDINGS LIMIT INR10",
        "JUMBO-BZ.NS": "JUMBO-BZ.NS",
        "JUNIORBEES.NS": "NIFTY JR BENCHMARK ETF",
        "JUNIORBEES.NS": "Goldman Sachs Junior BeES ETF",
        "JUSTDIAL.NS": "JUST DIAL LTD INR10",
        "JUSTDIAL.NS": "Just Dial Limited",
        "JYOTISTRUC.NS": "JYOTI STRUCTURES INR2",
        "KABRAEXTRU.NS": "KABRA EXTRUSIONTEC INR5.00",
        "KALINDEE.NS": "KALINDEE RAIL NIRMAN (ENGINEERS",
        "KALINDEE.NS": "Kalindee Rail Nirman (Engineers) Limited",
        "KALYANIFRG-BE.NS": "KALYANI FORGE INR10",
        "KALYANIFRG.NS": "KALYANI FORGE INR10",
        "KAYA-BE.NS": "Kaya Limited",
        "KAYA.NS": "KAYA LIMITED INR10",
        "KEC.NS": "KEC INTERNATIONAL INR2",
        "KERNEX-BE.NS": "KERNEX MICROSYSTEM INR10",
        "KESARENT.NS": "KESAR ENTERPRISES LIMITED",
        "KESARENT.NS": "Kesar Enterprises Limited",
        "KEYCORPSER-BE.NS": "KEYNOTECORPORATE",
        "KEYCORPSER.NS": "KEYNOTE CORPORATE SERVICES LIMI",
        "KHAITANLTD-BE.NS": "KHAITAN (INDIA) LTD. INR10",
        "KHAITANLTD.NS": "KHAITAN (INDIA)LTD INR10",
        "KHANDSE.NS": "KHANDWALA SEC LTD INR10",
        "KICL.NS": "KALYANI INVESTMENT COMPANY LIMI",
        "KIL.NS": "Kamdhenu Limited",
        "KIRLOSBROS.NS": "KIRLOSKAR BROTHERS INR2",
        "KOTAKBANK-IL.NS": "KOTAK MAHINDRA BAN INR5",
        "KOTAKGOLD.NS": "Kotak Gold ETF",
        "KOTAKNIFTY.NS": "KOTAK MAHINDRA ASS KOTAK NIFTY",
        "KOTAKNIFTY.NS": "Kotak Nifty ETF",
        "KOTAKNV20.NS": "KOTAK MAHINDRA ASS KOTAK NV 20",
        "KOTAKNV20.NS": "Kotak NV 20 ETF",
        "KOTHARIPET.NS": "KOTHARI PETROCHEM INR10",
        "KPRMILL.NS": "K.P.R. MILL LIMITED",
        "KRIDHANINF.NS": "KRIDHAN INFRA LIMI INR2",
        "KRIDHANINF.NS": "KRIDHAN INFRA LIMI INR2",
        "KRISHNAENG-BE.NS": "KRISHNAENGGWORKS",
        "KRISHNAENG-BZ.NS": "KRISHNAENGGWORKS",
        "KSCL.NS": "KAVERI SEED COMPANY LIMITED",
        "KSCL-IL.NS": "KAVERI SEED COMPAN INR2",
        "KSE-BE.NS": "KSE-BE.NS",
        "KSERASERA-BE.NS": "KSS LTD INR1",
        "KTIL.NS": "KESAR TERMINALS & INFRASTRUCTUR",
        "KTKNV20ETF.NS": "KOTAKMAMC - KTKNV20ETF",
        "KWALITY.NS": "KWALITY LIMITED",
        "LAKSHMIFIN-BE.NS": "LAKSHMIFIN-BE.NS",
        "LALPATHLAB.NS": "DR LAL PATHLABS LT INR10",
        "LAXMIMACH.NS": "LAKSHMI MACHINE WORKS LIMITED",
        "LFIC-BE.NS": "Lakshmi Fin Ind Corp Ltd",
        "LGBFORGE.NS": "LGB FORGE LIMITED",
        "LICNETFGSC.NS": "LIC MUTUAL FUND G-SEC LONG TERM",
        "LICNETFGSC.NS": "LIC MUTUAL FUND G-SEC LONG TERM",
        "LICNETFN50.NS": "LIC MUTUAL FUND ETF- NIFTY 50-",
        "LICNFENGP.NS": "LICNAMC - LICNFENGP",
        "LICNFENGP.NS": "LIC MF ETF Nifty 50",
        "LICNMFET.NS": "LICNAMC - LICNMFET",
        "LINDEINDIA.NS": "LINDE INDIA LTD INR10",
        "LIQUIDBEES.NS": "Goldman Sachs Liquid BeES ETF",
        "LOVABLE.NS": "LOVABLE LINGERIE LIMITED",
        "LPDC.NS": "LANDMARK PROP DEV INR1",
        "LT.NS": "LARSEN & TOUBRO LIMITED",
        "LTMFXTG-MF.NS": "L&T MUTUAL FUND FMP GRWT OPT 03",
        "LUPIN-IL.NS": "LUPIN LTD INR2",
        "LYCOS.NS": "LYCOS INTERNET LTD INR2",
        "LYKALABS.NS": "LYKA LABS LIMITED",
        "M100.NS": "MOST SHARES M100 ETF",
        "M100.NS": "Motilal Oswal MOSt Shares Midcap 100 ETF",
        "M50.NS": "MOTILAL OSWAL FINA GROWTH UNITS",
        "M50.NS": "Motilal Oswal MOSt Shares M50 ETF",
        "MAGMA.NS": "MAGMA FINCORP LIMITED",
        "MAGNUM.NS": "MAGNUM VENTURES LT INR10",
        "MAJESCO-BE.NS": "Majesco Limited",
        "MAJESCO.NS": "MAJESCO LIMITED INR5",
        "MAJESCO.NS": "MAJESCO LIMITED INR5",
        "MANAKCOAT.NS": "MANAKSIA COATED ME INR1",
        "MANAKCOAT.NS": "MANAKSIA COATED ME INR1",
        "MANAKINDST.NS": "MANAKSIA INDUSTRIE INR1",
        "MANAKINDST.NS": "MANAKSIA INDUSTRIE INR1",
        "MANALIPETC.NS": "MANALI PETROCHEMS INR5",
        "MANGTIMBER.NS": "MANGALAM TIMBER INR10",
        "MARALOVER.NS": "MARAL OVERSEAS LIMITED",
        "MARUTI-IL.NS": "MARUTI SUZUKI IND INR5",
        "MASTEK-BE.NS": "MASTEK - DEPO SETT",
        "MC6RD-MF.NS": "SUNDARAM ASSET MAN SELECT MICRO",
        "MCDOWELL-N.NS": "UNITED SPIRITS INR10",
        "MCDOWELL-N.NS": "UNITED SPIRITS INR10",
        "MCLEODRUSS.NS": "MCLEOD RUSSEL INDIA LIMITED",
        "MEGH.NS": "MEGHMANI ORGANICS LIMITED",
        "MELSTAR.NS": "MELSTAR INFORMATIO INR10",
        "MENONBE.NS": "MENON BEARINGS LTD INR1",
        "MERCATOR.NS": "MERCATOR LIMITED",
        "MERCK.NS": "MERCK LIMITED",
        "MHRIL.NS": "MAHINDRA HOLIDAYS & RESORTS IND",
        "MINDACORP.NS": "MINDA CORP LTD INR2",
        "MIRZAINT.NS": "MIRZA INTERNATIONAL LIMITED",
        "MITCON-SM.NS": "MITCON CONSU & ENG INR10",
        "MMFL.NS": "MM FORGINGS LIMITED",
        "MONSANTO.NS": "MONSANTO INDIA LIMITED",
        "MONTECARLO.NS": "MONTE CARLO FASHIO INR10",
        "MOSERBAER.NS": "MOSER-BAER (I) LIMITED",
        "MOTHERSUMI.NS": "MOTHERSON SUMI SYS INR1",
        "MOTILALOFS.NS": "MOTILAL OSWAL FINA INR1",
        "MPSLTD.NS": "MPS LTD INR10",
        "MRF.NS": "MRF LIMITED",
        "MTEDUCARE.NS": "MT EDUCARE LIMITED",
        "MUKANDLTD.NS": "MUKAND LIMITED",
        "MUKANDLTD-P1.NS": "MUKAND 0.01 % CUM RED PRF INR10",
        "MUKTAARTS.NS": "MUKTA ARTS LIMITED",
        "MUTHOOTCAP.NS": "MUTHOOT CAPITAL SE INR10",
        "MUTHOOTCAP.NS": "MUTHOOT CAPITAL SE INR10",
        "MVL.NS": "MVL LTD INR1",
        "N100.NS": "Motilal Oswal MOSt Shares NASDAQ 100 ETF",
        "NAGREEKCAP.NS": "NAGREEKA CAPITAL & INR5",
        "NAGREEKCAP.NS": "NAGREEKA CAPITAL & INR5",
        "NAHARINDUS.NS": "NAHAR IND ENTERPRI INR10",
        "NAKODA.NS": "NAKODA LTD INR5",
        "NATHBIOGEN-BE.NS": "Nath Bio-Genes (I) Ltd",
        "NATHBIOGEN.NS": "NATH BIO-GENES (IN INR10",
        "NAUKRI.NS": "INFO EDGE INR10",
        "NAVINFLUOR.NS": "NAVIN FLUORINE INT INR2",
        "NAVKARCORP.NS": "NAVKAR CORPORATION INR10",
        "NDL.NS": "NANDAN DENIM LTD INR10",
        "NECLIFE.NS": "NECTAR LIFESCIENCES LIMITED",
        "NELCAST.NS": "NELCAST LIMITED",
        "NELCO.NS": "NELCO LIMITED",
        "NEOCORP-BE.NS": "NEOCORP-BE.NS",
        "NEPCMICON-BE.NS": "NEPC INDIA LTD",
        "NESCO.NS": "NESCO LIMITED",
        "NESTLEIND.NS": "NESTLE INDIA LIMITED",
        "NEULANDLAB.NS": "NEULAND LABORATORIES LIMITED",
        "NEYVELILIG.NS": "Neyveli Lignite Corporation Limited",
        "NGCT.NS": "Spacenet Enterprises India Limited",
        "NH.NS": "NARAYANA HRUDAYALA INR10",
        "NICCO-BE.NS": "NICCO CORPN INR2",
        "NICCO.NS": "NICCO CORPN INR2",
        "NIFTYBEES.NS": "NIFTY BMARK EXCH. TRD FND",
        "NIFTYBEES.NS": "Goldman Sachs Nifty BeES ETF",
        "NIFTYEES.NS": "EDELWEISS MUTUAL F EDELWEISS ET",
        "NIFTYEES.NS": "Edelweiss ETF - Nifty 50",
        "NIITLTD.NS": "NIIT LIMITED",
        "NILAINFRA.NS": "NILA INFRASTRUCTUR INR1",
        "NILAINFRA.NS": "NILA INFRASTRUCTUR INR1",
        "NILKAMAL.NS": "NILKAMAL LIMITED",
        "NITCO.NS": "NITCO LIMITED",
        "NITESHEST.NS": "NITESH ESTATES LIMITED",
        "NITINFIRE.NS": "NITIN FIRE PROTECTION INDUSTRIE",
        "NITINSPIN.NS": "NITIN SPINNERS LIMITED",
        "NOCIL.NS": "NOCIL LIMITED",
        "NOIDATOLL.NS": "NOIDA TOLL BRIDGE COMPANY LIMIT",
        "NRBBEARING.NS": "NRB BEARING LIMITED",
        "NRC-BZ.NS": "NRC LIMITED",
        "OCCL.NS": "ORIENTAL CARB & CH INR10",
        "OMAXE.NS": "OMAXE LIMITED",
        "ONELIFECAP.NS": "ONELIFE CAPITAL ADVISORS LIMITE",
        "OPAL-SM.NS": "OPAL LUXURY TIME P INR10",
        "OPTOCIRCUI.NS": "OPTO CIRCUITS (INDIA) LIMITED",
        "ORICONENT.NS": "ORICON ENTERPRISES INR2",
        "ORICONENT.NS": "ORICON ENTERPRISES INR2",
        "ORIENTABRA.NS": "ORIENT ABRASIVES INR1 (POST SUB",
        "ORIENTALTL-BE.NS": "ORIENTAL TRIMEX LTD INR10",
        "ORIENTALTL.NS": "ORIENTAL TRIMEX INR10",
        "ORIENTBANK.NS": "ORIENTAL BK OF COM INR10",
        "ORIENTBELL.NS": "ORIENT BELL LIMITED",
        "ORIENTLTD.NS": "ORIENT PRESS LTD INR10",
        "ORIENTREF.NS": "ORIENT REFRACTORIES LIMITED",
        "ORTEL.NS": "ORTEL COMMUNICATIO INR10",
        "ORTINLABSS-BE.NS": "Ortin Laboratories Ltd",
        "ORTINLABSS.NS": "ORTIN LABORATORIES INR10",
        "ORTINLABSS.NS": "ORTIN LABORATORIES INR10",
        "PALRED.NS": "PALRED.NS",
        "PANAMAPET.NS": "PANAMA PETROCHEM LIMITED",
        "PANASONIC.NS": "Panasonic Appliances India Company Limited",
        "PANCHSHEE.NS": "PANCHSHEE.NS",
        "PANCHSHEEL.NS": "Panchsheel Organics Ltd",
        "PANORAMUNI.NS": "PANORAMIC UNIVERSL INR5",
        "PARACABLES.NS": "PARAMOUNT COMMUNIC INR2",
        "PARAL-BZ.NS": "PAREKH ALUM. LTD",
        "PARAPRINT-BE.NS": "PARAMOUNT PRINTPACK LTD",
        "PARASPETRO-BE.NS": "PARAS PETROFILS LTD.",
        "PARASPETRO.NS": "PARAS PETROFILS LT INR1",
        "PATSPINLTD.NS": "PATSPIN INDIA INR10",
        "PCJEWELLER.NS": "PC JEWELLER LIMITE INR10",
        "PDSMFL.NS": "PDS MULTINATIONAL INR10",
        "PDUMJEIND.NS": "PUDUMJEE INDUSTRIE INR2",
        "PENINLAND.NS": "PENINSULA LAND LIMITED",
        "PENPEBS-BE.NS": "Pennar Eng Bldg Sys Ltd",
        "PENPEBS-BL.NS": "PENNAR ENGINEERED INR10",
        "PENPEBS-BT.NS": "PENNAR ENGINEERED INR10",
        "PENPEBS.NS": "PENNAR ENGINEERED INR10",
        "PENPEBS-IL.NS": "PENNAR ENGINEERED INR10",
        "PENPEBS-IQ.NS": "PENNAR ENGINEERED INR10",
        "PENPEBS-RL.NS": "PENNAR ENGINEERED INR10",
        "PEPL.NS": "PEARL ENG POL INR10(POST RECON)",
        "PERFECT-SM.NS": "PERFECT INFRAENGIN INR10",
        "PETRONET.NS": "PETRONET LNG LIMITED",
        "PETRONET-IL.NS": "PETRONET LNG INR10",
        "PFOCUS.NS": "PRIME FOCUS LIMITED",
        "PFRL.NS": "ADITYA BIRLA FASH INR10",
        "PGEL.NS": "PG ELECTROPLAST LIMITED",
        "PHILIPCARB.NS": "PHILLIPS CARBON BLACK LIMITED",
        "PHOENIXLL.NS": "PHOENIX LAMPS LTD INR10(DEMAT)",
        "PHOENIXLTD.NS": "PHOENIX MILLS INR2",
        "PIDILITIND.NS": "PIDILITE INDUSTRIE INR1(POST SU",
        "PILANIINVS.NS": "PILANI INVESTMENT INR10.00",
        "PILIND.NS": "PILIND.NS",
        "PILIND.NS": "PIL Italica Lifestyle Limited",
        "PILITA.NS": "PIL ITALICA LIFEST INR1",
        "PIONDIST.NS": "PIONEER DISTILLERI INR10",
        "PIONEEREMB.NS": "PIONEER EMBROID LT INR10",
        "PIPAVAVDOC.NS": "RELIANCE DEFENCE AND ENGINEERIN",
        "PIRPHYTO.NS": "PIRAMAL PHYTOCARE INR10",
        "PKTEA.NS": "PERIA KARAMALAI TE INR10",
        "PNC.NS": "PRITISH NANDY COMM INR10",
        "PNEUMATIC.NS": "PNEUMATIC HOLDINGS INR10",
        "POLYMED.NS": "POLY MEDICURE LIMITED",
        "POLYPLEX.NS": "POLYPLEX CORPORATION LIMITED",
        "PRADIP.NS": "PRADIP OVERSEAS LT INR10",
        "PRAKASHCON.NS": "PRAKASH CONSTROWEL INR1",
        "PRECOT.NS": "PRECOT MERIDIAN LIMITED",
        "PREMIERPOL-BE.NS": "PREMIER POLYFILM L INR5",
        "PREMIERPOL.NS": "PREMIER POLYFILM L INR5",
        "PRESSMN.NS": "PRESSMAN ADVERTISI INR2",
        "PRICOL.NS": "PRICOL LIMITED",
        "PRICOL.NS": "Pricol Limited prior to merger with Pricol Pune Limited",
        "PRITHVI-BZ.NS": "PRITHVI INFO. SOLN. LTD.",
        "PROZONINTU.NS": "PROZONE INTU PROPE INR2",
        "PSL-BE.NS": "PSL LIMITED",
        "PSL.NS": "PSL LIMITED",
        "QGOLDHALF.NS": "Quantum Gold ETF",
        "QNIFTY.NS": "Quantum Index ETF",
        "QUINTEGRA.NS": "QUINTEGRA SOLUTIONS LTD.",
        "RADICO.NS": "RADICO KHAITAN LIMITED",
        "RADICO.NS": "Radico Khaitan Limited",
        "RAIREKMOH.NS": "RAI SAHEB REKHCHAN INR10",
        "RAJPALAYA.NS": "Rajapalayam Mills Ltd.",
        "RAJSREESUG.NS": "RAJSHREE SUG &CHEM INR10",
        "RAJTV.NS": "RAJ TEL NETWORK INR5",
        "RAMSARUP-BE.NS": "RAMSARUP INDUSTRIE INR10",
        "RANBAXY.NS": "Ranbaxy Laboratories Ltd.",
        "RANKLIN.NS": "Ranklin Solutions Ltd.",
        "RASOYPR.NS": "RASOYA PROTEINS LI INR1",
        "RBL.NS": "RANE BRAKE LINING LIMITED",
        "RD366D38RG-MF.NS": "SBI MUTUAL FUND DEBT 366D 38 RE",
        "RDAFTIIIDG-MF.NS": "RELIANCE MUTUAL FD DUAL ADVANTA",
        "RDAFTIIPAG-MF.NS": "RELIANCE CAPITAL A RELIANCE DA",
        "REDINGTON.NS": "REDINGTON (INDIA) LIMITED",
        "RELAXO.NS": "RELAXO FOOTWEARS LIMITED",
        "RELCNX100.NS": "RELIANCE MUTUAL FD RELIANCE ETF",
        "RELCNX100.NS": "R* Shares CNX 100 ETF",
        "RELCONS.NS": "RELIANCE MUTUAL FD RELIANCE ETF",
        "RELCONS.NS": "R*Shares Consumption ETF",
        "RELDIVOPP.NS": "RELIANCE MUTUAL FD RELIANCE ETF",
        "RELGOLD.NS": "RELIANCE CAPITAL A R SHARES GOL",
        "RELGOLD.NS": "R* Shares Gold ETF",
        "RELGRNIFTY.NS": "RELIGARE MUTUAL FD NIFFTY ETF",
        "RELGRNIFTY.NS": "Invesco India Nifty ETF",
        "RELIGAREGO.NS": "INVESCO MUTUAL FUND",
        "RELIGAREGO.NS": "Invesco India Gold ETF",
        "RELNIFTY.NS": "RELIANCE MUTUAL FD R NIFTY DIVI",
        "RELNIFTY.NS": "R* Shares Nifty ETF",
        "RELNV20.NS": "RELIANCE NIPPON LI RELIANCE ETF",
        "RELNV20.NS": "R*Shares NV20 ETF",
        "REPRO.NS": "REPRO INDIA LIMITED",
        "RFXXII29GR-MF.NS": "RELIANCE CAPITAL A FHF XXI SER",
        "RKDL.NS": "RAVI KUMAR DISTILLERIES LIMITED",
        "RMCL.NS": "RADHA MADHAV CORP INR10",
        "RMMIL.NS": "RESURGERE MINES & MINERALS LIMI",
        "RPGLIFE.NS": "RPG LIFE SCIENCES LIMITED",
        "RSDFSA27GR-MF.NS": "SBIAMC - RSDFSA27GR",
        "RTNINFRA.NS": "RATTANINDIA INFRAS INR2",
        "RUPA.NS": "RUPA & COMPANY LIMITED",
        "SABERORGA.NS": "SABERO ORGANICS GUJRAT",
        "SABTN.NS": "SRI ADHIKARI BROTHERS TELEVISIO",
        "SADBHIN.NS": "SADBHAV INFRA PROJ INR10",
        "SAKSOFT.NS": "SAKSOFT LIMITED",
        "SALONACOT.NS": "SALONA COTSPIN INR10",
        "SALORAINTL.NS": "SALORA INTL INR10",
        "SAMBHAAV-BE.NS": "SAMBHAAV-BE.NS",
        "SAMTEL-BE.NS": "SAMTEL COLOR LTD",
        "SAMTEL.NS": "SAMTEL COLOUR INR10",
        "SANCO-SM.NS": "SANCO IND LIMITED INR10",
        "SANGAMIND.NS": "SANGAM (INDIA) LIMITED",
        "SANGHIIND-BE.NS": "SANGHIINDUS ROLL SETT",
        "SANGHVIMOV.NS": "SANGHVI MOVERS INR2.00",
        "SANOFI.NS": "Sanofi India Limited",
        "SATHAISPAT.NS": "SATHAVAHANA ISPAT LIMITED",
        "SAYAJIHOT.NS": "SAYAJIHOT.NS",
        "SAYAJIHOTL-BE.NS": "SAYAJIHOTL-BE.NS",
        "SB&TINTL.NS": "SB & T INTL LTD INR10",
        "SC2RD-MF.NS": "SUNDARAM MUTUAL FU SEL SMALL CA",
        "SC3RG-MF.NS": "SUNDARAM ASSET MAN SELECT SMALL",
        "SDAFIIIGR-MF.NS": "SBI MUTUAL FUND SBI DUAL ADVANT",
        "SDBL.NS": "SOM DISTIL & BREW INR10",
        "SEAMECLTD.NS": "SEAMEC LIMITED",
        "SETFGOLD.NS": "SBI MUTUAL FUND SBI-ETF GOLD",
        "SETFGOLD.NS": "SBI MUTUAL FUND SBI-ETF GOLD",
        "SETFNIF50.NS": "SBI MUTUAL FUND SBI-ETF NIFTY 5",
        "SETFNIF50.NS": "SBI MUTUAL FUND SBI-ETF NIFTY 5",
        "SETFNIFBK.NS": "SBI MUTUAL FUND SBI-ETF NIFTY B",
        "SETFNIFBK.NS": "SBI MUTUAL FUND SBI-ETF NIFTY B",
        "SETFNIFJR.NS": "SBIAMC - SETFNIFJR",
        "SETFNIFTY.NS": "SBIAMC - SETFNIFTY",
        "SETFNN50.NS": "SBI MUTUAL FUND SBI-ETF NIFTY N",
        "SETFNN50.NS": "SBI MUTUAL FUND SBI-ETF NIFTY N",
        "SFCL-BE.NS": "SFCL-BE.NS",
        "SFCL.NS": "STAR FERRO AND CEM INR1",
        "SGFL-BE.NS": "SHREE GANESH FORG INR10",
        "SGFL.NS": "SHREE GANESH FORG INR10",
        "SGL-BE.NS": "STL GLOBAL LTD INR10",
        "SGL.NS": "STL GLOBAL LTD INR10",
        "SHAIVAL-SM.NS": "SHAIVAL REALITY LT INR10",
        "SHANTIGEAR.NS": "SHANTHI GEARS INR1",
        "SHARDACROP.NS": "SHARDA CROPCHEM INR10",
        "SHARIABEES.NS": "BENCHMARK MUTUAL SHARIAH BENCHM",
        "SHARIABEES.NS": "Goldman Sachs Shariah BeES ETF",
        "SHEMAROO.NS": "SHEMAROO ENTERTAIN INR10",
        "SHIRPUR-G.NS": "SHIRPUR GOLD REFINERY LIMITED",
        "SHIV-VANI.NS": "SHIV-VANI.NS",
        "SHK.NS": "S H KELKAR AND COM INR10",
        "SHLAKSHMI-BE.NS": "SHRI LAKSHMI COTSYN LTD",
        "SHLAKSHMI-BZ.NS": "SHRI LAKSHMI COTSYN LTD",
        "SHLAKSHMI.NS": "SHRI LAKSHMI COTSYN LTD.",
        "SHLAKSHMI.NS": "Shri Lakshmi Cotsyn Limited",
        "SHOPERSTOP.NS": "SHOPPERS STOP INR5",
        "SHREEPUSHK-BE.NS": "Shre Push Chem & Fert Ltd",
        "SHREEPUSHK.NS": "SHREE PUSHKAR CHEM INR10",
        "SHREERAMA.NS": "SHREE RAMA MULTI INR5",
        "SHREYAS-BE.NS": "SHREYAS-BE.NS",
        "SHRIASTER.NS": "SHRI ASTER SILICAT INR10",
        "SHRIRAMEPC.NS": "SHRIRAM EPC LIMITED",
        "SHYAMCENT-BE.NS": "Shyam Century Ferrous Ltd",
        "SHYAMCENT.NS": "SHYAM CENTURY FERR INR1",
        "SHYAMCENT.NS": "SHYAM CENTURY FERR INR1",
        "SIIL-SM.NS": "SUPREME (INDIA) IM INR10",
        "SIL.NS": "STANDARD INDS INR5",
        "SIMPLEXCA.NS": "SIMPLEX CASTINGS LTD.",
        "SIMPLEXINF.NS": "SIMPLEX INFRASTRUC INR2",
        "SITICABLE.NS": "SITI Networks Limited",
        "SIYSIL.NS": "SIYARAM SILK MILLS LIMITED",
        "SKFINDIA.NS": "SKF INDIA LIMITED",
        "SKIL.NS": "SKIL INFRASTRUCTUR INR10",
        "SKIPPER.NS": "SKIPPER LTD INR1",
        "SKMEGGPROD.NS": "SKM EGG PRODUCTS INR10",
        "SKUMARSYN.NS": "S. Kumars Nationwide Ltd.",
        "SKUMARSYNF-BZ.NS": "S KUMARS NATIONWIDE LTD",
        "SMCSRIIIRD-MF.NS": "SUNDARAM MUTUAL FU MICROCAP III",
        "SMCSRVIRD-MF.NS": "SUNDARAM ASSET MAN MICRO CAP VI",
        "SMCSRVIRG-MF.NS": "SUNDARAM ASSET MAN MICRO CAP VI",
        "SMCSRVRD-MF.NS": "SUNDARAM ASSET MAN MICRO CAP V",
        "SMCSRVRG-MF.NS": "SUNDARAM ASSET MAN MICRO CAP V",
        "SMMITCON.NS": "SMMITCON.NS",
        "SMMOMAI.NS": "SMMOMAI.NS",
        "SMOPAL.NS": "SMOPAL.NS",
        "SMSANCO.NS": "SMSANCO.NS",
        "SMSIIL.NS": "SMSIIL.NS",
        "SMTHEJO.NS": "SMTHEJO.NS",
        "SMVETO.NS": "SMVETO.NS",
        "SOBHA.NS": "SOBHA LIMITED",
        "SOUISPAT.NS": "SOUTHERN ISPAT & ENGY LTD INR10",
        "SPHEREGSL.NS": "SPHERE GLOBAL SERV INR10",
        "SPICEMOBI.NS": "SPICE MOBILITY LTD INR3",
        "SPYL-BE.NS": "SHEKHAWATI POLY INR1",
        "SQSBFSI.NS": "SQS INDIA BFSI LTD INR10",
        "SREEL.NS": "SREELEATHERS LTD INR10",
        "SRGINFOTEC.NS": "PAN INDIA CORP INR10",
        "SRGINFOTEC.NS": "PAN INDIA CORP INR10",
        "SRHHYPOLTD.NS": "SREE RAYALASEEMA H INR10",
        "SRICHAMUN.NS": "SRICHAMUN.NS",
        "SRICHAMUND.NS": "Chamundeswari Sug Ltd",
        "SRIPIPES.NS": "SRIKALAHASTHI PIPE INR10",
        "SSLT.NS": "SSLT.NS",
        "SSLT.NS": "Vedanta Limited",
        "STAN-DR.NS": "STANDARD CHART PLC IDR EACH REP",
        "STAR-IL.NS": "STRIDES SHASUN LTD INR10",
        "STINDIA-BE.NS": "STI INDIA LTD",
        "STINDIA.NS": "STI INDIA INR10",
        "STOREONE.NS": "SORIL Infra Resources Limited",
        "STYABS.NS": "INEOS STYROLUTION INR10",
        "SUBEX.NS": "SUBEX LIMITED",
        "SUJANATWR.NS": "NEUEON TOWERS LTD",
        "SUJANATWR.NS": "Neueon Towers Limited",
        "SUNDARAM-BE.NS": "SUNDARAM-BE.NS",
        "SUNDRMBRAK.NS": "SUNDARAM BRAKE LININGS LIMITED",
        "SUPER.NS": "Super Sales India Ltd.",
        "SUPERHOUSE.NS": "SUPERHOUSE LTD INR10",
        "SURYAJYOTI.NS": "SURYAJYOTI SPG MIL INR10",
        "SYMPHONY.NS": "SYMPHONY LIMITED",
        "SYNGENE.NS": "SYNGENE INTERNATIO INR10",
        "SYNGENE.NS": "Syngene International Limited",
        "TANLA.NS": "TANLA SOLUTIONS LIMITED",
        "TATAINVEST.NS": "TATA INVESTMENT CORPORATION LIM",
        "TCPLTD-BE.NS": "TCPLTD-BE.NS",
        "TCPLTD.NS": "TCP Limited",
        "TELEDATAI.NS": "TELEDATAI.NS",
        "TEXMOPIPES.NS": "TEXMO PIPES & PROD INR10",
        "TFL.NS": "TRANSWARRANTY FINA INR10",
        "TGBHOTELS.NS": "TGB BANQUETS AND H INR10(DEMAT)",
        "THANGAMAYL.NS": "THANGAMAYIL JEWELL INR10",
        "THEMISMED-BE.NS": "THEMIS MEDICARE LT INR10",
        "THEMISMED.NS": "THEMIS MEDICARE LT INR10",
        "THERMAX.NS": "THERMAX LIMITED",
        "THOMASCOOK.NS": "THOMAS COOK (INDIA) LIMITED",
        "THOMASCOTT-BE.NS": "THOMAS SCOTT (INDI INR10",
        "THOMASCOTT.NS": "THOMAS SCOTT (INDI INR10",
        "TIJARIA-BE.NS": "TIJARIA POLYPIPES LTD INR10",
        "TIL.NS": "TIL LIMITED",
        "TIMBOR-BE.NS": "TIMBOR HOME LTD INR10",
        "TIMBOR-BZ.NS": "TIMBOR HOME LIMITED",
        "TIMBOR.NS": "Timbor Home Limited",
        "TIMESGTY.NS": "TIMES GUARANTY LIMITED",
        "TIMKEN.NS": "TIMKEN INDIA LIMITED",
        "TINPLATE.NS": "THE TINPLATE COMPANY OF INDIA L",
        "TITAN-IL.NS": "TITAN COMPANY LIMITED",
        "TODAYS-BE.NS": "TODAY'S WRITING PRODUCTS",
        "TODAYS.NS": "TODAYS WRITING INS INR10",
        "TOKYOPLAST.NS": "TOKYO PLAST INTL INR10",
        "TRICOM-BE.NS": "TRICOM INDIA LTD INR2",
        "TTL.NS": "TT LTD INR10",
        "TTML.NS": "TATA TELESERVICES (MAHARASHTRA)",
        "UBHOLDINGS.NS": "UNITED BREWERIES (HOLDINGS) LIM",
        "UFLEX.NS": "UFLEX LIMITED",
        "UFTFGR12PX-MF.NS": "UTI MUTUAL FUND FTI XII-X 1096D",
        "UMANGDAIRY.NS": "UMANG DAIRIES INR5",
        "UMANGDAIRY.NS": "UMANG DAIRIES INR5",
        "UNIENTER.NS": "Uniphos Enterprises Ltd.",
        "UPL.NS": "UPL LIMITED INR2",
        "URRAP19P10-MF.NS": "UTI ASSET MANAGEME FTI XIX X 10",
        "UTCPOSRGR1-MF.NS": "UTI MUTUAL FUND CAP PRO OR IV-I",
        "UTIFEFRGR1-MF.NS": "UTI MUTUAL FUND FEF-S-I-1100D R",
        "UTIFEFRGR2-MF.NS": "UTI ASSET MANAGEME FOCUS EQTY I",
        "UTINIFTETF.NS": "UTI MUTUAL FUND UTI NIFTY ETF",
        "UTINIFTETF.NS": "UTI Nifty ETF",
        "UTISENSETF.NS": "UTI MUTUAL FUND UTI- SENSEX ETF",
        "UTISENSETF.NS": "UTI Sensex ETF",
        "UTRGESSDDP-MF.NS": "UTI MUTUAL FUND RGSS DIRECT DIV",
        "UTRGESSRGR-MF.NS": "UTI MUTUAL FUND RGSS RET GROWTH",
        "VAIBHAVGBL.NS": "VAIBHAV GLOBAL LTD INR10",
        "VAKRANGEE.NS": "VAKRANGEE LTD INR1",
        "VALECHAENG.NS": "VALECHA ENGINEERIN INR10",
        "VARDHACRLC.NS": "VARDHMAN ACRYLICS INR10",
        "VARDMNPOLY.NS": "VARDHMAN POLYTEX INR10",
        "VARUN-BZ.NS": "VARUN INDUS. LTD.",
        "VASCONEQ.NS": "VASCON ENGINEERS LIMITED",
        "VEDL.NS": "VEDANTA LIMITED INR1",
        "VENKEYS.NS": "Venky's (India) Limited",
        "VENUSREM.NS": "VENUS REMEDIES LIMITED",
        "VETO-SM.NS": "VETO SWITCHGEARS A INR10",
        "VIKASHMET.NS": "VIKASHMET.NS",
        "VIMTALABS.NS": "VIMTA LABS LIMITED",
        "VINATIORGA.NS": "VINATI ORGANICS INR2",
        "VINDHYATEL.NS": "VINDHYA TELELINKS LIMITED",
        "VIPULLTD.NS": "VIPUL LTD INR1",
        "VISESHINFO-BE.NS": "VISESH INFO NPP231299 DEP",
        "VISESHINFO.NS": "VISESH INFOTECNICS INR1",
        "VISUINTL-BE.NS": "VISU INTERNATIONAL INR10",
        "VISUINTL.NS": "VISU INTERNATIONAL INR10",
        "VIVIDHA.NS": "VISAGAR POLYTEX INR1",
        "VIVIMEDLAB.NS": "VIVIMED LABS LIMITED",
        "VLSFINANCE.NS": "VLS FIN LTD INDIA INR10",
        "VOLTAMP.NS": "VOLTAMP TRANSFORMERS LIMITED",
        "VSTTILLERS.NS": "VST TILLERS TRACT INR10",
        "VTMLTD.NS": "VTM Limted",
        "VTXIND-BE.NS": "VTXIND-BE.NS",
        "VTXIND.NS": "VTXIND.NS",
        "WABCOINDIA.NS": "WABCO INDIA LIMITED",
        "WANBURY-BE.NS": "WANBURY LTD INR10",
        "WB3RG-MF.NS": "SUNDARMAMC - WB3RG",
        "WEIZMANIND.NS": "WEIZMANN INR10",
        "WELENT.NS": "WELSPUN ENTERPRISE INR10",
        "WELPROJ.NS": "WELSPUN ENTERPRISE INR10",
        "WELSYNTEX.NS": "WELSPUN SYNTEX",
        "WELSYNTEX.NS": "WELSPUN SYNTEX",
        "WHIRLPOOL.NS": "WHIRLPOOL OF INDIA LIMITED",
        "WILLAMAGOR.NS": "WILLIAMSON MAGOR & COMPANY LIMI",
        "WOCKPHARMA.NS": "WOCKHARDT INR5",
        "WONDERLA.NS": "WONDERLA HOLIDAYS INR10",
        "XCHANGING.NS": "XCHANGING SOLUTIONS LIMITED",
        "ZEEL-P1.NS": "ZEE ENTERTAIN ENT 6% CUM RED NO",
        "ZEELEARN.NS": "ZEE LEARN LIMITED",
        "ZENITHBIR.NS": "ZENITH BIRLA(INDIA INR10",
        "ZENITHCOMP.NS": "Zenith Computers Limited",
        "ZYDUSWELL.NS": "ZYDUS WELLNESS LIMITED"
    },

    "Money Center Banks": {
        "ALBK.BO": "ALLAHABAD BANK",
        "ALBK.NS": "Allahabad Bank",
        "ANDHRABANK.BO": "Andhra Bank",
        "ANDHRABANK.NS": "Andhra Bank",
        "AXISBANK-IL.NS": "AXIS BANK INR2",
        "AXISBANK.BO": "AXIS Bank Limited",
        "AXISBANK.NS": "Axis Bank Limited",
        "BANKA.BO": "BANKA (INDIA) LTD.",
        "BANKBARODA.BO": "BANK OF BARODA",
        "BANKBARODA.NS": "Bank of Baroda",
        "BANKBEES.NS": "BENCHMARK BANKBEES",
        "BANKBEES.BO": "Goldman Sachs Mutual Fund - Goldman Sachs Banking Index Exchange Traded Scheme",
        "BANKBEES.NS": "Goldman Sachs Bank BeES ETF",
        "BANKINDIA.BO": "BANK OF INDIA",
        "BANKINDIA.NS": "Bank of India Limited",
        "CANBK.BO": "CANARA BANK",
        "CANBK.NS": "Canara Bank",
        "CENTRALBK.NS": "CENTRAL BANK OF INDIA",
        "CENTRALBK.BO": "Central Bank of India",
        "CENTRALBK.NS": "Central Bank of India",
        "CORPBANK.BO": "Corporation Bank",
        "CORPBANK.NS": "Corporation Bank",
        "CUB.BO": "CITY UNION BANK LTD.",
        "CUB.NS": "City Union Bank Limited",
        "DCBBANK.NS": "DCB BANK LIMITED INR10",
        "DCBBANK.BO": "DCB BANK LIMITED",
        "DCBBANK.NS": "DCB Bank Limited",
        "DCBBANK6.BO": "DCBBANK6.BO",
        "DENABANK.NS": "DENA BANK",
        "DENABANK.BO": "Dena Bank Ltd.",
        "DENABANK.NS": "Dena Bank",
        "DHANBANK.BO": "Dhanlaxmi Bank Limited",
        "DHANBANK.NS": "Dhanlaxmi Bank Limited",
        "EBANK.NS": "Edelweiss ETF - Nifty Bank",
        "FEDERALBNK.NS": "THE FEDERAL BANK LIMITED",
        "FEDERALBNK.BO": "FEDERAL BANK LTD.",
        "FEDERALBNK.NS": "The Federal Bank Limited",
        "HDFCBANK-IL.NS": "HDFC BANK INR2",
        "HDFCBANK.BO": "HDFC Bank Limited",
        "HDFCBANK.NS": "HDFC Bank Limited",
        "HDFCBANK6.BO": "HDFCBANK6.BO",
        "ICICIBANK.NS": "ICICI BANK LIMITED",
        "ICICIBANK.BO": "ICICI Bank Ltd.",
        "ICICIBANK.NS": "ICICI Bank Limited",
        "ICICIBANK6.BO": "ICICIBANK6.BO",
        "IDBI.NS": "IDBI BANK LIMITED",
        "IDBI.BO": "IDBI Bank Limited",
        "IDBI.NS": "IDBI Bank Limited",
        "IDFCBANK-BE.NS": "IDFC Bank Limited",
        "IDFCBANK.NS": "IDFC BANK LTD INR10",
        "IDFCBANK.BO": "IDFC Bank Limited",
        "IDFCBANK.NS": "IDFC Bank Limited",
        "INDBANK.NS": "INDBANK MERCHANT BANKING SERVIC",
        "INDBANK.BO": "INDBANK MERCHANT BANKING SERVI",
        "INDBNK.BO": "Ind. Bank Housing Ltd",
        "INDIANB.BO": "Indian Bank",
        "INDIANB.NS": "Indian Bank",
        "INDUSINDBK.NS": "INDUSIND BANK INR10",
        "INDUSINDBK-IL.NS": "INDUSIND BANK INR10",
        "INDUSINDBK.BO": "IndusInd Bank Limited",
        "INDUSINDBK.NS": "IndusInd Bank Limited",
        "IOB.BO": "Indian Overseas Bank",
        "IOB.NS": "Indian Overseas Bank",
        "J&KBANK.NS": "THE JAMMU & KASHMIR BANK LIMITE",
        "J&KBANK.BO": "JAMMU & KASHMIR BANK LTD.",
        "J&KBANK.NS": "The Jammu and Kashmir Bank Limited",
        "KARURVYSYA.BO": "KARUR VYSYA BANK LTD.",
        "KARURVYSYA.NS": "The Karur Vysya Bank Limited",
        "KOTAKBANK.BO": "Kotak Mahindra Bank Limited",
        "KOTAKBANK.NS": "Kotak Mahindra Bank Limited",
        "KOTAKBANK6.BO": "KOTAKBANK6.BO",
        "KOTAKBKETF.NS": "KOTAK MAHINDRA MF BANKING DIV P",
        "KOTAKBKETF.NS": "Kotak Banking ETF",
        "KOTAKPSUBK.BO": "Kotak Mahindra Mutual Fund - Kotak PSU Bank ETF",
        "KOTAKPSUBK.NS": "Kotak PSU Bank ETF",
        "KTKBANK.BO": "Karnataka Bank Ltd.",
        "KTKBANK.NS": "The Karnataka Bank Limited",
        "KTKBANK6.BO": "KTKBANK6.BO",
        "LAKSHVILAS.BO": "The Lakshmi Vilas Bank Limited",
        "LAKSHVILAS.NS": "The Lakshmi Vilas Bank Limited",
        "MAHABANK.BO": "Bank of Maharashtra",
        "MAHABANK.NS": "Bank of Maharashtra",
        "MYSOREBANK.BO": "STATE BANK OF MYSORE",
        "MYSOREBANK.NS": "State Bank of Mysore",
        "MYSOREBANK6.BO": "MYSOREBANK6.BO",
        "ORIENTBANK.BO": "ORIENTAL BANK OF COMMERCE",
        "ORIENTBANK.NS": "Oriental Bank of Commerce",
        "ORIENTBANK6.BO": "ORIENTBANK6.BO",
        "PNB.NS": "PUNJAB NATL BANK INR2",
        "PNB-IL.NS": "PUNJAB NATL BANK INR2",
        "PNB.BO": "Punjab National Bank",
        "PNB.NS": "Punjab National Bank",
        "PSB.NS": "PUNJAB & SIND BANK",
        "PSB.BO": "PUNJAB & SIND BANK",
        "PSB.NS": "Punjab & Sind Bank",
        "PSUBNKBEES.NS": "GOLDMAN SACHS PS PSU BANK BENCH",
        "PSUBNKBEES.BO": "Goldman Sachs Mutual Fund - Goldman Sachs PSU Bank Exchange Traded Scheme",
        "PSUBNKBEES.NS": "Goldman Sachs PSU Bank BeES ETF",
        "RELBANK.BO": "Reliance Mutual Fund - Reliance Banking Fund",
        "RELBANK.NS": "R* Shares Banking ETF",
        "RELBANKINAV.BO": "i-NAV RELIANCE BANK",
        "SBBJ.BO": "State Bank of Bikaner & Jaipur",
        "SBBJ.NS": "State Bank of Bikaner & Jaipur",
        "SBIN.BO": "STATE BANK OF INDIA",
        "SBIN.NS": "State Bank of India",
        "SBT.BO": "State Bank of Travancore",
        "SBT.NS": "State Bank of Travancore",
        "SETFBANK.NS": "SBIAMC - SETFBANK",
        "SOUTHBANK.BO": "SOUTH INDIAN BANK LTD.",
        "SOUTHBANK.NS": "The South Indian Bank Limited",
        "SYNDIBANK.NS": "SYNDICATE BANK",
        "SYNDIBANK.BO": "Syndicate Bank",
        "SYNDIBANK.NS": "Syndicate Bank",
        "UCOBANK.BO": "UCO BANK",
        "UCOBANK.NS": "UCO Bank",
        "UCOBANK4.BO": "UCOBANK4.BO",
        "UNIONBANK.BO": "Union Bank of India",
        "UNIONBANK.NS": "Union Bank of India",
        "UNITEDBNK.BO": "United Bank of India",
        "UNITEDBNK.NS": "United Bank of India",
        "VIJAYABANK.NS": "VIJAYA BANK INR10",
        "VIJAYABANK.BO": "Vijaya Bank Ltd.",
        "VIJAYABANK.NS": "Vijaya Bank",
        "VIJAYABANK4.BO": "VIJAYABANK4.BO",
        "VIJAYABANK6.BO": "VIJAYABANK6.BO",
        "YESBANK.NS": "YES BANK LIMITED",
        "YESBANK.BO": "Yes Bank Limited",
        "YESBANK.NS": "Yes Bank Limited",
        "YESBANK4.BO": "YESBANK4.BO"
    },

    "Mortgage Investment": {
        "ASHFL.BO": "Akme Star Housing Finance Limi",
        "CANFINHOME.NS": "Can Fin Homes Limited",
        "CORALFINAC.BO": "CORAL INDIA FINANCE & HOUSING",
        "DHFL.BO": "DEWAN HOUSING FINANCE CORPORAT",
        "DHFL.NS": "Dewan Housing Finance Corporation Limited",
        "GICHSGFIN.NS": "GIC HOUSING FINANCE LIMITED",
        "GICHSGFIN.BO": "GIC HOUSING FINANCE LTD.",
        "GICHSGFIN.NS": "GIC Housing Finance Limited",
        "GRUH.NS": "GRUH Finance Limited",
        "HDFC.NS": "HOUSING DEVELOPMENT FINANCE COR",
        "HDFC.BO": "Housing Development Finance Corporation Limited",
        "HDFC.NS": "Housing Development Finance Corporation Limited",
        "IBULHSGFIN.BO": "INDIABULLS HOUSING FINANCE LTD",
        "IBULHSGFIN.NS": "Indiabulls Housing Finance Limited",
        "INTERHG.BO": "International Housing Finance Corporation Limited",
        "LICHSGFIN.NS": "LIC HOUSING FINANCE LIMITED",
        "LICHSGFIN.BO": "LIC Housing Finance Ltd.",
        "LICHSGFIN.NS": "LIC Housing Finance Limited",
        "MANRAJH.BO": "Manraj Housing Finance Limited",
        "MEHTAHG.BO": "Mehta Housing Finance Ltd.",
        "PFS.NS": "PTC India Financial Services Limited",
        "REPCOHOME.NS": "REPCO HOME FINANCE INR10",
        "REPCOHOME.BO": "REPCO HOME FINANCE LTD.",
        "REPCOHOME.NS": "Repco Home Finance Limited",
        "SBIHOMEFIN.BO": "SBI HOME FINANCE LTD.",
        "SREINFRA.NS": "SREI Infrastructure Finance Limited",
        "SRGHFL.BO": "SRG HOUSING FINANCE LTD.",
        "TFL.NS": "Transwarranty Finance Limited",
        "VAXHS.BO": "Vax Housing Finance Corporation Ltd."
    },

    "Multimedia & Graphics Software": {
        "DQE.NS": "DQ Entertainment (International) Limited"
    },

    "Oil & Gas Drilling & Exploration": {
        "ABAN.NS": "Aban Offshore Limited",
        "JINDRILL.NS": "Jindal Drilling & Industries Limited"
    },

    "Oil & Gas Equipment & Services": {
        "ALPHAGEO.NS": "Alphageo (India) Limited",
        "DEEPIND.NS": "Deep Industries Limited",
        "DOLPHINOFF.NS": "Dolphin Offshore Enterprises (India) Limited",
        "GTOFFSHORE.NS": "GOL Offshore Limited",
        "OILCOUNTUB.NS": "Oil Country Tubular Limited"
    },

    "Oil & Gas Operations": {
        "ASIANOI.BO": "Asian Oilfield Services Ltd.",
        "BPCL.BO": "Bharat Petroleum Corp. Ltd.",
        "CHAKVEG.BO": "CHAKAN VEGOILS LTD.",
        "CHENNPETRO.BO": "Chennai Petroleum Corporation Ltd",
        "CONFIPET.BO": "Confidence Petroleum India Ltd.",
        "CONTPTR.BO": "Continental Petroleums Ltd.",
        "CORAGRO.BO": "COROMANDEL AGRO PRODUCTS & OIL",
        "COVENTRY.BO": "Coventry Coil-o-Matic Haryana Limited",
        "DARSHAN.BO": "DARSHAN OILS LTD.",
        "ESSAROIL.BO": "Essar Oil Ltd.",
        "ESSAROIL.NS": "Essar Oil Ltd.",
        "ESSAROIL4.BO": "ESSAROIL4.BO",
        "GOKUL-BE.NS": "GOKUL REFOILS & SO INR2",
        "GOKUL.NS": "GOKUL REFOILS AND SOLVENT LIMIT",
        "GOKUL.BO": "Gokul Refoils And Solvent Limited",
        "GUJFOIL.BO": "Gujarat Foils Ltd.",
        "GULFOILLUB.NS": "GULF OIL LUBRICANT INR2",
        "GULFOILLUB.BO": "GULF OIL LUBRICANTS INDIA LTD",
        "GULFPETRO.NS": "GP PETROLEUMS LTD INR5",
        "GULFPETRO.BO": "GP PETROLEUMS LTD",
        "HINDOILEXP.BO": "Hindustan Oil Exploration Company Limited",
        "HINDOILEXP6.BO": "HINDOILEXP6.BO",
        "HINDPETRO.NS": "HINDUSTAN PETROLEUM CORPORATION",
        "HINDPETRO.BO": "HINDUSTAN PETROLEUM CORPORATIO",
        "HINDPETRO.NS": "Hindustan Petroleum Corporation Limited",
        "ICCON.BO": "ICCON OIL & SPECIALITIES LTD.",
        "IGC.BO": "IGC Foils Limited",
        "INTLNKP.BO": "Interlink Petroleum Ltd.",
        "INTSTOIL.BO": "Inter State Oil Carrier Ltd.",
        "IOC.BO": "Indian Oil Corporation Limited",
        "KIRLOSENG.NS": "KIRLOSKAR OIL ENGINES LIMITED",
        "KIRLOSENG.BO": "KIRLOSKAR OIL ENGINES LTD.",
        "KSOILS.BO": "K.S.OILS LTD.",
        "KSOILS.NS": "KS Oils Ltd.",
        "KSOILS6.BO": "KSOILS6.BO",
        "MNSGOIL.BO": "MANSINGHKA OIL PRODUCTS LTD.",
        "MOIL.BO": "MOIL LTD.",
        "MOTOROLSP.BO": "MOTOROL SPECIALITY OILS LTD.",
        "NAGAROIL.NS": "NAGARJUNA OIL REFI INR1",
        "OIL.BO": "Oil India Limited",
        "OIL6.BO": "OIL6.BO",
        "OILCOUNTUB.BO": "OIL COUNTRY TUBULAR LTD.",
        "OLYOI.BO": "Olympic Oil Industries Ltd.",
        "ONGC.NS": "OIL & NATURAL GAS CORPORATION L",
        "ONGC.BO": "Oil and Natural Gas Corp. Ltd.",
        "PGFOILQ.BO": "P G Foils Limited",
        "POONADAL.BO": "Poona Dal & Oil Industries Ltd.",
        "RAJOIL-BE.NS": "RAJ OIL MILLS LTD INR10",
        "RAJOIL.BO": "Raj Oil Mills Limited",
        "SAHPETRO.NS": "GP Petroleums Limited",
        "SANWARIA.BO": "Sanwaria Agro Oils Limited",
        "SHIV-VANI.NS": "SVOGL Oil Gas and Energy Limited",
        "SHRAJOI.BO": "SHRI RAJIVLOCHAN OIL EXTRACTIO",
        "SVOGL.NS": "SVOGL OIL GAS AND INR10",
        "SVOGL.BO": "SVOGL Oil Gas And Energy Limit",
        "SYNTHFO.BO": "Synthiko Foils Ltd.",
        "TIDEWATER.BO": "TIDE WATER OIL (INDIA) LTD.",
        "VIMALOIL.NS": "VIMAL OIL & FOOD INR10",
        "VIMALOIL.BO": "VIMAL OIL & FOODS LTD."
    },

    "Oil & Gas Refining & Marketing": {
        "BPCL.NS": "Bharat Petroleum Corporation Limited",
        "CHENNPETRO.NS": "Chennai Petroleum Corporation Limited",
        "GULFOILLUB.NS": "Gulf Oil Lubricants India Limited",
        "GULFPETRO.NS": "GP Petroleums Limited",
        "IOC.NS": "Indian Oil Corporation Limited",
        "MRPL.NS": "Mangalore Refinery and Petrochemicals Limited",
        "NAGAROIL.BO": "NAGARJUNA OIL REFINERY LTD.",
        "NAGAROIL.NS": "Nagarjuna Oil Refinery Limited",
        "PANAMAPET.NS": "Panama Petrochem Limited",
        "PETRONET.NS": "Petronet LNG Limited",
        "RELIANCE.NS": "Reliance Industries Limited",
        "TIDEWATER.NS": "Tide Water Oil Co. (India), Ltd."
    },

    "Packaging & Containers": {
        "AMDIND.NS": "AMD Industries Limited",
        "ANTGRAPHIC.NS": "Antarctica Limited",
        "COSMOFILMS.NS": "Cosmo Films Limited",
        "EMMBI.NS": "Emmbi Industries Limited",
        "ESSDEE.NS": "Ess Dee Aluminium Limited",
        "HINDNATGLS.NS": "Hindusthan National Glass & Industries Limited",
        "NAHARPOLY.NS": "Nahar Poly Films Limited",
        "ORIENTLTD.NS": "Orient Press Limited",
        "PAPERPROD.NS": "Huhtamaki PPL Limited",
        "PARAPRINT.NS": "Paramount Printpackaging Limited",
        "PDMJEPAPER.NS": "Pudumjee Paper Products Limited",
        "PEARLPOLY.NS": "Pearl Polymers Limited",
        "POLYPLEX.NS": "Polyplex Corporation Limited",
        "RMCL.NS": "Radha Madhav Corporation Limited",
        "SHREERAMA.NS": "Shree Rama Multi-Tech Limited",
        "TIMETECHNO.NS": "Time Technoplast Limited",
        "UFLEX.NS": "Uflex Limited"
    },

    "Paper & Paper Products": {
        "APTPACK.BO": "APT PACKAGING LTD.",
        "ARMSPAPER.BO": "Arms Paper Ltd",
        "AURANPAP.BO": "Aurangabad Paper Mills Limited",
        "BALLARPUR.NS": "Ballarpur Industries Limited",
        "BAPACK.BO": "B&A PACKAGING INDIA LIMITED",
        "BGPL.BO": "BIO GREEN PAPERS LTD",
        "CHADPAP.BO": "CHADHA PAPERS LTD.",
        "ELLOPAP.BO": "ELLORA PAPER MILLS LTD.",
        "EMAMIPAP.BO": "Emami Paper Mills Ltd.",
        "GANGAPA.BO": "GANGA PAPERS INDIA LTD.",
        "GENUSPAPER.NS": "GENUS PAPER AND BO INR10",
        "GENUSPAPER.BO": "GENUS PAPER & BOARDS LIMITED",
        "GENUSPAPER.NS": "Genus Paper & Boards Limited",
        "GYTRIPA.BO": "GAYATRI TISSUE & PAPERS LTD.",
        "IPAPPM.BO": "INTERNATIONAL PAPER APPM LIMIT",
        "IPAPPM.NS": "International Paper APPM Limited",
        "JKPAPER.NS": "JK PAPER LIMITED",
        "JKPAPER.BO": "JK PAPER LTD.",
        "JKPAPER.NS": "JK Paper Limited",
        "JMDEPACKR.BO": "JMDE PACKAGING & REALTIES LTD.",
        "KALPAPER.BO": "Kalptaru Papers Ltd",
        "KUANTUM.BO": "KUANTUM PAPERS LTD.",
        "MAGNUM.NS": "Magnum Ventures Limited",
        "MALUPAPER.NS": "MALU PAPER MILLS LIMITED",
        "MALUPAPER.BO": "Malu Paper Mills Ltd.",
        "MALUPAPER.NS": "Malu Paper Mills Limited",
        "MOHITPPR.BO": "Mohit Paper Mills Limited",
        "MOLDTKPAC.NS": "MOLD-TEK PACKAGING INR5",
        "MOLDTKPAC.BO": "MOLD-TEK PACKAGING LIMITED",
        "MOLDTKPAC.NS": "Mold-Tek Packaging Limited",
        "MUKPA.BO": "MUKERIAN PAPERS LTD.",
        "NATHPULP.BO": "NATH PULP & PAPER MILLS LTD.",
        "NAYAPAP.BO": "NAYAGARA PAPER PRODUCTS (INDIA",
        "NEPCPAPER.BO": "NEPC PAPER & BOARD LTD.",
        "NIRVIKARA-BE.NS": "Nirvikara Paper Mills Ltd",
        "NIRVIKARA.NS": "NIRVIKARA PAPER MI INR10",
        "NIRVIKARA.NS": "Balkrishna Paper Mills Limited",
        "PARAPRINT.BO": "PARAMOUNT PRINTPACKAGING LTD.",
        "PDMJEPAPER.BO": "Pudumjee Paper Products Limite",
        "PDUMJEPULP.NS": "PUDUMJEE PULP & PA INR2.00",
        "PDUMJEPULP.BO": "PUDUMJEE PULP & PAPER MILLS LT",
        "PDUMJEPULP.NS": "Pudumjee Pulp & Paper Mills Limited",
        "PITAMBER.BO": "PITAMBAR COATED PAPERS LTD.",
        "RAINBOWPAP.NS": "RAINBOW PAPERS LIMITED",
        "RAINBOWPAP.BO": "RAINBOW PAPERS LTD.",
        "RAINBOWPAP.NS": "Rainbow Papers Limited",
        "RAMANEWS.NS": "Shree Rama Newsprint Limited",
        "RAMAPPR-B.BO": "Rama Paper Mills Ltd.",
        "RAMAPULP.BO": "Rama Pulp and Papers Limited",
        "RANAMOH.BO": "RANA MOHENDRA PAPERS LTD.",
        "RUCHIRA.BO": "Ruchira Papers Ltd.",
        "RUCHIRA.NS": "Ruchira Papers Limited",
        "SANPA.BO": "Sangal Papers Ltd",
        "SAPPL.BO": "Shree Ajit Pulp And Paper Ltd.",
        "SARDAPPR.BO": "Sarda Papers Limited",
        "SAURAPB-B.BO": "SAURASHTRA PAPER & BOARD MILLS",
        "SERVALL.NS": "SERVALAKSHMI PAPER INR10",
        "SERVALL.BO": "SERVALAKSHMI PAPER LTD.",
        "SERVALL.NS": "Servalakshmi Paper Limited",
        "SESHAPAPER.BO": "SESHASAYEE PAPER & BOARDS LTD.",
        "SESHAPAPER.NS": "Seshasayee Paper and Boards Limited",
        "SHBHAWPA.BO": "Shree Bhawani Paper Mills Ltd.",
        "SHIVAPPR.BO": "SHIVA PAPER MILLS LTD.",
        "SHJAGDM.BO": "Shree Jagdambe Paper Mills Ltd.",
        "SHKARTP.BO": "Shree Karthik Papers Ltd.",
        "SHREAMBP.BO": "SHREE AMBESHWAR PAPER MILLS LT",
        "SHREEAJIT.BO": "Shree Ajit Pulp & Paper limited",
        "SHREYANIND.NS": "Shreyans Industries Limited",
        "SHRVINDPPR.BO": "SHREE VINDHYA PAPER MILLS LTD.",
        "SIMPLXPAP.BO": "Simplex Papers Ltd.",
        "SIRPAPER-BZ.NS": "SIRPUR PAPER MILLS LTD",
        "SIRPAPER.BO": "SIRPUR PAPER MILLS LTD.",
        "SIRPAPER.NS": "Sirpur Paper Mills Ltd.",
        "SPECIAPP.BO": "Speciality Papers Ltd.",
        "SREESAKHTI.BO": "Sree Sakthi Paper Mills Limited",
        "SRPML.BO": "Shree Rajeshwaranand Paper Mills Ltd.",
        "STARPAPER.BO": "STAR PAPER MILLS LTD.",
        "STARPAPER.NS": "Star Paper Mills Limited",
        "STHINPA.BO": "The South India Paper Mills Limited",
        "SUNDARAM.NS": "Sundaram Multi Pap Limited",
        "SUPRBPA.BO": "SUPERB PAPERS LTD.",
        "TCPLPACK.BO": "TCPL Packaging Limited",
        "TNPL.NS": "Tamil Nadu Newsprint and Papers Limited",
        "VICTORYPP.BO": "VICTORY PAPER & BOARDS (INDIA)",
        "WLPACKP.BO": "WELL PACK PAPERS & CONTAINERS",
        "WSTCSTPAPR.NS": "WEST COAST PAPER M INR2.00",
        "WSTCSTPAPR.BO": "West Coast Paper Mills Limited",
        "WSTCSTPAPR.NS": "West Coast Paper Mills Limited",
        "YASHPPR.BO": "Yash Papers Limited"
    },

    "Personal Products": {
        "BAJAJCORP.NS": "Bajaj Corp Limited",
        "COLPAL.NS": "Colgate-Palmolive (India) Limited",
        "DABUR.NS": "Dabur India Limited",
        "EMAMILTD.NS": "Emami Limited",
        "FCEL.NS": "FUTURE CONSUMER EN INR6",
        "FCEL.NS": "Future Consumer Limited",
        "GILLETTE.NS": "Gillette India Limited",
        "GODREJCP.NS": "GODREJ CONSUMER PRODUCTS LIMITE",
        "GODREJCP.BO": "Godrej Consumer Products Limited",
        "GODREJCP.NS": "Godrej Consumer Products Limited",
        "GSKCONS.BO": "GLAXOSMITHKLINE CONSUMER HEALT",
        "HINDUNILVR.NS": "Hindustan Unilever Limited",
        "JHS.NS": "JHS Svendgaard Laboratories Limited",
        "JYOTHYLAB.NS": "Jyothy Laboratories Limited",
        "KAYA.NS": "Kaya Limited",
        "MARICO.NS": "Marico Limited",
        "PGHH.NS": "Procter & Gamble Hygiene and Health Care Limited",
        "ZYDUSWELL.NS": "Zydus Wellness Limited"
    },

    "Property & Casualty Insurance": {
        "BAJAJFINSV.NS": "Bajaj Finserv Limited"
    },

    "Property Management": {
        "AJMERA.NS": "Ajmera Realty & Infra India Limited",
        "ANANTRAJ.NS": "Anant Raj Limited",
        "ANSALHSG.NS": "Ansal Housing & Construction Limited",
        "BRIGADE.NS": "Brigade Enterprises Limited",
        "CINELINE.NS": "Cineline India Limited",
        "EMAMIINFRA.NS": "Emami Infrastructure Limited",
        "FMNL.NS": "Future Market Networks Limited",
        "IBREALEST.NS": "Indiabulls Real Estate Limited",
        "MOTOGENFIN.NS": "The Motor & General Finance Limited",
        "OBEROIRLTY.NS": "Oberoi Realty Limited",
        "PDUMJEIND.NS": "Pudumjee Industries Limited",
        "TEXINFRA.NS": "Texmaco Infrastructure & Holdings Limited"
    },

    "Publishing - Newspapers": {
        "CORNE.BO": "CORAL NEWSPRINTS LTD.",
        "CYBERMEDIA.NS": "Cyber Media (India) Limited",
        "DBCORP.NS": "D. B. Corp Limited",
        "HMVL.NS": "Hindustan Media Ventures Limited",
        "HTMEDIA.NS": "HT Media Limited",
        "INFOMEDIA.NS": "Infomedia Press Limited",
        "JAGRAN.NS": "Jagran Prakashan Limited",
        "MPSLTD.NS": "MPS Limited",
        "NAVNETEDUL.NS": "Navneet Education Limited",
        "NEXTMEDIA.NS": "Next Mediaworks Limited",
        "NOVAPUB.BO": "NOVA PUBLICATIONS INDIA LTD",
        "RAMANEWS.BO": "SHREE RAMA NEWSPRINT LTD.",
        "RREALTY.BO": "REAL NEWS & VIEWS LTD",
        "SAMBHAAV.NS": "Sambhaav Media Limited",
        "SANDESH.NS": "The Sandesh Limited",
        "TNPL.NS": "TAMIL NADU NEWSPRINT & PAPERS L",
        "TNPL.BO": "Tamil Nadu Newsprint and Papers Limited"
    },

    "Railroads": {
        "CEBBCO.NS": "Commercial Engineers & Body Builders Co Limited",
        "NECCLTD.NS": "North Eastern Carrying Corporation Limited",
        "TWL.NS": "Titagarh Wagons Limited",
         "RVNL.NS": "Rail Vikas Nigam Limited",
        "IRFC.NS": "Indian Rail Finance Corp",
        "IRCON.NS": "Ircon international",
         "IRCTC.NS": "IRCTC"
     

    },

    "Real Estate Development": {
        "AJMERA.BO": "Ajmera Realty & Infra India Limited",
        "ALPINEHOU.BO": "ALPINE HOUSING DEVELOPMENT COR",
        "ANSALAPI.NS": "Ansal Properties & Infrastructure Limited",
        "AREALTY.BO": "Alchemist Realty Limited",
        "ARIHANT.NS": "Arihant Foundations & Housing Limited",
        "ASHIANA.NS": "Ashiana Housing Limited",
        "BBREALTY.BO": "B&B REALTY LIMITED",
        "BFLDEV.BO": "BFL Developers Limited.",
        "BHARATAGRI.BO": "BHARAT AGRI FERT & REALTY LTD.",
        "BRANDREAL.BO": "Brand Realty Services Ltd.",
        "BSELINFRA.BO": "BSEL Infrastructure Realty Limited",
        "BSELINFRA.NS": "BSEL Infrastructure Realty Limited",
        "CHDDLTD.BO": "CHD Developers Limited",
        "CITADEL.BO": "CITADEL REALTY AND DEVELOPERS",
        "COUNCODOS.NS": "Country Condo'S Limited",
        "DBREALTY.BO": "DB Realty Ltd",
        "DBREALTY.NS": "DB Realty Ltd",
        "DBREALTY6.BO": "DBREALTY6.BO",
        "DLF.NS": "DLF Limited",
        "DSKULKARNI.BO": "D.S.KULKARNI DEVELOPERS LTD.",
        "DSKULKARNI.NS": "D.S. Kulkarni Developers Limited",
        "DUGARHOU.BO": "DUGAR HOUSING DEVELOPMENTS LTD",
        "EXCEL.NS": "EXCEL REALTY N INF INR10",
        "EXCEL.BO": "EXCEL REALTY N INFRA LTD.",
        "EXCELINFO.NS": "Excel Realty N Infra Limited",
        "FUNWTRD.BO": "FUNWORLD & TOURISM DEVELOPMENT",
        "GANESHHOUC.NS": "Ganesh Housing Corporation Limited",
        "GEECEE.NS": "GeeCee Ventures Limited",
        "GMDCLTD.BO": "GUJARAT MINERAL DEVELOPMENT CO",
        "GODREJPROP.NS": "Godrej Properties Limited",
        "GYANDEV.BO": "GYAN DEVELOPERS & BUILDERS LTD",
        "HBESD.BO": "HB Estate Developers Ltd.",
        "HDIL.NS": "HOUSING DEVELOPMENT AND INFRAST",
        "HDIL.BO": "Housing Development & Infrastructure Limited",
        "HDIL.NS": "Housing Development and Infrastructure Limited",
        "HINDC.BO": "HINDUSTAN DEVELOPMENT CORPORAT",
        "HUBTOWN.NS": "Hubtown Limited",
        "IBREALEST.BO": "Indiabulls Real Estate Limited",
        "INDLEASE.BO": "India Lease Development Limited",
        "INDTONER.BO": "Indian Toners & Developers Ltd.",
        "IRB.BO": "IRB Infrastructure Developers Limited",
        "ITDC.BO": "INDIA TOURISM DEVELOPMENT CORP",
        "JOYREALTY.BO": "Joy Realty Ltd",
        "KAUSHALYA.BO": "Kaushalya Infrastructure Development Corporation Limited",
        "KMFBLDR.BO": "KMF Builders & Developers Ltd",
        "KOLTEPATIL.NS": "KOLTE - PATIL DEVELOPERS LIMITE",
        "KOLTEPATIL.BO": "KOLTE-PATIL DEVELOPERS LTD.",
        "KOLTEPATIL.NS": "Kolte-Patil Developers Limited",
        "LPDC.BO": "LANDMARK PROPERTY DEVELOPMENT",
        "LPDC.NS": "Landmark Property Development Company Limited",
        "MAHLIFE.NS": "MAHINDRA LIFESPACE DEVELOPERS L",
        "MAHLIFE.BO": "MAHINDRA LIFESPACE DEVELOPERS",
        "MAHLIFE.NS": "Mahindra Lifespace Developers Limited",
        "MANVIJAY.BO": "Manvijay Development Company L",
        "MARATHON.BO": "Marathon Nextgen Realty Ltd",
        "MATRAREAL.BO": "Matra Realty Ltd",
        "MEP.BO": "MEP Infrastructure Developers",
        "MONNETPRO.BO": "MONNET PROJECT DEVELOPERS LTD.",
        "MRO-TEK.NS": "MRO-TEK REALTY LTD INR5",
        "MRO-TEK.BO": "MRO-TEK Realty Limited",
        "MROTEKBBPH.BO": "MRO-TEK Realty Limited",
        "MVL.NS": "MVL Limited",
        "NITESHEST.NS": "Nitesh Estates Limited",
        "OBEROIRLTY.BO": "OBEROI REALTY LTD.",
        "OMAXE.NS": "Omaxe Limited",
        "ORBITCORP.NS": "Orbit Corporation Limited",
        "ORISSAMINE.BO": "ORISSA MINERALS DEVELOPMENT CO",
        "PANIND.BO": "Pan India Resort and Land Development Limited",
        "PARSVNATH.BO": "Parsvnath Developers Limited",
        "PARSVNATH.NS": "Parsvnath Developers Limited",
        "PENINLAND.NS": "Peninsula Land Limited",
        "PHOENIXLTD.NS": "The Phoenix Mills Limited",
        "PODDAR.BO": "Poddar Housing and Development",
        "PRAENG.NS": "Prajay Engineers Syndicate Limited",
        "PRESTIGE.NS": "Prestige Estates Projects Limited",
        "PRIMEPRO.BO": "Prime Property Development Corporation Ltd.",
        "PRIMEURB.BO": "PRIME URBAN DEVELOPMENT INDIA",
        "PROZONINTU.NS": "Prozone Intu Properties Limited",
        "PVP.NS": "PVP Ventures Limited",
        "RADHEDE.BO": "Radhe Developers (India) Ltd.",
        "RAJSAN.BO": "RAJSANKET REALTY LIMITED",
        "RDBRIL.BO": "RDB REALTY & INFRASTRUCTURE LT",
        "REGALIAA.BO": "Regaliaa Realty Ltd.",
        "RODIUM.BO": "RODIUM REALTY LIMITED",
        "SHRISTI.BO": "Shristi Infrastructure Development Corporation Ltd.",
        "SIMPLXREA.BO": "Simplex Realty Limited",
        "SOBHA.NS": "Sobha Limited",
        "SRDL.BO": "SUNSTAR REALTY DEVELOPMENT LTD",
        "SRL.BO": "SAMRUDDHI REALTY LTD.",
        "SUNTECK.BO": "Sunteck Realty Limited",
        "SUNTECK.NS": "Sunteck Realty Limited",
        "TCIDEVELOP.NS": "TCI DEVELOPERS LTD INR10",
        "TCIDEVELOP.BO": "TCI DEVELOPERS LTD.",
        "TCIDEVELOP.NS": "TCI Developers Limited",
        "TECHIN.NS": "Techindia Nirman Limited",
        "THAKDEV.BO": "Thakkers Developers Ltd",
        "TULIVE.BO": "Tulive Developers Ltd.",
        "UNIQEST.BO": "UNIQUE ESTATES DEVELOPMENTS CO",
        "UNITECH.NS": "Unitech Limited",
        "VIPUL.NS": "Vipul Limited",
        "VKJINFRA.BO": "VKJ INFRADEVELOPERS LTD",
        "WESTLIFE.BO": "WESTLIFE DEVELOPMENT LTD.",
        "ZANDUREALT.NS": "ZANDU REALTY LIMITED",
        "ZANDUREALT.BO": "ZANDU REALTY LIMITED",
        "ZANDUREALT.NS": "Zandu Realty Limited"
    },

    "Recreational Goods, Other": {
        "ATLASCYCLE.NS": "Atlas Cycles (Haryana) Limited",
        "COX&KINGS.NS": "Cox & Kings Limited",
        "JINDALPHOT.NS": "Jindal Photo Limited",
        "KANANIIND.NS": "Kanani Industries Limited",
        "TALWALKARS.NS": "Talwalkars Better Value Fitness Limited",
        "THOMASCOOK.NS": "Thomas Cook (India) Limited",
        "WONDERLA.NS": "Wonderla Holidays Limited"
    },

    "Renewable Energy": {
        "ENEPRO.BO": "ENERGY PRODUCTS (INDIA) LTD.",
        "ENERGYDEV-BE.NS": "ENERGY DEV CO LTD INR10(DEMAT)",
        "ENERGYDEV.BO": "ENERGY DEVELOPMENT COMPANY LTD",
        "EPIC.BO": "Epic Energy Ltd",
        "GITARENEW.BO": "GITA RENEWABLE ENERGY LIMITED",
        "HIGHENE.BO": "High Energy Batteries (India) Ltd.",
        "INDOSOLAR.BO": "INDOSOLAR LTD.",
        "INDOWIND-BE.NS": "INDOWIND ENERGY INR10",
        "INDOWIND.BO": "Indowind Energy Limited",
        "INOXWIND.BO": "Inox Wind Limited",
        "JAYENGY.BO": "JAY ENERGY AND S.ENERGIES LTD.",
        "JSWENERGY.BO": "JSW Energy Limited",
        "JSWENERGY6.BO": "JSWENERGY6.BO",
        "KARMAENG.BO": "KARMA ENERGY LTD.",
        "KPEL.BO": "K.P. Energy Limited",
        "KRATOSENER.BO": "KRATOS ENERGY & INFRASTRUCTURE",
        "KSK.NS": "KSK ENERGY VENTURES LIMITED",
        "KSK.BO": "KSK Energy Ventures Limited",
        "LAKSHMIEFL.NS": "LAKSHMI ENERGY & F INR2",
        "LAKSHMIEFL.NS": "LAKSHMI ENERGY & F INR2",
        "LAKSHMIO.BO": "Lakshmi Energy and Foods Ltd.",
        "LLOYDSME.BO": "LLOYDS METALS AND ENERGY LTD.",
        "MICROEN.BO": "MICROENERGY (INDIA) LTD.",
        "MONNETISPA.BO": "MONNET ISPAT & ENERGY LTD.",
        "PANAENERG.BO": "Panasonic Energy India Company Limited",
        "PEIL.BO": "Premier Energy and Infrastructure Limited",
        "SARDAEN.BO": "Sarda Energy & Minerals Limited",
        "SIENERGY.BO": "SINNER ENERGY INDIA LIMITED",
        "SMENER.BO": "SM Energy Teknik & Electronics Ltd.",
        "SOLARFM.BO": "SOLAR FARMACHEM LTD.",
        "SOLARINDS.BO": "SOLAR INDUSTRIES INDIA LTD.",
        "SOLARINDS.NS": "Solar Industries India Limited",
        "SOUISPAT.BO": "SOUTHERN ISPAT AND ENERGY LTD",
        "SRMENERGY.BO": "SRM Energy Ltd",
        "SURANASOL.NS": "SURANA SOLAR LTD INR5",
        "SURANASOL.BO": "SURANA SOLAR LTD.",
        "SUZLON.BO": "Suzlon Energy Limited",
        "SWANENERGY.BO": "SWAN ENERGY LTD.",
        "SWOEF.BO": "SWOJAS ENERGY FOODS LTD.",
        "UJAAS.NS": "UJAAS ENERGY LTD INR1",
        "UJAAS.BO": "UJAAS ENERGY LIMITED",
        "VAKPOWINF.BO": "IND RENEWABLE ENERGY LTD",
        "VEERENRGY.BO": "Veer Energy & Infrastructure Ltd",
        "WEBELSOLAR.NS": "WEBSOL ENERGY SYST INR10",
        "WEBELSOLAR.BO": "WEBSOL ENERGY SYSTEM LTD.",
        "WINDMACHIN.NS": "WINDSOR MACHINES INR2",
        "WINDMACHIN.BO": "WINDSOR MACHINES LTD.",
        "WOMENNET.BO": "Pagaria Energy Limited",
        "XLENERGY.BO": "XL ENERGY LTD.",
        "ZENER.BO": "ZENERGY LTD."
    },

    "Residential Construction": {
        "BDR.NS": "BDR Buildcon Limited",
        "VIJSHAN.NS": "Vijay Shanthi Builders Limited"
    },

    "Resorts & Casinos": {
        "CCHHL.NS": "Country Club Hospitality & Holidays Limited",
        "DELTACORP.NS": "Delta Corp Limited",
        "GIRRESORTS.NS": "GIR Natureview Resorts Limited",
        "MHRIL.NS": "Mahindra Holidays & Resorts India Limited"
    },

    "Restaurants": {
        "COFFEEDAY.NS": "Coffee Day Enterprises Limited",
        "INDAGERES.BO": "INDAGE RESTAURANTS AND LEISURE",
        "JUBLFOOD.NS": "Jubilant FoodWorks Limited",
        "SPECIALITY.BO": "SPECIALITY RESTAURANTS LTD.",
        "SPECIALITY.NS": "Speciality Restaurants Limited",
        "VIDLI.BO": "Vidli Restaurants Limited"
    },

    "Retail - Apparel & Accessories": {
        "ARVINFRA.BO": "ARVIND SMARTSPACES LTD",
        "ARVINFRA.NS": "Arvind SmartSpaces Limited",
        "BRANDHOUSE-BZ.NS": "BRANDHOUSE RETAILS LTD",
        "BRANDHOUSE.NS": "BRANDHOUSE RETAILS INR10",
        "BRANDHOUSE.BO": "BRANDHOUSE RETAILS LTD.",
        "BRANDHOUSE.NS": "BRANDHOUSE RETAILS INR10",
        "CANTABIL.NS": "CANTABIL RETAIL INDIA LIMITED",
        "CANTABIL.BO": "CANTABIL RETAIL INDIA LTD.",
        "KOUTONS.BO": "KOUTONS RETAIL INDIA LTD.",
        "MARBU.BO": "Martin Burn Ltd",
        "RCRL.BO": "RCL RETAIL LTD.",
        "REISIXTEN.BO": "REI Six Ten Retail Limited",
        "SMARTFIN.BO": "Smart Finsec Limited",
        "SMARTLINK6.BO": "SMARTLINK6.BO",
        "SUPREMETEX-BE.NS": "SUPREME TEX MART INR5",
        "SUPREMETEX.NS": "SUPREME TEX MART INR5",
        "SUPREMETEX.BO": "SUPREME TEX MART LTD.",
        "SWASTIKA.BO": "Swastika Investmart Limited",
        "UMESLTD.NS": "USHA MARTIN EDU INR1",
        "UMESLTD.BO": "USHA MARTIN EDUCATION & SOLUTI",
        "USHAMART.BO": "USHA MARTIN LTD.",
        "V2RETAIL-BE.NS": "V2 RETAIL LTD INR10",
        "V2RETAIL.BO": "V2 RETAIL LTD.",
        "VALUEMAR.BO": "VALUEMART RETAIL SOLUTIONS LTD",
        "VMART.NS": "V-MART RETAIL LTD INR10",
        "VMART-IL.NS": "V-MART RETAIL LIMITED",
        "VMART.BO": "V-MART RETAIL LTD."
    },

    "Rubber & Plastics": {
        "AMNPLST.BO": "Amines & Plasticizers Ltd.",
        "ANANDAMRUB.NS": "THE ANANDAM RUBBER INR10",
        "APCOTEXIND.NS": "Apcotex Industries Limited",
        "APOLLOTYRE.NS": "Apollo Tyres Limited",
        "ASTRAL.NS": "Astral Poly Technik Limited",
        "AVI.BO": "Avi Polymers Ltd.",
        "AXELPOLY.BO": "Axel Polymers Ltd",
        "BALKRISIND.NS": "Balkrishna Industries Limited",
        "CEATLTD.NS": "CEAT Limited",
        "DUTRON.BO": "Dutron Polymers Limited",
        "ELGIRUBCO.NS": "ELGI RUBBER COMPANY LIMITED",
        "ELGIRUBCO.NS": "Elgi Rubber Company Limited",
        "ESTER.NS": "Ester Industries Limited",
        "FLEXITUFF.NS": "Flexituff International Limited",
        "GOVINDRU.BO": "Govind Rubber Ltd.",
        "GRPLTD.NS": "GRP Limited",
        "HARPOLY.BO": "HARSH POLYMERS (INDIA) LTD.",
        "HLTNRUB.BO": "HILTON RUBBERS LTD.",
        "INDAG.BO": "Indag Rubber Limited",
        "INTETHR.BO": "INTEGRATED THERMOPLASTICS LTD.",
        "JAICORPLTD.NS": "Jai Corp Limited",
        "JAUSPOL.BO": "Jauss Polymers Limited",
        "JUBLINDS.NS": "Jubilant Industries Limited",
        "KANDHAR.BO": "KANDHARI RUBBERS LTD.",
        "KCCLPLASTC.BO": "KCCL PLASTIC LTD.",
        "KEMROCK.NS": "Kemrock Industries and Exports Limited",
        "KESORAMIND.NS": "Kesoram Industries Limited",
        "KKPLASTICK.BO": "Kkalpana Plastick Limited",
        "LEHAR.BO": "Lawreshwar Polymers Ltd.",
        "LINCPEN.NS": "LINC PEN & PLASTIC INR10",
        "LINCPEN.NS": "LINC PEN & PLASTIC INR10",
        "LINCPENQ.BO": "Linc Pen & Plastics Limited",
        "MACPLASQ.BO": "Machino Plastics Limited",
        "MIDLANDP.BO": "MIDLAND PLASTICS LTD.",
        "MIDPOLY.BO": "MIDLAND POLYMERS LTD.",
        "MMRUBBR-B.BO": "MM Rubber Co. Ltd.",
        "MODIRUBBER.BO": "MODI RUBBER LTD.",
        "MPL.BO": "MPL PLASTICS LTD.",
        "MRF.NS": "MRF Limited",
        "NILKAMAL.NS": "Nilkamal Limited",
        "NOBPOL.BO": "NOBLE POLYMERS LIMITED",
        "PANKAJPO.BO": "Pankaj Polymers Ltd",
        "PEARLPOLY.NS": "PEARL POLYMERS LIMITED",
        "PEARLPOLY.BO": "PEARL POLYMERS LTD.",
        "PETPLST.BO": "PET PLASTICS LTD.",
        "PITTILAM.NS": "Pitti Laminations Limited",
        "POLYLINK.BO": "Polylink Polymers ( India ) Limited",
        "PREMIERPOL.NS": "Premier Polyfilm Ltd.",
        "PRIMAPLA.BO": "Prima Plastics Ltd.",
        "PROMACT.BO": "Promact Plastics Limited",
        "RESPONIND.NS": "Responsive Industries Limited",
        "RISHIRUB.BO": "Rishiroop Rubber (International) Ltd.",
        "RUBBERPR.BO": "The Rubber Products Limited",
        "SHRJAGP.BO": "Shri Jagdamba Polymers Ltd.",
        "SIGNETIND.NS": "Signet Industries Limited",
        "SKIPLAS.BO": "SKIP PLASTICS LTD.",
        "SUPREMEIND.NS": "The Supreme Industries Limited",
        "SURYOPLA.BO": "SURYODAYA PLASTICS LTD.",
        "TAINWALCHM.NS": "Tainwala Chemicals and Plastics (India) Limited",
        "TEXMOPIPES.NS": "Texmo Pipes and Products Limited",
        "TIJARIA.NS": "Tijaria Polypipes Limited",
        "TINNARUBR.BO": "TINNA RUBBER AND INFRASTRUCTUR",
        "TIRTPLS.BO": "TIRTH PLASTIC LTD.",
        "TOKYOPLAST.NS": "Tokyo Plast International Limited",
        "TULSI.NS": "Tulsi Extrusions Limited",
        "TVSSRICHAK.NS": "TVS Srichakra",
        "UNQTYMI.BO": "Union Quality Plastics Limited",
        "USHMAPL.BO": "USHMA POLYMERS LTD.",
        "VAMSHIRU.BO": "Vamshi Rubber Limited",
        "VENTRON.BO": "VENTRON POLYMERS LTD.",
        "VIRPOLY.BO": "VIRGO POLYMERS (INDIA) LTD.",
        "WOPOLIN.BO": "WOPOLIN PLASTICS LTD."
    },

    "Scientific & Technical Instruments": {
        "BARTRONICS.NS": "Bartronics India Limited"
    },

    "Security & Protection Services": {
        "NITINFIRE.NS": "Nitin Fire Protection Industries Limited",
        "ZICOM.NS": "Zicom Electronic Security Systems Limited"
    },

    "Shipping": {
        "AARVEEDEN.BO": "AARVEE DENIMS & EXPORTS LTD.",
        "ADANIPORTS.BO": "ADANI PORTS AND SPECIAL ECONOM",
        "ADANIPORTS.NS": "Adani Ports and Special Economic Zone Limited",
        "ADANIPORTS6.BO": "ADANIPORTS6.BO",
        "AEGISCHEM.NS": "Aegis Logistics Limited",
        "AEGISLOG.BO": "Aegis Logistics Limited",
        "AGRMARI.BO": "AGRI-MARINE EXPORTS LTD.",
        "ALCARGOBBPH.BO": "ALLCARGOLO*",
        "ALLCARGO.BO": "Allcargo Logistics Limited",
        "APCL.BO": "Anjani Portland Cement Limited",
        "AQUA.BO": "AQUA LOGISTICS LTD",
        "ASINPET.BO": "Asian Petroproducts & Exports Limited",
        "ASISL.BO": "ASIS LOGISTICS LIMITED",
        "BHANDHOS.BO": "Bhandari Hosiery Exports Ltd.",
        "BRIPORT.BO": "Brilliant Portfolios Ltd.",
        "CEENIK.BO": "Ceenik Exports (India) Ltd.",
        "CHAMANSEQ.BO": "Chaman Lal Setia Exports Ltd.",
        "CHARMGR.BO": "CHARMINAR GRANITES EXPORTS LTD",
        "CHLOGIST.BO": "Chartered Logistics Ltd.",
        "CMAHENDRA-BZ.NS": "C.MAHENDRA EXPORTS LTD",
        "CMAHENDRA.BO": "C. MAHENDRA EXPORTS LTD.",
        "CMAHENDRA.NS": "C. Mahendra Exports Limited",
        "CORPOCO.BO": "Corporate Courier and Cargo Ltd",
        "DEVHARI.BO": "Devhari Exports (India) Limite",
        "DREDGECORP.NS": "Dredging Corporation of India Limited",
        "DUPONTS.BO": "DUPONT SPORTSWEAR LTD.",
        "DYNAMICP.BO": "Dynamic Portfolio Management & Services Ltd.",
        "ESSARPORT.NS": "ESSAR PORTS LIMITED",
        "ESSARSHPNG.NS": "ESSAR SHIPPING POR INR10",
        "ESSARSHPNG.BO": "ESSAR SHIPPING LTD.",
        "ESSARSHPNG.NS": "Essar Shipping Limited",
        "EUROASIA.BO": "EURO ASIA EXPORTS LTD.",
        "EUROTEXIND.BO": "EUROTEX INDUSTRIES & EXPORTS L",
        "GAEL.NS": "GUJARAT AMBUJA EXPORTS LIMITED",
        "GAEL.BO": "Gujarat Ambuja Exports Limited",
        "GALAGEX.BO": "GALAXY AGRICO EXPORTS LTD.",
        "GESHIP.BO": "The Great Eastern Shipping Company Limited",
        "GESHIP.NS": "The Great Eastern Shipping Company Limited",
        "GLOBOFFS.NS": "Global Offshore Services Limited",
        "GOKEX.BO": "GOKALDAS EXPORTS LTD.",
        "GPPL.BO": "GUJARAT PIPAVAV PORT LTD.",
        "GPPL.NS": "Gujarat Pipavav Port Limited",
        "HARIAEXPO.BO": "HARIA EXPORTS LTD.",
        "HBPOR.BO": "HB Portfolio Limited",
        "IDFCEOS1DD.BO": "IDFC EQUITY OPPORTUNITY- SERIE",
        "IDFCEOS1RD.BO": "IDFC EQUITY OPPORTUNITY- SERIE",
        "IL&FSTRAN.NS": "IL&FS Transportation Networks Limited",
        "IL&FSTRANS.BO": "IL&FS TRANSPORTATION NETWORKS",
        "INTRLNK.BO": "INTERLINK EXPORTS LTD.",
        "INTRUBI.BO": "INTEGRATED RUBIAN EXPORTS LTD.",
        "JJEXPO.BO": "JJ Exporters Ltd.",
        "KEMROCK.BO": "KEMROCK INDUSTRIES & EXPORTS L",
        "KLTHRAE.BO": "KOLUTHARA EXPORTS LTD.",
        "KNIWE.BO": "KNITWORTH EXPORTS LTD.",
        "MACINTR.BO": "MACRO (INTERNATIONAL) EXPORTS",
        "MAGNA.BO": "Magna Industries And Exports Ltd.",
        "MIDEASTP.BO": "Mideast Portfolio Management Limited",
        "MRNCRGO.BO": "MARINE CARGO COMPANY LTD.",
        "NAGREEKEXP.NS": "NAGREEKA EXPORTS INR5",
        "NAGREEKEXP.BO": "NAGREEKA EXPORTS LTD.",
        "NAMASTEXP.BO": "NAMASTE EXPORTS LTD.",
        "NATUSTO.BO": "NATURAL STONE EXPORTS LTD.",
        "NEPTEXP.BO": "NEPTUNE EXPORTS LTD.",
        "ORBTEXP.NS": "ORBIT EXPORTS LTD INR10",
        "ORBTEXP.BO": "Orbit Exports Ltd.",
        "ORINEXP.BO": "ORIND EXPORTS LTD.",
        "PATINTLOG.BO": "Patel Integrated Logistics Limited",
        "POLYSPIN.BO": "Polyspin Exports Ltd.",
        "PROGRESV.BO": "Progressive Extractions & Exports Limited",
        "RAJESHEXPO.NS": "RAJESH EXPORTS INR1",
        "RAJESHEXPO.BO": "RAJESH EXPORTS LTD.",
        "RELDIVOPP.NS": "R*Shares Dividend Opportunities ETF",
        "ROXY.BO": "ROXY EXPORTS LIMITED",
        "RTEXPO.BO": "RT Exports Ltd.",
        "SAKUMA.BO": "SAKUMA EXPORTS LTD.",
        "SANEX.BO": "SANTOGEN EXPORTS LTD.",
        "SATYA.BO": "SATYA MINERS & TRANSPORTERS LT",
        "SCI.BO": "The Shipping Corporation of India Limited",
        "SCI.NS": "The Shipping Corporation of India Limited",
        "SEAMECLTD.NS": "Seamec Limited",
        "SGLOBEX.BO": "SG GLOBAL EXPORTS LTD.",
        "SHIAE.BO": "SHIVAM APPERALS EXPORT LTD.",
        "SHREYAS.BO": "SHREYAS SHIPPING & LOGISTICS L",
        "SHREYAS.NS": "Shreyas Shipping and Logistics Limited",
        "SICAL.BO": "Sical Logistics Ltd.",
        "SIVI.BO": "SIDDHI VINAYAK SHIPPING CORPOR",
        "SKMEGGPROD.BO": "SKM EGG PRODUCTS EXPORT (INDIA",
        "SKSLOGLTD.BO": "Shahi Shipping Limited",
        "SNOWMAN.NS": "SNOWMAN LOGISTICS INR10",
        "SNOWMAN.BO": "SNOWMAN LOGISTICS LTD",
        "SPORTKING.BO": "Sportking India Ltd.",
        "SRTRANSFIN.NS": "SHRIRAM TRANSPORT INR10",
        "SUBHLTR.BO": "SUBHLAXMI EXPORTS LTD.",
        "SUNDYEX.BO": "Sunday Exports Ltd",
        "SUNGRAN.BO": "SUN GRANITE EXPORT LIMITED",
        "SVRNAQU.BO": "SUVARNA AQUA FARM & EXPORTS LT",
        "TCI.BO": "Transport Corp. of India Ltd.",
        "THPAPEX.BO": "THAPAR EXPORTS LTD.",
        "TIGERLOGS.BO": "TIGER LOGISTICS (INDIA) LTD",
        "TOWELIN.BO": "TOWELS INDIA EXPORTS LTD.",
        "UNIPORT.BO": "UNIPORT COMPUTERS LTD.",
        "UNRYLMA.BO": "Uniroyal Marine Exports Ltd.",
        "VARUNSHIP-BZ.NS": "VARUN SHIPPING INR10",
        "VARUNSHIP.BO": "Varun Shipping Co. Ltd.",
        "VARUNSHIP.NS": "Varun Shipping Co. Ltd.",
        "VISHALEXPO.BO": "VISHAL EXPORTS OVERSEAS LTD.",
        "VRLLOG.NS": "VRL LOGISTICS LTD INR10",
        "VRLLOG.BO": "VRL Logistics Limited",
        "WEALTH-SM.NS": "WEALTH FIRST PORTF INR10",
        "WWLEATH.BO": "Worldwide Leather Exports Limited",
        "YORKEXP.BO": "YORK EXPORTS LTD.",
        "ZENITHEXPO.NS": "ZENITH EXPORTS LTD INR10",
        "ZENITHEXPO.BO": "ZENITH EXPORTS LTD."
    },

    "Specialty Chemicals": {
        "AARTIIND.NS": "Aarti Industries Limited",
        "AGARIND.NS": "Agarwal Industrial Corporation Ltd.",
        "AKZOINDIA.NS": "Akzo Nobel India Limited",
        "ALKALI.NS": "Alkali Metals Limited",
        "ALKYLAMINE.NS": "Alkyl Amines Chemicals Limited",
        "ASIANPAINT.NS": "Asian Paints Limited",
        "AVTNPL.NS": "AVT Natural Products Limited",
        "BALAMINES.NS": "Balaji Amines Limited",
        "BERGEPAINT.NS": "Berger Paints India Limited",
        "BODALCHEM.NS": "Bodal Chemicals Limited",
        "CASTROLIND.NS": "Castrol India Limited",
        "CHEMFALKAL.NS": "Chemfab Alkalis Limited",
        "CHROMATIC.NS": "Chromatic India Limited",
        "CLNINDIA.NS": "Clariant Chemicals (India) Limited",
        "EXCELINDUS.NS": "Excel Industries Limited",
        "GOACARBON.NS": "Goa Carbon Limited",
        "IGPL.NS": "I G Petrochemicals Limited",
        "IVP.NS": "IVP Limited",
        "JAYAGROGN.NS": "Jayant Agro-Organics Limited",
        "JINDALPOLY.NS": "Jindal Poly Films Limited",
        "KANSAINER.NS": "Kansai Nerolac Paints Limited",
        "KIRIINDUS.NS": "Kiri Industries Limited",
        "LINDEINDIA.NS": "Linde India Limited",
        "OMKARCHEM.NS": "Omkar Speciality Chemicals Limited",
        "ORIENTABRA.NS": "Orient Abrasives Limited",
        "PIDILITIND.NS": "Pidilite Industries Limited",
        "PLASTIBLEN.NS": "Plastiblends India Ltd.",
        "SHRIASTER.NS": "Shri Aster Silicates Limited",
        "SOTL.NS": "Savita Oil Technologies Limited",
        "SUDARSCHEM.NS": "Sudarshan Chemical Industries Limited",
        "TIRUMALCHM.NS": "Thirumalai Chemicals Limited",
        "VIKASECO.NS": "Vikas EcoTech Limited",
        "VINYLINDIA.NS": "Vinyl Chemicals India Ltd.",
        "VISHNU.NS": "Vishnu Chemicals Limited",
        "VIVIMEDLAB.NS": "Vivimed Labs Limited",
        "XPROINDIA.NS": "Xpro India Limited"
    },

    "Specialty Retail, Other": {
        "ARCHIES.NS": "Archies Limited"
    },

    "Staffing & Outsourcing Services": {
        "HGS.NS": "Hinduja Global Solutions Limited",
        "TEAMLEASE.NS": "TeamLease Services Limited"
    },

    "Steel & Iron": {
        "$USIRO52.BO": "USHA IRON &F",
        "ADHUNIK.NS": "Adhunik Metaliks Limited",
        "AHMDSTE.BO": "Ahmedabad Steelcraft Ltd.",
        "AMLSTEEL-BE.NS": "AMLSTEEL-BE.NS",
        "ANILSPL.BO": "Anil Special Steel Industries Ltd.",
        "ANKITMETAL.NS": "Ankit Metal & Power Limited",
        "APLAPOLLO.NS": "APL Apollo Tubes Limited",
        "ASHSI.BO": "Ashirwad Steels & Industries Ltd.",
        "BAJAJST.BO": "Bajaj Steel Industries Ltd.",
        "BEDMUTHA.NS": "Bedmutha Industries Limited",
        "BEEKAY.BO": "Beekay Steel Industries Ltd.",
        "BELLARYS.BO": "BELLARY STEELS & ALLOYS LTD.",
        "BENGALS.BO": "BENGAL STEEL INDUSTRIES LTD.",
        "BHARATWIRE.NS": "Bharat Wire Ropes Limited",
        "BHUSANSTL.NS": "BHUSHAN STEEL LIMITED",
        "BHUSANSTL.BO": "BHUSHAN STEEL LTD.",
        "BHUSANSTL.NS": "Bhushan Steel Limited",
        "BHUWALST.BO": "Bhuwalka Steel Industries Limited",
        "BIHSPONG.BO": "Bihar Sponge Iron Ltd.",
        "CHASBRT.BO": "CHASE BRIGHT STEEL LTD.",
        "DASL.BO": "Deepti Alloy Steel Limited",
        "DINIRST.BO": "DINA IRON & STEEL LTD.",
        "ECSTSTL.BO": "Eastcoast Steel Limited",
        "ELECTCAST.BO": "ELECTROSTEEL CASTINGS LTD.",
        "ENSSI.BO": "Ensa Steel Industries Ltd.",
        "ESL.NS": "ELECTROSTEEL STEELS LIMITED",
        "ESL.BO": "ELECTROSTEEL STEELS LTD.",
        "ESL.NS": "Electrosteel Steels Limited",
        "FACORSTE.BO": "Facor Steels Ltd.",
        "GAL.NS": "Gyscoal Alloys Limited",
        "GALLANTT.NS": "Gallantt Metal Limited",
        "GALLISPAT.NS": "Gallantt Ispat Limited",
        "GANGOTRI.BO": "Gangotri Iron & Steel Co., Ltd.",
        "GHANS.BO": "GHANSHYAM STEEL WORKS LTD.",
        "GISL.BO": "GANGOTRI IRON & STEEL COMPANY",
        "GOPAIST.BO": "Gopal Iron & Steels Company Gujarat Ltd",
        "GPIL.NS": "Godawari Power & Ispat Limited",
        "GRHMFRT-B.BO": "GRAHAM FIRTH STEEL PRODUCTS LT",
        "HARSTEEL.BO": "HARYANA STEEL & ALLOYS LTD.",
        "IBRIGST.BO": "INDIAN BRIGHT STEEL CO.LTD.",
        "ICVLSTEELS.BO": "SUPREMEX SHINE STEELS LTD",
        "IMFA.NS": "Indian Metals and Ferro Alloys Limited",
        "INDCTST.BO": "Inducto Steels Limited",
        "INERTIAST.BO": "INERTIA STEEL LTD.",
        "ISMTLTD.NS": "ISMT Limited",
        "ISWL.BO": "India Steel Works Limited",
        "JAIBALAJI.NS": "Jai Balaji Industries Limited",
        "JAYNECOIND.NS": "Jayaswal Neco Industries Limited",
        "JINDALSAW.NS": "Jindal Saw Limited",
        "JINDALSTEL.NS": "JINDAL STEEL & PWR INR1.00",
        "JINDALSTEL.NS": "Jindal Steel & Power Limited",
        "JSL.NS": "Jindal Stainless Limited",
        "JSLHISAR.NS": "Jindal Stainless (Hisar) Limited",
        "JSWSTEEL-P1.NS": "JSW STEEL LTD INR10 10% CUM RED",
        "JSWSTEEL-P2.NS": "JSW STEEL LTD 0.01% PRF 15/03/1",
        "JSWSTEEL.BO": "JSW STEEL LTD.",
        "JSWSTEEL.NS": "JSW Steel Limited",
        "JSWSTEEL6.BO": "JSWSTEEL6.BO",
        "KAMDHENU.NS": "Kamdhenu Limited",
        "KANSHST.BO": "Kanishk Steel Industries Ltd.",
        "KSL.NS": "KALYANI STEELS LIMITED",
        "KSL.BO": "KALYANI STEELS LTD.",
        "KSL.NS": "Kalyani Steels Limited",
        "KUSIS.BO": "KUSUM IRON & STEEL LTD.",
        "MAHASTEEL.BO": "Mahamaya Steel Industries Ltd.",
        "MAHSEAMLES.NS": "Maharashtra Seamless Limited",
        "MAITHANALL.NS": "Maithan Alloys Limited",
        "MALHOST.BO": "MALHOTRA STEEL INDUSTRIES LTD.",
        "MALVI.BO": "MALVIKA STEEL LTD.",
        "MANAKSTEEL-BE.NS": "Manaksia Steels Ltd",
        "MANAKSTEEL.NS": "MANAKSIA STEELS LT INR1",
        "MANAKSTEEL.NS": "MANAKSIA STEELS LT INR1",
        "MANAKSTELTD.BO": "Manaksia Steels Limited",
        "MANINDS.NS": "Man Industries (India) Limited",
        "MDRNSTL.BO": "Modern Steels Ltd.",
        "MEENST.BO": "MEENAKSHI STEEL INDUSTRIES LTD",
        "MONNETISPA.NS": "Monnet Ispat and Energy Limited",
        "MRMGAST.BO": "MARMAGOA STEELS LTD.",
        "MSPL.NS": "MSP Steel & Power Limited",
        "MUKANDLTD.NS": "Mukand Limited",
        "MUKESTL.BO": "Mukesh Steels Ltd",
        "NATNLSTEEL-BE.NS": "NATIONAL STEEL & AGRO IND",
        "NATNLSTEEL.NS": "NATIONAL STEEL & A INR10",
        "NATNLSTEEL.BO": "NATIONAL STEEL & AGRO INDUSTRI",
        "NATNLSTEEL.NS": "National Steel and Agro Industries Limited",
        "NMDC.NS": "NMDC Limited",
        "NOVIS.BO": "Nova Iron & Steel Ltd.",
        "OISL.NS": "OCL IRON AND STEEL LIMITED",
        "OISL.BO": "OCL IRON AND STEEL LTD.",
        "OISL.NS": "OCL Iron & Steel Limited",
        "ORISSASP.BO": "Orissa Sponge Iron And Steel Limited",
        "PANCHMAHQ.BO": "Panchmahal Steels, Ltd.",
        "PENIND.NS": "Pennar Industries Limited",
        "PITTSIRON.BO": "PITTSBURGH IRON & STEELS LTD.",
        "PIYUSHT.BO": "PIYUSH STEELS LTD.",
        "POTENTIAL.BO": "BEST STEEL LOGISTICS LTD",
        "PRAKASH.NS": "Prakash Industries Limited",
        "PRAKASHSTL.NS": "PRAKASH STEELAGE LIMITED",
        "PRAKASHSTL.BO": "PRAKASH STEELAGE LTD.",
        "PRAKASHSTL.NS": "Prakash Steelage Limited",
        "PRATRAJ.BO": "PARTAP RAJASTHAN SPECIAL STEEL",
        "PRSTEEL.BO": "PROGRESSIVE STEELS (INDIA) LTD",
        "RAMASTEEL-BE.NS": "Rama Steel Tubes Limited",
        "RAMASTEEL.NS": "RAMA STEEL TUBES INR5",
        "RAMASTEEL.BO": "Rama Steel Tubes Limited",
        "RAMASTEEL.NS": "Rama Steel Tubes Limited",
        "RAMSARUP.NS": "Ramsarup Industries Limited",
        "RATNAMANI.NS": "Ratnamani Metals & Tubes Limited",
        "RISHDIGA.BO": "Rishabh Digha Steel & Allied Products Ltd.",
        "RMGALLOY.BO": "RMG ALLOY STEEL LIMITED",
        "RMISTEL.BO": "RMI STEELS LTD.",
        "SAIL.BO": "Steel Authority of India Limited",
        "SAIL.NS": "Steel Authority of India Limited",
        "SALSTEEL.BO": "S.A.L. Steel Limited",
        "SALSTEEL.NS": "S.A.L. Steel Limited",
        "SANDUMA.BO": "The Sandur Manganese & Iron Ores Limited",
        "SARDAEN.NS": "Sarda Energy & Minerals Limited",
        "SATHAISPAT.NS": "Sathavahana Ispat Limited",
        "SCANSTL.BO": "Scan Steels Limited",
        "SHAHALLOYS.NS": "Shah Alloys Limited",
        "SIRHIND.BO": "SIRHIND STEEL LTD.",
        "SMPL.NS": "Splendid Metal Products Limited",
        "SPSL.BO": "Shree Precoated Steels Limited",
        "SRYSTLT.BO": "SRIYANSH STEEL LTD.",
        "SSWL.BO": "STEEL STRIPS WHEELS LTD.",
        "SSWRL.BO": "Shree Steel Wire Ropes Ltd.",
        "STEELCAS.BO": "Steelcast Ltd",
        "STEELCO.BO": "Steelco Gujarat Ltd.",
        "STEELTUBES.BO": "STEEL TUBES OF INDIA LTD.",
        "STEELXIND.BO": "Steel Exchange India Ltd.",
        "STRIPMT.BO": "STEEL STRIPS LTD.",
        "SUJANAUNI.NS": "Sujana Universal Industries Limited",
        "SUNFLAG.BO": "SUNFLAG IRON & STEEL CO.LTD.",
        "SUNFLAG.NS": "Sunflag Iron And Steel Company Limited",
        "SUPERFORGE.BO": "SUPER FORGINGS & STEELS LTD.",
        "SURANAIND.NS": "Surana Industries Limited",
        "SURYAROSNI.NS": "Surya Roshni Limited",
        "SWETAST.BO": "SWEATAMBER STEEL LTD.",
        "TATAMETALI.NS": "Tata Metaliks Limited",
        "TATASPONGE.NS": "TATA SPONGE IRON INR10",
        "TATASPONGE.BO": "Tata Sponge Iron Limited",
        "TATASPONGE.NS": "Tata Sponge Iron Limited",
        "TATASTEEL.NS": "TATA STEEL LIMITED",
        "TATASTEEL.BO": "TATA STEEL LTD.",
        "TATASTEEL.NS": "Tata Steel Limited",
        "TINPLATE.NS": "The Tinplate Company Of India Limited",
        "TNSTLTU.BO": "Tamilnadu Steel Tubes Ltd.",
        "USHAMART.NS": "Usha Martin Limited",
        "UTTAMSTL.BO": "UTTAM GALVA STEELS LTD.",
        "UTTAMSTL.NS": "Uttam Galva Steels Limited",
        "UTTAMVALUE.NS": "UTTAM VALUE STEELS INR1",
        "UTTAMVALUE.BO": "UTTAM VALUE STEELS LTD.",
        "UTTAMVALUE.NS": "Uttam Value Steels Limited",
        "VALLABHSQ.BO": "Vallabh Steels Limited",
        "VASWANI.NS": "Vaswani Industries Limited",
        "VIDIRMT.BO": "VIDARBHA IRON & STEEL CORPORAT",
        "VISASTEEL.BO": "VISA Steel Ltd.",
        "VISASTEEL.NS": "VISA Steel Limited",
        "VISHWAST.BO": "VISHWAS STEELS LTD.",
        "VSSL.NS": "VARDHMAN SPECIAL STEELS LIMITED",
        "VSSL.BO": "VARDHMAN SPECIAL STEELS LTD.",
        "VSSL.NS": "Vardhman Special Steels Limited",
        "WELCORP.NS": "Welspun Corp Limited",
        "ZPRBHSTE.BO": "PRABHU STEEL INDUSTRIES LTD.",
        "ZWELCAST.BO": "Welcast Steels Ltd."
    },

    "Technical & System Software": {
        "8KMILES.NS": "8K Miles Software Services Limited",
        "BGLOBAL.NS": "Bharatiya Global Infomedia Limited",
        "CALSOFT.NS": "California Software Company Limited",
        "FINANTECH.NS": "63 Moons Technologies Limited",
        "ICSA.NS": "ICSA (India) Limited",
        "KERNEX.NS": "Kernex Microsystems (India) Limited",
        "MEGASOFT.NS": "Megasoft Limited",
        "RSSOFTWARE.NS": "R. S. Software (India) Limited",
        "SASKEN.NS": "Sasken Technologies Limited",
        "SQSBFSI.NS": "SQS India BFSI Limited",
        "SUBEX.NS": "Subex Limited",
        "TANLA.NS": "Tanla Solutions Limited",
        "TATAELXSI.NS": "Tata Elxsi Limited",
        "TRIGYN.NS": "Trigyn Technologies Limited",
        "VAKRANGEE.NS": "Vakrangee Limited",
        "ZYLOG.NS": "Zylog Systems Limited"
    },

    "Textile - Apparel Clothing": {
        "ABFRL.BO": "Aditya Birla Fashion and Retai",
        "ABFRL.NS": "Aditya Birla Fashion and Retail Limited",
        "AIFL.BO": "ASHAPURA INTIMATES FASHION LTD",
        "AIFL.NS": "Ashapura Intimates Fashion Limited",
        "AMSONS.BO": "Amsons Apparels Limited",
        "ANSHUS.BO": "ANSHUS CLOTHING LTD.",
        "BANG.NS": "Bang Overseas Limited",
        "BELLACASA.BO": "Bella Casa Fashion & Retail Li",
        "BRFL.BO": "Bombay Rayon Fashion Limited",
        "BRFL.NS": "Bombay Rayon Fashions Limited",
        "CANTABIL.NS": "Cantabil Retail India Limited",
        "CELEBRITY.NS": "CELEBRITY FASHIONS INR10",
        "CELEBRITY.BO": "Celebrity Fashions Limited",
        "CELEBRITY.NS": "Celebrity Fashions Limited",
        "ELAND.NS": "E-LAND APPAREL LTD INR10",
        "ELAND.BO": "E-Land Apparel Limited",
        "EUROLED.BO": "Euro Leder Fashion Ltd.",
        "FILATFASH.BO": "Filatex Fashions Limited",
        "FLFL.BO": "FUTURE LIFESTYLE FASHIONS LTD",
        "FRONTBUSS.BO": "Inanna Fashion and Trends Limited",
        "GIVO.BO": "Meyer Apparel Limited",
        "GOKEX.NS": "Gokaldas Exports Limited",
        "HARIAAPL.BO": "HARIA APPARELS LTD",
        "INDIANCARD.BO": "INDIAN CARD CLOTHING CO.LTD.",
        "INDTERRAIN.BO": "INDIAN TERRAIN FASHIONS LTD.",
        "INDTERRAIN.NS": "Indian Terrain Fashions Limited",
        "INTEGRA-BE.NS": "INTEGRA GARMENTS A INR3",
        "INTEGRA.NS": "INTEGRA GARMENTS A INR3",
        "INTEGRA.NS": "Integra Garments and Textiles Limited",
        "KAMADGIRI.BO": "KAMADGIRI FASHION LTD.",
        "KITEX.NS": "KITEX GARMENTS LIMITED",
        "KITEX.BO": "KITEX GARMENTS LTD.",
        "KITEX.NS": "Kitex Garments Limited",
        "KKCL.BO": "Kewal Kiran Clothing Limited",
        "KKCL.NS": "Kewal Kiran Clothing Limited",
        "KPRMILL.NS": "K.P.R. Mill Limited",
        "LOVABLE.NS": "Lovable Lingerie Limited",
        "LUXIND.NS": "Lux Industries Limited",
        "MANDHANA.NS": "Mandhana Industries Limited",
        "MAXWELL.BO": "VIP CLOTHING LTD",
        "MAXWELL.NS": "VIP Clothing Limited",
        "MOMAI-SM.NS": "MOMAI APPARELS LTD INR10",
        "MONTECARLO.BO": "Monte Carlo Fashions Limited",
        "MONTECARLO.NS": "Monte Carlo Fashions Limited",
        "OXEMBAP.BO": "OXEMBERG APPARELS LTD.",
        "PAGEIND.NS": "Page Industries Limited",
        "PDSMFL.BO": "PDS MULTINATIONAL FASHIONS LIM",
        "PDSMFL.NS": "PDS Multinational Fashions Limited",
        "PFRL.NS": "Aditya Birla Fashion and Retail Limited",
        "PGIL.NS": "Pearl Global Industries Limited",
        "PROVOGE.NS": "Provogue (India) Limited",
        "RUPA.NS": "Rupa & Company Limited",
        "SAMTEX.BO": "Samtex Fashions Ltd.",
        "SELMCL.NS": "SEL Manufacturing Company Limited",
        "SIDDHEGA.BO": "SIDDHESWARI GARMENTS LTD.",
        "SPICEISL.BO": "Spice Islands Apparels Ltd.",
        "SPLIL.NS": "SPL Industries Limited",
        "SUDAR.NS": "Sudar Industries Limited",
        "THOMASCOTT.NS": "Thomas Scott (India) Limited",
        "ZODIACLOTH.NS": "ZODIAC CLOTHING COMPANY LIMITED",
        "ZODIACLOTH.BO": "ZODIAC CLOTHING CO.LTD.",
        "ZODIACLOTH.NS": "Zodiac Clothing Company Limited"
    },

    "Textile - Apparel Footwear & Accessories": {
        "BANARBEADS.NS": "Banaras Beads Limited",
        "BATAINDIA.NS": "Bata India Limited",
        "BIL.NS": "Bhartiya International Limited",
        "LIBERTSHOE.NS": "Liberty Shoes Limited",
        "MIRZAINT.NS": "Mirza International Limited",
        "RELAXO.NS": "Relaxo Footwears Limited",
        "SREEL.NS": "Sreeleathers Limited",
        "SUPERHOUSE.NS": "Superhouse Limited",
        "VIPIND.NS": "VIP Industries Limited"
    },

    "Textile Industrial": {
        "AANANDALAK.BO": "Aananda Lakshmi Spinning Mills",
        "AARVEEDEN.NS": "Aarvee Denims and Exports Limited",
        "ACIL.BO": "ACIL Cotton Industries Ltd",
        "ADINATH.BO": "Adinath Textiles Ltd",
        "AICHAMP.NS": "AI Champdany Industries Limited",
        "ALOKTEXT.NS": "Alok Industries Limited",
        "ALPSINDUS.NS": "Alps Industries Limited",
        "ALSTONE.BO": "Alstone Textiles (India) Ltd",
        "AMARJOTHI.BO": "AMARJOTHI SPINNING MILLS LTD.",
        "AMBIKCO.BO": "Ambika Cotton Mills Ltd.",
        "AMBIKCO.NS": "Ambika Cotton Mills Limited",
        "ARROWTEX.NS": "ARROW TEXTILES LTD INR10",
        "ARROWTEX.BO": "Arrow Textiles Ltd.",
        "ARROWTEX.NS": "Arrow Textiles Limited",
        "ARVIND.NS": "Arvind Limited",
        "ASHIMASYN.NS": "Ashima Limited",
        "ASHNOOR.BO": "Ashnoor Textile Mills Ltd.",
        "ASIL.NS": "AMIT SPINNING IND INR5.00",
        "ASIL.BO": "AMIT SPINNING INDUSTRIES LTD.",
        "ASIL.NS": "Amit Spinning Industries Limited",
        "AYMSYNTEX.NS": "AYM Syntex Limited",
        "BAFNASP.BO": "BAFNA SPINNING MILLS & EXPORTS",
        "BANSWRAS.NS": "Banswara Syntex Limited",
        "BASML.BO": "BANNARI AMMAN SPINNING MILLS L",
        "BASML.NS": "Bannari Amman Spinning Mills Limited",
        "BENGALT.BO": "Bengal Tea & Fabrics Ltd.",
        "BHAGCOT.BO": "BHAGWATI COTTONS LTD.",
        "BHATEXT.BO": "BHARAT TEXTILES & PROOFING IND",
        "BIJLTEX.BO": "BIJLEE TEXTILES LTD.",
        "BIRLACOT.NS": "Birla Cotsyn (India) Limited",
        "BOMDYEING.NS": "The Bombay Dyeing and Manufacturing Company Limited",
        "BSL.NS": "BSL Limited",
        "CENTENKA.NS": "Century Enka Limited",
        "CENTURYTEX.BO": "Century Textiles and Industries Limited",
        "CHANDNI.BO": "CHANDNI TEXTILES ENGINEERING I",
        "CITIZYN.BO": "Citizen Yarns Limited",
        "CNOVAPETRO.NS": "CIL Nova Petrochemicals Limited",
        "CTCOTTON.BO": "CT COTTON YARN LTD.",
        "DCM.NS": "DCM Limited",
        "DHANFAB.BO": "Dhanlaxmi Fabrics Ltd.",
        "DHARTEX.BO": "DHAR TEXTILE MILLS LTD.",
        "DIVINUS.BO": "DIVINUS FABRICS LTD",
        "DONEAR.NS": "Donear Industries Limited",
        "EASTSILK.NS": "Eastern Silk Industries Limited",
        "ELAND.NS": "E-Land Apparel Limited",
        "EUROTEXIND.NS": "Eurotex Industries and Exports Limited",
        "EVERTEX.BO": "EVERGREEN TEXTILES LIMITED",
        "FILATEX.NS": "Filatex India Limited",
        "FIRSTWIN.NS": "First Winner Industries Limited",
        "FLORATX.BO": "Flora Textiles Ltd",
        "GANGOTRI-BE.NS": "GANGOTRI TEXTILE INR5(POST SUBD",
        "GANGOTRI.NS": "GANGOTRI TEXTILE INR5(POST SUBD",
        "GANGOTRI.NS": "Gangotri Textiles Limited",
        "GARDENSILK.NS": "Garden Silk Mills Limited",
        "GARWALLROP.NS": "Garware-Wall Ropes Limited",
        "GILLANDERS.NS": "Gillanders Arbuthnot and Company Limited",
        "GINNIFILA.NS": "Ginni Filaments Limited",
        "GNDHISP.BO": "GANDHIDHAM SPINNING & MANUFACT",
        "GOKAKTEX.BO": "Gokak Textiles Ltd.",
        "GOLDTXT.BO": "GOLDWON TEXTILES LTD.",
        "GREAVESCOT.NS": "GREAVES COTTON LIMITED",
        "GREAVESCOT.BO": "GREAVES COTTON LTD.",
        "GTNTEX.NS": "GTN TEXTILES INR10",
        "GTNTEX.BO": "GTN Textiles Ltd.",
        "GTNTEX.NS": "GTN Textiles Limited",
        "HANILERA.BO": "HANIL ERA TEXTILES LTD.",
        "HANUNG.BO": "Hanung Toys and Textiles Limited",
        "HANUNG.NS": "Hanung Toys and Textiles Limited",
        "HIMATSEIDE.NS": "Himatsingka Seide Limited",
        "HINDSYNTEX.NS": "Hind Syntex Limited",
        "HISARSP.BO": "Hisar Spinning Mills Ltd.",
        "HITESTX.BO": "HITESH TEXTILE MILLS LTD.",
        "HPCOTTON.BO": "HP Cotton Textile Mills Ltd.",
        "ICIL.NS": "Indo Count Industries Limited",
        "INDIANCARD.NS": "The Indian Card Clothing Company Limited",
        "INDORAMA.NS": "Indo Rama Synthetics (India) Limited",
        "INTEGRA.BO": "INTEGRA GARMENTS AND TEXTILES",
        "JAGJANANI.BO": "Jagjanani Textiles Ltd.",
        "JAMSHRI.BO": "The Jamshri Ranjitsinghji Spinning and Weaving Mills Company Limited",
        "JAYBFAB.BO": "JAYBHARAT FABRICS MILLS LTD.",
        "JAYTEX.BO": "Jaybharat Textiles And Real Estate Limited",
        "JBFIND.NS": "JBF Industries Limited",
        "JINDCOT.NS": "Jindal Cotex Limited",
        "JINDWORLD.NS": "Jindal Worldwide Limited",
        "JUNCTION.BO": "Junction Fabrics and Apparels",
        "KAKTEX.BO": "Kakatiya Textiles Ltd.",
        "KALLAM.BO": "Kallam Spinning Mills Ltd.",
        "KANDAGIRI.BO": "KANDAGIRI SPINNING MILLS LTD.",
        "KATRSPG.BO": "Katare Spinning Mills Ltd.",
        "KCTXL-B1.BO": "K.C.TEXTILES LTD.",
        "KFL.BO": "KAVITA FABRICS LTD.",
        "KHTRFIB.BO": "Khator Fibre & Fabrics Limited",
        "KRISHFAB.BO": "KRISHANA FABRICS LIMITED",
        "LAMBODHARA.NS": "LAMBODHARA TEXTILE INR5",
        "LAMBODHARA.BO": "Lambodhara Textiles Ltd",
        "LAMBODHARA.NS": "Lambodhara Textiles Limited",
        "LDTXL.BO": "L.D.TEXTILE INDUSTRIES LTD.",
        "LOYALTEX.BO": "Loyal Textile Mills Limited",
        "MALWACOTT-BE.NS": "MALWA COTTON SPG. MILLS L",
        "MALWACOTT.BO": "MALWA COTTON SPINNING MILLS LT",
        "MALWACOTT.NS": "Malwa Cotton Spinning Mills Limited",
        "MARALOVER.NS": "Maral Overseas Limited",
        "MAYURUNIQ.NS": "Mayur Uniquoters Limited",
        "MINAXI.BO": "Minaxi Textiles Ltd.",
        "MKDOTEX.BO": "MIKADO TEXTILE INDUSTRIES LTD.",
        "MOHITIND.NS": "Mohit Industries Limited",
        "MORARJEE.NS": "MORARJEE TEXTILES INR7",
        "MORARJEE.BO": "MORARJEE TEXTILES LTD.",
        "MORARJEE.NS": "Morarjee Textiles Limited",
        "NAGREEKEXP.NS": "Nagreeka Exports Limited",
        "NAHARINDUS.NS": "Nahar Industrial Enterprises Limited",
        "NAHARSPING.BO": "NAHAR SPINNING MILLS LTD.",
        "NAHARSPING.NS": "Nahar Spinning Mills Ltd",
        "NAKODA.NS": "Nakoda Limited",
        "NDL.NS": "Nandan Denim Limited",
        "NEPCTEX.BO": "NEPC TEXTILES LTD.",
        "NITINSPIN.NS": "Nitin Spinners Ltd.",
        "NIWASSP.BO": "NIWAS SPINNING MILLS LTD.",
        "OASISTEX.BO": "OASIS TEXTILES LTD.",
        "ORBTEXP.NS": "Orbit Exports Limited",
        "OSSWM.BO": "Oswal Spinning and Weaving Mills Limited",
        "OSWAYRN.BO": "Oswal Yarns Ltd.",
        "PADAMCO.BO": "Padam Cotton Yarns Limited",
        "PARASPETRO.NS": "Paras Petrofils Ltd",
        "PASARI.BO": "Pasari Spinning Mills Ltd",
        "PASUSPG.BO": "Pasupati Spinning & Weaving Mills Limited",
        "PATSPINLTD.NS": "Patspin India Limited",
        "PERSCAR.BO": "PERSIAN CARPET & TEXTILES LTD.",
        "PIONEEREMB.NS": "Pioneer Embroideries Limited",
        "PRADIP.NS": "Pradip Overseas Limited",
        "PRANAVSP.BO": "Pranavaditya Spinning Mills Limited",
        "PRECOT.NS": "Precot Meridian Limited",
        "RADHIKAS.BO": "RADHIKA SPINNING MILLS LTD.",
        "RAIREKMOH.NS": "The Rai Saheb Rekhchand Mohota Spinning & Weaving Mills Ltd.",
        "RAJRAYON.NS": "Raj Rayon Industries Limited",
        "RAJVIR.NS": "Rajvir Industries Limited",
        "RAVISPN.BO": "RAVI SPINNING LTD.",
        "RAYMOND.NS": "Raymond Limited",
        "RIBATEX.BO": "Riba Textiles Limited",
        "RISHYRN.BO": "Rishab Special Yarns Limited",
        "ROSETEX.BO": "ROSEKAMAL TEXTILES LTD.",
        "RSLTEXTIL.BO": "RSL TEXTILES (INDIA) LTD.",
        "RSWM.NS": "RSWM Limited",
        "RUBYMILLS.NS": "The Ruby Mills Limited",
        "RUNEECHA.BO": "RUNEECHA TEXTILES LTD.",
        "SAJJNT.BO": "SAJJAN TEXTILES MILLS LTD.",
        "SALEMTX.BO": "SALEM TEXTILES LTD.",
        "SALONACOT.NS": "Salona Cotspin Limited",
        "SAMBANDAM.BO": "SAMBANDAM SPINNING MILLS LTD.",
        "SAMBANDAM.NS": "Sambandam Spinning Mills Ltd.",
        "SANGAMIND.NS": "Sangam (India) Limited",
        "SARLAPOLY.NS": "Sarla Performance Fibers Limited",
        "SBFL.BO": "Shree Bhavya Fabrics Limited",
        "SEASONST.BO": "Seasons Textiles Limited",
        "SGL.NS": "STL Global Limited",
        "SHARDFI.BO": "Sharad Fibres and Yarn Processors Limited",
        "SHIVTEX.BO": "SHIVA TEXYARN LTD.",
        "SHIVTEX.NS": "Shiva Texyarn Limited",
        "SHRSHATEX.BO": "SHREE SHALEEN TEXTILES LIMITED",
        "SIL.NS": "Standard Industries Limited",
        "SIYSIL.NS": "Siyaram Silk Mills Limited",
        "SLSTLQ.BO": "Sri Lakshmi Saraswathi Textiles (Arni) Limited",
        "SNSTEXTIL.BO": "SNS Textiles Ltd.",
        "SOMATEX-BE.NS": "SOMA TEXTILE INUSTRIES LT",
        "SOMATEX.NS": "SOMA TEXTILE & IND INR10",
        "SOMATEX.BO": "Soma Textiles & Industries Limited",
        "SOMATEX.NS": "Soma Textiles & Industries Limited",
        "SPENTEX.NS": "Spentex Industries Limited",
        "SPYL.BO": "SHEKHAWATI POLY-YARN LTD.",
        "SPYL.NS": "Shekhawati Poly-Yarn Limited",
        "SRF.NS": "SRF Limited",
        "SRIMALI.BO": "SRI MALINI SPINNING MILLS LTD.",
        "SRINACHA.BO": "Sri Nachammai Cotton Mills Limited",
        "SRJTC.BO": "SRI JAYALAKSHMI SPINNING MILLS",
        "STINDIA.NS": "STI India Limited",
        "SUMEETINDS.NS": "Sumeet Industries Limited.",
        "SUPERSPIN.NS": "SUPER SPINNING INR1",
        "SUPERSPIN.BO": "SUPER SPINNING MILLS LTD.",
        "SUPERSPIN.NS": "Super Spinning Mills Limited",
        "SUPREMETEX.NS": "Supreme Tex Mart Limited",
        "SURATEX.BO": "Surat Textile Mills Limited",
        "SURYAAMBA.BO": "Suryaamba Spinning Mills Ltd",
        "SURYAJYOTI.BO": "SURYAJYOTI SPINNING MILLS LTD.",
        "SURYAJYOTI.NS": "Suryajyoti Spinning Mills Limited",
        "SURYALA.BO": "Suryalata Spinning Mills Limited",
        "SURYALAXMI.BO": "SURYALAKSHMI COTTON MILLS LTD.",
        "SURYALAXMI.NS": "Suryalakshmi Cotton Mills Limited",
        "SURYVANSP.BO": "Suryavanshi Spinning Mills Limited",
        "SUTLEJTEX.NS": "SUTLEJ TEXTILES AND INDUSTRIES",
        "SUTLEJTEX.BO": "Sutlej Textiles and Industries Ltd.",
        "SUTLEJTEX.NS": "Sutlej Textiles and Industries Limited",
        "SWANENERGY.NS": "Swan Energy Limited",
        "TAICHONG.BO": "TAI CHONBANG TEXTILE INDUSTRIE",
        "THAMBBI.BO": "Thambbi Modern Spinning Mills Ltd",
        "THEWEST.BO": "WESTERN INDIA COTTONS LTD.",
        "TRIDENT.NS": "Trident Limited",
        "TTL.NS": "T.T. Limited",
        "TUNITEX.BO": "Tuni Textile Mills Ltd.",
        "UNITEDTE.BO": "United Textiles Limited",
        "UNIWORTHT.BO": "UNIWORTH TEXTILES LTD.",
        "VANASTEX.BO": "VANASTHALI TEXTILE INDUSTRIES",
        "VARDHACRLC.NS": "Vardhman Acrylics Limited",
        "VARDMNPOLY.NS": "Vardhman Polytex Limited",
        "VEENATX.BO": "VEENA TEXTILES LTD.",
        "VENTURA.BO": "Ventura Textiles Ltd.",
        "VERTEXSPG.BO": "Vertex Spinning Limited",
        "VIJAYTX.BO": "Vijay Textiles Ltd.",
        "VISHAL.BO": "VISHAL FABRICS LTD",
        "VIVIDHA.NS": "Visagar Polytex Limited",
        "VOGUETEX.BO": "VOGUE TEXTILES LTD.",
        "VOITHPAPR.BO": "Voith Paper Fabrics India Limited",
        "VOLTM.BO": "Volant Textile Mills Limited",
        "VTL.NS": "VARDHMAN TEXTILES LIMITED",
        "VTL.BO": "VARDHMAN TEXTILES LTD.",
        "VTL.NS": "Vardhman Textiles Limited",
        "VTL6.BO": "VARDHMAN TEXTILES LIMTED",
        "WEIZMANIND.NS": "Weizmann Limited",
        "WELINV.NS": "Welspun Investments and Commercials Limited",
        "WELSPUNIND.NS": "Welspun India Limited",
        "WHELTEX.BO": "Wheel & Axle Textiles Ltd",
        "WINSOME-BE.NS": "WINSOME YARNS LTD INR10",
        "WINSOME.BO": "WINSOME YARNS LTD.",
        "WINSOME.NS": "Winsome Yarns Limited",
        "WINSOMTX.BO": "Winsome Textile Industries Ltd.",
        "YARNSYN.BO": "Yarn Syndicate Limited",
        "ZENITHEXPO.NS": "Zenith Exports Limited"
    },

    "Tobacco Products, Other": {
        "GODFRYPHLP.NS": "Godfrey Phillips India Limited",
        "GOLDENTOBC.NS": "Golden Tobacco Limited",
        "ITC.NS": "ITC Limited",
        "VSTIND.NS": "VST Industries Limited"
    },

    "Transportation Services": {
        "BALMERL-B.BO": "BALMER LAWRIE FREIGHT CONTAINE",
        "TRANSFRE.BO": "Trans Freight Containers Limited"
    },

    "Trucking": {
        "VRLLOG.NS": "VRL Logistics Limited"
    },

    "Waste Management": {
        "GANECOS.NS": "Ganesha Ecosphere Limited",
        "WABAG.NS": "VA Tech Wabag Limited"
    },

    "Water Utilities": {
        "NCCBLUE.BO": "NCC BLUE WATER PRODUCTS LTD.",
        "WATERBASE.BO": "WATERBASE LTD."
    },

    "Wireless Communications": {
        "ADCINDIA.BO": "ADC INDIA COMMUNICATIONS LIMIT",
        "BHARTIARTL.NS": "Bharti Airtel Limited",
        "CINERAD.BO": "Cinerad Communications Ltd.",
        "DALALSTCOM.BO": "DSJ COMMUNICATIONS LTD.",
        "EIDERTELE.BO": "EIDER TELECOM LTD.",
        "EMGEECA.BO": "Emgee Cables & Communications Ltd",
        "ESSKAY.BO": "ESSKAY TELECOM LTD.",
        "GEMINI.BO": "GEMINI COMMUNICATION LTD.",
        "HFCL.BO": "Himachal Futuristic Communications Ltd.",
        "IDEA.NS": "Idea Cellular Limited",
        "INFRATEL.NS": "Bharti Infratel Limited",
        "INTELSOFT.BO": "INTEGRA TELECOMMUNICATION & SO",
        "KAVVERITEL.NS": "KAVVERI TELECOM PR INR10",
        "KAVVERITEL.BO": "KAVVERI TELECOM PRODUCTS LTD.",
        "METSL.BO": "MAESTROS ELECTRONICS & TELECOM",
        "MOBILTEL.BO": "Mobile Telecommunications Ltd.",
        "MTNL.NS": "Mahanagar Telephone Nigam Limited",
        "MUNOTHI.BO": "Munoth Communication Ltd",
        "NUTEK.NS": "Nu Tek India Limited",
        "ODVDC.BO": "ODYSSEY VIDEO COMMUNICATIONS L",
        "ONMOBILE.NS": "ONMOBILE GLOBAL LIMITED",
        "ONMOBILE.BO": "OnMobile Global Limited",
        "ONMOBILE.NS": "OnMobile Global Limited",
        "ORTEL.BO": "Ortel Communications Limited",
        "PARACABLES.BO": "PARAMOUNT COMMUNICATIONS LTD.",
        "PNC.BO": "Pritish Nandy Communications Ltd.",
        "PUNJCOMMU.BO": "Punjab Communications Ltd.",
        "RCOM.BO": "Reliance Communications Ltd.",
        "RCOM.NS": "Reliance Communications Limited",
        "SAWACA.BO": "SAWACA COMMUNICATION LTD.",
        "SGNTE.BO": "SGN Telecoms Ltd.",
        "SHYAMTEL.BO": "SHYAM TELECOM LTD.",
        "SKYLIDTE.BO": "SKYLID TELECOMMUNICATION LTD.",
        "SUPRTELE.BO": "Supreme Telecom & Network India Limited",
        "TATACOMM.BO": "Tata Communications Limited",
        "TATACOMM.NS": "Tata Communications Limited",
        "TNTELE.NS": "TAMILNADU TELECOMM INR10",
        "TNTELE.BO": "Tamilnadu Telecommunications Limited",
        "TTML.NS": "Tata Teleservices (Maharashtra) Limited",
        "TULIP-BZ.NS": "TULIP TELECOM LIMITED",
        "TULIP.BO": "Tulip Telecom Limited",
        "VALIANT.BO": "Valiant Communications Limited",
        "VITALCOMM.BO": "VITAL COMMUNICATIONS LTD.",
        "WEBLCOM.BO": "WEBEL COMMUNICATION INDUSTRIES"
    }

}



# ============================================================================
# COMPREHENSIVE INDUSTRY-SPECIFIC BENCHMARKS SYSTEM
# ============================================================================

# Industry-specific benchmarks based on Indian market analysis
INDUSTRY_BENCHMARKS = {
    # Financial Services - Industry Specific
    "Credit Services": {'pe': 16.0, 'pb': 2.8, 'roe': 18.0, 'ev_ebitda': 10.0, 'debt_equity': 4.5},
    "Financial Services": {'pe': 15.0, 'pb': 2.2, 'roe': 16.0, 'ev_ebitda': 9.0, 'debt_equity': 3.8},
    "Insurance - Life": {'pe': 20.0, 'pb': 2.0, 'roe': 14.0, 'ev_ebitda': 12.0, 'debt_equity': 0.2},
    "Insurance - Property & Casualty": {'pe': 18.0, 'pb': 1.8, 'roe': 15.0, 'ev_ebitda': 11.0, 'debt_equity': 0.3},
    "Money Center Banks": {'pe': 12.0, 'pb': 1.2, 'roe': 15.0, 'ev_ebitda': 8.0, 'debt_equity': 0.1},
    
    # Technology - Industry Specific
    "Information Technology Services": {'pe': 24.0, 'pb': 4.2, 'roe': 22.0, 'ev_ebitda': 16.0, 'debt_equity': 0.1},
    "Wireless Communications": {'pe': 18.0, 'pb': 2.8, 'roe': 16.0, 'ev_ebitda': 12.0, 'debt_equity': 1.2},
    
    # Healthcare & Pharma - Industry Specific
    "Drug Manufacturers - Major": {'pe': 26.0, 'pb': 3.2, 'roe': 18.0, 'ev_ebitda': 15.0, 'debt_equity': 0.3},
    "Drug Manufacturers - Other": {'pe': 28.0, 'pb': 3.5, 'roe': 16.0, 'ev_ebitda': 16.0, 'debt_equity': 0.2},
    "Medical Services": {'pe': 32.0, 'pb': 3.8, 'roe': 17.0, 'ev_ebitda': 18.0, 'debt_equity': 0.8},
    
    # Auto & Manufacturing - Industry Specific  
    "Auto Manufacturers - Major": {'pe': 18.0, 'pb': 2.2, 'roe': 14.0, 'ev_ebitda': 10.0, 'debt_equity': 0.8},
    "Auto Parts": {'pe': 22.0, 'pb': 2.8, 'roe': 16.0, 'ev_ebitda': 12.0, 'debt_equity': 0.6},
    "Diversified Electronics": {'pe': 24.0, 'pb': 3.0, 'roe': 17.0, 'ev_ebitda': 13.0, 'debt_equity': 0.4},
    "Diversified Machinery": {'pe': 20.0, 'pb': 2.5, 'roe': 15.0, 'ev_ebitda': 11.0, 'debt_equity': 0.7},
    
    # Materials & Chemicals - Industry Specific
    "Steel & Iron": {'pe': 12.0, 'pb': 1.0, 'roe': 12.0, 'ev_ebitda': 6.0, 'debt_equity': 1.5},
    "Cement & Aggregates": {'pe': 16.0, 'pb': 1.8, 'roe': 13.0, 'ev_ebitda': 8.0, 'debt_equity': 1.0},
    "Chemicals - Major Diversified": {'pe': 22.0, 'pb': 2.5, 'roe': 15.0, 'ev_ebitda': 12.0, 'debt_equity': 0.5},
    "Agricultural Chemicals": {'pe': 20.0, 'pb': 2.2, 'roe': 16.0, 'ev_ebitda': 11.0, 'debt_equity': 0.6},
    
    # Energy & Utilities - Industry Specific
    "Oil & Gas Operations": {'pe': 8.0, 'pb': 0.8, 'roe': 12.0, 'ev_ebitda': 5.0, 'debt_equity': 0.6},
    "Oil & Gas Refining & Marketing": {'pe': 10.0, 'pb': 1.0, 'roe': 10.0, 'ev_ebitda': 6.0, 'debt_equity': 0.8},
    "Electric Utilities": {'pe': 14.0, 'pb': 1.2, 'roe': 11.0, 'ev_ebitda': 8.0, 'debt_equity': 1.8},
    "Gas Utilities": {'pe': 16.0, 'pb': 1.5, 'roe': 12.0, 'ev_ebitda': 9.0, 'debt_equity': 1.5},
    "Renewable Energy": {'pe': 25.0, 'pb': 2.0, 'roe': 10.0, 'ev_ebitda': 12.0, 'debt_equity': 2.2},
    
    # Consumer - Industry Specific
    "Food - Major Diversified": {'pe': 35.0, 'pb': 4.5, 'roe': 18.0, 'ev_ebitda': 18.0, 'debt_equity': 0.3},
    "Jewelry Stores": {'pe': 25.0, 'pb': 2.8, 'roe': 16.0, 'ev_ebitda': 15.0, 'debt_equity': 0.4},
    "Retail - Apparel & Accessories": {'pe': 28.0, 'pb': 3.2, 'roe': 17.0, 'ev_ebitda': 16.0, 'debt_equity': 0.6},
    
    # Others
    "Real Estate Development": {'pe': 15.0, 'pb': 1.2, 'roe': 8.0, 'ev_ebitda': 12.0, 'debt_equity': 2.5},
    "Textile Industrial": {'pe': 18.0, 'pb': 1.5, 'roe': 12.0, 'ev_ebitda': 10.0, 'debt_equity': 0.9},
}

# Cap-size specific multipliers for benchmarks
CAP_SIZE_MULTIPLIERS = {
    'Large': {'pe': 1.0, 'pb': 1.0, 'ev_ebitda': 1.0},      # Base benchmarks
    'Mid': {'pe': 1.15, 'pb': 1.1, 'ev_ebitda': 1.1},       # 10-15% premium for growth
    'Small': {'pe': 1.25, 'pb': 1.2, 'ev_ebitda': 1.15}     # 15-25% premium for higher growth
}

# Sector mapping for fallback when industry not found
INDUSTRY_TO_SECTOR = {
    # Financial Services
    "Credit Services": "Financial Services", 
    "Financial Services": "Financial Services",
    "Insurance - Life": "Financial Services",
    "Insurance - Property & Casualty": "Financial Services",
    "Money Center Banks": "Financial Services",
    
    # Technology
    "Information Technology Services": "Technology",
    "Wireless Communications": "Technology",
    
    # Healthcare & Pharma
    "Drug Manufacturers - Major": "Healthcare & Pharma",
    "Drug Manufacturers - Other": "Healthcare & Pharma",
    "Medical Services": "Healthcare & Pharma",
    
    # Industrial & Manufacturing
    "Diversified Electronics": "Industrial & Manufacturing",
    "Diversified Machinery": "Industrial & Manufacturing",
    "Steel & Iron": "Industrial & Manufacturing",
    "Auto Manufacturers - Major": "Industrial & Manufacturing",
    "Auto Parts": "Industrial & Manufacturing",
    
    # Energy & Utilities
    "Electric Utilities": "Energy & Utilities",
    "Gas Utilities": "Energy & Utilities",
    "Oil & Gas Operations": "Energy & Utilities",
    "Oil & Gas Refining & Marketing": "Energy & Utilities",
    "Renewable Energy": "Energy & Utilities",
    
    # Consumer & Retail
    "Food - Major Diversified": "Consumer & Retail",
    "Jewelry Stores": "Consumer & Retail",
    "Retail - Apparel & Accessories": "Consumer & Retail",
    
    # Materials & Chemicals
    "Agricultural Chemicals": "Materials & Chemicals",
    "Cement & Aggregates": "Materials & Chemicals",
    "Chemicals - Major Diversified": "Materials & Chemicals",
    
    # Real Estate & Construction
    "Real Estate Development": "Real Estate & Construction",
    
    # Textiles
    "Textile Industrial": "Textiles"
}

# Fallback sector benchmarks
SECTOR_BENCHMARKS = {
    'Financial Services': {'pe': 15.0, 'pb': 2.0, 'roe': 16.0, 'ev_ebitda': 10.0},
    'Technology': {'pe': 24.0, 'pb': 4.0, 'roe': 22.0, 'ev_ebitda': 16.0},
    'Healthcare & Pharma': {'pe': 28.0, 'pb': 3.4, 'roe': 17.0, 'ev_ebitda': 16.0},
    'Industrial & Manufacturing': {'pe': 20.0, 'pb': 2.5, 'roe': 15.0, 'ev_ebitda': 11.0},
    'Energy & Utilities': {'pe': 12.0, 'pb': 1.2, 'roe': 11.0, 'ev_ebitda': 7.0},
    'Consumer & Retail': {'pe': 30.0, 'pb': 3.5, 'roe': 17.0, 'ev_ebitda': 16.0},
    'Materials & Chemicals': {'pe': 18.0, 'pb': 2.0, 'roe': 14.0, 'ev_ebitda': 10.0},
    'Real Estate & Construction': {'pe': 15.0, 'pb': 1.2, 'roe': 8.0, 'ev_ebitda': 12.0},
    'Textiles': {'pe': 18.0, 'pb': 1.5, 'roe': 12.0, 'ev_ebitda': 10.0},
    'Other': {'pe': 20.0, 'pb': 2.5, 'roe': 15.0, 'ev_ebitda': 12.0}
}

# ============================================================================
# TECHNICAL ANALYSIS FUNCTIONS
# ============================================================================
@st.cache_data(ttl=3600)
def fetch_price_history(ticker, period="3mo"):
    """Fetch historical price data for technical analysis"""
    try:
        stock = yf.Ticker(ticker)
        hist = stock.history(period=period)
        if hist.empty:
            return None
        return hist
    except:
        return None

def calculate_supertrend(high, low, close, period=10, multiplier=3):
    """Calculate SuperTrend indicator"""
    try:
        # Calculate ATR (Average True Range)
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        
        # Calculate basic upper and lower bands
        hl_avg = (high + low) / 2
        upper_band = hl_avg + (multiplier * atr)
        lower_band = hl_avg - (multiplier * atr)
        
        # Initialize SuperTrend
        supertrend = pd.Series(index=close.index, dtype=float)
        direction = pd.Series(index=close.index, dtype=int)
        
        # Calculate SuperTrend
        for i in range(1, len(close)):
            if pd.isna(upper_band.iloc[i]) or pd.isna(lower_band.iloc[i]):
                continue
                
            # Current upper and lower bands
            curr_upper = upper_band.iloc[i]
            curr_lower = lower_band.iloc[i]
            prev_close = close.iloc[i-1]
            curr_close = close.iloc[i]
            
            # Adjust bands
            if curr_upper < upper_band.iloc[i-1] or prev_close > upper_band.iloc[i-1]:
                upper_band.iloc[i] = curr_upper
            else:
                upper_band.iloc[i] = upper_band.iloc[i-1]
                
            if curr_lower > lower_band.iloc[i-1] or prev_close < lower_band.iloc[i-1]:
                lower_band.iloc[i] = curr_lower
            else:
                lower_band.iloc[i] = lower_band.iloc[i-1]
            
            # Determine trend direction
            if i == 1:
                direction.iloc[i] = 1 if curr_close <= lower_band.iloc[i] else -1
                supertrend.iloc[i] = lower_band.iloc[i] if direction.iloc[i] == 1 else upper_band.iloc[i]
            else:
                prev_supertrend = supertrend.iloc[i-1]
                prev_direction = direction.iloc[i-1]
                
                if prev_direction == 1 and curr_close >= lower_band.iloc[i]:
                    direction.iloc[i] = -1
                    supertrend.iloc[i] = upper_band.iloc[i]
                elif prev_direction == -1 and curr_close <= upper_band.iloc[i]:
                    direction.iloc[i] = 1
                    supertrend.iloc[i] = lower_band.iloc[i]
                else:
                    direction.iloc[i] = prev_direction
                    supertrend.iloc[i] = lower_band.iloc[i] if direction.iloc[i] == 1 else upper_band.iloc[i]
        
        # Return signal: 1 for bullish (price > supertrend), -1 for bearish
        signal = (close > supertrend).astype(int) * 2 - 1
        
        return {
            'supertrend': supertrend,
            'direction': direction,
            'signal': signal.iloc[-1] if len(signal) > 0 else 0,
            'upper_band': upper_band,
            'lower_band': lower_band
        }
    except Exception as e:
        return None

def is_near_52w_high(price, high_52w, threshold=0.95):
    """Check if current price is near 52-week high"""
    if not price or not high_52w or high_52w <= 0:
        return False
    return (price / high_52w) >= threshold

def get_technical_signals(ticker):
    """Get comprehensive technical signals for a stock"""
    hist = fetch_price_history(ticker, period="6mo")
    if hist is None or len(hist) < 50:
        return None
    
    try:
        # Calculate SuperTrend
        supertrend_data = calculate_supertrend(
            hist['High'], 
            hist['Low'], 
            hist['Close']
        )
        
        if not supertrend_data:
            return None
        
        # Get current price and 52-week high
        current_price = hist['Close'].iloc[-1]
        high_52w = hist['High'].rolling(window=252).max().iloc[-1]
        
        # Additional technical indicators
        sma_20 = hist['Close'].rolling(window=20).mean().iloc[-1]
        sma_50 = hist['Close'].rolling(window=50).mean().iloc[-1]
        
        # Volume trend
        avg_volume = hist['Volume'].rolling(window=20).mean().iloc[-1]
        recent_volume = hist['Volume'].iloc[-5:].mean()
        
        return {
            'supertrend_signal': supertrend_data['signal'],
            'supertrend_value': supertrend_data['supertrend'].iloc[-1] if not pd.isna(supertrend_data['supertrend'].iloc[-1]) else None,
            'near_52w_high': is_near_52w_high(current_price, high_52w),
            'price_vs_52w_high': (current_price / high_52w) if high_52w > 0 else 0,
            'above_sma20': current_price > sma_20 if not pd.isna(sma_20) else False,
            'above_sma50': current_price > sma_50 if not pd.isna(sma_50) else False,
            'volume_surge': recent_volume > avg_volume * 1.2 if avg_volume > 0 else False,
            'current_price': current_price
        }
    except Exception as e:
        return None

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================
def get_all_tickers():
    """Get list of all ticker symbols"""
    tickers = []
    for category_stocks in INDIAN_STOCKS.values():
        tickers.extend(category_stocks.keys())
    return tickers

def get_stocks_by_category(category):
    """Get stocks in a specific category"""
    return INDIAN_STOCKS.get(category, {})

def get_all_categories():
    """Get list of all categories"""
    return list(INDIAN_STOCKS.keys())

def search_stock(query):
    """Search for stocks by ticker or name"""
    results = {}
    query_upper = query.upper()
    
    for category, stocks in INDIAN_STOCKS.items():
        for ticker, name in stocks.items():
            if query_upper in ticker.upper() or query_upper in name.upper():
                if category not in results:
                    results[category] = {}
                results[category][ticker] = name
    
    return results

def get_stock_info(ticker):
    """Get stock information by ticker"""
    for category, stocks in INDIAN_STOCKS.items():
        if ticker in stocks:
            return {
                "ticker": ticker,
                "name": stocks[ticker],
                "category": category
            }
    return None

def get_sector_for_industry(industry):
    """Get broad sector for a given industry"""
    return INDUSTRY_TO_SECTOR.get(industry, "Other")

# Statistics
TOTAL_STOCKS = sum(len(stocks) for stocks in INDIAN_STOCKS.values())
TOTAL_CATEGORIES = len(INDIAN_STOCKS)

# ============================================================================
# STOCK DATA FETCHING AND CACHING
# ============================================================================
def retry_with_backoff(retries=3, backoff_in_seconds=2):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            x = 0
            while True:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if x == retries:
                        raise
                    time.sleep(backoff_in_seconds * 2 ** x)
                    x += 1
        return wrapper
    return decorator

@st.cache_data(ttl=3600)
@retry_with_backoff(retries=3, backoff_in_seconds=2)
def fetch_stock_data(ticker):
    """Fetch stock data with caching and retry mechanism"""
    try:
        time.sleep(0.5)  # Rate limiting
        stock = yf.Ticker(ticker)
        info = stock.info
        if not info or len(info) < 5:
            return None, "Unable to fetch data"
        return info, None
    except Exception as e:
        error_msg = str(e)
        if "429" in error_msg or "rate" in error_msg.lower():
            return None, "Rate limit reached"
        return None, str(e)[:100]

def get_stock_fundamentals(ticker):
    """Get key fundamental metrics for a stock with enhanced sector analysis"""
    info, error = fetch_stock_data(ticker)
    
    if error or not info:
        return None
    
    try:
        # Extract key metrics
        market_cap = info.get('marketCap', 0)
        fundamentals = {
            'ticker': ticker,
            'name': info.get('longName', info.get('shortName', 'Unknown')),
            'price': info.get('currentPrice', info.get('regularMarketPrice')),
            'market_cap': market_cap,
            'trailing_pe': info.get('trailingPE'),
            'pb_ratio': info.get('priceToBook'),
            'roe': info.get('returnOnEquity'),
            'dividend_yield': info.get('dividendYield'),
            'beta': info.get('beta'),
            'profit_margin': info.get('profitMargins'),
            'debt_to_equity': info.get('debtToEquity'),
            '52w_high': info.get('fiftyTwoWeekHigh'),
            '52w_low': info.get('fiftyTwoWeekLow'),
            'volume': info.get('volume') or info.get('regularMarketVolume'),
            'avg_volume': info.get('averageVolume') or info.get('averageDailyVolume10Day'),
            'trailing_eps': info.get('trailingEps'),
            'forward_pe': info.get('forwardPE'),
            'enterprise_value': info.get('enterpriseValue'),
            'ebitda': info.get('ebitda'),
            'book_value': info.get('bookValue'),
            'revenue': info.get('totalRevenue'),
            'sector': info.get('sector', 'Other'),
            'industry': info.get('industry', 'Other'),
            # Growth / profitability fields (available for future use and for
            # the Individual Analysis screen; the breakout screener does not filter on them)
            'earnings_growth': info.get('earningsGrowth') or info.get('earningsQuarterlyGrowth'),
            'revenue_growth': info.get('revenueGrowth'),
            'operating_margin': info.get('operatingMargins'),
            'return_on_assets': info.get('returnOnAssets'),
            'current_ratio': info.get('currentRatio'),
            'free_cashflow': info.get('freeCashflow')
        }
        
        # Calculate additional metrics
        if fundamentals['price'] and fundamentals['52w_high']:
            fundamentals['pct_from_high'] = ((fundamentals['price'] - fundamentals['52w_high']) / fundamentals['52w_high']) * 100
        
        if fundamentals['price'] and fundamentals['52w_low']:
            fundamentals['pct_from_low'] = ((fundamentals['price'] - fundamentals['52w_low']) / fundamentals['52w_low']) * 100
        
        # Determine market cap category for Indian market (in INR)
        if market_cap:
            if market_cap >= 200000000000:  # ≥₹20,000 Cr
                fundamentals['cap_type'] = 'Large'
            elif market_cap >= 50000000000:  # ₹5,000-20,000 Cr
                fundamentals['cap_type'] = 'Mid'
            else:  # <₹5,000 Cr
                fundamentals['cap_type'] = 'Small'
        else:
            fundamentals['cap_type'] = 'Unknown'
        
        return fundamentals
    
    except Exception as e:
        return None

def get_industry_benchmarks(industry, cap_type='Large'):
    """Get industry-specific benchmarks with cap-size adjustments"""
    # Get industry-specific benchmarks first
    if industry in INDUSTRY_BENCHMARKS:
        base_benchmarks = INDUSTRY_BENCHMARKS[industry].copy()
    else:
        # Fallback to sector benchmarks
        sector = get_sector_for_industry(industry)
        base_benchmarks = SECTOR_BENCHMARKS.get(sector, SECTOR_BENCHMARKS['Other']).copy()
    
    # Apply cap-size multipliers
    if cap_type in CAP_SIZE_MULTIPLIERS:
        multipliers = CAP_SIZE_MULTIPLIERS[cap_type]
        base_benchmarks['pe'] *= multipliers['pe']
        base_benchmarks['pb'] *= multipliers['pb'] 
        base_benchmarks['ev_ebitda'] *= multipliers['ev_ebitda']
    
    # ---- Peer-average P/E override -----------------------------------------
    # When enabled, the industry P/E becomes the mean trailing P/E of the
    # stocks actually in this industry, with missing P/Es excluded rather than
    # counted as zero. Applied AFTER the cap multipliers and deliberately not
    # scaled by them: a measured peer average already embodies the size mix of
    # the industry, so multiplying again would double-count it.
    try:
        if st.session_state.get('use_peer_pe'):
            peer = compute_peer_industry_pe(
                industry,
                max_sample=int(st.session_state.get('peer_pe_sample', 60)),
                pe_cap=float(st.session_state.get('peer_pe_cap', 200.0))
            )
            min_n = int(st.session_state.get('peer_pe_min_n', 3))
            if peer and peer.get('n', 0) >= min_n and peer.get('mean'):
                base_benchmarks['pe'] = peer['mean']
                base_benchmarks['pe_source'] = 'peer'
                base_benchmarks['peer_n'] = peer['n']
    except Exception:
        pass
    
    return base_benchmarks

def calculate_fair_value(fundamentals, industry, cap_type='Large'):
    """Calculate fair value using enhanced industry-specific benchmarks"""
    if not fundamentals or not fundamentals.get('price'):
        return None
    
    try:
        # Get industry-specific benchmarks with cap-size adjustments
        benchmarks = get_industry_benchmarks(industry, cap_type)
        fair_values = []
        
        # PE-based fair value
        if fundamentals.get('trailing_pe') and fundamentals.get('trailing_eps'):
            if 0 < fundamentals['trailing_pe'] < 100:  # Sanity check
                # Use blended approach: 70% industry benchmark, 30% historical
                target_pe = (0.7 * benchmarks['pe']) + (0.3 * fundamentals['trailing_pe'])
                pe_fair_value = fundamentals['trailing_eps'] * target_pe
                if pe_fair_value > 0:
                    fair_values.append(pe_fair_value)
        
        # PB-based fair value (for asset-heavy industries)
        if fundamentals.get('book_value') and benchmarks.get('pb'):
            if fundamentals['book_value'] > 0:
                pb_fair_value = fundamentals['book_value'] * benchmarks['pb']
                if pb_fair_value > 0:
                    fair_values.append(pb_fair_value)
        
        # For high-growth industries, give more weight to forward-looking metrics
        if industry in ['Information Technology Services', 'Drug Manufacturers - Major', 'Renewable Energy']:
            if fundamentals.get('forward_pe') and fundamentals.get('trailing_eps'):
                if 0 < fundamentals['forward_pe'] < 50:
                    forward_fair_value = fundamentals['trailing_eps'] * fundamentals['forward_pe'] * 1.1
                    if forward_fair_value > 0:
                        fair_values.append(forward_fair_value)
        
        # Return weighted average if we have multiple estimates
        if len(fair_values) >= 2:
            # Weight PE more heavily for most industries
            if len(fair_values) == 2:
                return (fair_values[0] * 0.7 + fair_values[1] * 0.3)
            else:
                return np.mean(fair_values)
        elif fair_values:
            return fair_values[0]
        else:
            return None
            
    except:
        return None

def calculate_valuations(info, industry=None):
    """Advanced valuation calculations using industry-specific benchmarks"""
    try:
        price = info.get('currentPrice', 0) or info.get('regularMarketPrice', 0)
        trailing_pe = info.get('trailingPE', 0)
        forward_pe = info.get('forwardPE', 0)
        trailing_eps = info.get('trailingEps', 0)
        enterprise_value = info.get('enterpriseValue', 0)
        ebitda = info.get('ebitda', 0)
        market_cap = info.get('marketCap', 0)
        shares = info.get('sharesOutstanding', 1)
        book_value = info.get('bookValue', 0)
        revenue = info.get('totalRevenue', 0)
        
        # Determine market cap category
        if market_cap >= 200000000000:  # ≥₹20,000 Cr
            cap_type = 'Large'
        elif market_cap >= 50000000000:  # ₹5,000-20,000 Cr
            cap_type = 'Mid'
        else:  # <₹5,000 Cr
            cap_type = 'Small'
        
        # Get industry-specific benchmarks
        if industry:
            benchmarks = get_industry_benchmarks(industry, cap_type)
        else:
            # Fallback to yfinance sector mapping
            sector = info.get('sector', 'Other')
            sector_mapping = {
                'Technology': 'Information Technology Services',
                'Financial Services': 'Money Center Banks', 
                'Healthcare': 'Drug Manufacturers - Major',
                'Industrials': 'Diversified Machinery',
                'Energy': 'Oil & Gas Operations',
                'Consumer Cyclical': 'Auto Manufacturers - Major',
                'Consumer Defensive': 'Food - Major Diversified',
                'Basic Materials': 'Steel & Iron',
                'Communication Services': 'Wireless Communications',
                'Real Estate': 'Real Estate Development',
                'Utilities': 'Electric Utilities'
            }
            mapped_industry = sector_mapping.get(sector, 'Other')
            benchmarks = get_industry_benchmarks(mapped_industry, cap_type)
        
        industry_pe = benchmarks['pe']
        industry_ev_ebitda = benchmarks['ev_ebitda']
        
        # Enhanced PE-based valuation
        historical_pe = trailing_pe if trailing_pe and 0 < trailing_pe < 100 else industry_pe
        # Blend industry benchmark with historical PE (weighted by cap size)
        pe_weight = 0.8 if cap_type == 'Large' else 0.7 if cap_type == 'Mid' else 0.6
        blended_pe = (industry_pe * pe_weight) + (historical_pe * (1 - pe_weight))
        fair_value_pe = trailing_eps * blended_pe if trailing_eps else None
        upside_pe = ((fair_value_pe - price) / price * 100) if fair_value_pe and price else None
        
        # Enhanced EV/EBITDA-based valuation
        current_ev_ebitda = enterprise_value / ebitda if ebitda and ebitda > 0 else None
        
        if current_ev_ebitda and 0 < current_ev_ebitda < 50:
            # Blend current and industry EV/EBITDA
            ev_weight = 0.7 if cap_type == 'Large' else 0.6 if cap_type == 'Mid' else 0.5
            target_ev_ebitda = (industry_ev_ebitda * ev_weight) + (current_ev_ebitda * (1 - ev_weight))
        else:
            target_ev_ebitda = industry_ev_ebitda
        
        if ebitda and ebitda > 0:
            fair_ev = ebitda * target_ev_ebitda
            net_debt = (info.get('totalDebt', 0) or 0) - (info.get('totalCash', 0) or 0)
            fair_mcap = fair_ev - net_debt
            fair_value_ev = fair_mcap / shares if shares else None
            upside_ev = ((fair_value_ev - price) / price * 100) if fair_value_ev and price else None
        else:
            fair_value_ev = None
            upside_ev = None
        
        # Additional ratios
        pb_ratio = price / book_value if book_value and book_value > 0 else None
        ps_ratio = market_cap / revenue if revenue and revenue > 0 else None
        
        return {
            'price': price, 'trailing_pe': trailing_pe, 'forward_pe': forward_pe,
            'trailing_eps': trailing_eps, 'industry_pe': industry_pe,
            'fair_value_pe': fair_value_pe, 'upside_pe': upside_pe,
            'enterprise_value': enterprise_value, 'ebitda': ebitda,
            'market_cap': market_cap, 'current_ev_ebitda': current_ev_ebitda,
            'industry_ev_ebitda': industry_ev_ebitda,
            'fair_value_ev': fair_value_ev, 'upside_ev': upside_ev,
            'pb_ratio': pb_ratio, 'ps_ratio': ps_ratio,
            'book_value': book_value, 'revenue': revenue,
            'net_debt': (info.get('totalDebt', 0) or 0) - (info.get('totalCash', 0) or 0),
            'dividend_yield': info.get('dividendYield', 0),
            'beta': info.get('beta', 0),
            'roe': info.get('returnOnEquity', 0),
            'profit_margin': info.get('profitMargins', 0),
            '52w_high': info.get('fiftyTwoWeekHigh', 0),
            '52w_low': info.get('fiftyTwoWeekLow', 0),
            'cap_type': cap_type,
            'benchmarks_used': benchmarks
        }
    except:
        return None

# ============================================================================
# SCREENING LOGIC
# ============================================================================
def run_industry_screener(industry, strategy_type="undervalued", max_results=50):
    """Run comprehensive screening for a specific industry using enhanced benchmarks"""
    
    stocks = get_stocks_by_category(industry)
    if not stocks:
        return pd.DataFrame()
    
    results = []
    
    # Progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    total_stocks = len(stocks)
    
    for i, (ticker, name) in enumerate(stocks.items()):
        # Update progress
        progress = (i + 1) / total_stocks
        progress_bar.progress(progress)
        status_text.text(f"Processing {ticker} ({i + 1}/{total_stocks})")
        
        # Get fundamentals
        fundamentals = get_stock_fundamentals(ticker)
        if not fundamentals or not fundamentals['price']:
            continue
        
        # Calculate fair value using industry-specific benchmarks
        fair_value = calculate_fair_value(fundamentals, industry, fundamentals.get('cap_type', 'Large'))
        if not fair_value or fair_value <= 0:
            continue
        
        # Calculate upside
        upside = ((fair_value - fundamentals['price']) / fundamentals['price']) * 100
        
        # Remove outliers: Skip stocks with upside > 500% (likely data errors)
        if upside > 350:
            continue
        
        # Get industry benchmarks for additional filtering
        benchmarks = get_industry_benchmarks(industry, fundamentals.get('cap_type', 'Large'))
        
        # Apply strategy filters with enhanced criteria
        passes_filter = False
        
        if strategy_type == "undervalued":
            # Basic undervalued filter
            if upside >= 15:  # At least 15% upside
                passes_filter = True
        
        elif strategy_type == "undervalued_near_high":
            # Undervalued stocks trading near 52-week highs (strong momentum + value)
            if upside >= 15:  # Must be undervalued
                pct_from_high = fundamentals.get('pct_from_high', -100)
                # Near 52-week high: within 5% of high
                if pct_from_high >= -5:
                    passes_filter = True
        
        elif strategy_type == "undervalued_supertrend":
            # Undervalued + Real SuperTrend bullish signal
            if upside >= 15:  # Must be undervalued
                # Get technical signals
                with st.spinner(f"Analyzing technical signals for {ticker}..."):
                    technical = get_technical_signals(ticker)
                
                if technical:
                    # SuperTrend bullish (1) and additional confirmations
                    if (technical['supertrend_signal'] == 1 and
                        technical['above_sma20'] and 
                        technical.get('price_vs_52w_high', 0) > 0.7):  # Not in deep correction
                        passes_filter = True
        
        elif strategy_type == "undervalued_rsi_macd":
            # Undervalued + momentum indicators (proxy using price action)
            if (upside >= 15 and
                fundamentals.get('pct_from_high', -100) >= -30 and
                fundamentals.get('volume', 0) > 0):  # Has volume
                passes_filter = True
        
        elif strategy_type == "momentum":
            # Momentum: stocks near 52W high with reasonable valuation
            if (fundamentals.get('pct_from_high', -100) >= -10 and
                fundamentals.get('trailing_pe', 999) <= benchmarks['pe'] * 1.5):
                passes_filter = True
        
        elif strategy_type == "quality":
            # Quality: good fundamentals with reasonable valuation
            roe_threshold = benchmarks.get('roe', 15) / 100
            if (fundamentals.get('roe', 0) > roe_threshold and
                fundamentals.get('trailing_pe', 999) <= benchmarks['pe'] * 1.2 and
                upside >= 5 and
                fundamentals.get('debt_to_equity', 999) <= benchmarks.get('debt_equity', 1.0)):
                passes_filter = True
        
        if not passes_filter:
            continue
        
        # Add to results
        result = {
            'Ticker': ticker,
            'Name': name,
            'Industry': industry,
            'Price': fundamentals['price'],
            'Fair Value': fair_value,
            'Upside %': upside,
            'PE Ratio': fundamentals['trailing_pe'],
            'PB Ratio': fundamentals['pb_ratio'],
            'ROE %': fundamentals['roe'] * 100 if fundamentals['roe'] else None,
            'Market Cap': fundamentals['market_cap'],
            'Cap Type': fundamentals['cap_type'],
            'From 52W High %': fundamentals['pct_from_high'],
            'From 52W Low %': fundamentals['pct_from_low'],
            'Beta': fundamentals['beta'],
            'Dividend Yield %': fundamentals['dividend_yield'] * 100 if fundamentals['dividend_yield'] else None,
            'Volume': fundamentals.get('volume'),
            'Avg Volume': fundamentals.get('avg_volume'),
            'Rel Vol': (fundamentals.get('volume') / fundamentals.get('avg_volume'))
                       if (fundamentals.get('volume') and fundamentals.get('avg_volume')) else None,
            'Industry PE Benchmark': benchmarks['pe'],
            'Industry EV/EBITDA Benchmark': benchmarks['ev_ebitda'],
            'Valuation': build_valuation_link(ticker)
        }
        results.append(result)
        
        if len(results) >= max_results:
            break
    
    # Clear progress indicators
    progress_bar.empty()
    status_text.empty()
    
    return pd.DataFrame(results)

def search_stocks_by_name(query, max_results=50):
    """Search stocks by company name across all industries"""
    results = []
    query_lower = query.lower()
    
    for industry, stocks in INDIAN_STOCKS.items():
        for ticker, name in stocks.items():
            if query_lower in name.lower() or query_lower in ticker.lower():
                results.append({
                    'ticker': ticker,
                    'name': name,
                    'industry': industry
                })
                if len(results) >= max_results:
                    break
        if len(results) >= max_results:
            break
    
    return results

# ============================================================================
# EARNINGS + VALUE SCREENER
# ----------------------------------------------------------------------------
# DESIGN NOTES
#
# Exactly three criteria, and no technical/momentum model at all:
#
#   1. Price is near its 52-week high
#   2. Price is below the fair value estimate
#   3. Earnings fall inside a chosen calendar window
#
# The stages run cheapest-first. Stage 1 works from batched daily bars and
# typically removes most of a universe for the cost of a few requests. Only
# the survivors reach the per-ticker calls in stages 2 and 3, both of which
# are cached (fair value 1h, earnings dates 1h).
#
# The two earnings windows are OPPOSITE trades and the UI says so. "Reported
# in the last N days" is post-earnings drift: the event is behind you and the
# surprise is known. "Due in the next N days" means holding through a binary
# event, where a gap passes straight through a stop.
# ============================================================================

def _ns(symbols):
    """Helper to append NSE suffix to a list of raw symbols"""
    return [s if s.endswith((".NS", ".BO")) else f"{s}.NS" for s in symbols]


# Preset liquid universes for fast intraday scanning (yfinance rate-limit friendly)
BREAKOUT_PRESET_UNIVERSES = {
    "NIFTY 50 (Most Liquid)": _ns([
        "RELIANCE", "TCS", "HDFCBANK", "ICICIBANK", "INFY", "HINDUNILVR", "ITC", "SBIN",
        "BHARTIARTL", "KOTAKBANK", "LT", "BAJFINANCE", "AXISBANK", "ASIANPAINT", "MARUTI",
        "HCLTECH", "SUNPHARMA", "TITAN", "ULTRACEMCO", "NESTLEIND", "WIPRO", "ONGC", "NTPC",
        "POWERGRID", "M&M", "TATAMOTORS", "TATASTEEL", "JSWSTEEL", "ADANIENT", "ADANIPORTS",
        "COALINDIA", "GRASIM", "HINDALCO", "DRREDDY", "CIPLA", "APOLLOHOSP", "BAJAJFINSV",
        "BAJAJ-AUTO", "EICHERMOT", "HEROMOTOCO", "BRITANNIA", "TATACONSUM", "INDUSINDBK",
        "SBILIFE", "HDFCLIFE", "TECHM", "LTIM", "SHRIRAMFIN", "BPCL", "TRENT"
    ]),
    "NIFTY NEXT 50 / Midcap Liquid": _ns([
        "DMART", "PIDILITIND", "GODREJCP", "DABUR", "HAVELLS", "SIEMENS", "ABB", "BOSCHLTD",
        "AMBUJACEM", "ACC", "VEDL", "DLF", "ICICIPRULI", "ICICIGI", "CHOLAFIN", "TVSMOTOR",
        "IOC", "GAIL", "PFC", "RECLTD", "HAL", "BEL", "IRCTC", "INDIGO", "NAUKRI",
        "MOTHERSON", "MARICO", "COLPAL", "BERGEPAINT", "TORNTPHARM", "LUPIN", "AUROPHARMA",
        "ZYDUSLIFE", "ALKEM", "MPHASIS", "PERSISTENT", "COFORGE", "POLYCAB", "ASTRAL",
        "SRF", "PIIND", "UPL", "TATAPOWER", "JINDALSTEL", "SAIL", "NMDC", "CANBK", "PNB",
        "BANKBARODA", "IDFCFIRSTB", "AUBANK", "FEDERALBNK", "MUTHOOTFIN", "LICHSGFIN"
    ]),
    "High Beta / F&O Movers": _ns([
        "ADANIENT", "ADANIPORTS", "TATAMOTORS", "TATASTEEL", "JSWSTEEL", "HINDALCO", "VEDL",
        "SAIL", "NMDC", "JINDALSTEL", "IDFCFIRSTB", "YESBANK", "PNB", "CANBK", "BANKBARODA",
        "RBLBANK", "BANDHANBNK", "IEX", "BSE", "ANGELONE", "PAYTM", "POLICYBZR", "NYKAA",
        "IRFC", "RVNL", "IRCON", "NBCC", "HUDCO", "SJVN", "NHPC", "PFC", "RECLTD",
        "TATAPOWER", "SUZLON", "IDEA", "ZEEL", "DELHIVERY", "MAZDOCK", "COCHINSHIP", "BDL"
    ]),
    "Banking & Financials": _ns([
        "HDFCBANK", "ICICIBANK", "SBIN", "KOTAKBANK", "AXISBANK", "INDUSINDBK", "BANKBARODA",
        "PNB", "CANBK", "FEDERALBNK", "IDFCFIRSTB", "AUBANK", "BAJFINANCE", "BAJAJFINSV",
        "CHOLAFIN", "SHRIRAMFIN", "MUTHOOTFIN", "LICHSGFIN", "PFC", "RECLTD", "SBILIFE",
        "HDFCLIFE", "ICICIPRULI", "ICICIGI", "IIFL", "MANAPPURAM", "PEL", "M&MFIN"
    ]),
    "IT & Tech": _ns([
        "TCS", "INFY", "HCLTECH", "WIPRO", "TECHM", "LTIM", "MPHASIS", "PERSISTENT",
        "COFORGE", "LTTS", "OFSS", "KPITTECH", "TATAELXSI", "CYIENT", "SONATSOFTW",
        "BIRLASOFT", "ZENSARTECH", "NEWGEN", "HAPPSTMNDS", "INTELLECT"
    ]),
}


# ---------------------------------------------------------------------------
# Indicator helpers
# ---------------------------------------------------------------------------
def format_volume(v):
    """Format volume in Indian convention (K / L / Cr)"""
    try:
        if v is None or pd.isna(v) or v <= 0:
            return "N/A"
        v = float(v)
        if v >= 1e7:
            return f"{v/1e7:.2f} Cr"
        if v >= 1e5:
            return f"{v/1e5:.2f} L"
        if v >= 1e3:
            return f"{v/1e3:.1f} K"
        return f"{v:,.0f}"
    except Exception:
        return "N/A"


# ---------------------------------------------------------------------------
# Batch data fetching
# ---------------------------------------------------------------------------
def _batch_download(tickers_tuple, interval, period):
    """Shared batch downloader returning {ticker: DataFrame}"""
    tickers = list(tickers_tuple)
    out = {}
    if not tickers:
        return out
    try:
        data = yf.download(
            tickers=" ".join(tickers),
            period=period,
            interval=interval,
            group_by="ticker",
            auto_adjust=False,
            threads=True,
            progress=False,
            prepost=False
        )
    except Exception:
        return out

    if data is None or len(data) == 0:
        return out

    try:
        if isinstance(data.columns, pd.MultiIndex):
            for t in tickers:
                try:
                    sub = data[t].dropna(how="all")
                    if not sub.empty and len(sub) > 5:
                        out[t] = sub
                except Exception:
                    continue
        else:
            if len(tickers) == 1:
                sub = data.dropna(how="all")
                if not sub.empty:
                    out[tickers[0]] = sub
    except Exception:
        pass
    return out


# ---------------------------------------------------------------------------
# EARNINGS CALENDAR + VALUE + 52-WEEK HIGH ENGINE
# ---------------------------------------------------------------------------
# Three criteria only:
#
#   1. Price is approaching its 52-week high
#   2. Price is below fair value (undervalued)
#   3. Earnings fall inside a chosen window - either due in the next N days,
#      or already reported in the last N days
#
# No breakout structure, no momentum indicators, no timeframe scanning.
# ---------------------------------------------------------------------------

EARNINGS_MODES = {
    "Reported in last N days (post-earnings drift)": "reported",
    "Due in next N days (pre-earnings run-up)": "upcoming",
    "Either side of earnings": "either",
    "No earnings filter": "off",
}


@st.cache_data(ttl=900, show_spinner=False)
def fetch_daily_history_batch(tickers_tuple, period="1y"):
    """Daily OHLCV for the 52-week high calculation. Cached 15 minutes."""
    return _batch_download(tickers_tuple, "1d", period)


# ---------------------------------------------------------------------------
# PEER-AVERAGE INDUSTRY P/E
# ---------------------------------------------------------------------------
@st.cache_data(ttl=3600, show_spinner=False)
def compute_peer_industry_pe(industry, max_sample=60, pe_cap=200.0):
    """
    Mean trailing P/E of the stocks actually in this industry.

    Stocks with no P/E are excluded, not treated as zero. A missing P/E on
    Yahoo almost always means negative or nil earnings, and averaging those
    in as zeros would drag every fair value down.

    Also excluded: non-positive P/E (loss-making, where the ratio carries no
    valuation meaning) and anything above `pe_cap`, since one 900x outlier
    moves the mean of a 20-stock industry by 45 points on its own.
    """
    result = {'mean': None, 'median': None, 'n': 0, 'excluded_missing': 0,
              'excluded_negative': 0, 'excluded_outlier': 0, 'values': [],
              'sample_size': 0}
    try:
        stocks = get_stocks_by_category(industry)
        if not stocks:
            return result

        tickers = list(stocks.keys())[:max_sample]
        result['sample_size'] = len(tickers)
        values = []

        for ticker in tickers:
            try:
                f = get_stock_fundamentals(ticker)
            except Exception:
                f = None
            if not f:
                result['excluded_missing'] += 1
                continue
            pe = f.get('trailing_pe')
            if pe is None or (isinstance(pe, float) and pd.isna(pe)):
                result['excluded_missing'] += 1
                continue
            pe = float(pe)
            if pe <= 0:
                result['excluded_negative'] += 1
                continue
            if pe > pe_cap:
                result['excluded_outlier'] += 1
                continue
            values.append(pe)

        if values:
            result['values'] = sorted(values)
            result['n'] = len(values)
            result['mean'] = float(np.mean(values))
            result['median'] = float(np.median(values))
    except Exception:
        pass
    return result


# ============================================================================
# YAHOO INDUSTRY LIST AND LIVE PEER MULTIPLES (Manual Valuation)
# ============================================================================
YF_INDUSTRIES = {sector: sorted(names) for sector, names in
                 yf.const.EQUITY_SCREENER_EQ_MAP['industry'].items()}


def match_yf_industry(name):
    """Return (sector, industry) in yfinance's spelling, or (None, None)."""
    def key(x):
        return re.sub(r'[^a-z0-9]', '', str(x).lower())
    for sector, names in YF_INDUSTRIES.items():
        for industry in names:
            if key(industry) == key(name):
                return sector, industry
    return None, None


@st.cache_data(ttl=21600, show_spinner=False)
def _yf_peer_quotes(industry):
    """NSE quotes for one industry. Errors are raised, so they are not cached."""
    query = yf.EquityQuery('and', [
        yf.EquityQuery('eq', ['region', 'in']),
        yf.EquityQuery('eq', ['exchange', 'NSI']),
        yf.EquityQuery('eq', ['industry', industry]),
    ])
    res = yf.screen(query, size=250, sortField='intradaymarketcap', sortAsc=False)
    return res.get('quotes', [])


def yf_industry_multiples(industry, pe_cap=200.0, min_n=3):
    """Mean P/E and median P/B of the listed peers. None where too few report it."""
    out = {'pe': None, 'pb': None, 'pe_n': 0, 'pb_n': 0, 'error': None}
    try:
        quotes = _yf_peer_quotes(industry)
    except Exception as e:
        out['error'] = str(e)[:100]
        return out
    for name, field, cap, agg in (('pe', 'trailingPE', pe_cap, np.mean),
                                  ('pb', 'priceToBook', 50.0, np.median)):
        values = [q[field] for q in quotes
                  if isinstance(q.get(field), (int, float)) and 0 < q[field] <= cap]
        out[name + '_n'] = len(values)
        if len(values) >= min_n:
            out[name] = round(float(agg(values)), 2)
    return out


# ---------------------------------------------------------------------------
# EARNINGS DATES - MULTI-SOURCE FALLBACK CHAIN
# ---------------------------------------------------------------------------
# Yahoo has no earnings dates for large parts of the NSE mid and small cap
# universe. Each source below is tried in turn and the winner is recorded in
# the 'source' field so you can see how a date was obtained.
# ---------------------------------------------------------------------------

# SEBI LODR Regulation 33: quarterly results must be filed within 45 days of
# the quarter end (60 days for the final quarter of the financial year).
SEBI_FILING_LAG_DAYS = 45
SEBI_Q4_FILING_LAG_DAYS = 60


def _earnings_from_info(ticker):
    """Source 3: the earnings timestamps buried in the already-cached info dict."""
    try:
        info, err = fetch_stock_data(ticker)
        if err or not info:
            return None, None
        nxt = last = None
        for key in ('earningsTimestamp', 'earningsTimestampStart', 'earningsTimestampEnd'):
            ts = info.get(key)
            if not ts:
                continue
            try:
                d = pd.Timestamp(int(ts), unit='s')
            except Exception:
                continue
            now = pd.Timestamp.now()
            if d > now:
                nxt = d if nxt is None or d < nxt else nxt
            else:
                last = d if last is None or d > last else last
        return nxt, last
    except Exception:
        return None, None


def _earnings_from_quarter_end(ticker):
    """
    Source 4: infer the announcement from the most recent reported quarter.

    Yahoo exposes the quarter END date even when it has no announcement date.
    Adding the statutory filing lag gives an approximation - clearly flagged as
    estimated, never presented as a confirmed date.
    """
    try:
        info, err = fetch_stock_data(ticker)
        q_end = None
        if not err and info:
            ts = info.get('mostRecentQuarter')
            if ts:
                try:
                    q_end = pd.Timestamp(int(ts), unit='s')
                except Exception:
                    q_end = None

        if q_end is None:
            tk = yf.Ticker(ticker)
            for attr in ('quarterly_income_stmt', 'quarterly_financials'):
                try:
                    qdf = getattr(tk, attr)
                    if qdf is not None and not qdf.empty:
                        cols = [pd.Timestamp(c) for c in qdf.columns]
                        q_end = max(cols)
                        break
                except Exception:
                    continue

        if q_end is None:
            return None, None, None

        # Q4 (financial year ending March in India) gets the longer window
        lag = SEBI_Q4_FILING_LAG_DAYS if q_end.month == 3 else SEBI_FILING_LAG_DAYS
        deadline = q_end + pd.Timedelta(days=lag)
        now = pd.Timestamp.now()

        # The filing deadline for the most recent quarter end may not have
        # arrived yet. In that case it is the NEXT expected announcement, and
        # the last one belongs to the quarter before it - otherwise a stock
        # reports a "last earnings" date that has not happened.
        if deadline > now:
            est_next = deadline
            prev_q_end = q_end - pd.Timedelta(days=91)
            prev_lag = SEBI_Q4_FILING_LAG_DAYS if prev_q_end.month == 3 else SEBI_FILING_LAG_DAYS
            est_last = prev_q_end + pd.Timedelta(days=prev_lag)
            if est_last > now:
                est_last = None
        else:
            est_last = deadline
            next_q_end = q_end + pd.Timedelta(days=91)
            next_lag = SEBI_Q4_FILING_LAG_DAYS if next_q_end.month == 3 else SEBI_FILING_LAG_DAYS
            est_next = next_q_end + pd.Timedelta(days=next_lag)

        return est_next, est_last, q_end
    except Exception:
        return None, None, None


@st.cache_data(ttl=21600, show_spinner=False)
def _earnings_from_nse(symbol):
    """
    Source 5: NSE India board-meeting calendar. OFF by default.

    NSE requires a cookie handshake and blocks most datacentre IP ranges, so
    this frequently fails from Streamlit Cloud and other hosted environments.
    It is opt-in for that reason, and every failure is silent.
    """
    try:
        import requests
    except Exception:
        return None, None

    base = "https://www.nseindia.com"
    headers = {
        "User-Agent": ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                       "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"),
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": f"{base}/get-quotes/equity?symbol={symbol}",
    }
    try:
        sess = requests.Session()
        sess.headers.update(headers)
        sess.get(base, timeout=6)                      # cookie handshake
        sess.get(f"{base}/get-quotes/equity?symbol={symbol}", timeout=6)

        for url in (f"{base}/api/top-corp-info?symbol={symbol}&market=equities",
                    f"{base}/api/quote-equity?symbol={symbol}&section=corp_info"):
            try:
                r = sess.get(url, timeout=8)
                if r.status_code != 200:
                    continue
                payload = r.json()
            except Exception:
                continue

            meetings = []
            def walk(node):
                if isinstance(node, dict):
                    if any(k in node for k in ('meetingdate', 'bm_date', 'meetingDate')):
                        meetings.append(node)
                    for v in node.values():
                        walk(v)
                elif isinstance(node, list):
                    for v in node:
                        walk(v)
            walk(payload)

            dates = []
            for m in meetings:
                purpose = " ".join(str(v) for v in m.values()).lower()
                if 'result' not in purpose and 'financial' not in purpose:
                    continue
                raw = m.get('meetingdate') or m.get('bm_date') or m.get('meetingDate')
                if not raw:
                    continue
                for fmt in ("%d-%b-%Y", "%Y-%m-%d", "%d-%m-%Y", "%d %b %Y"):
                    try:
                        dates.append(pd.Timestamp(datetime.strptime(str(raw).strip(), fmt)))
                        break
                    except Exception:
                        continue

            if dates:
                now = pd.Timestamp.now()
                future = [d for d in dates if d > now]
                past = [d for d in dates if d <= now]
                return (min(future) if future else None), (max(past) if past else None)
    except Exception:
        pass
    return None, None


@st.cache_data(ttl=3600, show_spinner=False)
def fetch_earnings_calendar(ticker, allow_nse=False, allow_estimate=True):
    """
    Next and most recent earnings dates, trying every available source.

    Source order, best first:
      1. Yahoo earnings_dates    - confirmed announcement dates
      2. Yahoo calendar          - confirmed next date
      3. Yahoo info timestamps   - free, already cached with the info dict
      4. NSE board meetings      - opt-in, often blocked from cloud hosts
      5. Quarter-end + SEBI lag  - ESTIMATE, flagged as such
    """
    out = {'next_date': None, 'days_to_next': None, 'last_date': None,
           'days_since_last': None, 'surprise_pct': None,
           'source': 'None', 'estimated': False}

    # ---- 1. Yahoo earnings_dates ----
    try:
        tk = yf.Ticker(ticker)
        try:
            df = tk.get_earnings_dates(limit=16)
        except Exception:
            df = None

        if df is not None and not df.empty:
            idx = pd.to_datetime(df.index)
            tz = getattr(idx, 'tz', None)
            now = pd.Timestamp.now(tz=tz) if tz is not None else pd.Timestamp.now()

            surprise_col = next((c for c in df.columns if 'surprise' in str(c).lower()), None)
            reported_col = next((c for c in df.columns if 'reported' in str(c).lower()), None)

            future = [d for d in idx if d > now]
            past = [d for d in idx if d <= now]

            if future:
                nxt = min(future)
                out['next_date'] = nxt
                out['days_to_next'] = int((nxt - now).days)
            if past:
                last = max(past)
                if reported_col is not None and reported_col in df.columns:
                    reported = [d for d in past if pd.notna(df.loc[d, reported_col])]
                    if reported:
                        last = max(reported)
                out['last_date'] = last
                out['days_since_last'] = int((now - last).days)
                if surprise_col is not None and surprise_col in df.columns:
                    val = df.loc[last, surprise_col]
                    if pd.notna(val):
                        out['surprise_pct'] = float(val)
            if out['next_date'] is not None or out['last_date'] is not None:
                out['source'] = 'Yahoo earnings'
    except Exception:
        pass

    # ---- 2. Yahoo calendar (next date only) ----
    if out['next_date'] is None:
        try:
            cal = yf.Ticker(ticker).calendar
            dates = None
            if isinstance(cal, dict):
                dates = cal.get('Earnings Date')
            elif cal is not None and hasattr(cal, 'index') and 'Earnings Date' in cal.index:
                dates = cal.loc['Earnings Date'].tolist()
            if dates:
                if not isinstance(dates, (list, tuple)):
                    dates = [dates]
                nxt = pd.Timestamp(min(dates))
                now = pd.Timestamp.now()
                if nxt > now:
                    out['next_date'] = nxt
                    out['days_to_next'] = int((nxt - now).days)
                    if out['source'] == 'None':
                        out['source'] = 'Yahoo calendar'
        except Exception:
            pass

    # ---- 3. Yahoo info timestamps ----
    if out['next_date'] is None or out['last_date'] is None:
        nxt, last = _earnings_from_info(ticker)
        now = pd.Timestamp.now()
        if out['next_date'] is None and nxt is not None:
            out['next_date'] = nxt
            out['days_to_next'] = int((nxt - now).days)
            if out['source'] == 'None':
                out['source'] = 'Yahoo info'
        if out['last_date'] is None and last is not None:
            out['last_date'] = last
            out['days_since_last'] = int((now - last).days)
            if out['source'] == 'None':
                out['source'] = 'Yahoo info'

    # ---- 4. NSE board meetings (opt-in) ----
    if allow_nse and (out['next_date'] is None or out['last_date'] is None):
        sym = ticker.replace('.NS', '').replace('.BO', '')
        nxt, last = _earnings_from_nse(sym)
        now = pd.Timestamp.now()
        if out['next_date'] is None and nxt is not None:
            out['next_date'] = nxt
            out['days_to_next'] = int((nxt - now).days)
            out['source'] = 'NSE'
        if out['last_date'] is None and last is not None:
            out['last_date'] = last
            out['days_since_last'] = int((now - last).days)
            if out['source'] in ('None',):
                out['source'] = 'NSE'

    # ---- 5. Quarter end + statutory filing lag (ESTIMATE) ----
    if allow_estimate and (out['next_date'] is None or out['last_date'] is None):
        est_next, est_last, q_end = _earnings_from_quarter_end(ticker)
        now = pd.Timestamp.now()
        if out['last_date'] is None and est_last is not None:
            out['last_date'] = est_last
            out['days_since_last'] = int((now - est_last).days)
            out['estimated'] = True
            out['source'] = f"≈ Q-end {q_end.strftime('%b-%Y')}" if q_end is not None else "≈ Estimated"
        if out['next_date'] is None and est_next is not None and est_next > now:
            out['next_date'] = est_next
            out['days_to_next'] = int((est_next - now).days)
            out['estimated'] = True
            if out['source'] == 'None':
                out['source'] = "≈ Estimated"

    return out


# ---------------------------------------------------------------------------
# MANUAL FAIR VALUE CALCULATOR
# ---------------------------------------------------------------------------
def render_manual_fair_value(results_key, key_prefix="mfv"):
    """
    Override the model's fair value for any row in the results table.

    The model blends a P/E and a P/B estimate off industry benchmarks. When
    those inputs are stale or distorted - a trailing EPS from a bad quarter,
    a book value that has since been written down - this lets you substitute
    your own numbers and push the result straight back into the table.
    """
    df = st.session_state.get(results_key)
    if df is None or getattr(df, 'empty', True) or 'Ticker' not in df.columns:
        return

    with st.expander("🧮 Manual Fair Value Calculator"):
        options = [f"{r['Ticker']} — {r.get('Name', '')}" for _, r in df.iterrows()]
        picked = st.selectbox("Stock", options, key=f"{key_prefix}_pick")
        ticker = picked.split(" — ")[0].strip()

        row = df[df['Ticker'] == ticker]
        if row.empty:
            return
        row = row.iloc[0]

        fundamentals = None
        try:
            fundamentals = get_stock_fundamentals(ticker)
        except Exception:
            pass

        ltp = float(row['LTP']) if pd.notna(row.get('LTP')) else 0.0
        eps_default = float(fundamentals.get('trailing_eps') or 0.0) if fundamentals else 0.0
        bv_default = float(fundamentals.get('book_value') or 0.0) if fundamentals else 0.0
        pe_default = float(fundamentals.get('trailing_pe') or 0.0) if fundamentals else 0.0

        industry = None
        try:
            si = get_stock_info(ticker)
            industry = si['category'] if si else (fundamentals.get('industry') if fundamentals else None)
        except Exception:
            pass
        bench = {}
        try:
            bench = get_industry_benchmarks(industry or 'Other',
                                            (fundamentals or {}).get('cap_type', 'Large'))
        except Exception:
            bench = {}

        st.caption(f"**{ticker}** · LTP ₹{ltp:,.2f} · Industry: {industry or 'Unknown'} · "
                   f"Current P/E {pe_default:,.2f} · Model fair value "
                   f"{'₹{:,.2f}'.format(row['Fair Value']) if pd.notna(row.get('Fair Value')) else 'N/A'}")

        c1, c2, c3 = st.columns(3)
        with c1:
            eps = st.number_input("EPS (₹)", value=float(round(eps_default, 2)),
                                  step=0.5, format="%.2f", key=f"{key_prefix}_eps")
            target_pe = st.number_input("Target P/E", value=float(round(bench.get('pe', 18.0), 2)),
                                        min_value=0.0, step=0.5, format="%.2f",
                                        key=f"{key_prefix}_pe")
        with c2:
            bv = st.number_input("Book Value / share (₹)", value=float(round(bv_default, 2)),
                                 step=1.0, format="%.2f", key=f"{key_prefix}_bv")
            target_pb = st.number_input("Target P/B", value=float(round(bench.get('pb', 2.5), 2)),
                                        min_value=0.0, step=0.1, format="%.2f",
                                        key=f"{key_prefix}_pb")
        with c3:
            pe_weight = st.slider("Weight on P/E method", 0, 100, 70, 5,
                                  key=f"{key_prefix}_w") / 100.0
            margin = st.slider("Margin of safety %", 0, 50, 0, 5,
                               key=f"{key_prefix}_mos",
                               help="Discounts the computed fair value before "
                                    "the upside is calculated.")

        pe_fv = eps * target_pe if eps and target_pe else None
        pb_fv = bv * target_pb if bv and target_pb else None

        if pe_fv is not None and pb_fv is not None:
            fv = pe_weight * pe_fv + (1 - pe_weight) * pb_fv
        else:
            fv = pe_fv if pe_fv is not None else pb_fv

        if fv is not None and fv > 0:
            fv = fv * (1 - margin / 100.0)
            upside = ((fv - ltp) / ltp * 100) if ltp else None

            r1, r2, r3 = st.columns(3)
            r1.metric("P/E fair value", f"₹{pe_fv:,.2f}" if pe_fv else "N/A")
            r2.metric("P/B fair value", f"₹{pb_fv:,.2f}" if pb_fv else "N/A")
            r3.metric("Blended fair value", f"₹{fv:,.2f}",
                      delta=f"{upside:+.1f}% vs LTP" if upside is not None else None)

            b1, b2 = st.columns(2)
            with b1:
                if st.button("✅ Apply to results table", key=f"{key_prefix}_apply",
                             use_container_width=True, type="primary"):
                    d = st.session_state[results_key].copy()
                    mask = d['Ticker'] == ticker
                    d.loc[mask, 'Fair Value'] = fv
                    d.loc[mask, 'Upside %'] = upside
                    d.loc[mask, 'Value Tag'] = get_valuation_tag(upside)
                    if 'FV Source' in d.columns:
                        d.loc[mask, 'FV Source'] = '🧮 Manual'
                    st.session_state[results_key] = d
                    st.rerun()
            with b2:
                if st.button("↩️ Revert this row to model", key=f"{key_prefix}_revert",
                             use_container_width=True):
                    d = st.session_state[results_key].copy()
                    mask = d['Ticker'] == ticker
                    try:
                        f2 = get_stock_fundamentals(ticker)
                        fv2 = calculate_fair_value(f2, industry or 'Other',
                                                   f2.get('cap_type', 'Large'))
                        up2 = ((fv2 - f2['price']) / f2['price'] * 100) if fv2 else None
                        d.loc[mask, 'Fair Value'] = fv2
                        d.loc[mask, 'Upside %'] = up2
                        d.loc[mask, 'Value Tag'] = get_valuation_tag(up2)
                        if 'FV Source' in d.columns:
                            d.loc[mask, 'FV Source'] = 'Model'
                        st.session_state[results_key] = d
                        st.rerun()
                    except Exception:
                        st.warning("Could not recompute the model value for this stock.")
        else:
            st.info("Enter an EPS with a target P/E, or a book value with a target P/B.")


def compute_52w_features(df):
    """Price position against the 52-week high, plus volume context."""
    try:
        if df is None or len(df) < 60:
            return None
        d = df[['High', 'Low', 'Close', 'Volume']].dropna(subset=['Close'])
        if len(d) < 60:
            return None

        window = d.iloc[-252:] if len(d) >= 252 else d
        high_52w = float(window['High'].max())
        low_52w = float(window['Low'].min())
        price = float(d['Close'].iloc[-1])
        if high_52w <= 0 or price <= 0:
            return None

        volume = d['Volume'].fillna(0)
        last_vol = float(volume.iloc[-1])
        avg_vol = float(volume.rolling(20).mean().iloc[-1]) if len(volume) >= 20 else last_vol
        prev_close = float(d['Close'].iloc[-2]) if len(d) > 1 else price

        # Negative = below the high. -2.0 means 2% under the 52-week high.
        pct_from_high = (price - high_52w) / high_52w * 100

        return {
            'price': price,
            'high_52w': high_52w,
            'low_52w': low_52w,
            'pct_from_high': pct_from_high,
            'pct_from_low': (price - low_52w) / low_52w * 100 if low_52w > 0 else None,
            'last_volume': last_vol,
            'avg_volume': avg_vol,
            'rel_volume': (last_vol / avg_vol) if avg_vol > 0 else 0.0,
            'chg_pct': (price - prev_close) / prev_close * 100 if prev_close else 0.0,
            'last_bar': d.index[-1],
        }
    except Exception:
        return None


def earnings_window_passes(cal, mode, upcoming_days, reported_days):
    """Apply the chosen earnings-window rule. Returns (passes, status_label)."""
    d_next = cal.get('days_to_next')
    d_last = cal.get('days_since_last')

    upcoming = d_next is not None and 0 <= d_next <= upcoming_days
    reported = d_last is not None and 0 <= d_last <= reported_days

    if mode == "off":
        # No window applies here, so report the real dates rather than
        # pretending a stock 45 days from earnings has no date at all.
        if d_next is not None and d_last is not None:
            return True, (f"🔜 In {d_next}d" if d_next <= d_last else f"✅ {d_last}d ago")
        if d_next is not None:
            return True, f"🔜 In {d_next}d"
        if d_last is not None:
            return True, f"✅ {d_last}d ago"
        return True, "— No date"

    if mode == "upcoming":
        return upcoming, (f"🔜 In {d_next}d" if upcoming else "")

    if mode == "reported":
        return reported, (f"✅ {d_last}d ago" if reported else "")

    # either
    if upcoming and reported:
        return True, f"🔁 {d_last}d ago → {d_next}d"
    if upcoming:
        return True, f"🔜 In {d_next}d"
    if reported:
        return True, f"✅ {d_last}d ago"
    return False, ""


def run_earnings_value_screener(universe, near_high_pct=5.0, min_upside=15.0,
                                earnings_mode="reported", upcoming_days=30,
                                reported_days=30, min_price=20.0,
                                min_avg_volume=50000, max_results=40,
                                max_valuation_calls=150, chunk_size=25,
                                final_rank="Upside %", allow_nse=False,
                                allow_estimate=True):
    """
    Three-stage funnel, ordered cheapest first.

      1. Daily bars, batched  - 52-week high proximity, price, liquidity
      2. Fair value           - per ticker, cached, only on stage-1 survivors
      3. Earnings calendar    - per ticker, cached, only on stage-2 survivors

    Stages 2 and 3 are per-ticker calls, so the ordering matters: stage 1
    typically removes 90% of a universe for the cost of a handful of requests.
    """
    tickers = list(universe.keys())
    total = len(tickers)
    funnel = {'scanned': 0, 'with_data': 0, 'near_high': 0,
              'undervalued': 0, 'earnings_ok': 0, 'final': 0}

    if total == 0:
        return pd.DataFrame(), funnel

    # ---------------- STAGE 1: 52-week high proximity ----------------
    stage1 = []
    progress_bar = st.progress(0)
    status_text = st.empty()
    processed = 0

    for start in range(0, total, chunk_size):
        chunk = tickers[start:start + chunk_size]
        status_text.text(f"📈 Stage 1/3 — 52-week high scan... "
                         f"{processed}/{total} | near high: {len(stage1)}")
        data_map = fetch_daily_history_batch(tuple(chunk), "1y")

        for ticker in chunk:
            processed += 1
            funnel['scanned'] += 1
            try:
                progress_bar.progress(min(processed / total * 0.5, 0.5))
            except Exception:
                pass

            df = data_map.get(ticker)
            if df is None or df.empty:
                continue
            funnel['with_data'] += 1

            feat = compute_52w_features(df)
            if not feat:
                continue
            if feat['price'] < min_price or feat['avg_volume'] < min_avg_volume:
                continue
            # pct_from_high is negative below the high; -near_high_pct is the floor
            if feat['pct_from_high'] < -abs(near_high_pct):
                continue

            funnel['near_high'] += 1
            stage1.append({'ticker': ticker, 'feat': feat})

    # Closest to the high first, then cap the per-ticker work that follows
    stage1.sort(key=lambda c: c['feat']['pct_from_high'], reverse=True)
    stage1 = stage1[:max_valuation_calls]

    # ---------------- STAGE 2: valuation ----------------
    rows = []
    for n, c in enumerate(stage1):
        ticker, feat = c['ticker'], c['feat']
        try:
            progress_bar.progress(min(0.5 + (n + 1) / max(len(stage1), 1) * 0.3, 0.8))
            status_text.text(f"💰 Stage 2/3 — valuing... {n + 1}/{len(stage1)} — {ticker}")
        except Exception:
            pass

        fair_value = upside = pe_ratio = cap_type = market_cap = None
        try:
            fundamentals = get_stock_fundamentals(ticker)
            if fundamentals and fundamentals.get('price'):
                stock_info = get_stock_info(ticker)
                industry = stock_info['category'] if stock_info else fundamentals.get('industry', 'Other')
                cap_type = fundamentals.get('cap_type', 'Large')
                pe_ratio = fundamentals.get('trailing_pe')
                market_cap = fundamentals.get('market_cap')
                fv = calculate_fair_value(fundamentals, industry, cap_type)
                if fv and fv > 0:
                    ref = fundamentals['price']
                    up = ((fv - ref) / ref) * 100
                    if -95 <= up <= 350:
                        fair_value, upside = fv, up
        except Exception:
            pass

        if upside is None or upside < min_upside:
            continue
        funnel['undervalued'] += 1

        rows.append({
            'ticker': ticker, 'feat': feat, 'fair_value': fair_value,
            'upside': upside, 'pe_ratio': pe_ratio, 'cap_type': cap_type,
            'market_cap': market_cap
        })

    # ---------------- STAGE 3: earnings calendar ----------------
    final_rows = []
    for n, r in enumerate(rows):
        ticker, feat = r['ticker'], r['feat']
        try:
            progress_bar.progress(min(0.8 + (n + 1) / max(len(rows), 1) * 0.2, 1.0))
            status_text.text(f"📅 Stage 3/3 — earnings dates... {n + 1}/{len(rows)} — {ticker}")
        except Exception:
            pass

        cal = fetch_earnings_calendar(ticker, allow_nse=allow_nse,
                                      allow_estimate=allow_estimate)
        passes, status = earnings_window_passes(cal, earnings_mode,
                                                upcoming_days, reported_days)
        if not passes:
            continue
        funnel['earnings_ok'] += 1

        surprise = cal.get('surprise_pct')
        if surprise is None:
            surprise_tag = "—"
        elif surprise > 0:
            surprise_tag = f"🟢 Beat {surprise:+.1f}%"
        elif surprise < 0:
            surprise_tag = f"🔴 Miss {surprise:+.1f}%"
        else:
            surprise_tag = "⚪ In line"

        final_rows.append({
            'Ticker': ticker,
            'Name': universe.get(ticker, ticker),
            'LTP': feat['price'],
            'Chg %': feat['chg_pct'],
            '52W High': feat['high_52w'],
            'From High %': feat['pct_from_high'],
            'Fair Value': r['fair_value'],
            'Upside %': r['upside'],
            'Value Tag': get_valuation_tag(r['upside']),
            'FV Source': 'Model',
            'Earnings': status,
            'Date Source': cal.get('source', 'None'),
            'Estimated': bool(cal.get('estimated')),
            'Next Earnings': cal['next_date'].strftime('%d-%b-%Y') if cal.get('next_date') is not None else 'N/A',
            'Days To': cal.get('days_to_next'),
            'Last Earnings': cal['last_date'].strftime('%d-%b-%Y') if cal.get('last_date') is not None else 'N/A',
            'Days Since': cal.get('days_since_last'),
            'Last Surprise': surprise_tag,
            'Surprise %': surprise,
            'Volume': feat['last_volume'],
            'Avg Volume': feat['avg_volume'],
            'Rel Vol': feat['rel_volume'],
            'From Low %': feat['pct_from_low'],
            'PE Ratio': r['pe_ratio'],
            'Cap Type': r['cap_type'],
            'Market Cap': r['market_cap'],
            'As Of': feat['last_bar'].strftime('%d-%b-%Y') if hasattr(feat['last_bar'], 'strftime') else str(feat['last_bar']),
            'Valuation': build_valuation_link(ticker),
        })

    try:
        progress_bar.empty()
        status_text.empty()
    except Exception:
        pass

    if not final_rows:
        return pd.DataFrame(), funnel

    df_out = pd.DataFrame(final_rows)

    if final_rank == "Closest to 52W High":
        df_out = df_out.sort_values('From High %', ascending=False)
    elif final_rank == "Earnings Soonest":
        df_out = df_out.sort_values('Days To', ascending=True, na_position='last')
    elif final_rank == "Best Surprise":
        df_out = df_out.sort_values('Surprise %', ascending=False, na_position='last')
    else:
        df_out = df_out.sort_values('Upside %', ascending=False)

    df_out = df_out.head(max_results).reset_index(drop=True)
    funnel['final'] = len(df_out)
    return df_out, funnel


# ---------------------------------------------------------------------------
# Valuation enrichment (fair value + upside %)
# ---------------------------------------------------------------------------
def get_valuation_tag(upside):
    """Human readable valuation status from the upside percentage"""
    if upside is None or pd.isna(upside):
        return "❔ No Data"
    if upside > 25:
        return "🚀 Deep Value"
    if upside > 15:
        return "✅ Undervalued"
    if upside > 0:
        return "📥 Fairly Valued"
    if upside > -10:
        return "⏸️ Slightly Rich"
    return "⚠️ Overvalued"


def enrich_with_valuation(rows, show_progress=True):
    """
    Attach fair value and upside to breakout candidates.

    DISPLAY ONLY. Nothing here can remove a stock from the results - the
    screener is purely technical, and these columns exist so you can see what
    you are buying, not to veto a valid setup. Runs after the technical and
    trend gates, so the per-ticker calls only touch survivors, and
    fetch_stock_data() is cached for an hour.
    """
    if not rows:
        return rows

    total = len(rows)
    progress_bar = st.progress(0) if show_progress else None
    status_text = st.empty() if show_progress else None

    for n, row in enumerate(rows):
        ticker = row['Ticker']
        if show_progress:
            try:
                progress_bar.progress(min((n + 1) / total, 1.0))
                status_text.text(f"💰 Fetching fair value... {n + 1}/{total} — {ticker}")
            except Exception:
                pass

        fair_value = upside = pe_ratio = market_cap = cap_type = None

        try:
            fundamentals = get_stock_fundamentals(ticker)
            if fundamentals and fundamentals.get('price'):
                stock_info = get_stock_info(ticker)
                industry = stock_info['category'] if stock_info else fundamentals.get('industry', 'Other')
                cap_type = fundamentals.get('cap_type', 'Large')
                pe_ratio = fundamentals.get('trailing_pe')
                market_cap = fundamentals.get('market_cap')

                fv = calculate_fair_value(fundamentals, industry, cap_type)
                if fv and fv > 0:
                    ref = fundamentals['price']
                    up = ((fv - ref) / ref) * 100
                    if -95 <= up <= 350:
                        fair_value, upside = fv, up
        except Exception:
            pass

        row['Fair Value'] = fair_value
        row['Upside %'] = upside
        row['Value Tag'] = get_valuation_tag(upside)
        row['PE Ratio'] = pe_ratio
        row['Market Cap'] = market_cap
        row['Cap Type'] = cap_type

    if show_progress:
        try:
            progress_bar.empty()
            status_text.empty()
        except Exception:
            pass

    return rows


# ---------------------------------------------------------------------------
# MAIN SCREENER PIPELINE
# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# Deep-link helpers: jump from screener result row -> valuation screen
# ---------------------------------------------------------------------------
def build_valuation_link(ticker):
    """Build a deep link that opens the Individual Analysis (valuation) screen"""
    try:
        base = st.session_state.get("app_base_url", "").strip().rstrip("/")
    except Exception:
        base = ""
    query = f"?mode=valuation&ticker={quote(str(ticker))}"
    return f"{base}{query}" if base else query


def _get_query_param(name):
    """Read a URL query parameter across Streamlit versions"""
    val = None
    try:
        val = st.query_params.get(name)
    except Exception:
        try:
            val = st.experimental_get_query_params().get(name)
        except Exception:
            val = None
    if isinstance(val, list):
        val = val[0] if val else None
    return val


def render_valuation_jump(results_df, key_prefix):
    """Fallback in-app navigation to the valuation screen for any screened ticker"""
    if results_df is None or results_df.empty or 'Ticker' not in results_df.columns:
        return
    st.markdown("##### 🔗 Open Valuation Screen")
    c1, c2 = st.columns([3, 1])
    with c1:
        options = [f"{r['Ticker']} — {r.get('Name', '')}" for _, r in results_df.iterrows()]
        picked = st.selectbox(
            "Select a screened stock to run full valuation",
            options,
            key=f"{key_prefix}_val_pick",
            label_visibility="collapsed"
        )
    with c2:
        if st.button("📊 Open Valuation", key=f"{key_prefix}_val_btn",
                     use_container_width=True, type="primary"):
            chosen = picked.split(" — ")[0].strip()
            st.session_state["_pending_mode"] = "📈 Individual Analysis"
            st.session_state["input_method_radio"] = "✏️ Direct Ticker"
            st.session_state["deeplink_ticker"] = chosen
            st.session_state["auto_analyze"] = True
            st.rerun()


def valuation_column_config(extra=None):
    """Column config that renders the Valuation column as a clickable link"""
    cfg = {}
    try:
        cfg["Valuation"] = st.column_config.LinkColumn(
            "Valuation",
            display_text="📊 Analyze",
            help="Open this stock in the Individual Analysis / valuation screen"
        )
    except Exception:
        cfg = {}
    if extra and cfg:
        cfg.update(extra)
    return cfg


# ============================================================================
# NEWS SENTIMENT INDUSTRY SCREENER
# ============================================================================

# --- Multi-word financial phrases (checked FIRST, highest signal) ------------
# Unigram scoring cannot capture these: "beats" alone is ambiguous, but
# "beats estimates" is unambiguous. Phrases override individual word scores.
FIN_PHRASES = {
    # ---- Strongly positive -------------------------------------------------
    "beats estimates": 3.0, "beat estimates": 3.0, "beats expectations": 3.0,
    "beat expectations": 3.0, "tops estimates": 3.0, "topped estimates": 3.0,
    "better than expected": 2.8, "ahead of estimates": 2.6, "earnings beat": 3.0,
    "raises guidance": 3.2, "raised guidance": 3.2, "hikes guidance": 3.2,
    "raises outlook": 3.0, "raised outlook": 3.0, "upgrades outlook": 2.8,
    "record profit": 3.2, "record revenue": 3.0, "record high": 2.6,
    "all time high": 2.8, "all-time high": 2.8, "life high": 2.6,
    "52 week high": 2.2, "multi year high": 2.2,
    "order win": 2.8, "order wins": 2.8, "bags order": 2.8, "wins order": 2.8,
    "wins contract": 2.8, "bags contract": 2.8, "secures contract": 2.6,
    "new order": 2.0, "order book": 1.4, "order inflow": 1.8,
    "dividend hike": 2.4, "special dividend": 2.2, "bonus issue": 2.0,
    "buyback": 2.2, "share buyback": 2.4, "stock split": 1.2,
    "profit rises": 2.6, "profit jumps": 3.0, "profit surges": 3.2,
    "profit doubles": 3.4, "revenue jumps": 2.8, "revenue surges": 3.0,
    "margin expansion": 2.6, "margins expand": 2.6, "margin improvement": 2.4,
    "debt reduction": 2.4, "debt free": 2.6, "deleveraging": 2.0,
    "turns profitable": 3.0, "returns to profit": 3.0, "back in black": 2.8,
    "capacity expansion": 2.0, "new plant": 1.6, "greenfield": 1.4,
    "strategic partnership": 2.0, "joint venture": 1.6, "acquisition": 1.4,
    "stake buy": 1.8, "open offer": 1.6, "fund raise": 1.0,
    "target price raised": 2.8, "price target raised": 2.8,
    "rating upgrade": 3.0, "upgraded to buy": 3.2, "initiates coverage": 1.2,
    "outperform rating": 2.4, "overweight rating": 2.2, "accumulate rating": 1.8,
    "strong demand": 2.4, "demand revival": 2.4, "demand recovery": 2.4,
    "volume growth": 2.0, "market share gain": 2.4, "gains market share": 2.4,
    "cost savings": 1.8, "operational efficiency": 1.8,
    "government approval": 2.2, "regulatory approval": 2.4, "clearance received": 2.2,
    "usfda approval": 3.0, "drug approval": 2.8, "patent granted": 2.4,
    "successful trial": 2.6, "positive results": 2.4,
    "gst cut": 2.0, "tax benefit": 1.8, "subsidy": 1.4, "incentive scheme": 1.8,
    "pli scheme": 2.0, "policy support": 1.8, "rate cut": 1.6,

    # ---- Strongly negative -------------------------------------------------
    "misses estimates": -3.0, "missed estimates": -3.0, "miss estimates": -3.0,
    "misses expectations": -3.0, "below estimates": -2.8, "earnings miss": -3.0,
    "worse than expected": -2.8, "short of estimates": -2.6,
    "cuts guidance": -3.4, "cut guidance": -3.4, "lowers guidance": -3.4,
    "slashes guidance": -3.6, "cuts outlook": -3.2, "lowers outlook": -3.2,
    "withdraws guidance": -3.4, "profit warning": -3.6, "guidance cut": -3.4,
    "profit falls": -2.6, "profit drops": -2.6, "profit declines": -2.6,
    "profit slumps": -3.0, "profit plunges": -3.2, "profit halves": -3.2,
    "revenue falls": -2.6, "revenue declines": -2.6, "sales decline": -2.4,
    "margin pressure": -2.6, "margin contraction": -2.6, "margins shrink": -2.6,
    "posts loss": -3.0, "reports loss": -3.0, "net loss": -2.8,
    "widens loss": -3.2, "loss widens": -3.2, "slips into loss": -3.2,
    "record low": -2.6, "52 week low": -2.2, "all time low": -2.8,
    "multi year low": -2.2, "lifetime low": -2.6,
    "rating downgrade": -3.0, "downgraded to sell": -3.2, "cut to sell": -3.2,
    "target price cut": -2.8, "price target cut": -2.8, "underperform rating": -2.4,
    "underweight rating": -2.2, "reduce rating": -1.8,
    "order cancellation": -3.0, "contract cancelled": -3.0, "loses contract": -2.8,
    "order book decline": -2.4,
    "debt default": -3.8, "loan default": -3.8, "defaults on": -3.6,
    "insolvency": -3.6, "bankruptcy": -3.8, "nclt": -2.4, "ibc proceedings": -3.0,
    "credit rating downgrade": -3.2, "rating cut": -2.8, "debt burden": -2.4,
    "liquidity crisis": -3.4, "cash crunch": -3.0, "going concern": -3.2,
    "sebi probe": -3.2, "sebi investigation": -3.2, "ed raid": -3.6,
    "income tax raid": -3.4, "cbi probe": -3.4, "tax notice": -2.4,
    "show cause notice": -2.6, "regulatory action": -2.6, "penalty imposed": -2.6,
    "fraud allegation": -3.8, "accounting fraud": -4.0, "auditor resigns": -3.6,
    "resignation of cfo": -2.8, "cfo resigns": -2.8, "ceo resigns": -2.4,
    "promoter pledge": -2.4, "pledged shares": -2.0, "stake sale": -1.4,
    "block deal": -0.8, "promoter selling": -2.2, "insider selling": -2.0,
    "usfda warning": -3.4, "import alert": -3.4, "form 483": -2.8,
    "product recall": -3.0, "plant shutdown": -2.8, "production halt": -2.8,
    "strike": -2.2, "labour unrest": -2.4, "lockout": -2.6,
    "demand slowdown": -2.6, "demand weakness": -2.6, "slowdown": -2.0,
    "cost pressure": -2.0, "input cost": -1.6, "raw material cost": -1.6,
    "market share loss": -2.4, "loses market share": -2.4,
    "delisting": -2.4, "trading halt": -2.4, "circuit breaker": -1.6,
    "lower circuit": -2.6, "upper circuit": 2.6,
}

# --- Single-word financial lexicon ------------------------------------------
FIN_WORDS = {
    # positive
    "surge": 2.6, "surges": 2.6, "surged": 2.6, "soar": 2.8, "soars": 2.8,
    "soared": 2.8, "rally": 2.2, "rallies": 2.2, "rallied": 2.2, "jump": 2.2,
    "jumps": 2.2, "jumped": 2.2, "spike": 1.8, "spikes": 1.8, "climb": 1.6,
    "climbs": 1.6, "rise": 1.4, "rises": 1.4, "rose": 1.4, "gain": 1.6,
    "gains": 1.6, "gained": 1.6, "advance": 1.2, "advances": 1.2, "up": 0.8,
    "higher": 1.2, "outperform": 2.4, "outperforms": 2.4, "beat": 2.2,
    "beats": 2.2, "upgrade": 2.6, "upgrades": 2.6, "upgraded": 2.6,
    "bullish": 2.6, "buy": 1.8, "accumulate": 1.6, "overweight": 1.8,
    "strong": 1.8, "robust": 2.0, "solid": 1.6, "healthy": 1.6, "resilient": 1.6,
    "growth": 1.6, "expansion": 1.6, "profit": 1.4, "profitable": 2.0,
    "record": 1.8, "high": 0.8, "boost": 2.0, "boosts": 2.0, "boosted": 2.0,
    "improve": 1.6, "improves": 1.6, "improved": 1.6, "improvement": 1.6,
    "recovery": 1.8, "rebound": 2.0, "rebounds": 2.0, "revival": 1.8,
    "optimistic": 2.0, "confident": 1.6, "positive": 1.8, "favourable": 1.6,
    "favorable": 1.6, "attractive": 1.6, "opportunity": 1.2, "momentum": 1.2,
    "breakout": 1.8, "multibagger": 2.4, "rerating": 2.0, "re-rating": 2.0,
    "dividend": 1.2, "bonus": 1.4, "win": 1.8, "wins": 1.8, "won": 1.6,
    "secures": 1.6, "bags": 1.8, "approval": 1.8, "approved": 1.8,
    "launch": 1.0, "launches": 1.0, "partnership": 1.4, "expand": 1.4,
    "expands": 1.4, "efficiency": 1.2, "outlook": 0.4, "guidance": 0.3,

    # negative
    "plunge": -2.8, "plunges": -2.8, "plunged": -2.8, "crash": -3.0,
    "crashes": -3.0, "crashed": -3.0, "slump": -2.6, "slumps": -2.6,
    "slumped": -2.6, "tumble": -2.4, "tumbles": -2.4, "tumbled": -2.4,
    "sink": -2.2, "sinks": -2.2, "dive": -2.2, "dives": -2.2, "skid": -2.0,
    "slide": -1.8, "slides": -1.8, "drop": -1.8, "drops": -1.8, "dropped": -1.8,
    "fall": -1.8, "falls": -1.8, "fell": -1.8, "decline": -1.8, "declines": -1.8,
    "declined": -1.8, "down": -0.8, "lower": -1.2, "weak": -2.0, "weakness": -2.0,
    "weaker": -2.0, "soft": -1.4, "sluggish": -2.0, "tepid": -1.6, "muted": -1.4,
    "underperform": -2.4, "downgrade": -2.6, "downgrades": -2.6,
    "downgraded": -2.6, "bearish": -2.6, "sell": -1.8, "underweight": -1.8,
    "reduce": -1.4, "miss": -2.2, "misses": -2.2, "missed": -2.2,
    "loss": -2.4, "losses": -2.4, "lossmaking": -3.0, "deficit": -2.0,
    "debt": -1.2, "default": -3.2, "bankruptcy": -3.8, "insolvent": -3.6,
    "fraud": -3.8, "scam": -3.8, "probe": -2.4, "investigation": -2.2,
    "raid": -3.0, "penalty": -2.4, "fine": -2.0, "lawsuit": -2.4, "sues": -2.2,
    "litigation": -2.0, "violation": -2.6, "breach": -2.4, "irregularities": -3.0,
    "concern": -1.6, "concerns": -1.6, "worry": -1.8, "worries": -1.8,
    "fear": -2.0, "fears": -2.0, "risk": -1.2, "risks": -1.2, "uncertainty": -1.8,
    "volatile": -1.2, "volatility": -1.0, "pressure": -1.6, "headwind": -2.0,
    "headwinds": -2.0, "challenge": -1.4, "challenges": -1.4, "struggle": -2.2,
    "struggles": -2.2, "struggling": -2.4, "crisis": -3.0, "distress": -3.0,
    "slowdown": -2.0, "recession": -2.8, "contraction": -2.2, "shrink": -2.0,
    "cut": -1.6, "cuts": -1.6, "slash": -2.4, "slashes": -2.4, "halt": -2.2,
    "halts": -2.2, "suspend": -2.2, "suspends": -2.2, "shutdown": -2.6,
    "delay": -1.6, "delays": -1.6, "delayed": -1.6, "postpone": -1.4,
    "resign": -2.0, "resigns": -2.0, "resignation": -2.0, "exit": -1.2,
    "layoff": -2.2, "layoffs": -2.2, "retrench": -2.2, "downsizing": -2.0,
    "recall": -2.4, "warning": -2.4, "warns": -2.4, "caution": -1.6,
    "cautious": -1.4, "overvalued": -2.0, "bubble": -2.2, "selloff": -2.4,
    "sell-off": -2.4, "correction": -1.6, "pessimistic": -2.2, "negative": -1.8,
}

# Words that flip the polarity of what follows
NEGATORS = {
    "not", "no", "never", "none", "cannot", "cant", "can't", "wont", "won't",
    "dont", "don't", "doesnt", "doesn't", "didnt", "didn't", "isnt", "isn't",
    "arent", "aren't", "wasnt", "wasn't", "without", "lacks", "lacking",
    "fails", "failed", "fail", "unable", "denies", "denied", "rejects",
    "rejected", "rules out", "ruled out", "less", "fewer",
}

# Words that scale the intensity of what follows
INTENSIFIERS = {
    "very": 1.4, "extremely": 1.7, "highly": 1.4, "significantly": 1.5,
    "substantially": 1.5, "sharply": 1.6, "steeply": 1.6, "massively": 1.7,
    "hugely": 1.6, "strongly": 1.4, "considerably": 1.4, "dramatically": 1.6,
    "record": 1.4, "multi": 1.2, "sequentially": 1.1, "yoy": 1.1,
    "slightly": 0.5, "marginally": 0.5, "modestly": 0.6, "somewhat": 0.6,
    "mildly": 0.5, "partially": 0.7, "slight": 0.5, "minor": 0.5,
}

# Headlines matching these are noise for sentiment purposes
NOISE_PATTERNS = (
    "stocks to watch", "market wrap", "closing bell", "opening bell",
    "top gainers", "top losers", "nifty today", "sensex today",
    "stock market live", "share price live", "muhurat", "trading calendar",
    "buy sell hold", "technical view", "f&o ban", "fno ban",
)

# --- Optional VADER blend ---------------------------------------------------
# VADER adds general-language tone on top of the financial lexicon. It is a
# small pure-Python package with no model download. If it is not installed the
# engine still works — the financial lexicon does the heavy lifting.
try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    _VADER = SentimentIntensityAnalyzer()
    VADER_AVAILABLE = True
except Exception:
    _VADER = None
    VADER_AVAILABLE = False

_TOKEN_RE = re.compile(r"[a-z0-9&'\-]+")
_MAX_PHRASE_LEN = max(len(p.split()) for p in FIN_PHRASES)


def _normalise(text):
    if not text:
        return ""
    t = str(text).lower()
    t = t.replace("’", "'").replace("‘", "'")
    t = re.sub(r"[%₹$]", " ", t)
    t = re.sub(r"\s+", " ", t)
    return t.strip()


def is_noise_headline(text):
    t = _normalise(text)
    return any(p in t for p in NOISE_PATTERNS)


def _apply_modifiers(tokens, start, end, value, consumed=None):
    """
    Apply negation and intensity modifiers to a scored span [start, end).

    Shared by the phrase pass and the unigram pass so that "revenue declines
    sharply" and "declines sharply" are treated the same way — without this,
    a multi-word phrase would swallow its own modifiers.
    """
    n = len(tokens)
    mult = 1.0
    negated = False

    # Backward window: negators and pre-modifiers
    for back in range(1, 4):
        j = start - back
        if j < 0:
            break
        prev = tokens[j]
        if prev in NEGATORS:
            negated = True
        elif prev in INTENSIFIERS:
            mult *= INTENSIFIERS[prev]

    # Forward window: post-modifiers ("rises sharply", "declines slightly")
    for fwd in range(0, 2):
        k = end + fwd
        if k >= n:
            break
        if consumed is not None and k in consumed:
            break
        if tokens[k] in INTENSIFIERS:
            mult *= INTENSIFIERS[tokens[k]]
            break

    value *= mult
    if negated:
        value = -value * 0.75
    return value


def score_text(text):
    """
    Score a single piece of text on a roughly -1..+1 scale.

    Phrase matches take priority over unigrams and consume their tokens, so
    "cuts guidance" scores as one strong negative signal rather than the sum
    of two weak ones.
    """
    t = _normalise(text)
    if not t:
        return 0.0, []

    hits = []
    consumed = set()
    tokens = _TOKEN_RE.findall(t)
    n = len(tokens)
    if n == 0:
        return 0.0, []

    # --- Pass 1: multi-word phrases, longest first ---------------------------
    for size in range(min(_MAX_PHRASE_LEN, n), 1, -1):
        for i in range(n - size + 1):
            if any(j in consumed for j in range(i, i + size)):
                continue
            gram = " ".join(tokens[i:i + size])
            if gram in FIN_PHRASES:
                # Backward lookback catches "fails to beat estimates" and
                # "does not expect profit warning", where the negator is
                # separated from the phrase by a linking verb or particle.
                val = _apply_modifiers(tokens, i, i + size, FIN_PHRASES[gram])
                hits.append((gram, val))
                consumed.update(range(i, i + size))

    # --- Pass 2: single words on the remaining tokens ------------------------
    for i, tok in enumerate(tokens):
        if i in consumed or tok not in FIN_WORDS:
            continue
        val = _apply_modifiers(tokens, i, i + 1, FIN_WORDS[tok], consumed)
        hits.append((tok, val))

    if not hits:
        base = 0.0
    else:
        total = sum(v for _, v in hits)
        # Normalise with a saturating curve so long headlines don't dominate
        base = total / math.sqrt(total * total + 9.0)

    # --- Blend VADER for general-language tone --------------------------------
    if VADER_AVAILABLE:
        try:
            v = _VADER.polarity_scores(t)["compound"]
        except Exception:
            v = 0.0
        # Financial lexicon dominates; VADER only nudges
        if hits:
            base = 0.85 * base + 0.15 * v
        else:
            base = 0.35 * v

    return max(-1.0, min(1.0, base)), hits


def recency_weight(age_hours, half_life_hours=48.0):
    """Exponential decay so a 2-day-old headline counts half as much."""
    if age_hours is None or age_hours < 0:
        return 0.5
    return 0.5 ** (age_hours / half_life_hours)


def sentiment_label(score):
    if score is None:
        return "❔ No News"
    if score >= 0.35:
        return "🟢 Very Bullish"
    if score >= 0.12:
        return "🟢 Bullish"
    if score > -0.12:
        return "⚪ Neutral"
    if score > -0.35:
        return "🔴 Bearish"
    return "🔴 Very Bearish"


# ---------------------------------------------------------------------------
# News fetching — defensive across yfinance schema versions
# ---------------------------------------------------------------------------
def _parse_news_item(item):
    """
    Normalise one news item into {title, summary, publisher, link, published}.

    yfinance has used at least two shapes:
      - legacy (<=0.2.54): flat dict with 'title', 'publisher',
        'providerPublishTime' (epoch seconds), 'link'
      - current (>=0.2.55): nested under 'content' with 'title', 'summary',
        'pubDate' (ISO string), 'provider': {'displayName'},
        'canonicalUrl': {'url'}
    Both are handled, plus Google News RSS entries, so a yfinance upgrade
    cannot silently break the screener.
    """
    if not isinstance(item, dict):
        return None

    content = item.get('content') if isinstance(item.get('content'), dict) else item

    title = content.get('title') or item.get('title')
    if not title:
        return None

    summary = content.get('summary') or content.get('description') or item.get('summary') or ''

    # Publisher
    publisher = ''
    prov = content.get('provider')
    if isinstance(prov, dict):
        publisher = prov.get('displayName') or prov.get('name') or ''
    if not publisher:
        publisher = item.get('publisher') or content.get('publisher') or ''

    # Link
    link = ''
    canon = content.get('canonicalUrl') or content.get('clickThroughUrl')
    if isinstance(canon, dict):
        link = canon.get('url', '')
    if not link:
        link = item.get('link') or content.get('link') or ''

    # Published timestamp -> tz-naive datetime
    published = None
    epoch = item.get('providerPublishTime') or content.get('providerPublishTime')
    if epoch:
        try:
            published = datetime.fromtimestamp(float(epoch))
        except Exception:
            published = None
    if published is None:
        raw = content.get('pubDate') or content.get('displayTime') or item.get('pubDate')
        if raw:
            try:
                ts = pd.to_datetime(raw, errors='coerce', utc=True)
                if pd.notna(ts):
                    published = ts.tz_convert(None).to_pydatetime()
            except Exception:
                published = None

    return {
        'title': str(title).strip(),
        'summary': str(summary).strip()[:400],
        'publisher': str(publisher).strip(),
        'link': str(link).strip(),
        'published': published,
    }


@st.cache_data(ttl=1800, show_spinner=False)
def fetch_stock_news(ticker, max_items=10):
    """Fetch recent news for one ticker. Cached 30 min. Never raises."""
    items = []
    try:
        tk = yf.Ticker(ticker)
        raw = None
        try:
            raw = tk.get_news(count=max_items)
        except TypeError:
            raw = tk.news          # very old yfinance: plain property
        except Exception:
            raw = None
        if not raw:
            try:
                raw = tk.news
            except Exception:
                raw = None
        if raw:
            for it in raw[:max_items]:
                parsed = _parse_news_item(it)
                if parsed and parsed['title']:
                    items.append(parsed)
    except Exception:
        pass
    return items


def score_articles(articles, lookback_days=7, half_life_hours=48.0, drop_noise=True):
    """
    Turn a list of articles into an aggregate sentiment for one stock.

    Headlines are weighted more heavily than summaries (headlines carry the
    editorial judgement), and older news decays exponentially.
    """
    now = datetime.now()
    scored = []

    for a in articles:
        title = a.get('title', '')
        if drop_noise and is_noise_headline(title):
            continue

        age_hours = None
        if a.get('published'):
            try:
                age_hours = (now - a['published']).total_seconds() / 3600.0
                if age_hours > lookback_days * 24:
                    continue
                if age_hours < -12:      # clock skew / bad timestamps
                    continue
            except Exception:
                age_hours = None

        s_title, hits = score_text(title)
        s_summary, _ = score_text(a.get('summary', ''))
        combined = 0.75 * s_title + 0.25 * s_summary if a.get('summary') else s_title

        w = recency_weight(age_hours, half_life_hours)
        scored.append({
            'title': title,
            'publisher': a.get('publisher', ''),
            'link': a.get('link', ''),
            'published': a.get('published'),
            'age_hours': age_hours,
            'score': combined,
            'weight': w,
            'drivers': ", ".join(k for k, _ in sorted(hits, key=lambda x: -abs(x[1]))[:3]),
        })

    if not scored:
        return None

    tw = sum(x['weight'] for x in scored)
    agg = sum(x['score'] * x['weight'] for x in scored) / tw if tw > 0 else 0.0
    pos = sum(1 for x in scored if x['score'] > 0.12)
    neg = sum(1 for x in scored if x['score'] < -0.12)

    # Freshness (0-1): the weighted average alone is age-blind for a single
    # article — a lone 5-day-old headline would score the same as a lone
    # 1-hour-old one. This carries the age information forward so the
    # industry rollup can discount stale coverage.
    freshness = tw / len(scored) if scored else 0.0

    # Disagreement between articles: high when the news flow is genuinely
    # mixed, which makes the average less trustworthy.
    if len(scored) > 1:
        mean_s = sum(x['score'] for x in scored) / len(scored)
        variance = sum((x['score'] - mean_s) ** 2 for x in scored) / len(scored)
        dispersion = math.sqrt(variance)
    else:
        dispersion = 0.0

    # Hours since the most recent article
    ages = [x['age_hours'] for x in scored if x['age_hours'] is not None]
    newest = min(ages) if ages else None

    return {
        'sentiment': agg,
        'article_count': len(scored),
        'positive_count': pos,
        'negative_count': neg,
        'freshness': freshness,
        'dispersion': dispersion,
        'newest_hours': newest,
        'articles': sorted(scored, key=lambda x: -abs(x['score']))[:5],
    }


# ---------------------------------------------------------------------------
# Price momentum — batch fetched, used to confirm sentiment
# ---------------------------------------------------------------------------
@st.cache_data(ttl=1800, show_spinner=False)
def fetch_momentum_batch(tickers_tuple, period="3mo"):
    """Batch daily OHLCV -> momentum stats per ticker. Cached 30 min."""
    tickers = list(tickers_tuple)
    out = {}
    if not tickers:
        return out
    try:
        data = yf.download(tickers=" ".join(tickers), period=period, interval="1d",
                           group_by="ticker", auto_adjust=False, threads=True,
                           progress=False)
    except Exception:
        return out
    if data is None or len(data) == 0:
        return out

    def _stats(df):
        try:
            df = df.dropna(subset=['Close'])
            if len(df) < 25:
                return None
            c = df['Close']
            v = df['Volume'].fillna(0)
            last = float(c.iloc[-1])
            r5 = (last / float(c.iloc[-6]) - 1) * 100 if len(c) > 6 else 0.0
            r20 = (last / float(c.iloc[-21]) - 1) * 100 if len(c) > 21 else 0.0
            sma20 = float(c.rolling(20).mean().iloc[-1])
            sma50 = float(c.rolling(50).mean().iloc[-1]) if len(c) >= 50 else sma20
            vol20 = float(v.rolling(20).mean().iloc[-1]) if len(v) >= 20 else float(v.mean())
            vol5 = float(v.iloc[-5:].mean())
            hi52 = float(c.max())
            return {
                'price': last,
                'ret_5d': r5,
                'ret_20d': r20,
                'above_sma20': last > sma20,
                'above_sma50': last > sma50,
                'vol_ratio': (vol5 / vol20) if vol20 > 0 else 1.0,
                'from_high_pct': (last / hi52 - 1) * 100 if hi52 else 0.0,
            }
        except Exception:
            return None

    try:
        if isinstance(data.columns, pd.MultiIndex):
            for t in tickers:
                try:
                    s = _stats(data[t])
                    if s:
                        out[t] = s
                except Exception:
                    continue
        elif len(tickers) == 1:
            s = _stats(data)
            if s:
                out[tickers[0]] = s
    except Exception:
        pass
    return out


# ---------------------------------------------------------------------------
# Industry-level sentiment screener
# ---------------------------------------------------------------------------
def compute_swing_score(sentiment, breadth, ret_5d, ret_20d, above_sma20,
                        vol_ratio, article_count, freshness=1.0):
    """
    Blend news sentiment with price confirmation into a 0-100 swing score.

    Sentiment alone is a weak and noisy signal — it is most useful when price
    action agrees with it. Roughly half the weight is sentiment/breadth and
    half is momentum/participation, so a sentiment spike with no price
    response scores only moderately.
    """
    # Sentiment component (0-35)
    s_comp = (max(-1.0, min(1.0, sentiment)) + 1) / 2 * 35

    # Breadth: share of stocks with positive news (0-15)
    b_comp = max(0.0, min(1.0, breadth)) * 15

    # Momentum (0-30)
    m5 = max(-1.0, min(1.0, ret_5d / 8.0))
    m20 = max(-1.0, min(1.0, ret_20d / 20.0))
    m_comp = ((m5 * 0.6 + m20 * 0.4) + 1) / 2 * 30

    # Trend participation (0-10)
    t_comp = max(0.0, min(1.0, above_sma20)) * 10

    # Volume confirmation (0-10)
    v_comp = max(0.0, min(1.0, (vol_ratio - 0.8) / 0.7)) * 10

    score = s_comp + b_comp + m_comp + t_comp + v_comp

    # Penalise thin news coverage — 1 article is not a trend
    if article_count < 3:
        score *= 0.85
    if article_count < 2:
        score *= 0.85

    # Pull the sentiment contribution toward neutral when the news is stale.
    # freshness ~1.0 means coverage is hours old; ~0.25 means several days.
    if freshness < 1.0:
        neutral = 50.0
        score = neutral + (score - neutral) * (0.55 + 0.45 * max(0.0, min(1.0, freshness)))

    return max(0.0, min(100.0, score))


def trend_label(score, sentiment):
    if score >= 72 and sentiment > 0.1:
        return "🔥 Hot — Strong Uptrend"
    if score >= 62:
        return "📈 Trending Up"
    if score >= 52:
        return "🟢 Improving"
    if score >= 42:
        return "⚪ Neutral"
    if score >= 32:
        return "🔻 Weakening"
    return "❄️ Cold — Avoid"


def run_sentiment_industry_screener(selected_industries, stocks_per_industry=6,
                                    lookback_days=7, max_articles=8,
                                    half_life_hours=48.0, max_workers=6):
    """
    Score each industry by aggregating news sentiment across a sample of its
    stocks, confirmed against price momentum.

    Returns (industry_df, stock_df).
    """
    # ---- Build the sample -------------------------------------------------
    sample = {}          # industry -> [tickers]
    all_tickers = []
    for ind in selected_industries:
        stocks = get_stocks_by_category(ind)
        if not stocks:
            continue
        picks = list(stocks.keys())[:stocks_per_industry]
        if picks:
            sample[ind] = picks
            all_tickers.extend(picks)

    if not all_tickers:
        return pd.DataFrame(), pd.DataFrame()

    progress_bar = st.progress(0)
    status_text = st.empty()

    # ---- Momentum in batches (fast) ---------------------------------------
    status_text.text("📈 Fetching price momentum...")
    momentum = {}
    for i in range(0, len(all_tickers), 40):
        momentum.update(fetch_momentum_batch(tuple(all_tickers[i:i + 40])))

    # ---- News in parallel (the slow part) ----------------------------------
    news_map = {}
    done = 0
    total = len(all_tickers)

    def _work(tk):
        return tk, fetch_stock_news(tk, max_articles)

    try:
        with ThreadPoolExecutor(max_workers=max_workers) as ex:
            futures = {ex.submit(_work, t): t for t in all_tickers}
            for fut in as_completed(futures):
                done += 1
                try:
                    progress_bar.progress(min(done / total, 1.0))
                    status_text.text(f"📰 Reading news... {done}/{total}")
                except Exception:
                    pass
                try:
                    tk, arts = fut.result()
                    news_map[tk] = arts
                except Exception:
                    continue
    except Exception:
        # Fall back to serial if threads are unavailable
        for tk in all_tickers:
            news_map[tk] = fetch_stock_news(tk, max_articles)

    # ---- Score each stock --------------------------------------------------
    stock_rows = []
    for ind, tickers in sample.items():
        for tk in tickers:
            agg = score_articles(news_map.get(tk, []), lookback_days, half_life_hours)
            mom = momentum.get(tk, {})
            name = get_stocks_by_category(ind).get(tk, tk)

            stock_rows.append({
                'Industry': ind,
                'Ticker': tk,
                'Name': name,
                'Sentiment': agg['sentiment'] if agg else None,
                'Mood': sentiment_label(agg['sentiment'] if agg else None),
                'Articles': agg['article_count'] if agg else 0,
                'Positive': agg['positive_count'] if agg else 0,
                'Negative': agg['negative_count'] if agg else 0,
                'Freshness': agg['freshness'] if agg else None,
                'Newest (h)': agg['newest_hours'] if agg else None,
                'Price': mom.get('price'),
                'Ret 5D %': mom.get('ret_5d'),
                'Ret 20D %': mom.get('ret_20d'),
                'Vol Ratio': mom.get('vol_ratio'),
                'Above SMA20': mom.get('above_sma20'),
                '_articles': agg['articles'] if agg else [],
                'Valuation': build_valuation_link(tk),
            })

    stock_df = pd.DataFrame(stock_rows)

    # ---- Roll up to industry level ----------------------------------------
    ind_rows = []
    for ind in sample:
        sub = stock_df[stock_df['Industry'] == ind]
        if sub.empty:
            continue

        with_news = sub[sub['Sentiment'].notna()]
        total_articles = int(sub['Articles'].sum())

        if not with_news.empty:
            # Weight by volume of news AND how fresh it is, so a stock with
            # one week-old story cannot outvote one with today's coverage.
            w = with_news['Articles'].clip(lower=1) * with_news['Freshness'].fillna(0.5)
            w = w.clip(lower=0.01)
            avg_sent = float((with_news['Sentiment'] * w).sum() / w.sum())
            breadth = float((with_news['Sentiment'] > 0.12).sum() / len(with_news))
            avg_fresh = float(with_news['Freshness'].fillna(0.5).mean())
        else:
            avg_sent = 0.0
            breadth = 0.0
            avg_fresh = 0.0

        r5 = float(sub['Ret 5D %'].dropna().mean()) if sub['Ret 5D %'].notna().any() else 0.0
        r20 = float(sub['Ret 20D %'].dropna().mean()) if sub['Ret 20D %'].notna().any() else 0.0
        vr = float(sub['Vol Ratio'].dropna().mean()) if sub['Vol Ratio'].notna().any() else 1.0
        above = float(sub['Above SMA20'].dropna().mean()) if sub['Above SMA20'].notna().any() else 0.0

        score = compute_swing_score(avg_sent, breadth, r5, r20, above, vr,
                                    total_articles, avg_fresh)

        ind_rows.append({
            'Industry': ind,
            'Swing Score': score,
            'Trend': trend_label(score, avg_sent),
            'Sentiment': avg_sent,
            'Mood': sentiment_label(avg_sent if total_articles else None),
            'Breadth %': breadth * 100,
            'Articles': total_articles,
            'Freshness': avg_fresh,
            'Stocks': len(sub),
            'Avg 5D %': r5,
            'Avg 20D %': r20,
            'Above SMA20 %': above * 100,
            'Vol Ratio': vr,
        })

    try:
        progress_bar.empty()
        status_text.empty()
    except Exception:
        pass

    ind_df = pd.DataFrame(ind_rows)
    if not ind_df.empty:
        ind_df = ind_df.sort_values('Swing Score', ascending=False).reset_index(drop=True)
    return ind_df, stock_df


# ============================================================================
# MANUAL VALUATION ENGINE — pure functions, no Streamlit
# ============================================================================
# Unit convention (matters, and is the usual source of silent errors):
#   - Revenue / EBITDA / FCF / Net debt : ₹ Crore
#   - Share count                       : Crore shares
#   - EPS / BVPS / DPS / Price          : ₹ per share
# With those units, (₹ Cr) / (Cr shares) = ₹/share, so the crore cancels and
# no 1e7 conversion factor is ever needed.
# ============================================================================



def _pos(x):
    """True when x is a usable positive number."""
    try:
        return x is not None and not (isinstance(x, float) and math.isnan(x)) and float(x) > 0
    except Exception:
        return False


def _num(x, default=0.0):
    try:
        if x is None:
            return default
        v = float(x)
        return default if math.isnan(v) or math.isinf(v) else v
    except Exception:
        return default


# ---------------------------------------------------------------------------
# Derived inputs
# ---------------------------------------------------------------------------
def eps_from_revenue(revenue_cr, net_margin_pct, shares_cr):
    """
    Revenue model -> EPS.

    EPS = (Revenue x net margin) / share count. This is the route to use when
    you trust a revenue forecast and a margin assumption more than a broker's
    headline EPS number, which is exactly the 'reported vs estimated' case.
    """
    if not (_pos(revenue_cr) and _pos(shares_cr)):
        return None
    margin = _num(net_margin_pct) / 100.0
    profit_cr = revenue_cr * margin
    return profit_cr / shares_cr


def bvps_from_equity(equity_cr, shares_cr):
    if not (_pos(equity_cr) and _pos(shares_cr)):
        return None
    return equity_cr / shares_cr


def net_debt(total_debt_cr, cash_cr):
    """Net debt can legitimately be negative (net cash)."""
    return _num(total_debt_cr) - _num(cash_cr)


# ---------------------------------------------------------------------------
# Individual valuation methods. Each returns ₹/share or None.
# ---------------------------------------------------------------------------
def fv_pe(eps, target_pe):
    """Classic earnings multiple. Negative EPS makes this meaningless."""
    if not (_pos(eps) and _pos(target_pe)):
        return None
    return eps * target_pe

def fv_forward_pe(fwd_eps, forward_pe):
    if not (_pos(fwd_eps) and _pos(forward_pe)):
        return None
    return fwd_eps * forward_pe

def fv_pb(bvps, target_pb):
    if not (_pos(bvps) and _pos(target_pb)):
        return None
    return bvps * target_pb

def fv_ps(revenue_cr, shares_cr, target_ps):
    if not (_pos(revenue_cr) and _pos(shares_cr) and _pos(target_ps)):
        return None
    return (revenue_cr / shares_cr) * target_ps

def fv_ev_ebitda(ebitda_cr, target_multiple, net_debt_cr, shares_cr):
    """
    EV/EBITDA -> equity value per share.

    Enterprise value is what the whole business is worth; equity holders get
    EV minus net debt. Skipping the net-debt step is the most common mistake
    in EV-based valuation and badly overvalues leveraged companies.
    """
    if not (_pos(ebitda_cr) and _pos(target_multiple) and _pos(shares_cr)):
        return None
    ev = ebitda_cr * target_multiple
    equity = ev - _num(net_debt_cr)
    if equity <= 0:
        return None          # debt exceeds enterprise value
    return equity / shares_cr

def fv_peg(eps, growth_pct, target_peg=1.0):
    """
    PEG-implied multiple: target PE = PEG x growth rate.

    Only meaningful for positive growth; a declining business cannot be
    valued this way.
    """
    if not (_pos(eps) and _pos(growth_pct) and _pos(target_peg)):
        return None
    implied_pe = target_peg * growth_pct
    return eps * implied_pe

def fv_graham(eps, bvps):
    """
    Graham Number = sqrt(22.5 x EPS x BVPS).

    22.5 comes from Graham's ceilings of 15x earnings and 1.5x book. It is a
    deliberately conservative floor, not a target price.
    """
    if not (_pos(eps) and _pos(bvps)):
        return None
    return math.sqrt(22.5 * eps * bvps)

def fv_earnings_power(eps, required_return_pct):
    """Capitalised earnings: EPS / r. A no-growth perpetuity value."""
    if not (_pos(eps) and _pos(required_return_pct)):
        return None
    return eps / (required_return_pct / 100.0)

def fv_ddm(dps, required_return_pct, growth_pct):
    """
    Gordon growth dividend discount: V = D1 / (r - g).

    Requires r > g, otherwise the formula diverges and returns nonsense.
    """
    if not (_pos(dps) and _pos(required_return_pct)):
        return None
    r = required_return_pct / 100.0
    g = _num(growth_pct) / 100.0
    if r - g <= 0.005:        # need a real spread, not a near-zero divisor
        return None
    d1 = dps * (1 + g)
    return d1 / (r - g)

def fv_dcf(fcf_cr, shares_cr, growth_pct, years, terminal_growth_pct,
           discount_rate_pct, net_debt_cr=0.0, fade_to_terminal=True):
    """
    Two-stage FCF DCF.

    Stage 1 grows FCF for `years`. With fade_to_terminal the growth rate
    declines linearly toward the terminal rate across the forecast, which is
    more defensible than a cliff-edge drop from 25% to 3% in a single year.
    Stage 2 is a Gordon terminal value, discounted back.
    """
    if not (_pos(fcf_cr) and _pos(shares_cr) and _pos(discount_rate_pct)):
        return None
    years = int(_num(years, 5))
    if years < 1 or years > 30:
        return None

    r = discount_rate_pct / 100.0
    g0 = _num(growth_pct) / 100.0
    gt = _num(terminal_growth_pct) / 100.0

    if r - gt <= 0.005:
        return None           # terminal growth must stay below the discount rate

    pv_sum = 0.0
    fcf = fcf_cr
    for t in range(1, years + 1):
        if fade_to_terminal and years > 1:
            g = g0 + (gt - g0) * ((t - 1) / (years - 1))
        else:
            g = g0
        fcf = fcf * (1 + g)
        pv_sum += fcf / ((1 + r) ** t)

    terminal = (fcf * (1 + gt)) / (r - gt)
    pv_terminal = terminal / ((1 + r) ** years)

    ev = pv_sum + pv_terminal
    equity = ev - _num(net_debt_cr)
    if equity <= 0:
        return None
    return equity / shares_cr


# ---------------------------------------------------------------------------
# Blending
# ---------------------------------------------------------------------------
def blend_valuations(results, weights, margin_of_safety_pct=0.0):
    """
    Weighted blend across methods.

    Weights are renormalised over the methods that actually produced a value,
    so switching a method off (or it returning None for bad inputs) silently
    redistributes its weight rather than dragging the blend toward zero.
    """
    usable = {k: v for k, v in results.items()
              if _pos(v) and _pos(weights.get(k, 0))}
    if not usable:
        return None, {}

    total_w = sum(weights[k] for k in usable)
    if total_w <= 0:
        return None, {}

    effective = {k: weights[k] / total_w for k in usable}
    blended = sum(usable[k] * effective[k] for k in usable)

    if margin_of_safety_pct:
        blended *= (1 - _num(margin_of_safety_pct) / 100.0)

    return blended, effective


def valuation_stats(results):
    """Min / median / max / spread across the methods that produced a value."""
    vals = sorted(v for v in results.values() if _pos(v))
    if not vals:
        return None
    n = len(vals)
    median = vals[n // 2] if n % 2 else (vals[n // 2 - 1] + vals[n // 2]) / 2
    return {
        'count': n,
        'min': vals[0],
        'max': vals[-1],
        'median': median,
        'mean': sum(vals) / n,
        'spread_pct': ((vals[-1] - vals[0]) / vals[0] * 100) if vals[0] else None,
    }


# ---------------------------------------------------------------------------
# Reverse valuation: what does today's price already assume?
# ---------------------------------------------------------------------------
def implied_pe(price, eps):
    if not (_pos(price) and _pos(eps)):
        return None
    return price / eps

def implied_growth_for_pe(price, eps, target_peg=1.0):
    """Growth rate the market is paying for, read through a PEG lens."""
    pe = implied_pe(price, eps)
    if pe is None or not _pos(target_peg):
        return None
    return pe / target_peg

def implied_eps_for_price(price, target_pe):
    """EPS the company must deliver to justify today's price at a given P/E."""
    if not (_pos(price) and _pos(target_pe)):
        return None
    return price / target_pe


# ---------------------------------------------------------------------------
# Scenario + sensitivity
# ---------------------------------------------------------------------------
def build_scenarios(eps, target_pe, bear_eps_cut_pct=20.0, bull_eps_lift_pct=20.0,
                    bear_pe_cut_pct=25.0, bull_pe_lift_pct=25.0):
    """Bear / Base / Bull on the two levers that matter most: EPS and the multiple."""
    if not (_pos(eps) and _pos(target_pe)):
        return None
    return {
        'Bear': {
            'eps': eps * (1 - bear_eps_cut_pct / 100.0),
            'pe': target_pe * (1 - bear_pe_cut_pct / 100.0),
        },
        'Base': {'eps': eps, 'pe': target_pe},
        'Bull': {
            'eps': eps * (1 + bull_eps_lift_pct / 100.0),
            'pe': target_pe * (1 + bull_pe_lift_pct / 100.0),
        },
    }


def sensitivity_grid(eps, eps_deltas_pct, pe_values):
    """
    Fair-value matrix across EPS scenarios (rows) and target P/E (columns).

    Shows how much of a valuation depends on the multiple rather than the
    earnings — usually more than people expect.
    """
    if not _pos(eps):
        return None
    grid = []
    for d in eps_deltas_pct:
        e = eps * (1 + d / 100.0)
        grid.append({
            'eps_delta': d,
            'eps': e,
            'values': [e * pe if _pos(pe) else None for pe in pe_values],
        })
    return grid




def create_football_field_chart(method_values, current_price, blended=None):
    """
    Football-field chart: each valuation method as a horizontal bar against
    the live price. The point is to show the RANGE of defensible values, not
    a single false-precision number.
    """
    rows = [(k, v) for k, v in method_values.items() if v and v > 0]
    if not rows:
        return None

    rows.sort(key=lambda x: x[1])
    labels = [r[0] for r in rows]
    values = [r[1] for r in rows]
    colors_list = ['#16a34a' if v > current_price else '#dc2626' for v in values]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=labels, x=values, orientation='h',
        marker=dict(color=colors_list),
        text=[f"₹{v:,.0f}" for v in values],
        textposition='outside',
        hovertemplate="%{y}<br>Fair value ₹%{x:,.2f}<extra></extra>",
        name="Fair value"
    ))

    fig.add_vline(x=current_price, line_width=2, line_dash="dash",
                  line_color="#2563eb",
                  annotation_text=f"LTP ₹{current_price:,.2f}",
                  annotation_position="top")

    if blended and blended > 0:
        fig.add_vline(x=blended, line_width=2, line_dash="dot",
                      line_color="#f59e0b",
                      annotation_text=f"Blended ₹{blended:,.0f}",
                      annotation_position="bottom")

    fig.update_layout(
        title="Valuation Range by Method",
        xaxis_title="Fair value per share (₹)",
        height=max(320, 45 * len(rows) + 140),
        margin=dict(l=10, r=60, t=60, b=40),
        showlegend=False,
        plot_bgcolor='rgba(0,0,0,0)',
    )
    return fig


# ---------------------------------------------------------------------------
# SHARED VALUATION PRESENTATION
# ---------------------------------------------------------------------------
# Used by BOTH the system (model) valuation and the manual valuation so the
# two render identically and can be compared at a glance.
# ---------------------------------------------------------------------------
def recommendation_for_upside(upside):
    """Map an upside % to the same card class / label / icon used everywhere."""
    if upside is None:
        return "rec-hold", "Insufficient Data", "❔"
    if upside > 25:
        return "rec-strong-buy", "Significantly Undervalued", "🚀"
    if upside > 15:
        return "rec-buy", "Undervalued", "✅"
    if upside > 0:
        return "rec-buy", "Fairly Valued", "📥"
    if upside > -10:
        return "rec-hold", "Slightly Overvalued", "⏸️"
    return "rec-avoid", "Overvalued", "⚠️"


def render_company_header(company, ticker, sector, industry):
    st.markdown(f'''
    <div class="company-header">
        <div class="company-title">{company}</div>
        <div class="company-info">
            🏷️ {ticker} • 🏢 {sector} • 🏭 {industry}
        </div>
    </div>
    ''', unsafe_allow_html=True)


def render_fair_value_card(fair_value, price, upside, title="📊 Calculated Fair Value"):
    arrow = "📈" if (upside or 0) > 0 else "📉"
    up_txt = f"{upside:+.2f}% Potential" if upside is not None else "Upside unavailable"
    st.markdown(f'''
    <div class="fair-value-card">
        <div class="fair-value-title">{title}</div>
        <div class="fair-value-amount">₹{fair_value:,.2f}</div>
        <div class="fair-value-details">
            Current Price: ₹{price:,.2f}<br>
            {arrow} {up_txt}
        </div>
    </div>
    ''', unsafe_allow_html=True)


def render_recommendation_card(upside):
    cls, text, icon = recommendation_for_upside(upside)
    ret = f"{upside:+.2f}%" if upside is not None else "N/A"
    st.markdown(f'''
    <div class="recommendation-card {cls}">
        <h3>{icon} {text}</h3>
        <p>Expected Return: {ret}</p>
    </div>
    ''', unsafe_allow_html=True)


def render_metric_cards(items):
    """items = [(icon, value, label), ...] rendered as the standard metric cards."""
    if not items:
        return
    cols = st.columns(len(items))
    for col, (icon, value, label) in zip(cols, items):
        with col:
            st.markdown(f'''
            <div class="metric-card">
                <div style="font-size: 1.5rem;">{icon}</div>
                <div class="metric-value">{value}</div>
                <div class="metric-label">{label}</div>
            </div>
            ''', unsafe_allow_html=True)


def render_valuation_box(method_title, rows):
    """rows = [(label, value_string), ...] in the standard valuation-box style."""
    inner = "".join(
        f'''<div class="valuation-row">
            <span class="valuation-label">{lbl}</span>
            <span class="valuation-value">{val}</span>
        </div>''' for lbl, val in rows
    )
    st.markdown(f'''
    <div class="valuation-box">
        <div class="valuation-method">{method_title}</div>
        {inner}
    </div>
    ''', unsafe_allow_html=True)


def create_manual_comparison_chart(price, method_values, blended):
    """
    Price vs fair value bars for the manual valuation, styled to match the
    system valuation's comparison chart.
    """
    rows = [(k, v) for k, v in method_values.items() if v and v > 0]
    if not rows:
        return None
    rows.sort(key=lambda x: x[1])

    labels = ["Current Price"] + [r[0] for r in rows] + ["Blended"]
    values = [price] + [r[1] for r in rows] + [blended]
    colors_list = (["#2563eb"]
                   + ['#16a34a' if v > price else '#dc2626' for _, v in rows]
                   + ["#f59e0b"])

    fig = go.Figure(go.Bar(
        x=labels, y=values, marker=dict(color=colors_list),
        text=[f"₹{v:,.0f}" for v in values], textposition='outside',
        hovertemplate="%{x}<br>₹%{y:,.2f}<extra></extra>"
    ))
    fig.update_layout(
        title="Price vs Fair Value by Method",
        yaxis_title="₹ per share",
        height=420, showlegend=False,
        margin=dict(l=10, r=10, t=60, b=90),
        plot_bgcolor='rgba(0,0,0,0)',
        xaxis=dict(tickangle=-35),
    )
    return fig


def compute_system_valuation(ticker):
    """
    Run the app's own model on a ticker: the same path the screeners use.
    Returns (vals, fundamentals, info, error_string).
    """
    try:
        info, err = fetch_stock_data(ticker)
    except Exception as e:
        return None, None, None, str(e)[:120]
    if err or not info:
        return None, None, None, (err or "No data returned")

    try:
        si = get_stock_info(ticker)
        industry = si['category'] if si else None
        vals = calculate_valuations(info, industry)
        fund = get_stock_fundamentals(ticker)
        return vals, fund, info, None
    except Exception as e:
        return None, None, info, str(e)[:120]


# ============================================================================
# LIQUIDITY LENS (LQ LENS) SCREENER
# ============================================================================


LQ_TIMEFRAMES = {
    "15 Minute": {"interval": "15m", "period": "60d",  "label": "15m"},
    "30 Minute": {"interval": "30m", "period": "60d",  "label": "30m"},
    "1 Hour":    {"interval": "1h",  "period": "180d", "label": "1H"},
    "4 Hour":    {"interval": "1h",  "period": "360d", "label": "4H", "resample": "4h"},
    "Daily":     {"interval": "1d",  "period": "2y",   "label": "1D"},
    "Weekly":    {"interval": "1wk", "period": "5y",   "label": "1W"},
}

# Timeframes the BSP can be sourced from, mirroring the script's `timeframe`
# input. None means "same as the chart timeframe".
BSP_TIMEFRAMES = {
    "Same as chart": None,
    "1 Hour": "1h",
    "4 Hour": "4h",
    "Daily": "D",
    "Weekly": "W",
}


# ---------------------------------------------------------------------------
# Resampling
# ---------------------------------------------------------------------------
def lq_resample(df, rule):
    """Resample OHLCV to a coarser timeframe."""
    if df is None or df.empty:
        return df
    agg = {"Open": "first", "High": "max", "Low": "min",
           "Close": "last", "Volume": "sum"}
    cols = {c: agg[c] for c in agg if c in df.columns}
    try:
        if rule == "D":
            out = df.groupby(pd.to_datetime(df.index).date).agg(cols)
            out.index = pd.to_datetime(out.index)
        else:
            out = df.resample(rule).agg(cols)
        return out.dropna(subset=["Close"])
    except Exception:
        return df


# ---------------------------------------------------------------------------
# BSP = Chaikin Money Flow
# ---------------------------------------------------------------------------
def compute_bsp(df, length=21):
    """
    Buy/Sell Pressure.

        ad  = ((2*close - low - high) / (high - low)) * volume
        bsp = sum(ad, length) / sum(volume, length)

    The bracketed term is the Close Location Value: +1 when the bar closes on
    its high, -1 on its low. Weighting it by volume and normalising by summed
    volume gives a bounded -1..+1 pressure reading.
    """
    if df is None or len(df) < 2:
        return pd.Series(dtype=float)
    high, low, close = df["High"], df["Low"], df["Close"]
    volume = df["Volume"].fillna(0)

    rng = (high - low)
    clv = (2 * close - low - high) / rng.replace(0, np.nan)
    # Flat bars carry no directional information
    clv = clv.where(rng > 0, 0.0)
    clv = clv.fillna(0.0)

    ad = clv * volume
    num = ad.rolling(length).sum()
    den = volume.rolling(length).sum()
    return (num / den.replace(0, np.nan)).fillna(0.0)


def bsp_on_timeframe(df, bsp_length, bsp_rule):
    """
    Compute BSP on a (usually higher) timeframe and align it back onto the
    base bars — the equivalent of request.security(..., timeframe, mf).
    Forward-filled, so a bar carries the last completed HTF reading.
    """
    if bsp_rule is None:
        return compute_bsp(df, bsp_length)
    htf = lq_resample(df, bsp_rule)
    if htf is None or len(htf) < bsp_length + 1:
        return compute_bsp(df, bsp_length)
    htf_bsp = compute_bsp(htf, bsp_length)
    try:
        aligned = htf_bsp.reindex(
            htf_bsp.index.union(df.index)
        ).ffill().reindex(df.index)
        return aligned.fillna(0.0)
    except Exception:
        return compute_bsp(df, bsp_length)


# ---------------------------------------------------------------------------
# Pivots
# ---------------------------------------------------------------------------
def find_pivots(high, low, length):
    """
    Pivot highs/lows with `length` bars either side.

    A pivot high at index p must be the maximum of the 2*length+1 window AND
    strictly greater than every bar to its left. Allowing equality only on the
    right means an equal-highs formation registers the FIRST touch as the
    pivot, which is the behaviour that matters for liquidity: the resting
    orders sit at the level that formed first.
    """
    h = np.asarray(high, dtype=float)
    l = np.asarray(low, dtype=float)
    n = len(h)
    ph, pl = [], []
    if n < 2 * length + 1:
        return ph, pl

    for p in range(length, n - length):
        lo_w = h[p - length:p]
        hi_w = h[p + 1:p + length + 1]
        if h[p] > lo_w.max() and h[p] >= hi_w.max():
            ph.append(p)

        lo_w2 = l[p - length:p]
        hi_w2 = l[p + 1:p + length + 1]
        if l[p] < lo_w2.min() and l[p] <= hi_w2.min():
            pl.append(p)
    return ph, pl


# ---------------------------------------------------------------------------
# Zone construction + touch/volume accumulation
# ---------------------------------------------------------------------------
def build_zones(df, length=5, area="Wick Extremity", vol_period=14,
                vol_threshold=1.5, weight_mode="Per-bar"):
    """
    Build liquidity zones from every pivot and accumulate the touches and
    volume traded inside each one.

    weight_mode:
      "Per-bar"       - a touching bar's volume is weighted 1.5x if THAT bar
                        was a significant-volume bar. This is the intent of
                        the original script.
      "Pine-faithful" - weights by whether the CURRENT bar is significant,
                        which is what the Pine code literally does (the
                        isSignificantVolume flag is not lagged alongside the
                        high/low it is paired with). Kept so results can be
                        reconciled against TradingView.
    """
    if df is None or len(df) < 2 * length + 2:
        return [], []

    o = df["Open"].to_numpy(float)
    h = df["High"].to_numpy(float)
    l = df["Low"].to_numpy(float)
    c = df["Close"].to_numpy(float)
    v = np.nan_to_num(df["Volume"].to_numpy(float))
    n = len(c)

    vol_sma = pd.Series(v).rolling(vol_period).mean().to_numpy()
    significant = v > (vol_sma * vol_threshold)
    significant = np.nan_to_num(significant).astype(bool)

    ph_idx, pl_idx = find_pivots(h, l, length)

    def _accumulate(p, top, btm, is_high):
        """Count and total the volume of bars after the pivot inside the zone."""
        confirm = p + length              # bar where the pivot becomes known
        count = 0
        vol = 0.0
        wvol = 0.0
        swept = False
        swept_at = None

        for k in range(p + 1, n):
            # A bar "touches" the zone if its range overlaps the band
            if l[k] < top and h[k] > btm:
                count += 1
                vol += v[k]
                if weight_mode == "Pine-faithful":
                    cur = min(k + length, n - 1)
                    mult = 1.5 if significant[cur] else 1.0
                else:
                    mult = 1.5 if significant[k] else 1.0
                wvol += v[k] * mult

            # Sweep: close beyond the level, only checkable once confirmed
            if not swept and k >= confirm:
                if (is_high and c[k] > top) or ((not is_high) and c[k] < btm):
                    swept = True
                    swept_at = k
        return count, vol, wvol, swept, swept_at

    highs, lows = [], []

    for p in ph_idx:
        top = h[p]
        btm = max(c[p], o[p]) if area == "Wick Extremity" else l[p]
        if btm >= top:
            btm = min(c[p], o[p])
        cnt, vol, wvol, swept, sw_at = _accumulate(p, top, btm, True)
        highs.append({
            "kind": "high", "pivot_idx": p, "time": df.index[p],
            "top": top, "btm": btm, "level": top,
            "count": cnt, "vol": vol, "wvol": wvol,
            "swept": swept, "swept_idx": sw_at,
            "bars_since": n - 1 - p,
        })

    for p in pl_idx:
        btm = l[p]
        top = min(c[p], o[p]) if area == "Wick Extremity" else h[p]
        if top <= btm:
            top = max(c[p], o[p])
        cnt, vol, wvol, swept, sw_at = _accumulate(p, top, btm, False)
        lows.append({
            "kind": "low", "pivot_idx": p, "time": df.index[p],
            "top": top, "btm": btm, "level": btm,
            "count": cnt, "vol": vol, "wvol": wvol,
            "swept": swept, "swept_idx": sw_at,
            "bars_since": n - 1 - p,
        })

    return highs, lows


def classify_zone(zone, filter_value, filter_by="Count", ob_ratio_pct=25.0):
    """
    Reproduce the label logic: ratio -> liquidity type, and the
    percentage-of-filter band -> Order Block strength.

    NOTE ON A BUG IN THE ORIGINAL SCRIPT
    The Pine version tests `weightedVol > vol * 1.5` for "Strong Order Block".
    Weights are only ever 1.0 or 1.5, so weightedVol/vol is a volume-weighted
    mean of those two values and is mathematically capped at exactly 1.5. With
    a strict `>`, the label can only fire when every touching bar is a
    significant-volume bar AND floating-point summation happens to round the
    ratio a fraction above 1.5 — which happens in roughly 4% of such cases, at
    random. The label is therefore effectively dead in the original.

    Here the threshold is exposed as `ob_ratio_pct`: the share of zone volume
    that traded on significant-volume bars, expressed as the percentage lift
    of weighted over raw volume. Its usable range is 0-50%, since 50% is the
    ceiling (every bar significant). 25% is a sensible default — half the
    zone's volume arrived on above-average-volume bars.
    """
    vol = zone["vol"]
    wvol = zone["wvol"]
    ratio = ((wvol / vol - 1) * 100) if vol > 0 else 0.0
    target = zone["count"] if filter_by == "Count" else wvol
    pct = (target / filter_value * 100) if filter_value and filter_value > 0 else 0.0

    if ratio >= ob_ratio_pct and vol > 0:
        block = "Strong Order Block"
    elif 30 <= pct <= 50:
        block = "Order Block"
    else:
        block = "—"

    liquidity = "Fair Value Liquidity" if ratio > 0 else "Normal Liquidity"

    zone["ratio"] = ratio
    zone["pct_of_filter"] = pct
    zone["block"] = block
    zone["liquidity"] = liquidity
    zone["passes_filter"] = target > filter_value if filter_value else True
    return zone


# ---------------------------------------------------------------------------
# True Fair Value Gaps (3-candle imbalance)
# ---------------------------------------------------------------------------
def find_fvgs(df, max_age=60, min_gap_pct=0.0):
    """
    A bullish FVG exists at bar i when low[i] > high[i-2]: price moved so fast
    that the range between those two levels was never traded. Bearish is the
    mirror. Unlike the Pine script's volume-ratio label, this is an actual
    price imbalance.

    Returns the unfilled gaps, newest first.
    """
    if df is None or len(df) < 3:
        return []
    h = df["High"].to_numpy(float)
    l = df["Low"].to_numpy(float)
    c = df["Close"].to_numpy(float)
    n = len(c)
    out = []
    start = max(2, n - max_age)

    for i in range(start, n):
        # Bullish gap
        if l[i] > h[i - 2]:
            lo, hi = h[i - 2], l[i]
            gap_pct = (hi - lo) / lo * 100 if lo > 0 else 0
            if gap_pct >= min_gap_pct:
                filled = bool((l[i + 1:] <= lo).any()) if i + 1 < n else False
                if not filled:
                    out.append({"dir": "Bullish", "low": lo, "high": hi,
                                "idx": i, "time": df.index[i],
                                "gap_pct": gap_pct,
                                "bars_since": n - 1 - i})
        # Bearish gap
        if h[i] < l[i - 2]:
            lo, hi = h[i], l[i - 2]
            gap_pct = (hi - lo) / lo * 100 if lo > 0 else 0
            if gap_pct >= min_gap_pct:
                filled = bool((h[i + 1:] >= hi).any()) if i + 1 < n else False
                if not filled:
                    out.append({"dir": "Bearish", "low": lo, "high": hi,
                                "idx": i, "time": df.index[i],
                                "gap_pct": gap_pct,
                                "bars_since": n - 1 - i})

    out.sort(key=lambda z: -z["idx"])
    return out


# ---------------------------------------------------------------------------
# Per-stock evaluation
# ---------------------------------------------------------------------------
def evaluate_lq(df, params):
    """
    Run the full Liquidity Lens read on one stock and return a flat row of
    everything the screener can filter or display.
    """
    if df is None or len(df) < max(60, params['pivot_length'] * 4):
        return None

    d = df[['Open', 'High', 'Low', 'Close', 'Volume']].dropna(subset=['Close', 'High', 'Low']).copy()
    if len(d) < max(60, params['pivot_length'] * 4):
        return None

    close = d['Close']
    price = float(close.iloc[-1])
    if price <= 0:
        return None

    # --- EMAs ------------------------------------------------------------
    ema20 = close.ewm(span=20, adjust=False).mean()
    ema50 = close.ewm(span=50, adjust=False).mean()
    ema100 = close.ewm(span=100, adjust=False).mean()
    ema200 = close.ewm(span=200, adjust=False).mean()
    e20, e50 = float(ema20.iloc[-1]), float(ema50.iloc[-1])
    e100, e200 = float(ema100.iloc[-1]), float(ema200.iloc[-1])

    # --- BSP -------------------------------------------------------------
    bsp_series = bsp_on_timeframe(d, params['bsp_length'], params['bsp_rule'])
    bsp = float(bsp_series.iloc[-1]) if len(bsp_series) else 0.0
    bsp_prev = float(bsp_series.iloc[-2]) if len(bsp_series) > 1 else bsp

    # --- Strategy conditions, exactly as in the Pine script ---------------
    long_cond = (bsp > params['bsp_buy']) and (price > e20) and (e20 > e50)
    short_cond = (bsp < params['bsp_sell']) and (price < e20) and (e20 < e50)

    if long_cond:
        signal = "🟢 BUY"
    elif short_cond:
        signal = "🔴 SELL"
    elif bsp > params['bsp_buy']:
        signal = "🟡 BSP Buy (no EMA)"
    elif bsp < params['bsp_sell']:
        signal = "🟠 BSP Sell (no EMA)"
    else:
        signal = "⚪ Neutral"

    # --- Zones -----------------------------------------------------------
    highs, lows = build_zones(
        d,
        length=params['pivot_length'],
        area=params['area'],
        vol_period=params['vol_period'],
        vol_threshold=params['vol_threshold'],
        weight_mode=params['weight_mode']
    )
    fv = params['filter_value']
    fb = params['filter_by']
    ob_pct = params.get('ob_ratio_pct', 25.0)
    highs = [classify_zone(z, fv, fb, ob_pct) for z in highs]
    lows = [classify_zone(z, fv, fb, ob_pct) for z in lows]

    live_highs = [z for z in highs if not z['swept'] and z['passes_filter']]
    live_lows = [z for z in lows if not z['swept'] and z['passes_filter']]

    # Nearest unswept liquidity above and below the current price
    above = sorted([z for z in live_highs if z['level'] > price],
                   key=lambda z: z['level'])
    below = sorted([z for z in live_lows if z['level'] < price],
                   key=lambda z: -z['level'])

    nz_up = above[0] if above else None
    nz_dn = below[0] if below else None

    dist_up = ((nz_up['level'] - price) / price * 100) if nz_up else None
    dist_dn = ((price - nz_dn['level']) / price * 100) if nz_dn else None

    # Recently swept zones — liquidity grabs are the actionable event
    n = len(d)
    recent = params['recent_bars']
    swept_up = [z for z in highs if z['swept'] and z['swept_idx'] is not None
                and (n - 1 - z['swept_idx']) <= recent]
    swept_dn = [z for z in lows if z['swept'] and z['swept_idx'] is not None
                and (n - 1 - z['swept_idx']) <= recent]

    sweep_event = "—"
    sweep_age = None
    if swept_up or swept_dn:
        newest = max(swept_up + swept_dn, key=lambda z: z['swept_idx'])
        sweep_age = n - 1 - newest['swept_idx']
        sweep_event = ("⬆️ Buy-side swept" if newest['kind'] == 'high'
                       else "⬇️ Sell-side swept")

    # --- True FVGs --------------------------------------------------------
    fvgs = find_fvgs(d, max_age=params['fvg_lookback'],
                     min_gap_pct=params['fvg_min_pct'])
    bull_fvg = [z for z in fvgs if z['dir'] == 'Bullish']
    bear_fvg = [z for z in fvgs if z['dir'] == 'Bearish']
    nearest_fvg = fvgs[0] if fvgs else None

    in_fvg = None
    for z in fvgs:
        if z['low'] <= price <= z['high']:
            in_fvg = z
            break

    # --- Volume ------------------------------------------------------------
    vol = d['Volume'].fillna(0)
    last_vol = float(vol.iloc[-1])
    avg_vol = float(vol.rolling(params['vol_period']).mean().iloc[-1]) if len(vol) >= params['vol_period'] else float(vol.mean())
    rel_vol = (last_vol / avg_vol) if avg_vol > 0 else 0.0

    # --- Zone strength: the best live zone by weighted volume ---------------
    all_live = live_highs + live_lows
    strongest = max(all_live, key=lambda z: z['wvol']) if all_live else None

    # --- Composite LQ score -------------------------------------------------
    score = compute_lq_score(bsp, params, price, e20, e50, e100, e200,
                             dist_up, dist_dn, rel_vol, sweep_event,
                             in_fvg is not None, strongest)

    return {
        'LTP': price,
        'BSP': bsp,
        'BSP Δ': bsp - bsp_prev,
        'Signal': signal,
        'long': long_cond,
        'short': short_cond,
        'LQ Score': score,
        'EMA Stack': ("🟢 20>50>100>200" if e20 > e50 > e100 > e200 else
                      "🔴 20<50<100<200" if e20 < e50 < e100 < e200 else
                      "⚪ Mixed"),
        'Above EMA20': price > e20,
        'EMA20': e20, 'EMA50': e50, 'EMA100': e100, 'EMA200': e200,
        'Resistance': nz_up['level'] if nz_up else None,
        'Dist to Res %': dist_up,
        'Res Type': (f"{nz_up['block']} / {nz_up['liquidity']}"
                     if nz_up and nz_up['block'] != '—'
                     else (nz_up['liquidity'] if nz_up else None)),
        'Res Touches': nz_up['count'] if nz_up else None,
        'Support': nz_dn['level'] if nz_dn else None,
        'Dist to Sup %': dist_dn,
        'Sup Type': (f"{nz_dn['block']} / {nz_dn['liquidity']}"
                     if nz_dn and nz_dn['block'] != '—'
                     else (nz_dn['liquidity'] if nz_dn else None)),
        'Sup Touches': nz_dn['count'] if nz_dn else None,
        'Live Zones': len(all_live),
        'Order Blocks': sum(1 for z in all_live if z['block'] != '—'),
        'Strong OB': sum(1 for z in all_live if z['block'] == 'Strong Order Block'),
        'Sweep': sweep_event,
        'Sweep Age': sweep_age,
        'Bull FVG': len(bull_fvg),
        'Bear FVG': len(bear_fvg),
        'In FVG': (f"{in_fvg['dir']} {in_fvg['low']:.2f}-{in_fvg['high']:.2f}"
                   if in_fvg else "—"),
        'Nearest FVG': (f"{nearest_fvg['dir']} {nearest_fvg['gap_pct']:.2f}%"
                        if nearest_fvg else "—"),
        'Volume': last_vol,
        'Avg Volume': avg_vol,
        'Rel Vol': rel_vol,
        '_zones': all_live,
        '_fvgs': fvgs[:6],
        '_last_time': d.index[-1],
    }


def compute_lq_score(bsp, params, price, e20, e50, e100, e200,
                     dist_up, dist_dn, rel_vol, sweep_event, in_fvg, strongest):
    """
    A 0-100 confluence score for ranking. Deliberately direction-aware: it
    scores the strength of whichever side the BSP is leaning, so a strong
    short setup and a strong long setup both rank highly and the Signal
    column tells them apart.
    """
    bullish = bsp >= 0

    # BSP magnitude relative to the trigger level (0-30)
    trig = abs(params['bsp_buy'] if bullish else params['bsp_sell']) or 0.08
    s_bsp = min(abs(bsp) / max(trig * 2.5, 1e-9), 1.0) * 30

    # EMA alignment (0-25)
    if bullish:
        s_ema = (10 * (price > e20) + 6 * (e20 > e50)
                 + 5 * (e50 > e100) + 4 * (e100 > e200))
    else:
        s_ema = (10 * (price < e20) + 6 * (e20 < e50)
                 + 5 * (e50 < e100) + 4 * (e100 < e200))

    # Room to the liquidity being targeted (0-20). A long with untested
    # buy-side liquidity 2-8% overhead has somewhere to go; one already
    # pressed against it does not.
    target = dist_up if bullish else dist_dn
    if target is None:
        s_room = 8.0
    elif target < 0.5:
        s_room = 6.0
    elif target <= 8.0:
        s_room = 20.0
    elif target <= 15.0:
        s_room = 14.0
    else:
        s_room = 9.0

    # Liquidity sweep in the right direction (0-12). A sell-side sweep
    # followed by bullish pressure is the classic stop-run reversal.
    s_sweep = 0.0
    if bullish and 'Sell-side' in sweep_event:
        s_sweep = 12.0
    elif (not bullish) and 'Buy-side' in sweep_event:
        s_sweep = 12.0
    elif sweep_event != '—':
        s_sweep = 4.0

    # Price sitting inside an unfilled imbalance (0-6)
    s_fvg = 6.0 if in_fvg else 0.0

    # Volume participation (0-7)
    s_vol = max(0.0, min(1.0, (rel_vol - 0.7) / 0.8)) * 7

    return max(0.0, min(100.0, s_bsp + s_ema + s_room + s_sweep + s_fvg + s_vol))


# ---------------------------------------------------------------------------
# Universe screener
# ---------------------------------------------------------------------------
@st.cache_data(ttl=600, show_spinner=False)
def fetch_lq_batch(tickers_tuple, interval, period):
    """Batch OHLCV for the LQ scan. Cached 10 minutes."""
    return _batch_download(tickers_tuple, interval, period)


def run_lq_screener(universe, timeframe_label, params, direction="Both",
                    min_score=0, max_results=60, chunk_size=25):
    """
    Run the Liquidity Lens across a universe and return a ranked DataFrame.
    """
    cfg = LQ_TIMEFRAMES.get(timeframe_label, LQ_TIMEFRAMES["Daily"])
    tickers = list(universe.keys())
    total = len(tickers)
    if total == 0:
        return pd.DataFrame()

    results = []
    progress_bar = st.progress(0)
    status_text = st.empty()
    processed = 0

    for start in range(0, total, chunk_size):
        chunk = tickers[start:start + chunk_size]
        status_text.text(f"🔍 Scanning {cfg['label']} structure... "
                         f"{processed}/{total} | Matches: {len(results)}")

        data_map = fetch_lq_batch(tuple(chunk), cfg['interval'], cfg['period'])

        for ticker in chunk:
            processed += 1
            try:
                progress_bar.progress(min(processed / total, 1.0))
            except Exception:
                pass

            df = data_map.get(ticker)
            if df is None or df.empty:
                continue

            # Derived timeframes (e.g. 4H) are resampled from the base pull
            if cfg.get('resample'):
                df = lq_resample(df, cfg['resample'])

            try:
                row = evaluate_lq(df, params)
            except Exception:
                row = None
            if not row:
                continue

            if row['LTP'] < params['min_price']:
                continue
            if row['Avg Volume'] < params['min_avg_volume']:
                continue

            if direction == "Long only" and not row['long']:
                continue
            if direction == "Short only" and not row['short']:
                continue
            if direction == "Signals only" and not (row['long'] or row['short']):
                continue

            if row['LQ Score'] < min_score:
                continue

            row['Ticker'] = ticker
            row['Name'] = universe.get(ticker, ticker)
            row['Timeframe'] = cfg['label']
            row['Last Bar'] = (row['_last_time'].strftime('%d-%b %H:%M')
                               if hasattr(row['_last_time'], 'strftime')
                               else str(row['_last_time']))
            row['Valuation'] = build_valuation_link(ticker)
            results.append(row)

    try:
        progress_bar.empty()
        status_text.empty()
    except Exception:
        pass

    if not results:
        return pd.DataFrame()

    df_out = pd.DataFrame(results)
    df_out = df_out.sort_values(['LQ Score', 'BSP'],
                                ascending=[False, False]).head(max_results)
    return df_out.reset_index(drop=True)


# ============================================================================
# CHART GENERATION FUNCTIONS
# ============================================================================
def create_gauge_chart(upside_pe, upside_ev):
    """Create professional dual gauge chart for valuations"""
    fig = make_subplots(
        rows=1, cols=2,
        specs=[[{'type': 'indicator'}, {'type': 'indicator'}]],
        horizontal_spacing=0.15
    )
    
    # PE Multiple Gauge
    fig.add_trace(go.Indicator(
        mode="gauge+number+delta",
        value=upside_pe if upside_pe else 0,
        number={'suffix': "%", 'font': {'size': 28, 'color': '#e2e8f0', 'family': 'Inter'}},
        delta={'reference': 0, 'increasing': {'color': "#34d399"}, 'decreasing': {'color': "#f87171"}},
        title={'text': "PE Multiple", 'font': {'size': 14, 'color': '#a78bfa', 'family': 'Inter'}},
        gauge={
            'axis': {'range': [-50, 50], 'tickwidth': 2, 'tickcolor': "#64748b", 'tickfont': {'color': '#94a3b8'}},
            'bar': {'color': "#7c3aed", 'thickness': 0.75},
            'bgcolor': "#1e1b4b",
            'borderwidth': 2,
            'bordercolor': "#4c1d95",
            'steps': [
                {'range': [-50, -20], 'color': '#7f1d1d'},
                {'range': [-20, 0], 'color': '#78350f'},
                {'range': [0, 20], 'color': '#14532d'},
                {'range': [20, 50], 'color': '#065f46'}
            ],
            'threshold': {
                'line': {'color': "#f472b6", 'width': 4},
                'thickness': 0.8,
                'value': 0
            }
        }
    ), row=1, col=1)
    
    # EV/EBITDA Gauge
    fig.add_trace(go.Indicator(
        mode="gauge+number+delta",
        value=upside_ev if upside_ev else 0,
        number={'suffix': "%", 'font': {'size': 28, 'color': '#e2e8f0', 'family': 'Inter'}},
        delta={'reference': 0, 'increasing': {'color': "#34d399"}, 'decreasing': {'color': "#f87171"}},
        title={'text': "EV/EBITDA", 'font': {'size': 14, 'color': '#a78bfa', 'family': 'Inter'}},
        gauge={
            'axis': {'range': [-50, 50], 'tickwidth': 2, 'tickcolor': "#64748b", 'tickfont': {'color': '#94a3b8'}},
            'bar': {'color': "#ec4899", 'thickness': 0.75},
            'bgcolor': "#1e1b4b",
            'borderwidth': 2,
            'bordercolor': "#4c1d95",
            'steps': [
                {'range': [-50, -20], 'color': '#7f1d1d'},
                {'range': [-20, 0], 'color': '#78350f'},
                {'range': [0, 20], 'color': '#14532d'},
                {'range': [20, 50], 'color': '#065f46'}
            ],
            'threshold': {
                'line': {'color': "#f472b6", 'width': 4},
                'thickness': 0.8,
                'value': 0
            }
        }
    ), row=1, col=2)
    
    fig.update_layout(
        height=300,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'family': 'Inter', 'color': '#e2e8f0'}
    )
    return fig

def create_valuation_comparison_chart(vals):
    """Create professional bar chart comparing current vs fair values"""
    categories = []
    current_vals = []
    fair_vals = []
    
    if vals['fair_value_pe']:
        categories.append('PE Multiple')
        current_vals.append(vals['price'])
        fair_vals.append(vals['fair_value_pe'])
    
    if vals['fair_value_ev']:
        categories.append('EV/EBITDA')
        current_vals.append(vals['price'])
        fair_vals.append(vals['fair_value_ev'])
    
    if not categories:
        return None
    
    fig = go.Figure()
    
    # Current Price bars
    fig.add_trace(go.Bar(
        name='Current Price',
        x=categories,
        y=current_vals,
        marker=dict(
            color='#6366f1',
            line=dict(color='#818cf8', width=2),
        ),
        text=[f'₹{v:,.2f}' for v in current_vals],
        textposition='outside',
        textfont=dict(size=12, color='#e2e8f0', family='Inter')
    ))
    
    # Fair Value bars
    colors = ['#34d399' if fv > cv else '#f87171' for fv, cv in zip(fair_vals, current_vals)]
    fig.add_trace(go.Bar(
        name='Fair Value',
        x=categories,
        y=fair_vals,
        marker=dict(
            color=colors,
            line=dict(color=['#6ee7b7' if c == '#34d399' else '#fca5a5' for c in colors], width=2),
        ),
        text=[f'₹{v:,.2f}' for v in fair_vals],
        textposition='outside',
        textfont=dict(size=12, color='#e2e8f0', family='Inter')
    ))
    
    fig.update_layout(
        barmode='group',
        height=350,
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Inter', size=11, color='#e2e8f0'),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="center",
            x=0.5,
            font=dict(size=12, color='#e2e8f0')
        ),
        xaxis=dict(
            showgrid=False,
            showline=True,
            linecolor='#4c1d95',
            tickfont=dict(size=11, color='#e2e8f0')
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='rgba(167, 139, 250, 0.2)',
            showline=False,
            tickprefix='₹',
            tickfont=dict(size=10, color='#a78bfa')
        ),
        margin=dict(l=40, r=30, t=40, b=30)
    )
    
    return fig

def create_52week_range_display(vals):
    """Create 52-week price range display using HTML/CSS"""
    low = vals.get('52w_low', 0)
    high = vals.get('52w_high', 0)
    current = vals.get('price', 0)
    
    if not all([low, high, current]) or high <= low:
        return None
    
    # Calculate position percentage
    position = ((current - low) / (high - low)) * 100
    position = max(0, min(100, position))  # Clamp between 0-100
    
    html = f'''
    <div class="range-container">
        <div class="range-labels">
            <span>52W Low: ₹{low:,.2f}</span>
            <span>52W High: ₹{high:,.2f}</span>
        </div>
        <div class="range-bar">
            <div class="range-indicator" style="left: {position}%;"></div>
        </div>
        <div class="range-info">
            Current Price: ₹{current:,.2f} ({position:.1f}% of range)
        </div>
    </div>
    '''
    return html

# ============================================================================
# PDF REPORT GENERATION
# ============================================================================
def create_pdf_report(company, ticker, sector, vals):
    """Generate professional PDF report"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=30, leftMargin=30, topMargin=30, bottomMargin=18)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'Title', 
        parent=styles['Heading1'], 
        fontSize=24, 
        textColor=colors.HexColor('#7c3aed'), 
        alignment=TA_CENTER,
        spaceAfter=20
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=12,
        textColor=colors.HexColor('#64748b'),
        alignment=TA_CENTER,
        spaceAfter=30
    )
    
    story = []
    story.append(Paragraph("NYZTrade Comprehensive Analysis", title_style))
    story.append(Paragraph("Professional Stock Valuation Report", subtitle_style))
    story.append(Spacer(1, 10))
    
    # Company Info
    story.append(Paragraph(f"{company}", styles['Heading2']))
    story.append(Paragraph(f"Ticker: {ticker} | Sector: {sector}", styles['Normal']))
    story.append(Paragraph(f"Report Date: {datetime.now().strftime('%B %d, %Y')}", styles['Normal']))
    story.append(Spacer(1, 30))
    
    # Calculate averages
    ups = [v for v in [vals['upside_pe'], vals['upside_ev']] if v is not None]
    avg_up = np.mean(ups) if ups else 0
    fairs = [v for v in [vals['fair_value_pe'], vals['fair_value_ev']] if v is not None]
    avg_fair = np.mean(fairs) if fairs else vals['price']
    
    # Fair Value Summary
    fair_data = [
        ['Metric', 'Value'],
        ['Fair Value', f"₹ {avg_fair:,.2f}"],
        ['Current Price', f"₹ {vals['price']:,.2f}"],
        ['Potential Upside', f"{avg_up:+.2f}%"]
    ]
    fair_table = Table(fair_data, colWidths=[3*inch, 2.5*inch])
    fair_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#7c3aed')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#f8fafc')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e2e8f0')),
        ('FONTSIZE', (0, 1), (-1, -1), 11),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
    ]))
    story.append(fair_table)
    story.append(Spacer(1, 25))
    
    # Disclaimer
    disclaimer_style = ParagraphStyle(
        'Disclaimer',
        parent=styles['Normal'],
        fontSize=8,
        textColor=colors.HexColor('#94a3b8'),
        spaceBefore=20
    )
    story.append(Paragraph(
        "DISCLAIMER: This report is for educational purposes only and does not constitute financial advice. "
        "Always consult a qualified financial advisor before making investment decisions.",
        disclaimer_style
    ))
    
    doc.build(story)
    buffer.seek(0)
    return buffer

# ============================================================================
# MAIN APPLICATION
# ============================================================================
UI_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600&display=swap');
h1, h2, h3, h4, .nz-top { font-family: 'IBM Plex Sans', sans-serif !important; letter-spacing: -0.01em; }
.block-container { max-width: 1120px; padding-top: 3.5rem; }
.nz-top { display: flex; flex-wrap: wrap; align-items: baseline; gap: .4rem 1rem;
  background: linear-gradient(90deg, #312E81, #0E7490); border-radius: 14px;
  padding: .9rem 1.3rem; margin-bottom: 1rem; color: #fff; }
.nz-brand { font-size: 1.5rem; font-weight: 600; }
.nz-tag { opacity: .9; font-size: .95rem; }
.nz-hero { background: linear-gradient(120deg, #312E81, #6D28D9 45%, #DB2777 80%, #EA580C);
  border-radius: 20px; padding: 2.4rem 2rem; margin-bottom: 1.5rem; }
.nz-hero h2, .nz-hero p { color: #fff !important; margin: 0; }
.nz-hero h2 { font-size: 2.1rem; }
.nz-hero p { font-size: 1.05rem; margin-top: .4rem; }
h3 { border-bottom: 3px solid; border-image: linear-gradient(90deg,#6D28D9,#DB2777,#EA580C) 1; }
.nz-foot { margin-top: 3rem; padding-top: 1rem; border-top: 1px solid rgba(128,128,128,.28);
  font-size: .8rem; line-height: 1.6; opacity: .65; }
[data-testid="stBaseButton-primary"] { background: linear-gradient(90deg,#6D28D9,#DB2777); border: 0; color: #fff; }
[data-testid="stBaseButton-primary"]:hover { filter: brightness(1.12); color: #fff; }
</style>
"""

TOOL_GUIDE = [
    ("🎯 Industry Screener", "Find undervalued stocks in an industry.", "#4F46E5", "#7C3AED"),
    ("🧮 Manual Valuation", "Value a company with live peer multiples.", "#0F766E", "#0E9F6E"),
    ("🔍 LQ Lens Screener", "Scan any industry for liquidity zones.", "#1D4ED8", "#0891B2"),
    ("📈 Individual Analysis", "Study a single stock in detail.", "#BE185D", "#E11D48"),
    ("📅 Earnings + Value Screener", "Match valuation upside with results dates.", "#B45309", "#D9480F"),
    ("📰 News Sentiment Screener", "Rank industries and stocks by recent news.", "#7E22CE", "#C026D3"),
    ("📊 Industry Explorer", "Browse the stocks in each industry.", "#166534", "#4D7C0F"),
    ("🎬 Video Tutorials", "Learn how to use each tool.", "#B91C1C", "#C2410C"),
]

UI_CSS += "<style>" + "".join(
    f".st-key-tool{i} {{ background: linear-gradient(135deg, {a}, {b}); border: 0 !important; "
    f"border-radius: 16px; padding: 1.1rem 1.25rem; box-shadow: 0 8px 22px {a}44; }}"
    f".st-key-tool{i} p {{ color: #fff; }}"
    f".st-key-tool{i} button {{ background: #fff; border: 0; }}"
    f".st-key-tool{i} button p {{ color: {a}; font-weight: 600; }}"
    for i, (_, _, a, b) in enumerate(TOOL_GUIDE)) + "</style>"


def plain_label(text):
    """Mode name without its leading icon. The stored value is unchanged."""
    return text.split(" ", 1)[1]


def open_tool(name):
    st.session_state["mode_select"] = name


def render_home():
    st.markdown(
        '<div class="nz-hero"><h2>Find value. Time your entry.</h2>'
        '<p>Screen, value and chart NSE and BSE stocks in one place.</p></div>',
        unsafe_allow_html=True)
    cols = st.columns(2)
    for i, (name, text, _, _) in enumerate(TOOL_GUIDE):
        with cols[i % 2]:
            with st.container(border=True, key=f"tool{i}"):
                icon, title = name.split(" ", 1)
                st.markdown(f"#### {icon} {title}")
                st.markdown(text)
                st.button(f"Open {title}", key=f"open_{i}", on_click=open_tool,
                          args=(name,), use_container_width=True)


def main():
    # ------------------------------------------------------------------
    # NAVIGATION / DEEP-LINK HANDLING (screener result -> valuation screen)
    # ------------------------------------------------------------------
# >>> NYZ MERGE 12/5: video tutorials mode <<<
    MODE_OPTIONS = [
        "🏠 Home",
        "🎯 Industry Screener",
        "📅 Earnings + Value Screener",
        "📰 News Sentiment Screener",
        "🔍 LQ Lens Screener",
        "🧮 Manual Valuation",
        "📈 Individual Analysis",
        "📊 Industry Explorer",
        "🎬 Video Tutorials",
    ]

    # Apply any pending navigation requested on the previous run
    if st.session_state.get("_pending_mode"):
        st.session_state["mode_select"] = st.session_state.pop("_pending_mode")

    # Handle ?mode=valuation&ticker=XXX deep links coming from the result tables
    _qp_ticker = _get_query_param("ticker")
    if _qp_ticker and st.session_state.get("_last_qp_ticker") != _qp_ticker:
        st.session_state["_last_qp_ticker"] = _qp_ticker
        st.session_state["deeplink_ticker"] = str(_qp_ticker).upper()
        st.session_state["input_method_radio"] = "✏️ Direct Ticker"
        st.session_state["auto_analyze"] = True
        st.session_state["mode_select"] = "📈 Individual Analysis"

    if "mode_select" not in st.session_state:
        st.session_state["mode_select"] = MODE_OPTIONS[0]

    # Header
    st.markdown(UI_CSS, unsafe_allow_html=True)
    st.markdown(
        '<div class="nz-top"><span class="nz-brand">NYZTrade</span>'
        '<span class="nz-tag">Stock screening and valuation for NSE and BSE</span></div>',
        unsafe_allow_html=True)

    mode = st.session_state["mode_select"]

    # Mode-specific content
    if mode != "🏠 Home":
        st.button("← Back to home", type="primary", on_click=open_tool, args=("🏠 Home",))

    if mode == "🏠 Home":
        render_home()

    elif mode == "🎯 Industry Screener":
        
        st.markdown("### Industry screener")
        
        # Industry selection with stock counts
        industries = sorted(get_all_categories())
        industry_options = []
        for industry in industries:
            stock_count = len(get_stocks_by_category(industry))
            industry_options.append(f"{industry} ({stock_count} stocks)")
        
        panel = st.container(border=True)
        sc_a, sc_b, sc_c = panel.columns(3)
        selected_industry_with_count = sc_a.selectbox("Select Industry", industry_options)
        selected_industry = selected_industry_with_count.split(" (")[0]  # Extract industry name
        
        # Strategy selection  
        strategy_options = [
            ("undervalued", "Undervalued (15%+ upside)"),
            ("undervalued_near_high", "Near 52-week high"),
            ("undervalued_supertrend", "SuperTrend bullish")
           
        ]
        
        strategy_choice = sc_b.selectbox(
            "Screening Strategy",
            strategy_options,
            format_func=lambda x: x[1]
        )
        
        strategy_type = strategy_choice[0]
        strategy_name = strategy_choice[1]
        
        # Parameters
        max_results = sc_c.slider("Max Results", 10, 100, 30)
        
        # Run screener
        if panel.button("Run screener", type="primary", use_container_width=True):
            
            # Show industry info
            industry_stocks = get_stocks_by_category(selected_industry)
            sector = get_sector_for_industry(selected_industry)
            
            st.markdown(f'''
            <div class="highlight-box">
                <h3>📊 {strategy_name}</h3>
                <p><strong>Industry:</strong> {selected_industry}</p>
                <p><strong>Sector:</strong> {sector}</p>
                <p><strong>Universe:</strong> {len(industry_stocks):,} stocks</p>
            </div>
            ''', unsafe_allow_html=True)
            
            # Run screener
            with st.spinner(f"🔍 Screening {len(industry_stocks):,} stocks..."):
                results_df = run_industry_screener(selected_industry, strategy_type, max_results)
            
            # Persist results so they survive reruns (needed for the valuation deep-link)
            st.session_state['screener_results'] = results_df
            st.session_state['screener_meta'] = {
                'industry': selected_industry,
                'strategy_type': strategy_type,
                'strategy_name': strategy_name
            }
        
        # ------------------------------------------------------------------
        # Render persisted screener results
        # ------------------------------------------------------------------
        results_df = st.session_state.get('screener_results')
        meta = st.session_state.get('screener_meta', {})
        
        if results_df is not None:
            _industry = meta.get('industry', selected_industry)
            _strategy_type = meta.get('strategy_type', strategy_type)
            _strategy_name = meta.get('strategy_name', strategy_name)
            
            if results_df.empty:
                st.warning(f"❌ No stocks found matching {_strategy_name} criteria in {_industry}")
            else:
                # Display results
                st.markdown(f'''
                <div class="success-message">
                    ✅ Found <strong>{len(results_df)}</strong> opportunities in {_industry}<br>
                    🎯 Strategy: {_strategy_name}
                </div>
                ''', unsafe_allow_html=True)
                
                # Sort results by upside
                results_df = results_df.sort_values('Upside %', ascending=False)
                
                # Format display
                display_df = results_df.copy()
                
                # Format currency columns
                for col in ['Price', 'Fair Value']:
                    if col in display_df.columns:
                        display_df[col] = display_df[col].apply(lambda x: f"₹{x:,.2f}" if pd.notna(x) else 'N/A')
                
                # Format percentage columns
                for col in ['Upside %', 'ROE %', 'From 52W High %', 'From 52W Low %', 'Dividend Yield %']:
                    if col in display_df.columns:
                        display_df[col] = display_df[col].apply(lambda x: f"{x:+.1f}%" if pd.notna(x) else 'N/A')
                
                # Format ratio columns
                for col in ['PE Ratio', 'PB Ratio', 'Beta']:
                    if col in display_df.columns:
                        display_df[col] = display_df[col].apply(lambda x: f"{x:.2f}" if pd.notna(x) else 'N/A')
                
                # Format volume columns (latest traded volume + relative volume)
                for col in ['Volume', 'Avg Volume']:
                    if col in display_df.columns:
                        display_df[col] = display_df[col].apply(format_volume)
                if 'Rel Vol' in display_df.columns:
                    display_df['Rel Vol'] = display_df['Rel Vol'].apply(
                        lambda x: f"{x:.2f}x" if pd.notna(x) else 'N/A'
                    )
                
                # Format market cap
                if 'Market Cap' in display_df.columns:
                    display_df['Market Cap'] = display_df['Market Cap'].apply(
                        lambda x: f"₹{x/10000000:,.0f}Cr" if pd.notna(x) else 'N/A'
                    )
                
                # Select key columns for display (now includes latest Volume + Valuation link)
                display_columns = ['Ticker', 'Name', 'Price', 'Fair Value', 'Upside %', 'PE Ratio',
                                   'Volume', 'Avg Volume', 'Rel Vol', 'From 52W High %', 'Cap Type', 'Valuation']
                display_columns = [c for c in display_columns if c in display_df.columns]
                
                # Display table
                st.dataframe(
                    display_df[display_columns],
                    use_container_width=True,
                    hide_index=True,
                    height=min(500, len(display_df) * 35 + 100),
                    column_config=valuation_column_config()
                )
                
                # In-app jump to the valuation screen for any screened stock
                render_valuation_jump(results_df, "industry_screener")
                
                # Download CSV
                csv = results_df.to_csv(index=False)
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f"NYZTrade_{_industry.replace(' ', '_')}_{_strategy_type}_{timestamp}.csv"
                
                st.download_button(
                    f"📥 Download Results ({len(results_df)} stocks)",
                    data=csv,
                    file_name=filename,
                    mime="text/csv",
                    use_container_width=True
                )
        else:
            st.info("Choose an industry and strategy above, then select Run screener.")
    
    elif mode == "📅 Earnings + Value Screener":
        
        st.markdown("### 📅 Earnings + Value Screener")
        st.caption("Undervalued stocks trading near their 52-week high, filtered by where "
                   "they sit in the earnings calendar. No breakout or momentum criteria.")
        
        # ---------------- Universe ----------------
        panel = st.container(border=True)
        ev_a, ev_b, ev_c = panel.columns(3)
        ev_a.markdown("### 🌐 Universe")
        universe_mode = ev_a.selectbox(
            "Source", ["Preset Watchlist", "By Industry", "Custom Tickers"]
        )
        
        universe = {}
        universe_label = ""
        
        if universe_mode == "Preset Watchlist":
            preset = ev_a.selectbox("Watchlist", list(BREAKOUT_PRESET_UNIVERSES.keys()))
            universe = {t: t.replace('.NS', '').replace('.BO', '') for t in BREAKOUT_PRESET_UNIVERSES[preset]}
            universe_label = preset
        
        elif universe_mode == "By Industry":
            ev_industries = sorted(get_all_categories())
            ev_options = [f"{ind} ({len(get_stocks_by_category(ind))} stocks)" for ind in ev_industries]
            ev_selected = ev_a.selectbox("Industry", ev_options)
            ev_industry = ev_selected.split(" (")[0]
            universe = dict(get_stocks_by_category(ev_industry))
            universe_label = ev_industry
            scan_cap = ev_a.slider("Max stocks to scan", 20, 600, 200, step=20)
            if len(universe) > scan_cap:
                universe = dict(list(universe.items())[:scan_cap])
        
        else:
            custom_input = ev_a.text_area(
                "Tickers (comma or newline separated)",
                placeholder="RELIANCE.NS, TCS.NS, HDFCBANK.NS",
                height=120
            )
            raw = [x.strip().upper() for x in custom_input.replace("\n", ",").split(",") if x.strip()]
            raw = [x if x.endswith(('.NS', '.BO')) else f"{x}.NS" for x in raw]
            universe = {t: t.replace('.NS', '').replace('.BO', '') for t in raw}
            universe_label = "Custom List"
        
        # ---------------- The three criteria ----------------
        ev_a.markdown("### 📈 52-Week High Proximity")
        near_high_pct = ev_a.slider(
            "Within % of 52W high", 0.5, 25.0, 5.0, 0.5,
            help="How close to the 52-week high the stock must be trading. "
                 "5% means the price is no more than 5% below its 52-week high."
        )
        
        ev_a.markdown("### 💰 Valuation")
        
        ev_a.checkbox(
            "Industry P/E = peer average", value=True, key="use_peer_pe",
            help="Replaces the static benchmark table with the mean trailing P/E "
                 "of the stocks in that industry. Stocks with no P/E are excluded, "
                 "not counted as zero. Applies to every screen in the app."
        )
        if st.session_state.get("use_peer_pe"):
            with ev_a.expander("Peer P/E settings"):
                st.number_input("Max stocks sampled", 10, 300, 60, 10,
                                key="peer_pe_sample",
                                help="First run costs one cached call per stock.")
                st.number_input("Ignore P/E above", 20.0, 1000.0, 200.0, 10.0,
                                key="peer_pe_cap",
                                help="One 900x outlier moves a 20-stock mean by "
                                     "45 points. Set very high to disable.")
                st.number_input("Min stocks required", 1, 20, 3, 1,
                                key="peer_pe_min_n",
                                help="Below this, the static benchmark is kept.")
        
        min_upside = ev_a.slider(
            "Min Upside % vs Fair Value", 0, 100, 15, 5,
            help="Fair value uses the same model as the Industry Screener, so the "
                 "numbers reconcile between the two screens."
        )
        
        ev_b.markdown("### 📅 Earnings Window")
        earnings_choice = ev_b.selectbox(
            "Earnings filter", list(EARNINGS_MODES.keys()), index=0
        )
        earnings_mode = EARNINGS_MODES[earnings_choice]
        
        reported_days = 30
        upcoming_days = 30
        if earnings_mode in ("reported", "either"):
            reported_days = ev_b.slider("Reported within last N days", 1, 90, 30, 1)
        if earnings_mode in ("upcoming", "either"):
            upcoming_days = ev_b.slider("Due within next N days", 1, 90, 30, 1)
        
        with ev_b.expander("🔎 Earnings date sources"):
            st.caption("Yahoo has no earnings dates for much of the NSE mid and "
                       "small cap universe. These fallbacks fill the gaps.")
            allow_estimate = st.checkbox(
                "Estimate from quarter end", value=True,
                help="When no announcement date exists, infer one from the most "
                     "recent reported quarter plus the SEBI filing deadline "
                     "(45 days, 60 for Q4). Always flagged as an estimate."
            )
            allow_nse = st.checkbox(
                "Try NSE board meetings", value=False,
                help="Queries the NSE board-meeting calendar. NSE blocks most "
                     "datacentre IPs, so this usually fails on Streamlit Cloud "
                     "and other hosted environments. Slow when it does work."
            )
            if allow_nse:
                st.caption("⚠️ Adds a per-stock web request. Expect it to fail "
                           "silently when hosted.")
        
        if earnings_mode == "upcoming":
            ev_b.warning(
                "⚠️ Holding into an earnings date means holding gap risk. A gap "
                "through your stop is an uncontrolled loss, not a controlled one."
            )
        
        ev_c.markdown("### 🎚️ Basic Filters")
        min_price = ev_c.number_input("Min Price (₹)", min_value=1.0, value=20.0, step=5.0)
        min_avg_volume = ev_c.number_input("Min Avg Daily Volume", min_value=0,
                                                 value=50000, step=10000)
        max_results = ev_c.slider("Max Results", 10, 100, 40, key="ev_max_results")
        max_valuation_calls = ev_c.slider(
            "Max stocks to value", 25, 300, 150, 25,
            help="Caps the per-ticker work after the 52-week high filter. Lower is faster."
        )
        final_rank = ev_c.selectbox(
            "Rank results by",
            ["Upside %", "Closest to 52W High", "Earnings Soonest", "Best Surprise"]
        )
        
        with st.expander("📐 How this screen works, and what the two earnings windows mean"):
            st.markdown("""
Three filters, applied in this order so the expensive calls only touch survivors:

1. **Near the 52-week high** — from daily bars, batched. Breakouts into blue sky
   have better follow-through than breakouts in the middle of a range.
2. **Undervalued** — price below the fair value estimate, same model the Industry
   Screener uses.
3. **Earnings window** — where the stock sits in its reporting cycle.

**These two earnings windows are opposite trades, and it matters which you pick.**

*Reported in the last N days* is **post-earnings announcement drift** — a documented
tendency for price to keep moving in the direction of an earnings surprise for weeks
afterwards. The event risk is behind you and the surprise is known, which is why the
**Last Surprise** column matters most in this mode: drift follows the beats.

*Due in the next N days* is the **run-up** trade, and it carries the risk I would
normally tell you to screen out. You are holding through a binary event. A gap
against you passes straight through a stop. If you run this mode, size for the gap
rather than for the stop.

Combining "undervalued" with "near 52-week high" is deliberately contrarian — most
stocks near highs are not cheap. Expect few results, and treat a large `Upside %`
on a stock at its high with suspicion: check whether the fair value is being driven
by a single depressed input like a trailing EPS that has since recovered.
            """)
        
        if st.session_state.get("use_peer_pe") and universe_mode == "By Industry" and universe_label:
            _peer = compute_peer_industry_pe(
                universe_label,
                max_sample=int(st.session_state.get("peer_pe_sample", 60)),
                pe_cap=float(st.session_state.get("peer_pe_cap", 200.0))
            )
            if _peer and _peer.get('n', 0) > 0:
                _static = None
                try:
                    _static = INDUSTRY_BENCHMARKS.get(universe_label, {}).get('pe')
                except Exception:
                    pass
                pc1, pc2, pc3, pc4 = st.columns(4)
                pc1.metric("Peer P/E (mean)", f"{_peer['mean']:.2f}")
                pc2.metric("Peer P/E (median)", f"{_peer['median']:.2f}")
                pc3.metric("Stocks with P/E", f"{_peer['n']} / {_peer['sample_size']}")
                pc4.metric("Static table P/E", f"{_static:.2f}" if _static else "N/A")
                st.caption(
                    f"Excluded — no P/E: {_peer['excluded_missing']} · "
                    f"loss-making or negative: {_peer['excluded_negative']} · "
                    f"above cap: {_peer['excluded_outlier']}. "
                    f"The mean of the {_peer['n']} available P/Es is what the fair "
                    f"value model uses."
                )
                if _peer['median'] and abs(_peer['mean'] - _peer['median']) > 0.35 * _peer['median']:
                    st.warning(
                        f"⚠️ Mean ({_peer['mean']:.1f}) and median ({_peer['median']:.1f}) "
                        f"diverge sharply, so the average is being pulled by a few "
                        f"high-P/E names. Consider lowering the 'Ignore P/E above' cap."
                    )
        
        if panel.button("🔍 Run Screen", type="primary"):
            if not universe:
                st.warning("❌ No tickers in the selected universe.")
            else:
                st.markdown(f'''
                <div class="highlight-box">
                    <h3>📅 {earnings_choice}</h3>
                    <p><strong>Universe:</strong> {universe_label} ({len(universe):,} stocks)</p>
                    <p><strong>Within:</strong> {near_high_pct:.1f}% of 52W high &nbsp;•&nbsp;
                       <strong>Min Upside:</strong> {min_upside}%</p>
                </div>
                ''', unsafe_allow_html=True)
                
                with st.spinner(f"🔍 Screening {len(universe):,} stocks..."):
                    ev_df, ev_funnel = run_earnings_value_screener(
                        universe=universe,
                        near_high_pct=near_high_pct,
                        min_upside=min_upside,
                        earnings_mode=earnings_mode,
                        upcoming_days=upcoming_days,
                        reported_days=reported_days,
                        min_price=min_price,
                        min_avg_volume=min_avg_volume,
                        max_results=max_results,
                        max_valuation_calls=max_valuation_calls,
                        final_rank=final_rank,
                        allow_nse=allow_nse,
                        allow_estimate=allow_estimate
                    )
                
                st.session_state['ev_results'] = ev_df
                st.session_state['ev_funnel'] = ev_funnel
                st.session_state['ev_meta'] = {
                    'universe_label': universe_label,
                    'earnings_choice': earnings_choice,
                    'near_high_pct': near_high_pct,
                    'min_upside': min_upside
                }
        
        # ---------------- Render results ----------------
        ev_df = st.session_state.get('ev_results')
        ev_meta = st.session_state.get('ev_meta', {})
        ev_funnel = st.session_state.get('ev_funnel', {})
        
        if ev_df is not None:
            if ev_funnel:
                st.markdown("##### 🔻 Funnel")
                c1, c2, c3, c4, c5 = st.columns(5)
                c1.metric("Scanned", ev_funnel.get('scanned', 0))
                c2.metric("Had Data", ev_funnel.get('with_data', 0))
                c3.metric("Near 52W High", ev_funnel.get('near_high', 0))
                c4.metric("Undervalued", ev_funnel.get('undervalued', 0))
                c5.metric("Earnings Match", ev_funnel.get('earnings_ok', 0))
            
            if ev_df.empty:
                st.warning(
                    "❌ Nothing passed all three filters. The binding constraint is usually "
                    "the combination of *undervalued* and *near the 52-week high* — those two "
                    "pull against each other. Widen the 52-week band, lower the minimum "
                    "upside, or check the funnel above to see which stage emptied out."
                )
            else:
                st.markdown(f'''
                <div class="success-message">
                    ✅ <strong>{len(ev_df)}</strong> undervalued stocks near their 52-week high<br>
                    📅 {ev_meta.get('earnings_choice', earnings_choice)}<br>
                    🌐 Universe: {ev_meta.get('universe_label', universe_label)}
                </div>
                ''', unsafe_allow_html=True)
                
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Results", len(ev_df))
                m2.metric("Avg Upside",
                          f"{ev_df['Upside %'].mean():+.1f}%"
                          if 'Upside %' in ev_df.columns and ev_df['Upside %'].notna().any() else "N/A")
                m3.metric("Avg From High",
                          f"{ev_df['From High %'].mean():.2f}%"
                          if 'From High %' in ev_df.columns and ev_df['From High %'].notna().any() else "N/A")
                if 'Surprise %' in ev_df.columns and ev_df['Surprise %'].notna().any():
                    m4.metric("Beats", int((ev_df['Surprise %'] > 0).sum()))
                else:
                    m4.metric("Beats", "N/A")
                
                ev_display = ev_df.copy()
                
                for col in ['LTP', '52W High', 'Fair Value']:
                    if col in ev_display.columns:
                        ev_display[col] = ev_display[col].apply(
                            lambda x: f"₹{x:,.2f}" if pd.notna(x) else 'N/A')
                
                for col in ['Chg %', 'From High %', 'Upside %', 'From Low %']:
                    if col in ev_display.columns:
                        ev_display[col] = ev_display[col].apply(
                            lambda x: f"{x:+.2f}%" if pd.notna(x) else 'N/A')
                
                for col in ['Volume', 'Avg Volume']:
                    if col in ev_display.columns:
                        ev_display[col] = ev_display[col].apply(format_volume)
                if 'Rel Vol' in ev_display.columns:
                    ev_display['Rel Vol'] = ev_display['Rel Vol'].apply(
                        lambda x: f"{x:.2f}x" if pd.notna(x) else 'N/A')
                if 'PE Ratio' in ev_display.columns:
                    ev_display['PE Ratio'] = ev_display['PE Ratio'].apply(
                        lambda x: f"{x:.2f}x" if pd.notna(x) else 'N/A')
                if 'Market Cap' in ev_display.columns:
                    ev_display['Market Cap'] = ev_display['Market Cap'].apply(
                        lambda x: f"₹{x/10000000:,.0f}Cr" if pd.notna(x) else 'N/A')
                for col in ['Days To', 'Days Since']:
                    if col in ev_display.columns:
                        ev_display[col] = ev_display[col].apply(
                            lambda x: f"{int(x)}d" if pd.notna(x) else 'N/A')
                
                ev_columns = ['Ticker', 'Name', 'LTP', 'From High %', '52W High',
                              'Fair Value', 'Upside %', 'Value Tag', 'FV Source',
                              'Earnings', 'Date Source', 'Last Earnings', 'Days Since',
                              'Last Surprise', 'Next Earnings', 'Days To',
                              'Volume', 'Avg Volume', 'Rel Vol', 'Chg %',
                              'PE Ratio', 'Cap Type', 'As Of', 'Valuation']
                ev_columns = [c for c in ev_columns if c in ev_display.columns]
                
                st.dataframe(
                    ev_display[ev_columns],
                    use_container_width=True,
                    hide_index=True,
                    height=min(600, len(ev_display) * 35 + 100),
                    column_config=valuation_column_config()
                )
                
                render_valuation_jump(ev_df, "earnings_value")
                
                render_manual_fair_value('ev_results', key_prefix="ev_mfv")
                
                with st.expander("📅 Earnings detail"):
                    st.caption("A positive last surprise is what post-earnings drift follows. "
                               "An upcoming date inside your intended holding period is gap risk.")
                    e_cols = ['Ticker', 'Date Source', 'Estimated', 'Last Earnings',
                              'Days Since', 'Last Surprise', 'Next Earnings', 'Days To',
                              'Upside %', 'From High %']
                    e_cols = [c for c in e_cols if c in ev_df.columns]
                    st.dataframe(ev_df[e_cols], use_container_width=True, hide_index=True)
                
                ev_csv = ev_df.to_csv(index=False)
                ev_ts = datetime.now().strftime('%Y%m%d_%H%M%S')
                st.download_button(
                    f"📥 Download Results ({len(ev_df)} stocks)",
                    data=ev_csv,
                    file_name=f"NYZTrade_EarningsValue_{ev_ts}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
    

    elif mode == "📰 News Sentiment Screener":

        st.markdown("### 📰 News Sentiment Industry Screener")
        st.caption("Finds which industries the news flow is turning positive on, "
                   "then confirms it against price momentum to surface swing-trade candidates.")

        panel = st.container(border=True)
        ns_a, ns_b = panel.columns(2)


        all_inds = sorted(get_all_categories())

        scope = ns_a.radio(
            "🌐 Scope",
            ["Quick Scan (popular industries)", "Choose Industries", "All Industries (slow)"]
        )

        POPULAR = [
            "Banks - Regional", "Money Center Banks", "Credit Services",
            "Information Technology Services", "Software - Application",
            "Drug Manufacturers - Major", "Auto Manufacturers - Major",
            "Steel & Iron", "Cement", "Chemicals - Major Diversified",
            "Electric Utilities", "Oil & Gas Refining & Marketing",
            "Aerospace/Defense - Major Diversified", "Textile - Apparel Clothing",
            "Packaged Foods", "Real Estate Development",
        ]

        if scope == "Quick Scan (popular industries)":
            chosen = [i for i in POPULAR if i in all_inds]
            if not chosen:
                chosen = all_inds[:15]
            ns_a.caption(f"Scanning {len(chosen)} industries")
        elif scope == "Choose Industries":
            chosen = ns_a.multiselect(
                "Select Industries",
                all_inds,
                default=all_inds[:8],
                help="Each industry costs a few seconds — 5 to 20 is a comfortable range"
            )
        else:
            chosen = all_inds
            ns_a.warning(
                f"⚠️ {len(all_inds)} industries selected. This makes a lot of news "
                f"requests and can take several minutes — and may hit Yahoo rate limits."
            )

        stocks_per_industry = ns_a.slider(
            "Stocks sampled per industry", 2, 15, 5,
            help="More stocks = more reliable industry read, but a slower scan"
        )
        lookback_days = ns_b.slider("News lookback (days)", 1, 21, 7)
        max_articles = ns_b.slider("Max articles per stock", 3, 20, 8)
        half_life = ns_b.slider(
            "Recency half-life (hours)", 6, 168, 48, step=6,
            help="How fast old news loses weight. At 48h, a 2-day-old headline "
                 "counts half as much as one published now."
        )


        min_articles = ns_b.slider(
            "Min articles to rank an industry", 0, 20, 3,
            help="Industries with less coverage than this are shown but flagged as thin"
        )
        max_workers = ns_b.slider(
            "Parallel requests", 1, 12, 6,
            help="Lower this if you start seeing empty news results (rate limiting)"
        )

        est = len(chosen) * stocks_per_industry
        st.info(f"📊 Scan plan: **{len(chosen)} industries** × {stocks_per_industry} stocks "
                f"= **~{est} news lookups**. Roughly {max(1, est // 15)}–{max(1, est // 6)} "
                f"seconds. Results cache for 30 minutes.")

        with st.expander("🧠 How the sentiment engine works"):
            st.markdown("""
**Financial lexicon, not generic sentiment.** General-purpose models misread market
language badly — *"cuts guidance"* is severely negative but contains no ordinarily
negative word, and *"aggressive expansion"* is positive despite *aggressive* scoring
negative in social-media lexicons. The engine uses a domain lexicon of ~500 finance
terms plus ~250 multi-word phrases scored for market impact.

**Phrases beat single words.** *"beats estimates"*, *"profit warning"*, *"USFDA warning"*,
*"promoter pledge"* are matched as units and consume their tokens, so they can't be
double-counted by the word-level pass.

**Negation and intensity are handled.** *"fails to beat estimates"* flips polarity;
*"declines sharply"* scores harder than *"declines slightly"*.

**Recency decay.** Each article is weighted by an exponential half-life, so stale news
fades. An industry whose only coverage is 5 days old gets pulled toward neutral rather
than ranked on it.

**Noise filtering.** Round-ups like *"Stocks to watch"* and *"Top gainers and losers"*
are dropped — they mention many companies and carry no company-specific signal.

---

**Swing Score (0–100)** deliberately does *not* rank on sentiment alone, because
sentiment alone is a weak and noisy predictor. Roughly half the weight is news and
half is price confirmation:

| Component | Weight | Rationale |
|---|---|---|
| News sentiment | 35 | Recency-weighted, article-count-weighted |
| Breadth | 15 | Share of sampled stocks with positive news — one stock's story isn't a sector trend |
| Price momentum | 30 | 5-day and 20-day returns; sentiment with no price response is just talk |
| Trend participation | 10 | Share of stocks above their 20-day SMA |
| Volume confirmation | 10 | Recent volume vs 20-day average |

Thin coverage (under 3 articles) and stale news both scale the score down.
            """)

        if panel.button("📰 Run Sentiment Scan", type="primary"):
            if not chosen:
                st.warning("❌ Select at least one industry.")
            else:
                with st.spinner(f"📰 Analysing news across {len(chosen)} industries..."):
                    ind_df, stock_df = run_sentiment_industry_screener(
                        selected_industries=chosen,
                        stocks_per_industry=stocks_per_industry,
                        lookback_days=lookback_days,
                        max_articles=max_articles,
                        half_life_hours=float(half_life),
                        max_workers=max_workers
                    )
                st.session_state['sent_ind_df'] = ind_df
                st.session_state['sent_stock_df'] = stock_df
                st.session_state['sent_min_articles'] = min_articles

        ind_df = st.session_state.get('sent_ind_df')
        stock_df = st.session_state.get('sent_stock_df')

        if ind_df is not None:
            if ind_df.empty:
                st.warning("❌ No results. The news source may be unreachable, or the "
                           "selected industries have no covered stocks.")
            else:
                min_art = st.session_state.get('sent_min_articles', 3)
                total_art = int(ind_df['Articles'].sum())

                if total_art == 0:
                    st.error(
                        "⚠️ **No news articles were retrieved at all.** The scan ran, but "
                        "every news request came back empty. This usually means Yahoo "
                        "Finance is rate-limiting or its news endpoint has changed. "
                        "The momentum columns below are still valid; the sentiment "
                        "columns are not. Try again in a few minutes, or lower "
                        "'Parallel requests'."
                    )

                hot = ind_df[ind_df['Swing Score'] >= 62]
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Industries Scanned", len(ind_df))
                m2.metric("Articles Analysed", total_art)
                m3.metric("Trending Up", len(hot))
                m4.metric("Avg Sentiment", f"{ind_df['Sentiment'].mean():+.3f}")

                st.markdown("#### 🏆 Industry Rankings")

                disp = ind_df.copy()
                thin = disp['Articles'] < min_art
                disp['Industry'] = disp.apply(
                    lambda r: f"{r['Industry']} ⚠️" if r['Articles'] < min_art else r['Industry'],
                    axis=1
                )
                disp['Swing Score'] = disp['Swing Score'].apply(lambda x: f"{x:.1f}")
                disp['Sentiment'] = disp['Sentiment'].apply(lambda x: f"{x:+.3f}")
                for c in ['Breadth %', 'Above SMA20 %']:
                    disp[c] = disp[c].apply(lambda x: f"{x:.0f}%")
                for c in ['Avg 5D %', 'Avg 20D %']:
                    disp[c] = disp[c].apply(lambda x: f"{x:+.2f}%")
                disp['Vol Ratio'] = disp['Vol Ratio'].apply(lambda x: f"{x:.2f}x")
                disp['Freshness'] = disp['Freshness'].apply(
                    lambda x: f"{x*100:.0f}%" if pd.notna(x) else 'N/A')

                cols = ['Industry', 'Swing Score', 'Trend', 'Sentiment', 'Mood',
                        'Breadth %', 'Articles', 'Freshness', 'Avg 5D %', 'Avg 20D %',
                        'Above SMA20 %', 'Vol Ratio', 'Stocks']
                cols = [c for c in cols if c in disp.columns]

                st.dataframe(disp[cols], use_container_width=True, hide_index=True,
                             height=min(560, len(disp) * 35 + 100))

                if thin.any():
                    st.caption(f"⚠️ marks industries with fewer than {min_art} articles — "
                               "treat their sentiment as unreliable.")

                # ---- Drill-down ------------------------------------------------
                st.markdown("---")
                st.markdown("#### 🔎 Drill Into an Industry")

                pick = st.selectbox(
                    "Industry",
                    ind_df['Industry'].tolist(),
                    key="sent_drill_pick"
                )

                if stock_df is not None and not stock_df.empty:
                    sub = stock_df[stock_df['Industry'] == pick].copy()

                    if sub.empty:
                        st.info("No stocks recorded for this industry.")
                    else:
                        sd = sub.copy()
                        sd['Sentiment'] = sd['Sentiment'].apply(
                            lambda x: f"{x:+.3f}" if pd.notna(x) else 'No News')
                        sd['Price'] = sd['Price'].apply(
                            lambda x: f"₹{x:,.2f}" if pd.notna(x) else 'N/A')
                        for c in ['Ret 5D %', 'Ret 20D %']:
                            sd[c] = sd[c].apply(
                                lambda x: f"{x:+.2f}%" if pd.notna(x) else 'N/A')
                        sd['Vol Ratio'] = sd['Vol Ratio'].apply(
                            lambda x: f"{x:.2f}x" if pd.notna(x) else 'N/A')
                        sd['Newest (h)'] = sd['Newest (h)'].apply(
                            lambda x: f"{x:.0f}h ago" if pd.notna(x) else 'N/A')

                        scols = ['Ticker', 'Name', 'Sentiment', 'Mood', 'Articles',
                                 'Positive', 'Negative', 'Newest (h)', 'Price',
                                 'Ret 5D %', 'Ret 20D %', 'Vol Ratio', 'Valuation']
                        scols = [c for c in scols if c in sd.columns]

                        st.dataframe(sd[scols], use_container_width=True, hide_index=True,
                                     column_config=valuation_column_config())

                        render_valuation_jump(sub, "sentiment_screener")

                        # ---- Headlines --------------------------------------
                        st.markdown("##### 📄 Headlines Driving This Score")
                        shown = 0
                        for _, r in sub.iterrows():
                            arts = r.get('_articles') or []
                            if not arts:
                                continue
                            shown += 1
                            with st.expander(
                                f"{r['Ticker']} — {r['Name']}  "
                                f"({r['Articles']} articles, {r['Mood']})"
                            ):
                                for a in arts:
                                    s = a['score']
                                    icon = "🟢" if s > 0.12 else ("🔴" if s < -0.12 else "⚪")
                                    age = (f"{a['age_hours']:.0f}h ago"
                                           if a.get('age_hours') is not None else "undated")
                                    title = a['title']
                                    if a.get('link'):
                                        st.markdown(f"{icon} **[{title}]({a['link']})**")
                                    else:
                                        st.markdown(f"{icon} **{title}**")
                                    meta = f"`{s:+.3f}` · {age}"
                                    if a.get('publisher'):
                                        meta += f" · {a['publisher']}"
                                    if a.get('drivers'):
                                        meta += f" · triggers: _{a['drivers']}_"
                                    st.caption(meta)
                        if shown == 0:
                            st.info("No headlines were retrieved for the stocks in this industry.")

                # ---- Downloads --------------------------------------------------
                st.markdown("---")
                ts = datetime.now().strftime('%Y%m%d_%H%M%S')
                d1, d2 = st.columns(2)
                with d1:
                    st.download_button(
                        f"📥 Industry Rankings ({len(ind_df)})",
                        data=ind_df.to_csv(index=False),
                        file_name=f"NYZTrade_Sentiment_Industries_{ts}.csv",
                        mime="text/csv", use_container_width=True
                    )
                with d2:
                    if stock_df is not None and not stock_df.empty:
                        st.download_button(
                            f"📥 Stock Detail ({len(stock_df)})",
                            data=stock_df.drop(columns=['_articles'], errors='ignore').to_csv(index=False),
                            file_name=f"NYZTrade_Sentiment_Stocks_{ts}.csv",
                            mime="text/csv", use_container_width=True
                        )



    elif mode == "🔍 LQ Lens Screener":

        st.markdown("### 🔍 Liquidity Lens Screener")
        st.caption("Smart-money structure across the universe: swing liquidity zones, "
                   "order blocks, fair value gaps and BSP pressure — on your chosen timeframe.")

        panel = st.container(border=True)
        lq_a, lq_b = panel.columns(2)
        adv = st.expander("Advanced scan settings")
        adv_a, adv_b, adv_c = adv.columns(3)


        lq_tf = lq_a.selectbox("⏱️ Chart Timeframe", list(LQ_TIMEFRAMES.keys()), index=4)
        lq_bsp_tf_label = lq_a.selectbox(
            "📊 BSP Timeframe", list(BSP_TIMEFRAMES.keys()), index=0,
            help="Source the BSP from a higher timeframe, like the request.security() "
                 "call in the Pine script. 'Same as chart' uses the chart timeframe."
        )
        lq_direction = lq_a.radio(
            "📐 Direction",
            ["Both", "Long only", "Short only", "Signals only"],
            help="'Signals only' keeps stocks firing a full BUY or SELL "
                 "(BSP level AND the EMA stack). 'Both' shows everything ranked."
        )

        # ---- Universe ----
        lq_uni_mode = lq_b.selectbox(
            "🌐 Universe", ["Yahoo Industry", "Preset Watchlist", "By Industry", "Custom Tickers"],
            key="lq_uni_mode"
        )
        lq_universe, lq_uni_label = {}, ""

        if lq_uni_mode == "Yahoo Industry":
            _sec_name = lq_b.selectbox("Sector", list(YF_INDUSTRIES), key="lq_yf_sector")
            _ind = lq_b.selectbox("Industry", YF_INDUSTRIES[_sec_name], key="lq_yf_industry")
            _cap = lq_b.slider("Max stocks to scan", 20, 250, 120, step=10, key="lq_yf_cap")
            try:
                _quotes = _yf_peer_quotes(_ind)
            except Exception as e:
                _quotes = []
                st.error(f"Could not load the {_ind} stock list: {str(e)[:100]}")
            lq_universe = {q['symbol']: q.get('longName') or q.get('shortName') or q['symbol']
                           for q in _quotes[:_cap] if q.get('symbol')}
            lq_uni_label = _ind
            lq_b.caption(f"{len(lq_universe)} NSE stocks, largest first")

        elif lq_uni_mode == "Preset Watchlist":
            _p = lq_b.selectbox("Watchlist", list(BREAKOUT_PRESET_UNIVERSES.keys()),
                                      key="lq_preset")
            lq_universe = {t: t.replace('.NS', '').replace('.BO', '')
                           for t in BREAKOUT_PRESET_UNIVERSES[_p]}
            lq_uni_label = _p
        elif lq_uni_mode == "By Industry":
            _inds = sorted(get_all_categories())
            _opts = [f"{i} ({len(get_stocks_by_category(i))} stocks)" for i in _inds]
            _sel = lq_b.selectbox("Industry", _opts, key="lq_industry")
            _ind = _sel.split(" (")[0]
            lq_universe = dict(get_stocks_by_category(_ind))
            lq_uni_label = _ind
            _cap = lq_b.slider("Max stocks to scan", 20, 400, 120, step=20, key="lq_cap")
            if len(lq_universe) > _cap:
                lq_universe = dict(list(lq_universe.items())[:_cap])
        else:
            _txt = lq_b.text_area("Tickers (comma or newline separated)",
                                        placeholder="RELIANCE.NS, TCS.NS", height=110,
                                        key="lq_custom")
            _raw = [x.strip().upper() for x in _txt.replace("\n", ",").split(",") if x.strip()]
            _raw = [x if x.endswith(('.NS', '.BO')) else f"{x}.NS" for x in _raw]
            lq_universe = {t: t.replace('.NS', '').replace('.BO', '') for t in _raw}
            lq_uni_label = "Custom List"

        # ---- Structure ----

        adv_a.markdown("**🏗️ Swing Structure**")
        lq_pivot = adv_a.slider("Pivot Lookback", 2, 30, 5,
                                     help="Bars either side of a swing point (Pine: `length`)")
        lq_area = adv_a.radio("Swing Area", ["Wick Extremity", "Full Range"],
                                   help="Wick Extremity = wick to body. Full Range = the whole candle.")
        lq_filter_by = adv_a.radio("Filter Areas By", ["Count", "Volume"], horizontal=True)
        lq_filter_val = adv_a.number_input(
            "Filter Value", min_value=0.0, value=0.0, step=1.0,
            help="Zones must exceed this touch count (or weighted volume) to count as live. "
                 "0 keeps every zone."
        )

        # ---- Volume ----

        adv_a.markdown("**📊 Volumetric**")
        lq_vol_period = adv_a.slider("Volume SMA Period", 5, 50, 14)
        lq_vol_thresh = adv_a.slider("Significant Volume Multiplier", 1.0, 4.0, 1.5, 0.1)
        lq_ob_ratio = adv_a.slider(
            "Order Block Threshold (%)", 0, 50, 25,
            help="Percentage lift of weighted over raw zone volume needed for a "
                 "'Strong Order Block'. The ceiling is 50% (every touching bar on "
                 "significant volume). The Pine script's `> vol*1.5` test is "
                 "unreachable — see the notes below."
        )
        lq_weight_mode = adv_a.radio(
            "Volume Weighting", ["Per-bar", "Pine-faithful"],
            help="Per-bar weights each touching bar by its own volume significance. "
                 "Pine-faithful reproduces the script's unlagged flag so numbers can "
                 "be reconciled against TradingView."
        )

        # ---- BSP ----

        adv_b.markdown("**⚡ BSP (Buy/Sell Pressure)**")
        lq_bsp_len = adv_b.slider("BSP Length", 3, 100, 21)
        lq_bsp_buy = adv_b.slider("BSP Buy Level", 0.0, 0.9, 0.08, 0.01)
        lq_bsp_sell = adv_b.slider("BSP Sell Level", -0.9, 0.0, -0.08, 0.01)

        # ---- FVG + filters ----

        adv_c.markdown("**📐 Gaps & Filters**")
        lq_fvg_look = adv_c.slider("FVG Lookback (bars)", 10, 200, 60)
        lq_fvg_min = adv_c.slider("Min FVG Size (%)", 0.0, 5.0, 0.0, 0.1)
        lq_recent = adv_c.slider("Sweep Recency (bars)", 1, 50, 10,
                                      help="How recently a zone must have been swept to flag it")
        lq_min_score = adv_c.slider("Min LQ Score", 0, 100, 0, 5)
        lq_min_price = adv_c.number_input("Min Price (₹)", min_value=1.0, value=20.0, step=5.0,
                                               key="lq_minprice")
        lq_min_vol = adv_c.number_input("Min Avg Bar Volume", min_value=0, value=25000,
                                             step=5000, key="lq_minvol")
        lq_max_res = adv_c.slider("Max Results", 10, 150, 60, key="lq_maxres")

        with st.expander("📚 What this screener measures"):
            st.markdown("""
This is a universe-wide port of the **Nyztrade SMC Liquidity Lens** strategy.

**BSP (Buy/Sell Pressure)** is Chaikin Money Flow:

`ad = ((2·close − low − high) / (high − low)) · volume`, then `BSP = Σad(N) / Σvolume(N)`

The bracketed term is the Close Location Value: **+1** when a bar closes on its high,
**−1** on its low. Volume-weighting and normalising gives a bounded **−1 … +1** reading.
It can be sourced from a higher timeframe independently of the chart, exactly like the
script's `request.security()` call — so you can scan 1-hour structure with daily pressure.

**BUY** fires on `BSP > Buy Level` **and** `close > EMA20 > EMA50`.
**SELL** is the mirror. This is unchanged from the Pine logic. Rows showing
*BSP Buy (no EMA)* passed the pressure test but failed trend alignment — early warnings,
not signals.

**Liquidity zones** are built from every swing pivot. Each zone accumulates the bars that
traded back into it and their volume, split into raw and significance-weighted. A zone is
**live** until price closes beyond it; that close is a **sweep** (stop-run).

**Fair Value Liquidity vs Fair Value Gaps — these are different things.** The Pine script
labels a zone *"FAIR VALUE Liquidity"* whenever weighted volume exceeds raw volume, which
is a *volume quality* measure, not a price imbalance. Real FVGs are 3-candle imbalances
(`low[i] > high[i−2]`) where price moved so fast a range never traded. Both are reported:
the zone labels use the script's definition, and the **Bull/Bear FVG** and **In FVG**
columns use the true one.

---

**Two bugs found in the original script, both fixed here:**

1. **"Strong Order Block" can never fire.** The test is `weightedVol > vol × 1.5`, but
   weights are only ever 1.0 or 1.5, so the ratio is a weighted mean capped at exactly
   1.5 and the strict `>` is unreachable except through floating-point rounding. It is
   now a tunable **Order Block Threshold** (0–50%).

2. **Volume weighting uses the wrong bar.** The script pairs `high[length]`/`low[length]`
   with an *unlagged* `isSignificantVolume`, so a historical bar's volume is weighted by
   whether the *current* bar is significant. **Per-bar** mode fixes this; **Pine-faithful**
   reproduces it for reconciliation.

---

**LQ Score (0–100)** ranks confluence in the direction the BSP leans: pressure magnitude (30),
EMA alignment (25), room to the targeted liquidity (20), a sweep in the right direction (12),
price inside an unfilled gap (6), volume participation (7).
            """)

        if panel.button("🔍 Run LQ Scan", type="primary"):
            if not lq_universe:
                st.warning("❌ No tickers in the selected universe.")
            else:
                lq_params = dict(
                    pivot_length=lq_pivot, area=lq_area,
                    vol_period=lq_vol_period, vol_threshold=lq_vol_thresh,
                    weight_mode=lq_weight_mode, ob_ratio_pct=float(lq_ob_ratio),
                    filter_by=lq_filter_by, filter_value=float(lq_filter_val),
                    bsp_length=lq_bsp_len, bsp_rule=BSP_TIMEFRAMES[lq_bsp_tf_label],
                    bsp_buy=lq_bsp_buy, bsp_sell=lq_bsp_sell,
                    recent_bars=lq_recent, fvg_lookback=lq_fvg_look,
                    fvg_min_pct=lq_fvg_min,
                    min_price=lq_min_price, min_avg_volume=lq_min_vol,
                )
                st.markdown(f'''
                <div class="highlight-box">
                    <h3>🔍 LQ Lens — {lq_tf} structure, {lq_bsp_tf_label} BSP</h3>
                    <p><strong>Universe:</strong> {lq_uni_label} ({len(lq_universe):,} stocks)</p>
                    <p><strong>Pivot:</strong> {lq_pivot} &nbsp;•&nbsp;
                       <strong>BSP:</strong> {lq_bsp_len} @ {lq_bsp_buy:+.2f}/{lq_bsp_sell:+.2f}
                       &nbsp;•&nbsp; <strong>Direction:</strong> {lq_direction}</p>
                </div>
                ''', unsafe_allow_html=True)

                with st.spinner(f"🔍 Scanning {len(lq_universe):,} stocks on {lq_tf}..."):
                    lq_df = run_lq_screener(
                        universe=lq_universe, timeframe_label=lq_tf,
                        params=lq_params, direction=lq_direction,
                        min_score=lq_min_score, max_results=lq_max_res
                    )
                st.session_state['lq_results'] = lq_df
                st.session_state['lq_meta'] = {
                    'tf': lq_tf, 'bsp_tf': lq_bsp_tf_label,
                    'uni': lq_uni_label, 'direction': lq_direction
                }

        lq_df = st.session_state.get('lq_results')
        lq_meta = st.session_state.get('lq_meta', {})

        if lq_df is not None:
            if lq_df.empty:
                st.warning("❌ No stocks matched. Try 'Both' for direction, lower the "
                           "Min LQ Score, or widen the BSP levels toward zero.")
            else:
                buys = int(lq_df['Signal'].str.contains('BUY').sum())
                sells = int(lq_df['Signal'].str.contains('SELL').sum())
                st.markdown(f'''
                <div class="success-message">
                    ✅ <strong>{len(lq_df)}</strong> stocks on the
                    <strong>{lq_meta.get('tf')}</strong> chart
                    ({lq_meta.get('bsp_tf')} BSP) — {buys} BUY, {sells} SELL<br>
                    🌐 {lq_meta.get('uni')}
                </div>
                ''', unsafe_allow_html=True)

                c1, c2, c3, c4, c5 = st.columns(5)
                c1.metric("Matches", len(lq_df))
                c2.metric("BUY", buys)
                c3.metric("SELL", sells)
                c4.metric("Avg LQ Score", f"{lq_df['LQ Score'].mean():.0f}")
                c5.metric("Recent Sweeps", int((lq_df['Sweep'] != '—').sum()))

                d = lq_df.copy()
                for col in ['LTP', 'Resistance', 'Support', 'EMA20', 'EMA50']:
                    if col in d.columns:
                        d[col] = d[col].apply(lambda x: f"₹{x:,.2f}" if pd.notna(x) else 'N/A')
                for col in ['Dist to Res %', 'Dist to Sup %']:
                    if col in d.columns:
                        d[col] = d[col].apply(lambda x: f"{x:+.2f}%" if pd.notna(x) else 'N/A')
                d['BSP'] = d['BSP'].apply(lambda x: f"{x:+.4f}")
                d['BSP Δ'] = d['BSP Δ'].apply(lambda x: f"{x:+.4f}")
                d['LQ Score'] = d['LQ Score'].apply(lambda x: f"{x:.1f}")
                d['Rel Vol'] = d['Rel Vol'].apply(lambda x: f"{x:.2f}x" if pd.notna(x) else 'N/A')
                for col in ['Volume', 'Avg Volume']:
                    if col in d.columns:
                        d[col] = d[col].apply(format_volume)
                d['Sweep Age'] = d['Sweep Age'].apply(
                    lambda x: f"{int(x)} bars" if pd.notna(x) else '—')

                cols = ['Ticker', 'Name', 'Timeframe', 'LTP', 'LQ Score', 'Signal', 'BSP', 'BSP Δ',
                        'EMA Stack', 'Resistance', 'Dist to Res %', 'Res Type', 'Res Touches',
                        'Support', 'Dist to Sup %', 'Sup Type', 'Sup Touches',
                        'Sweep', 'Sweep Age', 'Live Zones', 'Strong OB',
                        'Bull FVG', 'Bear FVG', 'In FVG', 'Volume', 'Rel Vol',
                        'Last Bar', 'Valuation']
                cols = [c for c in cols if c in d.columns]

                st.dataframe(d[cols], use_container_width=True, hide_index=True,
                             height=min(620, len(d) * 35 + 100),
                             column_config=valuation_column_config())

                render_valuation_jump(lq_df, "lq_screener")

                # ---- Drill-down ----
                st.markdown("---")
                st.markdown("#### 🔬 Zone Detail")
                pick = st.selectbox(
                    "Stock",
                    [f"{r['Ticker']} — {r['Name']}" for _, r in lq_df.iterrows()],
                    key="lq_zone_pick"
                )
                tk = pick.split(" — ")[0]
                row = lq_df[lq_df['Ticker'] == tk].iloc[0]

                z1, z2, z3, z4 = st.columns(4)
                z1.metric("LTP", f"₹{row['LTP']:,.2f}")
                z2.metric("BSP", f"{row['BSP']:+.4f}", delta=f"{row['BSP Δ']:+.4f}")
                z3.metric("LQ Score", f"{row['LQ Score']:.1f}")
                z4.metric("Signal", row['Signal'])

                zones = row.get('_zones') or []
                if zones:
                    zrows = []
                    for z in sorted(zones, key=lambda x: -x['level']):
                        gap = (z['level'] - row['LTP']) / row['LTP'] * 100
                        zrows.append({
                            'Side': '🔴 Buy-side (resistance)' if z['kind'] == 'high'
                                    else '🟢 Sell-side (support)',
                            'Level': f"₹{z['level']:,.2f}",
                            'Zone': f"₹{z['btm']:,.2f} – ₹{z['top']:,.2f}",
                            'Distance': f"{gap:+.2f}%",
                            'Touches': z['count'],
                            'Zone Volume': format_volume(z['vol']),
                            'Weighted': format_volume(z['wvol']),
                            'Vol Lift': f"{z['ratio']:+.1f}%",
                            'Classification': z['block'],
                            'Liquidity': z['liquidity'],
                            'Age (bars)': z['bars_since'],
                        })
                    st.markdown("##### 📍 Live (unswept) liquidity zones")
                    st.dataframe(pd.DataFrame(zrows), use_container_width=True, hide_index=True)
                else:
                    st.info("No live zones — every swing has been swept, or the Filter Value "
                            "is set too high.")

                fvgs = row.get('_fvgs') or []
                if fvgs:
                    st.markdown("##### 📐 Unfilled Fair Value Gaps")
                    frows = [{
                        'Direction': '🟢 Bullish' if f['dir'] == 'Bullish' else '🔴 Bearish',
                        'Gap Range': f"₹{f['low']:,.2f} – ₹{f['high']:,.2f}",
                        'Size': f"{f['gap_pct']:.2f}%",
                        'Distance': f"{((f['low'] + f['high']) / 2 - row['LTP']) / row['LTP'] * 100:+.2f}%",
                        'Age (bars)': f['bars_since'],
                    } for f in fvgs]
                    st.dataframe(pd.DataFrame(frows), use_container_width=True, hide_index=True)
                else:
                    st.caption("No unfilled fair value gaps in the lookback window.")

                st.markdown("---")
                _ts = datetime.now().strftime('%Y%m%d_%H%M%S')
                st.download_button(
                    f"📥 Download LQ Results ({len(lq_df)})",
                    data=lq_df.drop(columns=['_zones', '_fvgs', '_last_time'],
                                    errors='ignore').to_csv(index=False),
                    file_name=f"NYZTrade_LQLens_{lq_meta.get('tf','').replace(' ','')}_{_ts}.csv",
                    mime="text/csv", use_container_width=True
                )

    elif mode == "🧮 Manual Valuation":

        st.markdown("### 🧮 Manual Valuation Dashboard")
        st.caption("Enter per-share figures, then value the stock seven ways off the "
                   "pre-fed industry multiples.")

        # ------------------------------------------------------------------
        # Widget defaults are seeded into session_state ONCE, and the widgets
        # below are created with key= only (no value=). This is deliberate:
        # when a widget has a key that already exists in session_state,
        # Streamlit uses the stored value and ignores value=. Seeding first
        # and letting prefill write straight to the widget keys is what makes
        # the prefill buttons actually move the fields.
        # ------------------------------------------------------------------
# >>> NYZ MERGE 10/5: seed the new fields <<<
        _MV_DEFAULTS = {
            'mv_price_in': 0.0, 'mv_shares_in': 0.0, 'mv_eps_in': 0.0,
            'mv_fwd_eps_in': 0.0, 'mv_bvps_in': 0.0, 'mv_dps_in': 0.0,
            'mv_ebitda_in': 0.0, 'mv_ndebt_in': 0.0,
        }
        for _k, _v in _MV_DEFAULTS.items():
            st.session_state.setdefault(_k, _v)

        # ------------------------------------------------------------------
        # STEP 1 — pick the stock
        # ------------------------------------------------------------------
        st.markdown("#### 1️⃣ Select Stock")

        pick_mode = st.radio(
            "How do you want to choose the stock?",
            ["🔍 Search the database", "✏️ Type a ticker", "🖊️ Fully manual (no ticker)"],
            horizontal=True, key="mv_pick_mode"
        )

        mv_ticker = ""
        db_hit = None

        if pick_mode == "🔍 Search the database":
            sc1, sc2 = st.columns([1, 2])
            with sc1:
                q = st.text_input("Search name or ticker", placeholder="e.g. reliance, tcs, bank",
                                  key="mv_db_query").strip()
            with sc2:
                if q and len(q) >= 2:
                    matches = search_stocks_by_name(q, max_results=200)
                    if matches:
                        labels = [f"{m['ticker']} — {m['name']}  ·  {m['industry']}"
                                  for m in matches]
                        chosen_lbl = st.selectbox(f"{len(matches)} match(es) in the database",
                                                  labels, key="mv_db_pick")
                        idx = labels.index(chosen_lbl)
                        db_hit = matches[idx]
                        mv_ticker = db_hit['ticker']
                    else:
                        st.info(f"No stock in the database matches “{q}”. "
                                "Use *Type a ticker* if it isn't listed.")
                else:
                    st.caption("Type at least 2 characters to search "
                               f"the {TOTAL_STOCKS:,}-stock database.")

        elif pick_mode == "✏️ Type a ticker":
            mv_ticker = st.text_input("Ticker", placeholder="e.g. RELIANCE.NS",
                                      key="mv_ticker_typed").strip().upper()
            if mv_ticker:
                db_hit = get_stock_info(mv_ticker)
                if db_hit:
                    st.success(f"✅ Found in database: **{db_hit['name']}** "
                               f"· {db_hit['category']}")
                else:
                    st.info("Not in the database — you can still value it, but the "
                            "industry has to be picked manually below.")

        # ---- Industry + cap -------------------------------------------------
        # Yahoo's own sector and industry names, so a ticker's industry is
        # selected exactly and its peers can be pulled live.
        _yf_name = None
        if mv_ticker:
            _info, _err = fetch_stock_data(mv_ticker)
            _yf_name = (_info or {}).get('industry')
        _auto_sec, _auto_ind = match_yf_industry(_yf_name)

        if _auto_ind and st.session_state.get('mv_last_match') != (mv_ticker, _auto_ind):
            st.session_state['mv_last_match'] = (mv_ticker, _auto_ind)
            st.session_state['mv_sector'] = _auto_sec
            st.session_state['mv_industry'] = _auto_ind

        st.session_state.setdefault('mv_sector', 'Technology')
        st.session_state.setdefault('mv_industry', 'Information Technology Services')

        ic1, ic2, ic3 = st.columns([2, 2, 1])
        with ic1:
            mv_sector = st.selectbox("Sector", list(YF_INDUSTRIES), key="mv_sector")
        with ic2:
            _inds = YF_INDUSTRIES[mv_sector]
            if st.session_state.get('mv_industry') not in _inds:
                st.session_state['mv_industry'] = _inds[0]
            mv_industry = st.selectbox("Industry (Yahoo Finance)", _inds,
                                       key="mv_industry")
        with ic3:
            mv_cap = st.selectbox("Cap", ["Large", "Mid", "Small"], key="mv_cap")

        if mv_ticker and not _auto_ind:
            st.warning(f"Yahoo returned no industry for {mv_ticker}. "
                       "Please select it above.")

        # ---- Prefill ---------------------------------------------------------
        if pick_mode != "🖊️ Fully manual (no ticker)":
            p1, p2 = st.columns([1, 3])
            with p1:
                do_prefill = st.button("⬇️ Prefill financials",
                                       use_container_width=True,
                                       disabled=not mv_ticker)
            with p2:
                if mv_ticker:
                    st.caption(f"Pulls live figures for **{mv_ticker}** as a starting "
                               "point. Every field stays editable afterwards.")
                else:
                    st.caption("Pick a stock above to enable prefill.")

            if do_prefill and mv_ticker:
                with st.spinner(f"Fetching {mv_ticker}..."):
                    try:
                        f = get_stock_fundamentals(mv_ticker)
                    except Exception:
                        f = None
                if not f:
                    st.warning(f"Could not fetch {mv_ticker}. Enter the figures manually.")
                else:
                    # Write to the WIDGET keys so the inputs visibly update
                    st.session_state['mv_price_in'] = float(f.get('price') or 0.0)
                    st.session_state['mv_eps_in'] = float(f.get('trailing_eps') or 0.0)
                    st.session_state['mv_bvps_in'] = float(f.get('book_value') or 0.0)

                    try:
                        if f.get('market_cap') and f.get('price'):
                            st.session_state['mv_shares_in'] = round(
                                (f['market_cap'] / f['price']) / 1e7, 2)
                    except Exception:
                        pass

                    # Forward EPS implied by the forward P/E, when both are sane
                    try:
                        fpe, price = f.get('forward_pe'), f.get('price')
                        if fpe and price and 0 < fpe < 200:
                            st.session_state['mv_fwd_eps_in'] = round(price / fpe, 2)
                    except Exception:
                        pass

                    # Dividend per share from the yield
                    try:
                        dy, price = f.get('dividend_yield'), f.get('price')
                        if dy and price:
                            # yfinance has shipped this as both a fraction and a
                            # percentage; normalise so 2% never becomes 200%.
                            dyf = dy if dy < 1 else dy / 100.0
                            st.session_state['mv_dps_in'] = round(price * dyf, 2)
                    except Exception:
                        pass

# >>> NYZ MERGE 9/5: prefill EBITDA and net debt <<<
                    # EBITDA arrives in rupees; this app works in Crore.
                    try:
                        if f.get('ebitda'):
                            st.session_state['mv_ebitda_in'] = round(
                                float(f['ebitda']) / 1e7, 1)
                    except Exception:
                        pass

                    # Net debt is not reported directly, but enterprise value
                    # is market cap plus net debt, so the difference gives it.
                    try:
                        ev, mcap = f.get('enterprise_value'), f.get('market_cap')
                        if ev and mcap:
                            st.session_state['mv_ndebt_in'] = round(
                                (float(ev) - float(mcap)) / 1e7, 1)
                    except Exception:
                        pass

                    st.session_state['mv_prefill_note'] = (
                        f"Prefilled from {f.get('name', mv_ticker)}")
                    st.session_state.pop('mv_result', None)
                    st.rerun()

        if st.session_state.get('mv_prefill_note'):
            st.success(f"✅ {st.session_state.pop('mv_prefill_note')} — adjust anything below.")

        # A system result belongs to one ticker; drop it when the selection moves.
        _sysr = st.session_state.get('mv_system')
        if _sysr and _sysr.get('ticker') and _sysr.get('ticker') != mv_ticker:
            st.session_state.pop('mv_system', None)

        # ---- Benchmarks ------------------------------------------------------
        # P/E and P/B come from the live peers. The curated table fills what
        # Yahoo cannot supply (EV/EBITDA, or too few peers).
        ind_key = mv_industry
        _row, _ = resolve(mv_industry)
        bench = benchmark(_row, mv_cap)

        with st.spinner(f"Loading {mv_industry} peers..."):
            _peer = yf_industry_multiples(mv_industry)

        _src = {}
        for _f, _n in (('pe', 'pe_n'), ('pb', 'pb_n')):
            if _peer[_f] is not None:
                bench[_f] = _peer[_f]
                _src[_f] = f"{_peer[_n]} NSE peers"
            else:
                _src[_f] = f"table: {_row}"

        st.info(f"📚 **{mv_industry}** · {mv_sector}  \n"
                f"P/E **{bench['pe']:.1f}** ({_src['pe']}) · "
                f"P/B **{bench['pb']:.2f}** ({_src['pb']}) · "
                f"EV/EBITDA **{bench['ev_ebitda']:.1f}** (table: {_row})")
        if _peer['error']:
            st.warning("Live industry data could not be loaded, so table values "
                       f"are shown. Reason: {_peer['error']}")

        # Refill the target multiples whenever the industry or its data changes.
        _sig = (mv_industry, bench['pe'], bench['pb'], bench['ev_ebitda'])
        if st.session_state.get('mv_bench_sig') != _sig:
            st.session_state['mv_bench_sig'] = _sig
            st.session_state['mv_t_pe'] = float(bench['pe'])
            st.session_state['mv_t_ind_pe'] = float(bench['pe'])
            st.session_state['mv_t_fpe'] = float(round(bench['pe'] * 0.95, 1))
            st.session_state['mv_t_pb'] = float(bench['pb'])
            st.session_state['mv_t_ev'] = float(bench['ev_ebitda'])

        # ------------------------------------------------------------------
        # STEP 2 — Price & Earnings inputs
        # ------------------------------------------------------------------
        st.markdown("#### 2️⃣ Price & Earnings")
        st.caption("All per-share figures in **₹**; share count in **Crore shares**.")

        a1, a2, a3 = st.columns(3)
        with a1:
            mv_price = st.number_input("Current Price (₹)", min_value=0.0, step=1.0,
                                       format="%.2f", key="mv_price_in")
            mv_shares = st.number_input("Shares Outstanding (Cr)", min_value=0.0, step=1.0,
                                        format="%.2f", key="mv_shares_in",
                                        help="Optional — used only to show market cap")
        with a2:
            mv_eps = st.number_input("Reported EPS — TTM (₹)", step=0.5, format="%.2f",
                                     key="mv_eps_in",
                                     help="Actual trailing twelve month EPS")
            mv_fwd_eps = st.number_input("Estimated EPS — forward (₹)", step=0.5,
                                         format="%.2f", key="mv_fwd_eps_in",
                                         help="Your own or consensus forward EPS")
# >>> NYZ MERGE 4/5: EBITDA and net debt <<<
        with a3:
            mv_bvps = st.number_input("Book Value / share (₹)", min_value=0.0, step=1.0,
                                      format="%.2f", key="mv_bvps_in")
            mv_dps = st.number_input("Dividend / share (₹)", min_value=0.0, step=0.5,
                                     format="%.2f", key="mv_dps_in")

        # EV/EBITDA is the one method here that works on the whole business
        # rather than per share, so it needs company-level figures. Both are in
        # ₹ Crore, like the share count above.
        b1, b2 = st.columns(2)
        with b1:
            mv_ebitda = st.number_input("EBITDA (₹ Cr)", min_value=0.0, step=10.0,
                                        format="%.1f", key="mv_ebitda_in",
                                        help="Operating profit before depreciation, "
                                             "interest and tax. Needed for EV/EBITDA.")
        with b2:
            mv_ndebt = st.number_input("Net debt (₹ Cr)", step=10.0, format="%.1f",
                                       key="mv_ndebt_in",
                                       help="Debt minus cash. Negative if the company "
                                            "holds more cash than debt. Skipping this "
                                            "is what overvalues leveraged companies.")

        # Derived context
        eps_growth = None
        if mv_eps and mv_fwd_eps and mv_eps > 0:
            eps_growth = (mv_fwd_eps / mv_eps - 1) * 100

        k1, k2, k3 = st.columns(3)
        if mv_price and mv_shares:
            k1.metric("Market Cap", f"₹{mv_price * mv_shares:,.0f} Cr")
        else:
            k1.metric("Market Cap", "—")
        k2.metric("Implied EPS growth",
                  f"{eps_growth:+.1f}%" if eps_growth is not None else "—",
                  help="Reported EPS to forward EPS. Also drives the PEG method.")
        k3.metric("Dividend Yield",
                  f"{mv_dps / mv_price * 100:.2f}%" if (mv_price and mv_dps) else "—")

        # ------------------------------------------------------------------
        # STEP 3 — Target multiples & assumptions
        # ------------------------------------------------------------------
        st.markdown("#### 3️⃣ Target Multiples & Assumptions")
        st.caption("Prefilled from the industry benchmarks above. Override freely.")

        h1, h2, h3, h4 = st.columns(4)
        with h1:
            t_pe = st.number_input("Target P/E", min_value=0.0,
                                   value=float(round(bench.get('pe', 18.0), 1)),
                                   step=0.5, format="%.1f", key="mv_t_pe")
        with h2:
            t_fwd_pe = st.number_input("Forward P/E", min_value=0.0,
                                       value=float(round(bench.get('pe', 18.0) * 0.95, 1)),
                                       step=0.5, format="%.1f", key="mv_t_fpe",
                                       help="Usually a touch below trailing when "
                                            "earnings are growing")
        with h3:
            t_pb = st.number_input("Target P/B", min_value=0.0,
                                   value=float(round(bench.get('pb', 2.5), 2)),
                                   step=0.1, format="%.2f", key="mv_t_pb")
# >>> NYZ MERGE 5/5: targets for the two new methods <<<
        with h4:
            t_peg = st.number_input("Target PEG", min_value=0.0, value=1.0, step=0.1,
                                    format="%.2f", key="mv_t_peg",
                                    help="PEG of 1 means paying a P/E equal to "
                                         "the growth rate")

        g1, g2 = st.columns(2)
        with g1:
            t_ind_pe = st.number_input(
                "Industry P/E", min_value=0.0,
                value=float(round(bench['pe'], 1)), step=0.5, format="%.1f",
                key="mv_t_ind_pe",
                help="What the peer group trades at, as against your own target "
                     "above. Keeping the two apart shows whether your view "
                     "differs from the market's.")
        with g2:
            t_ev = st.number_input(
                "Target EV/EBITDA", min_value=0.0,
                value=float(round(bench['ev_ebitda'], 1)), step=0.5, format="%.1f",
                key="mv_t_ev",
                help="Compares businesses with different debt loads on equal "
                     "terms. Ignores capex, so it flatters companies that must "
                     "keep spending to stand still.")

        j1, j2, j3 = st.columns(3)
        with j1:
            mv_disc = st.number_input("Required Return (%)", min_value=0.1, value=13.0,
                                      step=0.5, format="%.2f", key="mv_disc_in",
                                      help="Used by Earnings Power and the Dividend "
                                           "Discount model. 12–15% is a common range "
                                           "for Indian equities.")
        with j2:
            mv_div_g = st.number_input("Dividend Growth (%)", value=5.0, step=0.5,
                                       format="%.2f", key="mv_div_g_in",
                                       help="Must stay below the required return")
        with j3:
            mos = st.slider("Margin of Safety (%)", 0, 50, 15, 5, key="mv_mos",
                            help="Discount applied to the blended fair value")

        if mv_div_g >= mv_disc:
            st.warning("⚠️ Dividend growth must be below the required return, or the "
                       "Gordon growth formula diverges. The Dividend Discount method "
                       "will be skipped.")

        # ------------------------------------------------------------------
        # STEP 4 — Calculate
        # ------------------------------------------------------------------
        st.markdown("#### 4️⃣ Calculate")

        # Snapshot of everything the valuation depends on, so we can tell the
        # user when the on-screen result no longer matches the inputs.
# >>> NYZ MERGE 8/5: signature covers the new inputs <<<
        # Without the new fields in here, editing EBITDA, net debt or either
        # new target would leave a stale result on screen with no warning.
        current_sig = (mv_price, mv_eps, mv_fwd_eps, mv_bvps, mv_dps,
                       mv_ebitda, mv_ndebt, mv_shares,
                       t_pe, t_ind_pe, t_fwd_pe, t_pb, t_peg, t_ev,
                       mv_disc, mv_div_g, ind_key, mv_cap)

        cb1, cb2, cb3 = st.columns([1, 1, 2])
        with cb1:
            calc_clicked = st.button("🧮 Calculate Fair Value", type="primary",
                                     use_container_width=True)
        with cb2:
            sys_clicked = st.button("🤖 System Valuation", use_container_width=True,
                                    disabled=not mv_ticker,
                                    help=("Runs the app's own model on this ticker — "
                                          "the same engine the screeners use — so you "
                                          "can compare it against your own numbers.")
                                         if mv_ticker else
                                         "Pick a stock from the database to enable this")
        with cb3:
            stored = st.session_state.get('mv_result')
            if stored and stored.get('sig') != current_sig:
                st.warning("⚠️ Inputs have changed since the last calculation — "
                           "press Calculate to refresh.")
            elif not stored:
                st.caption("Fill in a price plus either an EPS or a book value, "
                           "then press Calculate.")

        if sys_clicked and mv_ticker:
            with st.spinner(f"Running the system model on {mv_ticker}..."):
                s_vals, s_fund, s_info, s_err = compute_system_valuation(mv_ticker)
            if s_err or not s_vals:
                st.session_state['mv_system'] = {'error': s_err or "Model returned nothing"}
            else:
                s_fairs = [v for v in [s_vals.get('fair_value_pe'),
                                       s_vals.get('fair_value_ev')] if v]
                s_ups = [v for v in [s_vals.get('upside_pe'),
                                     s_vals.get('upside_ev')] if v is not None]
                st.session_state['mv_system'] = {
                    'error': None,
                    'vals': s_vals,
                    'ticker': mv_ticker,
                    'company': (s_info or {}).get('longName', mv_ticker),
                    'sector': (s_info or {}).get('sector', 'N/A'),
                    'industry': (s_info or {}).get('industry', 'N/A'),
                    'fair_value': float(np.mean(s_fairs)) if s_fairs else None,
                    'upside': float(np.mean(s_ups)) if s_ups else None,
                }
            st.rerun()

        if calc_clicked:
            ddm_ok = mv_div_g < mv_disc
# >>> NYZ MERGE 6/5: nine methods <<<
            methods = {
                "P/E (reported EPS)":     fv_pe(mv_eps, t_pe),
                "Industry P/E":           fv_pe(mv_eps, t_ind_pe),
                "Forward P/E (est. EPS)": fv_forward_pe(mv_fwd_eps, t_fwd_pe),
                "P/B":                    fv_pb(mv_bvps, t_pb),
                "EV / EBITDA":            fv_ev_ebitda(mv_ebitda, t_ev,
                                                       mv_ndebt, mv_shares),
                "PEG-implied P/E":        fv_peg(mv_eps, eps_growth, t_peg),
                "Graham Number":          fv_graham(mv_eps, mv_bvps),
                "Earnings Power":         fv_earnings_power(mv_eps, mv_disc),
                "Dividend Discount":      (fv_ddm(mv_dps, mv_disc, mv_div_g)
                                           if ddm_ok else None),
            }
            st.session_state['mv_result'] = {
                'sig': current_sig,
                'methods': methods,
                'price': mv_price,
                'eps': mv_eps,
                'ticker': mv_ticker or 'MANUAL',
                'name': (db_hit.get('name') if db_hit else '') or '',
                'industry': ind_key or 'Sector default',
                'cap': mv_cap,
                't_pe': t_pe,
                't_peg': t_peg,
                'eps_growth': eps_growth,
            }
            st.rerun()

        # ------------------------------------------------------------------
        # STEP 5 — Results
        # ------------------------------------------------------------------
        res = st.session_state.get('mv_result')

        if res:
            methods = res['methods']
            r_price = res['price']
            r_eps = res['eps']

# >>> NYZ MERGE 7/5: weights across nine <<<
            # Spread across nine rather than seven. Earnings-based methods
            # still carry the most; Graham and the dividend model stay as
            # checks on the others rather than drivers. blend_valuations()
            # renormalises over whichever methods produced a value, so a
            # method that cannot compute drops out instead of dragging the
            # blend toward zero. Every weight is adjustable on screen.
            DEFAULT_W = {
                "P/E (reported EPS)": 20, "Industry P/E": 15,
                "Forward P/E (est. EPS)": 14, "P/B": 13,
                "EV / EBITDA": 12, "PEG-implied P/E": 8,
                "Graham Number": 7, "Earnings Power": 6,
                "Dividend Discount": 5,
            }

            st.markdown("---")
            st.markdown("#### 5️⃣ Valuation Result")

            with st.expander("⚖️ Method weights", expanded=False):
                st.caption("Weights are renormalised across whichever methods produced "
                           "a value, so a method that cannot compute simply drops out — "
                           "it never drags the blend toward zero.")
                weights = {}
                wcols = st.columns(3)
                for n, (name, dflt) in enumerate(DEFAULT_W.items()):
                    with wcols[n % 3]:
                        avail = methods.get(name) is not None
                        weights[name] = st.slider(
                            f"{name}{'' if avail else '  ·  needs inputs'}",
                            0, 40, dflt, 1, key=f"mv_w_{n}")

            blended, eff_w = blend_valuations(methods, weights, mos)
            stats = valuation_stats(methods)

            if blended is None or not stats:
                st.info("No method could be computed. Check that you entered a positive "
                        "EPS with a target P/E, or a book value with a target P/B.")
            else:
                upside = ((blended - r_price) / r_price * 100) if r_price else None
                sysres = st.session_state.get('mv_system')
                sys_ok = bool(sysres and not sysres.get('error')
                              and sysres.get('ticker') == res['ticker'])

                # ---- Company header (same card as Individual Analysis) ----
                _name = res['name'] or res['ticker']
                if sys_ok:
                    render_company_header(sysres['company'], res['ticker'],
                                          sysres['sector'], sysres['industry'])
                elif res['ticker'] != 'MANUAL':
                    render_company_header(_name, res['ticker'],
                                          get_sector_for_industry(res['industry']),
                                          res['industry'])
                else:
                    render_company_header("Manual Valuation", "—",
                                          get_sector_for_industry(res['industry']),
                                          res['industry'])

                # ---- Fair value + recommendation cards --------------------
                hc1, hc2 = st.columns([2, 1])
                with hc1:
                    render_fair_value_card(blended, r_price, upside,
                                           title="🧮 Manual Fair Value")
                with hc2:
                    render_recommendation_card(upside)

                # ---- System vs Manual -------------------------------------
                if sys_ok and sysres.get('fair_value'):
                    st.markdown('<div class="section-header">🤖 System vs 🧮 Manual</div>',
                                unsafe_allow_html=True)
                    s_fv = sysres['fair_value']
                    s_up = sysres['upside']
                    gap = ((blended - s_fv) / s_fv * 100) if s_fv else None

                    cmp_cols = st.columns(2)
                    with cmp_cols[0]:
                        render_fair_value_card(s_fv, r_price, s_up,
                                               title="🤖 System Fair Value")
                    with cmp_cols[1]:
                        render_fair_value_card(blended, r_price, upside,
                                               title="🧮 Your Fair Value")

                    d1, d2, d3 = st.columns(3)
                    d1.metric("System Fair Value", f"₹{s_fv:,.2f}",
                              delta=f"{s_up:+.1f}%" if s_up is not None else None)
                    d2.metric("Manual Fair Value", f"₹{blended:,.2f}",
                              delta=f"{upside:+.1f}%" if upside is not None else None)
                    d3.metric("Manual vs System",
                              f"{gap:+.1f}%" if gap is not None else "—",
                              delta=("you are more bullish" if (gap or 0) > 0
                                     else "you are more conservative"),
                              delta_color="off")

                    if gap is not None and abs(gap) > 30:
                        st.warning(
                            f"⚠️ Your valuation differs from the system model by "
                            f"{abs(gap):.0f}%. Worth checking which assumption drives "
                            f"the gap — usually the target multiple or the EPS."
                        )

                    sv = sysres['vals']
                    render_valuation_box("🤖 System Model Inputs", [
                        ("Current P/E", f"{sv['trailing_pe']:.2f}x"
                         if sv.get('trailing_pe') else "N/A"),
                        ("Industry P/E", f"{sv['industry_pe']:.2f}x"
                         if sv.get('industry_pe') else "N/A"),
                        ("EPS (TTM)", f"₹{sv['trailing_eps']:.2f}"
                         if sv.get('trailing_eps') else "N/A"),
                        ("System FV (P/E)", f"₹{sv['fair_value_pe']:,.2f}"
                         if sv.get('fair_value_pe') else "N/A"),
                        ("System FV (EV/EBITDA)", f"₹{sv['fair_value_ev']:,.2f}"
                         if sv.get('fair_value_ev') else "N/A"),
                    ])
                elif sysres and sysres.get('error'):
                    st.info(f"🤖 System valuation unavailable: {sysres['error']}")

                # ---- Key metrics cards ------------------------------------
                st.markdown('<div class="section-header">📊 Key Metrics</div>',
                            unsafe_allow_html=True)
                _mkt = (r_price * mv_shares) if (r_price and mv_shares) else None
                render_metric_cards([
                    ("💰", f"₹{r_price:,.2f}", "Current Price"),
                    ("📈", f"{implied_pe(r_price, r_eps):.2f}x"
                     if implied_pe(r_price, r_eps) else "N/A", "Implied P/E"),
                    ("💵", f"₹{r_eps:,.2f}" if r_eps else "N/A", "EPS (TTM)"),
                    ("🏦", f"₹{_mkt:,.0f}Cr" if _mkt else "N/A", "Market Cap"),
                    ("🎯", f"₹{blended:,.2f}", "Fair Value"),
                    ("📚", f"{res['t_pe']:.1f}x", "Target P/E"),
                ])

                if stats['spread_pct'] and stats['spread_pct'] > 150:
                    st.warning(
                        f"⚠️ The methods disagree by {stats['spread_pct']:.0f}% "
                        f"(₹{stats['min']:,.0f} to ₹{stats['max']:,.0f}). A blended "
                        f"number across a spread this wide is false precision — check "
                        f"which methods are the outliers before trusting it."
                    )

                # ---- Charts (gauges + comparison), same layout as system ---
                st.markdown("---")
                gc1, gc2 = st.columns(2)
                with gc1:
                    st.markdown('<div class="section-header">🎯 Valuation Gauges</div>',
                                unsafe_allow_html=True)
                    _pe_fv = methods.get("P/E (reported EPS)")
                    _pb_fv = methods.get("P/B")
                    _u1 = ((_pe_fv - r_price) / r_price * 100) if (_pe_fv and r_price) else 0
                    _u2 = ((_pb_fv - r_price) / r_price * 100) if (_pb_fv and r_price) else 0
                    st.plotly_chart(create_gauge_chart(_u1, _u2),
                                    use_container_width=True)
                    st.caption("Left: P/E method · Right: P/B method")
                with gc2:
                    st.markdown('<div class="section-header">📊 Price vs Fair Value</div>',
                                unsafe_allow_html=True)
                    cmp_fig = create_manual_comparison_chart(r_price, methods, blended)
                    if cmp_fig:
                        st.plotly_chart(cmp_fig, use_container_width=True)

                st.markdown('<div class="section-header">📐 Valuation Range</div>',
                            unsafe_allow_html=True)
                ff = create_football_field_chart(methods, r_price, blended)
                if ff:
                    st.plotly_chart(ff, use_container_width=True)

                rng1, rng2, rng3 = st.columns(3)
                rng1.metric("Range Low", f"₹{stats['min']:,.2f}")
                rng2.metric("Median", f"₹{stats['median']:,.2f}")
                rng3.metric("Range High", f"₹{stats['max']:,.2f}")

                st.markdown('<div class="section-header">📋 Valuation Breakdown</div>',
                            unsafe_allow_html=True)
                vb1, vb2 = st.columns(2)
                with vb1:
                    _pe_fv = methods.get("P/E (reported EPS)")
                    render_valuation_box("📈 P/E Multiple Method", [
                        ("Implied P/E at LTP",
                         f"{implied_pe(r_price, r_eps):.2f}x"
                         if implied_pe(r_price, r_eps) else "N/A"),
                        ("Target P/E", f"{res['t_pe']:.2f}x"),
                        ("EPS (TTM)", f"₹{r_eps:,.2f}" if r_eps else "N/A"),
                        ("Fair Value (P/E)", f"₹{_pe_fv:,.2f}" if _pe_fv else "N/A"),
                        ("Upside (P/E)",
                         f"{(_pe_fv - r_price)/r_price*100:+.2f}%"
                         if (_pe_fv and r_price) else "N/A"),
                    ])
                with vb2:
                    _pb_fv = methods.get("P/B")
                    render_valuation_box("📚 P/B Multiple Method", [
                        ("Book Value / share", f"₹{mv_bvps:,.2f}" if mv_bvps else "N/A"),
                        ("Target P/B", f"{t_pb:.2f}x"),
                        ("Implied P/B at LTP",
                         f"{r_price / mv_bvps:.2f}x" if (mv_bvps and r_price) else "N/A"),
                        ("Fair Value (P/B)", f"₹{_pb_fv:,.2f}" if _pb_fv else "N/A"),
                        ("Upside (P/B)",
                         f"{(_pb_fv - r_price)/r_price*100:+.2f}%"
                         if (_pb_fv and r_price) else "N/A"),
                    ])

                st.markdown('<div class="section-header">🧾 All Methods</div>',
                            unsafe_allow_html=True)
                mrows = []
                for name, val in methods.items():
                    mrows.append({
                        'Method': name,
                        'Fair Value': f"₹{val:,.2f}" if val else "n/a",
                        'Upside %': (f"{(val - r_price)/r_price*100:+.1f}%"
                                     if val and r_price else "—"),
                        'Weight': f"{weights.get(name, 0)}",
                        'Effective': (f"{eff_w.get(name, 0)*100:.1f}%"
                                      if name in eff_w else "—"),
                        'Status': "✅ used" if name in eff_w else (
                            "⚪ zero weight" if val else "❌ inputs missing"),
                    })
                st.dataframe(pd.DataFrame(mrows), use_container_width=True,
                             hide_index=True)

                # ---- Reverse valuation -------------------------------------
                st.markdown("##### 🔄 What Today's Price Already Assumes")
                imp_pe = implied_pe(r_price, r_eps)
                imp_g = implied_growth_for_pe(r_price, r_eps, res['t_peg'])
                need_eps = implied_eps_for_price(r_price, res['t_pe'])
                v1, v2, v3 = st.columns(3)
                v1.metric("Implied P/E at LTP", f"{imp_pe:,.2f}x" if imp_pe else "—",
                          delta=f"vs target {res['t_pe']:.1f}x" if imp_pe else None,
                          delta_color="off")
                v2.metric(f"Implied growth (PEG {res['t_peg']:.1f})",
                          f"{imp_g:,.1f}%" if imp_g else "—")
                v3.metric(f"EPS needed at {res['t_pe']:.1f}x",
                          f"₹{need_eps:,.2f}" if need_eps else "—",
                          delta=(f"{(need_eps/r_eps - 1)*100:+.1f}% vs now"
                                 if need_eps and r_eps else None), delta_color="off")

                # ---- Scenarios ---------------------------------------------
                scen = build_scenarios(r_eps, res['t_pe'])
                if scen:
                    st.markdown("##### 🎲 Bear / Base / Bull")
                    st.caption("Flexes the two levers that dominate any equity "
                               "valuation: the earnings and the multiple paid for them.")
                    srows = []
                    for label, sv in scen.items():
                        fv = sv['eps'] * sv['pe']
                        srows.append({
                            'Scenario': label,
                            'EPS': f"₹{sv['eps']:,.2f}",
                            'Target P/E': f"{sv['pe']:,.1f}x",
                            'Fair Value': f"₹{fv:,.2f}",
                            'Upside %': (f"{(fv - r_price)/r_price*100:+.1f}%"
                                         if r_price else "—"),
                        })
                    st.dataframe(pd.DataFrame(srows), use_container_width=True,
                                 hide_index=True)

                # ---- Sensitivity -------------------------------------------
                if r_eps and res['t_pe']:
                    st.markdown("##### 🔥 Sensitivity: EPS vs Target P/E")
                    pe_vals = [round(res['t_pe'] * m, 1)
                               for m in (0.7, 0.85, 1.0, 1.15, 1.3)]
                    grid = sensitivity_grid(r_eps, [-30, -15, 0, 15, 30], pe_vals)
                    if grid:
                        gdata = []
                        for row in grid:
                            d = {'EPS': f"₹{row['eps']:,.2f} ({row['eps_delta']:+.0f}%)"}
                            for pe, v in zip(pe_vals, row['values']):
                                d[f"{pe}x"] = f"₹{v:,.0f}" if v else "—"
                            gdata.append(d)
                        st.dataframe(pd.DataFrame(gdata), use_container_width=True,
                                     hide_index=True)
                        st.caption(f"At the current price of ₹{r_price:,.2f}, every cell "
                                   f"above it is upside. The width of this table is the "
                                   f"honest uncertainty in the valuation.")

                # ---- Export -------------------------------------------------
                st.markdown("---")
                exp = pd.DataFrame([{
                    'Ticker': res['ticker'],
                    'Name': res['name'],
                    'Industry': res['industry'],
                    'Cap Type': res['cap'],
                    'Price': r_price,
                    'Reported EPS': r_eps,
                    'EPS Growth %': (round(res['eps_growth'], 2)
                                     if res['eps_growth'] is not None else None),
                    'Blended Fair Value': round(blended, 2),
                    'Upside %': round(upside, 2) if upside is not None else None,
                    'Margin of Safety %': mos,
                    'Range Low': round(stats['min'], 2),
                    'Range High': round(stats['max'], 2),
                    'Median': round(stats['median'], 2),
                    'Methods Used': stats['count'],
                    'Target PE': res['t_pe'],
                    'Implied PE at LTP': round(imp_pe, 2) if imp_pe else None,
                    **{f"FV: {k}": (round(v, 2) if v else None)
                       for k, v in methods.items()}
                }])
                st.download_button(
                    "📥 Download this valuation (CSV)",
                    data=exp.to_csv(index=False),
                    file_name=f"NYZTrade_ManualValuation_{res['ticker']}_"
                              f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv", use_container_width=True
                )

            if st.button("🔄 Clear result", key="mv_clear"):
                st.session_state.pop('mv_result', None)
                st.session_state.pop('mv_system', None)
                st.rerun()

        with st.expander("📖 What each method is good for"):
            st.markdown("""
| Method | Best for | Breaks down when |
|---|---|---|
| **P/E (reported)** | Stable, profitable companies | EPS is negative or hit by one-offs |
| **Forward P/E** | Companies with visible earnings growth | Your estimate is wrong |
| **P/B** | Banks, NBFCs, asset-heavy businesses | Asset-light firms — book value means little |
| **PEG** | Growth companies | No growth, or growth that won't last |
| **Graham Number** | A conservative floor | Growth companies — it will always look expensive |
| **Earnings Power** | No-growth cash cows | Any real growth |
| **Dividend Discount** | High, stable payers (utilities, PSUs) | Low or no dividend |

Every method here runs off the six per-share inputs above, so nothing needs a
balance sheet or a cash flow statement. Treat the **range** across methods as
the real output, not the single blended number.
            """)


    elif mode == "📈 Individual Analysis":
        
        st.markdown("### 📈 Individual Stock Analysis")
        
        # Stock selection methods
        panel = st.container(border=True)
        panel.subheader("Stock Selection")
        
        if "input_method_radio" not in st.session_state:
            st.session_state["input_method_radio"] = "🔍 Search by Name"
        
        input_method = panel.radio(
            "Input Method",
            ["🔍 Search by Name", "✏️ Direct Ticker", "📋 Browse by Industry"],
            key="input_method_radio"
        )
        
        selected_ticker = None
        
        if input_method == "🔍 Search by Name":
            search_query = panel.text_input("Search Company", placeholder="e.g., Reliance, TCS, HDFC")
            
            if search_query and len(search_query) >= 2:
                search_results = search_stocks_by_name(search_query, 15)
                if search_results:
                    options = [f"{r['ticker']} - {r['name']}" for r in search_results]
                    selected = panel.selectbox("Select Stock", [""] + options)
                    if selected:
                        selected_ticker = selected.split(" - ")[0]
                else:
                    panel.info("No stocks found")
        
        elif input_method == "✏️ Direct Ticker":
            selected_ticker = panel.text_input(
                "Enter Ticker",
                value=st.session_state.get("deeplink_ticker", ""),
                placeholder="e.g., RELIANCE.NS"
            ).upper()
        
        elif input_method == "📋 Browse by Industry":
            browse_industries = sorted(get_all_categories())
            browse_industry_options = [""] + [f"{industry} ({len(get_stocks_by_category(industry))} stocks)" for industry in browse_industries]
            selected_browse_industry_with_count = panel.selectbox("Select Industry", browse_industry_options)
            
            if selected_browse_industry_with_count:
                browse_industry = selected_browse_industry_with_count.split(" (")[0]  # Extract industry name
                industry_stocks = get_stocks_by_category(browse_industry)
                stock_options = [f"{ticker} - {name}" for ticker, name in industry_stocks.items()]
                selected_stock = panel.selectbox("Select Stock", [""] + sorted(stock_options))
                if selected_stock:
                    selected_ticker = selected_stock.split(" - ")[0]
        
        # Analyze button (auto-triggers when arriving from a screener valuation link)
        analyze_clicked = panel.button("🚀 Analyze", type="primary")
        auto_analyze = st.session_state.pop("auto_analyze", False)
        
        if selected_ticker and (analyze_clicked or auto_analyze):
            
            # Get stock info for industry context
            stock_info = get_stock_info(selected_ticker)
            
            with st.spinner(f"Analyzing {selected_ticker}..."):
                info, error = fetch_stock_data(selected_ticker)
            
            if error or not info:
                st.error(f"❌ Error: {error if error else 'Failed to fetch stock data'}")
                st.stop()
            
            vals = calculate_valuations(info, stock_info['category'] if stock_info else None)
            if not vals:
                st.error("❌ Unable to calculate valuations for this stock")
                st.stop()
            
            # Data Quality Validation
            data_quality_issues = []
            if not vals.get('trailing_pe') or vals['trailing_pe'] <= 0:
                data_quality_issues.append("PE Ratio unavailable or negative")
            if not vals.get('trailing_eps') or vals['trailing_eps'] <= 0:
                data_quality_issues.append("EPS unavailable or negative")
            if not vals.get('fair_value_pe') and not vals.get('fair_value_ev'):
                data_quality_issues.append("No fair value calculation possible")
            
            # Show data quality alert if issues found
            if data_quality_issues:
                st.warning(f"""
                ⚠️ **Data Quality Alert**: Unaudited data suspected and thus limited valuation possible
                
                **Issues detected:**
                - {chr(10).join(['• ' + issue for issue in data_quality_issues])}
                
                **Recommendation**: Verify financial data from official sources before making investment decisions.
                """)
            
            # Extract company info
            company = info.get('longName', selected_ticker)
            sector = info.get('sector', 'N/A')
            industry = info.get('industry', 'N/A')
            
            # Company Header
            st.markdown(f'''
            <div class="company-header">
                <div class="company-title">{company}</div>
                <div class="company-info">
                    🏷️ {selected_ticker} • 🏢 {sector} • 🏭 {industry}
                </div>
            </div>
            ''', unsafe_allow_html=True)
            
            # Calculate average values
            ups = [v for v in [vals['upside_pe'], vals['upside_ev']] if v is not None]
            avg_up = np.mean(ups) if ups else 0
            fairs = [v for v in [vals['fair_value_pe'], vals['fair_value_ev']] if v is not None]
            avg_fair = np.mean(fairs) if fairs else vals['price']
            
            # Main metrics row
            col1, col2 = st.columns([2, 1])
            
            with col1:
                # Fair Value Card
                st.markdown(f'''
                <div class="fair-value-card">
                    <div class="fair-value-title">📊 Calculated Fair Value</div>
                    <div class="fair-value-amount">₹{avg_fair:,.2f}</div>
                    <div class="fair-value-details">
                        Current Price: ₹{vals["price"]:,.2f}<br>
                        {"📈" if avg_up > 0 else "📉"} {avg_up:+.2f}% Potential
                    </div>
                </div>
                ''', unsafe_allow_html=True)
            
            with col2:
                # Recommendation
                if avg_up > 25:
                    rec_class, rec_text, rec_icon = "rec-strong-buy", "Significantly Undervalued", "🚀"
                elif avg_up > 15:
                    rec_class, rec_text, rec_icon = "rec-buy", "Undervalued", "✅"
                elif avg_up > 0:
                    rec_class, rec_text, rec_icon = "rec-buy", "Fairly Valued", "📥"
                elif avg_up > -10:
                    rec_class, rec_text, rec_icon = "rec-hold", "Slightly Overvalued", "⏸️"
                else:
                    rec_class, rec_text, rec_icon = "rec-avoid", "Overvalued", "⚠️"
                
                st.markdown(f'''
                <div class="recommendation-card {rec_class}">
                    <h3>{rec_icon} {rec_text}</h3>
                    <p>Expected Return: {avg_up:+.2f}%</p>
                </div>
                ''', unsafe_allow_html=True)
                
                # PDF Download
                if not data_quality_issues:  # Only offer PDF if data quality is good
                    pdf = create_pdf_report(company, selected_ticker, sector, vals)
                    st.download_button(
                        "📥 Download PDF Report",
                        data=pdf,
                        file_name=f"NYZTrade_{selected_ticker}_{datetime.now().strftime('%Y%m%d')}.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
            
            # Key Metrics Cards
            st.markdown('<div class="section-header">📊 Key Metrics</div>', unsafe_allow_html=True)
            
            m1, m2, m3, m4, m5, m6 = st.columns(6)
            
            metrics_data = [
                (m1, "💰", f"₹{vals['price']:,.2f}", "Current Price"),
                (m2, "📈", f"{vals['trailing_pe']:.2f}x" if vals['trailing_pe'] else "N/A", "PE Ratio"),
                (m3, "💵", f"₹{vals['trailing_eps']:.2f}" if vals['trailing_eps'] else "N/A", "EPS (TTM)"),
                (m4, "🏦", f"₹{vals['market_cap']/10000000:,.0f}Cr" if vals['market_cap'] else "N/A", "Market Cap"),
                (m5, "📊", f"{vals['current_ev_ebitda']:.2f}x" if vals['current_ev_ebitda'] else "N/A", "EV/EBITDA"),
                (m6, "📚", f"{vals['pb_ratio']:.2f}x" if vals['pb_ratio'] else "N/A", "P/B Ratio")
            ]
            
            for col, icon, value, label in metrics_data:
                with col:
                    st.markdown(f'''
                    <div class="metric-card">
                        <div style="font-size: 1.5rem;">{icon}</div>
                        <div class="metric-value">{value}</div>
                        <div class="metric-label">{label}</div>
                    </div>
                    ''', unsafe_allow_html=True)
            
            # Charts Section
            st.markdown("---")
            
            chart_col1, chart_col2 = st.columns(2)
            
            with chart_col1:
                st.markdown('<div class="section-header">🎯 Valuation Gauges</div>', unsafe_allow_html=True)
                if vals['upside_pe'] is not None or vals['upside_ev'] is not None:
                    fig_gauge = create_gauge_chart(
                        vals['upside_pe'] if vals['upside_pe'] else 0,
                        vals['upside_ev'] if vals['upside_ev'] else 0
                    )
                    st.plotly_chart(fig_gauge, use_container_width=True)
                else:
                    st.info("Insufficient data for gauge charts")
            
            with chart_col2:
                st.markdown('<div class="section-header">📊 Price vs Fair Value</div>', unsafe_allow_html=True)
                fig_bar = create_valuation_comparison_chart(vals)
                if fig_bar:
                    st.plotly_chart(fig_bar, use_container_width=True)
                else:
                    st.info("Insufficient data for comparison chart")
            
            # Additional Chart
            st.markdown('<div class="section-header">📍 52-Week Range</div>', unsafe_allow_html=True)
            range_html = create_52week_range_display(vals)
            if range_html:
                st.markdown(range_html, unsafe_allow_html=True)
            else:
                st.info("52-week data not available")
            
            # Detailed Valuation Methods
            st.markdown("---")
            st.markdown('<div class="section-header">📋 Valuation Breakdown</div>', unsafe_allow_html=True)
            
            val_col1, val_col2 = st.columns(2)
            
            with val_col1:
                if vals['fair_value_pe'] and vals['trailing_pe']:
                    st.markdown(f'''
                    <div class="valuation-box">
                        <div class="valuation-method">📈 PE Multiple Method</div>
                        <div class="valuation-row">
                            <span class="valuation-label">Current PE</span>
                            <span class="valuation-value">{vals['trailing_pe']:.2f}x</span>
                        </div>
                        <div class="valuation-row">
                            <span class="valuation-label">Industry PE</span>
                            <span class="valuation-value">{vals['industry_pe']:.2f}x</span>
                        </div>
                        <div class="valuation-row">
                            <span class="valuation-label">EPS (TTM)</span>
                            <span class="valuation-value">₹{vals['trailing_eps']:.2f}</span>
                        </div>
                        <div class="valuation-row">
                            <span class="valuation-label">Fair Value (PE)</span>
                            <span class="valuation-value">₹{vals['fair_value_pe']:,.2f}</span>
                        </div>
                        <div class="valuation-row">
                            <span class="valuation-label">Upside (PE)</span>
                            <span class="valuation-value">{vals['upside_pe']:+.2f}%</span>
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
                else:
                    st.info("PE valuation not available due to data quality issues")
            
            with val_col2:
                if vals['fair_value_ev'] and vals['current_ev_ebitda']:
                    st.markdown(f'''
                    <div class="valuation-box">
                        <div class="valuation-method">💼 EV/EBITDA Method</div>
                        <div class="valuation-row">
                            <span class="valuation-label">Current EV/EBITDA</span>
                            <span class="valuation-value">{vals['current_ev_ebitda']:.2f}x</span>
                        </div>
                        <div class="valuation-row">
                            <span class="valuation-label">Industry EV/EBITDA</span>
                            <span class="valuation-value">{vals['industry_ev_ebitda']:.2f}x</span>
                        </div>
                        <div class="valuation-row">
                            <span class="valuation-label">EBITDA</span>
                            <span class="valuation-value">₹{vals['ebitda']/10000000:,.0f} Cr</span>
                        </div>
                        <div class="valuation-row">
                            <span class="valuation-label">Fair Value (EV)</span>
                            <span class="valuation-value">₹{vals['fair_value_ev']:,.2f}</span>
                        </div>
                        <div class="valuation-row">
                            <span class="valuation-label">Upside (EV)</span>
                            <span class="valuation-value">{vals['upside_ev']:+.2f}%</span>
                        </div>
                    </div>
                    ''', unsafe_allow_html=True)
                else:
                    st.info("EV/EBITDA valuation not available due to data quality issues")
    
    elif mode == "📊 Industry Explorer":
        
        st.markdown("### 📊 Industry Explorer")
        
        # Show industry statistics
        industry_counts = {industry: len(stocks) for industry, stocks in INDIAN_STOCKS.items()}
        top_industries = dict(sorted(industry_counts.items(), key=lambda x: x[1], reverse=True)[:12])
        
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("#### Top Industries by Stock Count")
            
            # Create bar chart
            industries_df = pd.DataFrame(list(top_industries.items()), columns=['Industry', 'Stock Count'])
            fig = px.bar(
                industries_df, 
                x='Stock Count', 
                y='Industry',
                orientation='h',
                height=400,
                color='Stock Count',
                color_continuous_scale='viridis'
            )
            fig.update_layout(yaxis={'categoryorder':'total ascending'})
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("#### Database Statistics")
            
            st.metric("Total Industries", f"{TOTAL_CATEGORIES}")
            st.metric("Total Stocks", f"{TOTAL_STOCKS:,}")
            st.metric("Avg per Industry", f"{TOTAL_STOCKS // TOTAL_CATEGORIES}")
            
            # Sector distribution
            st.markdown("#### Sector Breakdown")
            sectors_count = {}
            for industry in get_all_categories():
                sector = get_sector_for_industry(industry)
                sectors_count[sector] = sectors_count.get(sector, 0) + 1
            
            for sector, count in sorted(sectors_count.items(), key=lambda x: x[1], reverse=True):
                st.text(f"{sector}: {count}")
        
        # Specific industry exploration
        st.markdown("---")
        st.markdown("#### 🔍 Explore Industry Details")
        
        # Create industry options with stock counts
        explore_industries = sorted(get_all_categories())
        explore_industry_options = [""] + [f"{industry} ({len(get_stocks_by_category(industry))} stocks)" for industry in explore_industries]
        selected_explore_industry_with_count = st.selectbox("Select Industry", explore_industry_options)
        
        if selected_explore_industry_with_count:
            explore_industry = selected_explore_industry_with_count.split(" (")[0]  # Extract industry name
            industry_stocks = get_stocks_by_category(explore_industry)
            sector = get_sector_for_industry(explore_industry)
            
            st.info(f"**{explore_industry}** • Sector: {sector} • {len(industry_stocks)} stocks")
            
            # Show stocks in expandable section
            if st.expander(f"View all {len(industry_stocks)} stocks"):
                stocks_df = pd.DataFrame(list(industry_stocks.items()), columns=['Ticker', 'Company'])
                st.dataframe(stocks_df, use_container_width=True, hide_index=True)
    
# >>> NYZ MERGE 13/5: video tutorials screen <<<
    elif mode == "🎬 Video Tutorials":

        st.markdown("### 🎬 Video Tutorials")
        st.caption("Recorded walkthroughs of the platform. Hosted on VEED, so "
                   "nothing is stored or streamed from this app.")

        _ready = [v for v in NYZ_VIDEOS if _veed_id(v.get("embed"))]

        if not _ready:
            st.info(
                "**No chapters added yet.**  \n"
                "Open this app's .py file, find **NYZ_VIDEOS** near the top, "
                "and paste a VEED link into each chapter's `embed` field. The "
                "chapters appear here as soon as you do."
            )
        else:
            _tabs = st.tabs([v.get("title") or ("Chapter %d" % (i + 1))
                             for i, v in enumerate(_ready)])
            for _tab, _v in zip(_tabs, _ready):
                with _tab:
                    if _v.get("desc"):
                        st.markdown("**" + str(_v["desc"]) + "**")
                    render_video(_v)
                    _topics = [t for t in (_v.get("topics") or [])
                               if str(t).strip()]
                    if _topics:
                        st.markdown("**What this chapter covers**")
                        st.markdown("\n".join("- " + str(t) for t in _topics))

        with st.expander("How to add or change a chapter"):
            st.markdown(
                "1. Open the video on **VEED.io**\n"
                "2. Click **Share -> Embed** and copy either the link or the "
                "whole `<iframe ...>` block\n"
                "3. In this app's .py file, find **NYZ_VIDEOS** near the top\n"
                "4. Paste it into that chapter's `embed` field, between the "
                "quotes\n"
                "5. Save and commit; Streamlit Cloud redeploys on its own\n\n"
                "Either form works, so the quoting does not have to be exact: "
                "the video id is pulled out of whatever is pasted. Leave a "
                "chapter's `embed` empty and it is skipped rather than shown "
                "blank."
            )

    else:
        # Welcome screen
        st.markdown('''
        <div class="welcome-section">
            <div class="welcome-title">👋 Welcome to NYZTrade Platform</div>
            <div class="welcome-subtitle">Your comprehensive solution for stock analysis and industry screening</div>
            
            <div class="feature-list">
                <h4>🎯 Platform Features:</h4>
                <ul>
                    <li>🔍 <strong>Industry Screener:</strong> Advanced filtering with 6 proven strategies</li>
                    <li>📈 <strong>Individual Analysis:</strong> Multi-factor valuation with data quality alerts</li>
                    <li>📊 <strong>Professional Charts:</strong> Interactive visualizations and technical analysis</li>
                    <li>📥 <strong>PDF Reports:</strong> Downloadable professional analysis reports</li>
                    <li>🎯 <strong>Buy/Sell Recommendations:</strong> AI-powered investment guidance</li>
                    <li>📱 <strong>Mobile Optimized:</strong> Perfect for analysis on any device</li>
                </ul>
            </div>
        </div>
        ''', unsafe_allow_html=True)
    
    # Footer
    st.markdown(
        '<div class="nz-foot">NYZTrade is for education and research only. It is not '
        'investment advice. Consult a qualified financial adviser before investing. '
        'Past performance does not guarantee future results.</div>',
        unsafe_allow_html=True)

if __name__ == "__main__":
    main()
