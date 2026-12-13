"""Bibliothèque de mise en page PowerPoint (python-pptx) : charte « consulting premium », graphiques natifs modifiables, navigation."""
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData, XyChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION
from PIL import Image

NAVY, BLUE, CYAN, GREEN, ORANGE, RED, WHITE = "0B1220", "2563EB", "06B6D4", "10B981", "F59E0B", "EF4444", "FFFFFF"
GREY, LGREY, MGREY, DGREY = "64748B", "F1F5F9", "CBD5E1", "334155"
PALETTE = [BLUE, CYAN, GREEN, ORANGE, RED, "8B5CF6", "EC4899", "64748B"]
FONT = "Calibri"
SW, SH = 13.333, 7.5


def rgb(h): return RGBColor.from_string(h)


def new_prs():
    p = Presentation(); p.slide_width = Inches(SW); p.slide_height = Inches(SH); return p


def blank(prs, dark=False):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    if dark:
        s.background.fill.solid(); s.background.fill.fore_color.rgb = rgb(NAVY)
    return s


def text(slide, x, y, w, h, txt, size=14, bold=False, color=DGREY, align="l", anchor="t", italic=False, font=FONT, wrap=True):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = wrap
    tf.margin_left = tf.margin_right = Inches(0.05); tf.margin_top = tf.margin_bottom = Inches(0.03)
    tf.vertical_anchor = {"t": MSO_ANCHOR.TOP, "m": MSO_ANCHOR.MIDDLE, "b": MSO_ANCHOR.BOTTOM}[anchor]
    lines = txt if isinstance(txt, list) else [txt]
    for i, ln in enumerate(lines):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        para.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[align]
        r = para.add_run(); r.text = ln; f = r.font; f.size = Pt(size); f.bold = bold; f.italic = italic; f.name = font; f.color.rgb = rgb(color)
    return tb


def rect(slide, x, y, w, h, fill=LGREY, line=None, shape=MSO_SHAPE.RECTANGLE, radius=None):
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.fill.solid(); sh.fill.fore_color.rgb = rgb(fill)
    if line: sh.line.color.rgb = rgb(line); sh.line.width = Pt(0.75)
    else: sh.line.fill.background()
    sh.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE: sh.adjustments[0] = radius
    return sh


