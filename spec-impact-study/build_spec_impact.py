"""Builds BESS_39Spec_Impact_Cost_Performance_Durability.xlsx in the repo root.
How each of the 39 SMC spec items changes battery cost, performance and durability,
plus a formula-driven option comparison (cost per delivered kWh + weighted score).
Run: python build_spec_impact.py   (then recalc in Excel / LibreOffice)."""
import os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.comments import Comment

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..',
                   'BESS_39Spec_Impact_Cost_Performance_Durability.xlsx')
FONT = 'Arial Nova Cond'
NAVY, LBLUE, YEL = '1F4E78', 'DDEBF7', 'FFF2CC'
H_FILL, M_FILL, L_FILL = 'F8CBAD', 'FFE699', 'E2EFDA'
thin = Side(style='thin', color='BFBFBF')
BOX = Border(left=thin, right=thin, top=thin, bottom=thin)

def f(size=10, bold=False, color=None, italic=False):
    return Font(name=FONT, size=size, bold=bold, color=color, italic=italic)

def fill(c):
    return PatternFill('solid', fgColor=c)

def title(ws, text, sub):
    ws['A1'] = text; ws['A1'].font = f(15, True, NAVY)
    ws['A2'] = sub; ws['A2'].font = f(9, italic=True)
    ws['A2'].alignment = Alignment(wrap_text=False)

def header(ws, row, cols):
    for i, h in enumerate(cols, 1):
        c = ws.cell(row=row, column=i, value=h)
        c.font = f(10, True, 'FFFFFF'); c.fill = fill(NAVY); c.border = BOX
        c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')

def cell(ws, r, c, v, bold=False, color=None, bg=None, fmt=None, wrap=True, size=10, h=None):
    x = ws.cell(row=r, column=c, value=v)
    x.font = f(size, bold, color); x.border = BOX
    x.alignment = Alignment(wrap_text=wrap, vertical='top', horizontal=h)
    if bg: x.fill = fill(bg)
    if fmt: x.number_format = fmt
    return x

def widths(ws, ws_w):
    for k, v in ws_w.items():
        ws.column_dimensions[k].width = v

def footer(ws, row, text):
    ws.cell(row=row, column=1, value=text).font = f(8, italic=True, color='595959')

wb = Workbook()

# =====================================================================================
# SOURCES (built first so refs are fixed)
SOURCES = [
 ('S1', 'InfoLink – China ESS cell spot prices (314 Ah avg RMB 0.343/Wh), 25-Nov-2026', 'https://www.infolink-group.com/energy-article/ess-spot-price-20261125'),
 ('S2', 'Voltcrave – 280/314 Ah LFP storage cells ≈ US$45–52/kWh China bulk, late 2026', 'https://voltcrave-battery.com/what-is-the-current-price-of-a-lifepo4-battery-cell/'),
 ('S3', 'BNEF ESS Cost Survey 2025 via Energy-Storage.news – turnkey US$117/kWh; 2-h 124, 4-h 110; China 73; ≥300 Ah DC side 50% cheaper; ≥4 MWh DC blocks 39% cheaper', 'https://www.energy-storage.news/battery-storage-system-prices-continue-to-fall-sharply-bnef-and-ember-reports-find/'),
 ('S4', 'Great Power – 587 Ah vs 314 Ah (40% fewer cells, 10–15% lower integration cost, 6.25 MWh/20-ft); DoD vs cycle table; 45 °C vs 25 °C fade', 'https://www.greatpower.net/en/news/705.html'),
 ('S5', 'Battery Design – large-format cells: dimensions, Wh/L, MWh per 20-ft container (314/587/684 Ah)', 'https://www.batterydesign.net/large-format-bess-cells-314ah-to-587ah-and-beyond/'),
 ('S6', 'Energy-Storage.news – Beyond 314 Ah: 587 Ah needs ~80 kW cooling vs ~60 kW for 314 Ah', 'https://www.energy-storage.news/?p=98619'),
 ('S7', 'Midapower – liquid-cooled LFP ±2 °C cell spread; 8–10k cycles vs 4–6k air-cooled (vendor data)', 'https://www.midapower.com/news/advanced-liquid-cooling-technologies-in-bess-dc-chargers/'),
 ('S8', 'SolaX – liquid vs air: cooling energy 2–3% vs 5–8%, up to 20% longer life (vendor data)', 'https://www.solaxpower.com/blogs/why-liquid-cooling-is-the-best-choice-for-high-efficiency-and-high-roi-ci-energy-storage.html'),
 ('S9', 'JST-LCS ageing study – LFP 35→45 °C cuts cycles to 90% capacity from >3,000 to <2,000', 'https://www.jst.go.jp/lcs/en/pdf/fy2019-sr-01_summary.pdf'),
 ('S10', 'KIT – longest Li-ion cycle life near 25 °C (plating below, SEI growth above)', 'https://publikationen.bibliothek.kit.edu/1000167711/152096634'),
 ('S11', 'Zhang et al. 2023 (Energy Reports) via lifepo4.com.au – cycle life vs discharge rate (small 18650 LFP cells; use as direction only)', 'https://lifepo4.com.au/lifepo4-cycle-life-lets-talk-numbers/'),
 ('S12', 'Energy-Storage.news – LFP degradation in BESS: temperature and C-rate have the biggest impact on wear cost', 'https://www.energy-storage.news/?p=100494'),
 ('S13', 'SurgePV – 1,500 V vs 1,000 V: 15–20% DC balance-of-system saving (solar data, applied by analogy)', 'https://www.surgepv.com/blog/dc-bus-voltage-optimization-solar'),
 ('S14', 'pv magazine – sodium-ion near cell-cost parity with LFP late 2026; module/system parity after 2030', 'https://www.pv-magazine.com/2026/11/06/sodium-ion-batteries-approach-cost-parity-with-lfp-with-70-gwh-covered-by-supply-agreements/'),
 ('S15', 'CRU – Na-ion ≈250 Wh/L vs >400 Wh/L for LFP', 'https://www.crugroup.com/en/communities/thought-leadership/2026/opportunities-arise-for-na-ion-bess-in-data-centres/'),
 ('S16', 'US DOE comparison (via Wikipedia LFP article) – LFP ~6% cheaper per kWh than NMC, ~67% longer life', 'https://en.wikipedia.org/wiki/Lithium_iron_phosphate_battery'),
 ('S17', 'Benchmark Minerals – China battery export VAT rebate 9%→6% (Apr-2026), removed from 1-Jan-2027', 'https://source.benchmarkminerals.com/article/how-will-chinas-vat-rebate-changes-affect-the-battery-market'),
 ('S18', 'Jiemian / Roland Berger – storage batteries may rise 2–4% from rebate removal', 'https://en.jiemian.com/article/14014040.html'),
 ('S19', 'Energetica India – Finance Ministry: stationary/grid BESS attract concessional 10% BCD', 'https://www.energetica-india.net/news/finance-ministry-clarifies-10-percent-customs-duty-on-stationary-and-grid-scale-bess'),
 ('S20', 'Business Today – Li-ion batteries 18% GST after Sep-2025 rationalisation; Li-ion BCD 5% vs Na-ion 15% (Nov-2025)', 'https://www.businesstoday.in/amp/latest/corporate/story/bring-tax-parity-among-all-battery-technologies-industry-whitepaper-503837-2025-11-26'),
 ('S21', 'Energy-Storage.news – India 20% domestic content rule for VGF BESS (Dec-2025)', 'https://www.energy-storage.news/india-introduces-20-domestic-content-rule-for-viability-gap-funding-of-battery-storage'),
 ('S22', 'Energy-Storage.news / Wood Mackenzie – 20%→100% domestic content adds ~30% capex (100 MW / 200 MWh)', 'https://www.energy-storage.news/indias-bess-supply-chain-suffers-a-policy-intent-and-operational-capacity-gap-with-battery-cell-self-sufficiency-a-decade-or-more-away/'),
 ('S23', 'IEEFA–JMK EnergyWatts Oct-2026 – MSEDCL 2-h BESS ₹2.38 lakh/MW/month; GUVNL ₹2.32 lakh (pv magazine India, Aug-2026)', 'https://ieefa.org/sites/default/files/2026-10/ESSjmk-1026_0.pdf'),
 ('S24', 'Ember – all-in BESS ≈US$125/kWh: ≈$75 core equipment from China + ≈$50 installation & connection', 'https://ember-energy.org/latest-insights/how-cheap-is-battery-storage/'),
 ('S25', 'BENY – 2026 turnkey breakdown: DC block ~45%, AC side (PCS, MV transformer, EMS) ~18%, EPC & BoP ~25%', 'https://www.beny.com/?p=155374'),
 ('S26', 'pv magazine India – cells & modules now 25–45% of BESS capex (Apr-2026)', 'https://www.pv-magazine-india.com/2026/04/30/the-battery-cost-disconnect/'),
 ('S27', 'HDFC Sky – rupee closed at 93.00/US$ on 5-Dec-2026', 'https://hdfcsky.com/news/rupee-slips-3-paise-to-93-00-as-rbis-50-bps-hike-fails-to-offset-dollars-21-month-high'),
 ('S28', 'bess repo – SPEC SHEET OF PROJECTS.xlsx (Tata Power Mumbai tender, Pace Digitek / SECI / NTPC tenders)', 'https://github.com/Crypto-ashish/bess'),
 ('S29', 'bess repo – BESS_Spec & Price _Discovery.xlsx, sheet "Kharkhoda 1 MW Info" (MSIL PE team, unofficial)', 'https://github.com/Crypto-ashish/bess'),
 ('S30', 'Energy-Storage.news – BESS overbuild vs augmentation', 'https://www.energy-storage.news/bess-overbuild-or-augmentation-which-strategy-wins/'),
 ('S31', 'Sol Systems – extended warranty / LTSA as hidden BESS OpEx', 'https://www.solsystems.com/?p=130352'),
 ('S32', 'pv magazine USA – Intertek CEA: 587 Ah cells lower BESS costs through 2027; ~20% cell density gain', 'https://pv-magazine-usa.com/2026/07/14/intertek-cea-says-587ah-cells-could-drive-down-bess-costs-through-2027/'),
]

