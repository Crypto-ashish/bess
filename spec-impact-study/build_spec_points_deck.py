"""Builds BESS_Spec_Requirement_Points_3-6.pptx from the EV-study table slide (base.pptx = 4 copies of
EV study slide 8). Content: Spec - Requirement sheet rows 3-6 of 'BESS_Spec & Price _Discovery.xlsx'.
Usage: python build_spec_points_deck.py base.pptx out.pptx [bw]"""
import sys, copy
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from lxml import etree

BASE, OUT = sys.argv[1], sys.argv[2]
FONT = 'Aptos'
BW = len(sys.argv) > 3 and sys.argv[3] == 'bw'   # black & white version
if BW:
    HDR, LINE, TITLE = '000000', '000000', '000000'
    GREEN, AMBER, RED, LIGHT = 'BFBFBF', 'E7E6E6', 'FFFFFF', 'F2F2F2'   # dark = better / higher
    SPLIT = 'FFFFFF'
else:
    HDR, LINE, TITLE = '2E75B6', '1F4E79', '1F4E79'
    GREEN, AMBER, RED, LIGHT = 'E2EFDA', 'FFF2CC', 'F8CBAD', 'DDEBF7'
    SPLIT = 'FBE5D6'

def rgb(h): return RGBColor.from_string(h)

def set_border(cell, color=LINE, w=9525):
    tcPr = cell._tc.get_or_add_tcPr()
    for tag in ('a:lnL', 'a:lnR', 'a:lnT', 'a:lnB'):
        for old in tcPr.findall(qn(tag)): tcPr.remove(old)
        ln = etree.SubElement(tcPr, qn(tag), w=str(w), cap='flat', cmpd='sng', algn='ctr')
        sf = etree.SubElement(ln, qn('a:solidFill')); etree.SubElement(sf, qn('a:srgbClr'), val=color)
        etree.SubElement(ln, qn('a:prstDash'), val='solid')
    # fill must come after borders in tcPr sequence
    for f in tcPr.findall(qn('a:solidFill')) + tcPr.findall(qn('a:noFill')):
        tcPr.remove(f); tcPr.append(f)

def write_cell(cell, text, size=11, bold=False, color='000000', fill=None, align=PP_ALIGN.LEFT, italic=False):
    tf = cell.text_frame; tf.word_wrap = True
    parts = text if isinstance(text, list) else [text]
    for i, part in enumerate(parts):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        runs = part if isinstance(part, tuple) else (part,)
        # part may be tuple of (text,bold) segments
        if isinstance(part, tuple):
            for seg, b in part:
                r = p.add_run(); r.text = seg
                r.font.size = Pt(size); r.font.bold = b; r.font.name = FONT; r.font.italic = italic
                r.font.color.rgb = rgb(color)
        else:
            r = p.add_run(); r.text = part
            r.font.size = Pt(size); r.font.bold = bold; r.font.name = FONT; r.font.italic = italic
            r.font.color.rgb = rgb(color)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = cell.margin_right = Emu(54864); cell.margin_top = cell.margin_bottom = Emu(27432)
    if fill:
        cell.fill.solid(); cell.fill.fore_color.rgb = rgb(fill)
    else:
        cell.fill.background()
    set_border(cell)

