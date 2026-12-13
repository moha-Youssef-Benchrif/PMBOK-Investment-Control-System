"""Noyau du générateur Excel : formats, helpers, constructeur de formule de VAN en forme fermée (identique à models.finance)."""
import xlsxwriter
from xlsxwriter.utility import xl_rowcol_to_cell as rc, xl_col_to_name as cn

NAVY, BLUE, CYAN, GREEN, ORANGE, RED = "#0B1220", "#2563EB", "#06B6D4", "#10B981", "#F59E0B", "#EF4444"
LGREY, MGREY = "#F1F5F9", "#CBD5E1"


class Book:
    def __init__(self, path):
        self.wb = xlsxwriter.Workbook(path, {"use_future_functions": True, "nan_inf_to_errors": True})
        self.wb.set_calc_mode("auto")
        self._f = {}
        self.sheets = {}
        self.nav = []          # (sheet, title)
        self.names = []        # (nom, ref)
        self.home = None

    def f(self, **kw):
        key = tuple(sorted(kw.items()))
        if key not in self._f:
            base = dict(font_name="Calibri", font_size=10, valign="vcenter")
            base.update(kw); self._f[key] = self.wb.add_format(base)
        return self._f[key]

    # formats usuels
    def F(self, kind, nf=None, **kw):
        d = dict(
            title=dict(bold=True, font_size=18, font_color="white", bg_color=NAVY),
            sub=dict(italic=True, font_color="#64748B"),
            h=dict(bold=True, font_color="white", bg_color=NAVY, border=1, border_color=MGREY, text_wrap=True, align="center"),
            h2=dict(bold=True, font_color="white", bg_color=BLUE, border=1, border_color=MGREY, text_wrap=True, align="center"),
            sec=dict(bold=True, font_size=12, font_color=BLUE, bottom=2, bottom_color=BLUE),
            inp=dict(font_color="#0000FF", bg_color="#FFF9DB", border=1, border_color=MGREY, locked=False),
            calc=dict(border=1, border_color=MGREY),
            link=dict(font_color="#047857", border=1, border_color=MGREY),
            txt=dict(border=1, border_color=MGREY, text_wrap=True),
            lbl=dict(bold=True),
            note=dict(italic=True, font_color="#64748B", text_wrap=True),
            good=dict(bg_color="#D1FAE5", font_color="#065F46", border=1, border_color=MGREY),
            kpi=dict(bold=True, font_size=20, font_color=NAVY, align="center", bg_color=LGREY, border=1, border_color=MGREY),
            kpil=dict(font_size=9, font_color="#64748B", align="center", bg_color=LGREY, border=1, border_color=MGREY, text_wrap=True),
        )[kind].copy()
        d.update(kw)
        if nf: d["num_format"] = nf
        return self.f(**d)

    def sheet(self, name, title, subtitle="", color=BLUE, widths=None, nav=True):
        ws = self.wb.add_worksheet(name); self.sheets[name] = ws
        ws.hide_gridlines(2); ws.set_tab_color(color); ws.set_zoom(90)
        ws.set_row(0, 30)
        ws.merge_range(0, 0, 0, 14, "  " + title, self.F("title"))
        ws.write(1, 0, subtitle, self.F("sub"))
        if name != "Accueil": ws.write_url(1, 12, "internal:'Accueil'!A1", self.f(font_color=BLUE, underline=1), "← Accueil")
        if widths:
            for i, w in enumerate(widths): ws.set_column(i, i, w)
        if nav: self.nav.append((name, title))
        return ws

    def name(self, nm, ref): self.names.append((nm, ref)); self.wb.define_name(nm, "=" + ref)


def A(sheet, r, c, absolute=True):
    """Référence 'Feuille'!$C$5 à partir de coordonnées 0-based."""
    return f"'{sheet}'!{rc(r, c, True, True)}" if absolute else f"'{sheet}'!{rc(r, c)}"


def npv_formula(capex, delay, pm, vm, om, r, rv):
    """VAN (MAD) en forme fermée – transcription Excel de models.finance.npv_closed. Les arguments sont des expressions Excel."""
    tc = f"ROUND(365*(DureeMois+{delay})/12,0)/365"
    cap = f"-({capex})*SUMPRODUCT(Wm,(1+{r})^(-Tm))"
    ops = (f"SUMPRODUCT(({pm})*({vm})*OpR*(1-TauxIS)-({om})*(OpF+({vm})*OpV)*(1-TauxIS)+TauxIS*({capex})*TxAmort-BFRpct*({pm})*({vm})*OpDR,"
           f"(1+{r})^(-({tc}+OpK)))")
    vr = f"({rv})*VRpct*PartBat*({capex})"
    term = f"(BFRpct*({pm})*({vm})*INDEX(OpR,10)+{vr}-TauxIS*({vr}-VNCpct*PartBat*({capex})))*(1+{r})^(-({tc}+10))"
    return f"{cap}+{ops}+{term}"