# =====================================================================================
# SHEET 1 – SUMMARY
ws = wb.active; ws.title = 'Summary'
title(ws, 'BESS 39-Spec Impact Study – how each spec moves Cost, Performance and Durability',
      'Corporate Planning | Confidential | Prepared 08-Dec-2026 for MSIL Kharkhoda BESS (1 MW pilot → 20 MW). Market data researched 08-Dec-2026; see Sources sheet.')
r = 4
ws.cell(row=r, column=1, value='How to read this workbook').font = f(12, True, NAVY); r += 1
for t in ['1. "39-Spec Impact" – every SMC spec item: Kharkhoda 1 MW value, 2026 options, what happens to Cost / Performance / Durability when the spec changes, H/M/L influence, and the spec we recommend for the 20 MW RFQ.',
          '2. "Key Levers" – the 12 specs that move the battery most, with numbers and sources.',
          '3. "Battery Options" – six battery configurations compared on cost per delivered kWh (formula) and a weighted Cost/Performance/Durability score. Yellow cells are inputs – change them and the ranking updates.',
          '4. "Sensitivity" – how far cost per delivered kWh swings when one spec moves (temperature, DoD, RTE, cycle life, price, cycles/yr).',
          '5. "Sources" – all references. Vendor claims are marked as such; figures are indicative, not quotations.']:
    ws.cell(row=r, column=1, value=t).font = f(10); r += 1
r += 1
ws.cell(row=r, column=1, value='Key findings').font = f(12, True, NAVY); r += 1
header(ws, r, ['#', 'Finding', 'So what for MSIL']); r += 1
FIND = [
 ('Cost per kWh delivered over life, not ₹/kWh installed, decides the battery. With base inputs, calendar ageing, cell temperature and cycles/yr each move it more than a ±15% price change, and cycle life about as much (Sensitivity sheet).', 'Score bids on ₹ per delivered kWh (Battery Options sheet) with the warranty test conditions, not on capex alone.'),
 ('With base inputs, a Kharkhoda-type spec (6,000 cycles, hot cells, 1-yr warranty) costs ≈₹11.7 per delivered kWh vs ≈₹5.3 for a 314 Ah liquid-cooled 2-h system and ≈₹4.2–4.3 for 587 Ah or 4-h designs – about 2× more per kWh even though it was "cheaper" to specify.', 'Do not repeat the 1 MW spec at 20 MW. Option D (4 h) ranks first, C (587 Ah) second, B (314 Ah, 2 h) third – choose B or D by use case; C only if proven.'),
 ('Temperature is the biggest durability lever for LFP. At 45 °C cells fade ~1.7× faster than at 25 °C (5.2% vs 3.1% in 310 cycles); 35→45 °C cut cycles to 90% capacity from >3,000 to <2,000.', 'Kharkhoda design ambient is 50 °C – liquid cooling holding cells at 20–30 °C with ≤3 °C spread is a must, not an option.'),
 ('Bigger cells cut cost: 587 Ah needs ~40% fewer cells than 314 Ah, puts 6.25 MWh in a 20-ft container (vs 5.0) and makers claim 10–15% lower integration cost.', '314 Ah is the proven choice today; accept 587 Ah only with field data and a UL 9540A report on that exact product.'),
 ('C-rate and duration: 4-h systems cost ~11% less per kWh than 2-h (US$110 vs 124/kWh, BNEF 2025) and lower C-rate also slows fade.', 'Size power to the real peak need – do not buy 1C if 0.5C (2 h) or 0.25C (4 h solar shifting) does the job.'),
 ('Kharkhoda 1 MW has big contract gaps: 1-year product warranty, 1-year performance warranty, no capacity warranty, 6,000 cycles with no DoD/EOL basis.', 'For 20 MW ask for 10–12-year comprehensive warranty, year-by-year SOH table ≥70% at Y12, RTE ≥85% AC-AC and availability ≥97%, as in Tata/SECI/NTPC tenders.'),
 ('Kharkhoda 1 MW all-in cost ≈ ₹18,440/kWh (₹2.6 Cr ÷ 1,410 kWh, excl. civil); utility tenders show ₹9,300–12,600/kWh supply/EPC.', 'At 20 MW / 40 MWh scale with 5 MWh blocks, ₹12,000–14,000/kWh all-in is a reasonable target (assumption – verify by RFQ).'),
 ('Cells are now only 25–45% of capex; AC side, EPC and BoP carry the rest. China cells ≈ US$45–52/kWh (≈ ₹4,200–4,800/kWh) in late 2026.', 'Negotiate PCS, transformer, EPC and LTSA as hard as cells; ask for cell/module/AC/EPC split (spec rows 35–38 are blank today).'),
 ('China removes the 6% battery export VAT rebate from 1-Jan-2027 – import prices may rise ~2–4%.', 'Orders shipping from China in 2027 should carry this in the price; lock price validity and index cells to InfoLink.'),
 ('LFP stays the right chemistry. Sodium-ion reaches cell-cost parity in late 2026 but system parity is not expected before 2030 and density is ~250 Wh/L vs 400+ Wh/L.', 'Specify LFP prismatic storage cells; revisit Na-ion for 2028+ additions.'),
]
for i, (a, b) in enumerate(FIND, 1):
    cell(ws, r, 1, i, h='center'); cell(ws, r, 2, a); cell(ws, r, 3, b)
    ws.row_dimensions[r].height = 64; r += 1
