"""Aides python-docx : styles, titres, légendes à champs SEQ, équations OMML (texte linéaire), tableaux, figures, champs TOC."""
import copy, os
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn, nsdecls
from docx.oxml import parse_xml, OxmlElement
from PIL import Image

NAVY, BLUE, GREY = RGBColor(0x0B, 0x12, 0x20), RGBColor(0x25, 0x63, 0xEB), RGBColor(0x64, 0x74, 0x8B)
FONT = "Calibri"


def new_doc():
    d = Document()
    s = d.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.4); s.top_margin = Cm(2.3); s.bottom_margin = Cm(2.2)
    st = d.styles
    n = st["Normal"]; n.font.name = FONT; n.font.size = Pt(11); n.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    n.paragraph_format.space_after = Pt(6); n.paragraph_format.line_spacing = 1.12
    for name, size, col, before, after in (("Heading 1", 20, NAVY, 0, 14), ("Heading 2", 15, BLUE, 14, 6), ("Heading 3", 12.5, NAVY, 10, 4)):
        h = st[name]; h.font.name = FONT; h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = col
        h.element.rPr.rFonts.set(qn("w:eastAsia"), FONT); h.element.rPr.rFonts.set(qn("w:ascii"), FONT); h.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
        h.paragraph_format.space_before = Pt(before); h.paragraph_format.space_after = Pt(after); h.paragraph_format.keep_with_next = True
    c = st["Caption"]; c.font.name = FONT; c.font.size = Pt(9.5); c.font.bold = True; c.font.italic = False; c.font.color.rgb = NAVY; c.paragraph_format.space_after = Pt(8); c.paragraph_format.keep_with_next = False
    for nm in ("List Bullet", "List Number"):
        st[nm].font.name = FONT; st[nm].font.size = Pt(11); st[nm].paragraph_format.space_after = Pt(3)
    return d


def _fld(run, instr):
    for t, txt in (("begin", None), (None, instr), ("separate", None), ("text", "1"), ("end", None)):
        if t in ("begin", "separate", "end"):
            e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), t); run._r.append(e)
        elif t == "text":
            e = OxmlElement("w:t"); e.text = txt; run._r.append(e)
        else:
            e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; run._r.append(e)


def field(par, instr, bold=False, size=None):
    r = par.add_run(); r.bold = bold
    if size: r.font.size = Pt(size)
    _fld(r, instr); return r


def h(d, text, lvl=1, page_break=False):
    if page_break: d.add_page_break()
    return d.add_heading(text, level=lvl)


def p(d, text="", bold=False, italic=False, size=None, color=None, align=None, style=None, after=None, keep=False):
    par = d.add_paragraph(style=style)
    if text: _runs(par, text, bold, italic, size, color)
    if align == "c": par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "j": par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    elif align == "r": par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    if after is not None: par.paragraph_format.space_after = Pt(after)
    if keep: par.paragraph_format.keep_with_next = True
    return par


def _runs(par, text, bold=False, italic=False, size=None, color=None):
    """Gère **gras** et *italique* dans le texte."""
    for i, t in enumerate(text.split("**")):
        for k, u in enumerate(t.split("*")):
            if not u: continue
            r = par.add_run(u); r.bold = bold or (i % 2 == 1); r.italic = italic or (k % 2 == 1)
            if size: r.font.size = Pt(size)
            if color: r.font.color.rgb = color


def para(d, text):
    x = p(d, text, align="j"); return x


def bl(d, items, style="List Bullet"):
    for it in items:
        par = d.add_paragraph(style=style); _runs(par, it); par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def callout(d, title, text, fill="EFF6FF", border="2563EB", keep=False):
    t = d.add_table(rows=1, cols=1); t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0); c.text = ""
    t.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    tcPr = c._tc.get_or_add_tcPr(); tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill}"/>'))
    tcPr.append(parse_xml(f'<w:tcBorders {nsdecls("w")}><w:left w:val="single" w:sz="24" w:color="{border}"/></w:tcBorders>'))
    par = c.paragraphs[0]; r = par.add_run(title + " "); r.bold = True; r.font.color.rgb = BLUE; r.font.size = Pt(10.5)
    _runs(par, text, size=10.5); par.paragraph_format.space_after = Pt(2); par.paragraph_format.keep_with_next = keep
    sp = d.add_paragraph(); sp.paragraph_format.space_after = Pt(2); sp.paragraph_format.keep_with_next = keep


def caption(d, label, text):
    par = d.add_paragraph(style="Caption"); r = par.add_run(f"{label} "); field(par, f"SEQ {label} \\* ARABIC", bold=True); par.add_run(f" – {text}")
    par.paragraph_format.keep_with_next = True
    return par


def figure(d, path, cap, width_cm=15.8, src=None):
    iw, ih = Image.open(path).size; w = width_cm; hh = w * ih / iw
    if hh > 15.5: w = 15.5 * iw / ih
    par = d.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER; par.paragraph_format.keep_with_next = True; par.paragraph_format.space_after = Pt(2)
    par.add_run().add_picture(path, width=Cm(w))
    c = caption(d, "Figure", cap); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if src:
        q = p(d, src, italic=True, size=8.5, color=GREY, align="c", after=8)


def eq(d, omml_text, num):
    """Équation OMML (math zone, texte linéaire) centrée avec numéro à droite."""
    par = d.add_paragraph(); pf = par.paragraph_format; pf.space_before = Pt(4); pf.space_after = Pt(6)
    pf.tab_stops.add_tab_stop(Cm(8.1), WD_TAB_ALIGNMENT.CENTER); pf.tab_stops.add_tab_stop(Cm(16.2), WD_TAB_ALIGNMENT.RIGHT)
    par.add_run("\t")
    m = parse_xml(f'<m:oMath xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math" {nsdecls("w")}>{_omml(omml_text)}</m:oMath>')
    par._p.append(m); r = par.add_run(f"\t({num})"); return par


