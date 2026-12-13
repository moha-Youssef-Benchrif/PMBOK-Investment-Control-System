"""Exports Excel / CSV des tables principales (le classeur PMIS complet reste le livrable 03_Excel)."""
import io, zipfile
import pandas as pd
from models import dataset as ds
from services import data_service as dsv


def tables(R, scenario):
    i = R["ind"][scenario]
    t = {
        "Synthese": pd.DataFrame([dict(indicateur=k, valeur=v) for k, v in dsv.kpis(R, scenario).items()]),
        "CPM": R["base_cpm"][["id", "name", "phase", "dur", "ES", "EF", "LS", "LF", "TF", "FF", "critical"]],
        "EVM_mensuel": R["curves"],
        "Flux": R["cf"][scenario],
        "Scenarios": pd.DataFrame({s: {k: R["ind"][s][k] for k in ("capex", "wacc", "npv", "irr", "pi", "payback", "dscr_min", "irr_equity")} for s in dsv.SCENARIOS}).T.reset_index(names="scenario"),
        "Risques": R["risks"][["id", "name", "category", "p_inh", "p_res", "score", "score_res", "emv_inh", "emv_res", "strategy", "owner"]],
        "Alertes": dsv.alerts(R)[["id", "domain", "indicator", "value", "warn", "crit", "status", "recommendation"]],
        "Offres": R["suppliers"].reset_index(),
        "Parties_prenantes": R["stake"],
        "Tornado": R["tornado"],
        "Stress": R["stress"],
    }
    return t


def to_excel_bytes(R, scenario) -> bytes:
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as xw:
        for name, df in tables(R, scenario).items():
            df.to_excel(xw, sheet_name=name[:31], index=False)
    return buf.getvalue()


def to_csv_zip(R, scenario) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as z:
        for name, df in tables(R, scenario).items():
            z.writestr(f"{name}.csv", df.to_csv(index=False, sep=";", decimal=","))
    return buf.getvalue()