r += 1
ws.cell(row=r, column=1, value='Recommended battery spec for the 20 MW RFQ (summary – full list in 39-Spec Impact, column L)').font = f(12, True, NAVY); r += 1
header(ws, r, ['#', 'Spec', 'Recommendation']); r += 1
REC = [('Chemistry / cell', 'LFP prismatic storage cell, Tier-1 maker, 314 Ah (587 Ah only with field record + UL 9540A); ≥8,000 cycles to 70% at 0.5C, 25 °C, ≥90% DoD'),
       ('System', '5 MWh-class 20-ft liquid-cooled DC blocks, 1,500 V class, 1P racks, AC-coupled blocks each with own PCS (easy augmentation)'),
       ('Power / duration', '0.5C (2 h) for peak shaving; 0.25C (4 h) if the main job is solar shifting'),
       ('Thermal', 'Design 50 °C ambient, no derating; cells held 20–30 °C, cell ΔT ≤3 °C; aux energy declared'),
       ('Efficiency', 'RTE ≥85% AC-AC incl. auxiliaries at the point of connection, measured monthly, with LD'),
       ('Warranty', '10–12-yr comprehensive warranty + LTSA; SOH table ≥70% at Y12 tied to duty cycle; augmentation price fixed; availability ≥97%'),
       ('Safety / standards', 'UL 9540 + UL 9540A (exact product), IEC 62619 / IS 16046 cells, IEC 62933-5-2, NFPA 855 spacing, CEA safety regulations'),
       ('Commercial', 'Price split by cell / module-rack / PCS-aux / EPC / O&M (rows 34–39); cell price indexed; ₹ per delivered kWh used for evaluation')]
for i, (a, b) in enumerate(REC, 1):
    cell(ws, r, 1, i, h='center'); cell(ws, r, 2, a, bold=True, bg=LBLUE); cell(ws, r, 3, b)
    ws.row_dimensions[r].height = 30; r += 1
footer(ws, r + 1, 'Source: Sources sheet (S1–S32). Figures are indicative market data and assumptions, not supplier quotations.')
widths(ws, {'A': 5, 'B': 70, 'C': 75})

# =====================================================================================
# SHEET 2 – 39-SPEC IMPACT
ws = wb.create_sheet('39-Spec Impact')
title(ws, '39-Spec Impact – what changes in Cost, Performance and Durability when each spec changes',
      'Influence H/M/L = how strongly the spec drives cost, performance or durability. Column E = MSIL Kharkhoda 1 MW as recorded (S29). Column L = recommendation for 20 MW RFQ.')
COLS = ['No', 'Spec\n[as per SMC Sheet]', 'Item to Check', 'Unit', 'Kharkhoda 1 MW\n(as built)',
        'Options / typical range (2026)', 'Cost effect when spec changes', 'Performance effect', 'Durability effect',
        'Influence\nCost', 'Influence\nPerf.', 'Influence\nDurab.', 'Recommended for 20 MW RFQ', 'Source']
