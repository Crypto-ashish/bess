# -*- coding: utf-8 -*-
"""Part 4: Engine, scenario results, tornado, dashboard + charts."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, 'build3.py'), encoding='utf-8').read())
from openpyxl.chart import BarChart, LineChart, Reference, Series

# ================================================================ ENGINE
ws = WS['Engine']
title(ws, 'Engine – full 20-year model re-run for each scenario and sensitivity case (do not edit)',
      'Each row recomputes degradation, augmentation, benefits, costs, tax and cash flow with its own lever values, using the same equations as Sheets 7–10. Row "LIVE" must reproduce the CashFlow NPV (check on Scenarios sheet).')
BLK = [('SS', 20), ('SE', 20), ('AUG', 20), ('ED', 20), ('BEN', 20), ('COST', 20), ('FCF', 21), ('EDIS', 20), ('CHC', 20), ('CUM', 21)]
start = 34; BSTART = {}
for b, n in BLK:
    BSTART[b] = start; start += n
MSTART = start
def bc(b, t):
    off = t if b in ('FCF', 'CUM') else t - 1
    return CL(BSTART[b] + off)
PARAM_HDR = ['Case', 'CapexF', 'TariffF', 'Esc', 'RTE', 'DegF', 'Cycles', 'OMF', 'Rate', 'CycLife', 'Life', 'EtaD', 'EdFull', '-', 'P_dis', 'P_chg', 'P_norm', 'ShaveKVA', 'ShaveE', 'RF', 'ArbCyc', 'DGEvtE', 'BackupEFC', 'DemY1', 'SolarS', 'CAPEX0', 'OPEX1', 'WACC', 'DepBase', 'Residual', 'PCSRepl', 'OtherY1', 'Events']
for i, h in enumerate(PARAM_HDR):
    c = ws.cell(row=6, column=1 + i, value=h); c.font = F_HDR; c.fill = FILL(NAVY)
for b, n in BLK:
    for k in range(n):
        t = k if b in ('FCF', 'CUM') else k + 1
        c = ws.cell(row=6, column=BSTART[b] + k, value=f'{b}{t}'); c.font = F_HDR; c.fill = FILL(BLUE_HDR)
MET_E = ['NPV ₹', 'IRR', 'Payback', 'LCOS ₹/kWh', 'Benefit Y1 ₹', 'Lifetime profit ₹', 'LCOS excl chg']
for i, h in enumerate(MET_E):
    c = ws.cell(row=6, column=MSTART + i, value=h); c.font = F_HDR; c.fill = FILL(NAVY)
LEVN = [l[0] for l in LEV]
def eng_row(r, label, vals):
    ws.cell(row=r, column=1, value=label).font = F_B
    for j, v in enumerate(vals):
        c = ws.cell(row=r, column=2 + j, value=v); c.font = F_LINK
    R = lambda col: f'${col}{r}'
    F = {
     'L': f'=SQRT({R("E")})', 'M': f'=Rated_kWh*DoD*Init_Cap*{R("L")}', 'N': '=0',
     'O': f'=Conv*(Rate_In*{R("C")}*Mult_Dis+FSA)+ED_Unit+Other_Unit',
     'P': f'=Conv*(Rate_In*{R("C")}*Mult_Chg+FSA)+ED_Unit+Other_Unit',
     'Q': f'=Conv*(Rate_In*{R("C")}*Mult_Norm+FSA)+ED_Unit+Other_Unit',
     'R': f'=IF(Demand_Basis="Recorded MD",MIN(Planned_Shave_kVA,Rated_kW/Site_PF,{R("M")}/Peak_Event_Dur/Site_PF),CD_Reduction_kVA)',
     'S': f'={R("R")}*Site_PF*Peak_Event_Dur',
     'T': f'=IF(Coincide="Yes",0,IF({R("M")}>0,MIN(1,{R("S")}/{R("M")}),0))',
     'U': f'={R("G")}*Avail*(1-{R("T")})',
     'V': f'=MIN(Crit_kW*Outage_Dur,{R("M")}*SOC_Avail)',
     'W': f'=IF({R("M")}>0,{R("AG")}*{R("V")}/{R("M")},0)',
     'X': f'={R("R")}*Demand_Rate_In*{R("C")}*12*Demand_Realisation',
     'Y': '=Solar_Surplus',
     'Z': f'=CAPEX_Base_Total*{R("B")}',
     'AA': f'=(OPEX_Pct*{R("Z")}+OPEX_Fixed)*{R("H")}',
     'AB': f'=Debt_Share*{R("I")}*(1-Tax_Rate)+(1-Debt_Share)*Ke',
     'AC': f'={R("Z")}-Land_Cost*{R("B")}',
     'AD': f'=Residual_Pct*Battery_Capex*{R("B")}',
     'AE': f'=PCS_Capex*{R("B")}*PCS_Repl_Pct',
     'AF': '=Backup_Value+DR_Rev+Anc_Rev+OA_Opt',
     'AG': '=IF(Outage_Dur>0,Outage_Hrs/Outage_Dur,0)',
    }
    for col, f in F.items():
        ws[f'{col}{r}'] = f; ws[f'{col}{r}'].font = F_CALC
    for t in range(1, 21):
        ss, se = f'{bc("SS", t)}{r}', f'{bc("SE", t)}{r}'
        cap = f'(({ss}+{se})/2/Init_Cap)'
        act = f'IF({t}<={R("K")},1,0)'
        e = f'(1+{R("D")})^({t}-1)'; inf = f'(1+Inflation)^({t}-1)'
        if t == 1:
            ws[ss] = '=Init_Cap'
        else:
            ws[ss] = f'=IF(AND(Aug_On="Yes",{bc("SE", t-1)}{r}<Aug_Trigger,{t-1}<{R("K")}),Aug_Target,{bc("SE", t-1)}{r})'
        ws[se] = f'=MAX(0,{ss}-(Cal_Fade+({R("G")}*Avail*MIN(1,Cap_Limit/({R("M")}*{ss}/Init_Cap))+{R("W")})*(1-Cyc_EoL_Ref)/{R("J")})*Temp_F*{R("F")})'
        aug = f'{bc("AUG", t)}{r}'
        ws[aug] = f'=IF(AND(Aug_On="Yes",{se}<Aug_Trigger,{t}<{R("K")}),(Aug_Target-{se})*Rated_kWh*Aug_Cost*{R("B")}*(1+Aug_Cost_Chg)^{t},0)'
        ed = f'{bc("ED", t)}{r}'
        ws[ed] = f'=MIN({R("M")}*{cap},Cap_Limit)'
        dge = f'MIN(Crit_kW*Outage_Dur,{R("M")}*{cap}*SOC_Avail)'
        ben = f'{bc("BEN", t)}{r}'
        ws[ben] = (f'={act}*({R("U")}*{ed}*({R("O")}-{R("P")}/{R("E")})*{e}'
                   f'+MIN({R("Y")},{R("U")}*{ed}/{R("E")})*({R("P")}*{e}-Solar_Opp)'
                   f'+{R("X")}*{e}*IF({R("S")}>0,MIN(1,{R("M")}*{cap}/{R("S")}),1)'
                   f'+{R("AG")}*{dge}*(DG_Cost*{inf}-{R("Q")}*{e}/{R("E")})'
                   f'+{R("AF")}*{inf}-Aux_kWh_day*365*{R("Q")}*{e})')
        cost = f'{bc("COST", t)}{r}'
        ws[cost] = f'={act}*{R("AA")}*(1+OM_Esc)^({t}-1)+{aug}+IF({t}=PCS_Repl_Year,{act}*{R("AE")}*{inf},0)'
        tx = f'Tax_Rate*({ben}-{cost}-{act}*{R("AC")}*Dep_Rate*(1-Dep_Rate)^({t}-1))'
        ws[f'{bc("FCF", t)}{r}'] = f'={ben}-{cost}-IF(Tax_Shield="Yes",{tx},MAX(0,{tx}))+IF({t}={R("K")},{R("AD")}+WC,0)'
        ws[f'{bc("EDIS", t)}{r}'] = f'={act}*({R("U")}*{ed}+{R("AG")}*{dge})'
        ws[f'{bc("CHC", t)}{r}'] = f'={act}*(({R("U")}*{ed}*{R("P")}+{R("AG")}*{dge}*{R("Q")})/{R("E")}+Aux_kWh_day*365*{R("Q")})*{e}'
        ws[f'{bc("CUM", t)}{r}'] = f'={bc("CUM", t-1)}{r}+{bc("FCF", t)}{r}'
    ws[f'{bc("FCF", 0)}{r}'] = f'=-({R("Z")}+WC)'
    ws[f'{bc("CUM", 0)}{r}'] = f'={bc("FCF", 0)}{r}'
    fr = f'{bc("FCF", 0)}{r}:{bc("FCF", 20)}{r}'; f1 = f'{bc("FCF", 1)}{r}:{bc("FCF", 20)}{r}'
    cu = f'{bc("CUM", 0)}{r}:{bc("CUM", 20)}{r}'
    rng = lambda b: f'{bc(b, 1)}{r}:{bc(b, 20)}{r}'
    m = MSTART
    ws.cell(row=r, column=m, value=f'={bc("FCF", 0)}{r}+NPV({R("AB")},{f1})')
    ws.cell(row=r, column=m + 1, value=f'=IFERROR(IRR({fr},0.05),"n/a")')
    ws.cell(row=r, column=m + 2, value=f'=IF(COUNTIF({cu},"<0")>{R("K")},"Not within life",COUNTIF({cu},"<0")-1-INDEX({cu},COUNTIF({cu},"<0"))/INDEX({fr},COUNTIF({cu},"<0")+1))')
    ws.cell(row=r, column=m + 3, value=f'=({R("Z")}+NPV({R("AB")},{rng("COST")})+NPV({R("AB")},{rng("CHC")})-{R("AD")}/(1+{R("AB")})^{R("K")})/NPV({R("AB")},{rng("EDIS")})')
    ws.cell(row=r, column=m + 4, value=f'={bc("BEN", 1)}{r}')
    ws.cell(row=r, column=m + 5, value=f'=SUM({fr})')
    ws.cell(row=r, column=m + 6, value=f'=({R("Z")}+NPV({R("AB")},{rng("COST")})-{R("AD")}/(1+{R("AB")})^{R("K")})/NPV({R("AB")},{rng("EDIS")})')

S = "Scenarios!"
lev_ref = lambda col, n_: f'={S}${col}${LEV_ROW[n_]}'
eng_row(7, 'Conservative', [lev_ref('C', n) for n in LEVN])
eng_row(8, 'Base Case', [lev_ref('D', n) for n in LEVN])
eng_row(9, 'Optimistic', [lev_ref('E', n) for n in LEVN])
TOR_ROWS = {}
r = 10
for i, n_ in enumerate(LEVN):
    lo = [lev_ref('C' if n == n_ else 'D', n) for n in LEVN]
    hi = [lev_ref('E' if n == n_ else 'D', n) for n in LEVN]
    eng_row(r, f'{n_} low', lo); eng_row(r + 1, f'{n_} high', hi)
    TOR_ROWS[n_] = (r, r + 1); r += 2
LIVE_ENG = r
eng_row(r, 'LIVE', [f'={n}' for n in LEVN])
ws.freeze_panes = 'B7'
EM = lambda k, rr: f"Engine!${CL(MSTART + k)}${rr}"

# ================================================================ SCENARIO RESULTS
ws = WS['Scenarios']
r = 19
sect(ws, r, 'A. Scenario results (each scenario fully re-modelled)', 7); r += 1
hdr(ws, r, 1, ['Metric', 'Unit', 'Conservative', 'Base Case', 'Optimistic']); r += 1
SR = [('NPV @ WACC', '₹ lakh', 0, '/100000', 'lakh'), ('Project IRR (post-tax)', '%', 1, '', 'pct'), ('Simple payback', 'years', 2, '', 'num1'),
      ('LCOS (incl. charging)', '₹/kWh', 3, '', 'rs2'), ('Year-1 savings & revenue', '₹ lakh', 4, '/100000', 'lakh'), ('Lifetime profit (net cash)', '₹ lakh', 5, '/100000', 'lakh')]
SR0 = r
for lab, unit, k, div, fm in SR:
    txt(ws, f'A{r}', lab, wrap=False); txt(ws, f'B{r}', unit, wrap=False)
    for col, er in zip('CDE', [7, 8, 9]):
        f = f'=IFERROR({EM(k, er)}{div},{EM(k, er)})' if div else f'={EM(k, er)}'
        put(ws, f'{col}{r}', f, 'link', fm)
    r += 1
ws.conditional_formatting.add(f'C{SR0}:E{SR0}', CellIsRule(operator='greaterThan', formula=['0'], fill=FILL(GRN)))
ws.conditional_formatting.add(f'C{SR0}:E{SR0}', CellIsRule(operator='lessThanOrEqual', formula=['0'], fill=FILL(RED)))
nm('Scen_NPV_Cons', ws, f'C{SR0}'); nm('Scen_NPV_Base', ws, f'D{SR0}'); nm('Scen_NPV_Opt', ws, f'E{SR0}')
nm('Scen_IRR_Cons', ws, f'C{SR0+1}'); nm('Scen_IRR_Base', ws, f'D{SR0+1}'); nm('Scen_IRR_Opt', ws, f'E{SR0+1}')
nm('Scen_PB_Cons', ws, f'C{SR0+2}'); nm('Scen_PB_Base', ws, f'D{SR0+2}'); nm('Scen_PB_Opt', ws, f'E{SR0+2}')
r += 1
txt(ws, f'A{r}', 'Model integrity: Engine LIVE row NPV equals CashFlow NPV', bold=True)
put(ws, f'C{r}', f'=IF(ABS({EM(0, LIVE_ENG)}/100000-NPV)<0.01,"OK","CHECK")', 'calc', bold=True); nm('Recon_Check', ws, f'C{r}')
put(ws, f'D{r}', f'={EM(0, LIVE_ENG)}/100000', 'link', 'lakh'); put(ws, f'E{r}', '=NPV', 'link', 'lakh'); r += 2

sect(ws, r, 'B. Sensitivity table – one lever at a time (others at Base Case); low = Conservative value, high = Optimistic value', 14); r += 1
hdr(ws, r, 1, ['Lever', 'Low value', 'High value', 'NPV low ₹ lakh', 'NPV high ₹ lakh', 'ΔNPV low', 'ΔNPV high', 'Swing', 'IRR low', 'IRR high', 'Payback low', 'Payback high', 'LCOS low', 'LCOS high', 'Y1 savings low ₹ lakh', 'Y1 savings high ₹ lakh', 'Profit low ₹ lakh', 'Profit high ₹ lakh'])
for cc in 'OPQR': ws.column_dimensions[cc].width = 14
r += 1
SENS0 = r; SENS_ROW = {}
for i, (n_, lab, unit, lo, base, hi, fm, note) in enumerate(LEV):
    rl, rh = TOR_ROWS[n_]
    txt(ws, f'A{r}', lab, wrap=False)
    put(ws, f'B{r}', f'=C{LEV_ROW[n_]}', 'link', fm); put(ws, f'C{r}', f'=E{LEV_ROW[n_]}', 'link', fm)
    put(ws, f'D{r}', f'={EM(0, rl)}/100000', 'link', 'lakh'); put(ws, f'E{r}', f'={EM(0, rh)}/100000', 'link', 'lakh')
    put(ws, f'F{r}', f'=D{r}-Scen_NPV_Base', 'calc', 'lakh'); put(ws, f'G{r}', f'=E{r}-Scen_NPV_Base', 'calc', 'lakh')
    put(ws, f'H{r}', f'=ABS(G{r}-F{r})+ROW()/10000000', 'calc', 'lakh')
    put(ws, f'I{r}', f'={EM(1, rl)}', 'link', 'pct'); put(ws, f'J{r}', f'={EM(1, rh)}', 'link', 'pct')
    put(ws, f'K{r}', f'={EM(2, rl)}', 'link', 'num1'); put(ws, f'L{r}', f'={EM(2, rh)}', 'link', 'num1')
    put(ws, f'M{r}', f'={EM(3, rl)}', 'link', 'rs2'); put(ws, f'N{r}', f'={EM(3, rh)}', 'link', 'rs2')
    put(ws, f'O{r}', f'={EM(4, rl)}/100000', 'link', 'lakh'); put(ws, f'P{r}', f'={EM(4, rh)}/100000', 'link', 'lakh')
    put(ws, f'Q{r}', f'={EM(5, rl)}/100000', 'link', 'lakh'); put(ws, f'R{r}', f'={EM(5, rh)}/100000', 'link', 'lakh')
    SENS_ROW[n_] = r; r += 1
SENS1 = r - 1
r += 1
sect(ws, r, 'C. Tornado chart data – ranked by NPV swing (largest at top of chart)', 8); r += 1
hdr(ws, r, 1, ['Rank (small→large)', 'Lever', 'ΔNPV at low value', 'ΔNPV at high value']); r += 1
TOR0 = r
for k in range(1, 11):
    put(ws, f'A{r}', k, 'calc', 'int')
    put(ws, f'B{r}', f'=INDEX($A${SENS0}:$A${SENS1},MATCH(SMALL($H${SENS0}:$H${SENS1},A{r}),$H${SENS0}:$H${SENS1},0))', 'calc')
    put(ws, f'C{r}', f'=INDEX($F${SENS0}:$F${SENS1},MATCH(SMALL($H${SENS0}:$H${SENS1},A{r}),$H${SENS0}:$H${SENS1},0))', 'calc', 'lakh')
    put(ws, f'D{r}', f'=INDEX($G${SENS0}:$G${SENS1},MATCH(SMALL($H${SENS0}:$H${SENS1},A{r}),$H${SENS0}:$H${SENS1},0))', 'calc', 'lakh')
    r += 1
TOR1 = r - 1
nm('Top_Driver', ws, f'B{TOR1}')
def tornado(anchor_ws, anchor):
    ch = BarChart(); ch.type = 'bar'; ch.grouping = 'clustered'; ch.overlap = 100
    ch.title = 'Sensitivity (tornado): change in NPV vs Base, ₹ lakh'
    data = Reference(WS['Scenarios'], min_col=3, min_row=TOR0 - 1, max_col=4, max_row=TOR1)
    cats = Reference(WS['Scenarios'], min_col=2, min_row=TOR0, max_row=TOR1)
    ch.add_data(data, titles_from_data=True); ch.set_categories(cats)
    ch.height = 9; ch.width = 18
    ch.roundedCorners = False; ch.legend.position = 'b'; ch.legend.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False; ch.title.overlay = False
    ch.x_axis.tickLblPos = 'low'
    ch.series[0].graphicalProperties.solidFill = 'C00000'; ch.series[1].graphicalProperties.solidFill = '2F5597'
    anchor_ws.add_chart(ch, anchor)
tornado(ws, f'F{TOR0 - 2}')

# ================================================================ DASHBOARD
ws = WS['Dashboard']
title(ws, 'Sheet 1 – Executive Dashboard: Commercial BESS Purchase Evaluation')
put(ws, 'A2', '=Proj_Name&" | "&Location&", "&State&" | "&Cur_Config&" "&Chem&" | Scenario: "&Scen_Sel', 'link')
ws['A2'].border = Border(); ws['A2'].font = Font(name=FN, italic=True, color='008000', size=10)
setw(ws, {'A': 44, 'B': 16, 'C': 10, 'D': 22, 'E': 3})
txt(ws, 'A4', 'INVESTMENT VERDICT', bold=True, size=12, color=NAVY)
put(ws, 'B4', '=IF(AND(ISNUMBER(NPV),NPV>0,ISNUMBER(Payback),Payback<=Payback_Good),"ATTRACTIVE",IF(OR(AND(ISNUMBER(NPV),NPV>0),AND(ISNUMBER(Payback),Payback<=Payback_OK)),"MARGINAL","UNATTRACTIVE"))', 'calc', bold=True)
ws.merge_cells('B4:D4'); ws['B4'].alignment = CENTER; ws['B4'].font = Font(name=FN, bold=True, size=14)
ws.conditional_formatting.add('B4', FormulaRule(formula=['B4="ATTRACTIVE"'], fill=FILL('63BE7B')))
ws.conditional_formatting.add('B4', FormulaRule(formula=['B4="MARGINAL"'], fill=FILL('FFD966')))
ws.conditional_formatting.add('B4', FormulaRule(formula=['B4="UNATTRACTIVE"'], fill=FILL('F8696B')))
hdr(ws, 6, 1, ['Key metric', 'Value', 'Unit', 'Status'])
K = [
 ('S', 'Investment & configuration'),
 ('Total project investment (CAPEX, live)', '=CAPEX_Live/100000', '₹ lakh', 'lakh', None),
 ('BESS rated capacity', '=Rated_kWh/1000', 'MWh', 'num2', None),
 ('BESS power rating', '=Rated_kW/1000', 'MW', 'num2', None),
 ('Usable battery capacity (BoL)', '=Usable_BoL/1000', 'MWh', 'num2', None),
 ('Duration / C-rate', '=TEXT(Duration_h,"0.0")&" h / "&TEXT(CRate_Live,"0.00")&"C"', '', 'gen', None),
 ('Cost per kWh of usable capacity', '=Cost_per_Usable', '₹/kWh', 'rs', '=IF(Cost_per_kWh<=25000,"Within benchmark","Above benchmark")'),
 ('S', 'Energy & technical'),
 ('Daily energy discharge (Y1, operating day)', '=ArbE_Y1/Op_Days', 'kWh/day', 'num', None),
 ('Annual energy discharge (Y1)', '=CashFlow!D48', 'MWh/yr', 'num', None),
 ('Round-trip efficiency (AC-AC)', '=L_RTE', '%', 'pct', None),
 ('Battery degradation – first year fade', '=Fade_Y1', '%/yr', 'pct2', None),
 ('SOH at end of project life', '=SOH_End', '%', 'pct', None),
 ('Year SOH first falls below 80%', '=Yr80', 'year', 'gen', None),
 ('Augmentation events over life', '=Aug_Count', 'no.', 'int', None),
 ('S', 'Annual economics (Year 1)'),
 ('Annual electricity cost savings', '=CashFlow!D15', '₹ lakh', 'lakh', None),
 ('Annual avoided DG cost', '=CashFlow!D16', '₹ lakh', 'lakh', None),
 ('Annual revenue / other value', '=CashFlow!D17', '₹ lakh', 'lakh', None),
 ('Annual operating expenses (O&M)', '=-CashFlow!D20', '₹ lakh', 'lakh', None),
 ('Net annual cash flow (EBITDA, Y1)', '=CashFlow!D23', '₹ lakh', 'lakh', '=IF(CashFlow!D23>0,"Positive","Negative")'),
 ('S', 'Returns (post-tax, project life)'),
 ('Simple payback period', '=Payback', 'years', 'num1', '=IF(ISNUMBER(Payback),IF(Payback<=Payback_Good,"Attractive",IF(Payback<=Payback_OK,"Marginal","Unattractive")),"Unattractive")'),
 ('Discounted payback', '=Payback_Disc', 'years', 'num1', None),
 ('Project IRR', '=IRR_Proj', '%', 'pct', '=IF(ISNUMBER(IRR_Proj),IF(IRR_Proj>=WACC+0.03,"Attractive",IF(IRR_Proj>=WACC,"Marginal","Unattractive")),"Unattractive")'),
 ('Equity IRR', '=IRR_Eq', '%', 'pct', '=IF(ISNUMBER(IRR_Eq),IF(IRR_Eq>=Ke,"Attractive",IF(IRR_Eq>=WACC,"Marginal","Unattractive")),"Unattractive")'),
 ('NPV @ WACC', '=NPV', '₹ lakh', 'lakh', '=IF(NPV>0,"Attractive",IF(NPV>-0.1*CAPEX_Live/100000,"Marginal","Unattractive"))'),
 ('Discount rate (WACC)', '=WACC', '%', 'pct2', None),
 ('ROI (lifetime)', '=ROI', '%', 'pct', None),
 ('Lifetime profitability (net post-tax cash)', '=Profit_Life', '₹ lakh', 'lakh', '=IF(Profit_Life>0,"Positive","Negative")'),
 ('Levelised cost of storage (incl. charging)', '=LCOS', '₹/kWh', 'rs2', None),
 ('LCOS excl. charging vs ToD spread', '=LCOS_ExChg', '₹/kWh', 'rs2', '=IF(LCOS_ExChg<Spread,"Below spread","Above spread")'),
 ('Cost per unit of energy delivered (undiscounted)', '=CoE_Delivered', '₹/kWh', 'rs2', None),
 ('Minimum DSCR', '=DSCR_Min', 'x', '0.00"x"', '=IF(ISNUMBER(DSCR_Min),IF(DSCR_Min>=1.3,"Bankable",IF(DSCR_Min>=1,"Tight","Below 1.0")),"-")'),
 ('S', 'Sizing & scenarios'),
 ('Best configuration (screening, NPV proxy)', '=Best_Config', '', 'gen', None),
 ('NPV – Conservative / Base / Optimistic', '=TEXT(Scen_NPV_Cons,"#,##0.0")&" / "&TEXT(Scen_NPV_Base,"#,##0.0")&" / "&TEXT(Scen_NPV_Opt,"#,##0.0")', '₹ lakh', 'gen', None),
 ('Largest NPV driver (tornado)', '=Top_Driver', '', 'gen', None),
 ('Model integrity checks', '=IF(AND(Bill_Check="OK",Rev_Check="OK",Recon_Check="OK",DoD<=SOC_Max-SOC_Min+0.0001,L_Life<=20),"All checks OK","CHECK – see Tariff/Revenue/Scenarios")', '', 'gen', None),
]
r = 7; KPI_ROWS = {}
for it in K:
    if it[0] == 'S':
        sect(ws, r, it[1], 4); r += 1; continue
    lab, f, unit, fm, st = it
    txt(ws, f'A{r}', lab, wrap=False); put(ws, f'B{r}', f, 'link', fm, bold=True); txt(ws, f'C{r}', unit, wrap=False, size=9)
    ws[f'B{r}'].alignment = Alignment(horizontal='right')
    if st: put(ws, f'D{r}', st, 'calc')
    else: ws[f'D{r}'].border = BOX
    KPI_ROWS[lab] = r; r += 1
for txt_, col in [('Attractive', '63BE7B'), ('Within benchmark', '63BE7B'), ('Positive', '63BE7B'), ('Bankable', '63BE7B'), ('Below spread', '63BE7B'),
                  ('Marginal', 'FFD966'), ('Tight', 'FFD966'),
                  ('Unattractive', 'F8696B'), ('Negative', 'F8696B'), ('Above benchmark', 'F8696B'), ('Below 1.0', 'F8696B'), ('Above spread', 'F8696B')]:
    ws.conditional_formatting.add(f'D7:D{r}', FormulaRule(formula=[f'D7="{txt_}"'], fill=FILL(col)))
ws.conditional_formatting.add(f'B7:B{r}', FormulaRule(formula=[f'ISNUMBER(SEARCH("CHECK",B7))'], fill=FILL(RED)))
r += 1
txt(ws, f'A{r}', 'Legend: green = financially attractive, amber = marginal, red = unattractive / risk. Thresholds: payback ≤ Payback_Good (attractive) / ≤ Payback_OK (marginal); IRR ≥ WACC + 3 pts (attractive). Change thresholds on Inputs §7.', size=9, italic=True)
ws.merge_cells(f'A{r}:D{r}'); ws.row_dimensions[r].height = 36
ws.freeze_panes = 'A7'

def style_chart(ch, t, ytitle=None):
    ch.title = t; ch.roundedCorners = False; ch.height = 7.5; ch.width = 16
    ch.legend.position = 'b'; ch.legend.overlay = False; ch.title.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False
    if ytitle:
        ch.y_axis.title = ytitle; ch.y_axis.title.overlay = False
CFW = WS['CashFlow']; DGW = WS['Degradation']
# 1 annual cash flow
c1 = BarChart(); c1.type = 'col'
c1.series.append(Series(Reference(CFW, min_col=3, min_row=30, max_col=23, max_row=30), title='Free cash flow'))
c1.set_categories(Reference(CFW, min_col=3, min_row=5, max_col=23, max_row=5))
style_chart(c1, 'Annual free cash flow (post-tax), ₹ lakh', '₹ lakh'); c1.legend = None
c1.series[0].graphicalProperties.solidFill = '2F5597'
c1.x_axis.tickLblPos = 'low'
ws.add_chart(c1, 'F4')
# 2 revenue vs opex
c2 = BarChart(); c2.type = 'col'; c2.grouping = 'clustered'
s1 = Series(Reference(CFW, min_col=4, min_row=14, max_col=23, max_row=14), title='Savings & revenue')
s2 = Series(Reference(CFW, min_col=4, min_row=50, max_col=23, max_row=50), title='Operating costs (O&M + aug. + repl.)')
c2.series.append(s1); c2.series.append(s2)
c2.set_categories(Reference(CFW, min_col=4, min_row=5, max_col=23, max_row=5))
style_chart(c2, 'Savings & revenue vs operating expenses, ₹ lakh', '₹ lakh')
c2.series[0].graphicalProperties.solidFill = '2F5597'; c2.series[1].graphicalProperties.solidFill = 'C00000'
ws.add_chart(c2, 'P4')
# 3 degradation
c3 = LineChart()
c3.series.append(Series(Reference(DGW, min_col=7, min_row=7, max_row=26), title='SOH start of year'))
c3.series.append(Series(Reference(DGW, min_col=8, min_row=7, max_row=26), title='SOH end of year (before augmentation)'))
c3.set_categories(Reference(DGW, min_col=1, min_row=7, max_row=26))
style_chart(c3, 'Battery state of health over project life', 'SOH'); c3.y_axis.number_format = '0%'; c3.y_axis.scaling.min = 0.5; c3.y_axis.scaling.max = 1.05
for _s in c3.series: _s.smooth = False
ws.add_chart(c3, 'F20')
# 4 energy throughput
c4 = BarChart(); c4.type = 'col'
c4.series.append(Series(Reference(DGW, min_col=16, min_row=7, max_row=26), title='Energy discharged (MWh)'))
c4.set_categories(Reference(DGW, min_col=1, min_row=7, max_row=26))
style_chart(c4, 'Annual energy throughput, MWh', 'MWh'); c4.legend = None
c4.series[0].graphicalProperties.solidFill = '5B9BD5'
ws.add_chart(c4, 'P20')
# 5 cumulative
c5 = LineChart()
c5.series.append(Series(Reference(CFW, min_col=3, min_row=31, max_col=23, max_row=31), title='Cumulative net cash (post-tax)'))
c5.series.append(Series(Reference(CFW, min_col=3, min_row=51, max_col=23, max_row=51), title='Cumulative gross savings'))
c5.set_categories(Reference(CFW, min_col=3, min_row=5, max_col=23, max_row=5))
style_chart(c5, 'Cumulative savings & payback, ₹ lakh', '₹ lakh')
c5.x_axis.tickLblPos = 'low'
for _s in c5.series: _s.smooth = False
ws.add_chart(c5, 'F36')
# 6 capex breakdown (vertical columns)
CXW = WS['CAPEX']
c6 = BarChart(); c6.type = 'col'
c6.series.append(Series(Reference(CXW, min_col=2, min_row=CAPEX_CAT[0], max_row=CAPEX_CAT[1]), title='₹ lakh'))
c6.set_categories(Reference(CXW, min_col=1, min_row=CAPEX_CAT[0], max_row=CAPEX_CAT[1]))
style_chart(c6, 'CAPEX breakdown, ₹ lakh', '₹ lakh'); c6.legend = None
c6.series[0].graphicalProperties.solidFill = '1F3864'
ws.add_chart(c6, 'P36')
# 7 tornado
tornado(ws, 'F52')
# scenario columns chart
c8 = BarChart(); c8.type = 'col'
c8.series.append(Series(Reference(WS['Scenarios'], min_col=3, min_row=SR0, max_col=5, max_row=SR0), title='NPV ₹ lakh'))
c8.set_categories(Reference(WS['Scenarios'], min_col=3, min_row=SR0 - 1, max_col=5, max_row=SR0 - 1))
style_chart(c8, 'NPV by scenario, ₹ lakh', '₹ lakh'); c8.legend = None
c8.series[0].graphicalProperties.solidFill = '2F5597'
c8.x_axis.tickLblPos = 'low'
ws.add_chart(c8, 'R52')
