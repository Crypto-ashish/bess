# -*- coding: utf-8 -*-
"""Part 2: Scenarios levers, CAPEX, OPEX, Sizing, ChargeEcon, Revenue, Degradation, CashFlow."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'build1.py'), encoding='utf-8').read())

# ================================================================ SCENARIOS (lever table first – defines L_ names)
ws = WS['Scenarios']
title(ws, 'Sheet 11 – Scenario & Sensitivity Analysis',
      'Pick the active scenario in B4 – the whole workbook recalculates. Edit Conservative / Optimistic values (blue). Base values are linked to the Inputs sheet (green). Results below are computed by the Engine sheet, which re-runs the full 20-year model for every case.')
setw(ws, {'A': 40, 'B': 16, 'C': 16, 'D': 16, 'E': 16, 'F': 16, 'G': 16, 'H': 16, 'I': 16, 'J': 16, 'K': 16, 'L': 16, 'M': 16, 'N': 16})
txt(ws, 'A4', 'ACTIVE SCENARIO (drives the whole model) →', bold=True)
put(ws, 'B4', 'Base Case', 'in', bold=True); ws['B4'].fill = FILL(YEL)
dv_list(ws, 'B4', ['Conservative', 'Base Case', 'Optimistic'])
nm('Scen_Sel', ws, 'B4')
hdr(ws, 6, 1, ['Lever', 'Unit', 'Conservative', 'Base Case', 'Optimistic', 'LIVE value used', 'Note'])
LEV = [
 ('L_CapexF', 'Battery / project purchase price (× base CAPEX)', 'x', 1.10, '=1', 0.90, 'num2', 'Cell prices rebounded in 2026 (Crisil: $70–75/kWh).'),
 ('L_TariffF', 'Electricity tariff level (× base tariff)', 'x', 0.95, '=1', 1.05, 'num2', 'Scales energy and demand charges.'),
 ('L_Esc', 'Tariff escalation', '%/yr', 0.01, '=Esc_Base', 0.045, 'pct', ''),
 ('L_RTE', 'Round-trip efficiency (AC-AC)', '%', 0.85, '=RTE_Base', 0.90, 'pct', ''),
 ('L_DegF', 'Degradation stress (× base fade)', 'x', 1.30, '=1', 0.80, 'num2', ''),
 ('L_Cycles', 'Annual cycles', 'cycles/yr', 280, '=Cycles_Base', 350, 'num', ''),
 ('L_OMF', 'O&M expenses (× base OPEX)', 'x', 1.20, '=1', 0.90, 'num2', ''),
 ('L_Rate', 'Financing interest rate', '%', 0.11, '=Rate_Base', 0.085, 'pct', 'Also changes WACC (discount rate).'),
 ('L_CycLife', 'Battery cycle life', 'cycles', 5000, '=CycLife_Base', 8000, 'num', ''),
 ('L_Life', 'Project life', 'years', 12, '=Life_Base', 18, 'int', 'Max 20.'),
]
LEV_ROW = {}
for i, (n_, lab, unit, lo, base, hi, fm, note) in enumerate(LEV):
    rr = 7 + i
    txt(ws, f'A{rr}', lab, wrap=False); txt(ws, f'B{rr}', unit, wrap=False)
    put(ws, f'C{rr}', lo, 'in', fm); put(ws, f'D{rr}', base, 'link', fm); put(ws, f'E{rr}', hi, 'in', fm)
    put(ws, f'F{rr}', f'=INDEX(C{rr}:E{rr},MATCH(Scen_Sel,$C$6:$E$6,0))', 'calc', fm, bold=True)
    txt(ws, f'G{rr}', note, size=9, wrap=False)
    nm(n_, ws, f'F{rr}'); LEV_ROW[n_] = rr
LEV_LAST = 16

# ================================================================ CAPEX
ws = WS['CAPEX']
title(ws, 'Sheet 5 – CAPEX: Complete Purchase & Installation Cost',
      'Line-item rates are ESTIMATES built to sit inside the researched 2026 Indian C&I installed-cost range (₹15,000–25,000/kWh for 2 MWh+ systems; Benchmarks sheet). Replace every blue cell with your supplier quotation.')
setw(ws, {'A': 44, 'B': 24, 'C': 12, 'D': 14, 'E': 12, 'F': 16, 'G': 9, 'H': 14, 'I': 16, 'J': 70})
hdr(ws, 4, 1, ['Item', 'Category', 'Cost basis', 'Rate (₹)', 'Quantity', 'Cost ex-GST (₹)', 'GST %', 'GST (₹)', 'Cost incl. GST (₹)', 'Basis of estimate / verification note'])
CX = [
 ('Battery cells (LFP)', 'Battery DC block', '₹/kWh', 6500, 'Crisil: battery prices $50–55/kWh (2025) → $70–75/kWh (2026). ₹6,500/kWh ≈ $74 at ₹88/$. Estimate – verify.', 'bat'),
 ('Battery modules & racks', 'Battery DC block', '₹/kWh', 1500, 'Estimate.', 'bat'),
 ('Battery containers / enclosures', 'Battery DC block', '₹/kWh', 1000, 'Estimate (20-ft liquid/air-cooled container).', 'bat'),
 ('Battery management system (BMS)', 'Battery DC block', '₹/kWh', 500, 'Estimate.', 'bat'),
 ('HVAC & thermal management', 'Battery DC block', '₹/kWh', 600, 'Estimate.', 'bat'),
 ('Fire detection & suppression', 'Battery DC block', '₹/kWh', 500, 'Estimate. CEA 2026 safety rules require fire systems + third-party audit.', 'bat'),
 ('Power conversion system (PCS)', 'Power conversion & controls', '₹/kW', 4000, 'Estimate – bidirectional PCS, grid-forming if islanding is required.', 'pcs'),
 ('Energy management system (EMS)', 'Power conversion & controls', 'Lump sum', 800000, 'Estimate – include ToD/MD-shaving algorithms and API.', ''),
 ('SCADA & remote monitoring', 'Power conversion & controls', 'Lump sum', 400000, 'Estimate.', ''),
 ('Metering (bidirectional / ABT)', 'Power conversion & controls', 'Lump sum', 200000, 'Estimate.', ''),
 ('Transformer (step-up to 11 kV)', 'Electrical balance of system', '₹/kW', 2200, 'Estimate.', ''),
 ('HT switchgear (RMU / VCB panel)', 'Electrical balance of system', 'Lump sum', 1200000, 'Estimate.', ''),
 ('Protection systems & relays', 'Electrical balance of system', 'Lump sum', 400000, 'Estimate.', ''),
 ('Cables & busbars', 'Electrical balance of system', '₹/kW', 800, 'Estimate.', ''),
 ('Use-case add-ons (from Revenue sheet)', 'Electrical balance of system', 'Lump sum', '=Addon_Total', 'Linked: e.g. islanding / ATS for DG replacement.', ''),
 ('Civil works & foundations', 'Civil & installation', 'Lump sum', 1000000, 'Estimate.', ''),
 ('Installation & erection', 'Civil & installation', 'Lump sum', 1000000, 'Estimate.', ''),
 ('Transportation & logistics', 'Civil & installation', 'Lump sum', 400000, 'Estimate.', ''),
 ('Engineering & design', 'Soft costs & approvals', 'Lump sum', 500000, 'Estimate.', ''),
 ('Testing & commissioning', 'Soft costs & approvals', 'Lump sum', 400000, 'Estimate.', ''),
 ('Grid connectivity / DISCOM charges', 'Soft costs & approvals', 'Lump sum', 300000, 'Estimate – depends on DISCOM.', ''),
 ('Approvals (CEIG, fire NOC, 3rd-party fire audit)', 'Soft costs & approvals', 'Lump sum', 300000, 'Estimate.', ''),
 ('Land', 'Soft costs & approvals', 'Lump sum', 0, 'Own premises assumed.', 'land'),
 ('Insurance during construction (transit + EAR)', 'Soft costs & approvals', 'Lump sum', 100000, 'Estimate.', ''),
]
r = 5; CX0 = r
for item, cat, basis, rate, note, flag in CX:
    txt(ws, f'A{r}', item, wrap=False); txt(ws, f'B{r}', cat, wrap=False, size=9); txt(ws, f'C{r}', basis, wrap=False)
    put(ws, f'D{r}', rate, 'link' if isinstance(rate, str) else 'in', 'num', verify=not isinstance(rate, str))
    put(ws, f'E{r}', '=Rated_kWh' if basis == '₹/kWh' else ('=Rated_kW' if basis == '₹/kW' else 1), 'calc', 'num')
    put(ws, f'F{r}', f'=D{r}*E{r}', 'calc', 'rs')
    put(ws, f'G{r}', '=GST_Rate', 'link', 'pct')
    put(ws, f'H{r}', f'=F{r}*G{r}', 'calc', 'rs'); put(ws, f'I{r}', f'=F{r}+H{r}', 'calc', 'rs')
    txt(ws, f'J{r}', note, size=9, wrap=False)
    if flag == 'pcs': nm('PCS_Capex', ws, f'F{r}')
    if flag == 'land': nm('Land_Cost', ws, f'F{r}')
    r += 1
CX1 = r - 1
txt(ws, f'A{r}', 'Subtotal (before contingency)', bold=True)
put(ws, f'F{r}', f'=SUM(F{CX0}:F{CX1})', 'calc', 'rs', bold=True); put(ws, f'H{r}', f'=SUM(H{CX0}:H{CX1})', 'calc', 'rs'); put(ws, f'I{r}', f'=SUM(I{CX0}:I{CX1})', 'calc', 'rs')
SUB = r; r += 1
txt(ws, f'A{r}', 'Contingency (% of subtotal)')
put(ws, f'D{r}', 0.05, 'in', 'pct', verify=True); nm('Cont_Pct', ws, f'D{r}')
put(ws, f'F{r}', f'=F{SUB}*D{r}', 'calc', 'rs'); put(ws, f'G{r}', '=GST_Rate', 'link', 'pct'); put(ws, f'H{r}', f'=F{r}*G{r}', 'calc', 'rs'); put(ws, f'I{r}', f'=F{r}+H{r}', 'calc', 'rs')
CONT = r; r += 2
SUMS = [
 ('Total equipment cost (ex-GST)', f'=SUMIF($B${CX0}:$B${CX1},"Battery DC block",$F${CX0}:$F${CX1})+SUMIF($B${CX0}:$B${CX1},"Power conversion & controls",$F${CX0}:$F${CX1})+SUMIF($B${CX0}:$B${CX1},"Electrical balance of system",$F${CX0}:$F${CX1})', 'Equip_Cost', 'rs'),
 ('Total installation cost (civil, erection, logistics)', f'=SUMIF($B${CX0}:$B${CX1},"Civil & installation",$F${CX0}:$F${CX1})', 'Install_Cost', 'rs'),
 ('Total soft costs (engineering, approvals, land, insurance)', f'=SUMIF($B${CX0}:$B${CX1},"Soft costs & approvals",$F${CX0}:$F${CX1})', 'Soft_Cost', 'rs'),
 ('Contingency', f'=F{CONT}', 'Cont_Cost', 'rs'),
 ('Total project cost ex-GST', f'=F{SUB}+F{CONT}', 'Total_ExGST', 'rs'),
 ('Total GST payable', f'=H{SUB}+H{CONT}', 'GST_Total', 'rs'),
 ('GST not recoverable as input credit', '=IF(GST_ITC="Yes",0,GST_Total)', 'GST_Cost', 'rs'),
 ('TOTAL PROJECT COST – base (cost to buyer)', '=Total_ExGST+GST_Cost', 'CAPEX_Base_Total', 'rs'),
 ('Price lever applied (Scenarios)', '=L_CapexF', None, 'num2'),
 ('TOTAL PROJECT COST – LIVE (used in cash flow)', '=CAPEX_Base_Total*L_CapexF', 'CAPEX_Live', 'rs'),
 ('Up-front cash incl. GST (before any ITC refund)', '=(Total_ExGST+GST_Total)*L_CapexF', 'CAPEX_Cash', 'rs'),
 ('Cost per kWh of rated capacity (₹/kWh)', '=CAPEX_Live/Rated_kWh', 'Cost_per_kWh', 'rs'),
 ('Cost per kW of rated power (₹/kW)', '=CAPEX_Live/Rated_kW', 'Cost_per_kW', 'rs'),
 ('Cost per usable kWh (₹/kWh usable at BoL)', '=CAPEX_Live/Usable_BoL', 'Cost_per_Usable', 'rs'),
 ('Battery DC-block cost (ex-GST, base) – used for residual value & degradation cost', f'=SUMIF($B${CX0}:$B${CX1},"Battery DC block",$F${CX0}:$F${CX1})', 'Battery_Capex', 'rs'),
 ('Effective GST/contingency ratios (for Sizing cost curves)', '=IF(Total_ExGST>0,GST_Total/Total_ExGST,0)', 'GST_Eff', 'pct'),
 ('Sum of ₹/kWh rates', f'=SUMIF($C${CX0}:$C${CX1},"₹/kWh",$D${CX0}:$D${CX1})', 'E_Rate_Sum', 'rs'),
 ('Sum of ₹/kW rates', f'=SUMIF($C${CX0}:$C${CX1},"₹/kW",$D${CX0}:$D${CX1})', 'P_Rate_Sum', 'rs'),
 ('Sum of lump sums (₹)', f'=SUMIF($C${CX0}:$C${CX1},"Lump sum",$F${CX0}:$F${CX1})', 'Lump_Sum', 'rs'),
 ('Benchmark check: base ₹/kWh vs researched C&I range ₹15,000–25,000/kWh (2 MWh+)', '=IF(AND(CAPEX_Base_Total/Rated_kWh>=15000,CAPEX_Base_Total/Rated_kWh<=25000),"Within range",IF(CAPEX_Base_Total/Rated_kWh<15000,"Below range – check scope","Above range – negotiate / check scope"))', None, 'gen'),
]
for lab, f, n_, fm in SUMS:
    txt(ws, f'A{r}', lab, bold=n_ in ('CAPEX_Base_Total', 'CAPEX_Live'), wrap=False)
    put(ws, f'F{r}', f, 'calc', fm, bold=n_ in ('CAPEX_Base_Total', 'CAPEX_Live'))
    if n_: nm(n_, ws, f'F{r}')
    r += 1
r += 1
sect(ws, r, 'CAPEX breakdown by category (feeds dashboard chart, ₹ lakh, live)', 10); r += 1
hdr(ws, r, 1, ['Category', '₹ lakh']); r += 1
CATS = ['Battery DC block', 'Power conversion & controls', 'Electrical balance of system', 'Civil & installation', 'Soft costs & approvals']
CAT0 = r
for c_ in CATS:
    txt(ws, f'A{r}', c_, wrap=False)
    put(ws, f'B{r}', f'=SUMIF($B${CX0}:$B${CX1},A{r},$F${CX0}:$F${CX1})*L_CapexF/100000', 'calc', 'lakh'); r += 1
txt(ws, f'A{r}', 'Contingency'); put(ws, f'B{r}', '=Cont_Cost*L_CapexF/100000', 'calc', 'lakh'); r += 1
txt(ws, f'A{r}', 'Non-recoverable GST'); put(ws, f'B{r}', '=GST_Cost*L_CapexF/100000', 'calc', 'lakh'); r += 1
CAT1 = r - 1
txt(ws, f'A{r}', 'Total', bold=True); put(ws, f'B{r}', f'=SUM(B{CAT0}:B{CAT1})', 'calc', 'lakh', bold=True)
put(ws, f'C{r}', '=IF(ABS(B' + str(r) + '-CAPEX_Live/100000)<0.001,"OK","CHECK")', 'calc'); r += 2
CAPEX_CAT = (CAT0, CAT1)

sect(ws, r, 'Turnkey EPC vs equipment-only purchase', 10); r += 1
TK = [('EPC margin embedded in turnkey equipment prices', 0.07, 'EPC_Margin', 'pct'),
      ('Premium if buyer self-manages installation & approvals', 0.10, 'Self_Prem', 'pct'),
      ('Buyer project-management cost (% of total)', 0.03, 'Buyer_PM', 'pct')]
for lab, v, n_, fm in TK:
    txt(ws, f'A{r}', lab, wrap=False); put(ws, f'D{r}', v, 'in', fm, verify=True); nm(n_, ws, f'D{r}'); r += 1
hdr(ws, r, 1, ['', 'Turnkey EPC', 'Equipment-only']); r += 1
TKR = [('Equipment', '=Equip_Cost', '=Equip_Cost*(1-EPC_Margin)'),
       ('Installation', '=Install_Cost', '=Install_Cost*(1+Self_Prem)'),
       ('Soft costs', '=Soft_Cost', '=Soft_Cost*(1+Self_Prem)'),
       ('Contingency', '=Cont_Cost', f'=(B{r}*0+Equip_Cost*(1-EPC_Margin)+Install_Cost*(1+Self_Prem)+Soft_Cost*(1+Self_Prem))*Cont_Pct*1.5'),
       ('Buyer project management', '=0', f'=(Equip_Cost*(1-EPC_Margin)+Install_Cost*(1+Self_Prem)+Soft_Cost*(1+Self_Prem))*Buyer_PM')]
T0 = r
for lab, f1, f2 in TKR:
    txt(ws, f'A{r}', lab); put(ws, f'B{r}', f1, 'calc', 'rs'); put(ws, f'C{r}', f2, 'calc', 'rs'); r += 1
txt(ws, f'A{r}', 'Total ex-GST', bold=True); put(ws, f'B{r}', f'=SUM(B{T0}:B{r-1})', 'calc', 'rs', bold=True); put(ws, f'C{r}', f'=SUM(C{T0}:C{r-1})', 'calc', 'rs', bold=True); r += 1
txt(ws, f'A{r}', 'Difference (equipment-only minus turnkey)'); put(ws, f'C{r}', f'=C{r-1}-B{r-1}', 'calc', 'rs'); r += 1
txt(ws, f'A{r}', 'Interpretation: equipment-only can look cheaper on paper, but the buyer carries interface risk (PCS–BMS–EMS integration, performance guarantees split between vendors, CEA/fire approvals). Contingency is raised 1.5× for that reason. Prefer turnkey with a single-point performance guarantee unless you have an in-house electrical EPC team.', size=9)
ws.merge_cells(f'A{r}:J{r}'); ws.row_dimensions[r].height = 40
ws.freeze_panes = 'B5'

# ================================================================ OPEX
ws = WS['OPEX']
title(ws, 'Sheet 6 – OPEX & Annual Operating Cost', 'Year-1 costs, escalated at the O&M escalation rate. Memo lines are calculated elsewhere and are NOT added again (no double counting).')
setw(ws, {'A': 44, 'B': 16, 'C': 14, 'D': 16, 'E': 70})
hdr(ws, 4, 1, ['Cost item', 'Basis', 'Input', 'Year-1 cost (₹, live)', 'Note'])
OX = [('Preventive maintenance', '% of CAPEX', 0.003, 'Estimate – industry practice ~1–2% of capex/yr for total O&M.'),
      ('Corrective maintenance', '% of CAPEX', 0.0015, 'Estimate.'),
      ('AMC / long-term service agreement fee', '% of CAPEX', 0.003, 'Estimate – negotiate fixed LTSA price.'),
      ('EMS / software / cloud fees', '₹ per year', 150000, 'Estimate.'),
      ('Insurance (operational all-risk)', '% of CAPEX', 0.003, 'Estimate – get insurer quote; fire risk drives premium.'),
      ('Security', '₹ per year', 0, 'Inside existing plant security.'),
      ('Remote monitoring', '₹ per year', 50000, 'Estimate.'),
      ('Manpower (share of electrical staff)', '₹ per year', 120000, 'Estimate.'),
      ('Replacement parts & consumables', '% of CAPEX', 0.001, 'Estimate (fans, filters, fuses, sensors).'),
      ('Other operating expenses', '₹ per year', 50000, 'Estimate.'),
      ('HVAC & auxiliary electricity (memo)', 'Memo', '=Aux_Y1', 'Counted in Sheet 7 charging economics – not added here.'),
      ('Battery augmentation (memo, lifetime avg/yr)', 'Memo', '=SUM(Degradation!K7:K26)/MAX(1,L_Life)', 'From Sheet 9 – in cash flow separately.'),
      ('Inverter / PCS replacement (memo)', 'Memo', '=IF(PCS_Repl_Year<=L_Life,PCS_Repl_Cost,0)', 'Year set on Inputs – in cash flow separately.')]
r = 5; OX0 = r
for lab, basis, v, note in OX:
    txt(ws, f'A{r}', lab, wrap=False); txt(ws, f'B{r}', basis, wrap=False)
    if basis == 'Memo':
        put(ws, f'C{r}', v, 'link', 'rs')
        put(ws, f'D{r}', f'=C{r}', 'calc', 'rs'); ws[f'D{r}'].font = Font(name=FN, italic=True, color='808080', size=10)
    else:
        put(ws, f'C{r}', v, 'in', 'pct2' if basis.startswith('%') else 'num', verify=True)
        put(ws, f'D{r}', f'=IF(B{r}="% of CAPEX",C{r}*CAPEX_Live,C{r})*L_OMF', 'calc', 'rs')
    txt(ws, f'E{r}', note, size=9, wrap=False); r += 1
OX1 = r - 1
txt(ws, f'A{r}', 'TOTAL YEAR-1 OPEX (excl. memo lines)', bold=True)
put(ws, f'D{r}', f'=SUMIF(B{OX0}:B{OX1},"<>Memo",D{OX0}:D{OX1})', 'calc', 'rs', bold=True); nm('OPEX_Y1', ws, f'D{r}'); r += 1
txt(ws, f'A{r}', '% of CAPEX items (sum)'); put(ws, f'C{r}', f'=SUMIF(B{OX0}:B{OX1},"% of CAPEX",C{OX0}:C{OX1})', 'calc', 'pct2'); nm('OPEX_Pct', ws, f'C{r}'); r += 1
txt(ws, f'A{r}', 'Fixed ₹ per year items (sum)'); put(ws, f'C{r}', f'=SUMIF(B{OX0}:B{OX1},"₹ per year",C{OX0}:C{OX1})', 'calc', 'rs'); nm('OPEX_Fixed', ws, f'C{r}'); r += 1
txt(ws, f'A{r}', 'Check: OPEX_Y1 = (pct × CAPEX + fixed) × lever'); put(ws, f'D{r}', '=IF(ABS(OPEX_Y1-(OPEX_Pct*CAPEX_Live+OPEX_Fixed)*L_OMF)<1,"OK","CHECK")', 'calc'); r += 1
txt(ws, f'A{r}', 'Year-1 OPEX as % of CAPEX'); put(ws, f'D{r}', '=OPEX_Y1/CAPEX_Live', 'calc', 'pct2'); r += 2
sect(ws, r, 'Annual & lifetime operating cost with escalation (₹ lakh) – linked from CashFlow', 5); r += 1
hdr(ws, r, 1, ['Year', 'O&M (escalated)', 'Augmentation', 'PCS replacement', 'Total operating cost']); r += 1
OPX_T0 = r
for t in range(1, 21):
    col = CL(3 + t)
    put(ws, f'A{r}', t, 'calc', 'int')
    put(ws, f'B{r}', f'=-CashFlow!{col}20', 'link', 'lakh'); put(ws, f'C{r}', f'=-CashFlow!{col}21', 'link', 'lakh'); put(ws, f'D{r}', f'=-CashFlow!{col}22', 'link', 'lakh')
    put(ws, f'E{r}', f'=SUM(B{r}:D{r})', 'calc', 'lakh'); r += 1
txt(ws, f'A{r}', 'Lifetime total', bold=True)
for col in 'BCDE':
    put(ws, f'{col}{r}', f'=SUM({col}{OPX_T0}:{col}{r-1})', 'calc', 'lakh', bold=True)
nm('Lifetime_OPEX', ws, f'E{r}')
ws.freeze_panes = 'A5'

# ================================================================ SIZING
ws = WS['Sizing']
title(ws, 'Sheet 4 – BESS Technical Sizing', 'Live technical parameters of the selected configuration, the core sizing equations, and a comparison of alternative MW / MWh configurations.')
setw(ws, {'A': 50, 'B': 16, 'C': 14, 'D': 14, 'E': 14, 'F': 14, 'G': 14, 'H': 14, 'I': 14, 'J': 14, 'K': 14, 'L': 14, 'M': 14, 'N': 14, 'O': 14})
sect(ws, 4, 'A. Live technical parameters', 6)
hdr(ws, 5, 1, ['Parameter', 'Value', 'Unit', 'Formula (see FormulaDict)'])
SZ = [
 ('Usable_BoL', 'Usable energy at BoL', '=Rated_kWh*DoD*Init_Cap', 'kWh', 'Usable = Rated × DoD × SOH'),
 ('EdFull', 'Energy delivered per full cycle (AC)', '=Usable_BoL*Eta_D', 'kWh', 'Discharged = Stored × ηd'),
 ('EcFull', 'Charging energy per full cycle (AC)', '=EdFull/L_RTE', 'kWh', 'Charging = Discharged / RTE'),
 ('CRate_Live', 'C-rate', '=Rated_kW/Rated_kWh', 'C', 'C = kW / kWh'),
 ('Duration_h', 'Nameplate duration', '=Rated_kWh/Rated_kW', 'h', 'Duration = kWh / kW'),
 ('Usable_Dur', 'Usable discharge duration at rated power', '=EdFull/Rated_kW', 'h', 'Delivered kWh / kW'),
 ('Cap_Limit', 'Max dischargeable in window (power × hours, site load)', '=MIN(Rated_kW*Dis_Hours,Dis_Load_kWh)', 'kWh/day', 'MIN(kW × window h, site load in window)'),
 ('EdCyc_BoL', 'Energy discharged per arbitrage cycle (BoL)', '=MIN(EdFull,Cap_Limit)', 'kWh', 'MIN(EdFull, Cap_Limit)'),
 ('Util_BoL', 'Utilisation of usable energy in arbitrage', '=IF(EdFull>0,EdCyc_BoL/EdFull,0)', '%', '<100% = oversized energy for this window/load'),
 ('ShaveKVA', 'Achievable MD reduction', '=IF(Demand_Basis="Recorded MD",MIN(Planned_Shave_kVA,Rated_kW/Site_PF,EdFull/Peak_Event_Dur/Site_PF),CD_Reduction_kVA)', 'kVA', 'MIN(target, PCS kVA, energy/duration)'),
 ('ShaveE', 'Energy needed per MD-shaving event', '=ShaveKVA*Site_PF*Peak_Event_Dur', 'kWh', 'kVA × PF × h'),
 ('RF', 'Energy reserved for MD shaving (if MD outside window)', '=IF(Coincide="Yes",0,IF(EdFull>0,MIN(1,ShaveE/EdFull),0))', '%', 'Avoids double use of the same kWh'),
 ('ArbCyc', 'Effective arbitrage cycles per year', '=L_Cycles*Avail*(1-RF)', 'cycles/yr', 'Cycles × availability × (1 − reserve)'),
 ('DG_Events', 'Outage events per year', '=IF(Outage_Dur>0,Outage_Hrs/Outage_Dur,0)', 'events/yr', 'Hours / duration'),
 ('DGE_Evt_BoL', 'Backup energy per outage (BoL)', '=MIN(Crit_kW*Outage_Dur,EdFull*SOC_Avail)', 'kWh', 'MIN(critical load × h, energy available)'),
 ('Autonomy_h', 'Backup autonomy at critical load (full battery)', '=IF(Crit_kW>0,EdFull/Crit_kW,0)', 'h', 'EdFull / critical kW'),
 ('BackupEFC', 'Equivalent full cycles used for backup', '=IF(EdFull>0,DG_Events*DGE_Evt_BoL/EdFull,0)', 'EFC/yr', ''),
 ('DemBase', 'Demand-charge saving before degradation (Y1 prices)', '=ShaveKVA*Demand_Live*12*Demand_Realisation', '₹/yr', 'kVA × ₹/kVA-month × 12 × realisation'),
 ('Other_Y1', 'Other income / value (Y1)', '=Backup_Value+DR_Rev+Anc_Rev+OA_Opt', '₹/yr', 'From Inputs'),
 ('PCS_Repl_Cost', 'PCS replacement cost (real, live price lever)', '=PCS_Capex*L_CapexF*PCS_Repl_Pct', '₹', ''),
 ('Residual_Val', 'Residual / recycling value at end of life', '=Residual_Pct*Battery_Capex*L_CapexF', '₹', ''),
 ('Dep_Base', 'Depreciable cost (excl. land)', '=CAPEX_Live-Land_Cost*L_CapexF', '₹', ''),
 ('WACC', 'Discount rate (post-tax WACC, live)', '=WACC_Base', '%', ''),
]
r = 6
for n_, lab, f, unit, expl in SZ:
    txt(ws, f'A{r}', lab, wrap=False)
    fm = 'pct' if unit == '%' else ('rs' if unit.startswith('₹') else ('num2' if unit in ('C', 'h') else 'num'))
    if n_ == 'WACC': fm = 'pct2'
    put(ws, f'B{r}', f, 'calc', fm); txt(ws, f'C{r}', unit, wrap=False); txt(ws, f'D{r}', expl, wrap=False, size=9)
    nm(n_, ws, f'B{r}'); r += 1
r += 1
sect(ws, r, 'B. Configuration comparison – screening of alternative MW / MWh sizes (Year-1 prices, pre-tax)', 15); r += 1
txt(ws, f'A{r}', 'Edit the blue kW / kWh pairs. CAPEX uses the CAPEX sheet cost structure (₹/kWh items scale with energy, ₹/kW items with power, lump sums fixed). NPV proxy = net Y1 benefit as a growing annuity at WACC over project life with (tariff escalation − first-year fade) growth, minus CAPEX. Screening only – run the chosen size through Inputs for the full model.', size=9)
ws.merge_cells(f'A{r}:O{r}'); ws.row_dimensions[r].height = 36; r += 1
hdr(ws, r, 1, ['Configuration', 'Power kW', 'Energy kWh', 'Duration h', 'Delivered / cycle kWh', 'Arbitrage ₹/yr', 'MD saving ₹/yr', 'DG saving ₹/yr', 'Aux + other ₹/yr', 'Net benefit ₹/yr', 'CAPEX ₹', 'OPEX ₹/yr', 'Simple payback yrs', 'NPV proxy ₹ lakh', 'CAPEX ₹/kWh'])
r += 1
CFG = [(500, 500), (500, 1000), (500, 2000), (1000, 1000), (1000, 2000), (1000, 4000), (2000, 4000)]
CF0 = r
for i, (kw, kwh) in enumerate(CFG):
    rr = r + i
    put(ws, f'A{rr}', f'=TEXT(B{rr}/1000,"0.0")&" MW / "&TEXT(C{rr}/1000,"0.0")&" MWh"', 'calc')
    put(ws, f'B{rr}', kw, 'in', 'num'); put(ws, f'C{rr}', kwh, 'in', 'num')
    put(ws, f'D{rr}', f'=C{rr}/B{rr}', 'calc', 'num2')
    ed_full = f'(C{rr}*DoD*Init_Cap*Eta_D)'
    put(ws, f'E{rr}', f'=MIN({ed_full},MIN(B{rr}*Dis_Hours,Dis_Load_kWh))', 'calc', 'num')
    shave = f'IF(Demand_Basis="Recorded MD",MIN(Planned_Shave_kVA,B{rr}/Site_PF,{ed_full}/Peak_Event_Dur/Site_PF),CD_Reduction_kVA)'
    rf = f'IF(Coincide="Yes",0,MIN(1,{shave}*Site_PF*Peak_Event_Dur/{ed_full}))'
    put(ws, f'F{rr}', f'=L_Cycles*Avail*(1-{rf})*E{rr}*(P_Dis-P_Chg/L_RTE)', 'calc', 'rs')
    put(ws, f'G{rr}', f'={shave}*Demand_Live*12*Demand_Realisation', 'calc', 'rs')
    put(ws, f'H{rr}', f'=DG_Events*MIN(Crit_kW*Outage_Dur,{ed_full}*SOC_Avail)*(DG_Cost-P_Norm/L_RTE)', 'calc', 'rs')
    put(ws, f'I{rr}', f'=Other_Y1-Aux_kWh_day*C{rr}/Rated_kWh*365*P_Norm', 'calc', 'rs')
    put(ws, f'J{rr}', f'=F{rr}+G{rr}+H{rr}+I{rr}', 'calc', 'rs')
    put(ws, f'K{rr}', f'=(E_Rate_Sum*C{rr}+P_Rate_Sum*B{rr}+Lump_Sum)*(1+Cont_Pct)*(1+IF(GST_ITC="Yes",0,GST_Eff))*L_CapexF', 'calc', 'rs')
    put(ws, f'L{rr}', f'=(OPEX_Pct*K{rr}+OPEX_Fixed)*L_OMF', 'calc', 'rs')
    put(ws, f'M{rr}', f'=IF(J{rr}-L{rr}>0,K{rr}/(J{rr}-L{rr}),"No payback")', 'calc', 'num1')
    g = '(L_Esc-Degradation!$F$7)'
    put(ws, f'N{rr}', f'=((J{rr}-L{rr})*IF(ABS(WACC-{g})<0.0001,L_Life/(1+WACC),(1-((1+{g})/(1+WACC))^L_Life)/(WACC-{g}))-K{rr})/100000', 'calc', 'lakh')
    put(ws, f'O{rr}', f'=K{rr}/C{rr}', 'calc', 'rs')
CF1 = CF0 + len(CFG) - 1
r = CF1 + 1
txt(ws, f'A{r}', 'Best configuration by NPV proxy', bold=True)
put(ws, f'B{r}', f'=INDEX(A{CF0}:A{CF1},MATCH(MAX(N{CF0}:N{CF1}),N{CF0}:N{CF1},0))', 'calc', bold=True); nm('Best_Config', ws, f'B{r}')
ws.merge_cells(f'B{r}:D{r}')
txt(ws, f'E{r}', 'NPV proxy ₹ lakh:'); put(ws, f'F{r}', f'=MAX(N{CF0}:N{CF1})', 'calc', 'lakh'); nm('Best_NPV_Proxy', ws, f'F{r}'); r += 1
txt(ws, f'A{r}', 'Current configuration (from Inputs)')
put(ws, f'B{r}', '=TEXT(Rated_kW/1000,"0.0")&" MW / "&TEXT(Rated_kWh/1000,"0.0")&" MWh"', 'calc'); nm('Cur_Config', ws, f'B{r}'); r += 1
txt(ws, f'A{r}', 'Best configuration by simple payback')
put(ws, f'B{r}', f'=IFERROR(INDEX(A{CF0}:A{CF1},MATCH(MIN(M{CF0}:M{CF1}),M{CF0}:M{CF1},0)),"none")', 'calc'); nm('Best_Payback_Config', ws, f'B{r}'); r += 2
SIZ_CFG = (CF0, CF1)

sect(ws, r, 'C. Effect of duration (power fixed at rated kW) – 1, 2, 4 and 6-hour systems', 15); r += 1
hdr(ws, r, 1, ['Duration', 'Power kW', 'Energy kWh', 'CAPEX ₹', 'CAPEX ₹/kWh', 'CAPEX ₹/kW', 'Delivered / cycle kWh', 'Arbitrage ₹/yr', 'Arbitrage per ₹ lakh CAPEX']); r += 1
DUR0 = r
for i, d in enumerate([1, 2, 4, 6]):
    rr = r + i
    put(ws, f'A{rr}', f'{d}-hour', 'calc'); put(ws, f'B{rr}', '=Rated_kW', 'link', 'num'); put(ws, f'C{rr}', f'=B{rr}*{d}', 'calc', 'num')
    put(ws, f'D{rr}', f'=(E_Rate_Sum*C{rr}+P_Rate_Sum*B{rr}+Lump_Sum)*(1+Cont_Pct)*(1+IF(GST_ITC="Yes",0,GST_Eff))*L_CapexF', 'calc', 'rs')
    put(ws, f'E{rr}', f'=D{rr}/C{rr}', 'calc', 'rs'); put(ws, f'F{rr}', f'=D{rr}/B{rr}', 'calc', 'rs')
    put(ws, f'G{rr}', f'=MIN(C{rr}*DoD*Init_Cap*Eta_D,MIN(B{rr}*Dis_Hours,Dis_Load_kWh))', 'calc', 'num')
    put(ws, f'H{rr}', f'=L_Cycles*Avail*G{rr}*(P_Dis-P_Chg/L_RTE)', 'calc', 'rs')
    put(ws, f'I{rr}', f'=H{rr}/(D{rr}/100000)', 'calc', 'rs')
r += 5
notes = [
 'How power (kW) and energy (kWh) ratings drive economics:',
 '• Energy (kWh) sets CAPEX most strongly (cells, racks, containers, HVAC, fire systems are all ₹/kWh). Extra kWh only earns money if the ToD discharge window and site load can absorb it – see "Delivered / cycle" and the utilisation ratio above.',
 '• Power (kW) sets PCS, transformer and cabling cost (₹/kW) and the maximum MD reduction. MD/demand-charge savings scale with kW, not kWh, so short-duration (1–2 h) systems usually win when demand charges dominate.',
 '• Longer duration lowers ₹/kWh (fixed costs spread) but raises ₹/kW. It only pays when the peak window is long (e.g. 4-hour evening peak) or when backup autonomy is needed.',
 '• Operating flexibility: a higher C-rate (kW/kWh) allows fast MD clipping and dual use (shaving + arbitrage) but stresses cells and raises HVAC load; LFP C&I systems are commonly 0.25C–0.5C.',
]
for n in notes:
    txt(ws, f'A{r}', n, size=9, bold=n.endswith(':')); ws.merge_cells(f'A{r}:O{r}'); ws.row_dimensions[r].height = 26; r += 1
SIZ_DUR = (DUR0, DUR0 + 3)
ws.freeze_panes = 'B4'