header(ws, 4, COLS)
# columns: J,K,L influence -> recommended in M, source N
D = [
 (1,'General','Customer / Equipment Owner','','Maruti Suzuki India Ltd','Own capex (EPC) vs BOO / storage-as-a-service (₹/MW/month)','Capex owner pays up-front; BOO turns cost into a monthly charge (2-h grid tenders 2026: ₹2.32–2.40 lakh/MW/month)','No change','BOO/service moves degradation and augmentation risk to the developer','M','L','M','Get both an EPC price and a service (₹/MW/month) offer and compare on NPV','S23'),
 (2,'General','User Industry','','Automotive OEM','Auto plant: 24×7 load, peak tariffs, critical loads (paint shop)','HT connection, fire NOC and safety systems add cost vs grid sites','Duty cycle (cycles/day, power) follows the plant load profile','1 cycle/day ≈ 330–365 cycles/yr; 2 cycles/day halves life in years','L','M','M','Write the duty cycle (cycles/day, DoD, kW) into the RFQ – every warranty depends on it','S28'),
 (3,'General','Purpose of the BESS','','Pilot to understand BESS','Solar shifting (2–4 h, 1 cycle/day) / peak shaving (short, high kW) / backup (rare cycles)','Purpose sets the kW:kWh ratio – high power raises ₹/kWh (bigger PCS)','Defines response time, black start, islanding needs','Backup held at high SOC ages faster (calendar ageing); arbitrage at 2 cycles/day uses life faster','H','H','H','Fix the main use case first (peak shaving + solar shifting); backup as secondary with SOC held ≤90%','S28, S12'),
 (4,'Product / Manufacturer','Battery Manufacturer','','Gotion High-tech (China)','Tier-1 (CATL, BYD, EVE, Hithium, Gotion, REPT) vs Tier-2 vs Indian cells (limited)','Tier-2 cells ≈ RMB 0.35/Wh vs ≈0.40 top-tier (Mar-2026): ~10–15% cheaper cells','Nameplate similar; Tier-1 holds spec across batches','Tier-1 has long field record and bankable long warranty','M','M','H','Tier-1 maker on Tata Power approved list, ≥2 GWh storage cells in operation','S28, S1'),
 (5,'Product / Manufacturer','Equipment Manufacturer (PCS, EMS, etc.)','','PCS & EMS – Delta (India); transformer – Schneider','Indian PCS/EMS (Delta, Lineage, etc.) vs imported','PCS + EMS ≈10% of core equipment cost (4-h); Indian PCS/EMS priced close to China','PCS efficiency 98–98.5% sets AC losses; EMS sets dispatch & response','EMS SOC window and balancing extend battery life','M','H','M','PCS ≥98.5%, full power at 50 °C; EMS made in India, IEC 61850 / Modbus TCP','S24, S28'),
 (6,'Product / Manufacturer','EPC Contractor','','Delta Electronics India','Turnkey EPC with single-point guarantee vs split packages','EPC & balance of plant ≈25% of capex','Single-point RTE / availability guarantee only with turnkey','Quality of install (cabling, earthing, HVAC) drives early failures','M','M','M','Turnkey EPC + O&M with single-point guarantee','S25'),
 (7,'Product / Manufacturer','SIer (System Integrator)','','Delta Electronics India','Integrator "wrap" warranty vs cell-maker + integrator split','Wrapped warranty priced into bid (a few %)','Integrator owns BMS–PCS–EMS tuning','Avoids cell-maker vs integrator finger-pointing on degradation claims','L','M','H','One party owns cell-to-grid warranty (wrapped LTSA)','S31'),
 (8,'Rack / Product Specifications','Rated Energy Capacity','kWh','1,410 kWh BOL (1.0 MWh EOL) – 2 h','Oversize at start (BOL) vs add capacity later (augmentation); DC blocks 3.4 / 5.0 / 6.25 MWh','DC blocks ≥4 MWh were 39% cheaper than 2–4 MWh (BNEF 2025); overbuild raises day-1 capex','More usable kWh','Oversizing lowers DoD and C-rate per cell → longer life','H','H','M','Size BOL = EOL need ÷ warranted EOL SOH; get augmentation price in contract; use 5 MWh-class blocks','S3, S30'),
 (9,'Rack / Product Specifications','Nominal DC Voltage (Battery Vdc)','Vdc','1,267.2 Vdc','1,000 V class vs 1,500 V class (e.g. 1,331 V nominal, 416S)','1,500 V cuts DC balance-of-system 15–20% (fewer strings, cables, combiners – solar data by analogy)','Lower current → lower I²R loss','Neutral; needs higher insulation and arc-fault safety','M','L','L','1,500 V class DC system','S13'),
 (10,'Rack / Product Specifications','DC Voltage Range (Vdc)','Vdc','Recorded = nominal (1,267 V); LFP 2.8–3.6 V/cell ≈ 1,109–1,426 V','LFP ≈2.5–3.65 V/cell; 416S ≈ 1,040–1,498 V','PCS with wide DC window costs a little more','If PCS cannot give rated power at low voltage, output drops near end of discharge','Narrower SOC window (e.g. 5–95%) adds life','L','M','M','PCS full rated power across the whole DC range; record min/max','S28'),
 (11,'Rack / Product Specifications','Battery Configuration','','2P396S (~760 kWh) × 2','1P416S racks with large cells vs 2P paralleled cells','Large-cell 1P racks = fewer cells, welds, BMS nodes → lower cost','Paralleled strings add redundancy','Parallel cells/racks can share current unevenly → uneven ageing','M','L','M','1P large-cell racks; contactor + fuse per rack; BMU per module','S4, S28'),
 (12,'Rack / Product Specifications','Weight','kg','8,000 kg/unit ×2 (≈10.5 kg/kWh)','≈8.8 kg/kWh for 5 MWh 20-ft (≈44 t)','Heavier per kWh → more foundation, crane, transport cost','None','None','L','L','L','≤9 kg/kWh; confirm foundation design load','S28'),
 (13,'Rack / Product Specifications','Dimensions (D x W x H)','mm','1400 × 2500 × 2400 (team estimate)','20-ft: 5.0 MWh (314 Ah) / 6.25 MWh (587 Ah) / 6.9 MWh (684 Ah)','More MWh per container → less land, civil, cabling','Denser packing needs stronger cooling','Tight spacing creates hot spots','M','L','M','20-ft ISO blocks; spacing per UL 9540A results / NFPA 855','S5'),
 (14,'System Configuration','Rated Output / Voltage','W, V','Not recorded (~0.5 MW, 0.5C)','0.25C (4 h) / 0.5C (2 h) / 1C (1 h)','Higher C-rate costs more per kWh (bigger PCS): 2-h US$124 vs 4-h US$110/kWh','Higher C = more peak shaving power','Higher C = more heat and faster fade (small-cell lab: ~6,000 cycles at 0.5C vs ~2,500 at 1C – direction only)','H','H','H','0.5C (2 h) for peak shaving; 0.25C if mainly 4-h solar shifting','S3, S11, S12'),
 (15,'System Configuration','System Efficiency','%','86% (basis not stated)','AC-AC incl. aux 83–87%; cell RTE >94%; PCS >98.5% (tenders)','Each +1 pt RTE ≈ +1% delivered energy / less charging cost','Direct','Lower losses = less heat','M','H','L','≥85% AC-AC incl. auxiliaries at point of connection, monthly, with LD','S28'),
 (16,'System Configuration','System Configuration','','Not recorded','AC-coupled vs DC-coupled with solar','DC-coupled saves one inverter stage with new solar; AC-coupled cheaper to retrofit','DC-coupled avoids one conversion','AC blocks with own PCS can be augmented block by block','M','M','M','AC-coupled blocks, each with its own PCS','S28'),
 (17,'System Configuration','Operating Environment / Ambient Temperature','°C','50 °C ambient with cooling (type not recorded)','Air HVAC vs liquid cooling','Liquid now standard in 5 MWh blocks; cooling energy 2–3% vs 5–8% for air (vendor data)','No derating at 45–50 °C','Biggest life lever: 45 °C vs 25 °C fade 5.2% vs 3.1% in 310 cycles; liquid keeps cells within ±2–3 °C','H','H','H','Liquid cooling, design 50 °C, cells 20–30 °C, cell ΔT ≤3 °C, aux energy declared','S4, S7, S8, S9'),
 (18,'System Configuration','Certifications / Standards','','UL 9540','UL 9540 + UL 9540A, IEC 62933-5-2, IS 17092, NFPA 855, CEA regs','Fully certified product costs more and narrows suppliers, but needed for insurance / fire NOC','None','UL 9540A proves fire does not spread unit to unit','M','L','H','UL 9540 + UL 9540A report for exact product; IEC 62933-5-1/-2; CEA safety','S28'),
 (19,'Life Performance','Cycle Life','cycles','6,000 (EOL %, DoD not stated)','6,000 / 8,000 / 10,000–12,000 to 70% SOH','Long-life cells cost a little more but cut ₹ per delivered kWh sharply','None','Direct','M','L','H','≥8,000 cycles to 70% at 0.5C, 25 °C, ≥90% DoD – conditions written in warranty','S28, S4'),
 (20,'Life Performance','System Life','years','10','10 / 12 / 15 / 20–25 (with augmentation)','Longer life → more LTSA and augmentation cost, lower annual cost','None','Direct','M','L','H','15-yr design life; battery 12 yr + augmentation','S28'),
 (21,'Warranty Terms','Product Warranty Period','years','1','DLP 1 yr + 5 yr latent defect; 10–12 yr comprehensive (Tata 12 yr)','LTSA / extended warranty is real OpEx (SECI: 10-yr service NPV ≥7% of supply value)','None','Transfers defect risk to supplier','M','L','H','10–12-yr comprehensive warranty + LTSA','S28, S31'),
 (22,'Warranty Terms','Performance Warranty','','1 year','RTE + availability guarantee (95–98%)','LD clauses priced into bid','Guaranteed RTE and availability','Forces supplier to maintain system','L','H','M','RTE ≥85% and availability ≥97% for full term, with LD','S28'),
 (23,'Warranty Terms','Capacity Warranty','','Not provided','SOH table: 94% Y1→70% Y12 (Tata); 97.5%→70% (TGGENCO); ≥92% for 15 yr with augmentation (NTPC Khavda)','Tighter guarantee → higher price (supplier builds in augmentation)','Guaranteed usable energy','Direct','M','M','H','Year-by-year SOH table ≥70% at Y12 tied to throughput; augmentation at supplier cost if breached','S28'),
 (24,'Cell Specifications','Cathode Material','','LFP','LFP / NMC / sodium-ion','LFP ~6% cheaper/kWh than NMC; Na-ion cell parity late 2026 but system parity after 2030','NMC denser (not needed); Na-ion ≈250 Wh/L vs >400 Wh/L LFP','LFP ~67% longer life than NMC and thermally stable','H','M','H','LFP; revisit Na-ion for 2028+','S14, S15, S16'),
 (25,'Cell Specifications','Cell Type','','LFP (format not recorded)','Prismatic (dominant) / pouch / cylindrical','Prismatic storage cells have the lowest ₹/kWh at scale','—','Aluminium-case prismatic proven in storage','L','L','M','Prismatic aluminium-case storage-grade cell','S5'),
 (26,'Cell Specifications','Weight','kg','—','Get from datasheet; >178 Wh/kg published (Waaree 314 Ah)','None','Wh/kg matters little for stationary','None','L','L','L','Record from datasheet; not a selection driver','S29'),
 (27,'Cell Specifications','Dimensions','mm','NA','314 Ah 174.4×71.7×207.2; 587 Ah 286×73.5×216.3','Standard footprint = multi-source cells, cheaper spares','—','Spares and augmentation cells available for 12–15 yr','L','L','M','Industry-standard footprint','S5'),
 (28,'Cell Specifications','Nominal Capacity','Ah','300 Ah','280 / 314 / 500–587 / 684 Ah','587 Ah: ~40% fewer cells, 10–15% lower integration cost (maker claim); ≥300 Ah DC side 50% cheaper (BNEF 2025)','Higher Wh/L, 6.25 MWh per 20-ft','>10,000 cycles claimed, but short field record; needs ~80 kW vs 60 kW cooling','H','M','M','314 Ah now; 587 Ah only with field data + UL 9540A','S3, S4, S6, S32'),
 (29,'Cell Specifications','Nominal Voltage','V','3.2 V','LFP 3.2 V (fixed by chemistry); Na-ion ~3.0 V','None','—','—','L','L','L','3.2 V; record min/max charge voltage','S5'),
 (30,'Cell Specifications','Energy','Wh','960 Wh','314 Ah → 1,005 Wh; 587 Ah → ≈1,878 Wh','Follows row 28','Follows row 28','Follows row 28','M','L','L','Check Ah × V = Wh on datasheet','S5'),
 (31,'Cell Specifications','Volumetric Energy Density','Wh/L','—','314 Ah ≈395; 587 Ah ≈434; 684 Ah ≈440; Na-ion ≈250 Wh/L','Higher density → fewer containers, less land','More kWh per footprint','Denser packs need better cooling','M','M','L','≥390 Wh/L cell','S5, S15'),
 (32,'Cell Specifications','Certifications / Standards','','Ref: IEC 62619, UL 1973, UN 38.3, BIS','+ IS 16046 / BIS registration, IEC 62620, IEC 63056','Small','—','Safety and transport compliance','L','L','M','IEC 62619 + IEC 63056, UN 38.3, BIS registration','S28'),
 (33,'Price','Total Installation Cost','INR/kWh',None,'Large C&I India ₹15,000–20,000; utility EPC ≈₹12,400–15,000 (tenders)','Falls with scale, longer duration, bigger cells','—','—','H','L','L','Target ₹12,000–14,000/kWh all-in for 20 MW / 40 MWh (assumption)','S28, S29'),
 (34,'BESS System Price','System Price Including PCS, EMS, Cooling, etc.','INR/kWh',None,'Utility supply ≈₹9,300–11,500 incl. GST; turnkey global US$117 (China US$73)','—','—','—','H','L','L','Ask split by DC block / PCS-aux / EMS','S3, S28'),
 (35,'Cell Price','Cell Price','INR/kWh',None,'China 314 Ah ≈US$45–52/kWh ≈ ₹4,200–4,800/kWh (ex-duty, ex-GST)','Cells only 25–45% of capex; China export VAT rebate ends 1-Jan-2027 (+2–4%)','—','—','H','L','L','Ask cell price separately; index to InfoLink','S1, S2, S17, S18, S26'),
 (36,'Module / Rack Price','Module / Rack Price','INR/kWh','Not split','DC block ≈38–45% of capex','—','—','—','M','L','L','Ask module/rack price separately','S25'),
 (37,'Auxiliary Equipment','Auxiliary Equipment Cost','INR/kWh',None,'AC side (PCS, MV transformer, switchgear, EMS) ≈18% of capex','—','—','—','M','L','L','Ask PCS / transformer / HVAC / fire split','S25'),
 (38,'Installation / Construction Cost','Installation / Construction Cost','INR/kWh','Civil excluded','EPC & BoP ≈25%; Ember ≈US$50/kWh install & connection; Pace EPC ≈₹1,149/kWh','—','—','—','M','L','L','Include civil in scope for like-for-like bids','S24, S25, S28'),
 (39,'Operating / Maintenance Cost','Annual Maintenance Cost','INR/year','—','SECI: 10-yr service NPV ≥7% of supply value; ~1–2% of capex/yr (assumption)','Fixed-price LTSA vs pay-as-you-go','Availability','Preventive maintenance and augmentation protect SOH','M','M','M','Fixed-price LTSA incl. augmentation and spares','S28, S31'),
]
r = 5
inf_fill = {'H': H_FILL, 'M': M_FILL, 'L': L_FILL}
for row in D:
    for c, v in enumerate(row, 1):
        x = cell(ws, r, c, v)
        if c <= 4: x.fill = fill(LBLUE)
        if c in (10, 11, 12):
            x.fill = fill(inf_fill[v]); x.alignment = Alignment(horizontal='center', vertical='top'); x.font = f(10, True)
        if c == 13: x.font = f(10, True, NAVY)
    ws.row_dimensions[r].height = 62
    r += 1
