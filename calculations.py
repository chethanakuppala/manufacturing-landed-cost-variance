"""
Landed-cost & supplier-variance calculation engine.

Reads parts.csv, suppliers.csv, purchase_transactions.csv and produces:
  - variance_detail.csv   : one row per transaction, with the full variance
                            decomposition (PPV, freight, duty, tariff,
                            brokerage, subcontracting) at both per-unit and
                            extended ($, x quantity) levels
  - model_output.json     : aggregated metrics consumed by the Excel model,
                             dashboard, and written analysis

Variance convention: variance = actual - standard. Positive = unfavorable
(actual cost exceeded standard); negative = favorable.
"""

import csv
import json
from collections import defaultdict

PARTS_CSV = "parts.csv"
SUPPLIERS_CSV = "suppliers.csv"
TXN_CSV = "purchase_transactions.csv"


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def as_bool(s):
    return str(s).strip().lower() in ("true", "1", "yes")


def as_float(s, default=0.0):
    try:
        return float(s)
    except (TypeError, ValueError):
        return default


def load():
    parts = {p["part_id"]: p for p in read_csv(PARTS_CSV)}
    suppliers = {s["supplier_id"]: s for s in read_csv(SUPPLIERS_CSV)}
    txns = read_csv(TXN_CSV)
    return parts, suppliers, txns


def compute_variance_detail(parts, txns):
    detail = []
    for t in txns:
        part = parts[t["part_id"]]
        qty = as_float(t["quantity"])

        std_price = as_float(part["standard_purchase_price"])
        std_freight = as_float(part["standard_freight_per_unit"])
        std_duty = as_float(part["standard_duty_per_unit"])
        std_tariff = as_float(part["standard_tariff_per_unit"])
        std_brokerage = as_float(part["standard_brokerage_per_unit"])
        std_sub = as_float(part["standard_subcontract_per_unit"])
        std_landed = as_float(part["standard_landed_cost"])

        act_price = as_float(t["actual_unit_price"])
        act_freight = as_float(t["actual_freight_per_unit"])
        act_duty = as_float(t["actual_duty_per_unit"])
        act_tariff = as_float(t["actual_tariff_per_unit"])
        act_brokerage = as_float(t["actual_brokerage_per_unit"])
        act_sub = as_float(t["actual_subcontract_per_unit"])
        act_landed = as_float(t["actual_landed_cost_per_unit"])

        ppv_unit = act_price - std_price
        freight_var_unit = act_freight - std_freight
        duty_var_unit = act_duty - std_duty
        tariff_var_unit = act_tariff - std_tariff
        brokerage_var_unit = act_brokerage - std_brokerage
        subcontract_var_unit = act_sub - std_sub
        total_var_unit = act_landed - std_landed

        row = dict(t)
        row.update(dict(
            standard_landed_cost=std_landed,
            ppv_per_unit=round(ppv_unit, 4),
            freight_variance_per_unit=round(freight_var_unit, 4),
            duty_variance_per_unit=round(duty_var_unit, 4),
            tariff_variance_per_unit=round(tariff_var_unit, 4),
            brokerage_variance_per_unit=round(brokerage_var_unit, 4),
            subcontract_variance_per_unit=round(subcontract_var_unit, 4),
            total_variance_per_unit=round(total_var_unit, 4),
            extended_actual_cost=round(act_landed * qty, 2),
            extended_standard_cost=round(std_landed * qty, 2),
            ppv_extended=round(ppv_unit * qty, 2),
            freight_variance_extended=round(freight_var_unit * qty, 2),
            duty_variance_extended=round(duty_var_unit * qty, 2),
            tariff_variance_extended=round(tariff_var_unit * qty, 2),
            brokerage_variance_extended=round(brokerage_var_unit * qty, 2),
            subcontract_variance_extended=round(subcontract_var_unit * qty, 2),
            total_variance_extended=round(total_var_unit * qty, 2),
            variance_pct_of_standard=round(100 * total_var_unit / std_landed, 3) if std_landed else 0.0,
        ))
        detail.append(row)
    return detail


def month_key(iso_date):
    return iso_date[:7]  # YYYY-MM


