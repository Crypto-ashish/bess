# -*- coding: utf-8 -*-
"""Part 1: styles, helpers, Guide, Inputs, Tariff."""
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side, Protection
from openpyxl.workbook.defined_name import DefinedName
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.utils import get_column_letter as CL
from openpyxl.comments import Comment

FN = 'Arial'
NAVY = '1F3864'; BLUE_HDR = '2F5597'; SECT = 'DDEBF7'; YEL = 'FFFF99'; RED = 'F8CBAD'; GRN = 'C6EFCE'; AMB = 'FFEB9C'; GREY = 'F2F2F2'
F_IN = Font(name=FN, color='0000FF', size=10)
F_CALC = Font(name=FN, color='000000', size=10)
F_LINK = Font(name=FN, color='008000', size=10)
F_B = Font(name=FN, bold=True, size=10)
F_HDR = Font(name=FN, bold=True, color='FFFFFF', size=10)
F_TITLE = Font(name=FN, bold=True, color=NAVY, size=14)
F_SUB = Font(name=FN, italic=True, color='595959', size=9)
FILL = lambda c: PatternFill('solid', start_color=c, end_color=c)
thin = Side(style='thin', color='BFBFBF')
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
WRAP = Alignment(wrap_text=True, vertical='top')
CENTER = Alignment(horizontal='center', vertical='center', wrap_text=True)

FMT = {'rs': '#,##0;(#,##0);"-"', 'rs2': '#,##0.00;(#,##0.00);"-"', 'lakh': '#,##0.00;(#,##0.00);"-"',
       'pct': '0.0%;(0.0%);"-"', 'pct2': '0.00%', 'num': '#,##0;(#,##0);"-"', 'num1': '#,##0.0', 'num2': '0.00',
       'x': '0.00"x"', 'yr': '0.0" yrs"', 'gen': 'General', 'int': '0'}

wb = Workbook()
NAMES = {}

def nm(name, ws, ref):
    ref_abs = '$' + ''.join(ch for ch in ref if ch.isalpha()) + '$' + ''.join(ch for ch in ref if ch.isdigit())
    wb.defined_names[name] = DefinedName(name, attr_text=f"'{ws.title}'!{ref_abs}")
    NAMES[name] = f"'{ws.title}'!{ref_abs}"

def setw(ws, widths):
    for k, v in widths.items():
        ws.column_dimensions[k].width = v

def title(ws, text, sub=None):
    ws['A1'] = text; ws['A1'].font = F_TITLE
    if sub:
        ws['A2'] = sub; ws['A2'].font = F_SUB
    ws.sheet_view.showGridLines = False

def hdr(ws, row, col, labels, fill=NAVY):
    for i, l in enumerate(labels):
        c = ws.cell(row=row, column=col + i, value=l)
        c.font = F_HDR; c.fill = FILL(fill); c.alignment = CENTER; c.border = BOX

def sect(ws, row, text, ncol=6, col=1):
    for i in range(ncol):
        ws.cell(row=row, column=col + i).fill = FILL(SECT)
    c = ws.cell(row=row, column=col, value=text); c.font = Font(name=FN, bold=True, color=NAVY, size=10)

def put(ws, ref, val, kind='calc', fmt=None, verify=False, bold=False):
    c = ws[ref]
    c.value = val
    f = {'in': F_IN, 'calc': F_CALC, 'link': F_LINK}[kind]
    if bold:
        f = Font(name=FN, color=f.color, bold=True, size=10)
    c.font = f
    if fmt: c.number_format = FMT.get(fmt, fmt)
    if verify: c.fill = FILL(YEL)
    if kind == 'in': c.protection = Protection(locked=False)
    c.border = BOX
    return c

def txt(ws, ref, val, bold=False, wrap=True, color=None, size=10, italic=False):
    c = ws[ref]; c.value = val
    c.font = Font(name=FN, bold=bold, color=color or '000000', size=size, italic=italic)
    if wrap: c.alignment = WRAP
    return c

def dv_list(ws, ref, items):
    dv = DataValidation(type='list', formula1='"' + ','.join(items) + '"', allow_blank=False)
    ws.add_data_validation(dv); dv.add(ref)

def dv_range(ws, ref, lo, hi, kind='decimal'):
    dv = DataValidation(type=kind, operator='between', formula1=str(lo), formula2=str(hi))
    dv.error = f'Enter a value between {lo} and {hi}'; dv.showErrorMessage = True
    ws.add_data_validation(dv); dv.add(ref)

RESEARCH_DATE = '30-Nov-2026'

# ---------------------------------------------------------------- Sheet order
SHEETS = ['Guide', 'Dashboard', 'Inputs', 'Tariff', 'Sizing', 'CAPEX', 'OPEX', 'ChargeEcon', 'Revenue',
          'Degradation', 'CashFlow', 'Scenarios', 'Suppliers', 'DueDiligence', 'Contract', 'Regulations',
          'Benchmarks', 'FormulaDict', 'Impact', 'Report', 'Engine']
ws0 = wb.active; ws0.title = SHEETS[0]
WS = {SHEETS[0]: ws0}
for s in SHEETS[1:]:
    WS[s] = wb.create_sheet(s)

# ================================================================ INPUTS
ws = WS['Inputs']
title(ws, 'Sheet 2 – Buyer Inputs & Project Assumptions',
      'Blue = editable input | Black = formula | Green = linked from another sheet | Yellow fill = assumption to verify with your supplier / DISCOM bill. Example values describe an illustrative HT industrial plant in Gurugram, Haryana – replace with your data.')