# formula-linked Kharkhoda price rows (33,34,35,37) – from Kharkhoda 1 MW sheet values (₹ Cr / kWh)
# row index for spec n = 4 + n
ws['E37'] = '="₹"&TEXT(26000000/1410,"#,##0")&"/kWh (₹2.6 Cr ÷ 1,410 kWh, excl. civil)"'
ws['E38'] = '="₹"&TEXT(19000000/1410,"#,##0")&"/kWh (BESS ₹1.9 Cr)"'
ws['E39'] = '="₹"&TEXT(16800000/1410,"#,##0")&"/kWh (battery ₹1.68 Cr, cells+modules)"'
ws['E41'] = '="₹"&TEXT(6000000/1410,"#,##0")&"/kWh (aux ≈₹60 lakh)"'
for a in ('E37', 'E38', 'E39', 'E41'):
    ws[a].comment = Comment('From "Kharkhoda 1 MW Info" sheet (MSIL PE team, unofficial): total ₹26 M, BESS ₹19 M, battery ₹16.8 M, aux ≈₹6 M, ÷ 1,410 kWh BOL.', 'CP')
r += 1
ws.cell(row=r, column=1, value='Legend').font = f(10, True, NAVY); r += 1
for k, t in [('H', 'High influence – changing this spec moves the result a lot'), ('M', 'Medium influence'), ('L', 'Low / no influence')]:
    cell(ws, r, 1, k, bold=True, bg=inf_fill[k], h='center'); ws.cell(row=r, column=2, value=t).font = f(9); r += 1
footer(ws, r + 1, 'Source: see column N and Sources sheet. Kharkhoda values: MSIL PE team (unofficial). Vendor claims (S4, S7, S8) are maker data, not independent tests.')
widths(ws, {'A': 5, 'B': 16, 'C': 22, 'D': 8, 'E': 22, 'F': 30, 'G': 32, 'H': 26, 'I': 32, 'J': 8, 'K': 8, 'L': 8, 'M': 34, 'N': 12})
ws.freeze_panes = 'E5'

