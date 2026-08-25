"""
Builds dashboard.html from model_output.json — a self-contained landed-cost
and supplier-variance dashboard: KPI tiles, the monthly actual-vs-standard
trend (freight spike + tariff step-up both visible), the variance component
breakdown, rollups by category/supplier/country of origin, the tariff
step-up before/after comparison, and the dual-source re-sourcing scenarios.

Usage: python3 build_dashboard.py
Reads: model_output.json
Writes: dashboard.html
"""
import json

with open("model_output.json") as f:
    M = json.load(f)

summary = M["summary"]
components = M["component_totals"]
part_rollup = M["part_rollup"]
category_rollup = M["category_rollup"]
supplier_rollup = M["supplier_rollup"]
country_rollup = M["country_rollup"]
monthly = M["monthly_trend"]
tariff = M["tariff_impact"]
sourcing = M["sourcing_scenarios"]
top_unfav = M["top_unfavorable_parts"]
top_fav = M["top_favorable_parts"]

# Palette: dataviz skill reference instance, validated adjacent-pairlist (stacks/bars/lines).
SLOTS_LIGHT = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]
SLOTS_DARK = ["#3987e5", "#d95926", "#199e70", "#c98500", "#d55181", "#008300"]
UNFAV_LIGHT, FAV_LIGHT = "#e34948", "#2a78d6"
UNFAV_DARK, FAV_DARK = "#e66767", "#3987e5"

COMPONENT_LABELS = [
    ("ppv", "Purchase price variance"),
    ("freight_variance", "Freight variance"),
    ("duty_variance", "Duty variance"),
    ("tariff_variance", "Tariff variance"),
    ("brokerage_variance", "Brokerage variance"),
    ("subcontract_variance", "Subcontracting variance"),
]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def money(x, dp=0):
    if x is None:
        return "-"
    sign = "-" if x < 0 else ""
    return f"{sign}${abs(x):,.{dp}f}"


def moneyk(x):
    return f"${x/1e3:,.0f}K" if abs(x) < 1e6 else f"${x/1e6:,.2f}M"


def pct(x, dp=1):
    return f"{x:.{dp}f}%"


def tile(label, value, sub):
    return f"""
      <div class="tile">
        <div class="tile-label">{esc(label)}</div>
        <div class="tile-value">{esc(value)}</div>
        <div class="tile-sub">{esc(sub)}</div>
      </div>"""


def signed_bar_row(label, value, max_abs, sub=""):
    unfav = value > 0
    width = max(abs(value) / max_abs * 100, 0.8) if max_abs else 0.8
    color = "var(--unfav)" if unfav else "var(--fav)"
    sub_html = f'<span class="row-sub">{esc(sub)}</span>' if sub else ""
    return f"""
        <div class="row" tabindex="0" data-tip="{esc(label)} — {esc(money(value))}{(' · ' + esc(sub)) if sub else ''}">
          <div class="row-label">{esc(label)}</div>
          <div class="row-track">
            <div class="row-fill" style="width:{width:.2f}%;background:{color}"></div>
          </div>
          <div class="row-value">{money(value)}{sub_html}</div>
        </div>"""


def plain_bar_row(label, value, max_val, color_var="var(--series-1)", sub="", fmt=None):
    fmt = fmt or (lambda v: money(v))
    width = max(value / max_val * 100, 0.8) if max_val else 0.8
    sub_html = f'<span class="row-sub">{esc(sub)}</span>' if sub else ""
    return f"""
        <div class="row" tabindex="0" data-tip="{esc(label)} — {esc(fmt(value))}{(' · ' + esc(sub)) if sub else ''}">
          <div class="row-label">{esc(label)}</div>
          <div class="row-track">
            <div class="row-fill" style="width:{width:.2f}%;background:{color_var}"></div>
          </div>
          <div class="row-value">{fmt(value)}{sub_html}</div>
        </div>"""


def card(title, note, body, wide=False):
    return f"""
      <section class="card{' wide' if wide else ''}">
        <h2>{esc(title)}</h2>
        <p class="note">{esc(note)}</p>
        {body}
      </section>"""


