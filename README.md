# BESS

**BESS_Value_Chain_Stages_0-7.xlsx** – battery energy storage (BESS) value chain, stages 0–7:
mining, raw materials, cells, packs & racks, BMS/EMS, PCS & electrical, system integration, EPC.

One sheet, one collapsible group per stage (+ / – on the left). For each main component:
composition, global makers, Indian makers, market share / key facts, and a source link.

Prepared after The Battery Show India 2026.

**cell-manufacturing-course/** – Li-ion cell manufacturing course, Modules 0–16 (raw materials → finished cells,
equipment, dry rooms, PFMEA, cost model for 1/5/10 GWh plants, global and Indian ecosystem). Markdown modules,
a combined PDF and an Excel cost model. Start at `cell-manufacturing-course/README.md`.

**BESS_Buyer_Evaluation_Model_India.xlsx** – buyer evaluation model for a commercial & industrial (C&I) BESS in India.
21 sheets, all formula-linked: dashboard with 8 charts, inputs, DISCOM ToD tariff calculator, sizing,
CAPEX/OPEX, charging economics, 11 savings streams, degradation & augmentation, 20-year cash flow (NPV, IRR,
payback, LCOS, DSCR), Conservative/Base/Optimistic scenarios with tornado, supplier scoring, due-diligence
checklist, contract gap analysis, Indian regulations & market benchmarks (researched 30-Nov-2026), formula
dictionary, impact analysis and an auto-written recommendation. Example inputs describe a 2,000 kVA HT plant
in Gurugram on the HERC tariff – replace them with real bills and quotes. Switch scenario at `Scenarios!B4`.

**buyer-evaluation-model/** – Python (openpyxl) scripts that generate the workbook. Run `python build5.py`;
it writes the .xlsx to the repo root. Open it in Excel (or recalculate with LibreOffice) to get the values.

**BESS_39Spec_Impact_Cost_Performance_Durability.xlsx** – how each of the 39 SMC spec items changes battery
cost, performance and durability (H/M/L influence, 2026 options, Kharkhoda 1 MW value, recommended spec for the
20 MW RFQ), 12 key levers with numbers, six battery options scored on ₹ per delivered kWh, sensitivity and
sources (researched 8-Dec-2026). Built by `spec-impact-study/build_spec_impact.py`.

**ringi-checker/revenue-ringi-checker.md** – instruction file (v1.0, 88 checks) that tells an AI how to check a
revenue ringi line by line against the Ringi Decision Matrix and the Revenue Procurement Guidelines, and what
report to write. Each finding is classed Compliant, Partially compliant, Non-compliant, Not verifiable or Not
applicable, and the report ends in one verdict: Approve, Approve with conditions, Return for clarification or Do not approve.