# =====================================================================================
# SHEET 3 – KEY LEVERS
ws = wb.create_sheet('Key Levers')
title(ws, 'Key Levers – the 12 spec changes that move the battery most', 'Direction: ▲ better, ▼ worse, ● neutral – for the option in column C compared with column B.')
header(ws, 4, ['#', 'Spec lever (SMC row)', 'Change tested', 'Cost', 'Performance', 'Durability', 'Evidence (numbers)', 'Source'])
LEV = [
 ('Ambient / cooling (17)', 'Air HVAC → liquid cooling', '▼ small adder, ▲ lower aux energy', '▲ no derating at 45–50 °C', '▲▲ cells ±2–3 °C, slower fade', 'Cooling energy 2–3% vs 5–8% of capacity; 8–10k vs 4–6k cycles (vendor data)', 'S7, S8'),
 ('Cell temperature (17)', '25 °C → 45 °C cell temperature', '▼ earlier augmentation', '● ', '▼▼ ~1.7× faster fade', '5.2% vs 3.1% fade in 310 cycles; 35→45 °C: >3,000 → <2,000 cycles to 90%', 'S4, S9, S10'),
 ('Cell size (28)', '314 Ah → 587 Ah', '▲ 10–15% lower integration cost (maker claim)', '▲ 6.25 vs 5.0 MWh per 20-ft; 434 vs 395 Wh/L', '● claimed >10,000 cycles; ▼ short field record, more cooling (80 vs 60 kW)', '~40% fewer cells; CATL: system parts 30,000 → 18,000', 'S4, S5, S6'),
 ('Cell size (28)', '<300 Ah → ≥300 Ah', '▲ DC side 50% cheaper (BNEF 2025)', '▲ fewer connections', '▲ fewer failure points', 'BNEF survey 2025', 'S3'),
 ('Block size (8)', '2–4 MWh → ≥4 MWh DC block', '▲ 39% cheaper', '● ', '● ', 'BNEF survey 2025', 'S3'),
 ('Power / C-rate (14)', '2 h (0.5C) → 4 h (0.25C)', '▲ US$110 vs 124/kWh (-11%) per kWh; ▼ more per kW', '▼ less peak kW per kWh', '▲ lower C-rate = less heat and fade', 'BNEF 2025; lab: 0.25C ~12,000, 0.5C ~6,000, 1C ~2,500 cycles (small cells)', 'S3, S11'),
 ('Depth of discharge (19)', '100% → 80% → 50% DoD', '▼ more kWh bought per usable kWh', '▼ less energy per cycle', '▲ 2.5–4k → 4–6k → 8–10k cycles (generic LFP)', 'Great Power table; modern storage cells are rated 8–12k at 90–100% DoD – use relative effect', 'S4'),
 ('DC voltage (9)', '1,000 V → 1,500 V', '▲ 15–20% lower DC BoS', '▲ lower I²R loss', '● ', 'Solar BoS data applied by analogy', 'S13'),
 ('Chemistry (24)', 'LFP → NMC', '▼ ~6% dearer per kWh', '▲ denser (not needed)', '▼ LFP lasts ~67% longer; lower thermal stability', 'US DOE comparison', 'S16'),
 ('Chemistry (24)', 'LFP → sodium-ion', '● cell parity late 2026; ▼ system parity after 2030', '▼ ~250 vs >400 Wh/L; ▲ cold tolerance', '▲ 10,000+ cycles claimed; ▼ little field data', 'pv magazine, CRU', 'S14, S15'),
 ('Origin / content (4)', '20% → 100% domestic content', '▼ ~+30% capex', '● ', '● ', 'Wood Mackenzie (100 MW / 200 MWh)', 'S22'),
 ('Timing / import (35)', 'China ship in 2026 → 2027', '▼ +2–4% (6% export VAT rebate removed 1-Jan-2027)', '● ', '● ', 'Benchmark Minerals; Roland Berger estimate', 'S17, S18'),
]
r = 5
for i, row in enumerate(LEV, 1):
    cell(ws, r, 1, i, h='center')
    for c, v in enumerate(row, 2):
        x = cell(ws, r, c, v)
        if c == 2: x.fill = fill(LBLUE); x.font = f(10, True)
        if c in (4, 5, 6):
            if '▲' in v and '▼' not in v: x.fill = fill(L_FILL)
            elif '▼' in v and '▲' not in v: x.fill = fill(H_FILL)
            elif '▲' in v and '▼' in v: x.fill = fill(M_FILL)
    ws.row_dimensions[r].height = 48; r += 1
cell(ws, r + 1, 1, '', bg=L_FILL); ws.cell(row=r + 1, column=2, value='Better').font = f(9)
cell(ws, r + 2, 1, '', bg=H_FILL); ws.cell(row=r + 2, column=2, value='Worse').font = f(9)
cell(ws, r + 3, 1, '', bg=M_FILL); ws.cell(row=r + 3, column=2, value='Trade-off').font = f(9)
footer(ws, r + 5, 'Source: Sources sheet. Lab cycle numbers (S11) come from small cells at high stress – use only for direction and relative size.')
widths(ws, {'A': 5, 'B': 22, 'C': 26, 'D': 30, 'E': 28, 'F': 32, 'G': 40, 'H': 12})

# =====================================================================================
# SHEET 4 – BATTERY OPTIONS (formula model)
ws = wb.create_sheet('Battery Options')
title(ws, 'Battery Options – cost per delivered kWh and weighted Cost / Performance / Durability score',
      'Yellow cells = inputs (blue text). Black = formulas. Change any input or weight and the score and rank update. All ₹/kWh are all-in installed, same scope.')
OPT = ['A: Kharkhoda-type\n300 Ah, cooling n/r,\n1-yr warranty', 'B: 314 Ah LFP\nliquid, 0.5C (2 h)\n12-yr warranty',
       'C: 587 Ah LFP\nliquid, 6.25 MWh\n12-yr warranty', 'D: 314 Ah LFP\nliquid, 0.25C (4 h)\n12-yr warranty',
       'E: Sodium-ion\n(NFPP), liquid\n5-yr warranty', 'F: NMC\nliquid, 0.5C\n10-yr warranty']
ws['A4'] = 'Common inputs'; ws['A4'].font = f(11, True, NAVY)
COMMON = [('Equivalent full cycles per year', 330, '#,##0', 'Assumption: ~1 cycle/day, 35 days maintenance / low-spread days'),
          ('USD → INR', 93, '0.0', 'S27: ₹93.00/US$ on 5-Dec-2026'),
          ('Weight – Cost', 0.40, '0%', 'Weights must total 100%'),
          ('Weight – Performance', 0.25, '0%', ''),
          ('Weight – Durability', 0.25, '0%', ''),
          ('Weight – Maturity / supply risk', 0.10, '0%', ''),
          ('Project life cap', 20, '0', 'Years; battery is retired at EOL SOH or at this cap, whichever comes first')]
r = 5
for lab, v, fmt, note in COMMON:
    cell(ws, r, 1, lab, bold=True, bg=LBLUE)
    x = cell(ws, r, 2, v, color='0000FF', bg=YEL, fmt=fmt)
    ws.cell(row=r, column=3, value=note).font = f(8, italic=True)
    r += 1