def table(caption, headers, rows):
    head = "".join(f"<th>{esc(h)}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{esc(c)}</td>" for c in r) + "</tr>" for r in rows)
    return f"<table><caption>{esc(caption)}</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


# ---------------------------------------------------------------------------
# KPI tiles
# ---------------------------------------------------------------------------
total_savings_opportunity = sum(s["best_case_savings_vs_actual"] for s in sourcing)
tiles = "".join([
    tile("Total actual landed cost", moneyk(summary["total_actual_cost"]), f"{summary['transaction_count']} PO lines, FY2025"),
    tile("Total standard cost", moneyk(summary["total_standard_cost"]), f"{summary['total_quantity']:,.0f} units"),
    tile("Total unfavorable variance", moneyk(summary["total_variance"]), f"{pct(summary['variance_pct'])} of standard"),
    tile("Tariff variance", moneyk(components["tariff_variance"]), f"{pct(100*components['tariff_variance']/summary['total_variance'])} of total variance"),
    tile("Purchase price variance", moneyk(components["ppv"]), f"{pct(100*components['ppv']/summary['total_variance'])} of total variance"),
    tile("Re-sourcing savings opportunity", moneyk(total_savings_opportunity), f"across {len(sourcing)} dual-sourced parts"),
])

# ---------------------------------------------------------------------------
# Monthly trend — actual vs standard cost, line chart
# ---------------------------------------------------------------------------
W, HGT = 900, 300
PAD_L, PAD_R, PAD_T, PAD_B = 60, 16, 16, 34
n = len(monthly)
act_vals = [m["actual_cost"] for m in monthly]
std_vals = [m["standard_cost"] for m in monthly]
lo, hi = 0, max(act_vals) * 1.10


def hx(i):
    return PAD_L + i * (W - PAD_L - PAD_R) / (n - 1)


def hy(v):
    return PAD_T + (hi - v) / (hi - lo) * (HGT - PAD_T - PAD_B)


act_points = " ".join(f"{hx(i):.1f},{hy(v):.1f}" for i, v in enumerate(act_vals))
std_points = " ".join(f"{hx(i):.1f},{hy(v):.1f}" for i, v in enumerate(std_vals))
gridlines, ticks = "", ""
for g in range(4):
    v = lo + (hi - lo) * g / 3
    y = hy(v)
    gridlines += f'<line x1="{PAD_L}" y1="{y:.1f}" x2="{W-PAD_R}" y2="{y:.1f}" class="grid"/>'
    ticks += f'<text x="{PAD_L-8}" y="{y+4:.1f}" class="tick" text-anchor="end">{moneyk(v)}</text>'
xlabels, hits, markers = "", "", ""
month_labels = [m["month"] for m in monthly]
for i, (mlabel, av, sv) in enumerate(zip(month_labels, act_vals, std_vals)):
    x = hx(i)
    xlabels += f'<text x="{x:.1f}" y="{HGT-14}" class="tick" text-anchor="middle">{mlabel[5:]}</text>'
    hits += (f'<rect x="{x-16:.1f}" y="{PAD_T}" width="32" height="{HGT-PAD_T-PAD_B}" class="hit" data-x="{x:.1f}" '
             f'data-tip="{mlabel} — Actual {money(av)} vs Standard {money(sv)}"/>')
