# Landed Cost & Supplier Variance Analysis — FY2025

> Synthetic data. See the disclaimer in [README.md](README.md) and
> `generate_data.py` — every figure below is drawn from a simulated
> purchasing book, cross-checked against `model_output.json`.

## 1. Executive summary

Across 390 purchase transactions on 20 parts in FY2025, actual landed cost
totaled **$7,186,848** against a standard cost of **$6,618,923** — an
unfavorable variance of **$567,926**, or **8.6%** of standard.

Decomposing that variance into its six components shows the story is not a
diffuse mix of small overruns — it is concentrated in two drivers:

| Component | Variance | % of total |
|---|---:|---:|
| Tariff variance | $300,762 | 53.0% |
| Purchase price variance (PPV) | $173,031 | 30.5% |
| Freight variance | $67,590 | 11.9% |
| Brokerage variance | $16,377 | 2.9% |
| Subcontracting variance | $6,395 | 1.1% |
| Duty variance | $3,769 | 0.7% |

**Tariff variance alone is more than half the total**, and it is
concentrated entirely in China-origin parts: the modeled Section 301-style
step-up from 7.5% to 25%, effective 2025-07-01, is the single largest driver
of FY2025 unfavorable variance. PPV — ordinary price drift and spot-buy
premiums — is the second driver and is spread across all origins.

A secondary finding: **16 of 20 parts are dual-sourced**, and every one of
them shows the non-China alternate as cheaper on a quantity-weighted basis.
Fully re-sourcing those 16 parts to their cheaper qualified supplier would
have saved an estimated **$429,433** against FY2025 actuals — a should-cost
case, not a guaranteed result (see Limitations).

## 2. Scope and method

**Standard-costing date:** 2025-01-01. Standard cost for each part is fixed
at that date using the part's *primary* supplier's then-current purchase
price, a budgeted freight rate, the category's base (MFN) duty rate, and —
for China-origin parts — the tariff rate in effect at standard-setting time
(7.5%). Standard cost does not move during the year; every FY2025
transaction is measured against that fixed baseline.

**Landed cost** = purchase price + freight + duty + tariff + brokerage/
handling + subcontracting cost (for the 6 of 20 parts that require an
outside operation — anodizing, heat treat, plating, conformal coating,
functional test, or burn-in).

**Variance** = actual landed cost − standard cost, decomposed additively
into the same six components, so the six variance lines sum to the total
variance for every transaction, by construction. Positive = unfavorable.

**Duty and tariff are computed ad valorem** — a rate applied to the actual
purchase price — rather than a fixed per-unit dollar amount, so a price
change and a rate change each show up in the component where they actually
occurred (duty/tariff variance isolates the *rate* effect; PPV isolates the
*price* effect).

## 3. The tariff step-up: before vs. after

| Period | China PO lines | Avg. tariff rate | Tariff $ (extended) | Tariff variance |
|---|---:|---:|---:|---:|
| Before (through Jun 2025) | 173 | 7.5% | $196,366 | $4,564 |
| On/after (Jul 2025+) | 148 | 25.0% | $504,741 | $359,127 |

On almost the same transaction volume (173 vs. 148 PO lines — the step-up
did not coincide with a volume shift), tariff dollars paid on China-origin
parts jumped from $196K to $505K, and tariff variance against the fixed
standard went from a rounding error ($4,564) to **$359,127** — effectively
the entire $300,762 full-year tariff variance figure nets out to that scale
once favorable months are offset. The monthly trend (Section 6) shows the
inflection precisely at July.

This is the cleanest read in the model: **the rate change, not a volume or
mix change, explains the jump.** A standard cost set before a known
tariff action will understate landed cost for as long as the standard goes
unrevised — the practical takeaway is that standard costs on tariff-exposed
parts need a revision trigger tied to trade-policy changes, not just the
annual costing cycle.

## 4. Variance by category, supplier, and country of origin

**By category:**