def bullets(slide, x, y, w, h, items, size=14, color=DGREY, gap=4, bullet="•"):
    """items : str ou (str, niveau) ; niveau 1 = sous-puce."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)); tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    for i, it in enumerate(items):
        t, lv = (it, 0) if isinstance(it, str) else it
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph(); para.space_after = Pt(gap)
        r = para.add_run(); r.text = (("   – " if lv else bullet + " ") + t); r.font.size = Pt(size - (1 if lv else 0)); r.font.name = FONT; r.font.color.rgb = rgb(color)
    return tb


def header(slide, title, section, num, total=None, sub=None):
    rect(slide, 0, 0, SW, 0.09, fill=BLUE)
    text(slide, 0.5, 0.28, 11.2, 0.75, title, size=26, bold=True, color=NAVY, anchor="m")
    if sub: text(slide, 0.5, 0.98, 11.8, 0.35, sub, size=13, color=GREY, italic=True)
    chip = rect(slide, 11.55, 0.35, 1.3, 0.34, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.5)
    tf = chip.text_frame; tf.margin_left = tf.margin_right = Inches(0.03); p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; r = p.add_run(); r.text = section; r.font.size = Pt(9); r.font.bold = True; r.font.color.rgb = rgb(BLUE); r.font.name = FONT
    chip.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    # pied de page
    rect(slide, 0.5, 7.08, SW - 1.0, 0.01, fill=MGREY)
    text(slide, 0.5, 7.1, 5.0, 0.3, "Pilotage intégré PMBOK® – cas fictif (Tanger) | Données fictives", size=8.5, color=GREY)
    text(slide, SW - 1.4, 7.1, 0.9, 0.3, str(num), size=10, bold=True, color=NAVY, align="r")


def kpi(slide, x, y, w, h, value, label, color=BLUE, sub=None):
    rect(slide, x, y, w, h, fill=LGREY, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
    rect(slide, x, y + 0.12, 0.07, h - 0.24, fill=color)
    text(slide, x + 0.15, y + 0.05, w - 0.2, h * 0.55, value, size=24 if h >= 1.0 else 20, bold=True, color=NAVY, anchor="m")
    text(slide, x + 0.15, y + h * 0.55, w - 0.2, h * 0.4, label, size=10.5, color=GREY, anchor="t")
    if sub: text(slide, x + 0.15, y + h - 0.3, w - 0.2, 0.28, sub, size=9, color=color, bold=True)


def insight(slide, lecture, action, y=6.22, h=0.78):
    """Bandeau bas : lecture chiffrée + action recommandée."""
    rect(slide, 0.5, y, SW - 1.0, h, fill="EFF6FF", line="BFDBFE", shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(y + 0.03), Inches(SW - 1.3), Inches(h - 0.06)); tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; r = p.add_run(); r.text = "Lecture : "; r.font.bold = True; r.font.size = Pt(11.5); r.font.color.rgb = rgb(BLUE); r.font.name = FONT
    r = p.add_run(); r.text = lecture; r.font.size = Pt(11.5); r.font.color.rgb = rgb(DGREY); r.font.name = FONT
    p2 = tf.add_paragraph(); r = p2.add_run(); r.text = "Recommandation : "; r.font.bold = True; r.font.size = Pt(11.5); r.font.color.rgb = rgb(GREEN); r.font.name = FONT
    r = p2.add_run(); r.text = action; r.font.size = Pt(11.5); r.font.color.rgb = rgb(DGREY); r.font.name = FONT


def image(slide, path, x, y, w, h, border=True):
    """Insère l'image centrée dans la boîte (x, y, w, h) en conservant le rapport d'aspect."""
    iw, ih = Image.open(path).size; r = min(w / iw, h / ih); ww, hh = iw * r, ih * r
    pic = slide.shapes.add_picture(path, Inches(x + (w - ww) / 2), Inches(y + (h - hh) / 2), Inches(ww), Inches(hh))
    if border: pic.line.color.rgb = rgb(MGREY); pic.line.width = Pt(0.5)
    return pic


def notes(slide, txt): slide.notes_slide.notes_text_frame.text = txt


def table(slide, x, y, w, h, data, col_w=None, size=10.5, header_fill=NAVY, status_col=None, align=None, bold_first_col=False, zebra=True, row_h=None):
    rows, cols = len(data), len(data[0])
    gs = slide.shapes.add_table(rows, cols, Inches(x), Inches(y), Inches(w), Inches(h)); t = gs.table
    tblPr = gs._element.graphic.graphicData.tbl.tblPr; tblPr.set("bandRow", "0"); tblPr.set("firstRow", "0")
    if col_w:
        tot = sum(col_w)
        for j, cw in enumerate(col_w): t.columns[j].width = Inches(w * cw / tot)
    for i in range(rows):
        if row_h: t.rows[i].height = Inches(row_h)
        for j in range(cols):
            c = t.cell(i, j); v = data[i][j]; c.text = ""; tf = c.text_frame; tf.word_wrap = True
            c.margin_left = c.margin_right = Inches(0.06); c.margin_top = c.margin_bottom = Inches(0.025); c.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = tf.paragraphs[0]; r = p.add_run(); r.text = str(v); r.font.size = Pt(size); r.font.name = FONT
            a = (align[j] if align else "l"); p.alignment = {"l": PP_ALIGN.LEFT, "c": PP_ALIGN.CENTER, "r": PP_ALIGN.RIGHT}[a]
            c.fill.solid()
            if i == 0:
                c.fill.fore_color.rgb = rgb(header_fill); r.font.bold = True; r.font.color.rgb = rgb(WHITE); p.alignment = PP_ALIGN.CENTER
            else:
                c.fill.fore_color.rgb = rgb(LGREY if (zebra and i % 2 == 0) else WHITE); r.font.color.rgb = rgb(DGREY)
                if bold_first_col and j == 0: r.font.bold = True
                if status_col is not None and j == status_col:
                    col = {"CRITIQUE": RED, "ATTENTION": ORANGE, "OK": GREEN, "Critique": RED, "Majeure": ORANGE, "Moyenne": "EAB308", "Mineure": GREEN, "Exact": GREEN, "Erroné": RED}.get(str(v))
                    if col: c.fill.fore_color.rgb = rgb(col); r.font.color.rgb = rgb(WHITE); r.font.bold = True; p.alignment = PP_ALIGN.CENTER
    return t


def _style_axis(ax, size=10, fmt=None, grid=False, color=GREY):
    ax.tick_labels.font.size = Pt(size); ax.tick_labels.font.color.rgb = rgb(color); ax.tick_labels.font.name = FONT
    ax.format.line.color.rgb = rgb(MGREY)
    if fmt: ax.tick_labels.number_format = fmt; ax.tick_labels.number_format_is_linked = False
    ax.has_major_gridlines = grid
    if grid: ax.major_gridlines.format.line.color.rgb = rgb("E2E8F0"); ax.major_gridlines.format.line.width = Pt(0.5)


def chart(slide, kind, x, y, w, h, cats, series, colors=None, title=None, fmt=None, legend=True, labels=False, label_fmt=None, gap=60, overlap=None, size=10, ytitle=None, xfmt=None, vmin=None, vmax=None, smooth=False, markers=True):
    """kind : col | bar | colstack | barstack | line | pie | doughnut | area. series : dict nom -> liste de valeurs."""
    cd = CategoryChartData(); cd.categories = list(cats)
    for n, v in series.items(): cd.add_series(n, [None if (z is None or z != z) else float(z) for z in v])
    ct = {"col": XL_CHART_TYPE.COLUMN_CLUSTERED, "bar": XL_CHART_TYPE.BAR_CLUSTERED, "colstack": XL_CHART_TYPE.COLUMN_STACKED, "barstack": XL_CHART_TYPE.BAR_STACKED,
          "line": XL_CHART_TYPE.LINE_MARKERS if markers else XL_CHART_TYPE.LINE, "pie": XL_CHART_TYPE.PIE, "doughnut": XL_CHART_TYPE.DOUGHNUT, "area": XL_CHART_TYPE.AREA}[kind]
    gf = slide.shapes.add_chart(ct, Inches(x), Inches(y), Inches(w), Inches(h), cd); ch = gf.chart
    ch.font.size = Pt(size); ch.font.name = FONT
    ch.has_title = bool(title)
    if title:
        ch.chart_title.text_frame.text = title; r = ch.chart_title.text_frame.paragraphs[0].runs[0]; r.font.size = Pt(12); r.font.bold = True; r.font.color.rgb = rgb(NAVY); r.font.name = FONT
    ch.has_legend = legend
    if legend: ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False; ch.legend.font.size = Pt(size)
    colors = colors or PALETTE
    if kind in ("pie", "doughnut"):
        pl = ch.plots[0]; pl.has_data_labels = True; dl = pl.data_labels; dl.number_format = label_fmt or "0%"; dl.number_format_is_linked = False; dl.font.size = Pt(size); dl.font.color.rgb = rgb(WHITE); dl.font.bold = True
        if kind == "pie": dl.position = XL_LABEL_POSITION.CENTER
        for i, pt in enumerate(cats):
            p_ = pl.series[0].points[i]; p_.format.fill.solid(); p_.format.fill.fore_color.rgb = rgb(colors[i % len(colors)])
        return ch
    ch.category_axis.has_major_gridlines = False; _style_axis(ch.category_axis, size, xfmt); _style_axis(ch.value_axis, size, fmt, grid=True)
    if any((z is not None and z == z and z < 0) for v in series.values() for z in v): ch.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    if vmin is not None: ch.value_axis.minimum_scale = vmin
    if vmax is not None: ch.value_axis.maximum_scale = vmax
    if ytitle:
        ch.value_axis.has_title = True; ch.value_axis.axis_title.text_frame.text = ytitle; rr = ch.value_axis.axis_title.text_frame.paragraphs[0].runs[0]; rr.font.size = Pt(size); rr.font.color.rgb = rgb(GREY); rr.font.bold = False
    pl = ch.plots[0]
    if kind in ("col", "bar", "colstack", "barstack"): pl.gap_width = gap; (setattr(pl, "overlap", overlap) if overlap is not None else (setattr(pl, "overlap", 100) if "stack" in kind else None))
    for i, s in enumerate(pl.series):
        col = rgb(colors[i % len(colors)])
        if kind in ("line",):
            s.format.line.color.rgb = col; s.format.line.width = Pt(2.5); s.smooth = smooth
            if markers: s.marker.format.fill.solid(); s.marker.format.fill.fore_color.rgb = col; s.marker.size = 6; s.marker.format.line.color.rgb = col
        else: s.format.fill.solid(); s.format.fill.fore_color.rgb = col; s.invert_if_negative = False
    if labels:
        pl.has_data_labels = True; dl = pl.data_labels; dl.font.size = Pt(size - 1); dl.font.color.rgb = rgb(DGREY)
        if label_fmt: dl.number_format = label_fmt; dl.number_format_is_linked = False
        if kind in ("col", "bar"): dl.position = XL_LABEL_POSITION.OUTSIDE_END
    return ch


def scatter(slide, x, y, w, h, series, colors=None, title=None, xtitle=None, ytitle=None, size=10, xmin=None, xmax=None, ymin=None, ymax=None, labels=None, legend=True, fmtx=None, fmty=None, line=False):
    """series : dict nom -> liste de (x, y) ; labels : dict nom -> liste d'étiquettes par point."""
    cd = XyChartData()
    for n, pts in series.items():
        s = cd.add_series(n)
        for a, b in pts: s.add_data_point(float(a), float(b))
    gf = slide.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES if line else XL_CHART_TYPE.XY_SCATTER, Inches(x), Inches(y), Inches(w), Inches(h), cd); ch = gf.chart
    ch.font.size = Pt(size); ch.font.name = FONT; ch.has_title = bool(title)
    if title:
        ch.chart_title.text_frame.text = title; r = ch.chart_title.text_frame.paragraphs[0].runs[0]; r.font.size = Pt(12); r.font.bold = True; r.font.color.rgb = rgb(NAVY)
    ch.has_legend = legend
    if legend: ch.legend.position = XL_LEGEND_POSITION.BOTTOM; ch.legend.include_in_layout = False
    _style_axis(ch.category_axis, size, fmtx, grid=True); _style_axis(ch.value_axis, size, fmty, grid=True)
    for ax, t_, lo, hi in ((ch.category_axis, xtitle, xmin, xmax), (ch.value_axis, ytitle, ymin, ymax)):
        if lo is not None: ax.minimum_scale = lo
        if hi is not None: ax.maximum_scale = hi
        if t_: ax.has_title = True; ax.axis_title.text_frame.text = t_; rr = ax.axis_title.text_frame.paragraphs[0].runs[0]; rr.font.size = Pt(size); rr.font.bold = False; rr.font.color.rgb = rgb(GREY)
    colors = colors or PALETTE
    for i, s in enumerate(ch.plots[0].series):
        col = rgb(colors[i % len(colors)])
        if not line: s.format.line.fill.background()
        else: s.format.line.color.rgb = col; s.format.line.width = Pt(2.25)
        s.marker.style = 8; s.marker.size = 9; s.marker.format.fill.solid(); s.marker.format.fill.fore_color.rgb = col; s.marker.format.line.color.rgb = col
        nm = list(series.keys())[i]
        if labels and nm in labels:
            for k, lab in enumerate(labels[nm]):
                dl = s.points[k].data_label; dl.position = XL_LABEL_POSITION.RIGHT; tf = dl.text_frame; tf.text = lab; tf.paragraphs[0].runs[0].font.size = Pt(size - 1); tf.paragraphs[0].runs[0].font.color.rgb = rgb(DGREY)
    return ch


def link(shape, target_slide): shape.click_action.target_slide = target_slide
