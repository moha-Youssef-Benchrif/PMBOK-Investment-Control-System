import os, pytest
from services import excel_import as xim

XL = os.environ.get("PMIS_XLSX", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "03_Excel", "Investment_Control_System.xlsx")))


@pytest.mark.skipif(not os.path.exists(XL), reason="classeur PMIS absent")
def test_workbook_reconciles_with_model(R):
    names = xim.read_pmis(open(XL, "rb").read()); rows, scen = xim.reconcile(names, R)
    assert scen in R["ind"] and len(rows) == len(xim.CHECKS)
    bad = [r for r in rows if r["statut"] != "OK"]
    assert not bad, bad


def test_garbage_file_is_rejected():
    with pytest.raises(Exception):
        xim.read_pmis(b"not an excel file")