# tariff step-up shading: month index 6 (2025-07) onward
stepup_x = hx(6) - (hx(1) - hx(0)) / 2
freight_x1 = hx(7) - (hx(1) - hx(0)) / 2
freight_x2 = hx(8) + (hx(1) - hx(0)) / 2
trend_chart = f"""
        <svg viewBox="0 0 {W} {HGT}" class="linechart" role="img"
             aria-label="Monthly actual versus standard landed cost, FY2025">
          {gridlines}
          <rect x="{stepup_x:.1f}" y="{PAD_T}" width="{W-PAD_R-stepup_x:.1f}" height="{HGT-PAD_T-PAD_B}" class="period-shade"/>
          <rect x="{freight_x1:.1f}" y="{PAD_T}" width="{freight_x2-freight_x1:.1f}" height="{HGT-PAD_T-PAD_B}" class="freight-shade"/>
          <line x1="{PAD_L}" y1="{HGT-PAD_B}" x2="{W-PAD_R}" y2="{HGT-PAD_B}" class="axis"/>
          {ticks}{xlabels}
          <polyline points="{std_points}" class="series-std"/>
          <polyline points="{act_points}" class="series"/>
          <line class="crosshair" x1="0" y1="{PAD_T}" x2="0" y2="{HGT-PAD_B}" style="opacity:0"/>
          {hits}
        </svg>
        <div class="legend-row">
          <span class="legend-item"><span class="swatch" style="background:var(--series-1)"></span>Actual landed cost</span>
          <span class="legend-item"><span class="swatch-line" style="background:var(--muted)"></span>Standard cost</span>
          <span class="legend-item"><span class="swatch" style="background:var(--period-shade-solid)"></span>Tariff step-up (Jul 2025+)</span>
          <span class="legend-item"><span class="swatch" style="background:var(--freight-shade-solid)"></span>Ocean freight spike (Aug-Sep)</span>
        </div>"""

# ---------------------------------------------------------------------------
# Variance component breakdown
# ---------------------------------------------------------------------------
comp_max = max(abs(components[k]) for k, _ in COMPONENT_LABELS)
comp_rows = "".join(
    signed_bar_row(label, components[k], comp_max, sub=pct(100 * components[k] / summary["total_variance"]) + " of total variance")
    for k, label in COMPONENT_LABELS
)

# ---------------------------------------------------------------------------
# By category / supplier / country
# ---------------------------------------------------------------------------
cat_max = max(abs(c["variance"]) for c in category_rollup)
cat_rows = "".join(
    signed_bar_row(c["category"], c["variance"], cat_max, sub=f"{pct(c['variance_pct'])} of {c['category']} standard cost")
    for c in category_rollup
)

country_max = max(abs(c["variance"]) for c in country_rollup)
country_rows = "".join(
    signed_bar_row(c["country"], c["variance"], country_max, sub=f"{pct(c['variance_pct'])} · {money(c['actual_cost'])} actual spend")
    for c in country_rollup
)

sup_sorted = sorted(supplier_rollup, key=lambda s: s["variance"], reverse=True)
sup_max = max(abs(s["variance"]) for s in sup_sorted)
sup_rows = "".join(
    signed_bar_row(f"{s['supplier_name']} ({s['country']})", s["variance"], sup_max, sub=f"{s['transactions']} POs")
    for s in sup_sorted
)

# ---------------------------------------------------------------------------
# Top unfavorable / favorable parts
# ---------------------------------------------------------------------------
part_max = max(abs(p["variance"]) for p in (top_unfav + top_fav))
top_part_rows = "".join(
    signed_bar_row(f"{p['part_id']} · {p['part_name']}", p["variance"], part_max, sub=f"{pct(p['variance_pct'])} · {p['category']}")
    for p in top_unfav
) + "".join(
    signed_bar_row(f"{p['part_id']} · {p['part_name']}", p["variance"], part_max, sub=f"{pct(p['variance_pct'])} · {p['category']}")
    for p in top_fav
)

# ---------------------------------------------------------------------------
# Tariff step-up comparison
# ---------------------------------------------------------------------------
tariff_max = max(tariff["tariff_dollars_before"], tariff["tariff_dollars_after"])
tariff_rows = (
    plain_bar_row(f"Before (thru Jun 2025) — avg rate {pct(100*tariff['avg_tariff_rate_before'])}",
                   tariff["tariff_dollars_before"], tariff_max, "var(--muted)", sub=f"{tariff['china_transactions_before']} PO lines")
    + plain_bar_row(f"After (Jul 2025+) — avg rate {pct(100*tariff['avg_tariff_rate_after'])}",
                     tariff["tariff_dollars_after"], tariff_max, "var(--unfav)", sub=f"{tariff['china_transactions_after']} PO lines")
)

