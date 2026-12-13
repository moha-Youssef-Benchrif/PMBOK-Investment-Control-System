import io, zipfile, openpyxl
from services import export_service as exs, data_service as dsv


def test_kpis(R):
    k = dsv.kpis(R, "Central"); assert {"npv", "irr", "cpi", "spi", "eac", "p_on_time", "p_npv_neg"} <= set(k)


def test_excel_export(R):
    wb = openpyxl.load_workbook(io.BytesIO(exs.to_excel_bytes(R, "Central")))
    assert {"Synthese", "CPM", "Risques", "Alertes", "Scenarios"} <= set(wb.sheetnames) and wb["CPM"].max_row == 41 and wb["Alertes"].max_row == 19


def test_csv_export(R):
    z = zipfile.ZipFile(io.BytesIO(exs.to_csv_zip(R, "Pessimiste")))
    assert "Alertes.csv" in z.namelist() and z.read("Alertes.csv").decode("utf-8").count("\n") >= 19
