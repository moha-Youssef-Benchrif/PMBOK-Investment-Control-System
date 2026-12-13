import win32com.client as w, os, sys, subprocess, time
src = os.path.abspath(sys.argv[1]); pdf = os.path.abspath(sys.argv[2])
def pids(): return {l for l in subprocess.run(["powershell","-Command","(Get-Process WINWORD -ErrorAction SilentlyContinue).Id"],capture_output=True,text=True).stdout.split()}
before = pids(); app = w.DispatchEx("Word.Application"); app.Visible = False; app.DisplayAlerts = 0; time.sleep(1); mine = pids() - before; print("pid", mine)
try:
    doc = app.Documents.Open(src)
    doc.Repaginate()
    for i in range(2):
        doc.Fields.Update()
        for t in doc.TablesOfContents: t.Update()
        for t in doc.TablesOfFigures: t.Update()
    doc.Repaginate()
    print("pages", doc.ComputeStatistics(2), "words", doc.ComputeStatistics(0), "figures", doc.InlineShapes.Count, "tables", doc.Tables.Count, "toc", doc.TablesOfContents.Count, "tof", doc.TablesOfFigures.Count)
    doc.Save(); doc.ExportAsFixedFormat(pdf, 17); doc.Close(False)
finally:
    app.Quit()
    for p in mine: subprocess.run(["powershell","-Command",f"Stop-Process -Id {p} -Force -ErrorAction SilentlyContinue"])