setw(ws, {'A': 6, 'B': 46, 'C': 16, 'D': 14, 'E': 16, 'F': 90})
hdr(ws, 4, 1, ['#', 'Parameter', 'Value', 'Unit', 'Type', 'Source / note'])
ws.freeze_panes = 'C5'

INP = [
 ('S', '1. Project information'),
 ('Proj_Name', 'Project name', 'Illustrative HT industrial plant – Gurugram', 'text', 'User input', 'Replace with your site name.', None),
 ('Location', 'Project location (city)', 'Gurugram', 'text', 'User input', '', None),
 ('State', 'State', 'Haryana', 'text', 'User input', 'Tariff defaults on the Tariff sheet are HERC (Haryana) HT-industry values – change them if you are in another state.', None),
 ('Category', 'Consumer category', 'Industrial', 'list', 'User input', 'Dropdown.', ['Commercial', 'Industrial']),
 ('Voltage', 'Electricity connection voltage', '11 kV', 'list', 'User input', 'Dropdown. Supply voltage drives the tariff slab.', ['LT (<1 kV)', '11 kV', '33 kV', '66 kV', '132 kV and above']),
 ('Contract_kVA', 'Contract demand', 2000, 'kVA', 'User input', 'From your HT agreement / bill.', 'num'),
 ('Sanctioned_kW', 'Sanctioned load', 1800, 'kW', 'User input', 'From your bill.', 'num'),
 ('MD_kVA', 'Recorded maximum demand (typical month)', 1900, 'kVA', 'User input', 'Highest monthly MD on your bills.', 'num'),
 ('Annual_kWh', 'Annual electricity consumption', 8000000, 'kWh/yr', 'User input', 'Sum of 12 months of bills (kWh).', 'num'),
 ('Op_Hours', 'Daily operating hours', 16, 'h/day', 'User input', 'Used for average demand. Hourly shape is set on the Tariff sheet.', 'num'),
 ('Op_Days', 'Operating days per year', 330, 'days/yr', 'User input', 'BESS arbitrage cycles are assumed on operating days only.', 'num'),
 ('Site_PF', 'Average site power factor', 0.95, 'pf', 'User input', 'Converts kWh to kVAh for kVAh-billed tariffs (HERC bills HT industry in kVAh).', 'num2'),
 ('Life_Base', 'Project life (base case)', 15, 'years', 'User input', 'Scenario lever. Model grid covers up to 20 years.', 'int'),
 ('Eval_Period', 'Evaluation period (model horizon)', 20, 'years', 'Calculated', 'Fixed 20-year grid; cash flows after project life are zero.', 'int'),
 ('COD_Year', 'Expected commissioning (COD) year', 2027, 'year', 'User input', 'Note: CEA BESS safety rules (Chapter XA) apply from 1-Apr-2027 – see Regulations sheet.', 'int'),
 ('S', '2. BESS specification'),
 ('Chem', 'Battery chemistry', 'LFP', 'list', 'User input', 'LFP dominates Indian C&I storage (see Benchmarks). Chemistry choice should be reflected in efficiency, cycle-life and price inputs.', ['LFP', 'NMC', 'Sodium-ion', 'Advanced lead-acid', 'Flow (VRFB)']),
 ('Rated_kWh', 'Rated energy capacity (nameplate, DC)', 2000, 'kWh', 'User input', 'Current configuration: 1 MW / 2 MWh. Compare alternatives on the Sizing sheet.', 'num'),
 ('Rated_kW', 'Rated power (PCS, AC)', 1000, 'kW', 'User input', '', 'num'),
 ('DoD', 'Depth of discharge (usable window)', 0.90, '%', 'Assumption', 'Supplier-specified usable window. Must be ≤ SoC max − SoC min.', 'pct'),
 ('SOC_Min', 'State of charge – minimum operating limit', 0.05, '%', 'Assumption', 'Verify with supplier BMS settings.', 'pct'),
 ('SOC_Max', 'State of charge – maximum operating limit', 0.95, '%', 'Assumption', 'Verify with supplier BMS settings.', 'pct'),
 ('RTE_Base', 'Round-trip efficiency (AC-to-AC at meter, base)', 0.88, '%', 'Assumption', 'Scenario lever. Typical LFP C&I systems are quoted ~85–90% AC-AC; no verified Indian test data found – take the supplier-guaranteed figure and verify at commissioning.', 'pct'),
 ('Eta_C', 'Charging efficiency (derived)', '=SQRT(L_RTE)', '%', 'Calculated', 'Assumes losses split equally: ηc = ηd = √RTE.', 'pct'),
 ('Eta_D', 'Discharging efficiency (derived)', '=SQRT(L_RTE)', '%', 'Calculated', 'Discharged Energy = Stored Energy × ηd.', 'pct'),
 ('C_Rate', 'C-rate (derived)', '=Rated_kW/Rated_kWh', 'C', 'Calculated', 'C-rate = Power (kW) / Capacity (kWh).', 'num2'),
 ('Init_Cap', 'Initial usable capacity at BoL (% of nameplate)', 1.00, '%', 'User input', 'Some suppliers deliver >100% at BoL; enter the FAT-tested value.', 'pct'),
 ('CycLife_Base', 'Guaranteed cycle life (to reference EoL)', 6000, 'cycles', 'Assumption', 'Scenario lever. LFP datasheets commonly quote 6,000–8,000+ cycles; use the warranted figure from the quote.', 'num'),
 ('Cyc_EoL_Ref', 'SOH at which cycle life is rated', 0.80, '%', 'Assumption', 'Cycle life is normally stated to 80% SOH.', 'pct'),
 ('Cal_Life', 'Calendar life', 20, 'years', 'Assumption', 'Information only; degradation uses calendar fade below.', 'int'),
 ('Cal_Fade', 'Calendar degradation per year', 0.010, '%/yr', 'Assumption', 'Capacity lost per year from ageing alone (at controlled temperature). Verify against supplier degradation curve.', 'pct'),
 ('Temp_F', 'Temperature stress factor', 1.10, 'x', 'Assumption', '1.0 = 25°C controlled. Use 1.2–1.4 if HVAC is undersized or ambient is regularly >40°C.', 'num2'),
 ('Warr_Yrs', 'Capacity warranty period', 10, 'years', 'Assumption', 'Enter warranty term from the supplier offer.', 'int'),
 ('Warr_SOH', 'Minimum guaranteed capacity at end of warranty', 0.70, '%', 'Assumption', 'Enter from offer (e.g. 70% at year 10).', 'pct'),
 ('Aux_kWh_day', 'Auxiliary + HVAC consumption', 50, 'kWh/day', 'Assumption', 'Container HVAC, BMS, EMS, lighting. Ask supplier for measured auxiliary load.', 'num'),
 ('Avail', 'Availability', 0.97, '%', 'Assumption', 'Share of planned cycles actually delivered; tie to contractual availability guarantee.', 'pct'),
 ('S', '3. Operating strategy & use cases'),
 ('Cycles_Day', 'Arbitrage cycles per operating day', 1.0, 'cycles/day', 'User input', 'One charge in the cheap window, one discharge in the peak window.', 'num2'),
 ('Cycles_Base', 'Planned annual cycles (base)', '=Cycles_Day*Op_Days', 'cycles/yr', 'Calculated', 'Scenario lever (base value).', 'num'),
 ('Charge_Window', 'Charging window (ToD period)', 'Solar', 'list', 'User input', 'Must match a period name on the Tariff sheet.', ['Solar', 'Normal', 'Off-peak', 'Peak']),
 ('Dis_Window', 'Discharging window (ToD period)', 'Peak', 'list', 'User input', '', ['Peak', 'Normal', 'Solar', 'Off-peak']),
 ('Planned_Shave_kVA', 'Planned peak (MD) shaving', 500, 'kVA', 'User input', 'Target reduction of monthly maximum demand.', 'num'),
 ('Peak_Event_Dur', 'Typical duration of MD peak event', 1.0, 'h', 'User input', 'From your 15-min meter data.', 'num2'),
 ('Coincide', 'Does monthly MD occur inside the discharge window?', 'Yes', 'list', 'User input', 'If No, energy is held in reserve for shaving and arbitrage cycles are reduced (avoids double-counting).', ['Yes', 'No']),
 ('Demand_Realisation', 'Demand-shaving realisation factor', 0.85, '%', 'Assumption', 'Share of months the EMS successfully clips the peak (forecast errors).', 'pct'),
 ('Outage_Hrs', 'Grid outage hours per year', 120, 'h/yr', 'User input', 'From DG log book.', 'num'),
 ('Outage_Dur', 'Average outage duration', 1.5, 'h', 'User input', '', 'num2'),
 ('Crit_kW', 'Critical load during outage', 600, 'kW', 'User input', 'Load the BESS must carry in island mode.', 'num'),
 ('SOC_Avail', 'Average SoC available when outage starts', 0.60, '%', 'Assumption', 'Battery is not always full when the grid fails.', 'pct'),
 ('DG_Cost', 'Diesel generator cost of energy', 30, '₹/kWh', 'Benchmark', 'Indicative ₹28–35/kWh (North India 2026, Secured Engineers) and ₹25–40/kWh (Powerline, Aug-2026). Use your fuel log.', 'rs2'),
 ('Backup_Value', 'Value of avoided production loss (backup)', 0, '₹/yr', 'User input', 'Enter only if BESS avoids losses the DG cannot (e.g. changeover dips).', 'num'),
 ('DR_Rev', 'Demand-response income', 0, '₹/yr', 'User input', 'No general C&I DR programme found in Haryana; keep 0 unless your DISCOM offers one.', 'num'),
 ('Anc_Rev', 'Frequency regulation / ancillary income', 0, '₹/yr', 'User input', 'Behind-the-meter assets generally cannot access CERC ancillary markets; keep 0.', 'num'),
 ('OA_Opt', 'Captive / open-access RE optimisation value', 0, '₹/yr', 'User input', 'Enter if BESS firms open-access RE (e.g. reduces banking/deviation charges).', 'num'),
 ('S', '4. Battery augmentation'),
 ('Aug_On', 'Augment capacity when SOH falls below trigger?', 'Yes', 'list', 'User input', '', ['Yes', 'No']),
 ('Aug_Trigger', 'Augmentation trigger SOH', 0.80, '%', 'Assumption', '', 'pct'),
 ('Aug_Target', 'Restore SOH to', 0.90, '%', 'Assumption', '', 'pct'),
 ('Aug_Cost', 'Augmentation cost (modules + integration, today)', 12000, '₹/kWh', 'Assumption', 'Estimated – no verified Indian quote. Request a fixed augmentation price in the LTSA.', 'num'),
 ('Aug_Cost_Chg', 'Annual change in augmentation cost', -0.02, '%/yr', 'Assumption', 'Negative = cost decline. Cell prices rebounded in 2026 (Crisil), so keep this modest.', 'pct'),
 ('S', '5. Solar (for bill comparison and solar charging)'),
 ('Solar_kWp', 'Rooftop / captive solar capacity', 1000, 'kWp', 'User input', 'Set 0 if no solar.', 'num'),
 ('Solar_Yield', 'Specific yield', 1450, 'kWh/kWp/yr', 'Assumption', 'Typical North-India figure; replace with PVsyst/actual generation.', 'num'),
 ('Solar_Opp', 'Value of surplus solar (export / banking credit)', 0, '₹/kWh', 'User input', '0 = surplus is curtailed. Enter net-metering or banking credit if applicable.', 'rs2'),
 ('S', '6. Financial assumptions'),
 ('GST_Rate', 'GST on BESS supply', 0.18, '%', 'Benchmark', 'GST 2.0 (effective 22-Sep-2025): all batteries under HSN 8507 at 18% (IESA / pv-magazine India, Sep-2025).', 'pct'),
 ('GST_ITC', 'GST input tax credit available to buyer?', 'Yes', 'list', 'Assumption', 'Usually available for plant & machinery used in a taxable business, but blocked-credit rules (s.17(5)) can apply to works contracts – confirm with your CA.', ['Yes', 'No']),
 ('Debt_Share', 'Debt share of CAPEX', 0.70, '%', 'User input', '', 'pct'),
 ('Equity_Share', 'Equity contribution', '=1-Debt_Share', '%', 'Calculated', '', 'pct'),
 ('Rate_Base', 'Financing interest rate (base)', 0.095, '%', 'Assumption', 'Scenario lever. Use your bank sanction letter.', 'pct'),
 ('Tenor', 'Loan tenure', 7, 'years', 'User input', '', 'int'),
 ('Ke', 'Cost of equity (required return)', 0.14, '%', 'User input', 'Your internal hurdle rate on equity.', 'pct'),
 ('WACC_Base', 'Discount rate = post-tax WACC (live)', '=Debt_Share*L_Rate*(1-Tax_Rate)+(1-Debt_Share)*Ke', '%', 'Calculated', 'Discount rate used for NPV/LCOS. Changes with the financing-rate lever.', 'pct2'),
 ('Inflation', 'General inflation', 0.05, '%/yr', 'Assumption', 'Escalates DG cost and other income.', 'pct'),
 ('Esc_Base', 'Electricity tariff escalation (base)', 0.03, '%/yr', 'Assumption', 'Scenario lever. HERC raised HT industry 6.65→6.95 ₹/kVAh in FY26 (+4.5%) and kept FY27 unchanged.', 'pct'),
 ('OM_Esc', 'O&M escalation', 0.05, '%/yr', 'Assumption', '', 'pct'),
 ('Tax_Rate', 'Corporate tax rate', 0.2517, '%', 'Assumption', 's.115BAA effective rate incl. surcharge & cess; change if you are on another regime.', 'pct2'),
 ('Dep_Rate', 'Tax depreciation rate (WDV)', 0.15, '%', 'Assumption', 'General plant & machinery rate assumed. Confirm BESS classification with your tax adviser.', 'pct'),
 ('Tax_Shield', 'Can tax losses/shields be used against other profits?', 'Yes', 'list', 'User input', 'Yes for a profitable company buying the BESS for its own plant.', ['Yes', 'No']),
 ('WC', 'Working capital (spares inventory)', 300000, '₹', 'Assumption', 'Recovered at end of life.', 'num'),
 ('Residual_Pct', 'Residual / recycling value at end of life (% of battery cost)', 0.05, '%', 'Assumption', 'Estimate. Depends on buy-back clause and EPR arrangements.', 'pct'),
 ('PCS_Repl_Year', 'PCS / inverter replacement year', 12, 'year', 'Assumption', 'Replaced only if within project life.', 'int'),
 ('PCS_Repl_Pct', 'PCS replacement cost (% of original PCS cost, real)', 0.60, '%', 'Assumption', '', 'pct'),
 ('S', '7. Decision thresholds (dashboard traffic lights)'),
 ('Payback_Good', 'Payback regarded as attractive (≤)', 6, 'years', 'User input', '', 'num1'),
 ('Payback_OK', 'Payback regarded as marginal (≤)', 9, 'years', 'User input', '', 'num1'),
 ('S', '8. Linked summary of cost inputs (edit them on the CAPEX / OPEX / Tariff sheets)'),
]
r = 5; idx = 1
for it in INP:
    if it[0] == 'S':
        sect(ws, r, it[1]); r += 1; continue
    name, label, val, unit, kind, note, extra = it
    ws.cell(row=r, column=1, value=idx).font = F_CALC
    txt(ws, f'B{r}', label, wrap=False)
    is_formula = isinstance(val, str) and val.startswith('=')
    k = 'calc' if (is_formula or kind == 'Calculated') else 'in'
    verify = kind in ('Assumption', 'Benchmark')
    fmt = None
    if isinstance(extra, list):
        dv_list(ws, f'C{r}', extra)
    elif extra:
        fmt = extra
    put(ws, f'C{r}', val, k, fmt, verify=verify)
    txt(ws, f'D{r}', unit, wrap=False)
    txt(ws, f'E{r}', kind, wrap=False, color=('0000FF' if kind == 'User input' else ('C00000' if kind == 'Assumption' else ('7030A0' if kind == 'Benchmark' else '000000'))))
    txt(ws, f'F{r}', note, wrap=False, size=9)
    nm(name, ws, f'C{r}')
    r += 1; idx += 1
