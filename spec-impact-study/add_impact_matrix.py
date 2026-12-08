"""Adds a skill-matrix style impact block (Durability / Performance / RTE / Cost of BESS + how)
to sheet 'Spec - Requirement ' of 'BESS_Spec & Price _Discovery.xlsx'. Columns G:K, legend below."""
import sys, copy
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
P = sys.argv[1]
wb = load_workbook(P); ws = wb['Spec - Requirement ']
FONT = 'Arial Nova Cond'
thin = Side(style='thin'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
LV = {'H': ('●●●', 'F8CBAD'), 'M': ('●●', 'FFE699'), 'L': ('●', 'E2EFDA'), 'N': ('–', 'FFFFFF')}
# (Durability, Performance, RTE, Cost, how)
M = {
 1: ('N','N','N','M','Own capex vs BOO/service: changes who pays and who carries degradation risk, not the battery itself'),
 2: ('M','M','L','L','Plant load profile sets cycles/day and power – more cycles/day = faster ageing in years'),
 3: ('H','H','M','H','Use case fixes kW:kWh, cycles/day and SOC level – backup at high SOC ages cells; solar shifting = 1 cycle/day'),
 4: ('H','M','M','M','Tier-1 cells hold spec batch to batch and have field data; Tier-2 ~10–15% cheaper cells'),
 5: ('M','H','H','M','PCS losses (98–98.5% each way) sit inside RTE; EMS SOC window and balancing protect life'),
 6: ('M','M','M','M','Install quality (cabling, earthing, HVAC) drives early faults and cable losses; EPC/BoP ≈25% of capex'),
 7: ('H','M','M','L','Integrator tunes BMS–PCS–EMS; a wrapped warranty avoids blame-shifting on degradation'),
 8: ('M','H','L','H','Oversizing raises capex but lowers DoD and C-rate per cell → longer life; ≥4 MWh blocks cheaper per kWh'),
 9: ('N','L','M','M','1,500 V = lower current → lower I²R loss and 15–20% lower DC balance-of-system'),
 10: ('M','M','L','L','PCS must give full power across the range; a narrower SOC window adds life'),
 11: ('M','L','L','M','Large-cell 1P racks = fewer cells/joints; paralleled cells can share current unevenly'),
 12: ('N','N','N','L','Only foundation, crane and transport cost'),
 13: ('M','L','N','M','MWh per container sets land/civil cost; tight spacing makes hot spots'),
 14: ('H','H','M','H','Higher C-rate = more heat and fade, more PCS cost; 2-h ≈ US$124 vs 4-h ≈ US$110 per kWh'),
 15: ('L','H','H','M','This is the RTE spec – each 1 pt ≈ 1% more delivered energy / lower charging bill'),
 16: ('M','M','M','M','DC-coupled skips one conversion; AC-coupled blocks are easier to augment later'),
 17: ('H','H','H','M','Biggest life lever: 45 °C vs 25 °C ≈1.7× faster fade; cooling energy 2–3% (liquid) vs 5–8% (air) cuts RTE'),
 18: ('H','N','N','M','UL 9540A proves no fire spread; certified products cost more but needed for insurance / NOC'),
 19: ('H','N','N','H','More warranted cycles = lower ₹ per delivered kWh over life'),
 20: ('H','N','N','M','Longer design life spreads capex but adds LTSA and augmentation cost'),
 21: ('H','N','N','M','Long warranty moves defect risk to supplier; extended warranty/LTSA is real OpEx'),
 22: ('M','H','H','L','RTE and availability guarantees with LD keep supplier tied to performance'),
 23: ('H','M','N','M','Year-by-year SOH guarantee (≥70% at Y12) protects usable kWh; tighter table = higher price'),
 24: ('H','M','M','H','LFP: cheapest Li-ion, ~67% longer life than NMC, thermally stable; Na-ion lower density and RTE'),
 25: ('M','L','N','L','Prismatic Al-case storage cells: lowest ₹/kWh at scale, proven field record'),
 26: ('N','N','N','N','Not a selection driver for stationary storage'),
 27: ('M','N','N','L','Standard footprint keeps spare and augmentation cells available for 12–15 years'),
 28: ('M','M','L','H','587 Ah: ~40% fewer cells, 6.25 MWh/20-ft, 10–15% lower integration cost (maker claim) but less field data'),
 29: ('N','N','N','N','Fixed by chemistry (LFP 3.2 V)'),
 30: ('N','L','N','M','Follows cell Ah × V – bigger cell, fewer cells'),
 31: ('L','M','N','M','Higher Wh/L = fewer containers and less land; denser packs need better cooling'),
 32: ('M','N','N','L','IEC 62619 / UN 38.3 / BIS = cell safety and transport compliance'),
 33: ('N','N','N','H','Headline capex – falls with scale, longer duration and bigger cells'),
 34: ('N','N','N','H','DC block + PCS + EMS + cooling – the main supply price'),
 35: ('N','N','N','H','Cells now only 25–45% of capex; China export VAT rebate ends 1-Jan-2027 (+2–4%)'),
 36: ('N','N','N','M','DC block ≈38–45% of capex'),
 37: ('L','L','M','M','AC side ≈18% of capex; HVAC and transformer choice changes aux losses'),
 38: ('L','N','N','M','EPC & BoP ≈25% of capex; include civil for like-for-like bids'),
 39: ('M','M','L','M','Good O&M and augmentation keep SOH and availability up'),
}
hdr = ws['A1']
heads = ['Durability', 'Performance', 'RTE', 'Cost of BESS', 'How it affects (why)']
for i, h in enumerate(heads):
    c = ws.cell(row=1, column=7 + i, value=h)
    c.font = copy.copy(hdr.font); c.fill = copy.copy(hdr.fill); c.border = copy.copy(hdr.border)
    c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
for r in range(2, 41):
    n = int(ws.cell(row=r, column=1).value)
    vals = M[n]
    for i in range(4):
        sym, col = LV[vals[i]]
        c = ws.cell(row=r, column=7 + i, value=sym)
        c.font = Font(name=FONT, size=11, bold=True, color='1F4E78')
        c.fill = PatternFill('solid', fgColor=col); c.border = BOX
        c.alignment = Alignment(horizontal='center', vertical='center')
    c = ws.cell(row=r, column=11, value=vals[4])
    c.font = Font(name=FONT, size=10); c.border = BOX
    c.alignment = Alignment(wrap_text=True, vertical='top')
    h = ws.row_dimensions[r].height
    if h is not None and h < 30: ws.row_dimensions[r].height = 30
for col, w in zip('GHIJK', (11, 12, 9, 12, 48)):
    ws.column_dimensions[col].width = w
# legend
r0 = 43
ws.cell(row=r0, column=7, value='Impact legend').font = Font(name=FONT, size=10, bold=True, color='1F4E78')
for i, (k, t) in enumerate([('H', 'High – changing this spec moves it a lot'), ('M', 'Medium'), ('L', 'Low'), ('N', 'No real effect')], 1):
    sym, col = LV[k]
    c = ws.cell(row=r0 + i, column=7, value=sym)
    c.font = Font(name=FONT, size=11, bold=True, color='1F4E78'); c.fill = PatternFill('solid', fgColor=col)
    c.border = BOX; c.alignment = Alignment(horizontal='center')
    ws.cell(row=r0 + i, column=8, value=t).font = Font(name=FONT, size=9)
ws.cell(row=r0 + 6, column=7, value='Source: BESS_39Spec_Impact_Cost_Performance_Durability.xlsx (bess repo, Dec-2026) – ratings are engineering judgement backed by that study\'s sources.').font = Font(name=FONT, size=8, italic=True, color='595959')
wb.save(P)
print('done')
