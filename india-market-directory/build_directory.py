# -*- coding: utf-8 -*-
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

FN = 'Arial'; GREY = '595959'
thin = Side(style='thin', color='BFBFBF'); BOX = Border(left=thin, right=thin, top=thin, bottom=thin)
fill = lambda c: PatternFill('solid', start_color=c, end_color=c)

def W(ws, ref, v, color='000000', bold=False, fmt=None, bg=None, size=10, h='left', border=True, wrap=True, italic=False):
    c = ws[ref]; c.value = v
    c.font = Font(name=FN, size=size, bold=bold, color=color, italic=italic)
    if fmt: c.number_format = fmt
    if bg: c.fill = fill(bg)
    c.alignment = Alignment(horizontal=h, vertical='center', wrap_text=wrap)
    if border: c.border = BOX
    return c

def link(ws, ref, url):
    c = W(ws, ref, 'Open link', '0563C1', size=9, h='center')
    c.hyperlink = url; c.font = Font(name=FN, size=9, color='0563C1', underline='single')

def build(wb, title, head, sub, color, cols, rows, unit_col, unit_lbl, notes, first=False):
    ws = wb.active if first else wb.create_sheet(title)
    ws.title = title; ws.sheet_view.showGridLines = False
    W(ws, 'A1', head, color, True, size=15, border=False, wrap=False)
    W(ws, 'A2', sub, GREY, size=9, border=False, wrap=False, italic=True)
    for i, (h, w) in enumerate(cols):
        col = chr(65 + i); ws.column_dimensions[col].width = w
        c = ws.cell(row=4, column=i + 1, value=h)
        c.font = Font(name=FN, bold=True, color='FFFFFF', size=10); c.fill = fill(color); c.border = BOX
        c.alignment = Alignment(horizontal='center', vertical='center', wrap_text=True)
    ws.row_dimensions[4].height = 34
    r = 5
    for n, row in enumerate(rows, 1):
        W(ws, f'A{r}', n, h='center')
        for j, v in enumerate(row[:-1]):
            col = chr(66 + j); kind = cols[j + 1][0]
            if kind.startswith('Price'):
                W(ws, f'{col}{r}', v, '0000FF', fmt='#,##0', h='right')
            elif kind in ('Energy (kWh)', 'Rating (kW / kVA)', 'Power (kW)'):
                W(ws, f'{col}{r}', v, '0000FF' if isinstance(v, (int, float)) else '000000', fmt='#,##0.0#', h='right')
            elif kind.startswith('Warranty'):
                W(ws, f'{col}{r}', v, h='center', size=9, bg='E2EFDA' if v != 'Not stated' else None)
            else:
                W(ws, f'{col}{r}', v, bold=(j == 0), size=10 if j < 2 else 9)
        pc = chr(65 + [c[0] for c in cols].index('Price (₹)'))
        uc = chr(65 + [c[0] for c in cols].index(unit_col))
        rc = chr(65 + [c[0] for c in cols].index(unit_lbl))
        W(ws, f'{rc}{r}', f'=IF(AND(ISNUMBER({pc}{r}),ISNUMBER({uc}{r})),{pc}{r}/{uc}{r},"–")', fmt='#,##0', h='right')
        link(ws, f'{chr(64 + len(cols))}{r}', row[-1])
        ws.row_dimensions[r].height = 32; r += 1
    last = r - 1
    ws.freeze_panes = 'C5'; ws.auto_filter.ref = f'A4:{chr(64 + len(cols))}{last}'
    r += 1
    W(ws, f'B{r}', f'Summary', color, True, border=False, wrap=False); r += 1
    for lab, f, fm in [('Products listed', f'=COUNT({rc}5:{rc}{last})', '0'),
                       (f'Lowest {unit_lbl}', f'=MIN({rc}5:{rc}{last})', '#,##0'),
                       (f'Highest {unit_lbl}', f'=MAX({rc}5:{rc}{last})', '#,##0'),
                       (f'Average {unit_lbl}', f'=AVERAGE({rc}5:{rc}{last})', '#,##0')]:
        W(ws, f'B{r}', lab, bold=True); W(ws, f'C{r}', f, fmt=fm, h='right'); r += 1
    r += 1
    for t in ['Notes:'] + notes:
        W(ws, f'B{r}', t, color if t == 'Notes:' else GREY, bold=(t == 'Notes:'), size=9, border=False, wrap=False); r += 1
    ws.page_setup.orientation = 'landscape'; ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0
    return ws, last