def add_table(slide, data, col_w, top=0.73, row_h=None, size=11, hdr_size=12, first_col_fill=LIGHT,
              fills=None, align_cols=(), left=0.16):
    rows, cols = len(data), len(data[0])
    gf = slide.shapes.add_table(rows, cols, Inches(left), Inches(top), Inches(sum(col_w)), Inches(0.3 * rows))
    tbl = gf.table
    tblPr = tbl._tbl.tblPr
    for a in ('firstRow', 'bandRow'): tblPr.set(a, '0')
    sid = tblPr.find(qn('a:tableStyleId'))
    if sid is None: sid = etree.SubElement(tblPr, qn('a:tableStyleId'))
    sid.text = '{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}'
    for j, w in enumerate(col_w): tbl.columns[j].width = Inches(w)
    for i, row in enumerate(data):
        if row_h: tbl.rows[i].height = Inches(row_h[i])
        for j, val in enumerate(row):
            c = tbl.cell(i, j)
            if i == 0:
                write_cell(c, val, hdr_size, True, 'FFFFFF', HDR, PP_ALIGN.CENTER)
            else:
                f = (fills or {}).get((i, j))
                if f is None and j == 0 and first_col_fill: f = first_col_fill
                al = PP_ALIGN.CENTER if j in align_cols else PP_ALIGN.LEFT
                write_cell(c, val, size, bold=(j == 0), fill=f, align=al)
    return gf

def set_title(slide, text):
    tb = [s for s in slide.shapes if s.name == 'TextBox 1'][0]
    p = tb.text_frame.paragraphs[0]
    runs = p.runs
    runs[0].text = text
    for r in runs[1:]: r._r.getparent().remove(r._r)

def set_note(slide, text):
    box = [s for s in slide.shapes if s.name == 'Text 15' and s.top < Inches(7)][0]
    paras = box.text_frame.paragraphs
    keep = [p for p in paras if p.runs][0]
    for p in paras:
        if p is not keep: p._p.getparent().remove(p._p)
    keep.runs[0].text = text
    for r in keep.runs[1:]: r._r.getparent().remove(r._r)
    keep.runs[0].font.size = Pt(13)
    box.top = Inches(6.23); box.height = Inches(0.36)

def set_page(slide, n, total):
    box = [s for s in slide.shapes if s.name == 'Text 15' and s.top >= Inches(7)][0]
    r = box.text_frame.paragraphs[0].runs
    r[0].text = f'{n}/{total}'
    for x in r[1:]: x._r.getparent().remove(x._r)

def add_source(slide, text):
    tb = slide.shapes.add_textbox(Inches(0.12), Inches(6.63), Inches(13.04), Inches(0.3))
    tf = tb.text_frame; tf.word_wrap = True
    for a in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'): setattr(tf, a, 0)
    r = tf.paragraphs[0].add_run(); r.text = text
    r.font.size = Pt(9); r.font.name = FONT; r.font.color.rgb = rgb('595959')

def drop_old_table(slide):
    for s in list(slide.shapes):
        if s.has_table: s._element.getparent().remove(s._element)

prs = Presentation(BASE)
S = list(prs.slides)
for s in S: drop_old_table(s)
N = len(S)

# ---------------------------------------------------------------- Slide 1 – spec 3
s = S[0]
set_title(s, '3. Purpose of the BESS – Solar shifting vs Peak shaving vs Backup')
d = [['Parameter', 'Solar shifting', 'Peak shaving', 'Backup (critical load)'],
     ['What it does', 'Store daytime solar, discharge in evening / non-solar hours', 'Cut plant peak demand (MD charges) and peak-hour (ToD) energy', 'Run critical loads (paint shop, IT, safety) through a grid outage'],
     ['Duration / C-rate', '2–4 h, 0.25–0.5C (energy-heavy)', '0.5–2 h, 0.5–1C (power-heavy)', 'Sized to outage time and critical load; fast transfer'],
     ['Cycles', '~1 full cycle/day (300–365/yr)', '1–2 events/day, often partial depth', 'Rare (few per year); sits at high SOC'],
     ['Main ageing driver', 'Cycle ageing (energy throughput)', 'Heat from high C-rate', 'Calendar ageing at high SOC and temperature'],
     ['Key specs to ask', 'kWh, DoD, cycle life ≥8,000, RTE', 'kW rating, PCS size, thermal rating at full power', 'Grid-forming / islanding PCS, transfer time, black start, reserve SOC'],
     ['Effect on cost', 'Lowest ₹/kWh – 4-h systems ~11% cheaper per kWh than 2-h', 'Higher ₹/kWh (bigger PCS), but fewer kWh needed', 'Pays for capacity used rarely; value = avoided downtime / DG fuel'],
     ['Effect on cell life', 'Long life with liquid cooling, 0.25–0.5C', 'Wears faster at 1C – needs strong cooling', 'Calendar life, not cycles, ends the battery; keep SOC ≤90%'],
     ['Fit for MSIL Kharkhoda', 'Primary – with plant / open-access solar', 'Primary – cut MD and peak-hour charges', 'Secondary – reserve an SOC band within the same BESS']]
