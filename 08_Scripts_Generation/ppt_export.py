import win32com.client as w, os, sys, subprocess, time
src = os.path.abspath(sys.argv[1]); pdf = os.path.abspath(sys.argv[2]); png = os.path.abspath(sys.argv[3]); os.makedirs(png, exist_ok=True)
before = {l for l in subprocess.run(["powershell","-Command","(Get-Process POWERPNT -ErrorAction SilentlyContinue).Id"],capture_output=True,text=True).stdout.split()}
app = w.DispatchEx("PowerPoint.Application")
time.sleep(1)
mine = {l for l in subprocess.run(["powershell","-Command","(Get-Process POWERPNT -ErrorAction SilentlyContinue).Id"],capture_output=True,text=True).stdout.split()} - before
print("pid", mine)
try:
    pr = app.Presentations.Open(src, True, False, False)
    pr.SaveAs(pdf, 32)
    if len(sys.argv) > 4:
        pr.Export(png, "PNG", 1280, 720)
    print("slides", pr.Slides.Count); pr.Close()
finally:
    app.Quit()
    for p in mine: subprocess.run(["powershell","-Command",f"Stop-Process -Id {p} -Force -ErrorAction SilentlyContinue"])
