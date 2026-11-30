# -*- coding: utf-8 -*-
"""Part 5: break-even, text sheets (Guide, Suppliers, DueDiligence, Contract, Regulations, Benchmarks, FormulaDict, Impact, Report), save."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'build4.py'), encoding='utf-8').read())

# ---------------- break-even CAPEX (Scenarios)
ws = WS['Scenarios']
rr = TOR1 + 3
sect(ws, rr, 'D. Break-even purchase price (Base Case, all else equal) – NPV is linear in the price lever', 8); rr += 1
sr = SENS_ROW['L_CapexF']
txt(ws, f'A{rr}', 'NPV change per 1.0 change in price factor (₹ lakh)'); put(ws, f'B{rr}', f'=(E{sr}-D{sr})/(C{sr}-B{sr})', 'calc', 'lakh'); slope = f'B{rr}'; rr += 1
txt(ws, f'A{rr}', 'Break-even price factor (NPV = 0)'); put(ws, f'B{rr}', f'=IF({slope}<>0,D{LEV_ROW["L_CapexF"]}-Scen_NPV_Base/{slope},"n/a")', 'calc', 'num2'); nm('BE_Factor', ws, f'B{rr}'); rr += 1
txt(ws, f'A{rr}', 'Break-even all-in project cost (₹/kWh of rated capacity)', bold=True); put(ws, f'B{rr}', '=IFERROR(BE_Factor*CAPEX_Base_Total/Rated_kWh,"n/a")', 'calc', 'rs', bold=True); nm('BE_Cost_kWh', ws, f'B{rr}'); rr += 1
txt(ws, f'A{rr}', 'Break-even total project cost (₹ lakh)'); put(ws, f'B{rr}', '=IFERROR(BE_Factor*CAPEX_Base_Total/100000,"n/a")', 'calc', 'lakh'); nm('BE_Cost_Total', ws, f'B{rr}'); rr += 1
txt(ws, f'A{rr}', 'Required price change vs base quote'); put(ws, f'B{rr}', '=IFERROR(BE_Factor-1,"n/a")', 'calc', 'pct'); nm('BE_Change', ws, f'B{rr}')
ws.freeze_panes = 'B7'
# add to dashboard
dws = WS['Dashboard']
lastr = max(KPI_ROWS.values())
dws.insert_rows  # (no-op reference)
br = lastr + 4
sect(dws, br, 'Break-even', 4); br += 1
txt(dws, f'A{br}', 'Break-even all-in cost for NPV = 0 (Base Case)', wrap=False); put(dws, f'B{br}', '=BE_Cost_kWh', 'link', 'rs', bold=True); txt(dws, f'C{br}', '₹/kWh', size=9)
put(dws, f'D{br}', '=IF(ISNUMBER(BE_Cost_kWh),IF(BE_Cost_kWh>=CAPEX_Base_Total/Rated_kWh,"Quote below break-even","Quote above break-even"),"-")', 'calc')
dws.conditional_formatting.add(f'D{br}', FormulaRule(formula=[f'D{br}="Quote below break-even"'], fill=FILL('63BE7B')))
dws.conditional_formatting.add(f'D{br}', FormulaRule(formula=[f'D{br}="Quote above break-even"'], fill=FILL('F8696B')))
br += 1
txt(dws, f'A{br}', 'Required price change vs current quote', wrap=False); put(dws, f'B{br}', '=BE_Change', 'link', 'pct', bold=True)

# ================================================================ GUIDE
ws = WS['Guide']
title(ws, 'Commercial BESS – Buyer Evaluation, Technical & Financial Model (India, C&I)', f'Research date {RESEARCH_DATE}. All money in Indian Rupees (₹); 1 lakh = ₹1,00,000; 1 crore = ₹1,00,00,000.')
setw(ws, {'A': 4, 'B': 30, 'C': 110})
r = 4
sect(ws, r, 'How to use this workbook', 3); r += 1
steps = [
 'Inputs sheet: replace every blue value with your site data (consumption, contract demand, MD, outages, BESS size, financing). Yellow cells are assumptions that must be verified with a supplier or your CA.',
 'Tariff sheet: enter your DISCOM tariff exactly as printed on the bill (energy charge, demand charge and its billing basis, FSA, duty, ToD multipliers and the hour-by-hour ToD period map).',
 'CAPEX and OPEX sheets: overwrite the estimated line items with supplier quotations (turnkey EPC or equipment-only).',
 'Scenarios sheet: choose Conservative / Base Case / Optimistic in cell B4. The whole workbook – dashboard, cash flow, degradation – switches to that scenario.',
 'Dashboard: read the verdict, KPIs and charts. "Model integrity checks" must read "All checks OK".',
 'Sizing sheet: compare alternative MW/MWh configurations; then enter the preferred size on Inputs to run the full model.',
 'Suppliers, DueDiligence and Contract sheets: score bids, track documents and close contractual gaps before signing.',
 'Report sheet: auto-updating investment recommendation that answers the eight buyer questions.',
]
for i, s_ in enumerate(steps):
    put(ws, f'B{r}', f'Step {i+1}', 'calc', bold=True); txt(ws, f'C{r}', s_); ws.row_dimensions[r].height = 28; r += 1
r += 1
sect(ws, r, 'Colour legend', 3); r += 1
LEG = [('1250', 'in', None, 'Blue font = editable input (hard-coded value you may change)'),
       ('=1250*2', 'calc', None, 'Black font = formula (do not overwrite)'),
       ('=Rated_kWh', 'link', None, 'Green font = value linked from another sheet'),
       ('0.88', 'in', YEL, 'Yellow fill = assumption / benchmark requiring verification (supplier quote, DISCOM bill, tax adviser)'),
       ('High', 'calc', RED, 'Red fill = risk flag (due-diligence, contract gaps, DSCR < 1.2, warranty breach)'),
       ('ATTRACTIVE', 'calc', '63BE7B', 'Green / amber / red status = financially attractive / marginal / unattractive')]
for v, k, fill, d in LEG:
    put(ws, f'B{r}', v, k);
    if fill: ws[f'B{r}'].fill = FILL(fill)
    txt(ws, f'C{r}', d); r += 1
r += 1
sect(ws, r, 'Sheet map', 3); r += 1
MAP = [('Dashboard', 'Sheet 1 – KPIs, verdict, 8 charts incl. tornado'), ('Inputs', 'Sheet 2 – buyer inputs & assumptions (named ranges)'),
       ('Tariff', 'Sheet 3 – consumption, ToD tariff calculator, 4-way bill comparison'), ('Sizing', 'Sheet 4 – technical sizing, configuration & duration comparison'),
       ('CAPEX', 'Sheet 5 – itemised purchase cost, turnkey vs equipment-only'), ('OPEX', 'Sheet 6 – annual & lifetime operating cost'),
       ('ChargeEcon', 'Sheet 7 – charging/discharging economics, net arbitrage benefit'), ('Revenue', 'Sheet 8 – 11 savings/revenue streams, no double counting'),
       ('Degradation', 'Sheet 9 – year-by-year SOH, augmentation, warranty check'), ('CashFlow', 'Sheet 10 – 20-year post-tax cash flow, debt, NPV/IRR/LCOS/DSCR'),
       ('Scenarios', 'Sheet 11 – scenario selector, sensitivity table, tornado, break-even price'), ('Suppliers', 'Sheet 12 – weighted supplier scoring & technology comparison'),
       ('DueDiligence', 'Sheet 13 – technical due-diligence checklist'), ('Contract', 'Sheet 14 – warranty & contract gap analysis'),
       ('Regulations', 'Sheet 15 – Indian regulations & market research with sources'), ('Benchmarks', 'Researched Indian market benchmarks (prices, tariffs, costs)'),
       ('FormulaDict', 'Formula dictionary'), ('Impact', 'Impact analysis of 20 parameters'), ('Report', 'Investment recommendation (auto-updating)'),
       ('Engine', 'Scenario/sensitivity calculation engine (protected)')]
for s_, d in MAP:
    c = ws[f'B{r}']; c.value = s_; c.hyperlink = f"#'{s_}'!A1"; c.font = Font(name=FN, color='0563C1', underline='single')
    txt(ws, f'C{r}', d); r += 1
r += 1
sect(ws, r, 'Important caveats', 3); r += 1
for cv in ['Example inputs describe an illustrative 2,000 kVA HT industrial consumer in Gurugram (HERC tariff). They are not your data – the verdict will change once your bills and quotes are entered.',
           'CAPEX line items are estimates calibrated to the researched installed-cost range; no supplier quotation was available. Efficiency, cycle-life, degradation, augmentation and O&M values are typical assumptions, not verified test data.',
           'HERC found the current ToD tariff ineffective and asked DISCOMs for a fresh proposal (FY2026-27 order). The default ToD multipliers follow the Ministry of Power minimum structure (peak ≥1.2×, solar hours ≤0.8×) – check what is actually on your bill.',
           'Tax treatment (depreciation class, GST input credit) must be confirmed with a chartered accountant. This workbook is not legal, tax or investment advice.',
           'Sheets with calculations only (Dashboard, CashFlow, Degradation, Engine) are protected without a password to prevent accidental overwrites: Review → Unprotect Sheet.']:
    txt(ws, f'C{r}', '• ' + cv); ws.row_dimensions[r].height = 30; r += 1

# ================================================================ SUPPLIERS
ws = WS['Suppliers']
title(ws, 'Sheet 12 – Supplier & Technology Comparison (weighted scoring)', 'EXAMPLE values in columns C–J are placeholders to show the format – replace with bid data. Score each criterion 1 (poor) – 5 (excellent); price scores are automatic (lowest price = 5).')
setw(ws, {'A': 34, 'B': 9, 'C': 18, 'D': 8, 'E': 18, 'F': 8, 'G': 18, 'H': 8, 'I': 18, 'J': 8, 'K': 50})
hdr(ws, 4, 1, ['Criterion', 'Weight', 'Supplier A – offer', 'Score', 'Supplier B – offer', 'Score', 'Supplier C – offer', 'Score', 'Supplier D – offer', 'Score', 'What to check'])
SUP = [
 ('Battery chemistry', 4, ['LFP', 'LFP', 'LFP', 'NMC'], [4, 4, 4, 2], 'LFP preferred for thermal stability in Indian ambient.'),
 ('Manufacturer (system brand)', 3, ['Example A', 'Example B', 'Example C', 'Example D'], [4, 3, 3, 3], 'Bankability, balance sheet, India presence.'),
 ('Cell supplier', 5, ['Tier-1 (named)', 'Tier-1 (named)', 'Not disclosed', 'Tier-2'], [5, 5, 1, 3], 'Insist on named cell maker + cell datasheet + traceability.'),
 ('System integrator', 3, ['In-house', 'Partner', 'In-house', 'Partner'], [4, 3, 4, 3], 'Single point of responsibility.'),
 ('Rated capacity (kWh)', 2, [2000, 2064, 2000, 2000], [4, 5, 4, 4], 'Compare usable, not nameplate.'),
 ('Usable capacity at BoL (kWh)', 4, [1800, 1860, 1700, 1800], [4, 5, 3, 4], 'Tested at FAT/SAT at rated power.'),
 ('PCS (make, rating)', 3, ['1 MW grid-forming', '1 MW grid-following', '1 MW grid-forming', '1 MW'], [5, 3, 5, 3], 'Grid-forming needed for islanding/DG replacement.'),
 ('Round-trip efficiency (AC-AC, guaranteed)', 4, ['88%', '87%', '85%', '89%'], [4, 4, 3, 5], 'Guaranteed at the meter incl. auxiliaries?'),
 ('Warranty (years)', 4, [10, 10, 5, 8], [5, 5, 2, 4], 'Product + performance; who backs it in India.'),
 ('Cycle life (warranted)', 4, [6000, 7000, 5000, 4000], [4, 5, 3, 2], 'At what DoD, C-rate, temperature.'),
 ('Degradation / capacity guarantee', 5, ['70% @ Y10', '70% @ Y10', 'None', '60% @ Y8'], [4, 4, 1, 2], 'Curve by year with throughput cap.'),
 ('Fire protection', 5, ['Aerosol + gas detection + explosion vent', 'Aerosol', 'Water mist', 'Aerosol'], [5, 3, 4, 3], 'UL 9540A test report; NFPA 855-style design; CEA 2026 compliance.'),
 ('Safety certifications', 5, ['IEC 62619, UL 9540A, IS 17092', 'IEC 62619', 'UL 9540A', 'IEC 62619'], [5, 3, 3, 3], 'Cell, module, system level.'),
 ('Availability guarantee', 3, ['97%', '95%', 'None', '97%'], [4, 3, 1, 4], 'With LDs per % shortfall.'),
 ('O&M support', 3, ['10-yr LTSA', '5-yr AMC', '2-yr', '5-yr AMC'], [5, 3, 1, 3], 'Response time, spares at site.'),
 ('Replacement guarantee', 3, ['Module swap 7 days', 'Best effort', 'None', '30 days'], [5, 2, 1, 3], 'Time to replace failed modules.'),
 ('Delivery time (weeks)', 2, [16, 12, 20, 14], [3, 5, 2, 4], 'Including FAT and shipping.'),
 ('EPC capability', 3, ['Turnkey', 'Equipment only', 'Turnkey', 'Turnkey'], [5, 2, 4, 4], ''),
 ('Local service support', 4, ['Gurugram team', 'Pune', 'None', 'Delhi'], [5, 3, 1, 4], 'Response within hours, not days.'),
]
r = 5; SUP0 = r
for crit, w, offers, scores, chk in SUP:
    txt(ws, f'A{r}', crit, wrap=False); put(ws, f'B{r}', w, 'in', 'int')
    for j, (o, sc) in enumerate(zip(offers, scores)):
        put(ws, f'{CL(3+2*j)}{r}', o, 'in'); put(ws, f'{CL(4+2*j)}{r}', sc, 'in', 'int')
        dv_range(ws, f'{CL(4+2*j)}{r}', 1, 5, 'whole')
    txt(ws, f'K{r}', chk, size=9, wrap=False); r += 1
# price rows (auto score)
for crit, w, prices in [('Price per kWh (₹/kWh, all-in)', 6, [18500, 20000, 16800, 22000]), ('Price per kW (₹/kW, all-in)', 2, [37000, 41280, 33600, 44000])]:
    txt(ws, f'A{r}', crit, wrap=False); put(ws, f'B{r}', w, 'in', 'int')
    for j, p in enumerate(prices):
        put(ws, f'{CL(3+2*j)}{r}', p, 'in', 'num')
    for j in range(4):
        put(ws, f'{CL(4+2*j)}{r}', f'=IF({CL(3+2*j)}{r}>0,5*MIN($C{r},$E{r},$G{r},$I{r})/{CL(3+2*j)}{r},0)', 'calc', 'num2')
    txt(ws, f'K{r}', 'Auto-score: lowest price = 5. Compare on usable kWh and identical scope.', size=9); r += 1
SUP1 = r - 1
txt(ws, f'A{r}', 'WEIGHTED SCORE (out of 5)', bold=True)
for j in range(4):
    sc = CL(4 + 2 * j)
    put(ws, f'{sc}{r}', f'=SUMPRODUCT($B${SUP0}:$B${SUP1},{sc}{SUP0}:{sc}{SUP1})/SUM($B${SUP0}:$B${SUP1})', 'calc', 'num2', bold=True)
WR = r; r += 1
txt(ws, f'A{r}', 'RANK', bold=True)
for j in range(4):
    sc = CL(4 + 2 * j)
    put(ws, f'{sc}{r}', f'=RANK({sc}{WR},($D${WR},$F${WR},$H${WR},$J${WR}))', 'calc', 'int', bold=True)
RK = r; r += 1
txt(ws, f'A{r}', 'Preferred supplier', bold=True)
put(ws, f'C{r}', f'=SUBSTITUTE(INDEX($C$4:$J$4,MATCH(1,$C${RK}:$J${RK},0)-1)," – offer","")', 'calc', bold=True)
ws.conditional_formatting.add(f'D{RK}:J{RK}', CellIsRule(operator='equal', formula=['1'], fill=FILL(GRN)))
ws.conditional_formatting.add(f'D{SUP0}:J{SUP0+len(SUP)-1}', CellIsRule(operator='lessThanOrEqual', formula=['2'], fill=FILL(RED)))
r += 2
sect(ws, r, 'Technology comparison (qualitative; price evidence only where a source was found)', 11); r += 1
hdr(ws, r, 1, ['Option', 'Fit for C&I', 'Advantages', '', 'Disadvantages', '', 'Indian market status', '', 'Price evidence', '', 'Source'])
r += 1
TECH = [
 ('LFP (lithium iron phosphate)', 'High', 'Thermal stability, long cycle life, no cobalt', 'Lower energy density (not an issue for stationary)', 'Dominant chemistry in Indian C&I BESS', 'Cell ~USD 50–70/kWh (2025-26)', 'DC&T Global C&I buyer guide 2026'),
 ('NMC (nickel manganese cobalt)', 'Low–Medium', 'Higher energy density, compact', 'Higher thermal-runaway risk, shorter life, cost', 'Niche for stationary', 'Cell ~USD 80–100/kWh', 'DC&T Global C&I buyer guide 2026'),
 ('Sodium-ion', 'Emerging', 'No lithium, good low-temperature performance; GST now 18% like Li-ion', 'Lower energy density, limited field track record and bankable warranties', 'Pilot stage', 'No verified Indian price found – request quotes', 'GST 2.0 (Sep-2025)'),
 ('AC-coupled BESS', 'High', 'Retrofit to existing solar/site, independent PCS', 'Extra conversion losses when charging from solar', 'Most common for retrofits', 'No verified India cost differential', '—'),
 ('DC-coupled (solar + BESS on shared inverter)', 'Medium', 'Fewer conversions, captures clipped solar', 'Needs new hybrid inverter; tied to solar plant', 'Used in new solar + storage', 'No verified India cost differential', '—'),
 ('Containerised outdoor BESS', 'High', 'Factory-integrated, faster install, fire separation', 'Needs land, civil pad, HVAC load in heat', 'Standard for ≥500 kWh', 'Included in installed-cost ranges', 'Benchmarks sheet'),
 ('Indoor / cabinet BESS', 'Medium (<500 kWh)', 'No land needed, modular', 'Fire separation & ventilation inside buildings; stricter fire NOC', 'Small C&I', 'Small systems ₹25,000–40,000/kWh installed', 'DC&T Global; msebpower 2026'),
]
for t_ in TECH:
    txt(ws, f'A{r}', t_[0], bold=True); txt(ws, f'B{r}', t_[1]); txt(ws, f'C{r}', t_[2]); ws.merge_cells(f'C{r}:D{r}')
    txt(ws, f'E{r}', t_[3]); ws.merge_cells(f'E{r}:F{r}'); txt(ws, f'G{r}', t_[4]); ws.merge_cells(f'G{r}:H{r}')
    txt(ws, f'I{r}', t_[5]); ws.merge_cells(f'I{r}:J{r}'); txt(ws, f'K{r}', t_[6], size=9)
    ws.row_dimensions[r].height = 30; r += 1
ws.freeze_panes = 'B5'

# ================================================================ DUE DILIGENCE
ws = WS['DueDiligence']
title(ws, 'Sheet 13 – Technical Due Diligence & Buyer Checklist', 'Fill supplier response, supporting document and verification. Risk rating and Status are dropdowns; High-risk items that are still Open are highlighted red.')
setw(ws, {'A': 5, 'B': 20, 'C': 58, 'D': 26, 'E': 26, 'F': 26, 'G': 12, 'H': 13, 'I': 30})
hdr(ws, 4, 1, ['#', 'Area', 'Requirement', 'Supplier response', 'Supporting document', 'Buyer verification', 'Risk rating', 'Status', 'Remarks'])
DD = [
 ('Battery cell quality', 'Named Tier-1 cell manufacturer, cell datasheet, grade-A cells only (no B-grade/refurbished)', 'High'),
 ('Battery cell quality', 'Cell test certificates: IEC 62619 / UL 1642 from an ILAC-accredited lab', 'High'),
 ('Cell traceability', 'Cell serial numbers and batch codes mapped to modules/racks; QR/barcode with producer EPR number (BWM Rules 2025 amendment)', 'Medium'),
 ('Cell traceability', 'Factory acceptance test (FAT) report incl. cell capacity & internal-resistance distribution', 'Medium'),
 ('BMS functionality', 'Cell-level voltage & temperature monitoring, balancing, SoC/SOH estimation accuracy stated', 'High'),
 ('BMS functionality', 'BMS certified (IS 17387 / IEC equivalent); fault and alarm logic documented', 'Medium'),
 ('Thermal management', 'HVAC / liquid cooling sized for 45–50°C ambient; max cell ΔT across rack ≤ supplier spec', 'High'),
 ('Thermal management', 'Auxiliary power consumption declared (kWh/day) and included in efficiency guarantee', 'Medium'),
 ('Fire safety', 'UL 9540A test report (cell, module, unit level)', 'High'),
 ('Fire safety', 'Gas detection, suppression, explosion venting / deflagration control; compliance with CEA Safety Regs Chapter XA (in force 1-Apr-2027)', 'High'),
 ('Fire safety', 'Independent third-party fire safety audit plan (CEA SOP) and fire NOC from local authority', 'High'),
 ('Container design', 'IP rating, corrosion class, seismic & wind design, spill containment, separation distances', 'Medium'),
 ('PCS performance', 'PCS efficiency curve, reactive power capability, grid-forming / black-start if islanding', 'Medium'),
 ('PCS performance', 'PCS type test reports and conformity with CEA connectivity standards', 'Medium'),
 ('EMS functionality', 'ToD arbitrage, MD-shaving with 15-min demand forecast, backup reserve logic, solar integration', 'High'),
 ('EMS functionality', 'Dispatch logs and performance reports available to buyer; open API / data ownership', 'Medium'),
 ('Grid compatibility', 'DISCOM approval / connectivity requirements for BTM storage, anti-islanding and export-limiting', 'High'),
 ('Electrical protection', 'Protection coordination study (HT/LT), DC fault protection, arc-flash study', 'High'),
 ('Earthing', 'Earthing design & test report per IS 3043; DC system earthing philosophy', 'Medium'),
 ('Harmonics', 'THD limits at point of common coupling; harmonic study', 'Medium'),
 ('Power quality', 'Voltage/frequency ride-through, flicker; PF support', 'Low'),
 ('Cybersecurity', 'Network segregation, encrypted remote access, firmware update policy, user access control', 'Medium'),
 ('Remote monitoring', 'SCADA/cloud portal with 1-min data, alarms by SMS/e-mail, data retention ≥ warranty period', 'Medium'),
 ('Warranty', 'Product warranty + capacity warranty curve; who honours it in India; back-to-back with cell maker', 'High'),
 ('Performance guarantees', 'Guaranteed RTE (AC-AC), usable energy, availability – with test method & LDs', 'High'),
 ('Testing & commissioning', 'FAT, SAT, capacity test at rated power, RTE test, protection tests, CEIG inspection', 'High'),
 ('Spare parts', 'Critical spares list at site (modules, fans, fuses, BMS boards), guaranteed availability 10+ yrs', 'Medium'),
 ('End-of-life disposal', 'Take-back obligation and cost at end of life; residual-value / buy-back clause', 'Medium'),
 ('Recycling arrangements', 'Supplier registered as producer with CPCB under Battery Waste Management Rules 2022; EPR certificates', 'Medium'),
 ('Insurance', 'Insurer acceptance of design (fire), premium quote obtained before PO', 'Medium'),
]
r = 5
for i, (area, req, risk) in enumerate(DD):
    put(ws, f'A{r}', i + 1, 'calc', 'int'); txt(ws, f'B{r}', area); txt(ws, f'C{r}', req)
    for col in 'DEFI': put(ws, f'{col}{r}', '', 'in')
    put(ws, f'G{r}', risk, 'in'); put(ws, f'H{r}', 'Open', 'in')
    for col in 'BCDEFGHI': ws[f'{col}{r}'].alignment = WRAP
    ws.row_dimensions[r].height = 30; r += 1
DD1 = r - 1
dv = DataValidation(type='list', formula1='"High,Medium,Low"'); ws.add_data_validation(dv); dv.add(f'G5:G{DD1}')
dv2 = DataValidation(type='list', formula1='"Open,In progress,Closed,Not applicable"'); ws.add_data_validation(dv2); dv2.add(f'H5:H{DD1}')
ws.conditional_formatting.add(f'A5:I{DD1}', FormulaRule(formula=['AND($G5="High",$H5<>"Closed",$H5<>"Not applicable")'], fill=FILL(RED)))
ws.conditional_formatting.add(f'A5:I{DD1}', FormulaRule(formula=['$H5="Closed"'], fill=FILL(GRN)))
r += 1
for lab, f in [('High-risk items still open', f'=COUNTIFS(G5:G{DD1},"High",H5:H{DD1},"<>Closed",H5:H{DD1},"<>Not applicable")'),
               ('Items closed', f'=COUNTIF(H5:H{DD1},"Closed")'), ('Total items', f'=COUNTA(C5:C{DD1})'),
               ('Due-diligence completion', f'=(COUNTIF(H5:H{DD1},"Closed")+COUNTIF(H5:H{DD1},"Not applicable"))/COUNTA(C5:C{DD1})')]:
    txt(ws, f'C{r}', lab, bold=True); put(ws, f'D{r}', f, 'calc', 'pct' if 'completion' in lab else 'int', bold=True)
    if lab.startswith('High'): nm('DD_High_Open', ws, f'D{r}')
    if 'completion' in lab: nm('DD_Complete', ws, f'D{r}')
    r += 1
ws.auto_filter.ref = f'A4:I{DD1}'
ws.freeze_panes = 'D5'

# ================================================================ CONTRACT
ws = WS['Contract']
title(ws, 'Sheet 14 – Warranty & Contract Analysis (buyer-focused)', 'Column C = what a buyer-favourable clause looks like (good practice, not a legal standard). Enter the supplier\'s offer and whether it meets the benchmark; gaps are flagged automatically. Have the final contract reviewed by counsel.')
setw(ws, {'A': 5, 'B': 30, 'C': 58, 'D': 34, 'E': 14, 'F': 18, 'G': 50})
hdr(ws, 4, 1, ['#', 'Clause', 'Buyer-favourable position', 'Supplier offer', 'Meets benchmark?', 'Gap flag', 'Commercial risk if gap / mitigation'])
CT = [
 ('Product warranty', 'Full-system defects warranty ≥ 5 yrs (cells ≥ 10 yrs), India-based warrantor', 'Supplier insolvency leaves buyer unprotected – seek parent guarantee.'),
 ('Performance warranty', 'Usable energy and power at the meter guaranteed for the warranty term', 'Revenue loss – link to LDs.'),
 ('Capacity retention warranty', 'Year-by-year SOH curve (e.g. ≥70% at Y10) under the buyer\'s stated duty cycle', 'Faster fade erodes savings; augmentation at supplier cost if breached.'),
 ('Cycle warranty', 'Cycle allowance ≥ planned cycles (e.g. ≥365/yr) without voiding warranty', 'Over-cycling voids warranty – align with EMS dispatch.'),
 ('Throughput warranty', 'Throughput cap (MWh) ≥ modelled lifetime throughput (see Degradation sheet)', 'Cap below plan voids coverage.'),
 ('Availability guarantee', '≥ 97% annual availability with LDs per % shortfall', 'Lost savings during downtime.'),
 ('Efficiency guarantee', 'AC-AC RTE incl. auxiliaries ≥ guaranteed value, tested annually', 'Each 1-pt RTE loss raises charging cost.'),
 ('Response time', 'Remote response ≤ 4 h, site attendance ≤ 24–48 h, restoration ≤ 7 days', 'Extended outages.'),
 ('Liquidated damages', 'LDs for delay, capacity shortfall, RTE shortfall, availability – capped ≥ 10–20% of contract value', 'No remedy for underperformance.'),
 ('Performance testing', 'Defined capacity & RTE test procedure at SAT and annually, witnessed by buyer', 'Disputes over "pass/fail".'),
 ('Commissioning acceptance', 'Acceptance only after SAT, CEIG approval, fire audit and 7–14 day reliability run', 'Paying for an unproven system.'),
 ('Payment milestones', '≤ 10–20% advance; bulk on delivery & commissioning; ≥ 10% on final acceptance', 'Cash at risk before delivery.'),
 ('Advance payment risks', 'Advance backed by an advance bank guarantee of equal value', 'Loss of advance if supplier defaults.'),
 ('Retention money', '5–10% retained until end of defect liability period', 'Weak leverage for punch-list closure.'),
 ('Performance bank guarantee', 'PBG 10% of contract value valid to end of DLP + claim period', 'No security for performance claims.'),
 ('Defect liability period', '≥ 24 months from acceptance', 'Early-life failures at buyer cost.'),
 ('Spare parts', 'Price-locked spares list, availability ≥ 10 years, critical spares at site', 'Long downtime / price gouging.'),
 ('Service-level agreements', 'LTSA with KPIs, reporting, penalties; price escalation capped', 'O&M cost escalation (OPEX lever).'),
 ('Force majeure', 'Narrow definition; excludes supply-chain price changes and cell shortages', 'Supplier escapes obligations on price moves (cell prices rose in 2026).'),
 ('Insurance', 'Supplier carries transit & EAR insurance until acceptance; buyer named co-insured', 'Uninsured loss before handover.'),
 ('End-of-life obligations', 'Take-back at end of life at fixed/zero cost, EPR compliance under BWM Rules 2022, residual value share', 'Disposal cost and regulatory exposure.'),
]
r = 5
for i, (cl, good, risk) in enumerate(CT):
    put(ws, f'A{r}', i + 1, 'calc', 'int'); txt(ws, f'B{r}', cl, bold=True); txt(ws, f'C{r}', good)
    put(ws, f'D{r}', '', 'in'); ws[f'D{r}'].alignment = WRAP
    put(ws, f'E{r}', 'Not reviewed', 'in')
    put(ws, f'F{r}', f'=IF(E{r}="Yes","OK",IF(E{r}="Partly","GAP – MEDIUM",IF(E{r}="No","GAP – HIGH","Pending")))', 'calc')
    txt(ws, f'G{r}', risk); ws.row_dimensions[r].height = 30; r += 1
CT1 = r - 1
dv = DataValidation(type='list', formula1='"Yes,Partly,No,Not reviewed"'); ws.add_data_validation(dv); dv.add(f'E5:E{CT1}')
ws.conditional_formatting.add(f'F5:F{CT1}', FormulaRule(formula=['F5="GAP – HIGH"'], fill=FILL(RED)))
ws.conditional_formatting.add(f'F5:F{CT1}', FormulaRule(formula=['F5="GAP – MEDIUM"'], fill=FILL(AMB)))
ws.conditional_formatting.add(f'F5:F{CT1}', FormulaRule(formula=['F5="OK"'], fill=FILL(GRN)))
r += 1
for lab, f in [('High gaps', f'=COUNTIF(F5:F{CT1},"GAP – HIGH")'), ('Medium gaps', f'=COUNTIF(F5:F{CT1},"GAP – MEDIUM")'), ('Clauses not yet reviewed', f'=COUNTIF(F5:F{CT1},"Pending")')]:
    txt(ws, f'C{r}', lab, bold=True); put(ws, f'D{r}', f, 'calc', 'int', bold=True)
    if lab == 'High gaps': nm('CT_High', ws, f'D{r}')
    if lab.startswith('Clauses'): nm('CT_Pending', ws, f'D{r}')
    r += 1
ws.freeze_panes = 'C5'

# ================================================================ REGULATIONS
ws = WS['Regulations']
title(ws, 'Sheet 15 – Indian Regulations & Market Research', f'Research date: {RESEARCH_DATE}. BTM = behind-the-meter C&I installation; Grid/merchant = utility-scale or market-participating BESS. Verify the latest version before relying on any item.')
setw(ws, {'A': 4, 'B': 18, 'C': 44, 'D': 16, 'E': 62, 'F': 36, 'G': 36, 'H': 46, 'I': 14})
hdr(ws, 4, 1, ['#', 'Body', 'Instrument', 'Date', 'Key provisions', 'Applicability – BTM C&I', 'Applicability – grid-connected / merchant', 'Source', 'Research date'])
RG = [
 ('Ministry of Power', 'Electricity (Rights of Consumers) Amendment Rules, 2023 – Time-of-Day tariff', '14-Jun-2023', 'ToD mandatory for C&I with max demand >10 kW from 1-Apr-2024; C&I peak tariff ≥1.20× normal; solar-hours tariff ≥20% below normal; peak hours ≤ solar hours.', 'Core driver of ToD arbitrage – check how your SERC implemented it.', 'Indirect.', 'https://pib.gov.in/PressReleasePage.aspx?PRID=1945236'),
 ('HERC (Haryana SERC)', 'Tariff order FY2025-26 (DHBVN/UHBVN)', 'Apr-2025', 'HT industry 11 kV energy charge ₹6.65→₹6.95/kVAh; fixed charge ₹165→₹290/kVA/month.', 'Defaults on Tariff sheet.', '—', 'https://theprint.in/india/haryana-power-regulator-announces-new-tariff-hikes-electricity-rates/2574654'),
 ('HERC', 'Tariff order FY2026-27', '25-Mar-2026', 'Tariff kept unchanged; Commission found existing ToD tariff ineffective and directed DISCOMs to submit a fresh proposal; DSM emphasised (3,000–5,000 MW peak/off-peak gap).', 'ToD design may change – a key risk/opportunity for arbitrage.', '—', 'https://www.tribuneindia.com/news/haryana/haryana-electricity-commission-keeps-power-tariff-unchanged-for-2026-27/'),
 ('HERC', 'Additional surcharge on open access, 2H FY2025-26', 'Apr/May-2026', '₹1.37/kWh (up from ₹1.21) on open-access consumption in DHBVN/UHBVN areas.', 'Relevant if BESS is paired with open-access RE.', '—', 'https://mercomindia.com/haryana-hikes-open-access-additional-surcharge-to-₹1-37-kwh-for-2h-fy-2026'),
 ('CEA', 'CEA (Measures relating to Safety and Electric Supply) Amendment Regulations, 2026 – new Chapter XA (Reg. 122A–122N) for BESS', 'Notified 27-Mar-2026; in force 1-Apr-2027', 'Design, fire-protection and operational safety requirements; independent third-party fire safety audit within 3 months, report to Electrical Inspector; reported to apply to installations above 650 V.', 'YES – applies to C&I BESS above 650 V. Budget for fire audit and design compliance.', 'YES.', 'https://cea.nic.in/api/dashboardReports/view-pdf/hi/293d4984-d89d-405f-a4b5-e1eb80cade31'),
 ('CEA', 'Draft SOP – Independent third-party fire safety audit of BESS', '12-Dec-2025 (draft)', 'Procedure for the mandatory fire audit.', 'Yes.', 'Yes.', 'https://www.cea.nic.in/wp-content/uploads/notification/2025/12/Draft_SoP_for_public_comments.pdf'),
 ('CEA', 'Draft list of standards under Reg. 137 (solar, BESS, EV charging)', 'Oct-2026 (draft)', 'Lists applicable safety/operational standards.', 'Check final list before tender.', 'Yes.', 'https://www.energetica-india.net/news/cea-releases-draft-electrical-safety-standards-list'),
 ('CEA', 'Technical Standards for Construction (Amendment) Regulations, 2026 – new Chapter VI (solar, wind, storage)', 'Notified 22-Jun-2026; in force 1-Apr-2027', 'Construction standards for storage plants.', 'Check applicability by size/voltage.', 'Yes.', 'https://www.reslink.org/blogs/cea-april-2027-solar-bess-rules-confirmed-vs-open/'),
 ('DGFS (MHA)', 'Guidelines for training of fire services personnel for BESS fire risks', '2026', 'Issued under CEA Reg. 122(M)(3).', 'Local fire brigade preparedness.', 'Same.', 'https://cea.nic.in/api/dashboardReports/view-pdf/hi/293d4984-d89d-405f-a4b5-e1eb80cade31'),
 ('BIS', 'IS 17092:2019 (EES safety), IS 17387:2020 (BMS safety & performance)', '2019 / 2020', 'Indian standards for electrical energy storage systems and BMS.', 'Specify in RFQ.', 'Specify in tender.', 'https://www.services.bis.gov.in/tmp/compendium_2025-06-02-05-23-58.pdf'),
 ('Ministry of Power / CEA', 'Cell, battery and system test certificates referenced in CEA BESS audit checklist (IEC 62619, IEC 63056, UL 1642, UL 1973, UL 9540A)', 'Draft checklist', 'Cell-level, battery-level and thermal-runaway characterisation tests from ILAC-accredited labs.', 'Use as minimum certification list.', 'Same.', 'https://cea.nic.in/wp-content/uploads/2021/03/Draft_CEA_BESS_Audit-1.pdf'),
 ('MoEFCC / CPCB', 'Battery Waste Management Rules, 2022 (+ amendments 2023, 2024, 24-Feb-2025)', '22-Aug-2022', 'EPR on producers of industrial batteries; CPCB registration; EPR certificate trading; 2025 amendment adds QR/barcodes with EPR number and CPCB price band for EPR certificates.', 'Buyer should contract take-back with a CPCB-registered producer.', 'Same.', 'https://pib.gov.in/PressReleasePage.aspx?PRID=1854433'),
 ('GST Council', 'GST 2.0 – 56th GST Council', 'Effective 22-Sep-2025', 'All batteries under HSN 8507 at 18% (non-Li chemistries cut from 28%); solar components 12%→5%.', '18% GST on BESS; ITC depends on use.', 'Same.', 'https://www.pv-magazine-india.com/2025/09/08/india-energy-storage-alliance-iesa-welcomes-the-new-tax-regime-under-gst-2-0'),
 ('Ministry of Power', 'VGF scheme for BESS – 2nd tranche (PSDF)', '9/10-Jun-2025', '₹5,400 crore for 30 GWh at ₹18 lakh/MWh; for states and NTPC via tariff-based competitive bidding; disbursal 20%/50%/30%.', 'NOT available to BTM C&I buyers.', 'Yes – utility tenders.', 'https://mnre.gov.in/en/document/viability-gap-funding-vgf-scheme-for-development-of-battery-energy-storage-systems-bess-supported-through-power-system-development-fund-psdf/'),
 ('Union Cabinet', 'VGF Scheme for grid-scale energy storage – ₹14,500 crore for 92 GWh (30 GWh BESS, 60 GWh PSP, 2 GWh emerging)', 'See source (verify date)', 'Grid-scale support.', 'Not applicable.', 'Yes.', 'https://www.pmindia.gov.in/?p=16971185'),
 ('Ministry of Power', 'ISTS transmission charge waiver for BESS extended to June 2028', 'Jun-2025', 'Waiver for storage projects connected to ISTS.', 'Not applicable.', 'Yes.', 'https://www.business-standard.com/amp/industry/news/govt-additional-vgf-battery-storage-renewables-grid-125061001241_1.html'),
 ('CERC', 'Ancillary Services Regulations, 2022', '2022 (verify amendments)', 'Framework for secondary/tertiary reserve ancillary services at regional level.', 'Not accessible to BTM C&I in practice.', 'Revenue stream for grid-connected BESS.', 'https://cercind.gov.in (verify)'),
 ('Ministry of Power', 'Guidelines for procurement of BESS (tariff-based competitive bidding)', '2022 (verify amendments)', 'Standard bidding framework for utility BESS procurement.', 'Not applicable.', 'Yes.', 'https://powermin.gov.in (verify)'),
 ('Ministry of Power', 'Electricity (Promoting Renewable Energy through Green Energy Open Access) Rules, 2022', '2022 (verify amendments)', 'Green open access for consumers ≥100 kW; banking.', 'Relevant if BESS firms OA green power.', '—', 'https://powermin.gov.in (verify)'),
 ('IEEFA–JMK Research', 'Viability of standalone BESS tariffs discovered in 2025', 'May-2026', 'Lowest 2-h tariff ₹1.48 lakh/MW/month vs ₹2.3 lakh benchmark; ~75% of 2-h capacity at viability risk.', 'Market context only.', 'Price discovery risk for merchant/tender BESS.', 'https://ieefa.org/sites/default/files/2026-05/Viability of standalone battery energy storage tariffs discovered in 2025.pdf'),
]
r = 5
for i, row_ in enumerate(RG):
    put(ws, f'A{r}', i + 1, 'calc', 'int')
    for j, v in enumerate(row_[:6]):
        txt(ws, f'{CL(2+j)}{r}', v, size=9)
    c = ws[f'H{r}']; c.value = row_[6]; c.font = Font(name=FN, size=8, color='0563C1'); c.alignment = WRAP
    if row_[6].startswith('http') and ' ' not in row_[6] and '(verify)' not in row_[6]:
        c.hyperlink = row_[6]
    txt(ws, f'I{r}', RESEARCH_DATE, size=9)
    ws.row_dimensions[r].height = 62; r += 1
ws.freeze_panes = 'C5'

# ================================================================ BENCHMARKS
ws = WS['Benchmarks']
title(ws, 'Research-based Indian BESS Market Benchmarks', f'Research date: {RESEARCH_DATE}. Ranges are as published; "Not verified" means no reliable Indian figure was found – do not use without a quotation.')
setw(ws, {'A': 4, 'B': 46, 'C': 30, 'D': 14, 'E': 22, 'F': 40, 'G': 14, 'H': 46, 'I': 30})
hdr(ws, 4, 1, ['#', 'Metric', 'Value / range', 'Unit', 'Segment', 'Source', 'Date', 'Link', 'Use in model'])
BM = [
 ('Installed cost – small C&I LFP (100–500 kWh)', '25,000 – 40,000', '₹/kWh', 'C&I BTM', 'DC&T Global, "BESS in India: A 2026 C&I Buyer\'s Guide"', '2026', 'https://www.dcntglobal.com/bess-india-2026-a-ci-buyers-guide/', 'Benchmark check (CAPEX sheet)'),
 ('Installed cost – larger C&I LFP (2 MWh+)', '15,000 – 25,000', '₹/kWh', 'C&I BTM', 'DC&T Global; msebpower pricing guide', '2026', 'https://msebpower.com/blogs/bess-cost-in-india-pricing-guide.html', 'Benchmark check (CAPEX sheet)'),
 ('Installed cost – 10 MWh+', '15,000 – 20,000 (below 20,000 negotiable)', '₹/kWh', 'Large C&I', 'DC&T Global', '2026', 'https://www.dcntglobal.com/bess-india-2026-a-ci-buyers-guide/', 'Context'),
 ('Turnkey 1 MWh industrial system', '2.8 – 3.2', '₹ crore', 'C&I', 'DC&T Global (vs ~₹4.5 cr in 2022)', '2026', 'https://www.dcntglobal.com/bess-india-2026-a-ci-buyers-guide/', 'Context'),
 ('Behind-the-meter C&I (AC)', '18,000 – 25,000', '₹/kWh', 'C&I BTM', 'Indian Institute of Solar Energy, BESS guide', '2026', 'https://indianinstituteofsolarenergy.com/battery-storage/bess-system-india-battery-energy-storage-system-guide-2026/', 'Context'),
 ('Installed cost – 500 kWh to 2 MWh', '25,000 – 32,000', '₹/kWh', 'C&I', 'Zetwerk BESS cost guide', '2026', 'https://www.zetwerk.com/blog/bess/bess-cost-india/', 'Context (wide spread between sources)'),
 ('Utility-scale turnkey 2–4 h LFP (ex-GST)', '12,500 – 16,500', '₹/kWh AC', 'Grid-scale', 'Indian Institute of Solar Energy', '2026', 'https://indianinstituteofsolarenergy.com/battery-storage/bess-system-india-battery-energy-storage-system-guide-2026/', 'Lower bound context'),
 ('Battery (pack/cell) price trend', '118 (2024) → 50–55 (2025) → 70–75 (2026)', 'USD/kWh', 'Market', 'Crisil Ratings via TaiyangNews', '2026', 'https://taiyangnews.info/storage/crisil-projects-india-add-50-gwh-bess-fy2028', 'Cell line item; CAPEX lever'),
 ('Battery cost trend (IESA)', '35–40 (Aug-2025) → 55–60 (Jun-2026)', 'USD/kWh', 'Market', 'IESA President, Business Today', 'Jun-2026', 'https://www.businesstoday.in/magazine/columns/story/the-fairytale-of-bess-in-india-iesa-president-debmalya-sen-537516-2026-06-17', 'Price risk'),
 ('Cell cost – LFP vs NMC', '~50–70 vs ~80–100', 'USD/kWh', 'Cells', 'DC&T Global', '2025-26', 'https://www.dcntglobal.com/bess-india-2026-a-ci-buyers-guide/', 'Technology comparison'),
 ('Sodium-ion system price (India)', 'Not verified', '—', 'C&I', 'No reliable Indian source found', '—', '—', 'Request quotes'),
 ('AC- vs DC-coupled cost difference', 'Not verified', '—', 'C&I', 'No reliable Indian source found', '—', '—', 'Request quotes'),
 ('Containerised vs indoor cost difference', 'Not verified', '—', 'C&I', 'No reliable Indian source found', '—', '—', 'Request quotes'),
 ('Lowest standalone BESS tariff 2025 – 2 h', '1.48 lakh', '₹/MW/month', 'Grid tenders', 'IEEFA–JMK Research', 'May-2026', 'https://ieefa.org/sites/default/files/2026-05/Viability of standalone battery energy storage tariffs discovered in 2025.pdf', 'Context'),
 ('Lowest standalone BESS tariff 2025 – 4 h', '2.85 lakh', '₹/MW/month', 'Grid tenders', 'IEEFA–JMK Research; RRVUNL tender', 'Nov-2025', 'https://www.pv-magazine-india.com/2025/11/25/rajasthan-concludes-2-gwh-standalone-battery-storage-tender-at-a-price-of-inr-2-85-lakh-mw-month', 'Context'),
 ('NVVN (Kerala) 250 MW / 500 MWh', '1.81 lakh', '₹/MW/month', 'Grid tenders', 'Energetica India', 'Jan-2026', 'https://www.energetica-india.net/news/tngecl-and-nvvn-kerala-bess-tenders-close-at-lower-than-expected-tariffs', 'Context'),
 ('TNGECL 375 MW / 1,500 MWh (1.5 cycles/day)', '3.15 lakh', '₹/MW/month', 'Grid tenders', 'Energetica India', 'Jan-2026', 'https://www.energetica-india.net/news/tngecl-and-nvvn-kerala-bess-tenders-close-at-lower-than-expected-tariffs', 'Context'),
 ('Ministry of Power – implied storage cost', '≈2.1 (2 cycles/day) / ≈2.8 (1.5 cycles/day)', '₹/kWh', 'Grid-scale, no VGF', 'pv magazine (MoP statement)', 'Dec-2025', 'https://www.pv-magazine.com/2025/12/15/india-sees-dramatic-plunge-in-battery-storage-costs-ministry-reports', 'Compare with model LCOS (C&I is far smaller-scale)'),
 ('VGF – 2nd tranche', '18 lakh', '₹/MWh', 'Grid-scale only', 'Ministry of Power / Mercom', 'Jun-2025', 'https://mercomindia.com/government-54-billion-vgf-battery-storage', 'Not applicable to BTM'),
 ('Diesel generator cost of energy', '25 – 40', '₹/kWh', 'C&I backup', 'Powerline', 'Aug-2026', 'https://powerline.net.in/2026/08/06/keeping-the-lights-on-growing-demand-for-fuel-efficient-and-reliable-backup-solutions/', 'DG_Cost input'),
 ('DG all-in cost, North India', '28 – 35', '₹/kWh', 'C&I backup', 'Secured Engineers', 'Jul-2026', 'https://www.securedengineers.com/insights/dg-running-cost-vs-grid-vs-solar/', 'DG_Cost input (30)'),
 ('Diesel retail price, Delhi', '95.20 (Jul-2026) vs 87.76 (Jul-2025)', '₹/litre', 'Fuel', 'Powerline citing PPAC', 'Aug-2026', 'https://powerline.net.in/2026/08/06/keeping-the-lights-on-growing-demand-for-fuel-efficient-and-reliable-backup-solutions/', 'Context'),
 ('Industrial (bulk) diesel price', '109.59 (from 20-Mar-2026)', '₹/litre', 'Fuel', 'Apparel Resources (IOC revision)', 'Mar-2026', 'https://apparelresources.com/business-news/manufacturing/industrial-diesel-hiked-25-textile-industry-faces-rising-input-costs', 'Context – bulk buyers pay more'),
 ('HERC HT industry 11 kV energy charge', '6.95', '₹/kVAh', 'Haryana', 'Tribune / PTI', 'Apr-2025; unchanged FY27', 'https://www.tribuneindia.com/news/haryana/power-shock-consumers-to-pay-30-paise-more-per-unit', 'Rate_In'),
 ('HERC HT industry fixed charge', '290', '₹/kVA/month', 'Haryana', 'ThePrint / PTI', 'Apr-2025', 'https://theprint.in/india/haryana-power-regulator-announces-new-tariff-hikes-electricity-rates/2574654', 'Demand_Rate_In'),
 ('GST on batteries (HSN 8507)', '18', '%', 'All', 'pv magazine India (IESA)', 'Sep-2025', 'https://www.pv-magazine-india.com/2025/09/08/india-energy-storage-alliance-iesa-welcomes-the-new-tax-regime-under-gst-2-0', 'GST_Rate'),
 ('India commissioned BESS base', '2.9 GW / 8.3 GWh', '—', 'Market', 'IEEFA–JMK Research', 'mid-2026', 'https://ieefa.org/sites/default/files/2026-08/ESSjmk-0626.pdf', 'Context'),
 ('Round-trip efficiency, cycle life, calendar fade, aux load', 'Not verified for India', '—', 'C&I', 'Model assumptions (typical LFP datasheet ranges)', '—', '—', 'Yellow inputs – take from supplier guarantee'),
]
r = 5
for i, b in enumerate(BM):
    put(ws, f'A{r}', i + 1, 'calc', 'int')
    for j, v in enumerate(b[:6]):
        txt(ws, f'{CL(2+j)}{r}', v, size=9)
    c = ws[f'H{r}']; c.value = b[6]; c.font = Font(name=FN, size=8, color='0563C1'); c.alignment = WRAP
    if b[6].startswith('http') and ' ' not in b[6]: c.hyperlink = b[6]
    txt(ws, f'I{r}', b[7], size=9)
    if b[1].startswith('Not verified') or b[1] == 'Not verified' or 'Not verified' in b[1]:
        for col in 'BCDEFGHI': ws[f'{col}{r}'].fill = FILL(YEL)
    ws.row_dimensions[r].height = 34; r += 1
r += 1
txt(ws, f'B{r}', 'Model cross-check', bold=True); r += 1
for lab, f, fm in [('Model base all-in cost (₹/kWh rated)', '=CAPEX_Base_Total/Rated_kWh', 'rs'), ('Model break-even cost for NPV = 0 (₹/kWh)', '=BE_Cost_kWh', 'rs'),
                   ('Model LCOS incl. charging (₹/kWh)', '=LCOS', 'rs2'), ('Model DG cost input (₹/kWh)', '=DG_Cost', 'rs2')]:
    txt(ws, f'B{r}', lab); put(ws, f'C{r}', f, 'link', fm); r += 1
ws.freeze_panes = 'C5'

# ================================================================ FORMULA DICTIONARY
ws = WS['FormulaDict']
title(ws, 'Formula Dictionary', 'Excel formulas as implemented (named ranges refer to Inputs / Tariff / Sizing / Scenarios). "Lever" names starting with L_ are the live scenario values.')
setw(ws, {'A': 26, 'B': 52, 'C': 44, 'D': 30, 'E': 12, 'F': 36, 'G': 36, 'H': 30, 'I': 30})
hdr(ws, 4, 1, ['Formula name', 'Excel formula (as in model)', 'Explanation', 'Input parameters', 'Units', 'Engineering significance', 'Financial significance', 'When the key parameter increases', 'When it decreases'])
FD = [
 ('Usable energy', '=Rated_kWh*DoD*Init_Cap  (year t: ×SOH)', 'Energy that can be cycled within the SoC window.', 'Rated kWh, DoD, SOH', 'kWh', 'Sets dispatchable energy; DoD applied once.', 'Drives arbitrage volume and cost per usable kWh.', 'DoD↑ → more energy, faster ageing', 'DoD↓ → less energy, longer life'),
 ('Charging / discharging efficiency', '=SQRT(L_RTE)', 'Equal split of round-trip losses.', 'RTE', '%', 'Losses appear as heat (HVAC load).', 'Lower η raises cost per kWh delivered.', 'η↑ → more delivered kWh', 'η↓ → higher charging cost'),
 ('Energy delivered per full cycle', '=Usable_BoL*Eta_D', 'Discharged energy = stored energy × ηd.', 'Usable, ηd', 'kWh', 'AC energy at the meter.', 'Basis of arbitrage value.', '', ''),
 ('Charging energy', '=EdFull/L_RTE', 'Charging energy = discharged energy / RTE.', 'Delivered kWh, RTE', 'kWh', 'Grid draw needed.', 'Cost of charging incl. losses.', 'RTE↑ → less to buy', 'RTE↓ → more to buy'),
 ('C-rate', '=Rated_kW/Rated_kWh', 'Power-to-energy ratio.', 'kW, kWh', 'C', 'Higher C = more heat & stress.', 'Higher C raises ₹/kWh (PCS) but improves MD shaving.', 'Faster response, more wear', 'Slower, longer duration'),
 ('Discharge duration', '=Rated_kWh/Rated_kW', 'Hours at rated power.', 'kWh, kW', 'h', 'Must cover the peak window.', 'Longer duration lowers ₹/kWh, raises ₹/kW.', '', ''),
 ('Window-limited discharge', '=MIN(Rated_kW*Dis_Hours,Dis_Load_kWh)', 'Cannot discharge more than power×hours or site load in the window.', 'kW, window hours, site load', 'kWh/day', 'Prevents export / over-sizing.', 'Caps arbitrage revenue.', '', ''),
 ('ToD price at meter', '=Conv*(Rate_Live*Mult+FSA)+ED_Unit+Other_Unit', 'Per-kWh price in a ToD period incl. FSA and levies; Conv converts kVAh billing.', 'Tariff, multiplier, PF', '₹/kWh', '', 'Spread between windows = arbitrage margin.', '', ''),
 ('Net arbitrage benefit', '=PeakVal_Y1-OffChg_Y1-Aux_Y1-Deg_Cost_Y1', 'Peak value of discharged energy − charging cost − auxiliary cost − degradation cost.', 'Prices, kWh, RTE, aux, degradation', '₹/yr', '', 'Economic value of cycling; if negative, cycling destroys value.', 'Spread↑ → benefit↑', 'Spread↓ → may turn negative'),
 ('Degradation cost per kWh', '=Battery_Capex*L_CapexF/(L_CycLife*EdFull*(1+Cyc_EoL_Ref)/2)', 'DC-block cost spread over lifetime throughput.', 'Battery cost, cycle life', '₹/kWh', 'Cell wear per kWh.', 'Minimum spread needed to justify a cycle.', 'Cycle life↑ → cost↓', 'Cycle life↓ → cost↑'),
 ('MD reduction', '=MIN(Planned_Shave_kVA,Rated_kW/Site_PF,EdFull/Peak_Event_Dur/Site_PF)', 'Achievable kVA reduction limited by target, PCS and energy.', 'Target kVA, kW, kWh, event duration', 'kVA', 'Needs fast EMS response to 15-min MD.', 'Demand-charge saving = kVA × ₹/kVA × 12 × realisation.', '', ''),
 ('Equivalent full cycles', '=L_Cycles*Avail*MIN(1,Cap_Limit/(EdFull*SOH/Init_Cap))+BackupEFC', 'Throughput ÷ usable capacity.', 'Cycles, availability, window limit', 'EFC/yr', 'Drives cycle ageing.', 'More cycles = more revenue and faster fade.', '', ''),
 ('Annual fade', '=(Cal_Fade+EFC*(1-Cyc_EoL_Ref)/L_CycLife)*Temp_F*L_DegF', 'Calendar + cycle ageing, scaled for temperature.', 'Calendar fade, EFC, cycle life, temperature', '%/yr', 'Capacity loss per year.', 'Lost revenue and earlier augmentation.', 'Temperature↑ → faster fade', ''),
 ('SOH', '=MAX(0,SOH_start-Fade)  ; next year =IF(aug,Aug_Target,SOH_end)', 'SOH = initial SOH − cumulative degradation (+ augmentation).', 'Fade, augmentation rule', '%', 'Health of battery.', 'Sets capacity available each year.', '', ''),
 ('Available capacity', '=Rated_kWh*(SOH_start+SOH_end)/2', 'Initial capacity × average SOH.', 'Rated kWh, SOH', 'kWh', '', '', '', ''),
 ('Annual energy delivered', '=ArbCyc*MIN(EdFull*Cap_t,Cap_Limit)+DG energy', 'Usable capacity × cycles × efficiency (DoD and SOH applied once).', 'Cycles, capacity, ηd', 'MWh', '', 'Denominator of LCOS.', '', ''),
 ('Augmentation cost', '=(Aug_Target-SOH_end)*Rated_kWh*Aug_Cost*L_CapexF*(1+Aug_Cost_Chg)^t', 'Modules added when SOH < trigger.', 'Trigger, target, ₹/kWh', '₹', 'Restores usable energy.', 'Mid-life CAPEX.', '', ''),
 ('Simple payback', '=n−1−Cum(n)/FCF(n+1), n = COUNTIF(cumulative,"<0")', 'Years until cumulative post-tax cash ≥ 0.', 'Cash flows', 'years', '', 'Liquidity / risk measure.', '', ''),
 ('NPV', '=C30+NPV(WACC,D30:W30)', 'Sum of discounted free cash flows.', 'FCF, WACC', '₹ lakh', '', 'Value created above cost of capital.', 'WACC↑ → NPV↓', 'WACC↓ → NPV↑'),
 ('Project IRR', '=IRR(C30:W30)', 'Rate making NPV = 0 (unlevered, post-tax).', 'FCF', '%', '', 'Compare with WACC.', '', ''),
 ('Equity IRR', '=IRR(C45:W45)', 'Return on buyer equity after debt service.', 'Equity CF', '%', '', 'Compare with cost of equity.', '', ''),
 ('WACC', '=Debt_Share*L_Rate*(1-Tax_Rate)+(1-Debt_Share)*Ke', 'Post-tax weighted average cost of capital.', 'Debt share, rate, tax, Ke', '%', '', 'Discount rate for NPV/LCOS.', '', ''),
 ('Loan instalment', '=PMT(L_Rate,Tenor,-Debt)', 'Level annuity repayment.', 'Rate, tenor, debt', '₹ lakh/yr', '', 'Debt service for DSCR.', '', ''),
 ('DSCR', '=(EBITDA+Tax)/(Interest+Principal)', 'Cash available ÷ debt service.', '', 'x', '', 'Bankability (≥1.2–1.3x).', '', ''),
 ('ROI', '=SUM(D30:W30)/-C30-1', 'Lifetime net inflows ÷ investment − 1.', '', '%', '', 'Undiscounted return.', '', ''),
 ('LCOS', '=(CAPEX+NPV(costs)+NPV(charging)−NPV(residual))/NPV(MWh)', 'Levelised cost per kWh discharged incl. charging energy.', '', '₹/kWh', '', 'Compare with value of a peak kWh.', '', ''),
 ('LCOS excl. charging', '=(CAPEX+NPV(costs)−NPV(residual))/NPV(MWh)', 'Pure storage cost; compare with ToD spread.', '', '₹/kWh', '', 'If above spread, arbitrage alone cannot pay back.', '', ''),
 ('Tax depreciation (WDV)', '=Dep_Base*Dep_Rate*(1-Dep_Rate)^(t-1)', 'Written-down-value depreciation.', 'Depreciable cost, rate', '₹ lakh', '', 'Tax shield.', 'Rate↑ → earlier shield', ''),
 ('Break-even price', '=BE_Factor*CAPEX_Base_Total/Rated_kWh', 'All-in ₹/kWh at which Base-Case NPV = 0 (NPV is linear in price).', 'NPV sensitivity to price', '₹/kWh', '', 'Maximum price to accept in negotiation.', '', ''),
 ('Supplier weighted score', '=SUMPRODUCT(weights,scores)/SUM(weights)', 'Weighted average of 1–5 scores.', 'Weights, scores', '0–5', '', 'Objective ranking.', '', ''),
 ('Configuration NPV proxy', '=(Benefit−OPEX)×growing-annuity factor − CAPEX', 'Screening value of alternative sizes.', 'Benefit, OPEX, WACC, growth', '₹ lakh', '', 'Ranks sizes before full modelling.', '', ''),
]
r = 5
for f_ in FD:
    for j, v in enumerate(f_):
        cc = txt(ws, f'{CL(1+j)}{r}', v, size=9, bold=(j == 0))
        if isinstance(v, str) and v.startswith('='): cc.data_type = 's'
    ws.row_dimensions[r].height = 36; r += 1
ws.freeze_panes = 'B5'

# ================================================================ IMPACT
ws = WS['Impact']
title(ws, 'Impact Analysis – What Drives BESS Economics', 'Quantitative examples are live formulas based on the current model (₹ lakh unless stated). ΔNPV values come from the Engine re-run of the full model.')
setw(ws, {'A': 4, 'B': 26, 'C': 40, 'D': 40, 'E': 14, 'F': 52, 'G': 44})
hdr(ws, 4, 1, ['#', 'Parameter', 'Technical impact', 'Financial impact', 'Direction', 'Quantitative example (live)', 'Buyer decision implication'])
def sens_txt(n_, low_lab, high_lab):
    sr_ = SENS_ROW[n_]
    return f'="{low_lab}: ΔNPV "&TEXT(Scenarios!F{sr_},"+#,##0.0;-#,##0.0")&" lakh; {high_lab}: ΔNPV "&TEXT(Scenarios!G{sr_},"+#,##0.0;-#,##0.0")&" lakh"'
IM = [
 ('Battery price reduction', 'None directly; cheaper cells may mean lower quality.', 'Largest single driver of NPV and payback.', '↓ price → ↑ NPV', sens_txt('L_CapexF', 'Price +10%', 'Price −10%'), 'Negotiate to below the break-even price (Scenarios §D); never trade price for unnamed cells.'),
 ('Electricity tariff increase', 'None.', 'Raises value of every avoided kWh and kVA.', '↑ tariff → ↑ NPV', sens_txt('L_TariffF', 'Tariff −5%', 'Tariff +5%'), 'Tariff hikes help, but do not buy on expected hikes alone.'),
 ('Peak vs off-peak spread', 'None.', 'Arbitrage margin = spread − RTE losses.', '↑ spread → ↑ benefit', '="Each +₹0.50/kWh spread adds ≈ ₹"&TEXT(ArbE_Y1*0.5/100000,"0.0")&" lakh/yr (Y1)"', 'Check SERC ToD design; HERC is revising ToD.'),
 ('Round-trip efficiency', 'Losses become heat → HVAC load.', 'Lower RTE increases charging cost.', '↑ RTE → ↑ NPV', sens_txt('L_RTE', 'RTE 85%', 'RTE 90%'), 'Insist on guaranteed AC-AC RTE incl. auxiliaries with LDs.'),
 ('Battery degradation', 'Capacity fades; earlier augmentation.', 'Less energy sold; augmentation CAPEX.', '↑ fade → ↓ NPV', sens_txt('L_DegF', 'Fade ×1.3', 'Fade ×0.8'), 'Require year-by-year capacity guarantee aligned with your duty cycle.'),
 ('Cycles per year', 'More cycles = more ageing.', 'More arbitrage revenue if spread > degradation cost.', '↑ cycles → mixed', sens_txt('L_Cycles', '280 cycles', '350 cycles'), 'Only cycle when spread exceeds break-even + degradation cost (ChargeEcon).'),
 ('Depth of discharge', 'Higher DoD → more usable energy, faster wear.', 'More kWh per cycle.', '↑ DoD → ↑ revenue, ↑ wear', '="+5 pts DoD adds ≈ ₹"&TEXT(Arb_Y1*0.05/DoD/100000,"0.0")&" lakh/yr arbitrage (if window not binding)"', 'Use supplier-warranted DoD, not marketing DoD.'),
 ('Charging source', 'Solar charging avoids grid draw.', 'Surplus solar is far cheaper than grid charging.', 'Solar → ↑ margin', '="Per 1 lakh kWh charged from surplus solar: saving ₹"&TEXT((P_Chg-Solar_Opp)*100000/100000,"0.0")&" lakh"', 'Valuable only when solar is actually surplus (often not in large plants).'),
 ('Battery chemistry', 'LFP: safer, longer life; NMC: denser, hotter.', 'Changes price, life, RTE.', 'LFP preferred', '="Chemistry selected: "&Chem', 'Choose LFP for C&I unless space is critical.'),
 ('Ambient temperature', 'Each 10°C above 25°C roughly accelerates ageing.', 'Faster fade, higher HVAC cost.', '↑ temp → ↓ NPV', '="Temperature factor "&TEXT(Temp_F,"0.00")&" gives first-year fade of "&TEXT(Fade_Y1,"0.00%")', 'Shade, liquid cooling, verified HVAC sizing for 45°C+.'),
 ('HVAC consumption', 'Runs 24×7 regardless of cycling.', 'Direct energy cost.', '↑ aux → ↓ NPV', '="Each +10 kWh/day auxiliary costs ≈ ₹"&TEXT(10*365*P_Norm/100000,"0.00")&" lakh/yr"', 'Get measured auxiliary load in the guarantee.'),
 ('Power-to-energy ratio', 'Higher kW/kWh = faster response.', 'MD savings scale with kW; arbitrage with kWh.', 'Depends on value stack', '="Best size by NPV proxy: "&Best_Config&"; current: "&Cur_Config', 'Size kW for MD shaving, kWh for the peak window – no larger.'),
 ('Interest rate', 'None.', 'Changes WACC, equity returns, DSCR.', '↑ rate → ↓ NPV', sens_txt('L_Rate', 'Rate 11%', 'Rate 8.5%'), 'Explore green-loan / priority-sector rates.'),
 ('Battery augmentation', 'Restores capacity mid-life.', 'Extra CAPEX but protects revenue.', 'Trade-off', '="Lifetime augmentation ₹"&TEXT(Aug_Total/100000,"0.0")&" lakh in "&Aug_Count&" events"', 'Lock augmentation price & compatibility in the LTSA.'),
 ('Project life', 'Longer life → more cycles & ageing.', 'More years of savings.', '↑ life → ↑ NPV', sens_txt('L_Life', '12 years', '18 years'), 'Do not assume life beyond warranted throughput.'),
 ('Warranty period', 'None.', 'Transfers degradation risk to supplier.', 'Longer → lower risk', '="Warranty "&Warr_Yrs&" yrs at "&TEXT(Warr_SOH,"0%")&" – modelled breaches: "&Warr_Breach', 'Prefer 10-yr capacity warranty backed in India.'),
 ('Grid availability (outages)', 'Battery supplies critical load in island mode.', 'Avoided DG fuel.', '↑ outages → ↑ value', '="+50 outage hours/yr adds ≈ ₹"&TEXT(50/Outage_Dur*MIN(Crit_kW*Outage_Dur,EdFull*SOC_Avail)*(DG_Cost-P_Norm/L_RTE)/100000,"0.0")&" lakh/yr"', 'Use your DG log; budget grid-forming PCS + ATS.'),
 ('Demand charges', 'Requires accurate 15-min peak control.', 'MD saving = kVA × ₹/kVA × 12.', '↑ demand charge → ↑ NPV', '="+₹50/kVA-month adds ≈ ₹"&TEXT(ShaveKVA*50*12*Demand_Realisation/100000,"0.0")&" lakh/yr"', 'Confirm billing basis (recorded MD vs contract demand).'),
 ('Solar integration', 'BESS can absorb surplus solar.', 'Value only for genuinely surplus kWh.', '↑ surplus → ↑ value', '="Modelled surplus solar: "&TEXT(Solar_Surplus_Raw,"#,##0")&" kWh/yr"', 'Run hourly solar vs load before counting this stream.'),
 ('Regulatory changes', 'Safety rules add design/audit scope from Apr-2027.', 'ToD redesign can widen or narrow spread.', 'Uncertain', '="ToD peak multiplier 1.2→1.3 would add ≈ ₹"&TEXT(ArbE_Y1*Conv*Rate_Live*0.1/100000,"0.0")&" lakh/yr"', 'Build CEA Chapter XA compliance into the contract; re-run model when HERC revises ToD.'),
]
r = 5
for i, im in enumerate(IM):
    put(ws, f'A{r}', i + 1, 'calc', 'int')
    txt(ws, f'B{r}', im[0], bold=True); txt(ws, f'C{r}', im[1], size=9); txt(ws, f'D{r}', im[2], size=9); txt(ws, f'E{r}', im[3], size=9)
    put(ws, f'F{r}', im[4], 'link'); ws[f'F{r}'].alignment = WRAP
    txt(ws, f'G{r}', im[5], size=9); ws.row_dimensions[r].height = 40; r += 1
ws.freeze_panes = 'C5'

# ================================================================ REPORT
ws = WS['Report']
title(ws, 'Investment Recommendation – Technical & Commercial BESS Buyer Evaluation', 'Auto-generated from the live model. Re-read after entering your own data.')
setw(ws, {'A': 34, 'B': 120})
RP = [
 ('VERDICT', '=Dashboard!B4&" – "&IF(Dashboard!B4="ATTRACTIVE","proceed to negotiation and due diligence.",IF(Dashboard!B4="MARGINAL","proceed only if the price falls to break-even or the value stack improves.","do not buy at the current price and value stack."))'),
 ('1. Is purchasing a BESS commercially viable?', '="In the "&Scen_Sel&" scenario the project NPV is ₹"&TEXT(NPV,"#,##0.0")&" lakh at a "&TEXT(WACC,"0.0%")&" WACC, project IRR "&IF(ISNUMBER(IRR_Proj),TEXT(IRR_Proj,"0.0%"),"n/a")&", equity IRR "&IF(ISNUMBER(IRR_Eq),TEXT(IRR_Eq,"0.0%"),"n/a")&" and simple payback "&IF(ISNUMBER(Payback),TEXT(Payback,"0.0")&" years",Payback)&". Scenario NPVs (Conservative / Base / Optimistic): "&TEXT(Scen_NPV_Cons,"#,##0")&" / "&TEXT(Scen_NPV_Base,"#,##0")&" / "&TEXT(Scen_NPV_Opt,"#,##0")&" ₹ lakh."'),
 ('2. Actual cost of ownership', '="Up-front cost ₹"&TEXT(CAPEX_Live/100000,"#,##0.0")&" lakh ("&TEXT(Cost_per_kWh,"#,##0")&" ₹/kWh rated, "&TEXT(Cost_per_Usable,"#,##0")&" ₹/kWh usable). Lifetime O&M + augmentation + PCS replacement ₹"&TEXT(Lifetime_OPEX,"#,##0.0")&" lakh. Levelised cost of storage ₹"&TEXT(LCOS,"0.00")&"/kWh incl. charging energy (₹"&TEXT(LCOS_ExChg,"0.00")&"/kWh excluding charging)."'),
 ('3. Money saved or earned', '="Year 1: bill savings ₹"&TEXT(CashFlow!D15,"#,##0.0")&" lakh + avoided DG ₹"&TEXT(CashFlow!D16,"#,##0.0")&" lakh + other ₹"&TEXT(CashFlow!D17,"#,##0.0")&" lakh, less O&M ₹"&TEXT(-CashFlow!D20,"#,##0.0")&" lakh. Lifetime net post-tax cash ₹"&TEXT(Profit_Life,"#,##0.0")&" lakh (ROI "&TEXT(ROI,"0%")&")."'),
 ('4. Capacity and power rating to buy', '="Current configuration "&Cur_Config&". Screening on the Sizing sheet ranks "&Best_Config&" best by NPV proxy. Demand-charge and DG savings scale with kW, arbitrage with kWh that fits inside the "&Dis_Hours&"-hour discharge window – size energy to the window and power to the MD target, not larger."'),
 ('5. Payback, ROI, IRR, NPV, lifetime profit', '="Payback "&IF(ISNUMBER(Payback),TEXT(Payback,"0.0")&" yrs",Payback)&"; discounted payback "&IF(ISNUMBER(Payback_Disc),TEXT(Payback_Disc,"0.0")&" yrs",Payback_Disc)&"; ROI "&TEXT(ROI,"0%")&"; NPV ₹"&TEXT(NPV,"#,##0.0")&" lakh; lifetime profit ₹"&TEXT(Profit_Life,"#,##0.0")&" lakh; minimum DSCR "&IF(ISNUMBER(DSCR_Min),TEXT(DSCR_Min,"0.00")&"x","-")&"."'),
 ('6. Effect of degradation, efficiency, tariffs, charging cost', '="Largest NPV driver: "&Top_Driver&". First-year fade "&TEXT(Fade_Y1,"0.0%")&"; SOH first below 80% in year "&Yr80&"; "&Aug_Count&" augmentation event(s). ToD spread ₹"&TEXT(Spread,"0.00")&"/kWh vs storage cost excl. charging ₹"&TEXT(LCOS_ExChg,"0.00")&"/kWh and degradation cost ₹"&TEXT(Deg_Cost_kWh,"0.00")&"/kWh – "&IF(Econ_Margin_kWh<0,"pure arbitrage does NOT cover battery wear; value must come from MD shaving and DG replacement.","arbitrage covers battery wear.")'),
 ('7. Risks to evaluate before signing', '="Open high-risk due-diligence items: "&DD_High_Open&"; high contract gaps: "&CT_High&"; clauses not yet reviewed: "&CT_Pending&". Key risks: ToD redesign by HERC, demand-charge billing basis, cell-price volatility (prices rose in 2026), fire safety & CEA Chapter XA compliance from 1-Apr-2027, warranty enforceability in India, augmentation pricing, GST input-credit eligibility."'),
 ('8. Technology, supplier, commercial model', '="Technology: LFP, containerised, AC-coupled for retrofit (DC-coupled only with new solar). Supplier: highest weighted score on the Suppliers sheet, subject to named Tier-1 cells, UL 9540A and a 10-year capacity warranty backed in India. Commercial model: turnkey EPC with a single-point performance guarantee plus a fixed-price LTSA incl. augmentation; if NPV stays negative, ask suppliers for an energy-storage-as-a-service / lease offer that transfers price and degradation risk."'),
 ('Break-even price', '="NPV turns positive at an all-in cost of about ₹"&IF(ISNUMBER(BE_Cost_kWh),TEXT(BE_Cost_kWh,"#,##0"),"n/a")&" per kWh rated (₹"&IF(ISNUMBER(BE_Cost_Total),TEXT(BE_Cost_Total,"#,##0.0"),"n/a")&" lakh in total), i.e. "&IF(ISNUMBER(BE_Change),TEXT(BE_Change,"+0%;-0%"),"n/a")&" versus the current quote."'),
 ('Conditions to proceed', '="(1) Replace all yellow assumptions with quotes and your 15-min meter data; (2) confirm demand-charge basis and ToD periods with DHBVN/UHBVN; (3) quote at or below break-even; (4) zero High-risk items open on DueDiligence and zero High gaps on Contract; (5) model integrity: "&Dashboard!B'+str(KPI_ROWS['Model integrity checks'])+'&"."'),
]
r = 4
for k_, f in RP:
    txt(ws, f'A{r}', k_, bold=True)
    put(ws, f'B{r}', f, 'link'); ws[f'B{r}'].alignment = WRAP; ws[f'B{r}'].border = Border()
    ws.row_dimensions[r].height = 62; r += 1
ws['B4'].font = Font(name=FN, bold=True, color=NAVY, size=12)

# ---------------- protection & final ordering
for s_ in ['Dashboard', 'CashFlow', 'Degradation', 'Engine']:
    WS[s_].protection.sheet = True
    WS[s_].protection.formatCells = False; WS[s_].protection.formatColumns = False; WS[s_].protection.formatRows = False
for s_ in SHEETS:
    WS[s_].sheet_properties.tabColor = {'Dashboard': '1F3864', 'Inputs': '0000FF', 'Tariff': '0000FF', 'CAPEX': '0000FF', 'OPEX': '0000FF', 'Scenarios': 'FFC000', 'Report': '00B050', 'Engine': '808080'}.get(s_, '9DC3E6')
wb.active = 1
OUT = os.path.join(HERE, '..', 'BESS_Buyer_Evaluation_Model_India.xlsx')
wb.save(OUT)
print('saved', OUT, len(NAMES))