INPUT_LINK_ROW = r
dv_range(ws, NAMES['DoD'].split('!')[1].replace('$', ''), 0.5, 1.0)
dv_range(ws, NAMES['RTE_Base'].split('!')[1].replace('$', ''), 0.6, 0.99)
dv_range(ws, NAMES['Life_Base'].split('!')[1].replace('$', ''), 5, 20, 'whole')
dv_range(ws, NAMES['Site_PF'].split('!')[1].replace('$', ''), 0.7, 1.0)
# DoD sanity check
txt(ws, 'H5', 'Input checks', bold=True)
put(ws, 'H6', '=IF(DoD<=SOC_Max-SOC_Min+0.0001,"OK – DoD within SoC window","CHECK – DoD exceeds SoC window")')
put(ws, 'H7', '=IF(L_Life<=Eval_Period,"OK – life within 20-yr grid","CHECK – project life > 20 years")')
put(ws, 'H8', '=IF(Aug_Target>Aug_Trigger,"OK – augmentation target above trigger","CHECK – target must exceed trigger")')
ws.column_dimensions['H'].width = 42

# ================================================================ TARIFF
ws = WS['Tariff']
title(ws, 'Sheet 3 – Electricity Consumption & Tariff Analysis (DISCOM tariff calculator)',
      'Enter your actual DISCOM tariff in the blue cells. Defaults: HERC HT industry 11 kV FY2025-26 (unchanged for FY2026-27). ToD multipliers default to the Ministry of Power minimum structure – verify against your bill.')