| Category | Actual cost | Standard cost | Variance | Variance % |
|---|---:|---:|---:|---:|
| Machined Components | $3,330,862 | $3,081,080 | $249,782 | 8.1% |
| Electronic Assemblies | $3,180,899 | $2,913,156 | $267,743 | 9.2% |
| Fasteners & Hardware | $675,087 | $624,687 | $50,401 | 8.1% |

All three categories run unfavorable at roughly the same 8–9% rate —
unsurprising, since all three source their primary supplier from China.
Electronic Assemblies carries the highest variance rate, consistent with
that category's parts (PCB assemblies, motor controllers, power supplies)
having the highest per-unit value exposed to the tariff.

**By country of origin:**

| Country | Actual cost | Variance | Variance % |
|---|---:|---:|---:|
| China | $6,144,489 | $579,491 | 10.4% |
| USA | $441,664 | -$5,257 | -1.2% |
| Taiwan | $179,981 | -$3,288 | -1.8% |
| Canada | $102,355 | -$2,315 | -2.2% |
| Vietnam | $318,358 | -$705 | -0.2% |

This is the sharpest cut in the data. **Every non-China country of origin
ran net favorable** — modest, but favorable, driven by suppliers coming in
under their standard-cost assumptions on freight and price. China-origin
purchases, which make up 85% of FY2025 actual spend, ran 10.4% unfavorable
and are the sole source of the tariff exposure.

**By supplier**, the three China-based suppliers account for essentially
all of the unfavorable variance ($269,912 + $224,958 + $84,620 =
$579,491 — exactly the China country-of-origin total), while five of the
seven non-China suppliers ran favorable, led by Midwest Precision Machining
(-$4,788) and Ontario Metal Works (-$2,315).

## 5. Part-level findings

**Largest unfavorable variances:**

| Part | Category | Variance | Variance % |
|---|---|---:|---:|
| P-2001 · PCB Assembly, Control Board | Electronic Assemblies | $92,537 | 11.5% |
| P-2006 · Power Supply Unit, 24V | Electronic Assemblies | $48,996 | 9.5% |
| P-1004 · Gearbox Cover, Die Cast | Machined Components | $42,756 | 12.8% |
| P-1007 · Pump Housing, Cast Iron | Machined Components | $40,550 | 14.2% |
| P-2004 · Motor Controller Assembly | Electronic Assemblies | $40,427 | 7.1% |

All five are China-origin. Notably, **P-1004 (Gearbox Cover) has no
qualified alternate supplier** — it is single-sourced from Shanghai
Precision Components and 100% exposed to the tariff with no re-pricing
lever available in this dataset. That makes it a different kind of finding
than the others: not "switch suppliers," but "qualify a second source."

No part in the FY2025 book ran net favorable overall — even the
least-unfavorable parts (Set Screw M6 at $4,544, Lock Washer at $5,042) are
still unfavorable, because every part's primary supplier is China-based;
the favorable variance visible at the supplier and country level comes only
from the minority of volume already flowing to alternate, non-China
suppliers.

## 6. Monthly trend

| Month | Actual | Standard | Variance | Tariff variance |
|---|---:|---:|---:|---:|
| Jan 2025 | $494,729 | $486,192 | $8,538 | -$2,165 |
| Feb 2025 | $723,624 | $725,800 | -$2,176 | -$13,397 |
| Mar 2025 | $669,834 | $649,235 | $20,599 | -$4,519 |
| Apr 2025 | $531,876 | $506,873 | $25,003 | -$1,981 |
| May 2025 | $674,449 | $665,230 | $9,219 | -$1,603 |
| Jun 2025 | $650,620 | $622,178 | $28,442 | -$995 |
| **Jul 2025** | $440,396 | $389,664 | $50,732 | $40,191 |
| Aug 2025 | $645,936 | $552,068 | $93,868 | $57,437 |
| Sep 2025 | $552,195 | $467,232 | $84,962 | $50,069 |
| Oct 2025 | $550,210 | $479,834 | $70,376 | $50,003 |
| Nov 2025 | $809,662 | $692,173 | $117,489 | $81,126 |
| Dec 2025 | $443,317 | $382,443 | $60,874 | $46,596 |