cell(ws, r, 1, 'Weights total (check = 100%)', bold=True, bg=LBLUE); cell(ws, r, 2, '=SUM(B7:B10)', fmt='0%')
# Row refs: B5 cycles/yr, B6 fx, B7..B10 weights, B11 life cap
r = 13
header(ws, r, ['Input / result', 'Unit'] + OPT + ['Basis / source'])
ws.row_dimensions[r].height = 48
INP = [  # label, unit, values A..F, fmt, note
 ('All-in installed cost', '₹/kWh', [18440, 13000, 11800, 11600, 15000, 13800], '#,##0', 'A = Kharkhoda actual (₹2.6 Cr ÷ 1,410 kWh, S29). B assumption from tender range (S28). C ≈ B −10% (S4 maker claim, discounted). D ≈ B −11% per kWh (BNEF 4-h vs 2-h, S3). E: system parity not before 2030 (S14) → +15%. F: ~6% over LFP (S16).'),
 ('Warranted cycles to end-of-life', 'cycles', [6000, 8000, 10000, 10000, 10000, 4000], '#,##0', 'A = Kharkhoda record (basis not stated). B/C/D/E maker ratings at 0.5C/0.25C, 25 °C (S4, S14). F typical NMC.'),
 ('End-of-life SOH', '%', [0.80, 0.70, 0.70, 0.70, 0.70, 0.70], '0%', 'A: assumed 80% (not stated). Others 70% per tender practice (S28).'),
 ('Usable DoD', '%', [0.90, 0.90, 0.90, 0.90, 0.90, 0.90], '0%', 'Same SOC window for all options (like-for-like)'),
 ('Round-trip efficiency AC-AC incl. aux', '%', [0.86, 0.87, 0.88, 0.88, 0.85, 0.88], '0.0%', 'A = Kharkhoda record. Liquid cooling lowers aux (S8); larger cell, lower C-rate slightly better. Na-ion lower RTE.'),
 ('Temperature life factor (1 = cells held at 25 °C)', 'x', [0.80, 1.00, 1.00, 1.00, 1.00, 0.85], '0.00', 'A: 50 °C site, cooling type not recorded → 20% life penalty (S4, S9). F: NMC more heat-sensitive.'),
 ('Calendar fade at 25 °C (storage ageing)', '%/yr', [0.010, 0.010, 0.010, 0.010, 0.010, 0.015], '0.0%', 'Assumption: ~1%/yr for LFP / Na-ion storage cells, 1.5% NMC – ask supplier for calendar-ageing curve. Kharkhoda states 10-yr system life.'),
 ('Annual O&M + LTSA', '% of capex/yr', [0.015, 0.015, 0.015, 0.015, 0.015, 0.015], '0.0%', 'Assumption 1.5%/yr (S28 SECI: 10-yr service NPV ≥7% of supply value)'),
 ('Product / capacity warranty', 'years', [1, 12, 12, 12, 5, 10], '0', 'A = Kharkhoda record. B–D per Tata / NTPC tender practice (S28).'),
 ('Cell volumetric density', 'Wh/L', [385, 395, 434, 395, 250, 550], '#,##0', 'S5, S15. A assumed ≈300 Ah prismatic. F typical NMC.'),
 ('Maturity / supply-risk score (10 = proven, many suppliers)', '1–10', [6, 9, 7, 9, 4, 6], '0', 'Judgement: field record, number of Tier-1 suppliers, India service presence'),
]
r = 14
rows = {}
for lab, unit, vals, fmt, note in INP:
    cell(ws, r, 1, lab, bold=True, bg=LBLUE); cell(ws, r, 2, unit)
    for j, v in enumerate(vals):
        cell(ws, r, 3 + j, v, color='0000FF', bg=YEL, fmt=fmt, h='center')
    cell(ws, r, 9, note, size=8)
    rows[lab] = r; ws.row_dimensions[r].height = 36; r += 1
R = lambda k: rows[k]
cap, cyc, eol, dod, rte, tf, cal, om, war, whl, mat = (R(INP[i][0]) for i in range(11))
r += 1
cell(ws, r, 1, 'Results (formulas)', bold=True, color='FFFFFF', bg=NAVY); r += 1
RES = [
 ('Annual capacity fade', '%/yr', '({c}{cal}+$B$5*(1-{c}{eol})/{c}{cyc})/{c}{tf}', '0.00%', '(Calendar fade + cycles/yr × fade per cycle) ÷ temperature factor; fade per cycle = (1 − EOL SOH) ÷ warranted cycles'),
 ('Years to end-of-life', 'years', 'MIN($B$11,(1-{c}{eol})/{c}EC)', '0.0', 'Years until EOL SOH, capped at project life (B11)'),
 ('Full cycles delivered over life', 'cycles', '{c}YR*$B$5', '#,##0', 'Years × cycles per year'),
 ('Delivered kWh per installed kWh over life', 'kWh/kWh', '{c}NC*{c}{dod}*{c}{rte}*(1+{c}{eol})/2', '#,##0', 'Cycles × DoD × RTE × average capacity (linear fade to EOL SOH)'),
 ('Lifetime O&M', '₹/kWh', '{c}{cap}*{c}{om}*{c}YR', '#,##0', 'Capex × O&M % × years'),
 ('Cost per delivered kWh', '₹/kWh', '({c}{cap}+{c}OM)/{c}DL', '0.00', 'Main comparison metric (excludes charging energy)'),
 ('Cost per delivered kWh', 'US$/MWh', '{c}CPK/$B$6*1000', '#,##0', 'For global comparison'),
 ('Cost score (0–10)', 'score', '10*MIN($C$CPK:$H$CPK)/{c}CPK', '0.0', 'Cheapest per delivered kWh = 10'),
 ('Performance score (0–10)', 'score', '10*(0.6*{c}{rte}/MAX($C${rte}:$H${rte})+0.4*{c}{whl}/MAX($C${whl}:$H${whl}))', '0.0', '60% RTE + 40% energy density'),
 ('Durability score (0–10)', 'score', '10*(0.6*{c}YR/MAX($C$YR:$H$YR)+0.4*{c}{war}/MAX($C${war}:$H${war}))', '0.0', '60% years to EOL + 40% warranty length'),
 ('Maturity score (0–10)', 'score', '{c}{mat}', '0.0', 'From input row'),
 ('Weighted total score (0–10)', 'score', '$B$7*{c}CS+$B$8*{c}PS+$B$9*{c}DS+$B$10*{c}MS', '0.00', 'Weights in B7:B10'),
 ('Rank', '#', 'RANK({c}TOT,$C$TOT:$H$TOT,0)', '0', '1 = best overall'),
]
keys = ['EC', 'YR', 'NC', 'DL', 'OM', 'CPK', 'USD', 'CS', 'PS', 'DS', 'MS', 'TOT', 'RK']
pos = {}
for k in keys:
    pos[k] = r; r += 1
r = pos['EC']
for (lab, unit, fm, fmt, note), k in zip(RES, keys):
    cell(ws, r, 1, lab, bold=True, bg=LBLUE); cell(ws, r, 2, unit)
    for j in range(6):
        c = chr(ord('C') + j)
        expr = fm
        for kk in keys:
            expr = expr.replace('{c}' + kk, c + str(pos[kk])).replace('$' + kk, '$' + str(pos[kk]))
        expr = expr.format(c=c, cyc=cyc, tf=tf, cal=cal, dod=dod, rte=rte, eol=eol, cap=cap, om=om, war=war, whl=whl, mat=mat)
        x = cell(ws, r, 3 + j, '=' + expr, fmt=fmt, h='center', bold=k in ('CPK', 'TOT', 'RK'))
        if k in ('CPK', 'TOT', 'RK'): x.fill = fill('E7E6E6')
    cell(ws, r, 9, note, size=8); r += 1
r += 1
cell(ws, r, 1, 'Best option (highest weighted score)', bold=True, bg=LBLUE)
ws.merge_cells(start_row=r, start_column=3, end_row=r, end_column=8)
cell(ws, r, 3, f'=SUBSTITUTE(INDEX($C$13:$H$13,MATCH(1,$C${pos["RK"]}:$H${pos["RK"]},0)),CHAR(10)," ")', bold=True, color=NAVY)
best_row = r
r += 2
# charts (vertical columns)
labels = Reference(ws, min_col=3, max_col=8, min_row=13)
for (k, ttl, ytitle, anchor) in [('CPK', 'Cost per delivered kWh (₹/kWh) – lower is better', '₹/kWh', f'A{r}'),
                                 ('TOT', 'Weighted score (0–10) – higher is better', 'Score', f'F{r}')]:
    ch = BarChart(); ch.type = 'col'; ch.style = 10
    ch.title = ttl; ch.y_axis.title = ytitle
    ch.add_data(Reference(ws, min_col=3, max_col=8, min_row=pos[k]), from_rows=True, titles_from_data=False)
    ch.set_categories(labels)
    ch.legend = None; ch.height = 8; ch.width = 16
    ch.series[0].graphicalProperties.solidFill = '2E75B6'
    ch.roundedCorners = False; ch.title.overlay = False; ch.y_axis.title.overlay = False
    ch.x_axis.delete = False; ch.y_axis.delete = False
    ws.add_chart(ch, anchor)