setw(ws, {'A': 34, 'B': 15, 'C': 15, 'D': 15, 'E': 15, 'F': 15, 'G': 15, 'H': 60})
sect(ws, 4, 'A. Tariff inputs', 8)
TI = [
 ('Bill_Unit', 'Energy billing unit', 'kVAh', 'list', ['kVAh', 'kWh'], 'HERC bills HT industry per kVAh.', False),
 ('Rate_In', 'Base energy charge', 6.95, 'rs2', None, 'HERC FY2025-26 HT industry at 11 kV: ₹6.95/kVAh (revised from ₹6.65); FY2026-27 tariff kept unchanged (Tribune, Mar-2026).', True),
 ('Demand_Rate_In', 'Fixed / demand charge (₹ per kVA per month)', 290, 'rs2', None, 'HERC FY2025-26 HT industry fixed charge revised ₹165→₹290/kVA/month (ThePrint/PTI, Apr-2025). Verify billing basis below.', True),
 ('Demand_Basis', 'Demand charge billed on', 'Recorded MD', 'list', ['Recorded MD', 'Contract Demand'], 'CRITICAL: if billed on contract demand, BESS saves demand charges only if you reduce contract demand. Check your bill.', True),
 ('CD_Reduction_kVA', 'Contract-demand reduction after BESS (if billed on CD)', 0, 'num', None, 'kVA you would surrender to the DISCOM.', False),
 ('FSA', 'Fuel / power purchase adjustment surcharge', 0.37, 'rs2', None, '₹ per billing unit. 37 paise/unit FSA reported from 16-Jan-2025 (Tribune); changes quarterly – take from latest bill.', True),
 ('ED_Unit', 'Electricity duty (₹ per kWh)', 0, 'rs2', None, 'Enter from your bill (not verified for Haryana).', True),
 ('Other_Unit', 'Other per-unit levies (₹ per kWh)', 0, 'rs2', None, 'Municipal tax, cess, etc. from your bill.', False),
 ('Fixed_Other_Month', 'Other fixed monthly charges (meter rent etc.)', 0, 'num', None, '₹/month.', False),
 ('PF_Adj_Month', 'Power-factor penalty (+) / incentive (−)', 0, 'num', None, '₹/month from your bill; same in all cases (BESS PCS can also supply reactive power).', False),
]
r = 5
for name, label, val, fmt, lst, note, verify in TI:
    txt(ws, f'A{r}', label, wrap=False)
    if lst: dv_list(ws, f'B{r}', lst)
    put(ws, f'B{r}', val, 'in', None if lst else fmt, verify=verify)
    txt(ws, f'H{r}', note, size=9, wrap=False)
    nm(name, ws, f'B{r}'); r += 1