def _esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


import re as _re
_FONT_M = '<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr>'


def _mrun(text, plain=False):
    if not text: return ""
    sty = '<m:rPr><m:sty m:val="p"/></m:rPr>' if plain else ""
    return f'<m:r>{sty}{_FONT_M}<m:t xml:space="preserve">{_esc(text)}</m:t></m:r>'


def _mruns(text):
    """Mots de 2 lettres ou plus (max, VAN, WACC…) en romain droit, symboles isolés en italique."""
    out = []; pos = 0
    for m in _re.finditer(r"[A-Za-zÀ-ÿ]{2,}", text):
        out.append(_mrun(text[pos:m.start()])); out.append(_mrun(m.group(0), True)); pos = m.end()
    out.append(_mrun(text[pos:])); return "".join(out)


def _omml(s):
    """Convertit une formule linéaire (x_i, x_{ij}, x^{n}) en OMML avec vrais indices et exposants."""
    out = []; text = ""; i = 0
    while i < len(s):
        c = s[i]
        if c in "_^" and text:
            m = _re.search(r"[^\W_]+$|\S$", text)
            base = m.group(0); out.append(_mruns(text[:m.start()])); text = ""
            i += 1
            if i < len(s) and s[i] == "{":
                depth = 0; j = i
                while j < len(s):
                    depth += (s[j] == "{") - (s[j] == "}")
                    if depth == 0: break
                    j += 1
                arg = s[i + 1:j]; i = j + 1
            else:
                m2 = _re.match(r"[^\W_]+|.", s[i:]); arg = m2.group(0); i += len(arg)
            tag, key = ("sSub", "sub") if c == "_" else ("sSup", "sup")
            out.append(f"<m:{tag}><m:e>{_mruns(base)}</m:e><m:{key}>{_omml(arg)}</m:{key}></m:{tag}>")
        else:
            text += c; i += 1
    out.append(_mruns(text)); return "".join(out)


def shade(cell, hexfill):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{hexfill}"/>'))


def table(d, data, cap=None, widths=None, size=9, align=None, header=True, status_col=None, zebra=True, bold_first=False):
    if cap: caption(d, "Tableau", cap)
    rows, cols = len(data), len(data[0])
    t = d.add_table(rows=rows, cols=cols); t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.style = "Table Grid"; t.autofit = False
    tblPr = t._tbl.tblPr; tblPr.append(parse_xml(f'<w:tblBorders {nsdecls("w")}>' + "".join(f'<w:{b} w:val="single" w:sz="4" w:color="CBD5E1"/>' for b in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>"))
    tot = sum(widths) if widths else cols; usable = 16.2
    colw = [usable * (widths[j] if widths else 1) / tot for j in range(cols)]
    for j in range(cols): t.columns[j].width = Cm(colw[j])
    colors = {"CRITIQUE": "EF4444", "ATTENTION": "F59E0B", "OK": "10B981", "Critique": "EF4444", "Majeure": "F59E0B", "Moyenne": "EAB308", "Mineure": "10B981", "Exact": "10B981", "Erroné": "EF4444"}
    for i in range(rows):
        row = t.rows[i]
        if i == 0 and header:
            trPr = row._tr.get_or_add_trPr(); trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
        trPr = row._tr.get_or_add_trPr(); trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for j in range(cols):
            c = row.cells[j]; c.width = Cm(colw[j]); c.text = ""
            par = c.paragraphs[0]; par.paragraph_format.space_after = Pt(1); par.paragraph_format.space_before = Pt(1); par.paragraph_format.line_spacing = 1.0
            val = str(data[i][j]); r = par.add_run(val); r.font.size = Pt(size)
            a = (align[j] if align else "l"); par.alignment = {"l": WD_ALIGN_PARAGRAPH.LEFT, "c": WD_ALIGN_PARAGRAPH.CENTER, "r": WD_ALIGN_PARAGRAPH.RIGHT}[a]
            if i == 0 and header:
                shade(c, "0B1220"); r.bold = True; r.font.color.rgb = RGBColor(255, 255, 255); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            else:
                if zebra and i % 2 == 0: shade(c, "F1F5F9")
                if bold_first and j == 0: r.bold = True
                if status_col is not None and j == status_col and val in colors:
                    shade(c, colors[val]); r.bold = True; r.font.color.rgb = RGBColor(255, 255, 255); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    sp = d.add_paragraph(); sp.paragraph_format.space_after = Pt(4)
    return t


def toc(d, instr, hint):
    par = d.add_paragraph(); r = par.add_run(); _fld(r, instr)
    return par


def footer_pages(sec, text):
    f = sec.footer; f.is_linked_to_previous = False; par = f.paragraphs[0]; par.text = ""
    par.paragraph_format.tab_stops.add_tab_stop(Cm(16.2), WD_TAB_ALIGNMENT.RIGHT)
    r = par.add_run(text + "\t"); r.font.size = Pt(8.5); r.font.color.rgb = GREY
    field(par, "PAGE", size=9)
    hd = sec.header; hd.is_linked_to_previous = False; hp = hd.paragraphs[0]; hp.text = ""
    r = hp.add_run("Pilotage intégré et optimisation de la performance d'un projet d'investissement – PMBOK®"); r.font.size = Pt(8.5); r.font.color.rgb = GREY
    pPr = hp._p.get_or_add_pPr(); pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="4" w:space="1" w:color="CBD5E1"/></w:pBdr>'))
