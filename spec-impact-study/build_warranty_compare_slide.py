"""One slide: product vs performance vs capacity warranty, on the EV-study table slide.
Usage: python build_warranty_compare_slide.py base.pptx out.pptx [bw]"""
import sys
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
# keep only the first slide
sldIdLst = prs.slides._sldIdLst
for sid in list(sldIdLst)[1:]:
    prs.part.drop_rel(sid.rId); sldIdLst.remove(sid)
s = prs.slides[0]
drop_old_table(s)
set_title(s, 'Product vs Performance vs Capacity warranty – what to ask the supplier')
d = [['', 'Product warranty', 'Performance warranty', 'Capacity warranty'],
     ['What it covers', 'Defects in materials and workmanship – cells, BMS, PCS, HVAC, fire system, container – repaired or replaced free',
      'How well the system works: AC-AC RTE incl. aux, availability, rated MW for rated duration, response time',
      'How much energy the battery still holds: usable kWh at point of connection, year by year (SOH table)'],
     ['How it is measured', 'Fault / failure event, fixed within a service time', 'Monthly / annual tests and metering at point of connection', 'Annual capacity test – full discharge at rated power at POC'],
     ['What to ask the supplier', ['• Term: DLP + latent defect + comprehensive years', '• Scope incl. cells and bought-out parts', '• Response / repair time, site spares', '• Cell maker\'s warranty assigned to MSIL'],
      ['• RTE value, test method, measurement point', '• Is HVAC / aux included in RTE?', '• Availability % and exclusions', '• LD formula; rated MW at 50 °C'],
      ['• Year-wise table at POC (not DC)', '• Basis: cycles/day, DoD, temperature, C-rate', '• Test method and frequency', '• Remedy: augmentation at supplier cost']],
     ['What it affects', 'Downtime, repair and spares cost, O&M budget', 'Energy losses and charging bill (1 pt RTE ≈ 1% energy); savings lost when unavailable', 'Usable kWh and savings over life, augmentation cost, ₹ per delivered kWh'],
     ['Minimum requirement (MSIL 20 MW)', '10-yr comprehensive (target 12) incl. cells and bought-out parts + latent-defect cover after it', 'RTE ≥85% AC-AC incl. aux, monthly; availability ≥95% (target 97%); rated MW at 50 °C; with LD', '≥70% at year 12 on a year-wise table, at ≥1 cycle/day; shortfall fixed within 90 days'],
     ['India tender reference', 'Tata: 12-yr comprehensive (CATS) + 36-month latent; SECI: DLP 12 m + latent 5 yr', 'Tata: RTE ≥83% monthly, losses at 2× tariff; availability ≥95%/yr, 2% penalty per 1% short', 'Tata: 94% Y1 → 70% Y12, extra banks if short; TGGENCO: 97.5% → 70% Y12'],
     ['Kharkhoda 1 MW today', '1 year', '1 year (RTE 86% claimed)', 'Not provided']]
fills = {(i, 0): LIGHT for i in range(1, len(d))}
fills.update({(5, j): GREEN for j in (1, 2, 3)})
fills.update({(7, j): RED if not BW else 'F2F2F2' for j in (1, 2, 3)})
add_table(s, d, [2.3, 3.57, 3.57, 3.56], row_h=[0.42, 0.78, 0.48, 1.2, 0.6, 0.78, 0.6, 0.38], size=11, hdr_size=13, fills=fills)
set_note(s, 'Product = is it broken?  Performance = does it run efficiently when needed?  Capacity = how much energy does it still hold?')
add_source(s, 'Sources: Spec - Requirement rows 21–23; SPEC SHEET OF PROJECTS.xlsx (Tata Power ENSE-DS-2048, SECI, TGGENCO tenders); Kharkhoda 1 MW Info; BESS_39Spec_Impact study (bess repo).')
set_page(s, 1, 1)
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