# ---------------------------------------------------------------------------
# Sourcing scenarios
# ---------------------------------------------------------------------------
src_sorted = sorted(sourcing, key=lambda s: s["best_case_savings_vs_actual"], reverse=True)[:12]
src_max = max(s["best_case_savings_vs_actual"] for s in src_sorted)
src_rows = "".join(
    plain_bar_row(f"{s['part_id']} · {s['part_name']}", s["best_case_savings_vs_actual"], src_max, "var(--fav)",
                   sub=f"Cheaper source: {s['cheaper_source']} · {money(s['avg_primary_landed_cost'],2)} vs {money(s['avg_alt_landed_cost'],2)}/unit")
    for s in src_sorted
)

# ---------------------------------------------------------------------------
# Data tables (accessibility fallback)
# ---------------------------------------------------------------------------
tables = "".join([
    table("Variance by part", ["Part ID", "Part name", "Category", "Actual cost", "Standard cost", "Variance", "Variance %"],
          [(p["part_id"], p["part_name"], p["category"], money(p["actual_cost"]), money(p["standard_cost"]),
            money(p["variance"]), pct(p["variance_pct"])) for p in part_rollup]),
    table("Variance by category", ["Category", "Actual cost", "Standard cost", "Variance", "Variance %"],
          [(c["category"], money(c["actual_cost"]), money(c["standard_cost"]), money(c["variance"]), pct(c["variance_pct"]))
           for c in category_rollup]),
    table("Variance by supplier", ["Supplier", "Country", "Actual cost", "Standard cost", "Variance", "Variance %", "PO lines"],
          [(s["supplier_name"], s["country"], money(s["actual_cost"]), money(s["standard_cost"]), money(s["variance"]),
            pct(s["variance_pct"]), s["transactions"]) for s in sup_sorted]),
    table("Variance by country of origin", ["Country", "Actual cost", "Standard cost", "Variance", "Variance %", "Tariff variance"],
          [(c["country"], money(c["actual_cost"]), money(c["standard_cost"]), money(c["variance"]),
            pct(c["variance_pct"]), money(c["tariff_variance"])) for c in country_rollup]),
    table("Monthly trend", ["Month", "Actual cost", "Standard cost", "Variance", "Tariff variance", "Freight variance"],
          [(m["month"], money(m["actual_cost"]), money(m["standard_cost"]), money(m["variance"]),
            money(m["tariff_variance"]), money(m["freight_variance"])) for m in monthly]),
    table("Sourcing scenarios — dual-sourced parts", ["Part ID", "Part name", "Primary", "Alternate",
          "Avg primary $/unit", "Avg alt $/unit", "Cheaper source", "Best-case savings"],
          [(s["part_id"], s["part_name"], s["primary_supplier"], s["alt_supplier"], money(s["avg_primary_landed_cost"], 2),
            money(s["avg_alt_landed_cost"], 2), s["cheaper_source"], money(s["best_case_savings_vs_actual"])) for s in src_sorted]),
])

funnel_vars_light = "".join(f"  --series-{i+1}: {c};\n" for i, c in enumerate(SLOTS_LIGHT))
funnel_vars_dark = "".join(f"  --series-{i+1}: {c};\n" for i, c in enumerate(SLOTS_DARK))

