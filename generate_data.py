"""
Generates synthetic parts, suppliers, and purchase-transaction data for the
landed-cost & supplier-variance model.

SYNTHETIC DATA: every supplier, part, price, and date below is invented for
this project. The tariff-escalation story (Section 301-style step-up on
China-origin parts, effective 2025-07-01) is loosely modeled on the real
2018-2019 US tariff actions to make the variance drivers realistic, but the
specific rates, dates, and dollar amounts are not sourced from any actual
company's HTS filings or purchase records. The point of this repo is the
landed-cost and variance CALCULATION METHOD, not a "discovered" empirical
result.

Writes: parts.csv, suppliers.csv, purchase_transactions.csv
"""

import csv
import random
from datetime import date, timedelta

random.seed(42)

TARIFF_STEPUP_DATE = date(2025, 7, 1)
YEAR_START = date(2025, 1, 1)
YEAR_END = date(2025, 12, 31)

# ---------------------------------------------------------------------------
# Suppliers
# ---------------------------------------------------------------------------
SUPPLIERS = [
    dict(supplier_id="S01", supplier_name="Shanghai Precision Components Ltd.", country="China", incoterm="FOB Shanghai", freight_mode="Ocean"),
    dict(supplier_id="S02", supplier_name="Guangzhou Electronics Manufacturing Co.", country="China", incoterm="FOB Guangzhou", freight_mode="Ocean"),
    dict(supplier_id="S03", supplier_name="Shenzhen Hardware & Fastener Co.", country="China", incoterm="FOB Shenzhen", freight_mode="Ocean"),
    dict(supplier_id="S04", supplier_name="Midwest Precision Machining Inc.", country="USA", incoterm="FCA Dayton OH", freight_mode="Truck"),
    dict(supplier_id="S05", supplier_name="Monterrey Manufacturing Solutions", country="Mexico", incoterm="FCA Monterrey", freight_mode="Truck"),
    dict(supplier_id="S06", supplier_name="Hanoi Electronics Assembly JSC", country="Vietnam", incoterm="FOB Hai Phong", freight_mode="Ocean"),
    dict(supplier_id="S07", supplier_name="Taiwan Precision Industries Corp.", country="Taiwan", incoterm="FOB Kaohsiung", freight_mode="Ocean"),
    dict(supplier_id="S08", supplier_name="Great Lakes Fastener Supply Co.", country="USA", incoterm="FCA Grand Rapids MI", freight_mode="Truck"),
    dict(supplier_id="S09", supplier_name="Ontario Metal Works Ltd.", country="Canada", incoterm="FCA Windsor ON", freight_mode="Truck"),
    dict(supplier_id="S10", supplier_name="Ho Chi Minh Hardware Manufacturing", country="Vietnam", incoterm="FOB Ho Chi Minh City", freight_mode="Ocean"),
]
SUP = {s["supplier_id"]: s for s in SUPPLIERS}

# Countries subject to the Section 301-style additional tariff modeled here.
TARIFFED_COUNTRIES = {"China"}

# Base (MFN) duty rate by category — ad valorem, applied to purchase price.
CATEGORY_DUTY_RATE = {
    "Machined Components": 0.025,
    "Electronic Assemblies": 0.017,
    "Fasteners & Hardware": 0.038,
}