SUB = 'Researched 30 Nov 2026. Only products with a published price are listed (₹, incl. GST). Green = warranty stated by the maker/seller. Price per unit is a formula. Click "Open link" for the source.'
BCOLS = [('#', 4), ('Indian maker', 20), ('Product / model', 30), ('Energy (kWh)', 10), ('Power (kW)', 9), ('Cells / design', 28),
         ('Cycle life', 16), ('Warranty', 16), ('Price (₹)', 13), ('₹ per kWh', 11), ('Price basis / date', 24), ('Remarks', 30), ('Link', 10)]

LUM = 'https://www.luminousindia.com/batteries/lithium-ion-battery'
CI = [
 ('Luminous Power Technologies', 'Helios BESS 25 kWh', 25.6, '–', 'LFP 100 Ah, 256 V; IP54; air cooled', '3,000', '60 months (spec sheet); product title says 10 years', 649999, 'luminousindia.com, 2026', 'Battery only – needs inverter/PCS; confirm warranty in writing', 'https://www.luminousindia.com/batteries/helios-bess-25-kwh'),
 ('Luminous Power Technologies', 'Helios BESS 35 kWh', 35.8, '–', 'LFP 314 Ah', 'Not stated', '60 months', 919999, 'luminousindia.com, 2026', 'Battery only', LUM),
 ('Luminous Power Technologies', 'Helios BESS 80 kWh', 80.38, '–', 'LFP, 256 V; IP54, C4 anti-corrosion', '6,000 @ 25 °C, 80% EOL (3,600 @ 45 °C)', '120 months (10 years)', 1449999, 'luminousindia.com, 2026', 'Battery only', 'https://solutions.luminousindia.com/batteries/helios-bess-80-kwh'),
 ('Luminous Power Technologies', 'Helios BESS 112 kWh', 112.41, '–', 'LFP', 'Not stated', 'Not stated', 2049999, 'luminousindia.com, 2026', 'Battery only', LUM),
 ('Loom Solar', 'CAML 125 kW / 261 kWh all-in-one', 261, 125, 'LFP; scalable to 1 MWh', 'Not stated', 'Not stated', 6000000, 'loomsolar.com sale price, 2026', 'Includes power conversion; built to replace DG sets', 'https://mercomindia.com/loom-solar-launches-bess-scalable-up-to-1-mwh-for-ci-consumers'),
 ('Su-vastika (Rotomag group)', 'IGBT BESS 15 kVA / 19.2 kWh', 19.2, 12, 'LiFePO4 + IGBT inverter, 1-phase', 'Not stated', 'Not stated', 697497, 'IndustryBuying, 2026', 'Price INCLUDES 15 kVA inverter', 'https://www.industrybuying.com/inverter-with-battery-su-vastika-FAM231086'),
]
DOM = [
 ('Luminous Power Technologies', 'Helios 12.8 V 100 Ah', 1.28, '–', 'LFP, 12.8 V', 'Not stated', '60 months', 39999, 'luminousindia.com, 2026', 'Battery only', LUM),
 ('Luminous Power Technologies', 'Helios 25.6 V 100 Ah', 2.56, '–', 'LFP, 25.6 V; IP20 indoor', '3,000', '60 months', 69999, 'luminousindia.com, 2026', 'Battery only', 'https://solutions.luminousindia.com/batteries/helios-256v-100ah'),
 ('Luminous Power Technologies', 'Helios 51.2 V 100 Ah', 5.12, '–', 'LFP, 51.2 V; IP20 indoor', '3,000 @ 25 °C, 80% EOL', '60 months', 99999, 'luminousindia.com, 2026', 'Battery only', 'https://solutions.luminousindia.com/batteries/helios-512v-100ah'),
 ('Luminous Power Technologies', 'Helios 51.2 V 314 Ah', 16.07, '–', 'LFP, 51.2 V', 'Not stated', '60 months', 359999, 'luminousindia.com, 2026', 'Battery only', 'https://www.luminousindia.com/batteries/helios-512v-314ah'),
 ('Loom Solar', 'CAML 12.8 V 100 Ah', 1.28, '–', 'LFP, 12.8 V', 'Not stated', 'Not stated', 34500, 'loomsolar.com, 2026', 'Battery only', 'https://www.loomsolar.com/collections/storage-battery'),
 ('Loom Solar', 'CAML 25.6 V 100 Ah wall-mount', 2.56, '–', 'LFP, 25.6 V', 'Not stated', 'Not stated', 64375, 'loomsolar.com, 2026', 'Battery only', 'https://www.loomsolar.com/collections/storage-battery'),
 ('Loom Solar', 'CAML 51.2 V 100 Ah wall-mount', 5.12, '–', 'LFP; IP65; −20 to 65 °C', '6,000 @ 80% DoD', '5 years', 115000, 'loomsolar.com, 2026 (MRP ₹2,00,000)', 'Battery only', 'https://loomsolar.com/products/100ah-5kwh-lifepo4-battery-for-home'),
 ('Loom Solar', 'CAML 51.2 V 100 Ah stackable', 5.12, '–', 'LFP; BMS with communication', '6,000 @ 80% DoD', '5 years', 125000, 'loomsolar.com, 2026 (MRP ₹3,10,000)', 'Battery only; stack for more kWh', 'https://loomsolar.com/products/caml-51-2v-100ah-5kwh-stackable-lithium-battery'),
 ('Loom Solar', 'CAML 51.2 V 100 Ah rack-mount (terminal block)', 5.12, '–', 'LFP, 51.2 V', 'Not stated', '5 years (manufacturing + performance)', 108000, 'loomsolar.com, 2026 (MRP ₹1,30,000)', 'Battery only', 'https://loomsolar.com/products/caml-51-2-v-100-ah-5-12-kwh-rack-mount-terminal-block-lithium-battery'),
 ('Loom Solar', 'CAML 100 Ah 51.2 V high-voltage series', 5.12, '–', 'LFP; high-voltage BMS; 3–4 modules make 15–20 kWh', 'Not stated', '5 years', 130000, 'loomsolar.com, 2026 (MRP ₹1,60,000)', 'Price per module', 'https://loomsolar.com/ta/products/caml-100ah-51-2v-high-voltage-lithium-battery'),
 ('Loom Solar', 'CAML 51.2 V 200 Ah wall-mount', 10.24, '–', 'LFP, 51.2 V', 'Not stated', 'Not stated', 190000, 'loomsolar.com, 2026', 'Another site saw ₹2,30,000 on 31 Oct 2026 – recheck', 'https://www.loomsolar.com/collections/storage-battery'),
 ('Luminous Power Technologies', 'Helios 51.2 V 100 Ah + Hybrid TX 5 kVA (combo, priced separately)', 5.12, 5, 'LFP battery + 5 kW hybrid inverter', '3,000', 'Battery 60 months', 209999, 'Sum of luminousindia.com prices', 'Example complete home ESS: battery ₹99,999 + inverter ₹1,10,000', 'https://www.luminousindia.com/product/hybrid-tx-5kva-5kw'),
 ('Su-vastika (Rotomag group)', 'IGBT BESS 7.5 kVA / 9.6 kWh', 9.6, 7.5, 'LiFePO4 + IGBT inverter in one unit, 1-phase', 'Not stated', 'Not stated', 389399, 'IndustryBuying, 2026', 'Price INCLUDES inverter', 'https://www.industrybuying.com/inverter-with-battery-su-vastika-FAM231086'),
]
PCOLS = [('#', 4), ('Maker', 20), ('Product / model', 30), ('Category', 15), ('Rating (kW / kVA)', 10), ('Phase / battery V', 14),
         ('Key specs', 32), ('Warranty', 14), ('Price (₹)', 12), ('₹ per kW (kVA)', 11), ('Price basis / date', 24), ('Remarks', 26), ('Link', 10)]