fills = {(8, 1): GREEN, (8, 2): GREEN, (8, 3): AMBER}
add_table(s, d, [2.3, 3.57, 3.57, 3.56], row_h=[0.42] + [0.6] * 8, size=12, fills=fills)
set_note(s, 'One BESS can stack all three – the main use case fixes kW:kWh, cycles/day and the warranty duty cycle, so define it before the RFQ.')
add_source(s, 'Sources: BESS_Spec & Price _Discovery.xlsx – Spec - Requirement, row 3; BNEF ESS Cost Survey 2025 (2-h US$124 vs 4-h US$110/kWh); Great Power LFP cycle-life notes; BESS_39Spec_Impact study (bess repo).')

# ---------------------------------------------------------------- Slide 2 – spec 4
s = S[1]
set_title(s, '4. Battery Manufacturer – Tiers of cell makers')
d = [['Tier', 'How it is judged', 'Storage-cell makers (examples, 2026)', 'Cost', 'Spec variability', 'Warranty / bankability'],
     ['Tier 1', 'Large GWh volumes, multi-year field record, used in bank-financed projects; on BNEF Tier 1 Energy Storage list',
      'CATL, EVE, Hithium, BYD, CALB, REPT, Cornex, Gotion, Great Power, AESC (+ LGES, Samsung SDI)', 'Reference price', 'Low – tight cell grading, same spec batch to batch', '10–15 yr capacity warranty accepted by banks / insurers'],
     ['Tier 2', 'Volume production but shorter field record or limited export / utility references',
      'Mid-size Chinese makers outside the top-10; smaller Korean / Japanese lines', '~10–15% cheaper cells', 'Medium – wider spread; needs incoming cell testing', 'Shorter or conditional warranty; lender due diligence needed'],
     ['Tier 3 / emerging', 'New entrants, pilot or first commercial lines; no large-format storage-cell field record yet',
      'India: Exide (6 GWh Ph-I, Bengaluru), Amara Raja (validation lots), Agratas (LFP pilot, Sanand), Reliance (ramping)', 'Not yet competitive; helps domestic-content rules', 'High until lines mature', 'Limited track record – watch list for 2027–28']]
fills = {(1, 0): GREEN, (2, 0): AMBER, (3, 0): RED}
add_table(s, d, [1.45, 2.95, 3.0, 1.6, 2.0, 2.0], row_h=[0.42, 1.05, 1.0, 1.15], size=12, fills=fills)
# market share mini-table
d2 = [['Global storage-cell share, H1 2026', 'CATL', 'EVE', 'Hithium', 'BYD', 'CALB', 'REPT', 'Cornex', 'AESC', 'Gotion', 'Great Power'],
      ['Share %', '27.1', '10.4', '10.0', '7.7', '6.8', '6.8', '6.5', '4.6', '4.5', '4.4']]
