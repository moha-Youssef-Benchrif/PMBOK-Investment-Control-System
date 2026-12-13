"""Import d'un classeur PMIS : lecture des plages nommées (valeurs en cache) et réconciliation avec le modèle Python."""
import io, warnings
import openpyxl

# nom défini Excel -> (libellé, clé de comparaison, tolérance relative)
CHECKS = [("VAN_Sel", "VAN du scénario actif", "npv", 1e-6), ("TRI_Sel", "TRI", "irr", 1e-6), ("IP_Sel", "Indice de profitabilité", "pi", 1e-6), ("WACC_Sel", "WACC appliqué", "wacc", 1e-9),
          ("CAPEX_Sel", "CAPEX du scénario", "capex", 1e-9), ("DSCRmin", "DSCR minimal", "dscr_min", 1e-6),
          ("EV_CPI", "CPI", "CPI", 1e-9), ("EV_SPI", "SPI", "SPI", 1e-9), ("EAC_bu", "EAC ascendant", "EAC_bottom_up", 1e-9), ("T_Base", "Durée CPM (sem.)", "T", 0),
          ("PERT_p78", "P(fin ≤ 78 sem.)", "p_on_time", 1e-9), ("EMV_Inh", "EMV inhérente", "emv_inh", 1e-9), ("EMV_Res", "EMV résiduelle", "emv_res", 1e-9),
          ("MC_pneg", "P(VAN<0) Monte Carlo", "p_npv_neg", 1e-9), ("TauxConf", "Conformité 1er contrôle", "conf", 1e-9), ("Cpk", "Cpk béton", "cpk", 1e-9), ("N_AlertCrit", "Alertes critiques", "n_crit", 0)]


def _single_cell_names(wb):
    out = {}
    for n, dn in wb.defined_names.items():
        try:
            dests = list(dn.destinations)
            if len(dests) != 1: continue
            sh, ref = dests[0]; ref = ref.replace("$", "")
            if ":" in ref or sh not in wb.sheetnames: continue
            out[n] = wb[sh][ref].value
        except Exception:
            continue
    return out


def read_pmis(content: bytes) -> dict:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        wb = openpyxl.load_workbook(io.BytesIO(content), data_only=True, read_only=False)
    return _single_cell_names(wb)


def model_values(R, scenario):
    i, ev = R["ind"][scenario], R["evm"]
    from services import data_service as dsv
    al = dsv.alerts(R)
    return dict(npv=i["npv"], irr=i["irr"], pi=i["pi"], wacc=i["wacc"], capex=i["capex"], dscr_min=i["dscr_min"], CPI=ev["CPI"], SPI=ev["SPI"], EAC_bottom_up=ev["EAC_bottom_up"], T=float(R["T"]),
                p_on_time=R["pert"]["p_on_time"], emv_inh=R["risks"].emv_inh.sum(), emv_res=R["risks"].emv_res.sum(), p_npv_neg=R["mc"]["p_npv_neg"],
                conf=R["conf"].conformes.sum() / R["conf"].inspections.sum(), cpk=R["imr"]["cpk"], n_crit=int((al.status == "CRITIQUE").sum()))


def reconcile(names: dict, R) -> tuple[list[dict], str]:
    """Compare le classeur au modèle pour le scénario inscrit dans le classeur (nom « Scenario »)."""
    scen = names.get("Scenario") if names.get("Scenario") in R["ind"] else "Central"
    mv = model_values(R, scen); rows = []
    for nm, lab, key, tol in CHECKS:
        xv = names.get(nm); pv = mv[key]
        if not isinstance(xv, (int, float)):
            rows.append(dict(nom=nm, indicateur=lab, excel=None, python=pv, ecart_rel=None, statut="ABSENT")); continue
        rel = abs(xv - pv) / max(abs(pv), 1e-12)
        # tolérance de contrôle : max(tol, 1e-6) pour les valeurs issues de solveurs / arrondis de stockage
        rows.append(dict(nom=nm, indicateur=lab, excel=xv, python=pv, ecart_rel=rel, statut="OK" if rel <= max(tol, 1e-6) else "ÉCART"))
    return rows, scen