PCS = [
 ('Luminous Power Technologies', 'Hybrid TX 5 kVA – 5 kW', 'Hybrid inverter', 5, '1-ph, 48 V', 'Solar + grid + battery; lithium or lead-acid', 'Not stated', 110000, 'luminousindia.com, 2026', '', 'https://www.luminousindia.com/product/hybrid-tx-5kva-5kw'),
 ('Luminous Power Technologies', 'Solar Hybrid TX 3.75 kVA', 'Hybrid inverter', 3.75, '1-ph', 'Hybrid solar inverter', 'Not stated', 49299, 'luminousindia.com, 2026 (MRP ₹82,000)', 'Rating in kVA', 'https://luminousindia.com/solar-inverters/hybrid-solar-inverters'),
 ('Loom Solar', 'Fusion 5 kW / 48 V hybrid', 'Hybrid inverter', 5, '1-ph, 48 V', 'Up to 93% efficiency; Wi-Fi; Li-ion & LiFePO4 compatible', '5 years', 130000, 'loomsolar.com, 2026 (regular ₹2,75,000)', '', 'https://loomsolar.com/hi/collections/kolkata/products/5kw-48v-hybrid-solar-inverter-for-lithium-battery'),
 ('Enertech UPS', 'EnerSun 5 kW / 48 VDC hybrid', 'Hybrid inverter', 5, '1-ph, 48 V', 'On/off-grid; battery compatible; parallel up to 6 units', 'Not stated', 100645, 'Flipkart, 2026 (MRP ₹1,61,032)', '', 'https://www.flipkart.com/enertech-enersun-5kw-48vdc-solar-hybrid-inverter-on-grid-off-grid-batteryless-mobile-monitoring-lcd-display-battery-compatible-parallel-up-6-units-pure-sine-wave/p/itmc63ad1fddc77a'),
 ('Su-vastika (Rotomag group)', 'MPPT Solar Hybrid PCU 5000 VA / 48 V', 'Hybrid PCU', 5, '1-ph, 48 V', 'IGBT-based; 3.8 kW full load; Wi-Fi/Bluetooth', 'Not stated', 51449, 'IndustryBuying, 2026', 'Rating in kVA; origin India', 'https://www.industrybuying.com/hybrid-solar-inverter-su-vastika-FAM231095'),
 ('Su-vastika (Rotomag group)', 'MPPT Solar Hybrid PCU 2500 VA / 24 V', 'Hybrid PCU', 2.5, '1-ph, 24 V', 'IGBT-based; 1.75 kW full load', 'Not stated', 22049, 'IndustryBuying, 2026', 'Rating in kVA; origin India', 'https://www.industrybuying.com/hybrid-solar-inverter-su-vastika-FAM231095'),
]

