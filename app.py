"""
=============================================================================
MRP SIMULATION DASHBOARD — LTC vs L4L vs EOQ Comparison Tool
=============================================================================
Business Purpose:
    Simulate Material Requirements Planning (MRP) for a multi-level BOM product.
    Primary focus: identify exact conditions when Least Total Cost (LTC) outperforms
    Lot-for-Lot (L4L) and Economic Order Quantity (EOQ).

Product Context:
    Air Purifier Control Unit Assembly — Electronics Manufacturing Industry
    BOM: Control Unit (L0) → PCB Assembly (L1) + Housing (L1)
         PCB Assembly → Microcontroller (L2) + Capacitor Pack (L2)

Author: MRP Academic Simulation Tool
Format: Follows mandatory MRP academic/business report format
=============================================================================
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import io
import zipfile
import math
import warnings
warnings.filterwarnings("ignore")

# ─────────────────────────────────────────────────────────────────────────────
# PAGE CONFIG — must be first Streamlit call
# ─────────────────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="MRP Simulation — LTC vs L4L vs EOQ",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────────────────────────────────────────
# GLOBAL STYLE — premium dashboard aesthetics
# ─────────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Import premium fonts */
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Mono:wght@400;500&family=Syne:wght@700;800&display=swap');

    /* Root variables */
    :root {
        --bg: #0d1117;
        --surface: #161b22;
        --surface2: #21262d;
        --border: #30363d;
        --accent: #f97316;
        --accent2: #3b82f6;
        --accent3: #10b981;
        --warn: #f59e0b;
        --text: #e6edf3;
        --text-muted: #8b949e;
        --danger: #ef4444;
    }

    /* Base */
    .stApp { background: var(--bg); color: var(--text); font-family: 'DM Sans', sans-serif; }
    .main .block-container { padding: 2rem 2.5rem; max-width: 1600px; }

    /* Hide default streamlit elements */
    #MainMenu, footer, header { visibility: hidden; }
    .stDeployButton { display: none; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: var(--surface) !important;
        border-right: 1px solid var(--border);
    }
    [data-testid="stSidebar"] .stMarkdown h1,
    [data-testid="stSidebar"] .stMarkdown h2,
    [data-testid="stSidebar"] .stMarkdown h3 {
        color: var(--accent) !important;
    }

    /* Typography */
    h1 { font-family: 'Syne', sans-serif !important; font-weight: 800 !important; }
    h2, h3 { font-family: 'DM Sans', sans-serif !important; font-weight: 600 !important; }

    /* KPI Cards */
    .kpi-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        margin: 0.5rem 0;
        transition: border-color 0.2s;
    }
    .kpi-card:hover { border-color: var(--accent); }
    .kpi-label { font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.08em; color: var(--text-muted); margin-bottom: 0.3rem; }
    .kpi-value { font-size: 2rem; font-weight: 700; color: var(--accent); font-family: 'DM Mono', monospace; }
    .kpi-sub { font-size: 0.78rem; color: var(--text-muted); margin-top: 0.2rem; }

    /* Section headers */
    .section-header {
        display: flex; align-items: center; gap: 0.8rem;
        border-left: 4px solid var(--accent);
        padding-left: 1rem;
        margin: 2rem 0 1rem 0;
    }
    .section-header h2 { margin: 0; font-size: 1.25rem; color: var(--text); }
    .section-header .tag {
        font-size: 0.7rem; background: var(--accent); color: #000;
        padding: 0.2rem 0.6rem; border-radius: 4px; font-weight: 600;
        text-transform: uppercase; letter-spacing: 0.05em;
    }

    /* Info block */
    .info-block {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 8px;
        padding: 1rem 1.5rem;
        margin: 0.5rem 0;
        font-size: 0.88rem;
        line-height: 1.7;
        color: var(--text-muted);
    }

    /* Recommendation block */
    .rec-block {
        background: linear-gradient(135deg, rgba(249,115,22,0.12), rgba(59,130,246,0.08));
        border: 1px solid var(--accent);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    .rec-block h3 { color: var(--accent); margin-top: 0; }

    /* Source tag below graphs */
    .source-tag {
        font-size: 0.72rem; color: var(--text-muted);
        font-family: 'DM Mono', monospace;
        border-top: 1px solid var(--border);
        padding-top: 0.5rem; margin-top: 0.5rem;
    }

    /* Dataframe styling */
    .stDataFrame { border-radius: 8px; overflow: hidden; }

    /* Metric overrides */
    [data-testid="metric-container"] {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 1rem;
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        background: var(--surface) !important;
        border-radius: 8px;
        padding: 4px;
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        color: var(--text-muted) !important;
        border-radius: 6px;
        font-family: 'DM Sans', sans-serif;
    }
    .stTabs [aria-selected="true"] {
        background: var(--accent) !important;
        color: #000 !important;
        font-weight: 600 !important;
    }

    /* Selectbox, slider */
    .stSelectbox > div > div { background: var(--surface2) !important; border: 1px solid var(--border) !important; border-radius: 6px !important; }
    .stSlider { padding: 0.5rem 0; }
    .stButton > button {
        background: var(--accent) !important; color: #000 !important;
        font-weight: 600 !important; border: none !important;
        border-radius: 8px !important; padding: 0.5rem 1.5rem !important;
        font-family: 'DM Sans', sans-serif !important;
        transition: opacity 0.2s !important;
    }
    .stButton > button:hover { opacity: 0.85 !important; }

    /* Divider */
    hr { border-color: var(--border) !important; }

    /* Warning / success badges */
    .badge-green { background: rgba(16,185,129,0.15); color: #10b981; border: 1px solid #10b981; border-radius: 20px; padding: 0.2rem 0.7rem; font-size: 0.75rem; font-weight: 600; }
    .badge-orange { background: rgba(249,115,22,0.15); color: #f97316; border: 1px solid #f97316; border-radius: 20px; padding: 0.2rem 0.7rem; font-size: 0.75rem; font-weight: 600; }
    .badge-blue { background: rgba(59,130,246,0.15); color: #3b82f6; border: 1px solid #3b82f6; border-radius: 20px; padding: 0.2rem 0.7rem; font-size: 0.75rem; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# COLOR PALETTE — professional, color-blind friendly
# ─────────────────────────────────────────────────────────────────────────────
COLORS = {
    "L4L":  "#3b82f6",   # blue
    "LTC":  "#f97316",   # orange (accent)
    "EOQ":  "#10b981",   # green
    "FOQ":  "#a855f7",   # purple
    "holding": "#f59e0b",
    "ordering": "#ef4444",
    "inventory": "#06b6d4",
    "receipt": "#10b981",
    "release": "#f97316",
}

PLOTLY_THEME = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(22,27,34,0.9)",
    font=dict(family="DM Sans, sans-serif", color="#e6edf3", size=13),
    xaxis=dict(gridcolor="#30363d", linecolor="#30363d", tickfont=dict(size=12)),
    yaxis=dict(gridcolor="#30363d", linecolor="#30363d", tickfont=dict(size=12)),
    legend=dict(bgcolor="rgba(22,27,34,0.8)", bordercolor="#30363d", borderwidth=1),
    margin=dict(l=60, r=30, t=60, b=50),
)

# ─────────────────────────────────────────────────────────────────────────────
# DEFAULT DATA — Air Purifier Control Unit
# This is our demonstration product with a multi-level BOM.
# Industry: Consumer Electronics Manufacturing
# ─────────────────────────────────────────────────────────────────────────────

DEFAULT_DEMAND = {  # Final product (Level 0) weekly gross requirements
    "week":  [1,  2,  3,  4,  5,  6,  7,  8,  9,  10, 11, 12, 13, 14, 15, 16],
    "demand":[0,  50, 0,  80, 0,  60, 0,  100,0,  40, 0,  90, 0,  70, 0,  80]
}

# BOM: quantities per unit of parent
BOM_QTY = {
    "Control_Unit":    {"PCB_Assembly": 1, "Housing": 1},
    "PCB_Assembly":    {"Microcontroller": 2, "Capacitor_Pack": 4},
    "Housing":         {},
    "Microcontroller": {},
    "Capacitor_Pack":  {},
}

# Item level in BOM (for low-level coding)
BOM_LEVEL = {
    "Control_Unit": 0,
    "PCB_Assembly": 1,
    "Housing": 1,
    "Microcontroller": 2,
    "Capacitor_Pack": 2,
}

DEFAULT_PARAMS = {
    # item: unit_cost, ordering_cost, annual_holding_rate, lead_time, beg_inv, safety_stock, supplier_multiple
    "Control_Unit":    dict(unit_cost=85,  ordering_cost=200, annual_holding_rate=0.25, lead_time=2, beg_inv=50,  safety_stock=20, supplier_multiple=1),
    "PCB_Assembly":    dict(unit_cost=40,  ordering_cost=350, annual_holding_rate=0.30, lead_time=3, beg_inv=80,  safety_stock=30, supplier_multiple=1),
    "Housing":         dict(unit_cost=12,  ordering_cost=150, annual_holding_rate=0.20, lead_time=2, beg_inv=100, safety_stock=20, supplier_multiple=50),
    "Microcontroller": dict(unit_cost=8,   ordering_cost=500, annual_holding_rate=0.35, lead_time=4, beg_inv=300, safety_stock=50, supplier_multiple=100),
    "Capacitor_Pack":  dict(unit_cost=2,   ordering_cost=120, annual_holding_rate=0.40, lead_time=1, beg_inv=500, safety_stock=100,supplier_multiple=200),
}

SCHEDULED_RECEIPTS = {
    # item: {week: qty} — confirmed purchase orders already placed
    "Control_Unit":    {3: 100},
    "PCB_Assembly":    {2: 150},
    "Housing":         {},
    "Microcontroller": {3: 500},
    "Capacitor_Pack":  {},
}

ITEMS_ORDER = ["Control_Unit", "PCB_Assembly", "Housing", "Microcontroller", "Capacitor_Pack"]

# ─────────────────────────────────────────────────────────────────────────────
# MRP CALCULATION ENGINE
# ─────────────────────────────────────────────────────────────────────────────

def calc_weekly_holding(unit_cost, annual_holding_rate):
    """
    Convert annual holding rate to weekly holding cost per unit.
    Formula: (unit_cost × annual_rate) / 52
    This is used in both EOQ formula and holding cost calculation.
    """
    return (unit_cost * annual_holding_rate) / 52.0

def calc_eoq(annual_demand, ordering_cost, unit_cost, annual_holding_rate):
    """
    EOQ = sqrt(2 × D × S / (I × C))
    D = annual demand, S = ordering/setup cost
    I = annual holding rate, C = unit cost
    Returns raw EOQ (float) and rounded to nearest integer.
    """
    if annual_demand <= 0:
        return 0, 0
    h = unit_cost * annual_holding_rate  # annual holding cost per unit
    raw = math.sqrt((2 * annual_demand * ordering_cost) / h)
    return raw, round(raw)

def run_mrp_l4l(weeks, gross_req, scheduled_receipts, beg_inv, safety_stock, lead_time):
    """
    Lot-for-Lot (L4L): order exactly what is net-required each period.
    Advantage: zero holding cost for ordered items.
    Disadvantage: maximum ordering frequency → high setup cost.
    Returns full MRP table as list of dicts.
    """
    rows = []
    pab = beg_inv  # Projected Available Balance carried forward

    for i, wk in enumerate(weeks):
        gr = gross_req[i]
        sr = scheduled_receipts.get(wk, 0)

        # Net Requirement = max(0, GR + SS - PAB_before_receipt - SR)
        # PAB tentative before order
        tentative_pab = pab + sr - gr
        nr = max(0, safety_stock - tentative_pab)

        # L4L: planned receipt = net requirement exactly
        por = nr  # Planned Order Receipt

        # Final PAB
        new_pab = pab + sr + por - gr

        # Planned Order Release: shift back by lead_time weeks
        release_week = weeks[i - lead_time] if (i - lead_time) >= 0 else f"Wk {wk - lead_time} (prior)"

        rows.append({
            "Week": wk,
            "Gross_Requirement": gr,
            "Scheduled_Receipt": sr,
            "Projected_Available_Balance": new_pab,
            "Net_Requirement": nr,
            "Planned_Order_Receipt": por,
            "Planned_Order_Release": por,  # same qty, different timing
            "Release_Week": release_week,
            "Safety_Stock_Used": safety_stock,
            "Lead_Time_Used": lead_time,
            "decision_explanation": f"L4L: Wk {wk} orders exactly {por} units (net req). No grouping."
        })
        pab = new_pab

    return rows

def run_mrp_ltc(weeks, gross_req, scheduled_receipts, beg_inv, safety_stock,
                lead_time, ordering_cost, unit_cost, annual_holding_rate):
    """
    Least Total Cost (LTC): group future periods' requirements until
    cumulative holding cost >= ordering/setup cost (i.e., until the
    cost of holding exceeds the cost of placing another order).

    LTC Grouping Logic:
    - Start a new order at period t with quantity = NR(t)
    - Look ahead to t+1, t+2, ... adding their NR
    - Each added period incurs holding cost = NR(j) × h_weekly × (j - t) periods
    - Group while cumulative holding cost < setup cost
    - Stop when adding next period makes holding >= setup

    This technique performs BEST when:
    - Setup cost is HIGH (expensive to order frequently)
    - Demand is CLUSTERED (lumpy, with zeros between peaks)
    - Lead time is moderate (not so long that grouping fails)
    """
    weekly_h = calc_weekly_holding(unit_cost, annual_holding_rate)

    # ── Step 1: Compute net requirements first ──────────────────────────────
    net_reqs = []
    pab_temp = beg_inv
    for i, wk in enumerate(weeks):
        sr = scheduled_receipts.get(wk, 0)
        tentative = pab_temp + sr - gross_req[i]
        nr = max(0, safety_stock - tentative)
        net_reqs.append(nr)
        # update pab assuming order received when needed
        pab_temp = pab_temp + sr + nr - gross_req[i]

    # ── Step 2: LTC grouping — build planned order buckets ─────────────────
    # planned_receipt[i] = planned order quantity to receive in week i
    planned_receipt = [0] * len(weeks)
    ltc_decisions = []  # For LTC decision table output

    i = 0
    while i < len(weeks):
        if net_reqs[i] == 0:
            i += 1
            continue

        # Start a new order at period i
        group_qty = net_reqs[i]
        group_start = i
        cumulative_holding = 0.0
        included = [i]

        j = i + 1
        while j < len(weeks):
            if net_reqs[j] == 0:
                j += 1
                continue
            # How much holding if we include week j in this order (receive at week i)
            periods_ahead = j - i
            added_holding = net_reqs[j] * weekly_h * periods_ahead
            new_cumulative = cumulative_holding + added_holding

            if new_cumulative < ordering_cost:
                # Holding cost still less than setup → keep grouping
                decision = "INCLUDE"
                reason = (f"Wk {weeks[j]} added: cumul holding {new_cumulative:.2f} "
                          f"< setup {ordering_cost} → grouped")
                group_qty += net_reqs[j]
                cumulative_holding = new_cumulative
                included.append(j)
                j += 1
            else:
                # Adding this period makes holding >= setup → stop
                reason = (f"Wk {weeks[j]} NOT added: cumul holding {new_cumulative:.2f} "
                          f">= setup {ordering_cost} → stop grouping")
                ltc_decisions.append({
                    "Start_Week": weeks[group_start],
                    "Included_Future_Weeks": str([weeks[k] for k in included]),
                    "Incremental_Holding_Cost": round(new_cumulative, 2),
                    "Setup_Cost": ordering_cost,
                    "Decision": f"STOP — {reason}"
                })
                break
        else:
            reason = "End of horizon reached"
            ltc_decisions.append({
                "Start_Week": weeks[group_start],
                "Included_Future_Weeks": str([weeks[k] for k in included]),
                "Incremental_Holding_Cost": round(cumulative_holding, 2),
                "Setup_Cost": ordering_cost,
                "Decision": f"GROUP — all included, horizon end"
            })

        planned_receipt[group_start] = group_qty

        # Skip to next ungrouped period
        if included:
            i = max(included) + 1
        else:
            i += 1

    # ── Step 3: Build final MRP table ───────────────────────────────────────
    rows = []
    pab = beg_inv
    for i, wk in enumerate(weeks):
        gr = gross_req[i]
        sr = scheduled_receipts.get(wk, 0)
        por = planned_receipt[i]
        nr = net_reqs[i]
        new_pab = pab + sr + por - gr

        rows.append({
            "Week": wk,
            "Gross_Requirement": gr,
            "Scheduled_Receipt": sr,
            "Projected_Available_Balance": new_pab,
            "Net_Requirement": nr,
            "Planned_Order_Receipt": por,
            "Planned_Order_Release": por,
            "Release_Week": weeks[i - lead_time] if (i - lead_time) >= 0 else f"Wk {wk - lead_time}",
            "Safety_Stock_Used": safety_stock,
            "Lead_Time_Used": lead_time,
            "decision_explanation": (
                f"LTC Wk {wk}: receive {por} units (grouped). "
                f"PAB={new_pab}"
            )
        })
        pab = new_pab

    return rows, ltc_decisions

def run_mrp_eoq(weeks, gross_req, scheduled_receipts, beg_inv, safety_stock,
                lead_time, eoq_qty):
    """
    EOQ (Economic Order Quantity): order in fixed batches of EOQ whenever
    inventory falls below safety stock + gross requirement.
    EOQ minimizes total annual ordering + holding cost under constant demand
    assumption — performs LESS WELL under lumpy/intermittent demand.
    """
    rows = []
    pab = beg_inv

    for i, wk in enumerate(weeks):
        gr = gross_req[i]
        sr = scheduled_receipts.get(wk, 0)
        tentative_pab = pab + sr - gr
        nr = max(0, safety_stock - tentative_pab)

        # EOQ: order in multiples of eoq_qty to cover nr
        if nr > 0:
            num_orders = math.ceil(nr / eoq_qty)
            por = num_orders * eoq_qty
        else:
            por = 0

        new_pab = pab + sr + por - gr

        rows.append({
            "Week": wk,
            "Gross_Requirement": gr,
            "Scheduled_Receipt": sr,
            "Projected_Available_Balance": new_pab,
            "Net_Requirement": nr,
            "Planned_Order_Receipt": por,
            "Planned_Order_Release": por,
            "Release_Week": weeks[i - lead_time] if (i - lead_time) >= 0 else f"Wk {wk - lead_time}",
            "Safety_Stock_Used": safety_stock,
            "Lead_Time_Used": lead_time,
            "decision_explanation": (
                f"EOQ Wk {wk}: NR={nr}, order {num_orders if nr > 0 else 0}×EOQ({eoq_qty})={por}. "
                f"PAB={new_pab}"
            )
        })
        pab = new_pab

    return rows

def run_mrp_foq(weeks, gross_req, scheduled_receipts, beg_inv, safety_stock,
                lead_time, supplier_multiple):
    """
    Fixed Order Quantity (FOQ) / Supplier Multiple: order in multiples
    of supplier's minimum shipment quantity (MOQ).
    Used when supplier enforces minimum or batch shipment constraints.
    """
    rows = []
    pab = beg_inv

    for i, wk in enumerate(weeks):
        gr = gross_req[i]
        sr = scheduled_receipts.get(wk, 0)
        tentative_pab = pab + sr - gr
        nr = max(0, safety_stock - tentative_pab)

        if nr > 0:
            num_batches = math.ceil(nr / supplier_multiple)
            por = num_batches * supplier_multiple
        else:
            por = 0

        new_pab = pab + sr + por - gr

        rows.append({
            "Week": wk,
            "Gross_Requirement": gr,
            "Scheduled_Receipt": sr,
            "Projected_Available_Balance": new_pab,
            "Net_Requirement": nr,
            "Planned_Order_Receipt": por,
            "Planned_Order_Release": por,
            "Release_Week": weeks[i - lead_time] if (i - lead_time) >= 0 else f"Wk {wk - lead_time}",
            "Safety_Stock_Used": safety_stock,
            "Lead_Time_Used": lead_time,
            "decision_explanation": (
                f"FOQ Wk {wk}: NR={nr}, order {math.ceil(nr/supplier_multiple) if nr>0 else 0} "
                f"batches×{supplier_multiple}={por}. PAB={new_pab}"
            )
        })
        pab = new_pab

    return rows

def calc_costs(mrp_rows, ordering_cost, weekly_holding_cost):
    """
    Compute total ordering cost and holding cost from an MRP table.

    Ordering Cost = (number of periods with Planned Order Receipt > 0) × ordering_cost
    Holding Cost  = sum(Projected_Available_Balance × weekly_holding_cost)
    Total         = Ordering + Holding

    Average inventory = mean of PAB column (proxy for working capital tied up).
    """
    df = pd.DataFrame(mrp_rows)
    orders_placed = (df["Planned_Order_Receipt"] > 0).sum()
    total_ordering = orders_placed * ordering_cost
    avg_inventory = df["Projected_Available_Balance"].clip(lower=0).mean()
    total_holding = df["Projected_Available_Balance"].clip(lower=0).sum() * weekly_holding_cost
    return {
        "orders_placed": int(orders_placed),
        "avg_inventory": round(avg_inventory, 1),
        "ordering_cost": round(total_ordering, 2),
        "holding_cost": round(total_holding, 2),
        "total_cost": round(total_ordering + total_holding, 2),
    }

def explode_bom(parent_demand, parent_weeks, parent_item):
    """
    BOM Explosion: convert parent item planned order releases into
    gross requirements for child components.
    Gross Requirement (child) = Planned Order Release (parent) × BOM quantity per unit
    """
    child_demands = {}
    parent_df = pd.DataFrame(parent_demand)

    for child, qty in BOM_QTY.get(parent_item, {}).items():
        # Child gross req = parent planned release × quantity per assembly
        child_demands[child] = {
            "week": list(parent_df["week"]),
            "demand": [r * qty for r in parent_df["demand"]]
        }
    return child_demands

# ─────────────────────────────────────────────────────────────────────────────
# SCENARIO SWEEP ENGINE
# Tests LTC vs L4L vs EOQ across a grid of setup cost and holding rate.
# This produces the heatmap and reveals when LTC is best.
# ─────────────────────────────────────────────────────────────────────────────

def scenario_sweep(weeks, gross_req, beg_inv, safety_stock, lead_time,
                   unit_cost, ordering_cost_range, holding_rate_range):
    """
    Sweep setup cost and annual holding rate.
    For each combination, compute L4L / LTC / EOQ total cost.
    Return dataframe of results for heatmap and line graphs.

    Business insight:
    - LTC wins when setup cost is HIGH and holding rate is LOW-MODERATE
      (because it groups orders to save setup cost, and holding isn't too expensive)
    - L4L wins when setup cost is LOW (frequent orders are cheap)
    - EOQ wins under STABLE demand; underperforms under lumpy demand
    """
    results = []
    total_demand = sum(gross_req)
    annual_demand = total_demand * (52 / len(weeks))

    for s_cost in ordering_cost_range:
        for h_rate in holding_rate_range:
            wh = calc_weekly_holding(unit_cost, h_rate)

            # L4L
            l4l_rows = run_mrp_l4l(weeks, gross_req, {}, beg_inv, safety_stock, lead_time)
            l4l_c = calc_costs(l4l_rows, s_cost, wh)

            # LTC
            ltc_rows, _ = run_mrp_ltc(weeks, gross_req, {}, beg_inv, safety_stock,
                                       lead_time, s_cost, unit_cost, h_rate)
            ltc_c = calc_costs(ltc_rows, s_cost, wh)

            # EOQ
            _, eoq_qty = calc_eoq(annual_demand, s_cost, unit_cost, h_rate)
            eoq_qty = max(eoq_qty, 1)
            eoq_rows = run_mrp_eoq(weeks, gross_req, {}, beg_inv, safety_stock, lead_time, eoq_qty)
            eoq_c = calc_costs(eoq_rows, s_cost, wh)

            best = min(
                [("L4L", l4l_c["total_cost"]),
                 ("LTC", ltc_c["total_cost"]),
                 ("EOQ", eoq_c["total_cost"])],
                key=lambda x: x[1]
            )[0]

            results.append({
                "Setup_Cost": s_cost,
                "Annual_Holding_Rate": round(h_rate, 2),
                "L4L_Cost": l4l_c["total_cost"],
                "LTC_Cost": ltc_c["total_cost"],
                "EOQ_Cost": eoq_c["total_cost"],
                "Best_Technique": best,
                "LTC_Savings_vs_L4L": round(l4l_c["total_cost"] - ltc_c["total_cost"], 2),
                "LTC_Savings_vs_EOQ": round(eoq_c["total_cost"] - ltc_c["total_cost"], 2),
            })

    return pd.DataFrame(results)

# ─────────────────────────────────────────────────────────────────────────────
# GRAPH BUILDERS — all using Plotly with PLOTLY_THEME
# ─────────────────────────────────────────────────────────────────────────────

def fig_inventory(all_mrp_results, item_name, weeks):
    """
    A. Inventory Simulation Graph
    Shows Projected Available Balance over time for all techniques.
    Reveals how each technique's grouping decisions affect stock levels.
    """
    fig = go.Figure()
    for tech, rows in all_mrp_results.items():
        df = pd.DataFrame(rows)
        fig.add_trace(go.Scatter(
            x=df["Week"], y=df["Projected_Available_Balance"],
            name=tech, mode="lines+markers",
            line=dict(color=COLORS.get(tech, "#fff"), width=2.5),
            marker=dict(size=7),
            hovertemplate=(
                f"<b>{tech}</b><br>"
                "Week: %{x}<br>"
                "PAB: %{y} units<br>"
                "<extra></extra>"
            )
        ))
    fig.update_layout(
        title=dict(text=f"📦 Inventory Movement — {item_name}", font=dict(size=16)),
        xaxis_title="Week",
        yaxis_title="Projected Available Balance (Units)",
        **PLOTLY_THEME
    )
    return fig

def fig_planned_orders(all_mrp_results, item_name):
    """
    B. Planned Order Graph
    Grouped bars: Planned Order Receipt per technique, per week.
    Shows timing effect of lead time and grouping decisions clearly.
    """
    weeks_all = list(pd.DataFrame(list(all_mrp_results.values())[0])["Week"])
    fig = go.Figure()
    for tech, rows in all_mrp_results.items():
        df = pd.DataFrame(rows)
        fig.add_trace(go.Bar(
            name=f"{tech} — Receipt",
            x=df["Week"], y=df["Planned_Order_Receipt"],
            marker_color=COLORS.get(tech, "#fff"),
            opacity=0.85,
            hovertemplate=f"<b>{tech}</b><br>Week: %{{x}}<br>Receipt: %{{y}} units<extra></extra>"
        ))
    fig.update_layout(
        barmode="group",
        title=dict(text=f"📥 Planned Order Receipts by Technique — {item_name}", font=dict(size=16)),
        xaxis_title="Week",
        yaxis_title="Planned Order Quantity (Units)",
        **PLOTLY_THEME
    )
    return fig

def fig_cost_comparison(cost_results, item_name):
    """
    C. Cost Comparison Graph — Stacked bars showing ordering vs holding cost.
    Makes it visually obvious where each technique's cost comes from.
    """
    techniques = list(cost_results.keys())
    ordering_costs = [cost_results[t]["ordering_cost"] for t in techniques]
    holding_costs  = [cost_results[t]["holding_cost"]  for t in techniques]
    colors_bar = [COLORS.get(t, "#888") for t in techniques]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        name="Ordering Cost",
        x=techniques, y=ordering_costs,
        marker_color=COLORS["ordering"],
        hovertemplate="<b>Ordering</b>: ₹%{y:,.0f}<extra></extra>"
    ))
    fig.add_trace(go.Bar(
        name="Holding Cost",
        x=techniques, y=holding_costs,
        marker_color=COLORS["holding"],
        hovertemplate="<b>Holding</b>: ₹%{y:,.0f}<extra></extra>"
    ))
    fig.update_layout(
        barmode="stack",
        title=dict(text=f"💰 Cost Comparison by Technique — {item_name}", font=dict(size=16)),
        xaxis_title="Lot Sizing Technique",
        yaxis_title="Total Cost (₹)",
        **PLOTLY_THEME
    )
    return fig

def fig_ltc_decision(ltc_decisions_data, ordering_cost, item_name):
    """
    D. LTC Logic Simulation Graph
    Shows cumulative holding cost line vs setup cost threshold.
    Illustrates EXACTLY where LTC decides to stop grouping.
    """
    if not ltc_decisions_data:
        fig = go.Figure()
        fig.add_annotation(text="No LTC grouping decisions (all demand in single week)",
                           xref="paper", yref="paper", x=0.5, y=0.5, showarrow=False,
                           font=dict(color="#e6edf3", size=14))
        fig.update_layout(title=f"LTC Decision Boundary — {item_name}", **PLOTLY_THEME)
        return fig

    df_ltc = pd.DataFrame(ltc_decisions_data)
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=df_ltc.index + 1,
        y=df_ltc["Incremental_Holding_Cost"],
        name="Cumulative Holding Cost",
        mode="lines+markers",
        line=dict(color=COLORS["LTC"], width=2.5),
        marker=dict(size=9, symbol="circle"),
        hovertemplate="Group %{x}<br>Cumul Holding: ₹%{y:,.2f}<extra></extra>"
    ))
    fig.add_hline(
        y=ordering_cost, line_dash="dash",
        line_color=COLORS["ordering"], line_width=2,
        annotation_text=f"Setup Cost = ₹{ordering_cost}",
        annotation_font_color=COLORS["ordering"],
        annotation_position="top right"
    )
    fig.add_trace(go.Scatter(
        x=df_ltc.index + 1,
        y=[ordering_cost] * len(df_ltc),
        name="Setup Cost Threshold",
        mode="lines",
        line=dict(color=COLORS["ordering"], dash="dash", width=1.5),
        showlegend=True
    ))
    fig.update_layout(
        title=dict(text=f"📊 LTC Grouping Decision Boundary — {item_name}", font=dict(size=16)),
        xaxis_title="Grouping Decision #",
        yaxis_title="Cost (₹)",
        **PLOTLY_THEME
    )
    return fig

def fig_scenario_heatmap(sweep_df):
    """
    E. Scenario Sweep Heatmap — Best technique by setup cost × holding rate grid.
    Colors: orange=LTC, blue=L4L, green=EOQ.
    This is the KEY academic visualization showing when LTC is dominant.
    """
    technique_map = {"LTC": 0, "L4L": 1, "EOQ": 2}
    colorscale = [
        [0.0, COLORS["LTC"]],   # orange = LTC best
        [0.5, COLORS["L4L"]],   # blue = L4L best
        [1.0, COLORS["EOQ"]],   # green = EOQ best
    ]

    pivot = sweep_df.pivot(index="Annual_Holding_Rate", columns="Setup_Cost", values="Best_Technique")
    z_vals = pivot.applymap(lambda x: technique_map.get(x, -1))

    fig = go.Figure(go.Heatmap(
        z=z_vals.values,
        x=z_vals.columns.tolist(),
        y=[f"{v:.0%}" for v in z_vals.index.tolist()],
        colorscale=colorscale,
        showscale=False,
        text=pivot.values,
        texttemplate="%{text}",
        textfont=dict(size=11, family="DM Mono", color="#000"),
        hovertemplate="Setup Cost: ₹%{x}<br>Holding Rate: %{y}<br>Best: %{text}<extra></extra>"
    ))
    # Add legend annotations
    for name, color, xpos in [("LTC", COLORS["LTC"], 0.1), ("L4L", COLORS["L4L"], 0.5), ("EOQ", COLORS["EOQ"], 0.9)]:
        fig.add_annotation(
            text=f"■ {name}", xref="paper", yref="paper",
            x=xpos, y=1.06, showarrow=False,
            font=dict(color=color, size=13, family="DM Mono")
        )
    fig.update_layout(
        title=dict(text="🗺️ Best Technique by Setup Cost × Holding Rate", font=dict(size=16)),
        xaxis_title="Setup Cost (₹)",
        yaxis_title="Annual Holding Rate",
        **PLOTLY_THEME
    )
    return fig

def fig_sweep_lines(sweep_df, fixed_holding_rate):
    """
    E2. Multi-line sweep: how total cost changes as setup cost rises,
    with holding rate fixed. Shows crossover point where LTC becomes best.
    """
    df = sweep_df[sweep_df["Annual_Holding_Rate"] == fixed_holding_rate].copy()
    fig = go.Figure()
    for tech in ["L4L", "LTC", "EOQ"]:
        fig.add_trace(go.Scatter(
            x=df["Setup_Cost"], y=df[f"{tech}_Cost"],
            name=tech, mode="lines+markers",
            line=dict(color=COLORS.get(tech, "#fff"), width=2.5),
            marker=dict(size=7),
            hovertemplate=f"<b>{tech}</b><br>Setup Cost: ₹%{{x}}<br>Total Cost: ₹%{{y:,.0f}}<extra></extra>"
        ))
    fig.update_layout(
        title=dict(
            text=f"📈 Total Cost vs Setup Cost (Holding Rate = {fixed_holding_rate:.0%})",
            font=dict(size=16)
        ),
        xaxis_title="Setup / Ordering Cost (₹)",
        yaxis_title="Total Relevant Cost (₹)",
        **PLOTLY_THEME
    )
    return fig

def fig_ordering_freq(cost_results, item_name):
    """
    F. Ordering Frequency Graph
    Simple bar comparing number of orders placed per technique.
    Higher orders = higher setup cost exposure.
    """
    techniques = list(cost_results.keys())
    orders = [cost_results[t]["orders_placed"] for t in techniques]
    colors_bar = [COLORS.get(t, "#888") for t in techniques]
    fig = go.Figure(go.Bar(
        x=techniques, y=orders,
        marker_color=colors_bar,
        text=orders, textposition="outside",
        textfont=dict(color="#e6edf3"),
        hovertemplate="<b>%{x}</b><br>Orders Placed: %{y}<extra></extra>"
    ))
    fig.update_layout(
        title=dict(text=f"🔄 Orders Placed by Technique — {item_name}", font=dict(size=16)),
        xaxis_title="Technique",
        yaxis_title="Number of Orders Placed",
        **PLOTLY_THEME
    )
    return fig

# ─────────────────────────────────────────────────────────────────────────────
# HELPER: format MRP table for display (rename columns to academic headers)
# ─────────────────────────────────────────────────────────────────────────────

def format_mrp_df(rows, include_explanation=False):
    """
    Convert internal MRP row dicts into a clean display DataFrame
    with academic column names per mandatory format specification.
    """
    df = pd.DataFrame(rows)
    cols = {
        "Week": "Week",
        "Gross_Requirement": "Gross Requirement",
        "Scheduled_Receipt": "Scheduled Receipt",
        "Projected_Available_Balance": "Projected Available Balance",
        "Net_Requirement": "Net Requirement",
        "Planned_Order_Receipt": "Planned Order Receipt",
        "Planned_Order_Release": "Planned Order Release",
    }
    if include_explanation:
        cols["decision_explanation"] = "Decision Explanation"

    display_cols = [c for c in cols if c in df.columns]
    display = df[display_cols].rename(columns=cols)
    return display

# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR — Input Parameter Controls
# ─────────────────────────────────────────────────────────────────────────────

def sidebar_inputs():
    """
    Sidebar: allow user to configure item parameters, technique selection.
    Returns dict of configured parameters per item.
    """
    with st.sidebar:
        st.markdown("## ⚙️ Simulation Controls")
        st.markdown("---")

        st.markdown("### 🏭 Business Context")
        industry = st.selectbox("Industry", [
            "Consumer Electronics", "Industrial Manufacturing",
            "Automotive", "Medical Devices", "FMCG"
        ], index=0)
        product = st.selectbox("Product", [
            "Air Purifier Control Unit", "Industrial Pump Assembly",
            "Washing Machine Motor Kit", "CNC Subassembly", "Custom (Use Demo)"
        ], index=0)

        st.markdown("---")
        st.markdown("### 🔩 Item Parameters")
        st.caption("Adjust per-item parameters. Changes update simulation live.")

        params = {}
        for item in ITEMS_ORDER:
            with st.expander(f"📦 {item.replace('_', ' ')}", expanded=(item == "Control_Unit")):
                d = DEFAULT_PARAMS[item]
                unit_cost = st.number_input(
                    "Unit Cost (₹)", min_value=1, max_value=10000,
                    value=d["unit_cost"], key=f"{item}_uc",
                    help="Cost per unit — used in holding cost and EOQ calculation"
                )
                ordering_cost = st.number_input(
                    "Setup / Ordering Cost (₹)", min_value=10, max_value=5000,
                    value=d["ordering_cost"], key=f"{item}_oc",
                    help="Cost per order placed — higher setup cost favors LTC grouping"
                )
                annual_holding_rate = st.slider(
                    "Annual Holding Rate (%)", min_value=5, max_value=60,
                    value=int(d["annual_holding_rate"] * 100), key=f"{item}_hr",
                    help="% of unit cost paid annually to hold one unit in inventory"
                ) / 100.0
                lead_time = st.number_input(
                    "Lead Time (weeks)", min_value=0, max_value=8,
                    value=d["lead_time"], key=f"{item}_lt"
                )
                beg_inv = st.number_input(
                    "Beginning Inventory", min_value=0, max_value=2000,
                    value=d["beg_inv"], key=f"{item}_bi"
                )
                safety_stock = st.number_input(
                    "Safety Stock", min_value=0, max_value=500,
                    value=d["safety_stock"], key=f"{item}_ss"
                )
                supplier_multiple = st.number_input(
                    "Supplier Multiple (MOQ)", min_value=1, max_value=1000,
                    value=d["supplier_multiple"], key=f"{item}_sm"
                )
                params[item] = dict(
                    unit_cost=unit_cost, ordering_cost=ordering_cost,
                    annual_holding_rate=annual_holding_rate, lead_time=lead_time,
                    beg_inv=beg_inv, safety_stock=safety_stock,
                    supplier_multiple=supplier_multiple
                )

        st.markdown("---")
        st.markdown("### 🎯 Technique Selection")
        techniques = st.multiselect(
            "Compare Techniques",
            ["L4L", "LTC", "EOQ", "FOQ"],
            default=["L4L", "LTC", "EOQ"],
            help="Select which lot sizing techniques to compare"
        )

        st.markdown("---")
        st.markdown("### 🔬 Scenario Sweep")
        sweep_setup_min = st.number_input("Min Setup Cost", value=50, step=25)
        sweep_setup_max = st.number_input("Max Setup Cost", value=800, step=25)
        sweep_steps = st.slider("Sweep Steps", min_value=4, max_value=20, value=10)

        return params, techniques, industry, product, sweep_setup_min, sweep_setup_max, sweep_steps

# ─────────────────────────────────────────────────────────────────────────────
# EXPORT FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def build_export_zip(all_item_results, param_df, cost_df, sweep_df):
    """
    Build a ZIP file containing:
    - MRP tables per item × technique (CSV)
    - Parameter table (CSV)
    - Cost comparison table (CSV)
    - Scenario sweep table (CSV)
    """
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, mode="w") as zf:
        # Parameter table
        zf.writestr("parameter_table.csv", param_df.to_csv(index=False))
        # Cost comparison
        zf.writestr("cost_comparison.csv", cost_df.to_csv(index=False))
        # Scenario sweep
        zf.writestr("scenario_sweep.csv", sweep_df.to_csv(index=False))
        # MRP tables per item × technique
        for item, tech_dict in all_item_results.items():
            for tech, rows in tech_dict.items():
                df = format_mrp_df(rows, include_explanation=True)
                fname = f"mrp_{item}_{tech}.csv"
                zf.writestr(fname, df.to_csv(index=False))
    buf.seek(0)
    return buf

# ─────────────────────────────────────────────────────────────────────────────
# MAIN SIMULATION RUNNER
# ─────────────────────────────────────────────────────────────────────────────

def run_full_simulation(params, techniques):
    """
    Orchestrates the complete multi-level BOM MRP simulation.

    Sequence:
    1. Run Level 0 (Control_Unit) with master demand
    2. Explode BOM → Level 1 gross requirements
    3. Run Level 1 (PCB_Assembly, Housing)
    4. Explode BOM → Level 2 gross requirements
    5. Run Level 2 (Microcontroller, Capacitor_Pack)

    Returns dicts of all MRP rows, costs, LTC decisions, param table.
    """
    weeks = DEFAULT_DEMAND["week"]
    item_demands = {
        "Control_Unit": DEFAULT_DEMAND["demand"]
    }

    all_mrp_results = {}    # item → {tech → [rows]}
    all_costs = {}          # item → {tech → cost_dict}
    all_ltc_decisions = {}  # item → [ltc_decision_rows]
    all_eoq_info = {}       # item → (eoq_raw, eoq_rounded)

    for item in ITEMS_ORDER:
        p = params[item]
        sr = SCHEDULED_RECEIPTS.get(item, {})
        gross_req = item_demands.get(item, [0]*len(weeks))
        total_demand = sum(gross_req)
        annual_demand = total_demand * (52 / len(weeks))
        weekly_h = calc_weekly_holding(p["unit_cost"], p["annual_holding_rate"])
        eoq_raw, eoq_qty = calc_eoq(annual_demand, p["ordering_cost"], p["unit_cost"], p["annual_holding_rate"])
        all_eoq_info[item] = (round(eoq_raw, 1), eoq_qty)

        tech_results = {}
        ltc_dec = []

        if "L4L" in techniques:
            tech_results["L4L"] = run_mrp_l4l(
                weeks, gross_req, sr,
                p["beg_inv"], p["safety_stock"], p["lead_time"]
            )

        if "LTC" in techniques:
            ltc_rows, ltc_dec = run_mrp_ltc(
                weeks, gross_req, sr,
                p["beg_inv"], p["safety_stock"], p["lead_time"],
                p["ordering_cost"], p["unit_cost"], p["annual_holding_rate"]
            )
            tech_results["LTC"] = ltc_rows

        if "EOQ" in techniques:
            tech_results["EOQ"] = run_mrp_eoq(
                weeks, gross_req, sr,
                p["beg_inv"], p["safety_stock"], p["lead_time"],
                max(eoq_qty, 1)
            )

        if "FOQ" in techniques and p["supplier_multiple"] > 1:
            tech_results["FOQ"] = run_mrp_foq(
                weeks, gross_req, sr,
                p["beg_inv"], p["safety_stock"], p["lead_time"],
                p["supplier_multiple"]
            )

        all_mrp_results[item] = tech_results
        all_ltc_decisions[item] = ltc_dec

        # Costs
        item_costs = {}
        for tech, rows in tech_results.items():
            item_costs[tech] = calc_costs(rows, p["ordering_cost"], weekly_h)
        all_costs[item] = item_costs

        # BOM explosion: use L4L planned releases as gross reqs for children
        # (Standard MRP practice: use first available technique's planned releases)
        ref_tech = "L4L" if "L4L" in tech_results else list(tech_results.keys())[0]
        ref_rows = tech_results[ref_tech]
        ref_df = pd.DataFrame(ref_rows)

        for child, bom_qty in BOM_QTY.get(item, {}).items():
            child_gr = [r * bom_qty for r in ref_df["Planned_Order_Release"].tolist()]
            if child in item_demands:
                # Accumulate if already set (multiple parents)
                item_demands[child] = [a + b for a, b in zip(item_demands[child], child_gr)]
            else:
                item_demands[child] = child_gr

    return all_mrp_results, all_costs, all_ltc_decisions, all_eoq_info, item_demands

# ─────────────────────────────────────────────────────────────────────────────
# BUILD PARAMETER TABLE (mandatory format)
# ─────────────────────────────────────────────────────────────────────────────

def build_param_table(params, all_eoq_info):
    """
    Mandatory parameter table showing all derived values:
    - Weekly holding cost (converted from annual)
    - EOQ raw and rounded
    - Supplier multiple constraints
    """
    rows = []
    for item in ITEMS_ORDER:
        p = params[item]
        wh = calc_weekly_holding(p["unit_cost"], p["annual_holding_rate"])
        eoq_raw, eoq_qty = all_eoq_info.get(item, (0, 0))
        rows.append({
            "Item": item.replace("_", " "),
            "Unit Cost (₹)": p["unit_cost"],
            "Ordering Cost (₹)": p["ordering_cost"],
            "Annual Holding Rate": f"{p['annual_holding_rate']:.0%}",
            "Weekly Holding Cost (₹)": round(wh, 4),
            "Lead Time (wks)": p["lead_time"],
            "Beginning Inventory": p["beg_inv"],
            "Safety Stock": p["safety_stock"],
            "Supplier Multiple (MOQ)": p["supplier_multiple"],
            "EOQ Raw": eoq_raw,
            "EOQ Rounded": eoq_qty,
        })
    return pd.DataFrame(rows)

# ─────────────────────────────────────────────────────────────────────────────
# BUILD COST COMPARISON TABLE (mandatory format)
# ─────────────────────────────────────────────────────────────────────────────

def build_cost_table(all_costs):
    """
    Aggregate cost comparison table across all items and techniques.
    Mandatory columns: Item, Technique, Orders Placed, Avg Inventory,
    Ordering Cost, Holding Cost, Total Relevant Cost.
    """
    rows = []
    for item in ITEMS_ORDER:
        for tech, c in all_costs.get(item, {}).items():
            rows.append({
                "Item": item.replace("_", " "),
                "Technique": tech,
                "Orders Placed": c["orders_placed"],
                "Average Inventory": c["avg_inventory"],
                "Ordering Cost (₹)": c["ordering_cost"],
                "Holding Cost (₹)": c["holding_cost"],
                "Total Relevant Cost (₹)": c["total_cost"],
            })
    return pd.DataFrame(rows)

# ─────────────────────────────────────────────────────────────────────────────
# BUSINESS INTERPRETATION GENERATOR
# ─────────────────────────────────────────────────────────────────────────────

def generate_interpretation(all_costs, params, all_ltc_decisions):
    """
    Auto-generate structured business interpretation paragraphs.
    Identifies key findings: highest inventory, ordering frequency,
    LTC performance, and practical implications.
    """
    interpretations = []

    # Highest average inventory
    max_inv_item = max(
        [(item, max(c["avg_inventory"] for c in techs.values()))
         for item, techs in all_costs.items()],
        key=lambda x: x[1]
    )
    interpretations.append(
        f"**Highest Average Inventory:** *{max_inv_item[0].replace('_', ' ')}* carries the highest "
        f"average inventory (~{max_inv_item[1]:.0f} units) across all techniques. "
        f"This is driven by its high beginning inventory and safety stock requirement, "
        f"combined with lumpy demand that prevents smooth depletion. "
        f"From a working capital perspective, this item represents the largest cash lock-up risk."
    )

    # Highest ordering frequency under L4L
    if "L4L" in list(all_costs.values())[0]:
        max_orders = max(
            [(item, techs["L4L"]["orders_placed"]) for item, techs in all_costs.items()
             if "L4L" in techs],
            key=lambda x: x[1]
        )
        interpretations.append(
            f"**Highest Ordering Frequency (L4L):** *{max_orders[0].replace('_', ' ')}* places "
            f"the most orders under Lot-for-Lot ({max_orders[1]} orders), resulting in "
            f"maximum setup cost exposure. This confirms that L4L is operationally expensive "
            f"when setup costs are high — as is the case in electronics component procurement."
        )

    # LTC vs L4L comparison
    ltc_wins = []
    ltc_loses = []
    for item, techs in all_costs.items():
        if "LTC" in techs and "L4L" in techs:
            if techs["LTC"]["total_cost"] < techs["L4L"]["total_cost"]:
                savings = round(techs["L4L"]["total_cost"] - techs["LTC"]["total_cost"], 2)
                ltc_wins.append((item, savings))
            else:
                ltc_loses.append(item)

    if ltc_wins:
        win_str = ", ".join([f"{i.replace('_',' ')} (saves ₹{s:,.0f})" for i, s in ltc_wins])
        interpretations.append(
            f"**LTC vs L4L:** LTC outperforms Lot-for-Lot for: {win_str}. "
            f"The superiority arises because these items face clustered/lumpy demand "
            f"with high inter-demand gaps (zeros between orders), making grouping highly effective. "
            f"LTC reduces order frequency without incurring prohibitive holding cost — "
            f"the classic scenario for LTC dominance: high setup cost + moderate holding rate."
        )

    if ltc_loses:
        interpretations.append(
            f"**LTC Limitations:** For {', '.join([i.replace('_',' ') for i in ltc_loses])}, "
            f"LTC does not outperform L4L. This typically occurs when the holding cost per unit "
            f"is very high (common for expensive components) — making the cost of carrying "
            f"grouped inventory outweigh the setup cost savings."
        )

    # Practical business implication
    interpretations.append(
        "**Practical Business Implication:** For the Air Purifier Control Unit assembly, "
        "procurement managers should apply LTC primarily to mid-cost, high-setup-cost components "
        "(e.g., PCB Assembly, Microcontroller) where supplier order costs are significant and "
        "holding a few extra weeks of stock is financially manageable. "
        "For very cheap, high-volume components (Capacitor Pack), EOQ or FOQ with supplier "
        "multiples is more appropriate since per-unit holding cost is negligible. "
        "L4L remains optimal only when the factory can quickly reorder at near-zero cost — "
        "rare in real electronics supply chains."
    )

    return interpretations

# ─────────────────────────────────────────────────────────────────────────────
# SCENARIO COMPARISON TABLE BUILDER
# ─────────────────────────────────────────────────────────────────────────────

def build_scenario_comparison(sweep_df):
    """
    Generate scenario comparison table from sweep results.
    Identifies business-logic explanations for each dominant technique region.
    Only uses real sweep data — no fake scenarios.
    """
    rows = []
    for _, row in sweep_df.iterrows():
        if row["Best_Technique"] == "LTC":
            reason = (
                "LTC best: high setup cost + moderate holding rate → "
                "grouping saves setup cost without excessive holding"
            )
        elif row["Best_Technique"] == "L4L":
            reason = (
                "L4L best: low setup cost → frequent ordering is cheap; "
                "no benefit from grouping"
            )
        else:
            reason = (
                "EOQ best: stable-equivalent demand at this scale → "
                "EOQ's balanced batch size minimizes total cost"
            )
        rows.append({
            "Setup Cost (₹)": row["Setup_Cost"],
            "Annual Holding Rate": f"{row['Annual_Holding_Rate']:.0%}",
            "Demand Pattern": "Lumpy / Clustered",
            "Best Technique": row["Best_Technique"],
            "LTC vs L4L Savings (₹)": row["LTC_Savings_vs_L4L"],
            "LTC vs EOQ Savings (₹)": row["LTC_Savings_vs_EOQ"],
            "Reason": reason,
        })
    return pd.DataFrame(rows)

# ─────────────────────────────────────────────────────────────────────────────
# DASHBOARD HEADER
# ─────────────────────────────────────────────────────────────────────────────

def render_header(industry, product):
    st.markdown("""
    <div style="
        background: linear-gradient(135deg, rgba(249,115,22,0.15), rgba(59,130,246,0.08));
        border: 1px solid rgba(249,115,22,0.3);
        border-radius: 16px;
        padding: 2rem 2.5rem;
        margin-bottom: 1.5rem;
    ">
        <div style="font-family: 'Syne', sans-serif; font-size: 2.2rem; font-weight: 800; color: #f97316; line-height: 1.1;">
            MRP Simulation Dashboard
        </div>
        <div style="font-size: 1rem; color: #8b949e; margin-top: 0.5rem; font-family: 'DM Mono', monospace;">
            Material Requirements Planning — Lot Sizing Technique Comparison
        </div>
        <div style="margin-top: 1rem; display: flex; gap: 1rem; flex-wrap: wrap;">
            <span style="background: rgba(249,115,22,0.15); color: #f97316; border: 1px solid #f97316; border-radius: 20px; padding: 0.25rem 0.8rem; font-size: 0.8rem; font-weight: 600;">⚡ LTC vs L4L vs EOQ</span>
            <span style="background: rgba(59,130,246,0.15); color: #3b82f6; border: 1px solid #3b82f6; border-radius: 20px; padding: 0.25rem 0.8rem; font-size: 0.8rem; font-weight: 600;">🏭 Multi-Level BOM</span>
            <span style="background: rgba(16,185,129,0.15); color: #10b981; border: 1px solid #10b981; border-radius: 20px; padding: 0.25rem 0.8rem; font-size: 0.8rem; font-weight: 600;">📊 Academic Format</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# SECTION HEADER HELPER
# ─────────────────────────────────────────────────────────────────────────────

def section(emoji, title, tag=None):
    tag_html = f'<span class="tag">{tag}</span>' if tag else ""
    st.markdown(f"""
    <div class="section-header">
        <h2>{emoji} {title}</h2>
        {tag_html}
    </div>
    """, unsafe_allow_html=True)

def source_tag(table_name):
    st.markdown(f'<div class="source-tag">📋 Source table used: <b>{table_name}</b></div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────────────────────────────────────
# MAIN APP ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def main():
    params, techniques, industry, product, s_min, s_max, s_steps = sidebar_inputs()

    # Ensure at least one technique selected
    if not techniques:
        st.warning("Please select at least one lot sizing technique in the sidebar.")
        return

    # ─── Run simulation ─────────────────────────────────────────────────────
    (all_mrp_results, all_costs, all_ltc_decisions,
     all_eoq_info, item_demands) = run_full_simulation(params, techniques)

    # Build tables
    param_df = build_param_table(params, all_eoq_info)
    cost_df = build_cost_table(all_costs)
    interpretations = generate_interpretation(all_costs, params, all_ltc_decisions)

    # Run scenario sweep on Control_Unit (Level 0 — most representative)
    sweep_ordering_range = np.linspace(s_min, s_max, s_steps).tolist()
    sweep_holding_range = [0.10, 0.20, 0.30, 0.40, 0.50]
    sweep_df = scenario_sweep(
        weeks=DEFAULT_DEMAND["week"],
        gross_req=DEFAULT_DEMAND["demand"],
        beg_inv=params["Control_Unit"]["beg_inv"],
        safety_stock=params["Control_Unit"]["safety_stock"],
        lead_time=params["Control_Unit"]["lead_time"],
        unit_cost=params["Control_Unit"]["unit_cost"],
        ordering_cost_range=sweep_ordering_range,
        holding_rate_range=sweep_holding_range,
    )
    scenario_df = build_scenario_comparison(sweep_df)

    # ─── HEADER ─────────────────────────────────────────────────────────────
    render_header(industry, product)

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 1: BUSINESS CONTEXT
    # ═══════════════════════════════════════════════════════════════════════
    section("🏭", "Business Context", "MANDATORY")

    col1, col2, col3 = st.columns([1, 1, 1])
    with col1:
        st.markdown("""
        <div class="kpi-card">
            <div class="kpi-label">Industry</div>
            <div style="font-size:1.3rem; font-weight:700; color:#3b82f6;">Consumer Electronics</div>
            <div class="kpi-sub">High-tech component assembly</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="kpi-card">
            <div class="kpi-label">Product</div>
            <div style="font-size:1.3rem; font-weight:700; color:#f97316;">Air Purifier Control Unit</div>
            <div class="kpi-sub">Multi-level BOM (3 levels)</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="kpi-card">
            <div class="kpi-label">Why This Product</div>
            <div style="font-size:1rem; font-weight:600; color:#10b981;">Multi-level BOM ✓</div>
            <div class="kpi-sub">Supplier constraints · Lumpy demand · High setup costs</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("""
    <div class="info-block">
    <b>Product Selection Rationale:</b> The Air Purifier Control Unit was selected because it exhibits
    all conditions where lot sizing decisions materially impact cost:
    (1) <b>Multi-level BOM</b> — PCB Assembly and Housing at Level 1, Microcontroller and Capacitor Pack at Level 2;
    (2) <b>Lumpy intermittent demand</b> — demand arrives in alternating-week bursts, classic LTC territory;
    (3) <b>High supplier setup costs</b> — electronic component orders carry significant procurement overhead;
    (4) <b>Supplier multiples</b> — capacitors and microcontrollers shipped in batches, requiring FOQ consideration;
    (5) <b>Varying lead times</b> — from 1 week (Capacitor Pack) to 4 weeks (Microcontroller), making order timing critical.
    </div>
    """, unsafe_allow_html=True)

    # BOM Diagram
    st.markdown("**Bill of Materials Structure**")
    bom_cols = st.columns(5)
    bom_items = [
        ("Control Unit", "L0", "#f97316"),
        ("PCB Assembly", "L1", "#3b82f6"),
        ("Housing", "L1", "#3b82f6"),
        ("Microcontroller ×2", "L2", "#10b981"),
        ("Capacitor Pack ×4", "L2", "#10b981"),
    ]
    for col, (name, level, color) in zip(bom_cols, bom_items):
        with col:
            st.markdown(f"""
            <div style="background: rgba({','.join(str(int(color.lstrip('#')[i:i+2], 16)) for i in (0,2,4))},0.15);
                        border: 1px solid {color}; border-radius: 8px; padding: 0.8rem; text-align: center;">
                <div style="font-size:0.65rem; color:{color}; text-transform:uppercase; letter-spacing:0.1em;">{level}</div>
                <div style="font-size:0.9rem; font-weight:600; color:#e6edf3; margin-top:0.2rem;">{name}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 2: KPI SUMMARY
    # ═══════════════════════════════════════════════════════════════════════
    section("📊", "KPI Summary", "ALL ITEMS")

    # Aggregate KPIs per technique
    tech_totals = {}
    for item, techs in all_costs.items():
        for tech, c in techs.items():
            if tech not in tech_totals:
                tech_totals[tech] = {"total_cost": 0, "orders": 0, "avg_inv": 0, "count": 0}
            tech_totals[tech]["total_cost"] += c["total_cost"]
            tech_totals[tech]["orders"] += c["orders_placed"]
            tech_totals[tech]["avg_inv"] += c["avg_inventory"]
            tech_totals[tech]["count"] += 1

    kpi_cols = st.columns(len(tech_totals))
    best_cost = min(v["total_cost"] for v in tech_totals.values())

    for col, (tech, vals) in zip(kpi_cols, tech_totals.items()):
        is_best = vals["total_cost"] == best_cost
        badge = "🏆 BEST" if is_best else ""
        color = COLORS.get(tech, "#888")
        with col:
            st.markdown(f"""
            <div class="kpi-card" style="border-color: {'var(--accent)' if is_best else 'var(--border)'};">
                <div class="kpi-label">{tech} {badge}</div>
                <div class="kpi-value" style="color:{color}; font-size:1.6rem;">₹{vals['total_cost']:,.0f}</div>
                <div class="kpi-sub">
                    🔄 {vals['orders']} orders · 📦 {vals['avg_inv']/vals['count']:.0f} avg inv
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 3: PARAMETER TABLE
    # ═══════════════════════════════════════════════════════════════════════
    section("⚙️", "Parameter Table", "MANDATORY")
    st.caption("Weekly holding cost derived from: (Unit Cost × Annual Rate) ÷ 52 | EOQ = √(2DS/IC)")
    st.dataframe(param_df, use_container_width=True, hide_index=True)

    csv_params = param_df.to_csv(index=False).encode()
    st.download_button("⬇️ Download Parameter Table CSV", csv_params, "parameter_table.csv", "text/csv")

    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 4: MRP TABLES
    # ═══════════════════════════════════════════════════════════════════════
    section("📋", "MRP Tables", "PER ITEM × TECHNIQUE")

    selected_item = st.selectbox("Select Component", ITEMS_ORDER,
                                 format_func=lambda x: x.replace("_", " "))

    if selected_item in all_mrp_results:
        item_techs = all_mrp_results[selected_item]

        tab_labels = list(item_techs.keys())
        if tab_labels:
            tabs = st.tabs(tab_labels)
            for tab, tech in zip(tabs, tab_labels):
                with tab:
                    rows = item_techs[tech]
                    display_df = format_mrp_df(rows, include_explanation=True)
                    st.dataframe(display_df, use_container_width=True, hide_index=True)

                    p = params[selected_item]
                    wh = calc_weekly_holding(p["unit_cost"], p["annual_holding_rate"])
                    c = all_costs[selected_item][tech]

                    m1, m2, m3, m4 = st.columns(4)
                    m1.metric("Total Cost", f"₹{c['total_cost']:,.0f}")
                    m2.metric("Orders Placed", c["orders_placed"])
                    m3.metric("Avg Inventory", f"{c['avg_inventory']:.0f} units")
                    m4.metric("Holding Cost", f"₹{c['holding_cost']:,.0f}")

                    csv_mrp = format_mrp_df(rows, include_explanation=True).to_csv(index=False).encode()
                    st.download_button(
                        f"⬇️ Download {tech} MRP CSV",
                        csv_mrp,
                        f"mrp_{selected_item}_{tech}.csv",
                        "text/csv",
                        key=f"dl_{selected_item}_{tech}"
                    )

    # LTC Decision Table
    if "LTC" in techniques and selected_item in all_ltc_decisions:
        ltc_dec = all_ltc_decisions[selected_item]
        if ltc_dec:
            st.markdown("**LTC Grouping Decision Table**")
            ltc_dec_df = pd.DataFrame(ltc_dec)
            st.dataframe(ltc_dec_df, use_container_width=True, hide_index=True)
            st.caption("Decision table shows exactly why LTC grouped or stopped grouping each set of periods.")

    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 5: GRAPHS — INVENTORY + PLANNED ORDERS
    # ═══════════════════════════════════════════════════════════════════════
    section("📈", "Inventory & Order Simulation Graphs", "ITEM-LEVEL")

    weeks = DEFAULT_DEMAND["week"]

    for item in ITEMS_ORDER:
        if item not in all_mrp_results or not all_mrp_results[item]:
            continue
        with st.expander(f"📦 {item.replace('_', ' ')} — Inventory & Orders", expanded=(item == "Control_Unit")):
            col_a, col_b = st.columns(2)
            with col_a:
                fig_inv = fig_inventory(all_mrp_results[item], item.replace("_", " "), weeks)
                st.plotly_chart(fig_inv, use_container_width=True)
                source_tag(f"MRP Table — {item} — Projected Available Balance column")
            with col_b:
                fig_po = fig_planned_orders(all_mrp_results[item], item.replace("_", " "))
                st.plotly_chart(fig_po, use_container_width=True)
                source_tag(f"MRP Table — {item} — Planned Order Receipt column")

    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 6: COST COMPARISON TABLE + GRAPH
    # ═══════════════════════════════════════════════════════════════════════
    section("💰", "Cost Comparison", "MANDATORY")

    st.dataframe(cost_df, use_container_width=True, hide_index=True)
    csv_cost = cost_df.to_csv(index=False).encode()
    st.download_button("⬇️ Download Cost Comparison CSV", csv_cost, "cost_comparison.csv", "text/csv")

    st.markdown("**Visualized Cost Breakdown per Item**")
    for item in ITEMS_ORDER:
        if item in all_costs and all_costs[item]:
            cost_item_results = all_costs[item]
            fig_cc = fig_cost_comparison(cost_item_results, item.replace("_", " "))
            st.plotly_chart(fig_cc, use_container_width=True)
            source_tag(f"Cost Comparison Table — {item} — Ordering Cost + Holding Cost columns")

            fig_of = fig_ordering_freq(cost_item_results, item.replace("_", " "))
            st.plotly_chart(fig_of, use_container_width=True)
            source_tag(f"Cost Comparison Table — {item} — Orders Placed column")
            st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 7: LTC DECISION VISUALIZATION
    # ═══════════════════════════════════════════════════════════════════════
    if "LTC" in techniques:
        section("🔍", "LTC Grouping Decision Analysis", "MANDATORY")
        st.markdown("""
        <div class="info-block">
        <b>How to read this graph:</b> The orange line shows cumulative holding cost as we add future periods
        to a grouped order. The red dashed line is the setup cost threshold. LTC groups periods together
        while the cumulative holding cost stays BELOW the setup cost — because grouping saves one ordering
        cost without incurring equivalent holding cost. Grouping STOPS the moment the line crosses the threshold.
        </div>
        """, unsafe_allow_html=True)

        for item in ITEMS_ORDER:
            p = params[item]
            ltc_dec = all_ltc_decisions.get(item, [])
            fig_ld = fig_ltc_decision(ltc_dec, p["ordering_cost"], item.replace("_", " "))
            st.plotly_chart(fig_ld, use_container_width=True)
            source_tag(f"LTC Decision Table — {item} — Incremental Holding Cost vs Setup Cost")

    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 8: SCENARIO SWEEP — WHERE LTC WINS
    # ═══════════════════════════════════════════════════════════════════════
    section("🗺️", "Scenario Sweep — When Does LTC Win?", "MANDATORY — KEY FINDING")

    st.markdown("""
    <div class="rec-block">
    <h3>🔬 Research Question</h3>
    <p style="color: #e6edf3; margin: 0;">
    Under which combination of <b>setup cost</b>, <b>holding rate</b>, and <b>demand pattern</b>
    does Least Total Cost (LTC) outperform Lot-for-Lot (L4L) and EOQ?
    The heatmap and line sweep below answer this directly from simulation data.
    </p>
    </div>
    """, unsafe_allow_html=True)

    col_h, col_l = st.columns([1.2, 1])
    with col_h:
        fig_hm = fig_scenario_heatmap(sweep_df)
        st.plotly_chart(fig_hm, use_container_width=True)
        source_tag("Scenario Sweep Table — Best Technique by Setup Cost × Holding Rate")

    with col_l:
        # Select holding rate for line sweep
        fixed_hr = st.selectbox(
            "Select Holding Rate for Line Sweep",
            sweep_holding_range,
            format_func=lambda x: f"{x:.0%}",
            index=1
        )
        fig_sl = fig_sweep_lines(sweep_df, fixed_hr)
        st.plotly_chart(fig_sl, use_container_width=True)
        source_tag("Scenario Sweep Table — Total Cost vs Setup Cost at fixed Holding Rate")

    # Scenario comparison table
    st.markdown("**Scenario Comparison Table** *(generated from real sweep data only)*")
    st.dataframe(scenario_df.head(20), use_container_width=True, hide_index=True)
    csv_sweep = sweep_df.to_csv(index=False).encode()
    st.download_button("⬇️ Download Scenario Sweep CSV", csv_sweep, "scenario_sweep.csv", "text/csv")

    # LTC conditions summary
    ltc_dominant = sweep_df[sweep_df["Best_Technique"] == "LTC"]
    l4l_dominant = sweep_df[sweep_df["Best_Technique"] == "L4L"]
    eoq_dominant = sweep_df[sweep_df["Best_Technique"] == "EOQ"]

    cols3 = st.columns(3)
    with cols3[0]:
        st.markdown(f"""
        <div class="kpi-card" style="border-color: {COLORS['LTC']};">
            <div class="kpi-label">LTC Dominates</div>
            <div class="kpi-value" style="color:{COLORS['LTC']};">{len(ltc_dominant)}</div>
            <div class="kpi-sub">of {len(sweep_df)} scenarios</div>
        </div>""", unsafe_allow_html=True)
    with cols3[1]:
        st.markdown(f"""
        <div class="kpi-card" style="border-color: {COLORS['L4L']};">
            <div class="kpi-label">L4L Dominates</div>
            <div class="kpi-value" style="color:{COLORS['L4L']};">{len(l4l_dominant)}</div>
            <div class="kpi-sub">of {len(sweep_df)} scenarios</div>
        </div>""", unsafe_allow_html=True)
    with cols3[2]:
        st.markdown(f"""
        <div class="kpi-card" style="border-color: {COLORS['EOQ']};">
            <div class="kpi-label">EOQ Dominates</div>
            <div class="kpi-value" style="color:{COLORS['EOQ']};">{len(eoq_dominant)}</div>
            <div class="kpi-sub">of {len(sweep_df)} scenarios</div>
        </div>""", unsafe_allow_html=True)

    if len(ltc_dominant) > 0:
        ltc_min_setup = ltc_dominant["Setup_Cost"].min()
        ltc_max_hr = ltc_dominant["Annual_Holding_Rate"].max()
        st.markdown(f"""
        <div class="rec-block">
        <h3>🏆 LTC Dominance Conditions (from sweep data)</h3>
        <ul style="color:#e6edf3; line-height:2;">
            <li><b>Setup Cost Threshold:</b> LTC begins outperforming when setup cost ≥ ₹{ltc_min_setup:.0f}</li>
            <li><b>Holding Rate Upper Bound:</b> LTC remains optimal up to ~{ltc_max_hr:.0%} annual holding rate</li>
            <li><b>Demand Pattern:</b> Lumpy / intermittent (alternating zero and non-zero weeks) — LTC grouping most effective here</li>
            <li><b>Industry Fit:</b> Electronics, industrial components, aerospace subassemblies — high procurement cost, moderate warehousing cost</li>
            <li><b>Why LTC beats L4L:</b> Reduces order frequency while cumulative holding cost stays below one setup cost</li>
            <li><b>Why LTC beats EOQ:</b> EOQ assumes steady demand; LTC adapts to lumpy reality by grouping only when economically justified</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 9: BUSINESS INTERPRETATION
    # ═══════════════════════════════════════════════════════════════════════
    section("💬", "Business Interpretation", "MANDATORY")

    for i, para in enumerate(interpretations):
        st.markdown(f"""
        <div class="info-block" style="margin-bottom: 0.8rem;">
        {para}
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 10: FINAL RECOMMENDATION
    # ═══════════════════════════════════════════════════════════════════════
    section("🎯", "Final Recommendation", "MANDATORY")

    best_technique_overall = min(tech_totals.items(), key=lambda x: x[1]["total_cost"])[0]

    st.markdown(f"""
    <div class="rec-block">
    <h3>📌 Recommended Strategy: <span style="color:#f97316;">{best_technique_overall}</span></h3>
    <div style="color:#e6edf3; line-height:1.9; font-size:0.92rem;">
    <p>
    Based on the full simulation across all 5 components of the Air Purifier Control Unit BOM,
    <b>{best_technique_overall}</b> delivers the lowest total relevant cost when aggregated across all levels.
    </p>
    <p>
    <b>For PCB Assembly and Microcontroller</b> (high setup cost, moderate holding rate): Apply
    <b>LTC</b> — the grouping logic reduces procurement events while holding cost remains manageable.
    LTC outperforms here because the demand is clustered (alternating zero weeks create natural
    grouping opportunities), and procurement setup costs (₹350–₹500) are well above the threshold
    where a single order saving justifies carrying grouped stock.
    </p>
    <p>
    <b>For Housing</b> (supplier multiple = 50): Apply <b>FOQ</b> — supplier MOQ constraints make
    fine-grained lot sizing irrelevant; order in supplier-minimum multiples.
    </p>
    <p>
    <b>For Capacitor Pack</b> (very low unit cost, high volume): Apply <b>EOQ or FOQ</b> —
    per-unit holding cost is negligible and supplier ships in multiples of 200; EOQ's steady-state
    batch logic is sufficient.
    </p>
    <p>
    <b>LTC conditions in this industry (Consumer Electronics):</b> LTC is the correct default for
    any component where setup cost > ₹{int(ltc_min_setup) if len(ltc_dominant) > 0 else 200}
    and annual holding rate &lt; {ltc_max_hr:.0%} and demand is intermittent.
    This covers the majority of electronic sub-component procurement scenarios.
    </p>
    </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════════
    # SECTION 11: EXPORT ALL
    # ═══════════════════════════════════════════════════════════════════════
    section("📥", "Export All Outputs", "ZIP DOWNLOAD")

    col_exp1, col_exp2 = st.columns(2)
    with col_exp1:
        zip_buf = build_export_zip(all_mrp_results, param_df, cost_df, sweep_df)
        st.download_button(
            "⬇️ Download Full ZIP (All Tables + CSVs)",
            zip_buf,
            "MRP_Simulation_Export.zip",
            "application/zip"
        )
    with col_exp2:
        st.markdown("""
        <div class="info-block">
        ZIP contains:
        <ul style="margin:0.5rem 0;">
        <li>parameter_table.csv</li>
        <li>cost_comparison.csv</li>
        <li>scenario_sweep.csv</li>
        <li>mrp_[item]_[technique].csv for all items × techniques</li>
        </ul>
        All tables include decision_explanation column per academic format.
        </div>
        """, unsafe_allow_html=True)

    # Footer
    st.markdown("""
    <div style="text-align:center; color:#30363d; font-size:0.78rem; margin-top:3rem; font-family:'DM Mono',monospace;">
    MRP Simulation Dashboard · LTC vs L4L vs EOQ · Academic & Business Report Format · Built with Streamlit + Plotly
    </div>
    """, unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    main()