html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Manufacturing Landed Cost & Supplier Variance — Dashboard</title>
<style>
:root {{
  color-scheme: light;
  --page: #f9f9f7;
  --surface-1: #fcfcfb;
  --text-primary: #0b0b0b;
  --text-secondary: #52514e;
  --muted: #898781;
  --grid: #e1e0d9;
  --axis: #c3c2b7;
  --border: rgba(11,11,11,0.10);
  --track: rgba(11,11,11,0.05);
  --unfav: {UNFAV_LIGHT};
  --fav: {FAV_LIGHT};
  --period-shade: rgba(227,73,72,0.08);
  --period-shade-solid: rgba(227,73,72,0.35);
  --freight-shade: rgba(237,161,0,0.14);
  --freight-shade-solid: rgba(237,161,0,0.55);
{funnel_vars_light}}}
@media (prefers-color-scheme: dark) {{
  :root:where(:not([data-theme="light"])) {{
    color-scheme: dark;
    --page: #0d0d0d;
    --surface-1: #1a1a19;
    --text-primary: #ffffff;
    --text-secondary: #c3c2b7;
    --muted: #898781;
    --grid: #2c2c2a;
    --axis: #383835;
    --border: rgba(255,255,255,0.10);
    --track: rgba(255,255,255,0.07);
    --unfav: {UNFAV_DARK};
    --fav: {FAV_DARK};
    --period-shade: rgba(230,103,103,0.12);
    --period-shade-solid: rgba(230,103,103,0.45);
    --freight-shade: rgba(201,133,0,0.18);
    --freight-shade-solid: rgba(201,133,0,0.6);
{funnel_vars_dark}  }}
}}
:root[data-theme="dark"] {{
  color-scheme: dark;
  --page: #0d0d0d;
  --surface-1: #1a1a19;
  --text-primary: #ffffff;
  --text-secondary: #c3c2b7;
  --muted: #898781;
  --grid: #2c2c2a;
  --axis: #383835;
  --border: rgba(255,255,255,0.10);
  --track: rgba(255,255,255,0.07);
  --unfav: {UNFAV_DARK};
  --fav: {FAV_DARK};
  --period-shade: rgba(230,103,103,0.12);
  --period-shade-solid: rgba(230,103,103,0.45);
  --freight-shade: rgba(201,133,0,0.18);
  --freight-shade-solid: rgba(201,133,0,0.6);
{funnel_vars_dark}}}