txt(ws, f'A{r}', 'kWh → billing-unit conversion factor', wrap=False)
put(ws, f'B{r}', '=IF(Bill_Unit="kVAh",1/Site_PF,1)', 'calc', 'num2'); nm('Conv', ws, f'B{r}')
txt(ws, f'H{r}', 'kVAh = kWh / PF', size=9); r += 1
txt(ws, f'A{r}', 'Live energy charge (× tariff lever)', wrap=False)
put(ws, f'B{r}', '=Rate_In*L_TariffF', 'calc', 'rs2'); nm('Rate_Live', ws, f'B{r}'); r += 1
txt(ws, f'A{r}', 'Live demand charge (× tariff lever)', wrap=False)
put(ws, f'B{r}', '=Demand_Rate_In*L_TariffF', 'calc', 'rs2'); nm('Demand_Live', ws, f'B{r}'); r += 2

sect(ws, r, 'B. Time-of-Day periods (Electricity (Rights of Consumers) Amendment Rules 2023: C&I peak ≥1.20× normal; solar hours ≥20% below normal)', 8); r += 1
hdr(ws, r, 1, ['ToD period', 'Multiplier on energy charge', 'Hours / day', 'Daily kWh (op day)', 'Annual kWh', '₹ per kWh at meter', 'Share of energy'])
r += 1
PER = [('Peak', 1.20), ('Solar', 0.80), ('Normal', 1.00), ('Off-peak', 1.00)]
PER_ROW0 = r
for i, (p, m) in enumerate(PER):
    rr = r + i
    put(ws, f'A{rr}', p, 'calc', bold=True)
    put(ws, f'B{rr}', m, 'in', 'num2', verify=True)
    put(ws, f'C{rr}', f'=COUNTIF($B${{H0}}:$B${{H23}},A{rr})', 'calc', 'num')
    put(ws, f'D{rr}', f'=SUMIF($B${{H0}}:$B${{H23}},A{rr},$D${{H0}}:$D${{H23}})', 'calc', 'num')
    put(ws, f'E{rr}', f'=D{rr}*Op_Days', 'calc', 'num')
    put(ws, f'F{rr}', f'=Conv*(Rate_Live*B{rr}+FSA)+ED_Unit+Other_Unit', 'calc', 'rs2')
    put(ws, f'G{rr}', f'=IF(SUM($E${PER_ROW0}:$E${PER_ROW0+3})>0,E{rr}/SUM($E${PER_ROW0}:$E${PER_ROW0+3}),0)', 'calc', 'pct')