footer(ws, r + 18, 'Source: S3, S4, S5, S8, S9, S14–S16, S27–S29. Option costs B–F are assumptions derived from those sources, not quotations – replace with RFQ prices.')
widths(ws, {'A': 40, 'B': 12, 'C': 17, 'D': 17, 'E': 17, 'F': 17, 'G': 17, 'H': 17, 'I': 60})
ws.freeze_panes = 'C14'

# =====================================================================================
# SHEET 5 – SENSITIVITY (on Option B)
ws5 = wb.create_sheet('Sensitivity')
title(ws5, 'Sensitivity – how much cost per delivered kWh moves when one spec changes (base = Option B, 314 Ah liquid-cooled)',
      'Base inputs linked from Battery Options column D (green). Low / high cases are inputs (yellow). Same formula as Battery Options: (capex × (1 + O&M% × years)) ÷ (years × cycles/yr × DoD × RTE × (1+EOL)/2).')
BO = "'Battery Options'!"
base = {'cap': f'{BO}$D${cap}', 'cyc': f'{BO}$D${cyc}', 'eol': f'{BO}$D${eol}', 'dod': f'{BO}$D${dod}', 'rte': f'{BO}$D${rte}',
        'tf': f'{BO}$D${tf}', 'cal': f'{BO}$D${cal}', 'om': f'{BO}$D${om}', 'cpy': f'{BO}$B$5', 'life': f'{BO}$B$11'}
def cost_expr(over):
    v = dict(base); v.update(over)
    fade = f"(({v['cal']}+{v['cpy']}*(1-{v['eol']})/{v['cyc']})/{v['tf']})"
    yrs = f"MIN({v['life']},(1-{v['eol']})/{fade})"
    return f"=({v['cap']}*(1+{v['om']}*{yrs}))/({yrs}*{v['cpy']}*{v['dod']}*{v['rte']}*(1+{v['eol']})/2)"
header(ws5, 4, ['#', 'Spec lever (SMC row)', 'Base value', 'Low case', 'High case', 'Cost/kWh – low case (₹)', 'Cost/kWh – base (₹)', 'Cost/kWh – high case (₹)', 'Swing (₹/kWh)', 'Note'])
SEN = [('Cell temperature factor (17)', 'tf', 0.75, 1.10, '0.00', '0.75 ≈ cells running ~40–45 °C; 1.10 ≈ well-controlled 20–25 °C'),
       ('Warranted cycle life (19)', 'cyc', 6000, 12000, '#,##0', '6,000 (Kharkhoda) vs 12,000 (best 314 Ah datasheets)'),
       ('All-in capex ₹/kWh (33)', 'cap', 11050, 14950, '#,##0', '±15% price'),
       ('Depth of discharge (10/19)', 'dod', 0.80, 0.95, '0%', 'SOC window'),
       ('Round-trip efficiency (15)', 'rte', 0.83, 0.90, '0.0%', 'Tender floor 83% vs best-in-class 90%'),
       ('End-of-life SOH (23)', 'eol', 0.60, 0.80, '0%', 'Warranty end point'),
       ('Cycles per year (3)', 'cpy', 250, 600, '#,##0', '600 = 2 cycles/day cap in Tata tender; shows calendar cap effect'),
       ('Calendar fade %/yr (20)', 'cal', 0.005, 0.02, '0.0%', 'Storage ageing at rest; rises with temperature and high SOC')]
r = 5
for i, (lab, key, lo, hi, fmt, note) in enumerate(SEN, 1):
    cell(ws5, r, 1, i, h='center'); cell(ws5, r, 2, lab, bold=True, bg=LBLUE)
    cell(ws5, r, 3, '=' + base[key], color='008000', fmt=fmt, h='center')
    cell(ws5, r, 4, lo, color='0000FF', bg=YEL, fmt=fmt, h='center')
    cell(ws5, r, 5, hi, color='0000FF', bg=YEL, fmt=fmt, h='center')
    cell(ws5, r, 6, cost_expr({key: f'$D${r}'}), fmt='0.00', h='center')
    cell(ws5, r, 7, cost_expr({}), fmt='0.00', h='center')
    cell(ws5, r, 8, cost_expr({key: f'$E${r}'}), fmt='0.00', h='center')
    cell(ws5, r, 9, f'=ABS(F{r}-H{r})', fmt='0.00', h='center', bold=True, bg='E7E6E6')
    cell(ws5, r, 10, note, size=8)
    r += 1
cell(ws5, r + 1, 2, 'Largest lever', bold=True, bg=LBLUE)
cell(ws5, r + 1, 3, f'=INDEX($B$5:$B${r-1},MATCH(MAX($I$5:$I${r-1}),$I$5:$I${r-1},0))', bold=True, color=NAVY, wrap=False)
cell(ws5, r + 2, 2, 'Check: base equals Battery Options col D', bold=True, bg=LBLUE)
cell(ws5, r + 2, 3, f"=IF(ABS(G5-{BO}D{pos['CPK']})<0.01,\"OK\",\"Check\")", h='center')
ch = BarChart(); ch.type = 'col'; ch.style = 10
ch.title = 'Swing in cost per delivered kWh (₹/kWh) by spec lever'; ch.y_axis.title = '₹/kWh'
ch.add_data(Reference(ws5, min_col=9, min_row=5, max_row=r - 1), titles_from_data=False)
ch.set_categories(Reference(ws5, min_col=2, min_row=5, max_row=r - 1))
ch.legend = None; ch.height = 9; ch.width = 22
ch.series[0].graphicalProperties.solidFill = '2E75B6'
ch.roundedCorners = False; ch.title.overlay = False; ch.y_axis.title.overlay = False
ch.x_axis.delete = False; ch.y_axis.delete = False
ws5.add_chart(ch, f'B{r + 5}')
footer(ws5, r + 25, 'Source: model on Battery Options sheet; ranges from S4, S9, S28. Charging energy cost excluded.')
widths(ws5, {'A': 5, 'B': 30, 'C': 12, 'D': 12, 'E': 12, 'F': 16, 'G': 16, 'H': 16, 'I': 14, 'J': 50})

# =====================================================================================
# SHEET 6 – SOURCES
ws6 = wb.create_sheet('Sources')
title(ws6, 'Sources', 'Researched 08-Dec-2026. Vendor / maker figures (S4, S7, S8) are claims, not independent tests.')
header(ws6, 4, ['Ref', 'Source and what was used', 'Link'])
r = 5
for ref, t, u in SOURCES:
    cell(ws6, r, 1, ref, bold=True, bg=LBLUE, h='center'); cell(ws6, r, 2, t)
    x = cell(ws6, r, 3, u, color='0563C1'); x.hyperlink = u
    ws6.row_dimensions[r].height = 30; r += 1
widths(ws6, {'A': 6, 'B': 90, 'C': 70})

for s in wb.worksheets:
    s.sheet_view.showGridLines = False
wb.save(OUT)
print('saved', os.path.abspath(OUT), 'best row', best_row)