* {{ box-sizing: border-box; }}
body {{
  margin: 0; padding: 32px 20px 56px;
  background: var(--page); color: var(--text-primary);
  font-family: system-ui, -apple-system, "Segoe UI", sans-serif;
  font-size: 14px; line-height: 1.5;
}}
.wrap {{ max-width: 1160px; margin: 0 auto; }}
header {{ margin-bottom: 24px; }}
h1 {{ font-size: 23px; margin: 0 0 6px; letter-spacing: -0.01em; }}
.sub {{ color: var(--text-secondary); margin: 0; max-width: 86ch; }}
.banner {{
  margin: 16px 0 0; padding: 10px 14px; border-radius: 8px;
  border: 1px solid var(--border); background: var(--surface-1);
  color: var(--text-secondary); font-size: 13px;
}}
.tiles {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: 12px; margin: 20px 0; }}
.tile {{ background: var(--surface-1); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }}
.tile-label {{ color: var(--text-secondary); font-size: 12px; text-transform: uppercase; letter-spacing: 0.04em; }}
.tile-value {{ font-size: 24px; font-weight: 600; letter-spacing: -0.02em; margin: 4px 0 2px; font-variant-numeric: tabular-nums; }}
.tile-sub {{ color: var(--muted); font-size: 12px; }}
.grid-2 {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(440px, 1fr)); gap: 16px; }}
.card {{ background: var(--surface-1); border: 1px solid var(--border); border-radius: 10px; padding: 18px 20px 20px; margin-bottom: 16px; }}
.card h2 {{ font-size: 15px; margin: 0 0 2px; }}
.note {{ color: var(--text-secondary); font-size: 12.5px; margin: 0 0 14px; }}
.bars {{ display: flex; flex-direction: column; gap: 8px; }}
.row {{ display: grid; grid-template-columns: 260px 1fr 170px; align-items: center; gap: 10px; border-radius: 6px; outline: none; }}
.row:hover, .row:focus-visible {{ background: var(--track); }}
.row-label {{ color: var(--text-secondary); font-size: 12.5px; }}
.row-track {{ background: var(--track); border-radius: 0 4px 4px 0; height: 16px; }}
.row-fill {{ height: 16px; border-radius: 0 4px 4px 0; min-width: 3px; }}
.row-value {{ font-size: 13px; font-weight: 600; font-variant-numeric: tabular-nums; text-align: right; }}
.row-sub {{ display: block; font-weight: 400; color: var(--muted); font-size: 11.5px; }}
.linechart {{ width: 100%; height: auto; overflow: visible; }}
.grid {{ stroke: var(--grid); stroke-width: 1; }}
.axis {{ stroke: var(--axis); stroke-width: 1; }}
.tick {{ fill: var(--muted); font-size: 11px; font-variant-numeric: tabular-nums; }}
.series {{ fill: none; stroke: var(--series-1); stroke-width: 2.5; stroke-linejoin: round; stroke-linecap: round; }}
.series-std {{ fill: none; stroke: var(--muted); stroke-width: 2; stroke-dasharray: 5 4; stroke-linejoin: round; stroke-linecap: round; }}
.period-shade {{ fill: var(--period-shade); }}
.freight-shade {{ fill: var(--freight-shade); }}
.crosshair {{ stroke: var(--axis); stroke-width: 1; stroke-dasharray: 3 3; }}
.hit {{ fill: transparent; }}
.legend-row {{ display: flex; gap: 18px; margin-top: 10px; flex-wrap: wrap; }}
.legend-item {{ display: inline-flex; align-items: center; gap: 6px; color: var(--text-secondary); font-size: 12.5px; }}
.swatch {{ width: 10px; height: 10px; border-radius: 2px; display: inline-block; }}
.swatch-line {{ width: 14px; height: 2px; display: inline-block; }}
details {{ margin-top: 8px; }}
summary {{ cursor: pointer; color: var(--text-secondary); font-size: 13px; padding: 6px 0; }}
table {{ border-collapse: collapse; width: 100%; margin: 12px 0 22px; font-size: 12.5px; }}
caption {{ text-align: left; color: var(--text-secondary); font-weight: 600; padding: 6px 0; }}
th, td {{ text-align: right; padding: 6px 10px; border-bottom: 1px solid var(--grid); font-variant-numeric: tabular-nums; }}
th:first-child, td:first-child {{ text-align: left; font-variant-numeric: normal; }}
th {{ color: var(--muted); font-weight: 500; }}
.callout {{ margin-top: 10px; padding: 10px 12px; border-radius: 8px; background: var(--track); color: var(--text-secondary); font-size: 12.5px; }}
.callout strong {{ color: var(--text-primary); }}
footer {{ color: var(--muted); font-size: 12px; margin-top: 24px; }}
#tip {{
  position: fixed; pointer-events: none; opacity: 0; transition: opacity .1s;
  background: var(--text-primary); color: var(--surface-1);
  padding: 6px 9px; border-radius: 6px; font-size: 12px; white-space: nowrap; z-index: 10;
}}
@media (max-width: 640px) {{ .row {{ grid-template-columns: 150px 1fr 110px; }} }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Manufacturing Landed Cost & Supplier Variance</h1>
    <p class="sub">{summary['transaction_count']} purchase transactions across 20 parts and 10 suppliers in 6 countries,
      FY2025. Standard-vs-actual landed cost (purchase price + freight + duty + tariff + brokerage + subcontracting),
      decomposed into purchase-price, freight, duty, tariff, brokerage, and subcontracting variance, plus a
      before/after read on the modeled mid-year tariff step-up and dual-source re-pricing scenarios.</p>
    <p class="banner"><strong>Synthetic data.</strong> Generated by <code>generate_data.py</code> for portfolio
      purposes — the tariff-escalation story (7.5% -&gt; 25% on China-origin parts, effective 2025-07-01) is loosely
      modeled on the real 2018-2019 Section 301 tariff actions to make the variance drivers realistic, but no rate,
      date, or dollar figure here is sourced from an actual company's records. The point is the landed-cost and
      variance calculation method, not a discovered result.</p>
  </header>

  <div class="tiles">{tiles}</div>

  {card("Monthly trend — actual vs. standard landed cost", "Actual cost tracks standard closely in H1, then diverges after the tariff step-up (red) and through the ocean-freight rate spike (amber).", trend_chart)}

  {card("Variance decomposition", "Total FY2025 variance broken into its six components. Tariff variance alone is the largest driver.", f'<div class="bars">{comp_rows}</div><div class="legend-row"><span class="legend-item"><span class="swatch" style="background:var(--unfav)"></span>Unfavorable</span><span class="legend-item"><span class="swatch" style="background:var(--fav)"></span>Favorable</span></div>')}

  <div class="grid-2">
    {card("Variance by category", "Machined Components, Electronic Assemblies, Fasteners & Hardware.", f'<div class="bars">{cat_rows}</div>')}
    {card("Variance by country of origin", "China-origin parts carry the tariff exposure; every other country of origin is net favorable.", f'<div class="bars">{country_rows}</div>')}
  </div>

  {card("Variance by supplier", "All 10 suppliers, ranked by total dollar variance.", f'<div class="bars">{sup_rows}</div>')}

  {card("Largest and smallest variances by part", "The 5 largest unfavorable variances, then the 5 smallest — every one of the 20 parts still runs net unfavorable, since even the alt-sourced volume sits alongside a China-origin primary supplier.", f'<div class="bars">{top_part_rows}</div>')}

  {card("Tariff step-up impact — China-origin parts", f"Before vs. on/after the modeled {'2025-07-01'} step-up from {pct(100*tariff['avg_tariff_rate_before'])} to {pct(100*tariff['avg_tariff_rate_after'])}.", f'<div class="bars">{tariff_rows}</div><div class="callout"><strong>{money(tariff["tariff_variance_after"])}</strong> of the {money(tariff["tariff_variance_before"]+tariff["tariff_variance_after"])} total tariff variance occurred after the step-up, on roughly the same transaction volume ({tariff["china_transactions_after"]} vs {tariff["china_transactions_before"]} PO lines).</div>')}

  {card("Sourcing scenarios — dual-sourced parts", "For each part with a qualified alternate supplier: quantity-weighted average landed cost by source, and the best-case savings from switching 100% of volume to the cheaper one.", f'<div class="bars">{src_rows}</div><div class="callout">Switching every dual-sourced part fully to its cheaper qualified supplier would have saved an estimated <strong>{money(total_savings_opportunity)}</strong> against FY2025 actuals — a should-cost / re-sourcing case, not a guaranteed result (it assumes the alternate could absorb 100% of volume at its observed average price).</div>')}

  <section class="card">
    <h2>Data tables</h2>
    <p class="note">Every chart above, as text.</p>
    <details><summary>Show all figures</summary>{tables}</details>
  </section>

  <footer>Built from <code>model_output.json</code> by <code>build_dashboard.py</code> · underlying calculations
    in <code>calculations.py</code> · full transaction-level model in <code>Landed_Cost_Variance_Model.xlsx</code>.</footer>
</div>
<div id="tip" role="status"></div>
<script>
(function () {{
  var tip = document.getElementById('tip');
  function show(e, text) {{
    tip.textContent = text;
    tip.style.opacity = '1';
    var x = e.clientX + 14, y = e.clientY + 14;
    var r = tip.getBoundingClientRect();
    if (x + r.width > window.innerWidth - 8) x = e.clientX - r.width - 14;
    if (y + r.height > window.innerHeight - 8) y = e.clientY - r.height - 14;
    tip.style.left = x + 'px';
    tip.style.top = y + 'px';
  }}
  function hide() {{ tip.style.opacity = '0'; }}

  document.querySelectorAll('[data-tip]').forEach(function (el) {{
    el.addEventListener('mousemove', function (e) {{ show(e, el.getAttribute('data-tip')); }});
    el.addEventListener('mouseleave', hide);
    el.addEventListener('focus', function () {{
      var b = el.getBoundingClientRect();
      show({{ clientX: b.left + b.width / 2, clientY: b.top }}, el.getAttribute('data-tip'));
    }});
    el.addEventListener('blur', hide);
  }});

  document.querySelectorAll('.linechart').forEach(function (svg) {{
    var cross = svg.querySelector('.crosshair');
    if (!cross) return;
    svg.querySelectorAll('.hit[data-x]').forEach(function (h) {{
      h.addEventListener('mouseenter', function () {{
        var x = h.getAttribute('data-x');
        cross.setAttribute('x1', x); cross.setAttribute('x2', x);
        cross.style.opacity = '1';
      }});
    }});
    svg.addEventListener('mouseleave', function () {{ cross.style.opacity = '0'; }});
  }});
}})();
</script>
</body>
</html>
"""

with open("dashboard.html", "w") as f:
    f.write(html)

print("Wrote dashboard.html")