PER_ROWS = {p: PER_ROW0 + i for i, (p, m) in enumerate(PER)}
r += 4
txt(ws, f'A{r}', 'Total', bold=True)
put(ws, f'C{r}', f'=SUM(C{PER_ROW0}:C{PER_ROW0+3})', 'calc', 'num'); put(ws, f'D{r}', f'=SUM(D{PER_ROW0}:D{PER_ROW0+3})', 'calc', 'num')
put(ws, f'E{r}', f'=SUM(E{PER_ROW0}:E{PER_ROW0+3})', 'calc', 'num')
txt(ws, f'H{r}', 'Check: annual kWh across periods should equal annual consumption input →', size=9)
put(ws, f'G{r}', f'=IF(ABS(E{r}-Annual_kWh)<1,"OK","CHECK")', 'calc')
r += 1
PR = f'$A${PER_ROW0}:$A${PER_ROW0+3}'
for nmn, src in [('Mult_Dis', 'Dis_Window'), ('Mult_Chg', 'Charge_Window')]:
    txt(ws, f'A{r}', f'Multiplier – {"discharge" if nmn=="Mult_Dis" else "charge"} window', wrap=False)
    put(ws, f'B{r}', f'=INDEX($B${PER_ROW0}:$B${PER_ROW0+3},MATCH({src},{PR},0))', 'calc', 'num2'); nm(nmn, ws, f'B{r}'); r += 1
txt(ws, f'A{r}', 'Multiplier – normal period', wrap=False)
put(ws, f'B{r}', f'=B{PER_ROWS["Normal"]}', 'calc', 'num2'); nm('Mult_Norm', ws, f'B{r}'); r += 1
for nmn, lab, mult in [('P_Dis', 'Price avoided in discharge window (₹/kWh)', 'Mult_Dis'), ('P_Chg', 'Price paid in charge window (₹/kWh)', 'Mult_Chg'), ('P_Norm', 'Normal-period price (₹/kWh)', 'Mult_Norm')]:
    txt(ws, f'A{r}', lab, wrap=False)
    put(ws, f'B{r}', f'=Conv*(Rate_Live*{mult}+FSA)+ED_Unit+Other_Unit', 'calc', 'rs2'); nm(nmn, ws, f'B{r}'); r += 1
txt(ws, f'A{r}', 'Gross ToD spread (discharge − charge price)', wrap=False)
put(ws, f'B{r}', '=P_Dis-P_Chg', 'calc', 'rs2'); nm('Spread', ws, f'B{r}'); r += 1
txt(ws, f'A{r}', 'Break-even spread after RTE losses', wrap=False)
put(ws, f'B{r}', '=P_Chg/L_RTE-P_Chg', 'calc', 'rs2')
txt(ws, f'H{r}', 'Spread must exceed this before any degradation / O&M cost is recovered.', size=9); r += 1
txt(ws, f'A{r}', 'Discharge-window hours per day', wrap=False)
put(ws, f'B{r}', f'=INDEX($C${PER_ROW0}:$C${PER_ROW0+3},MATCH(Dis_Window,{PR},0))', 'calc', 'num'); nm('Dis_Hours', ws, f'B{r}'); r += 1
txt(ws, f'A{r}', 'Site load inside discharge window (kWh/day)', wrap=False)
put(ws, f'B{r}', f'=INDEX($D${PER_ROW0}:$D${PER_ROW0+3},MATCH(Dis_Window,{PR},0))', 'calc', 'num'); nm('Dis_Load_kWh', ws, f'B{r}')
txt(ws, f'H{r}', 'BESS cannot discharge more than the site consumes in this window (no export assumed).', size=9); r += 1
txt(ws, f'A{r}', 'Site load inside solar window (kWh/yr)', wrap=False)
put(ws, f'B{r}', f'=E{PER_ROWS["Solar"]}', 'calc', 'num'); nm('Solar_Load_kWh', ws, f'B{r}'); r += 2

# Load metrics
sect(ws, r, 'C. Consumption & demand metrics', 8); r += 1
LM = [('Daily_kWh', 'Daily consumption (operating day)', '=Annual_kWh/Op_Days', 'num'),
      ('Avg_kW', 'Average demand over the year', '=Annual_kWh/8760', 'num'),
      ('Avg_kW_Op', 'Average demand during operating hours', '=Daily_kWh/Op_Hours', 'num'),
      ('Peak_kW_Profile', 'Peak hourly demand from load profile', '=MAX($E${H0}:$E${H23})', 'num'),
      ('Peak_kW_MD', 'Peak demand from bills (kW)', '=MD_kVA*Site_PF', 'num'),
      ('Load_Factor', 'Load factor (annual kWh / (MD kW × 8760))', '=IF(Peak_kW_MD>0,Annual_kWh/(Peak_kW_MD*8760),0)', 'pct'),
      ('Contract_Util', 'MD as % of contract demand', '=MD_kVA/Contract_kVA', 'pct')]