# ---------------------------------------------------------------------------
# Parts — 20 parts across 3 categories. Standard cost is set as of the
# YEAR_START standard-costing date, using each part's PRIMARY supplier and
# the tariff rate in effect at that time (7.5% for China-origin parts).
# ---------------------------------------------------------------------------
PART_DEFS = [
    # part_id, part_name, category, primary_supplier, alt_supplier, requires_subcontract, subcontract_op, subcontract_std_cost, std_purchase_price, std_freight_per_unit, annual_volume
    ("P-1001", "Aluminum Housing, Machined", "Machined Components", "S01", "S04", True, "Anodizing", 1.85, 18.40, 1.35, 24000),
    ("P-1002", "Steel Bracket, CNC Milled", "Machined Components", "S01", "S09", False, None, 0.00, 9.60, 0.95, 36000),
    ("P-1003", "Precision Shaft, Ground", "Machined Components", "S01", "S04", True, "Heat Treat", 2.40, 22.10, 1.55, 15000),
    ("P-1004", "Gearbox Cover, Die Cast", "Machined Components", "S01", None, False, None, 0.00, 14.75, 1.20, 18000),
    ("P-1005", "Mounting Plate, Stamped Steel", "Machined Components", "S03", "S09", False, None, 0.00, 6.85, 0.70, 42000),
    ("P-1006", "Valve Body, Machined Brass", "Machined Components", "S01", "S04", True, "Passivation", 3.10, 27.90, 1.65, 9000),
    ("P-1007", "Pump Housing, Cast Iron", "Machined Components", "S01", "S09", False, None, 0.00, 19.50, 1.80, 12000),
    ("P-1008", "Bearing Carrier, Machined", "Machined Components", "S01", "S04", False, None, 0.00, 11.20, 1.05, 21000),
    ("P-2001", "PCB Assembly, Control Board", "Electronic Assemblies", "S02", "S06", True, "Conformal Coating", 1.10, 34.60, 1.10, 20000),
    ("P-2002", "Wire Harness, Main Chassis", "Electronic Assemblies", "S02", "S06", False, None, 0.00, 12.40, 0.60, 30000),
    ("P-2003", "Sensor Module, Temperature", "Electronic Assemblies", "S02", "S07", False, None, 0.00, 8.95, 0.50, 26000),
    ("P-2004", "Motor Controller Assembly", "Electronic Assemblies", "S02", "S07", True, "Functional Test", 2.75, 46.30, 1.30, 11000),
    ("P-2005", "Display Module, LCD", "Electronic Assemblies", "S02", "S06", False, None, 0.00, 19.80, 0.85, 14000),
    ("P-2006", "Power Supply Unit, 24V", "Electronic Assemblies", "S02", "S07", True, "Burn-In Test", 1.95, 28.50, 1.05, 16000),
    ("P-3001", "Hex Bolt, Grade 8, M10", "Fasteners & Hardware", "S03", "S08", False, None, 0.00, 0.42, 0.06, 180000),
    ("P-3002", "Lock Washer, Zinc Plated", "Fasteners & Hardware", "S03", "S08", False, None, 0.00, 0.11, 0.02, 220000),
    ("P-3003", "Hinge Assembly, Stainless", "Fasteners & Hardware", "S03", "S10", False, None, 0.00, 3.85, 0.35, 32000),
    ("P-3004", "Cable Clamp, Nylon/Steel", "Fasteners & Hardware", "S03", "S08", False, None, 0.00, 0.68, 0.08, 95000),
    ("P-3005", "Latch Assembly, Draw Type", "Fasteners & Hardware", "S03", "S10", True, "Nickel Plating", 0.55, 4.60, 0.40, 27000),
    ("P-3006", "Set Screw, Socket Head, M6", "Fasteners & Hardware", "S03", "S08", False, None, 0.00, 0.19, 0.03, 150000),
]

BROKERAGE_PER_UNIT_BY_CATEGORY = {
    "Machined Components": 0.55,
    "Electronic Assemblies": 0.45,
    "Fasteners & Hardware": 0.09,
}
TARIFF_RATE_BEFORE = 0.075
TARIFF_RATE_AFTER = 0.25


def build_parts():
    parts = []
    for (pid, name, cat, prim, alt, needs_sub, sub_op, sub_cost, std_price, std_freight, vol) in PART_DEFS:
        origin = SUP[prim]["country"]
        duty_rate = CATEGORY_DUTY_RATE[cat]
        tariff_rate = TARIFF_RATE_BEFORE if origin in TARIFFED_COUNTRIES else 0.0
        brokerage = BROKERAGE_PER_UNIT_BY_CATEGORY[cat]
        std_duty = round(std_price * duty_rate, 4)
        std_tariff = round(std_price * tariff_rate, 4)
        std_landed = round(std_price + std_freight + std_duty + std_tariff + brokerage + sub_cost, 4)
        parts.append(dict(
            part_id=pid, part_name=name, category=cat,
            country_of_origin=origin, primary_supplier_id=prim,
            alt_supplier_id=alt or "", requires_subcontracting=needs_sub,
            subcontract_operation=sub_op or "", annual_volume=vol,
            standard_duty_rate=duty_rate, standard_tariff_rate=tariff_rate,
            standard_purchase_price=round(std_price, 4),
            standard_freight_per_unit=round(std_freight, 4),
            standard_duty_per_unit=std_duty, standard_tariff_per_unit=std_tariff,
            standard_brokerage_per_unit=round(brokerage, 4),
            standard_subcontract_per_unit=round(sub_cost, 4),
            standard_landed_cost=std_landed,
        ))
    return parts


def price_drift_factor(d: date) -> float:
    """Slow ~3.5%/yr commodity-cost drift across the year, deterministic by date."""
    days_in = (d - YEAR_START).days
    return 1.0 + 0.035 * (days_in / 365.0)


def freight_factor(d: date) -> float:
    """A two-month ocean-freight rate spike (Aug-Sep 2025), otherwise mild noise."""
    if date(2025, 8, 1) <= d <= date(2025, 9, 30):
        return random.uniform(1.35, 1.65)
    return random.uniform(0.92, 1.10)


def random_date_in_year(weight_month=None):
    if weight_month:
        start = date(2025, weight_month, 1)
        end_day = 28 if weight_month != 12 else 31
        end = date(2025, weight_month, end_day)
    else:
        start, end = YEAR_START, YEAR_END
    delta = (end - start).days
    return start + timedelta(days=random.randint(0, max(delta, 0)))