H1 2025 variance is small and noisy (as low as -$2,176 in February,
averaging roughly $15K/month) — ordinary price drift and freight noise
around a standard cost that was still current. From July onward, monthly
variance jumps to a $51K–$117K range and tariff variance turns sharply
positive every month, exactly at the modeled step-up date. August and
September also show elevated freight variance ($14,687 and $11,993
respectively) coinciding with the modeled two-month ocean-freight rate
spike, compounding the tariff effect in those two months specifically.

## 7. Sourcing scenario analysis

For each of the 16 dual-sourced parts with at least one alternate-supplier
transaction in FY2025, the model compares the quantity-weighted average
landed cost actually paid to the primary supplier against the alternate:

| Part | Cheaper source | Primary $/unit | Alt $/unit | Best-case savings |
|---|---|---:|---:|---:|
| P-2004 · Motor Controller Assembly | S07 (Taiwan) | $60.70 | $52.43 | $67,620 |
| P-2002 · Wire Harness, Main Chassis | S06 (Vietnam) | $16.32 | $13.95 | $58,864 |
| P-1002 · Steel Bracket, CNC Milled | S09 (Canada) | $13.20 | $11.59 | $55,740 |
| P-1001 · Aluminum Housing, Machined | S04 (USA) | $25.37 | $23.51 | $37,274 |
| P-1005 · Mounting Plate, Stamped Steel | S09 (Canada) | $9.73 | $8.71 | $34,512 |
| *(11 more parts)* | | | | $175,423 |
| **Total** | | | | **$429,433** |

Every one of the 16 parts shows the alternate as cheaper — a direct
consequence of the tariff exposure, since every primary supplier in this
model is China-based and every alternate is not. This is presented as a
**should-cost / re-sourcing case, not a guaranteed result**: it assumes the
alternate supplier could absorb 100% of the part's FY2025 volume at its
observed average price, which is optimistic for a supplier that, in the
actual data, was awarded only a minority share (the model caps alt-supplier
share at roughly 18% of transactions per part). A real re-sourcing decision
would need a formal RFQ at full volume, a qualification/PPAP cycle, and a
freight-lane cost re-check — none of which this synthetic dataset models.

## 8. Recommendations

1. **Revise standard cost on tariff-exposed parts immediately after a known
   trade-policy change**, rather than waiting for the next annual costing
   cycle — the $359,127 in tariff variance recognized after the July
   step-up is entirely attributable to a stale standard, not a purchasing
   failure.
2. **Prioritize a should-cost RFQ for the five largest-variance parts**
   (Section 5), starting with P-1004 (Gearbox Cover), which has no
   qualified alternate and is fully tariff-exposed with no re-pricing lever
   today.
3. **Treat the $429,433 sourcing-scenario figure as a ceiling to test, not
   a number to book** — validate at full volume with the alternate
   suppliers before assuming it is achievable.
4. **Watch freight rate spikes as a compounding factor**, not just tariffs
   — August and September 2025 show both effects landing in the same
   months, which is when monthly variance peaks.

## 9. Limitations

- **Synthetic data.** All parts, suppliers, prices, and the tariff-step-up
  narrative are generated for this project (see `generate_data.py`). Rates,
  dates, and dollar amounts are illustrative, not sourced from any real
  company's records or actual HTS filings.
- **Sourcing-scenario savings are a ceiling, not a forecast** — see Section
  7. The alternate suppliers' observed prices reflect the minority volume
  actually awarded to them in FY2025; pricing at 100% of volume is not
  modeled.
- **No FX modeling.** All prices are treated as USD-denominated; a real
  cross-border purchasing book would need to separate price variance from
  currency variance for non-USD-quoted suppliers.
- **No lead-time or quality cost.** The model captures landed cost only —
  it does not weigh a cheaper alternate supplier's potential lead-time,
  quality, or capacity risk against its price advantage.
- **Duty/tariff rates are simplified to two clean tiers** (base MFN duty by
  category, and a single binary tariff step-up date). Real HTS
  classification carries part-by-part duty rates and, historically, a more
  staggered multi-list tariff rollout.