for n_, lab, f, fm in LM:
    txt(ws, f'A{r}', lab, wrap=False); put(ws, f'B{r}', f, 'calc', fm); nm(n_, ws, f'B{r}'); r += 1
r += 1

# Solar
sect(ws, r, 'D. Solar generation (if any)', 8); r += 1
SL = [('Solar_Gen', 'Annual solar generation (kWh)', '=Solar_kWp*Solar_Yield'),
      ('Solar_Self', 'Self-consumed in solar window (kWh)', '=MIN(Solar_Gen,Solar_Load_kWh)'),
      ('Solar_Surplus_Raw', 'Surplus solar (kWh)', '=Solar_Gen-Solar_Self'),
      ('Solar_Surplus', 'Surplus usable for BESS charging (kWh) – only if charging in solar window', '=IF(Charge_Window="Solar",Solar_Surplus_Raw,0)')]
for n_, lab, f in SL:
    txt(ws, f'A{r}', lab, wrap=False); put(ws, f'B{r}', f, 'calc', 'num'); nm(n_, ws, f'B{r}'); r += 1
txt(ws, f'H{r-3}', 'Solar is assumed to generate only inside the solar ToD window; hourly mismatch is ignored (conservative on surplus).', size=9)
r += 1

# Bill comparison
sect(ws, r, 'E. Annual electricity bill comparison (Year 1, ₹) – energy shifts use Year-1 BESS output from the Degradation sheet', 8); r += 1
hdr(ws, r, 1, ['Line item', '1. Existing (no BESS)', '2. With BESS', '3. Solar only', '4. Solar + BESS', '', '', 'Notes']); r += 1
BR0 = r
# kWh rows per period
txt(ws, f'A{r}', 'Grid kWh – Peak period');
for col, case in zip('BCDE', [1, 2, 3, 4]):
    base = f'$E${PER_ROWS["Peak"]}'
    shift = '-IF(Dis_Window="Peak",ArbE_Y1,0)+IF(Charge_Window="Peak",ArbE_Y1/L_RTE,0)'
    put(ws, f'{col}{r}', f'={base}' + (shift if case in (2, 4) else ''), 'calc', 'num')
r += 1
txt(ws, f'A{r}', 'Grid kWh – Solar period')
for col, case in zip('BCDE', [1, 2, 3, 4]):
    f = f'=$E${PER_ROWS["Solar"]}'
    if case in (3, 4): f += '-Solar_Self'
    if case in (2, 4): f += '-IF(Dis_Window="Solar",ArbE_Y1,0)+IF(Charge_Window="Solar",ArbE_Y1/L_RTE,0)'
    if case == 4: f += '-Solar_Chg_Y1'
    put(ws, f'{col}{r}', f, 'calc', 'num')
r += 1
txt(ws, f'A{r}', 'Grid kWh – Normal period (incl. BESS auxiliaries & post-outage recharge)')
for col, case in zip('BCDE', [1, 2, 3, 4]):
    f = f'=$E${PER_ROWS["Normal"]}'
    if case in (2, 4): f += '-IF(Dis_Window="Normal",ArbE_Y1,0)+IF(Charge_Window="Normal",ArbE_Y1/L_RTE,0)+Aux_kWh_day*365+DGE_Y1/L_RTE'
    put(ws, f'{col}{r}', f, 'calc', 'num')
r += 1
txt(ws, f'A{r}', 'Grid kWh – Off-peak period')
for col, case in zip('BCDE', [1, 2, 3, 4]):
    f = f'=$E${PER_ROWS["Off-peak"]}'
    if case in (2, 4): f += '-IF(Dis_Window="Off-peak",ArbE_Y1,0)+IF(Charge_Window="Off-peak",ArbE_Y1/L_RTE,0)'
    put(ws, f'{col}{r}', f, 'calc', 'num')
r += 1
KWH0 = BR0
txt(ws, f'A{r}', 'Energy charges incl. FSA, duty (₹)', bold=True)
for col in 'BCDE':
    f = '=' + '+'.join(f'{col}{KWH0+i}*$F${PER_ROWS[p]}' for i, p in enumerate(['Peak', 'Solar', 'Normal', 'Off-peak']))
    put(ws, f'{col}{r}', f, 'calc', 'rs')
EN_ROW = r; r += 1
txt(ws, f'A{r}', 'Billed demand (kVA)')
for col, case in zip('BCDE', [1, 2, 3, 4]):
    base = 'IF(Demand_Basis="Recorded MD",MD_kVA,Contract_kVA)'
    f = f'={base}' + ('-IF(Demand_Basis="Recorded MD",ShaveKVA*Demand_Realisation*Dem_Fac_Y1,CD_Reduction_kVA)' if case in (2, 4) else '')
    put(ws, f'{col}{r}', f, 'calc', 'num')
BD_ROW = r; r += 1
txt(ws, f'A{r}', 'Demand / fixed charges (₹)')
for col in 'BCDE':
    put(ws, f'{col}{r}', f'={col}{BD_ROW}*Demand_Live*12', 'calc', 'rs')
DM_ROW = r; r += 1
txt(ws, f'A{r}', 'Other fixed charges & PF adjustment (₹)')
for col in 'BCDE':
    put(ws, f'{col}{r}', '=(Fixed_Other_Month+PF_Adj_Month)*12', 'calc', 'rs')
OF_ROW = r; r += 1
txt(ws, f'A{r}', 'Less: export / banking credit for surplus solar (₹)')
for col, case in zip('BCDE', [1, 2, 3, 4]):
    f = {1: '=0', 2: '=0', 3: '=-Solar_Surplus_Raw*Solar_Opp', 4: '=-(Solar_Surplus_Raw-Solar_Chg_Y1)*Solar_Opp'}[case]
    put(ws, f'{col}{r}', f, 'calc', 'rs')
