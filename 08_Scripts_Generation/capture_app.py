"""Captures d'écran de l'application Dash (images de docs/img/app_*.png), prises avec Microsoft Edge sans fenêtre.

Prérequis : l'application tourne déjà (cd 06_Plotly_Dash ; python app.py), Microsoft Edge est installé, et  pip install websockets
Usage     : python 08_Scripts_Generation/capture_app.py [port] [modules] [dossier_de_sortie] [sombre]
Exemples  : python 08_Scripts_Generation/capture_app.py 8050 dashboard,alerts
            python 08_Scripts_Generation/capture_app.py 8050 dashboard docs/img sombre   (thème sombre : app_dashboard_sombre.png, app_montecarlo_sombre.png, app_alerts_sombre.png et app_risks_sombre.png)
Le script pilote Edge par le protocole DevTools, attend que les graphiques soient affichés, photographie la page, puis ferme Edge.
"""
import asyncio, base64, json, os, subprocess, sys, tempfile, time, urllib.request
import websockets

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PORT = sys.argv[1] if len(sys.argv) > 1 else "8050"
PAGES = (sys.argv[2] if len(sys.argv) > 2 else "dashboard,evm,schedule,risks,finance,montecarlo,alerts").split(",")
OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(ROOT, "docs", "img")
DARK = len(sys.argv) > 4 and sys.argv[4] == "sombre"
BASE = f"http://127.0.0.1:{PORT}/"
DEBUG_PORT = 9333; W, H = 1500, 1000
EDGES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]
EDGE = next((p for p in EDGES if os.path.exists(p)), None)
READY = ("(document.querySelectorAll('#content .js-plotly-plot').length)+'|'+(document.querySelectorAll('#content table').length)"
         "+'|'+(document.querySelector('#content') ? document.querySelector('#content').innerText.length : 0)")


async def main():
    if not EDGE: sys.exit("Microsoft Edge introuvable.")
    for _ in range(120):                                  # attend que l'application réponde
        try: urllib.request.urlopen(BASE, timeout=3); break
        except Exception: time.sleep(1)
    else: sys.exit(f"L'application ne répond pas sur {BASE}")
    os.makedirs(OUT, exist_ok=True)
    profile = tempfile.mkdtemp(prefix="edge_capture_")
    proc = subprocess.Popen([EDGE, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--remote-debugging-port={DEBUG_PORT}", f"--user-data-dir={profile}",
                             f"--window-size={W},{H}", "--no-first-run", "about:blank"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(40):
            try: tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{DEBUG_PORT}/json")); break
            except Exception: time.sleep(.5)
        ws_url = next(t for t in tabs if t["type"] == "page")["webSocketDebuggerUrl"]
        async with websockets.connect(ws_url, max_size=50_000_000) as ws:
            n = 0
            async def call(method, **params):
                nonlocal n; n += 1; i = n
                await ws.send(json.dumps({"id": i, "method": method, "params": params}))
                while True:
                    m = json.loads(await ws.recv())
                    if m.get("id") == i: return m.get("result", {})
            await call("Emulation.setDeviceMetricsOverride", width=W, height=H, deviceScaleFactor=1, mobile=False)
            for p in PAGES:
                await call("Page.navigate", url=BASE + p)
                ok = False
                for _ in range(80):                       # jusqu'à 40 s pour que le module s'affiche
                    await asyncio.sleep(.5)
                    v = (await call("Runtime.evaluate", expression=READY, returnByValue=True)).get("result", {}).get("value", "0|0|0").split("|")
                    if (int(v[0]) > 0 or int(v[1]) > 0) and int(v[2]) > 200: ok = True; break
                if DARK:                                  # bascule le sélecteur « Thème » sur « Sombre », puis attend le nouvel affichage
                    await call("Runtime.evaluate", expression="document.querySelector('#theme-radio input[value=dark]').click()")
                    await asyncio.sleep(2)
                    for _ in range(40):
                        v = (await call("Runtime.evaluate", expression=READY, returnByValue=True)).get("result", {}).get("value", "0|0|0").split("|")
                        if int(v[0]) > 0 and int(v[2]) > 200: break
                        await asyncio.sleep(.5)
                await asyncio.sleep(3)                    # laisse finir les animations des graphiques
                shot = await call("Page.captureScreenshot", format="png")
                open(os.path.join(OUT, f"app_{p}{'_sombre' if DARK else ''}.png"), "wb").write(base64.b64decode(shot["data"]))
                print(p, "ok" if ok else "délai dépassé : capture prise quand même", flush=True)
    finally:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)    # ne ferme que l'Edge lancé ici


asyncio.run(main())
