# -*- coding: utf-8 -*-
"""Part 3: ChargeEcon, Revenue, Degradation, CashFlow, Engine, Scenario results."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'build2.py'), encoding='utf-8').read())

# ================================================================ CHARGE ECON
ws = WS['ChargeEcon']
title(ws, 'Sheet 7 – Charging & Discharging Economics',
      'Not every discharged kWh is a ₹ of bill saving: value depends on the ToD price avoided, the price paid to charge, round-trip losses, auxiliaries and battery wear. Year-1 values use mid-year SOH from Sheet 9.')
setw(ws, {'A': 58, 'B': 18, 'C': 14, 'D': 70})
hdr(ws, 4, 1, ['Item', 'Value', 'Unit', 'Explanation'])
CE = [
 ('S', 'A. Per arbitrage cycle (Year 1)'),
 ('Ed_Y1', 'Energy discharged to load per cycle', '=Degradation!O7', 'kWh', 'MIN(usable × SOH × ηd, window limit)'),
 ('Cap_Y1', 'Average Year-1 SOH (relative to BoL)', '=Degradation!L7', '%', ''),
 ('Stored_Y1', 'Energy drawn from cells per cycle', '=Ed_Y1/Eta_D', 'kWh', 'Stored = Discharged / ηd'),
 ('Ec_Y1', 'Grid energy needed to recharge', '=Ed_Y1/L_RTE', 'kWh', 'Charging = Discharged / RTE'),
 ('Loss_Y1', 'Round-trip losses per cycle', '=Ec_Y1-Ed_Y1', 'kWh', ''),
 ('Val_Cycle', 'Peak-electricity value of discharged energy', '=Ed_Y1*P_Dis', '₹', 'kWh × discharge-window price'),
 ('ChgCost_Cycle', 'Charging cost', '=Ec_Y1*P_Chg', '₹', 'kWh × charge-window price'),
 ('LossCost_Cycle', '   of which cost of RTE losses', '=Loss_Y1*P_Chg', '₹', ''),
 ('Margin_Cycle', 'Gross arbitrage margin per cycle', '=Val_Cycle-ChgCost_Cycle', '₹', ''),
 ('S', 'B. Annual charging economics (Year 1)'),
 ('ArbE_Y1', 'Annual energy discharged for arbitrage', '=ArbCyc*Ed_Y1', 'kWh/yr', 'Effective cycles × per-cycle energy'),
 ('GridChg_Y1', 'Annual grid charging energy (arbitrage)', '=ArbE_Y1/L_RTE-Solar_Chg_Y1', 'kWh/yr', ''),
 ('Solar_Chg_Y1', 'Annual charging from surplus solar', '=MIN(Solar_Surplus,ArbE_Y1/L_RTE)', 'kWh/yr', 'Only surplus that would otherwise be exported/curtailed'),
 ('PeakVal_Y1', 'Peak electricity value of discharged energy', '=ArbE_Y1*P_Dis', '₹/yr', ''),
 ('OffChg_Y1', 'Off-peak / solar-window charging cost (all from grid)', '=ArbE_Y1/L_RTE*P_Chg', '₹/yr', ''),
 ('Arb_Y1', 'Cash arbitrage margin (used in cash flow)', '=PeakVal_Y1-OffChg_Y1', '₹/yr', 'Feeds Sheets 8 & 10'),
 ('Solar_Y1', 'Uplift from charging with surplus solar instead of grid', '=Solar_Chg_Y1*(P_Chg-Solar_Opp)', '₹/yr', 'Reported as separate stream in Sheet 8'),
 ('Aux_Y1', 'Auxiliary / HVAC energy cost', '=Aux_kWh_day*365*P_Norm', '₹/yr', 'Charged at normal-period price, all 365 days'),
 ('Dem_Fac_Y1', 'MD-shaving feasibility after Year-1 fade', '=IF(ShaveE>0,MIN(1,EdFull*Cap_Y1/ShaveE),1)', '%', 'Energy still sufficient for the MD event?'),
 ('Dem_Y1', 'Demand-charge saving (Year 1)', '=DemBase*Dem_Fac_Y1', '₹/yr', 'Feeds Sheet 8'),
 ('DGE_Y1', 'Backup energy supplied during outages (Year 1)', '=DG_Events*MIN(Crit_kW*Outage_Dur,EdFull*Cap_Y1*SOC_Avail)', 'kWh/yr', ''),
 ('DG_Y1', 'DG replacement saving (fuel avoided − recharge)', '=DGE_Y1*(DG_Cost-P_Norm/L_RTE)', '₹/yr', 'Feeds Sheet 8'),
 ('Deg_Cost_kWh', 'Battery degradation cost per kWh discharged (economic)', '=Battery_Capex*L_CapexF/(L_CycLife*EdFull*(1+Cyc_EoL_Ref)/2)', '₹/kWh', 'DC-block cost ÷ lifetime throughput to rated EoL'),
 ('Deg_Cost_Y1', 'Battery degradation cost (economic memo)', '=Deg_Cost_kWh*ArbE_Y1', '₹/yr', 'NOT deducted in cash flow – wear is already modelled as capacity fade + augmentation (Sheet 9)'),
 ('NetArb_Econ', 'NET ARBITRAGE BENEFIT (spec formula, economic)', '=PeakVal_Y1-OffChg_Y1-Aux_Y1-Deg_Cost_Y1', '₹/yr', 'Peak value − charging cost − auxiliary cost − degradation cost'),
 ('NetArb_Cash', 'Net arbitrage benefit (cash view, used in cash flow)', '=Arb_Y1-Aux_Y1', '₹/yr', 'Excludes degradation to avoid double counting with Sheet 9'),
 ('Margin_per_kWh', 'Net cash margin per kWh discharged', '=IF(ArbE_Y1>0,NetArb_Cash/ArbE_Y1,0)', '₹/kWh', ''),
 ('Econ_Margin_kWh', 'Economic margin per kWh after degradation', '=IF(ArbE_Y1>0,NetArb_Econ/ArbE_Y1,0)', '₹/kWh', 'Negative = each arbitrage cycle destroys value'),
 ('S', 'C. Period view of net arbitrage benefit (cash view)'),
 ('Arb_Day', 'Daily benefit (per operating day)', '=NetArb_Cash/Op_Days', '₹/day', ''),
 ('Arb_Month', 'Monthly benefit', '=NetArb_Cash/12', '₹/month', ''),
 ('Arb_Year', 'Annual benefit (Year 1)', '=NetArb_Cash', '₹/yr', ''),
 ('Arb_Life', 'Lifetime benefit (escalated, after degradation)', '=(SUM(CashFlow!D8:W8)+SUM(CashFlow!D13:W13))*100000', '₹', 'Sum of Sheet 10 arbitrage and auxiliary lines'),
 ('S', 'D. Grid charging vs solar charging (per kWh discharged)'),
 ('GridCost_kWh', 'Cost per kWh discharged – grid charged', '=P_Chg/L_RTE', '₹/kWh', ''),
 ('SolarCost_kWh', 'Cost per kWh discharged – surplus-solar charged', '=Solar_Opp/L_RTE', '₹/kWh', 'Opportunity value of surplus solar'),
 ('SolarAdv_kWh', 'Advantage of solar charging', '=GridCost_kWh-SolarCost_kWh', '₹/kWh', ''),
 ('RE_Util', 'Renewable surplus utilised by BESS', '=IF(Solar_Surplus_Raw>0,Solar_Chg_Y1/Solar_Surplus_Raw,0)', '%', 'Share of surplus solar captured'),
]
r = 5
for it in CE:
    if it[0] == 'S':
        sect(ws, r, it[1], 4); r += 1; continue
    n_, lab, f, unit, expl = it
    txt(ws, f'A{r}', lab, wrap=False, bold=n_ in ('NetArb_Econ', 'Arb_Y1'))
    fm = 'pct' if unit == '%' else ('rs2' if unit in ('₹/kWh',) else 'rs')
    if unit in ('kWh', 'kWh/yr'): fm = 'num'
    put(ws, f'B{r}', f, 'link' if 'Degradation!' in f or 'CashFlow!' in f else 'calc', fm, bold=n_ in ('NetArb_Econ',))
    txt(ws, f'C{r}', unit, wrap=False); txt(ws, f'D{r}', expl, wrap=False, size=9)
    nm(n_, ws, f'B{r}'); r += 1
r += 1
for line in ['Why a discharged kWh ≠ a saved ₹:',
             '• Fixed/demand charges are unaffected by arbitrage – only MD shaving (Sheet 8) reduces them.',
             '• Every discharged kWh needs 1/RTE kWh of charging, and FSA/duty are paid on the charging kWh too.',
             '• Auxiliary/HVAC consumption is billed even on days the battery does not cycle.',
             '• Under kVAh billing, savings are measured in kVAh (kWh ÷ PF).',
             '• If the ToD spread is below the break-even spread on the Tariff sheet, arbitrage loses money and the BESS should only be dispatched for MD shaving / backup.']:
    txt(ws, f'A{r}', line, size=9, bold=line.endswith(':')); ws.merge_cells(f'A{r}:D{r}'); r += 1
ws.freeze_panes = 'A5'

# ================================================================ REVENUE
ws = WS['Revenue']
title(ws, 'Sheet 8 – Revenue & Savings Opportunities (each stream evaluated separately, no double counting)',
      'Year-1 values. Streams that share the same discharge are counted once (see "Overlap treatment").')
setw(ws, {'A': 4, 'B': 40, 'C': 14, 'D': 14, 'E': 16, 'F': 16, 'G': 14, 'H': 46, 'I': 22, 'J': 50})
hdr(ws, 4, 1, ['#', 'Stream', 'Per day (₹)', 'Per month (₹)', 'Annual benefit Y1 (₹)', 'Additional investment (₹)', 'Operating cost (₹/yr)', 'Applicable restrictions (India)', 'Commercial viability', 'Overlap treatment'])
RV = [
 ('Peak shaving (energy value in peak window)', '=0', 0, 0, 'Requires ToD tariff (C&I ≥10 kW since Apr-2024 under MoP rules).', 'Counted under #3 (ToD arbitrage) – shown as 0 here to avoid double counting.'),
 ('Demand (MD) charge reduction', '=Dem_Y1', 0, 0, 'Only if demand charge is billed on recorded MD, or contract demand is reduced.', 'Uses the same evening discharge if MD falls in the window; otherwise energy is reserved (Sizing: RF).'),
 ('Time-of-Day tariff arbitrage', '=Arb_Y1', 0, 0, 'Depends on SERC ToD design; HERC directed DISCOMs to file a fresh ToD proposal.', 'Primary stream; includes the peak-shaving energy value.'),
 ('Solar self-consumption optimisation', '=Solar_Y1', 0, 0, 'Only surplus solar that would be exported/curtailed creates value.', 'Replaces grid charging cost – not added to arbitrage again.'),
 ('Renewable energy integration (ramp / curtailment)', '=0', 0, 0, 'No tariff signal for BTM C&I.', 'Qualitative benefit only.'),
 ('Diesel generator replacement', '=DG_Y1', 500000, 0, 'Needs grid-forming PCS, islanding & ATS; DG may still be needed for long outages.', 'Backup energy counted in cycle budget (Sheet 9 EFC).'),
 ('Backup power value (avoided production loss)', '=Backup_Value', 0, 0, 'Site-specific.', 'Only losses the DG cannot avoid.'),
 ('Demand response', '=DR_Rev', 0, 0, 'No general C&I DR market found; DISCOM-specific pilots only.', 'Would compete with arbitrage cycles.'),
 ('Frequency regulation & ancillary services', '=Anc_Rev', 0, 0, 'CERC Ancillary Services Regulations 2022 address grid-connected resources; BTM C&I access not available in practice.', 'Not modelled.'),
 ('Other grid services', '=0', 0, 0, 'Merchant/grid-scale only.', 'Not modelled.'),
 ('Captive & open-access RE optimisation', '=OA_Opt', 0, 0, 'Haryana OA additional surcharge ₹1.37/kWh (2H FY26) affects OA economics.', 'Enter only incremental value.'),
]
r = 5; RV0 = r
for i, (lab, f, inv, opc, restr, ovl) in enumerate(RV):
    put(ws, f'A{r}', i + 1, 'calc', 'int'); txt(ws, f'B{r}', lab, wrap=False)
    put(ws, f'E{r}', f, 'link', 'rs')
    put(ws, f'C{r}', f'=E{r}/Op_Days', 'calc', 'rs'); put(ws, f'D{r}', f'=E{r}/12', 'calc', 'rs')
    put(ws, f'F{r}', inv, 'in', 'rs', verify=inv > 0); put(ws, f'G{r}', opc, 'in', 'rs')
    txt(ws, f'H{r}', restr, size=9, wrap=False)
    put(ws, f'I{r}', f'=IF(E{r}<=0,"Not monetised",IF(F{r}>0,IF((E{r}-G{r})*5>F{r},"Viable (add-on pays <5 yrs)","Weak – add-on slow to pay"),"Viable"))', 'calc')
    txt(ws, f'J{r}', ovl, size=9, wrap=False); r += 1
RV1 = r - 1
txt(ws, f'B{r}', 'Less: auxiliary / HVAC energy cost'); put(ws, f'E{r}', '=-Aux_Y1', 'link', 'rs'); put(ws, f'C{r}', f'=E{r}/Op_Days', 'calc', 'rs'); put(ws, f'D{r}', f'=E{r}/12', 'calc', 'rs'); r += 1
txt(ws, f'B{r}', 'TOTAL NET BENEFIT – YEAR 1', bold=True)
for col in 'CDEFG':
    put(ws, f'{col}{r}', f'=SUM({col}{RV0}:{col}{r-1})', 'calc', 'rs', bold=True)
nm('Benefit_Y1', ws, f'E{r}'); nm('Addon_Total', ws, f'F{r}'); nm('Addon_Opex', ws, f'G{r}')
TOTR = r; r += 1
txt(ws, f'B{r}', 'Check vs Sheet 10 Year-1 benefit'); put(ws, f'E{r}', '=IF(ABS(Benefit_Y1-CashFlow!D14*100000)<1,"OK","CHECK")', 'calc'); nm('Rev_Check', ws, f'E{r}'); r += 2
txt(ws, f'B{r}', 'Note: "Additional investment" is added to CAPEX automatically (CAPEX sheet line "Use-case add-ons"). Add-on operating costs are informational – include them in OPEX if material.', size=9)
ws.merge_cells(f'B{r}:J{r}'); r += 1
txt(ws, f'B{r}', 'Bill-saving share of benefit (excl. DG and other income)'); put(ws, f'E{r}', '=IF(Benefit_Y1<>0,(Arb_Y1+Dem_Y1+Solar_Y1-Aux_Y1)/Benefit_Y1,0)', 'calc', 'pct')
ws.freeze_panes = 'C5'

# ================================================================ DEGRADATION
ws = WS['Degradation']
title(ws, 'Sheet 9 – Battery Degradation, Augmentation & Replacement (year-by-year)',
      'SOH = Initial SOH − cumulative fade. Fade = (calendar + EFC × (1 − EoL ref) / cycle life) × temperature factor × degradation lever. Usable capacity applies DoD once and SOH once (no double counting).')
cols = ['Year', 'Active (1/0)', 'Equivalent full cycles', 'Calendar fade', 'Cycle fade', 'Total fade', 'SOH start of year', 'SOH end (before aug.)', 'Augment?', 'Aug. kWh added',
        'Aug. cost (₹)', 'Avg capacity ratio', 'Available capacity kWh', 'Usable kWh', 'Delivered / arb. cycle kWh', 'Annual energy delivered MWh', 'Energy without degradation MWh',
        'Energy lost to degradation MWh', 'Revenue lost to degradation (₹)', 'Warranty guaranteed SOH', 'Warranty status']
hdr(ws, 6, 1, cols)
setw(ws, {CL(i + 1): (8 if i == 0 else 14) for i in range(len(cols))})
for t in range(1, 21):
    r = 6 + t
    put(ws, f'A{r}', t, 'calc', 'int')
    put(ws, f'B{r}', f'=IF(A{r}<=L_Life,1,0)', 'calc', 'int')
    put(ws, f'C{r}', f'=L_Cycles*Avail*MIN(1,Cap_Limit/(EdFull*G{r}/Init_Cap))+BackupEFC', 'calc', 'num')
    put(ws, f'D{r}', '=Cal_Fade*Temp_F*L_DegF', 'calc', 'pct2')
    put(ws, f'E{r}', f'=C{r}*(1-Cyc_EoL_Ref)/L_CycLife*Temp_F*L_DegF', 'calc', 'pct2')
    put(ws, f'F{r}', f'=D{r}+E{r}', 'calc', 'pct2')
    if t == 1:
        put(ws, f'G{r}', '=Init_Cap', 'calc', 'pct')
    else:
        put(ws, f'G{r}', f'=IF(AND(Aug_On="Yes",H{r-1}<Aug_Trigger,A{r-1}<L_Life),Aug_Target,H{r-1})', 'calc', 'pct')
    put(ws, f'H{r}', f'=MAX(0,G{r}-F{r})', 'calc', 'pct')
    put(ws, f'I{r}', f'=IF(AND(Aug_On="Yes",H{r}<Aug_Trigger,A{r}<L_Life),"Yes","No")', 'calc')
    put(ws, f'J{r}', f'=IF(I{r}="Yes",(Aug_Target-H{r})*Rated_kWh,0)', 'calc', 'num')
    put(ws, f'K{r}', f'=J{r}*Aug_Cost*L_CapexF*(1+Aug_Cost_Chg)^A{r}', 'calc', 'rs')
    put(ws, f'L{r}', f'=(G{r}+H{r})/2/Init_Cap', 'calc', 'pct')
    put(ws, f'M{r}', f'=Rated_kWh*(G{r}+H{r})/2', 'calc', 'num')
    put(ws, f'N{r}', f'=M{r}*DoD', 'calc', 'num')
    put(ws, f'O{r}', f'=MIN(EdFull*L{r},Cap_Limit)', 'calc', 'num')
    put(ws, f'P{r}', f'=B{r}*(ArbCyc*O{r}+DG_Events*MIN(Crit_kW*Outage_Dur,EdFull*L{r}*SOC_Avail))/1000', 'calc', 'num1')
    put(ws, f'Q{r}', f'=B{r}*(ArbCyc*EdCyc_BoL+DG_Events*DGE_Evt_BoL)/1000', 'calc', 'num1')
    put(ws, f'R{r}', f'=Q{r}-P{r}', 'calc', 'num1')
    put(ws, f'S{r}', f'=B{r}*ArbCyc*(EdCyc_BoL-O{r})*(P_Dis-P_Chg/L_RTE)*(1+L_Esc)^(A{r}-1)', 'calc', 'rs')
    put(ws, f'T{r}', f'=IF(A{r}<=Warr_Yrs,1-(1-Warr_SOH)*A{r}/Warr_Yrs,"-")', 'calc', 'pct')
    put(ws, f'U{r}', f'=IF(A{r}>Warr_Yrs,"Out of warranty",IF(H{r}<T{r},"Below guarantee – claim","Within guarantee"))', 'calc')
r = 28
for t in range(1, 21):
    put(ws, f'V{6+t}', f'=IF(H{6+t}<0.8,A{6+t},99)', 'calc', 'int')
hdr(ws, 6, 22, ['Helper: year if <80%'])
SUMD = [('First year SOH (before aug.) falls below 80%', '=IF(MIN(V7:V26)=99,"Not within 20 yrs",MIN(V7:V26))', 'Yr80', 'gen'),
        ('First-year capacity fade', '=F7', 'Fade_Y1', 'pct2'),
        ('Average annual fade over project life', '=SUMPRODUCT(F7:F26,B7:B26)/MAX(1,L_Life)', 'Fade_Avg', 'pct2'),
        ('SOH at end of project life (after any augmentation)', '=INDEX(H7:H26,L_Life)', 'SOH_End', 'pct'),
        ('Number of augmentation events', '=COUNTIF(I7:I26,"Yes")', 'Aug_Count', 'int'),
        ('Total augmentation cost over life (₹)', '=SUM(K7:K26)', 'Aug_Total', 'rs'),
        ('Lifetime revenue lost to degradation (₹)', '=SUM(S7:S26)', 'Deg_Rev_Lost', 'rs'),
        ('Lifetime equivalent full cycles', '=SUMPRODUCT(C7:C26,B7:B26)', 'EFC_Life', 'num'),
        ('Replacement cost of full DC block today (₹, reference)', '=Battery_Capex*L_CapexF', 'Repl_Ref', 'rs'),
        ('Residual value at end of life (₹)', '=Residual_Val', None, 'rs'),
        ('Years flagged below warranty guarantee', '=COUNTIF(U7:U26,"Below guarantee – claim")', 'Warr_Breach', 'int')]
sect(ws, 27, 'Summary', 6)
for lab, f, n_, fm in SUMD:
    txt(ws, f'A{r}', lab, wrap=False); ws.merge_cells(f'A{r}:E{r}')
    put(ws, f'F{r}', f, 'calc', fm)
    if n_: nm(n_, ws, f'F{r}')
    r += 1
ws.conditional_formatting.add('U7:U26', FormulaRule(formula=['ISNUMBER(SEARCH("claim",U7))'], fill=FILL(RED)))
ws.conditional_formatting.add('I7:I26', FormulaRule(formula=['I7="Yes"'], fill=FILL(AMB)))
ws.freeze_panes = 'B7'

# ================================================================ CASHFLOW
ws = WS['CashFlow']
title(ws, 'Sheet 10 – Financial Model: Project Cash Flow (₹ lakh)', 'Post-tax, nominal. Year 0 = commissioning. Flows stop after project life (Active = 0). 1 lakh = ₹100,000.')
setw(ws, {'A': 46, 'B': 12})
for t in range(0, 21):
    ws.column_dimensions[CL(3 + t)].width = 10
ws.column_dimensions['X'].width = 12
YC = lambda t: CL(3 + t)
hdr(ws, 4, 1, ['Line item', 'Unit'] + [f'Y{t}' for t in range(21)] + ['Total'])
def row(r, label, unit, f_t, t0=None, fmt='lakh', bold=False, total=True, start=1):
    txt(ws, f'A{r}', label, bold=bold, wrap=False); txt(ws, f'B{r}', unit, wrap=False, size=9)
    if t0 is not None:
        put(ws, f'C{r}', t0, 'calc', fmt, bold=bold)
    for t in range(start, 21):
        c = YC(t)
        put(ws, f'{c}{r}', f_t(t, c), 'link' if ('Degradation!' in f_t(t, c)) else 'calc', fmt, bold=bold)
    if total:
        put(ws, f'X{r}', f'=SUM(C{r}:W{r})', 'calc', fmt, bold=bold)
put(ws, 'A5', 'Year', 'calc');
for t in range(21): put(ws, f'{YC(t)}5', t, 'calc', 'int')
dr = lambda t: 6 + t  # Degradation row for year t
row(6, 'Active (within project life)', 'flag', lambda t, c: f'=Degradation!B{dr(t)}', fmt='int', total=False)
sect(ws, 7, 'SAVINGS & REVENUE', 24)
esc = lambda c: f'(1+L_Esc)^({c}$5-1)'
infl = lambda c: f'(1+Inflation)^({c}$5-1)'
row(8, 'ToD arbitrage margin', '₹ lakh', lambda t, c: f'={c}$6*ArbCyc*Degradation!O{dr(t)}*(P_Dis-P_Chg/L_RTE)*{esc(c)}/100000')
row(9, 'Solar self-consumption uplift', '₹ lakh', lambda t, c: f'={c}$6*MIN(Solar_Surplus,ArbCyc*Degradation!O{dr(t)}/L_RTE)*(P_Chg*{esc(c)}-Solar_Opp)/100000')
row(10, 'Demand (MD) charge reduction', '₹ lakh', lambda t, c: f'={c}$6*DemBase*{esc(c)}*IF(ShaveE>0,MIN(1,EdFull*Degradation!L{dr(t)}/ShaveE),1)/100000')
row(11, 'DG replacement (fuel avoided − recharge cost)', '₹ lakh', lambda t, c: f'={c}$6*DG_Events*MIN(Crit_kW*Outage_Dur,EdFull*Degradation!L{dr(t)}*SOC_Avail)*(DG_Cost*{infl(c)}-P_Norm*{esc(c)}/L_RTE)/100000')
row(12, 'Other income / value (DR, ancillary, backup, OA)', '₹ lakh', lambda t, c: f'={c}$6*Other_Y1*{infl(c)}/100000')
row(13, 'Auxiliary & HVAC energy cost', '₹ lakh', lambda t, c: f'=-{c}$6*Aux_kWh_day*365*P_Norm*{esc(c)}/100000')
row(14, 'TOTAL SAVINGS & REVENUE', '₹ lakh', lambda t, c: f'=SUM({c}8:{c}13)', bold=True)
row(15, '  memo: electricity-bill savings', '₹ lakh', lambda t, c: f'={c}8+{c}9+{c}10+{c}13')
row(16, '  memo: avoided DG cost', '₹ lakh', lambda t, c: f'={c}11')
row(17, '  memo: revenue / other value', '₹ lakh', lambda t, c: f'={c}12')
sect(ws, 19, 'COSTS, TAX & INVESTMENT', 24)
row(20, 'O&M expenses', '₹ lakh', lambda t, c: f'=-{c}$6*OPEX_Y1*(1+OM_Esc)^({c}$5-1)/100000')
row(21, 'Battery augmentation', '₹ lakh', lambda t, c: f'=-Degradation!K{dr(t)}/100000')
row(22, 'PCS / inverter replacement', '₹ lakh', lambda t, c: f'=-IF({c}$5=PCS_Repl_Year,{c}$6*PCS_Repl_Cost*{infl(c)},0)/100000')
row(23, 'EBITDA', '₹ lakh', lambda t, c: f'={c}14+{c}20+{c}21+{c}22', bold=True)
row(24, 'Tax depreciation (WDV)', '₹ lakh', lambda t, c: f'={c}$6*Dep_Base*Dep_Rate*(1-Dep_Rate)^({c}$5-1)/100000')
row(25, 'Taxable income', '₹ lakh', lambda t, c: f'={c}23-{c}24')
row(26, 'Income tax (−) / tax shield (+)', '₹ lakh', lambda t, c: f'=-IF(Tax_Shield="Yes",Tax_Rate*{c}25,MAX(0,Tax_Rate*{c}25))')
row(27, 'Initial investment', '₹ lakh', lambda t, c: '=0', t0='=-CAPEX_Live/100000')
row(28, 'Working capital (spares)', '₹ lakh', lambda t, c: f'=IF({c}$5=L_Life,WC/100000,0)', t0='=-WC/100000')
row(29, 'Residual / recycling value', '₹ lakh', lambda t, c: f'=IF({c}$5=L_Life,Residual_Val/100000,0)')
row(30, 'PROJECT FREE CASH FLOW (post-tax)', '₹ lakh', lambda t, c: f'={c}23+{c}26+{c}27+{c}28+{c}29', t0='=C27+C28', bold=True)
row(31, 'Cumulative free cash flow', '₹ lakh', lambda t, c: f'={YC(t-1)}31+{c}30', t0='=C30', total=False)
row(32, 'Discount factor @ WACC', 'x', lambda t, c: f'=1/(1+WACC)^{c}$5', t0='=1', fmt='0.000', total=False)
row(33, 'PV of free cash flow', '₹ lakh', lambda t, c: f'={c}30*{c}32', t0='=C30*C32')
row(34, 'Cumulative PV', '₹ lakh', lambda t, c: f'={YC(t-1)}34+{c}33', t0='=C33', total=False)
sect(ws, 36, 'FINANCING (debt / equity view)', 24)
row(37, 'Debt drawdown', '₹ lakh', lambda t, c: '=0', t0='=Debt_Share*CAPEX_Live/100000')
row(38, 'Opening debt balance', '₹ lakh', lambda t, c: f'={YC(t-1)}41', total=False)
row(39, 'Interest', '₹ lakh', lambda t, c: f'=IF({c}$5<=Tenor,{c}38*L_Rate,0)')
row(40, 'Principal repayment', '₹ lakh', lambda t, c: f'=IF({c}$5<=Tenor,PMT(L_Rate,Tenor,-$C$37)-{c}39,0)')
row(41, 'Closing debt balance', '₹ lakh', lambda t, c: f'={c}38-{c}40', t0='=C37', total=False)
row(42, 'Debt service', '₹ lakh', lambda t, c: f'={c}39+{c}40')
row(43, 'Cash flow available for debt service (EBITDA + tax)', '₹ lakh', lambda t, c: f'={c}23+{c}26')
row(44, 'DSCR', 'x', lambda t, c: f'=IF({c}42>0,{c}43/{c}42,"-")', fmt='0.00"x"', total=False)
row(45, 'Equity cash flow', '₹ lakh', lambda t, c: f'={c}30-{c}39*(1-IF(Tax_Shield="Yes",Tax_Rate,0))-{c}40', t0='=C30+C37', bold=True)
sect(ws, 47, 'ENERGY & COST OF STORAGE', 24)
row(48, 'Energy discharged', 'MWh', lambda t, c: f'=Degradation!P{dr(t)}', fmt='num1')
row(49, 'Charging + auxiliary energy cost', '₹ lakh', lambda t, c: f'={c}$6*((ArbCyc*Degradation!O{dr(t)}*P_Chg+DG_Events*MIN(Crit_kW*Outage_Dur,EdFull*Degradation!L{dr(t)}*SOC_Avail)*P_Norm)/L_RTE+Aux_kWh_day*365*P_Norm)*{esc(c)}/100000')
row(50, 'Total operating costs (O&M + augmentation + replacement)', '₹ lakh', lambda t, c: f'=-({c}20+{c}21+{c}22)')
row(51, 'Cumulative savings (gross benefit)', '₹ lakh', lambda t, c: f'=SUM($D$14:{c}14)', total=False)

sect(ws, 53, 'KEY METRICS (live scenario)', 24)
MET = [
 ('NPV', 'Net present value @ WACC', '=C30+NPV(WACC,D30:W30)', '₹ lakh', 'lakh', 'Sum of discounted free cash flows. > 0 means the BESS earns more than the cost of capital.'),
 ('IRR_Proj', 'Project IRR (post-tax, unlevered)', '=IFERROR(IRR(C30:W30,0.05),"n/a")', '%', 'pct', 'Discount rate at which NPV = 0. Compare with WACC.'),
 ('IRR_Eq', 'Equity IRR (post-tax, levered)', '=IFERROR(IRR(C45:W45,0.05),"n/a")', '%', 'pct', 'Return on the buyer\'s own cash after debt service. Compare with cost of equity.'),
 ('Payback', 'Simple payback', '=IF(COUNTIF(C31:W31,"<0")>L_Life,"Not within life",COUNTIF(C31:W31,"<0")-1-INDEX(C31:W31,COUNTIF(C31:W31,"<0"))/INDEX(C30:W30,COUNTIF(C31:W31,"<0")+1))', 'years', 'num1', 'Years until cumulative post-tax cash turns positive (interpolated).'),
 ('Payback_Disc', 'Discounted payback', '=IF(COUNTIF(C34:W34,"<0")>L_Life,"Not within life",COUNTIF(C34:W34,"<0")-1-INDEX(C34:W34,COUNTIF(C34:W34,"<0"))/INDEX(C33:W33,COUNTIF(C34:W34,"<0")+1))', 'years', 'num1', 'Same, using discounted cash flows.'),
 ('ROI', 'ROI (lifetime net cash ÷ investment)', '=SUM(D30:W30)/-C30-1', '%', 'pct', '(Σ post-tax inflows − investment) ÷ investment, undiscounted.'),
 ('Profit_Life', 'Lifetime profitability (net post-tax cash)', '=SUM(C30:W30)', '₹ lakh', 'lakh', 'Undiscounted sum of all free cash flows incl. investment.'),
 ('DSCR_Min', 'Minimum DSCR', '=IFERROR(MIN(D44:W44),"-")', 'x', '0.00"x"', 'Lenders typically look for ≥1.2–1.3x.'),
 ('DSCR_Avg', 'Average DSCR', '=IFERROR(AVERAGE(D44:W44),"-")', 'x', '0.00"x"', ''),
 ('LCOS', 'Levelised cost of storage (incl. charging energy)', '=(CAPEX_Live/100000+NPV(WACC,D50:W50)+NPV(WACC,D49:W49)-NPV(WACC,D29:W29))/NPV(WACC,D48:W48)*100', '₹/kWh', 'rs2', '(CAPEX + PV costs + PV charging − PV residual) ÷ PV kWh discharged.'),
 ('LCOS_ExChg', 'Levelised cost of storage (excl. charging energy)', '=(CAPEX_Live/100000+NPV(WACC,D50:W50)-NPV(WACC,D29:W29))/NPV(WACC,D48:W48)*100', '₹/kWh', 'rs2', 'Pure cost of the storage service – compare with the ToD spread.'),
 ('CoE_Delivered', 'Cost per unit of energy delivered (undiscounted)', '=(CAPEX_Live/100000+SUM(D50:W50))/SUM(D48:W48)*100', '₹/kWh', 'rs2', '(CAPEX + lifetime O&M, augmentation, replacement) ÷ lifetime kWh.'),
 ('Benefit_Y1_L', 'Year-1 total savings & revenue', '=D14', '₹ lakh', 'lakh', ''),
 ('NetCF_Y1', 'Year-1 net operating cash flow (EBITDA)', '=D23', '₹ lakh', 'lakh', ''),
 ('Energy_Life', 'Lifetime energy discharged', '=SUM(D48:W48)', 'MWh', 'num', ''),
]
r = 54
for n_, lab, f, unit, fm, expl in MET:
    txt(ws, f'A{r}', lab, bold=True, wrap=False); txt(ws, f'B{r}', unit, wrap=False, size=9)
    put(ws, f'C{r}', f, 'calc', fm, bold=True); ws.merge_cells(f'D{r}:W{r}'); txt(ws, f'D{r}', expl, size=9, wrap=False)
    nm(n_, ws, f'C{r}'); r += 1
CF_MET_END = r
ws.freeze_panes = 'C6'
ws.conditional_formatting.add('D44:W44', CellIsRule(operator='lessThan', formula=['1.2'], fill=FILL(RED)))
ws.conditional_formatting.add('C30:W30', CellIsRule(operator='lessThan', formula=['0'], font=Font(name=FN, color='C00000', bold=True)))