wb = Workbook()
build(wb, 'LFP BESS - C&I', 'Commercial & Industrial LFP BESS from Indian Makers – Priced Products', SUB, '1F3864', BCOLS, CI,
      'Energy (kWh)', '₹ per kWh',
      ['• Removed: VSL PowerHive, Gautam Solar, Voltra, Trex, Ashbee, Solaryaan, PuREPower, EnerCube, Statcon, CLN, Waaree, Amara Raja, Tata AutoComp Gotion – no published price (quote only).',
       '• Battery-only prices exclude the inverter/PCS; Loom 261 kWh and Su-vastika include power conversion.',
       '• Luminous shows two warranties for the 25 kWh unit (60 months in specs, 10 years in title) – get it confirmed in the purchase order.'], first=True)
build(wb, 'Domestic BESS', 'Domestic (Home) LFP Battery Storage from Indian Brands – Priced Products', SUB, '7F6000', BCOLS, DOM,
      'Energy (kWh)', '₹ per kWh',
      ['• A home BESS = LFP battery + hybrid inverter. Battery-only rows need an inverter from the PCS sheet.',
       '• Row 12 shows a full example system (Luminous battery + Luminous 5 kW hybrid inverter).',
       '• Market guide: LFP home batteries cost about ₹20,000–35,000 per kWh in India in 2026 (quickestimate.co).'])
build(wb, 'PCS & Inverters', 'Battery Inverters / PCS Made by Indian Brands – Priced Products', SUB, '1F6F5C', PCOLS, PCS,
      'Rating (kW / kVA)', '₹ per kW (kVA)',
      ['• Removed: Delta 1.1 MW & PCS125HV, Statcon, EnerCube PCS, Servotech, CLN, Luminous NXH (kW not stated), Waaree combo, POM, Avaada – no separate published price.',
       '• Utility and C&I PCS in India are sold on project quotes only.',
       '• Check continuous kW rating and LFP BMS communication before buying.'])
wb.save('India_LFP_BESS_and_PCS_Directory.xlsx')
print('ok')
