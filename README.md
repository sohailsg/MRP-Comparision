# MRP Simulation Dashboard
## LTC vs L4L vs EOQ — Lot Sizing Technique Comparison

### Quick Start
```bash
pip install -r requirements.txt
streamlit run app.py
```

---

## What This Tool Does

A full **Material Requirements Planning (MRP) simulation dashboard** built for academic report submission and business presentation.

**Primary Research Question:** Under what conditions does **Least Total Cost (LTC)** outperform Lot-for-Lot (L4L) and Economic Order Quantity (EOQ)?

---

## Product & BOM

**Industry:** Consumer Electronics Manufacturing  
**Product:** Air Purifier Control Unit

```
Control Unit (Level 0)
├── PCB Assembly (Level 1)  [qty: 1]
│   ├── Microcontroller (Level 2)  [qty: 2 per PCB]
│   └── Capacitor Pack (Level 2)  [qty: 4 per PCB]
└── Housing (Level 1)  [qty: 1]
```

**Why this product?**
- Multi-level BOM (3 levels)
- Lumpy / intermittent demand (alternating-week pattern)
- High procurement setup costs (electronics sourcing)
- Supplier minimum order quantities (MOQ) for components
- Lead times range from 1–4 weeks across components

---

## Lot Sizing Techniques Compared

| Technique | Logic | Best When |
|-----------|-------|-----------|
| **L4L** (Lot-for-Lot) | Order exactly net requirement each period | Low setup cost, just-in-time supply |
| **LTC** (Least Total Cost) | Group future periods until holding ≥ setup cost | High setup cost + clustered demand |
| **EOQ** (Economic Order Quantity) | Fixed batch from √(2DS/IC) formula | Stable/continuous demand |
| **FOQ** (Fixed Order Quantity) | Order in supplier multiples (MOQ) | Supplier-imposed batch constraints |

---

## LTC Dominance Conditions (Key Finding)

LTC outperforms L4L and EOQ when:

1. **Setup cost is HIGH** (≥ ₹200 in demo data) — reduces order frequency saves real money
2. **Holding rate is MODERATE** (< 40% annually) — carrying grouped stock isn't prohibitively expensive  
3. **Demand is LUMPY / CLUSTERED** — zero weeks between demand spikes create grouping opportunities
4. **Lead times are MODERATE** (2–4 weeks) — enough time to plan grouped releases

**Industries where LTC shines:**
- Electronic component procurement (PCBs, ICs, modules)
- Industrial pump and valve assemblies
- Aerospace subassemblies
- Pharmaceutical active ingredient procurement

---

## Dashboard Sections

| Section | Content |
|---------|---------|
| **Business Context** | Industry, product, BOM diagram, rationale |
| **KPI Summary** | Total cost / orders / avg inventory per technique |
| **Parameter Table** | All derived values (weekly holding, EOQ, etc.) |
| **MRP Tables** | Full academic-format MRP table per item × technique |
| **Inventory Graphs** | PAB over time per technique per item |
| **Cost Comparison** | Stacked bar: ordering vs holding cost |
| **LTC Decision Graph** | Cumulative holding vs setup threshold |
| **Scenario Sweep** | Heatmap + line sweep: when does LTC win? |
| **Business Interpretation** | Auto-generated text paragraphs |
| **Final Recommendation** | Item-by-item technique recommendation |
| **Export** | ZIP with all CSVs |

---

## MRP Table Format (Academic Standard)

Every MRP table contains:

| Week | Gross Requirement | Scheduled Receipt | Projected Available Balance | Net Requirement | Planned Order Receipt | Planned Order Release |
|------|-------------------|-------------------|-----------------------------|-----------------|----------------------|----------------------|

Plus `decision_explanation` column in CSV export.

**Key formulas:**
- **Net Requirement** = max(0, Safety Stock − (PAB_prev + SR − GR))
- **PAB** = PAB_prev + SR + POR − GR
- **Weekly Holding Cost** = (Unit Cost × Annual Rate) ÷ 52
- **EOQ** = √(2 × Annual Demand × Setup Cost / (Unit Cost × Annual Rate))
- **LTC Group** = add future period if cumulative holding < setup cost

---

## Cost Formula Reference

| Cost | Formula |
|------|---------|
| Ordering Cost | Orders Placed × Setup Cost per Order |
| Holding Cost | Σ(PAB_t × Weekly Holding Cost) |
| Total Relevant Cost | Ordering Cost + Holding Cost |
| Average Inventory | Mean(PAB) across all weeks |

---

## Files Generated

- `app.py` — Main Streamlit dashboard
- `requirements.txt` — Python dependencies

**CSV Exports (via dashboard ZIP download):**
- `parameter_table.csv`
- `cost_comparison.csv`
- `scenario_sweep.csv`
- `mrp_[item]_[technique].csv` × 20 tables (5 items × 4 techniques)

---

## Sidebar Controls

- **Industry / Product selector** — context switching
- **Per-item parameters** — unit cost, ordering cost, holding rate, lead time, safety stock, MOQ
- **Technique selection** — choose which to compare
- **Scenario sweep range** — control setup cost sweep bounds

All changes update the simulation and graphs live (Streamlit re-runs on change).

---

## Academic Citations

This tool implements MRP methodology as described in:
- *Production and Operations Management* (Chase, Aquilano, Jacobs)
- *Operations Management* (Heizer, Render)
- LTC technique: Berry (1972), "Lot Sizing Procedures for Requirements Planning Systems"