EX_ROW = r; r += 1
txt(ws, f'A{r}', 'TOTAL ANNUAL BILL (₹)', bold=True)
for col in 'BCDE':
    put(ws, f'{col}{r}', f'={col}{EN_ROW}+{col}{DM_ROW}+{col}{OF_ROW}+{col}{EX_ROW}', 'calc', 'rs', bold=True)
TB_ROW = r; nm('Bill_NoBESS', ws, f'B{r}'); nm('Bill_BESS', ws, f'C{r}'); nm('Bill_Solar', ws, f'D{r}'); nm('Bill_SolarBESS', ws, f'E{r}'); r += 1
txt(ws, f'A{r}', 'Saving vs existing bill (₹)')
for col in 'BCDE':
    put(ws, f'{col}{r}', f'=$B${TB_ROW}-{col}{TB_ROW}', 'calc', 'rs')
r += 1
txt(ws, f'A{r}', 'Average cost (₹/kWh consumed)')
for col in 'BCDE':
    put(ws, f'{col}{r}', f'={col}{TB_ROW}/Annual_kWh', 'calc', 'rs2')
r += 1
txt(ws, f'A{r}', 'DG fuel cost avoided (off-bill, ₹)')
for col, case in zip('BCDE', [1, 2, 3, 4]):
    put(ws, f'{col}{r}', '=DGE_Y1*DG_Cost' if case in (2, 4) else '=0', 'calc', 'rs')
r += 1
txt(ws, f'A{r}', 'Reconciliation: bill saving (case 2) = Arbitrage + Demand − Aux − DG recharge from cash-flow Year 1')
put(ws, f'C{r}', f'=IF(ABS((B{TB_ROW}-C{TB_ROW})-(Arb_Y1+Dem_Y1-Aux_Y1-DGE_Y1*P_Norm/L_RTE))<1,"OK","CHECK")', 'calc')
nm('Bill_Check', ws, f'C{r}')
r += 2

# Monthly consumption
sect(ws, r, 'F. Monthly consumption profile (edit seasonal weights)', 8); r += 1
hdr(ws, r, 1, ['Month', 'Seasonal weight', 'kWh', 'Billing units (kVAh/kWh)', 'Bill without BESS (₹)', 'Bill with BESS (₹)', 'Saving (₹)']); r += 1
M0 = r
months = ['Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec', 'Jan', 'Feb', 'Mar']
for i, m in enumerate(months):
    rr = r + i
    put(ws, f'A{rr}', m, 'calc')
    put(ws, f'B{rr}', 1, 'in', 'num2')
    put(ws, f'C{rr}', f'=Annual_kWh*B{rr}/SUM($B${M0}:$B${M0+11})', 'calc', 'num')
    put(ws, f'D{rr}', f'=C{rr}*Conv', 'calc', 'num')
    put(ws, f'E{rr}', f'=$B${EN_ROW}*B{rr}/SUM($B${M0}:$B${M0+11})+($B${DM_ROW}+$B${OF_ROW})/12', 'calc', 'rs')
    put(ws, f'F{rr}', f'=$C${EN_ROW}*B{rr}/SUM($B${M0}:$B${M0+11})+($C${DM_ROW}+$C${OF_ROW})/12', 'calc', 'rs')
    put(ws, f'G{rr}', f'=E{rr}-F{rr}', 'calc', 'rs')
r += 12
txt(ws, f'A{r}', 'Total', bold=True)
for col in 'CDEFG':
    put(ws, f'{col}{r}', f'=SUM({col}{M0}:{col}{M0+11})', 'calc', 'rs', bold=True)
r += 2

# Hourly profile
sect(ws, r, 'G. Hourly load profile & ToD period map (edit period names and load weights)', 8); r += 1
hdr(ws, r, 1, ['Hour starting', 'ToD period', 'Load weight', 'kWh in hour (op day)', 'Avg kW in hour']); r += 1
H0 = r
for h in range(24):
    rr = r + h
    put(ws, f'A{rr}', f'{h:02d}:00', 'calc')
    per = 'Solar' if 9 <= h < 17 else ('Peak' if 18 <= h < 22 else 'Normal')
    put(ws, f'B{rr}', per, 'in', verify=True)
    dv_list(ws, f'B{rr}', ['Peak', 'Solar', 'Normal', 'Off-peak'])
    put(ws, f'C{rr}', 1.0 if 6 <= h < 22 else 0.10, 'in', 'num2')
    put(ws, f'D{rr}', f'=Daily_kWh*C{rr}/SUM($C${H0}:$C${H0+23})', 'calc', 'num')
    put(ws, f'E{rr}', f'=D{rr}', 'calc', 'num')
H23 = H0 + 23
txt(ws, f'H{H0}', 'Default map: Solar 09:00–17:00 (8 h), Peak 18:00–22:00 (4 h), rest Normal. HERC has directed DISCOMs to file a fresh ToD proposal (FY2026-27 order) – replace with the periods printed on your bill.', size=9)
# patch H0/H23 placeholders
for row in ws.iter_rows():
    for c in row:
        if isinstance(c.value, str) and '{H0}' in c.value:
            c.value = c.value.replace('{H0}', str(H0)).replace('{H23}', str(H23))
ws.freeze_panes = 'B4'
TARIFF_ROWS = dict(PER_ROWS=PER_ROWS, TB_ROW=TB_ROW, H0=H0)
