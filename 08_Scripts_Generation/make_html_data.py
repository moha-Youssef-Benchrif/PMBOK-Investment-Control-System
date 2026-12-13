"""Génère les visualisations HTML interactives (Plotly) et les exports CSV (04_Data) depuis le modèle unique."""
import sys, os, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "06_Plotly_Dash"))
import numpy as np, pandas as pd
import plotly.graph_objects as go, plotly.express as px
from models.results import compute_all
from models.config import PMB, CONTINGENCY

R = compute_all()
HTML = os.path.join(ROOT, "05_Visualisations", "HTML"); DATA = os.path.join(ROOT, "04_Data")
os.makedirs(HTML, exist_ok=True); os.makedirs(DATA, exist_ok=True)
PAL = ["#2563EB", "#06B6D4", "#10B981", "#F59E0B", "#8B5CF6", "#EF4444"]
LAY = dict(template="plotly_white", font=dict(family="Inter, Aptos, Segoe UI, Arial", size=13, color="#0B1220"), margin=dict(l=60, r=30, t=70, b=60))
OUT = []


def save(fig, name, title, note):
    fig.update_layout(title=dict(text=f"<b>{title}</b>", x=.01), **LAY)
    fig.write_html(os.path.join(HTML, name + ".html"), include_plotlyjs="directory", full_html=True, config=dict(displaylogo=False))
    OUT.append(dict(file=name + ".html", title=title, note=note))


a = R["acts"].copy()
# 1. Sunburst
a["Projet"] = "Entrepôt 15 000 m²"; a["lot"] = a.id + " " + a.name.str[:28]
f = px.sunburst(a, path=["Projet", "phase", "lot"], values="budget", color="phase", color_discrete_sequence=PAL)
f.update_traces(hovertemplate="%{label}<br>%{value:,.0f} MAD<extra></extra>"); save(f, "i01_sunburst_budget", "Sunburst du budget par phase et lot (MAD)", "Drill-down : cliquer sur une phase.")
# 2. Treemap
f = px.treemap(a, path=["Projet", "cat", "lot"], values="budget", color="k_fc", color_continuous_scale="RdYlGn_r", color_continuous_midpoint=1.0)
save(f, "i02_treemap_budget", "Treemap du budget (couleur = facteur de coût prévisionnel k)", "Rouge = lots dont le coût prévisionnel dépasse le budget.")
# 3. Gantt
g = a.copy(); t0 = pd.Timestamp("2026-01-05")
g["Début"] = t0 + pd.to_timedelta(g.ES_act * 7, "D"); g["Fin"] = t0 + pd.to_timedelta(g.EF_act * 7, "D"); g["Statut"] = np.where(g.critical, "Critique", "Non critique")
f = px.timeline(g, x_start="Début", x_end="Fin", y="lot", color="Statut", color_discrete_map={"Critique": "#EF4444", "Non critique": "#2563EB"}, hover_data={"pct": ":.0%", "TF": True})
f.update_yaxes(autorange="reversed", title=""); f.add_vline(x=t0 + pd.Timedelta(weeks=39), line_dash="dash", line_color="#0B1220"); f.update_layout(height=900)
save(f, "i03_gantt", "Gantt prévisionnel actualisé (chemin critique en rouge)", "Ligne verticale = date d'état (semaine 39).")
# 4. Courbes en S
c = R["curves"]; f = go.Figure()
f.add_scatter(x=c.month, y=c.pv / 1e6, name="PV (baseline)", line=dict(color="#2563EB", width=3))
f.add_scatter(x=c.month[c.ev > 0], y=(c.ev / 1e6)[c.ev > 0], name="EV", line=dict(color="#10B981", width=3))
f.add_scatter(x=c.month[c.ac > 0], y=(c.ac / 1e6)[c.ac > 0], name="AC", line=dict(color="#F59E0B", width=3))
f.update_xaxes(title="Mois"); f.update_yaxes(title="M MAD"); save(f, "i04_courbes_S", "Courbes en S : PV, EV, AC", "Survol pour lire les valeurs mensuelles.")
# 5. Tornado
t = R["tornado"].sort_values("swing"); f = go.Figure()
f.add_bar(y=t.variable, x=(t.npv_low - t.base) / 1e6, base=t.base / 1e6, orientation="h", name="Défavorable", marker_color="#EF4444")
f.add_bar(y=t.variable, x=(t.npv_high - t.base) / 1e6, base=t.base / 1e6, orientation="h", name="Favorable", marker_color="#10B981")
f.update_layout(barmode="overlay"); f.update_xaxes(title="VAN (M MAD)"); save(f, "i05_tornado", "Tornado de sensibilité de la VAN", "Base = VAN centrale ; variations définies dans models/analysis.py.")
# 6. Histogramme Monte Carlo
m = R["mc_df"]; f = go.Figure(); f.add_histogram(x=m.npv / 1e6, nbinsx=70, marker_color="#2563EB", name="VAN")
for q, col in [(10, "#F59E0B"), (50, "#0B1220"), (90, "#10B981")]: f.add_vline(x=np.percentile(m.npv, q) / 1e6, line_dash="dash", line_color=col, annotation_text=f"P{q}")
f.add_vline(x=0, line_color="#EF4444"); f.update_xaxes(title="VAN (M MAD)"); f.update_yaxes(title="Fréquence")
save(f, "i06_monte_carlo_van", f"Monte Carlo : distribution de la VAN (n = {len(m):,}, P(VAN<0) = {(m.npv<0).mean():.1%})".replace(",", " "), "10 000 tirages, graine 20260105, corrélations par copule gaussienne.")
# 7. Matrice de risques (heatmap + points)
r = R["risks"]; f = go.Figure()
for P in range(1, 6):
    for I in range(1, 6):
        s = P * I; f.add_shape(type="rect", x0=I - .5, x1=I + .5, y0=P - .5, y1=P + .5, fillcolor="#FECACA" if s >= 15 else "#FED7AA" if s >= 12 else "#FEF3C7" if s >= 6 else "#D1FAE5", line=dict(color="white", width=2), layer="below")