add_table(s, d2, [3.4] + [0.96] * 10, top=4.65, row_h=[0.38, 0.38], size=12, hdr_size=11, align_cols=range(1, 11))
tb = s.shapes.add_textbox(Inches(0.16), Inches(5.5), Inches(13.0), Inches(0.62))
tf = tb.text_frame; tf.word_wrap = True
for a in ('margin_left', 'margin_right', 'margin_top', 'margin_bottom'): setattr(tf, a, 0)
for i, t in enumerate(['Rating agencies: BNEF Tier 1 Energy Storage list (quarterly; Q2 2026 – 66 makers, 56 Chinese) and Benchmark Minerals Tier 1–3 cell ranking (quarterly).',
                       'Kharkhoda 1 MW uses Gotion cells (Tier 1, ~4.5% global share).']):
    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
    r = p.add_run(); r.text = t; r.font.size = Pt(12); r.font.name = FONT; r.font.color.rgb = rgb('404040')
set_note(s, 'Specify "Tier 1 storage-cell maker (BNEF list), ≥2 GWh storage cells in operation" – the tier sets spec variability and how far the warranty can be trusted.')
add_source(s, 'Sources: Spec - Requirement, row 4; BNEF Tier 1 Energy Storage methodology & Q2-2026 list (EnergyTrend); CnEVPost / SNE H1-2026 ESS shares; InfoLink; Exide, Amara Raja, Agratas, Reliance company news 2026.')

# ---------------------------------------------------------------- Slide 3 – spec 5
s = S[2]
set_title(s, '5. Equipment Manufacturer – BESS equipment list and local availability')
d = [['#', 'Equipment', 'Function', 'Local availability', 'India-based suppliers', 'Mostly imported from'],
     ['1', 'Battery cells', 'Store energy (25–45% of capex)', 'Very low', 'Exide, Amara Raja, Agratas, Reliance – ramping', 'China – CATL, EVE, Hithium, BYD'],
     ['2', 'DC block + BMS', 'Cells, racks, BMS, cooling, fire system in a container', 'Low – medium', 'Waaree, Pace Digitek, Powertrac (BMS)', 'China DC blocks with BMS'],
     ['3', 'PCS (bi-directional inverter)', 'DC ↔ AC, 98–98.5% efficiency', 'Medium – high', 'Delta (Krishnagiri, TN), Pace / Lineage, Statcon, Hitachi Energy', 'Sungrow, Huawei'],
     ['4', 'EMS / SCADA', 'Dispatch, SOC control, grid compliance', 'Medium – high', 'Adaptive Engg, AmpereHour, Delta, Pace', '—'],
     ['5', 'MV transformer / MV skid', 'Steps PCS output to 11/33 kV', 'High', 'Hitachi Energy, Siemens Energy, Waaree Transpower, CG Power', '—'],
     ['6', 'Switchgear, LV panels, cables', 'Protection, isolation, interconnection', 'High', 'Lauritz Knudsen, Schneider, Siemens, ABB; Polycab, KEI, Apar', '—'],
     ['7', 'Thermal (liquid chiller / HVAC)', 'Keeps cells at 15–35 °C in 45–50 °C ambient', 'Low', 'Pfannenberg (India presence)', 'Envicool, Tongfei (China)'],
     ['8', 'Fire detection & suppression', 'Off-gas / smoke detection, suppression', 'Medium', 'Swastik Synergy, Fire Engineering Technology', 'Detectors: Honeywell, Dräger'],
     ['9', 'Container / enclosure', 'IP54/55 housing', 'High', 'DCM Hyundai, Waaree, Jupiter, Pace (in-house)', '—'],
     ['10', 'DC fuses, contactors, IGBTs', 'Rack protection, PCS power devices', 'Low', '—', 'Mersen, Eaton, Sensata-GIGAVAC, Infineon']]
av = {'Very low': RED, 'Low': RED, 'Low – medium': AMBER, 'Medium': AMBER, 'Medium – high': GREEN, 'High': GREEN}
fills = {(i, 3): av[d[i][3]] for i in range(1, len(d))}
fills.update({(i, 0): None for i in range(1, len(d))})
add_table(s, d, [0.45, 2.45, 3.0, 1.55, 3.3, 2.25], row_h=[0.4] + [0.49] * 10, size=11, first_col_fill=None,
          fills=fills, align_cols=(0, 3))