def aggregate(detail, parts, suppliers):
    n = len(detail)
    total_actual = sum(d["extended_actual_cost"] for d in detail)
    total_standard = sum(d["extended_standard_cost"] for d in detail)
    total_variance = sum(d["total_variance_extended"] for d in detail)
    total_qty = sum(as_float(d["quantity"]) for d in detail)

    component_totals = {
        comp: sum(d[f"{comp}_extended"] for d in detail)
        for comp in ["ppv", "freight_variance", "duty_variance", "tariff_variance",
                     "brokerage_variance", "subcontract_variance"]
    }

    # By part
    by_part = defaultdict(lambda: dict(actual=0.0, standard=0.0, variance=0.0, qty=0.0, txns=0))
    for d in detail:
        b = by_part[d["part_id"]]
        b["actual"] += d["extended_actual_cost"]
        b["standard"] += d["extended_standard_cost"]
        b["variance"] += d["total_variance_extended"]
        b["qty"] += as_float(d["quantity"])
        b["txns"] += 1
    part_rollup = []
    for pid, b in by_part.items():
        part = parts[pid]
        part_rollup.append(dict(
            part_id=pid, part_name=part["part_name"], category=part["category"],
            country_of_origin=part["country_of_origin"],
            actual_cost=round(b["actual"], 2), standard_cost=round(b["standard"], 2),
            variance=round(b["variance"], 2),
            variance_pct=round(100 * b["variance"] / b["standard"], 3) if b["standard"] else 0.0,
            quantity=b["qty"], transactions=b["txns"],
        ))
    part_rollup.sort(key=lambda r: r["variance"], reverse=True)

    # By category
    by_cat = defaultdict(lambda: dict(actual=0.0, standard=0.0, variance=0.0))
    for d in detail:
        cat = parts[d["part_id"]]["category"]
        by_cat[cat]["actual"] += d["extended_actual_cost"]
        by_cat[cat]["standard"] += d["extended_standard_cost"]
        by_cat[cat]["variance"] += d["total_variance_extended"]
    category_rollup = [
        dict(category=cat, actual_cost=round(v["actual"], 2), standard_cost=round(v["standard"], 2),
             variance=round(v["variance"], 2),
             variance_pct=round(100 * v["variance"] / v["standard"], 3) if v["standard"] else 0.0)
        for cat, v in by_cat.items()
    ]
    category_rollup.sort(key=lambda r: r["variance"], reverse=True)

    # By supplier
    by_supplier = defaultdict(lambda: dict(actual=0.0, standard=0.0, variance=0.0, txns=0))
    for d in detail:
        b = by_supplier[d["supplier_id"]]
        b["actual"] += d["extended_actual_cost"]
        b["standard"] += d["extended_standard_cost"]
        b["variance"] += d["total_variance_extended"]
        b["txns"] += 1
    supplier_rollup = []
    for sid, b in by_supplier.items():
        sup = suppliers[sid]
        supplier_rollup.append(dict(
            supplier_id=sid, supplier_name=sup["supplier_name"], country=sup["country"],
            actual_cost=round(b["actual"], 2), standard_cost=round(b["standard"], 2),
            variance=round(b["variance"], 2),
            variance_pct=round(100 * b["variance"] / b["standard"], 3) if b["standard"] else 0.0,
            transactions=b["txns"],
        ))
    supplier_rollup.sort(key=lambda r: r["variance"], reverse=True)

    # By country of origin
    by_country = defaultdict(lambda: dict(actual=0.0, standard=0.0, variance=0.0,
                                           tariff_variance=0.0, duty_variance=0.0))
    for d in detail:
        c = d["country_of_origin"]
        by_country[c]["actual"] += d["extended_actual_cost"]
        by_country[c]["standard"] += d["extended_standard_cost"]
        by_country[c]["variance"] += d["total_variance_extended"]
        by_country[c]["tariff_variance"] += d["tariff_variance_extended"]
        by_country[c]["duty_variance"] += d["duty_variance_extended"]
    country_rollup = [
        dict(country=c, actual_cost=round(v["actual"], 2), standard_cost=round(v["standard"], 2),
             variance=round(v["variance"], 2), tariff_variance=round(v["tariff_variance"], 2),
             duty_variance=round(v["duty_variance"], 2),
             variance_pct=round(100 * v["variance"] / v["standard"], 3) if v["standard"] else 0.0)
        for c, v in by_country.items()
    ]
    country_rollup.sort(key=lambda r: r["variance"], reverse=True)

    # Monthly trend
    by_month = defaultdict(lambda: dict(actual=0.0, standard=0.0, variance=0.0,
                                         tariff_variance=0.0, freight_variance=0.0))
    for d in detail:
        m = month_key(d["po_date"])
        by_month[m]["actual"] += d["extended_actual_cost"]
        by_month[m]["standard"] += d["extended_standard_cost"]
        by_month[m]["variance"] += d["total_variance_extended"]
        by_month[m]["tariff_variance"] += d["tariff_variance_extended"]
        by_month[m]["freight_variance"] += d["freight_variance_extended"]
    monthly_trend = [
        dict(month=m, actual_cost=round(v["actual"], 2), standard_cost=round(v["standard"], 2),
             variance=round(v["variance"], 2), tariff_variance=round(v["tariff_variance"], 2),
             freight_variance=round(v["freight_variance"], 2))
        for m, v in sorted(by_month.items())
    ]

    # Tariff impact specifically: China-origin, before vs after step-up date
    china_before = [d for d in detail if d["country_of_origin"] == "China" and d["po_date"] < "2025-07-01"]
    china_after = [d for d in detail if d["country_of_origin"] == "China" and d["po_date"] >= "2025-07-01"]
    avg_tariff_rate_before = (
        sum(as_float(d["actual_tariff_rate"]) for d in china_before) / len(china_before)
        if china_before else 0.0
    )
    avg_tariff_rate_after = (
        sum(as_float(d["actual_tariff_rate"]) for d in china_after) / len(china_after)
        if china_after else 0.0
    )
    tariff_impact = dict(
        china_transactions_before=len(china_before),
        china_transactions_after=len(china_after),
        avg_tariff_rate_before=round(avg_tariff_rate_before, 4),
        avg_tariff_rate_after=round(avg_tariff_rate_after, 4),
        tariff_dollars_before=round(sum(as_float(d["actual_tariff_per_unit"]) * as_float(d["quantity"]) for d in china_before), 2),
        tariff_dollars_after=round(sum(as_float(d["actual_tariff_per_unit"]) * as_float(d["quantity"]) for d in china_after), 2),
        tariff_variance_before=round(sum(d["tariff_variance_extended"] for d in china_before), 2),
        tariff_variance_after=round(sum(d["tariff_variance_extended"] for d in china_after), 2),
    )

    # Sourcing scenario: parts with a dual-source alt supplier — compare
    # actual blended cost vs. an "all-primary" and "all-alternate" counterfactual.
    dual_source_parts = {pid: p for pid, p in parts.items() if p["alt_supplier_id"]}
    sourcing_scenarios = []
    for pid, part in dual_source_parts.items():
        rows = [d for d in detail if d["part_id"] == pid]
        if not rows:
            continue
        qty_total = sum(as_float(d["quantity"]) for d in rows)
        actual_total = sum(d["extended_actual_cost"] for d in rows)
        primary_rows = [d for d in rows if d["supplier_id"] == part["primary_supplier_id"]]
        alt_rows = [d for d in rows if d["supplier_id"] == part["alt_supplier_id"]]
        avg_primary_landed = (
            sum(as_float(d["actual_landed_cost_per_unit"]) * as_float(d["quantity"]) for d in primary_rows)
            / sum(as_float(d["quantity"]) for d in primary_rows) if primary_rows else None
        )
        avg_alt_landed = (
            sum(as_float(d["actual_landed_cost_per_unit"]) * as_float(d["quantity"]) for d in alt_rows)
            / sum(as_float(d["quantity"]) for d in alt_rows) if alt_rows else None
        )
        if avg_primary_landed is None or avg_alt_landed is None:
            continue
        all_primary_cost = avg_primary_landed * qty_total
        all_alt_cost = avg_alt_landed * qty_total
        sourcing_scenarios.append(dict(
            part_id=pid, part_name=part["part_name"],
            primary_supplier=part["primary_supplier_id"],
            alt_supplier=part["alt_supplier_id"],
            avg_primary_landed_cost=round(avg_primary_landed, 4),
            avg_alt_landed_cost=round(avg_alt_landed, 4),
            actual_blended_cost=round(actual_total, 2),
            all_primary_scenario_cost=round(all_primary_cost, 2),
            all_alt_scenario_cost=round(all_alt_cost, 2),
            best_case_savings_vs_actual=round(actual_total - min(all_primary_cost, all_alt_cost), 2),
            cheaper_source=part["primary_supplier_id"] if avg_primary_landed <= avg_alt_landed else part["alt_supplier_id"],
        ))
    sourcing_scenarios.sort(key=lambda r: r["best_case_savings_vs_actual"], reverse=True)

    top_unfavorable = part_rollup[:5]
    top_favorable = sorted(part_rollup, key=lambda r: r["variance"])[:5]

    return dict(
        summary=dict(
            transaction_count=n,
            total_quantity=total_qty,
            total_actual_cost=round(total_actual, 2),
            total_standard_cost=round(total_standard, 2),
            total_variance=round(total_variance, 2),
            variance_pct=round(100 * total_variance / total_standard, 3) if total_standard else 0.0,
            avg_variance_per_unit=round(total_variance / total_qty, 4) if total_qty else 0.0,
        ),
        component_totals={k: round(v, 2) for k, v in component_totals.items()},
        part_rollup=part_rollup,
        category_rollup=category_rollup,
        supplier_rollup=supplier_rollup,
        country_rollup=country_rollup,
        monthly_trend=monthly_trend,
        tariff_impact=tariff_impact,
        sourcing_scenarios=sourcing_scenarios,
        top_unfavorable_parts=top_unfavorable,
        top_favorable_parts=top_favorable,
    )


def write_variance_detail_csv(detail, path="variance_detail.csv"):
    fieldnames = list(detail[0].keys())
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(detail)


if __name__ == "__main__":
    parts, suppliers, txns = load()
    detail = compute_variance_detail(parts, txns)
    write_variance_detail_csv(detail)

    metrics = aggregate(detail, parts, suppliers)
    with open("model_output.json", "w") as f:
        json.dump(metrics, f, indent=2)

    s = metrics["summary"]
    print(f"Transactions: {s['transaction_count']}")
    print(f"Total actual landed cost: ${s['total_actual_cost']:,.2f}")
    print(f"Total standard cost:      ${s['total_standard_cost']:,.2f}")
    print(f"Total variance:           ${s['total_variance']:,.2f} ({s['variance_pct']:.2f}%)")
    print("Component breakdown:")
    for k, v in metrics["component_totals"].items():
        print(f"  {k:28s} ${v:>14,.2f}")