def build_transactions(parts):
    rows = []
    txn_num = 1
    for part in parts:
        pid = part["part_id"]
        cat = part["category"]
        duty_rate = part["standard_duty_rate"]
        vol = part["annual_volume"]
        # number of POs roughly proportional to annual volume, min 8 max 34
        n_txn = max(8, min(34, round(vol / 1400)))
        # what share of transactions use the alt supplier (dual-source test), if any
        alt_share = 0.18 if part["alt_supplier_id"] else 0.0

        dates = sorted(random_date_in_year() for _ in range(n_txn))
        for i, d in enumerate(dates):
            use_alt = part["alt_supplier_id"] and random.random() < alt_share
            supplier_id = part["alt_supplier_id"] if use_alt else part["primary_supplier_id"]
            supplier = SUP[supplier_id]
            origin = supplier["country"]

            # quantity: smaller frequent lots for high-volume fasteners, larger for low-volume machined parts
            base_lot = max(50, round(vol / n_txn))
            qty = max(25, round(base_lot * random.uniform(0.6, 1.4) / 5) * 5)

            # expedite (air freight) minority of orders
            is_expedite = random.random() < 0.07

            # --- actual purchase price ---
            drift = price_drift_factor(d)
            noise = random.uniform(0.97, 1.04)
            spot_premium = random.uniform(1.05, 1.11) if (is_expedite or random.random() < 0.05) else 1.0
            std_price_for_supplier = part["standard_purchase_price"] if supplier_id == part["primary_supplier_id"] else round(part["standard_purchase_price"] * random.uniform(0.94, 1.06), 4)
            actual_price = round(std_price_for_supplier * drift * noise * spot_premium, 4)

            # --- actual freight ---
            std_freight = part["standard_freight_per_unit"]
            if is_expedite and supplier["freight_mode"] == "Ocean":
                actual_freight = round(std_freight * random.uniform(3.2, 4.1), 4)
                mode = "Air (Expedite)"
            else:
                actual_freight = round(std_freight * freight_factor(d), 4)
                mode = supplier["freight_mode"]

            # --- duty & tariff ---
            actual_duty_rate = CATEGORY_DUTY_RATE[cat]
            if origin in TARIFFED_COUNTRIES:
                actual_tariff_rate = TARIFF_RATE_AFTER if d >= TARIFF_STEPUP_DATE else TARIFF_RATE_BEFORE
            else:
                actual_tariff_rate = 0.0
            actual_duty = round(actual_price * actual_duty_rate, 4)
            actual_tariff = round(actual_price * actual_tariff_rate, 4)

            # --- brokerage ---
            std_brokerage = part["standard_brokerage_per_unit"]
            actual_brokerage = round(std_brokerage * random.uniform(0.95, 1.20), 4)

            # --- subcontracting ---
            if part["requires_subcontracting"]:
                std_sub = part["standard_subcontract_per_unit"]
                # subcontractor rate increase kicks in starting Q4
                sub_bump = random.uniform(1.06, 1.14) if d >= date(2025, 10, 1) else random.uniform(0.98, 1.05)
                actual_subcontract = round(std_sub * sub_bump, 4)
            else:
                actual_subcontract = 0.0

            actual_landed_cost = round(
                actual_price + actual_freight + actual_duty + actual_tariff + actual_brokerage + actual_subcontract, 4
            )

            rows.append(dict(
                transaction_id=f"T{txn_num:05d}",
                po_number=f"PO-2025-{txn_num:05d}",
                po_date=d.isoformat(),
                part_id=pid,
                part_name=part["part_name"],
                category=cat,
                supplier_id=supplier_id,
                supplier_name=supplier["supplier_name"],
                country_of_origin=origin,
                is_alt_supplier=use_alt,
                freight_mode=mode,
                is_expedite=is_expedite,
                quantity=qty,
                actual_unit_price=actual_price,
                actual_freight_per_unit=actual_freight,
                actual_duty_rate=actual_duty_rate,
                actual_duty_per_unit=actual_duty,
                actual_tariff_rate=actual_tariff_rate,
                actual_tariff_per_unit=actual_tariff,
                actual_brokerage_per_unit=actual_brokerage,
                actual_subcontract_per_unit=actual_subcontract,
                actual_landed_cost_per_unit=actual_landed_cost,
                standard_cost_per_unit=part["standard_landed_cost"],
            ))
            txn_num += 1
    rows.sort(key=lambda r: r["po_date"])
    return rows


def write_csv(path, rows, fieldnames):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    parts = build_parts()
    suppliers = SUPPLIERS
    transactions = build_transactions(parts)

    write_csv("parts.csv", parts, list(parts[0].keys()))
    write_csv("suppliers.csv", suppliers, list(suppliers[0].keys()))
    write_csv("purchase_transactions.csv", transactions, list(transactions[0].keys()))

    print(f"Wrote {len(parts)} parts, {len(suppliers)} suppliers, {len(transactions)} purchase transactions")