set_note(s, 'India is strong on the AC side (PCS, transformer, switchgear, cables, EMS); weak in cells, chillers and power chips.')
add_source(s, 'Sources: Spec - Requirement, row 5; BESS_Spares_Suppliers_India.xlsx (bess repo, Oct-2026: Make vs Buy, BoS components); Saur Energy; Delta India PCS news; Exide / Amara Raja 2026 updates.')

# ---------------------------------------------------------------- Slide 4 – spec 6
s = S[3]
set_title(s, '6. EPC Contractor – Single-point guarantee with turnkey EPC')
d = [['Aspect', 'Turnkey EPC – single point of responsibility', 'Split packages – owner buys battery, PCS, civil separately'],
     ['RTE guarantee', 'One AC-AC RTE at the grid connection incl. HVAC / aux (e.g. ≥85%), with LD if short', 'Each vendor guarantees its own part (cell RTE, PCS efficiency) – nobody owns the total incl. aux'],
     ['Availability guarantee', 'Plant-level availability (e.g. ≥97%) with LD', 'Per-equipment only; downtime blamed on interfaces'],
     ['Capacity / SOH warranty', 'One SOH table to end of life; contractor does augmentation', 'Cell maker vs integrator dispute on usage data'],
     ['Warranty claims', 'One contact, one claims process', 'Finger-pointing between cell, PCS, EMS and EPC vendors'],
     ['Integration risk (BMS–PCS–EMS, protection, grid code)', 'Contractor carries it', 'Owner carries it'],
     ['Acceptance test', 'One test at commissioning – capacity, RTE, response time', 'Several tests; gaps between scopes'],
     ['Schedule', 'One completion date with delay LD', 'Several dates; owner holds the critical path'],
     ['Price and owner effort', 'Higher price (contractor prices the risk); low owner effort', 'Lower headline price; owner needs in-house engineering and carries claim cost']]
fills = {(i, 1): GREEN for i in range(1, 9)}
fills.update({(i, 2): SPLIT for i in range(1, 9)})
add_table(s, d, [2.9, 5.05, 5.05], row_h=[0.42] + [0.6] * 8, size=12, fills=fills)
set_note(s, 'For 20 MW: turnkey EPC with single-point RTE, availability and SOH guarantees + LD, and a 10–12-yr LTSA.')
add_source(s, 'Sources: Spec - Requirement, row 6; SPEC SHEET OF PROJECTS.xlsx (Tata Power, SECI, NTPC tenders use these guarantees); Kharkhoda 1 MW Info (Delta as EPC + SI + PCS; 1-yr performance warranty, no capacity warranty).')

for i, sl in enumerate(S, 1): set_page(sl, i, N)
if BW:
    # legend line so shades are readable without colour
    pass
prs.save(OUT)
if BW:
    # convert every remaining colour (template title, footer, classification label, theme) to greyscale
    import zipfile, re, shutil, os
    tmp = OUT + '.tmp'
    def grey(m):
        h = m.group(2); r, g, b_ = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        y = round(0.299 * r + 0.587 * g + 0.114 * b_)
        y = 0 if y < 110 else y          # dark colours (navy titles, blue text) -> black
        return f'{m.group(1)}{y:02X}{y:02X}{y:02X}"'
    with zipfile.ZipFile(OUT) as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for it in zin.infolist():
            data = zin.read(it.filename)
            if re.match(r'ppt/(slides|slideLayouts|slideMasters|theme)/[^/]+\.xml$', it.filename):
                txt = data.decode('utf8')
                txt = re.sub(r'(<a:srgbClr val=")([0-9A-Fa-f]{6})"', grey, txt)
                txt = re.sub(r'(lastClr=")([0-9A-Fa-f]{6})"', grey, txt)
                data = txt.encode('utf8')
            zout.writestr(it, data)
    shutil.move(tmp, OUT)
print('saved', OUT)