rr = r.copy(); rr["jx"] = rr.I_score + np.random.default_rng(1).uniform(-.3, .3, len(rr)); rr["jy"] = rr.P_score + np.random.default_rng(2).uniform(-.3, .3, len(rr))
f.add_scatter(x=rr.jx, y=rr.jy, mode="markers+text", text=rr.id, textposition="middle center", marker=dict(size=26, color="#0B1220"), textfont=dict(color="white", size=9), customdata=rr[["name", "owner", "emv_inh"]], hovertemplate="%{customdata[0]}<br>Responsable : %{customdata[1]}<br>EMV : %{customdata[2]:,.0f} MAD<extra></extra>")
f.update_xaxes(title="Impact (1–5)", range=[.5, 5.5], dtick=1); f.update_yaxes(title="Probabilité (1–5)", range=[.5, 5.5], dtick=1); f.update_layout(height=620, showlegend=False)
save(f, "i07_matrice_risques", "Matrice des risques 5×5 (risque inhérent)", "Survol : intitulé, propriétaire, EMV.")
# 8. Surface NPV
gp = R["grid_pv"]; f = go.Figure(go.Surface(x=[float(x) for x in gp.columns], y=[float(x) for x in gp.index], z=gp.values / 1e6, colorscale="RdYlGn"))
f.update_layout(scene=dict(xaxis_title="Prix (×)", yaxis_title="Occupation", zaxis_title="VAN (M MAD)"), height=640)
save(f, "i08_surface_van", "Surface de VAN : prix × occupation", "Faire pivoter la surface avec la souris.")
# 9. Sankey financement
fn = R["fin"]["Central"]; keys = list(fn.keys()) if hasattr(fn, "keys") else []
# 10. Parties prenantes
s = R["stake"]; f = px.scatter(s, x="interest", y="power", size="priority", color="gap", color_continuous_scale=["#10B981", "#F59E0B", "#EF4444"], hover_name="name", text="id", size_max=40)
f.add_hline(y=3.5, line_color="#94A3B8"); f.add_vline(x=3.5, line_color="#94A3B8"); f.update_traces(textposition="middle center"); f.update_xaxes(title="Intérêt", range=[.5, 5.6]); f.update_yaxes(title="Pouvoir", range=[.5, 5.6]); f.update_layout(height=620)
save(f, "i09_parties_prenantes", "Matrice pouvoir / intérêt (couleur = écart d'engagement)", "Taille = priorité.")
# 11. Scénarios
rows = []
for k, v in R["ind"].items(): rows.append(dict(scenario=k, npv=v["npv"] / 1e6, irr=v["irr"] * 100))
d = pd.DataFrame(rows); f = go.Figure(); f.add_bar(x=d.scenario, y=d.npv, marker_color=["#EF4444", "#2563EB", "#10B981"], text=d.npv.round(1), name="VAN (M MAD)")
f.update_yaxes(title="VAN (M MAD)"); save(f, "i10_scenarios", "VAN par scénario", "Pessimiste / central / optimiste.")
json.dump(OUT, open(os.path.join(HTML, "index.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
idx = "<html><meta charset='utf-8'><title>Visualisations interactives</title><body style='font-family:Segoe UI;max-width:820px;margin:40px auto'><h1>Visualisations interactives – PMIS</h1><ul>" + "".join(f"<li><a href='{o['file']}'>{o['title']}</a> – <i>{o['note']}</i></li>" for o in OUT) + "</ul><p>Données fictives à visée pédagogique.</p></body></html>"
open(os.path.join(HTML, "index.html"), "w", encoding="utf-8").write(idx)

# ---------------- CSV ----------------
cols = ["id", "name", "phase", "cat", "wbs", "budget", "dur", "ES", "EF", "TF", "FF", "critical", "preds", "res", "O", "M", "P", "te", "ES_act", "EF_act", "dur_act", "pct", "ev", "ac", "etc_fc"]
R["acts"][cols].to_csv(os.path.join(DATA, "Project_Data.csv"), index=False, encoding="utf-8-sig", sep=";", decimal=",")
R["curves"].to_csv(os.path.join(DATA, "EVM_Curves.csv"), index=False, encoding="utf-8-sig", sep=";", decimal=",")
R["risks"].to_csv(os.path.join(DATA, "Risk_Data.csv"), index=False, encoding="utf-8-sig", sep=";", decimal=",")
R["stake"].to_csv(os.path.join(DATA, "Stakeholder_Data.csv"), index=False, encoding="utf-8-sig", sep=";", decimal=",")
R["suppliers"].to_csv(os.path.join(DATA, "Supplier_Scoring.csv"), encoding="utf-8-sig", sep=";", decimal=",")
fin = []
for scn, tup in R["cf"].items():
    df = tup if isinstance(tup, pd.DataFrame) else tup[0]; df = df.copy(); df.insert(0, "scenario", scn); fin.append(df)
pd.concat(fin).to_csv(os.path.join(DATA, "Financial_Data.csv"), index=False, encoding="utf-8-sig", sep=";", decimal=",")
R["mc_df"].to_csv(os.path.join(DATA, "MonteCarlo_Draws.csv"), index=False, encoding="utf-8-sig", sep=";", decimal=",")
print("HTML:", len(OUT), "CSV:", sorted(os.listdir(DATA)))
