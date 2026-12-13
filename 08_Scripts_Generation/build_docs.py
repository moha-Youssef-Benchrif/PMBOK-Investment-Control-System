"""Génère les trois documents de 07_Documentation (guide utilisateur, documentation technique, rapport de validation)."""
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "06_Plotly_Dash"))
import rcache
from docx_lib import *
from models import rules as RL

ROOT = rcache.ROOT; DOC = os.path.join(ROOT, "07_Documentation"); R = rcache.load(); C = R["ind"]["Central"]
AL = RL.evaluate(R); ncrit = int((AL.status == "CRITIQUE").sum())
com = json.load(open(os.path.join(DOC, "test_scenarios_excel_com.json"), encoding="utf-8"))
maxrel = max(abs(v["excel"][k] - v["python"][k]) / max(abs(v["python"][k]), 1e-12) for v in com.values() for k in ("van", "tri", "wacc", "ip", "dscr", "eq"))
M = lambda x, d=2: f"{x / 1e6:,.{d}f}".replace(",", " ").replace(".", ",")


def start(title, sub):
    d = new_doc()
    for _ in range(6): d.add_paragraph()
    p(d, title, bold=True, size=26, color=NAVY); p(d, sub, size=14, color=BLUE)
    p(d, "Cas fictif : entrepôt logistique de 15 000 m² à Tanger – données fictives à visée pédagogique", italic=True, color=GREY)
    p(d, "Auteur : Mohamed Youssef Benchrif – Encadrant : Pr. Rachid EL FELLAHI", color=GREY); d.add_page_break()
    return d


def finish(d, name):
    footer_pages(d.sections[0], name); out = os.path.join(DOC, name + ".docx"); d.save(out); print("OK", out)


# ------------------------------------------------------------------ 1. GUIDE UTILISATEUR
d = start("Guide utilisateur", "Investment Control System – classeur Excel PMIS, application Dash, livrables")
h(d, "1. Vue d'ensemble", 1)
para(d, "Le projet est livré sous la forme de huit dossiers cohérents entre eux : tous les chiffres proviennent d'un **noyau de calcul unique** (paquet Python models) dont les résultats sont reproduits à l'identique dans le classeur Excel, la présentation, le rapport et l'application Dash.")
table(d, [["Dossier", "Contenu", "Usage"], ["01_Presentation", "Presentation_PMBOK.pptx / .pdf – 40 diapositives, graphiques natifs modifiables, notes de l'orateur", "Soutenance (≈ 30 min)"], ["02_Rapport", "Rapport_PMBOK.docx / .pdf – 66 pages, 5 chapitres, 49 figures, bibliographie APA 7", "Lecture, évaluation"],
         ["03_Excel", "Investment_Control_System.xlsx – 32 feuilles, formules natives, 216 noms définis", "Pilotage, simulation"], ["04_Data", "7 fichiers CSV (projet, EVM, finance, risques, parties prenantes, offres, tirages Monte Carlo)", "Réutilisation des données"],
         ["05_Visualisations", "49 figures en PNG et SVG, 10 graphiques Plotly interactifs (HTML), catalogue JSON", "Illustration, exploration"], ["06_Plotly_Dash", "Application Dash à 16 modules, tests pytest, README", "Pilotage interactif"], ["07_Documentation", "Guide utilisateur, documentation technique, rapport de validation", "Mode d'emploi, preuves"], ["08_Scripts_Generation", "Scripts Python qui régénèrent graphiques, classeur, présentation, rapport et animations du README", "Reproductibilité"]],
      cap="Contenu du dossier livré", widths=[2.2, 6, 2.4], size=9)
callout(d, "Données fictives.", "Aucune donnée n'est réelle. Les hypothèses (loyers, coûts unitaires, taux, probabilités des risques, offres des fournisseurs) sont des valeurs pédagogiques plausibles, modifiables dans la feuille Hypotheses.")

h(d, "2. Classeur Excel PMIS", 1)
h(d, "2.1 Navigation", 2)
para(d, "Le classeur contient 32 feuilles. Commencer par **Accueil** (tableau de bord exécutif et sélecteur de scénario), puis **Guide** (mode d'emploi intégré). L'ordre logique suit les dix domaines du PMBOK : Hypotheses → Charte → WBS_CBS → Echeancier → Ressources → EVM → Flux_Tresorerie → Financement → Scenarios → Sensibilite → Monte_Carlo → Risques → Approvisionnements → Qualite → Parties_Prenantes → Communication → Registres → Alertes → KPI → 4 tableaux de bord → Audit_Initial → Controles → Dictionnaire.")
h(d, "2.2 Code couleur et saisie", 2)
bl(d, ["**Cellules jaunes** : saisies modifiables (hypothèses, seuils, poids, avancement mensuel).", "**Cellules blanches** : formules, à ne pas écraser.", "Les feuilles de restitution sont protégées **sans mot de passe** (Révision > Ôter la protection) ; seules les cellules de saisie restent modifiables.", "Les listes déroulantes (scénario, statuts, stratégies de réponse aux risques) sont des validations de données."])
h(d, "2.3 Changer de scénario", 2)
para(d, "Dans **Accueil**, cellule B4, choisir **Pessimiste**, **Central** ou **Optimiste** : le CAPEX, les loyers, le taux d'occupation, le coût de la dette, le WACC et tous les indicateurs financiers se recalculent. Vérification effectuée dans Excel : VAN centrale +8 962 606 MAD, optimiste +29 682 296 MAD, pessimiste −30 254 537 MAD.")
h(d, "2.4 Contrôles d'intégrité", 2)
para(d, "La feuille **Controles** exécute 16 vérifications (somme des poids = 100 %, BAC = somme du WBS, cohérence CPM, bouclage de trésorerie, VAN détaillée = VAN en forme fermée, etc.). Le nom défini **CheckGlobal** (affiché sur Accueil) renvoie « Tous les contrôles d'intégrité sont OK » ; en cas d'écart, la feuille indique la ligne en défaut.")
h(d, "2.5 Ce qui n'est pas dans le classeur", 2)
bl(d, ["Les 10 000 tirages de Monte Carlo sont **générés par Python** (graine 20260105) et collés comme valeurs ; la VAN de chaque ligne et les statistiques (moyennes, quantiles, probabilités) sont, elles, recalculées par des formules Excel.", "Le nivellement des ressources (CP-SAT) et le crashing (programmation linéaire) sont calculés en Python ; leurs résultats sont affichés mais pas recalculés par Excel.", "Solveur et Valeur cible : procédures décrites dans la feuille Guide, à lancer manuellement.", "Pas de macro VBA, de Power Query ni de Power Pivot : le classeur fonctionne sans macro.", "Une cellule d'affichage utilise XLOOKUP (Microsoft 365)."])

h(d, "3. Application Dash", 1)
para(d, "Installation et lancement (Python 3.11 ou supérieur) :")
p(d, "cd 06_Plotly_Dash\npython -m pip install -r requirements.txt\npython app.py", size=10, style=None)
para(d, "puis ouvrir http://127.0.0.1:8050. Le premier démarrage recalcule l'ensemble du modèle (une à deux minutes) ; un cache R.pkl accélère les suivants.")
table(d, [["Élément", "Fonction"], ["Menu latéral", "16 modules : tableau de bord, audit initial, intégration, périmètre, échéancier, ressources, coûts-EVM, qualité, communications, risques, approvisionnements, parties prenantes, finance, sensibilité & stress, Monte Carlo, alertes"], ["Scénario", "Pessimiste / Central / Optimiste (indicateurs financiers et tableau de bord)"], ["Thème", "Clair / sombre"],
         ["Exporter Excel / CSV", "Tables principales du scénario courant (classeur multi-feuilles ou archive zip)"], ["Importer un classeur PMIS", "Lit les valeurs en cache du classeur Excel et réconcilie 17 indicateurs avec le modèle Python"],
         ["Curseur d'échéance (Échéancier)", "Probabilité de finir avant D semaines (loi normale PERT)"], ["Poids de scoring (Approvisionnements)", "Recalcule le classement des offres ; les poids sont renormalisés à 100 %"],
         ["Simulateur de VAN (Sensibilité)", "Prix, volume, opex, CAPEX, WACC : VAN en forme fermée instantanée"], ["Monte Carlo", "Nombre de tirages (1 000 à 10 000), version ex ante ou conditionnée au mois 9"], ["Alertes", "Filtres statut / domaine ; recommandations associées"]],
      cap="Éléments de l'interface", widths=[3, 8], size=9)
h(d, "4. Lire les alertes", 1)
para(d, f"Les 18 alertes sont des **règles déterministes** (indicateur comparé à deux seuils, avertissement et critique) ; elles ne reposent sur aucune intelligence artificielle. Au scénario central, {ncrit} alertes sont critiques, {int((AL.status == 'ATTENTION').sum())} en attention et {int((AL.status == 'OK').sum())} dans la cible. Les seuils se modifient dans la feuille Hypotheses du classeur (et dans models/rules.py pour l'application).")
rows = [["Id", "Domaine", "Indicateur", "Statut"]] + [[r.id, r.domain, r.indicator, r.status] for r in AL.sort_values("rank").itertuples()]
table(d, rows, cap="Alertes au scénario central", widths=[1, 2.5, 6, 2], size=8.5, status_col=3)
h(d, "5. Reconstruire les livrables", 1)
table(d, [["Livrable", "Commande (depuis le dossier 08_Scripts_Generation)"], ["Graphiques", "python make_charts.py ; python make_html_data.py"], ["Classeur Excel", "python build_excel.py, puis ouvrir et enregistrer dans Excel (valeurs en cache)"], ["Présentation", "python build_pptx.py ; python ppt_export.py"], ["Rapport", "python build_docx.py ; python word_export.py"], ["Vérification", "python verify_formulas.py (139 contrôles) ; python -m pytest (39 tests)"]], widths=[2, 8], size=9)
finish(d, "Guide_Utilisateur")

# ------------------------------------------------------------------ 2. DOCUMENTATION TECHNIQUE
d = start("Documentation technique", "Architecture, modèles, formules, structure des données")
h(d, "1. Architecture", 1)
para(d, "Principe directeur : **une seule source de vérité**. Le paquet 06_Plotly_Dash/models calcule tout ; un cache (08_Scripts_Generation/R.pkl, créé au premier lancement) fige le résultat pour les générateurs (graphiques, présentation, rapport, classeur) et l'application. Le classeur Excel est ensuite construit avec des **formules natives** qui recalculent les mêmes quantités ; l'égalité est vérifiée par 139 comparaisons.")
table(d, [["Module", "Responsabilité"], ["config.py", "Constantes du projet : BAC 80 M, contingence 8 M, réserve de gestion 2 M, WBS/CBS, taux, graine"], ["dataset.py", "Activités (40), ressources, dépendances (65), risques (25), parties prenantes (15), offres (8), plan de communication"], ["schedule.py", "CPM (passes avant/arrière, marges, chemin critique), PERT, crashing (LP), nivellement RCPSP (CP-SAT)"], ["evm.py", "Courbes PV/EV/AC, indices, quatre variantes d'EAC, TCPI, prévision de fin"],
         ["finance.py", "CAPEX, flux, WACC (CAPM + Hamada), dette, DSCR, VAN/TRI/IP/récupération, TRI actionnaires"], ["montecarlo.py", "Copule gaussienne, tirages corrélés, version ex ante et conditionnée au mois 9, contingences P80/P90"], ["analysis.py", "VAN en forme fermée, tornado, grille prix × volume, stress tests, analyse inverse, arbre de décision, scoring des offres"],
         ["audit.py", "Audit des documents d'origine (13 anomalies, 6 VAN recalculées)"], ["rules.py", "18 règles d'alerte (identifiant, seuils, formule Excel équivalente, recommandation)"], ["pmbok.py", "49 processus, 5 groupes, 10 domaines, comparaison des éditions"], ["results.py", "compute_all() : assemble le dictionnaire de résultats R"]], cap="Modules du noyau de calcul", widths=[2.2, 9], size=9)
h(d, "2. Formules clés", 1)
for t_, f_ in (("Valeur acquise", "CPI = EV / AC ; SPI = EV / PV ; EAC = BAC / CPI ; EAC = AC + BAC − EV ; EAC = AC + (BAC − EV) / (CPI × SPI) ; TCPI = (BAC − EV) / (BAC − AC)"), ("PERT", "μ = (a + 4m + b) / 6 ; σ² = ((b − a) / 6)² ; somme des μ et σ² sur le chemin critique"),
               ("Coût des capitaux", "ke = rf + β × ERP ; β_L = β_U × (1 + (1 − t) × D/E) ; WACC = E/V × ke + D/V × kd × (1 − t)"), ("Indicateurs", "VAN = Σ FCF_t / (1 + WACC)^t ; IP = (VAN + I₀) / I₀ ; DSCR = CFADS / service de la dette"), ("Risques", "EMV = P × C ; score = P × I (échelle 5 × 5) ; contingence P80 = quantile 80 % du coût simulé − BAC")):
    p(d, t_, bold=True, after=1); p(d, f_, size=10, after=6)
h(d, "3. Règles de construction du classeur Excel", 1)
bl(d, ["Toutes les valeurs d'entrée sont dans Hypotheses ; aucune constante dans les formules (sauf identités mathématiques).", "216 noms définis (par ex. VAN_Sel, TRI_Sel, WACC_Sel, EV_CPI, EAC_bu, T_Base, N_AlertCrit) servent d'interface avec l'application Dash.", "Tableaux structurés, validations de données, mises en forme conditionnelles, graphiques natifs et sparklines ; 13 feuilles protégées sans mot de passe.", "Après génération par xlsxwriter, le classeur est ouvert et enregistré dans Excel afin d'embarquer les valeurs calculées en cache (indispensable pour l'import dans Dash)."])
h(d, "4. Application Dash", 1)
para(d, "Chaque page est un module pages/pNN_*.py exposant ID, TITLE, layout(R, scénario, thème) et, si besoin, register(app) pour ses callbacks. app.py assemble le menu, la barre d'outils (scénario, thème, exports, import) et un callback de routage unique. Les callbacks lisent les résultats via services.data_service.get_results() (mémoïsé) et le thème via un dcc.Store.")
table(d, [["Service", "Rôle"], ["data_service", "Calcul ou chargement du cache, KPI par scénario, alertes"], ["export_service", "Classeur Excel multi-feuilles et archive CSV"], ["excel_import", "Lecture des noms définis (valeurs en cache) et réconciliation avec le modèle (17 indicateurs)"]], widths=[3, 8], size=9)
h(d, "5. Dictionnaire de données (extrait)", 1)
table(d, [["Fichier CSV", "Contenu", "Clé"], ["Project_Data.csv", "Activités, durées PERT, budgets, marges, chemin critique", "id"], ["EVM_Curves.csv", "PV, EV, AC, CPI, SPI mensuels", "month"], ["Financial_Data.csv", "Flux annuels par scénario", "scénario, année"], ["Risk_Data.csv", "Registre de 25 risques (P, I, EMV, stratégie)", "id"], ["Stakeholder_Data.csv", "15 parties prenantes (pouvoir, intérêt, engagement)", "id"], ["Supplier_Scoring.csv", "8 offres, 7 critères, score et rang", "fournisseur"], ["MonteCarlo_Draws.csv", "10 000 tirages (coût final, durée, VAN)", "tirage"]], widths=[3, 7, 2.3], size=9)
para(d, "Le dictionnaire complet des variables (nom, définition, unité, source, formule) est dans la feuille **Dictionnaire** du classeur et en annexe du rapport.")
h(d, "6. Limites techniques", 1)
bl(d, ["dash_table.DataTable sera retiré des composants intégrés de Dash dans une version majeure future (remplaçant : dash-ag-grid).", "Les résultats sont calculés une fois au démarrage ; l'application n'est pas multi-utilisateur et n'a ni authentification ni base de données.", "La version MC « conditionnée » repose sur des hypothèses de conditionnement documentées dans le rapport ; elle n'a pas de valeur prédictive au-delà du cas fictif."])
finish(d, "Documentation_Technique")

# ------------------------------------------------------------------ 3. RAPPORT DE VALIDATION
d = start("Rapport de validation", "Tests, anomalies détectées, corrections et limites restantes")
h(d, "1. Synthèse", 1)
para(d, "Ce rapport recense ce qui a été **effectivement exécuté**. Il distingue les vérifications automatiques (reproductibles) des contrôles visuels (manuels) et liste ce qui n'a pas pu être testé.")
table(d, [["Niveau", "Moyen", "Étendue", "Résultat"],
          ["Noyau Python", "pytest (test_models.py)", "16 tests : CPM/PERT, identités EVM, budgets, WACC, scénarios, reproductibilité de Monte Carlo, risques, scoring, règles, audit", "16 / 16 réussis"],
          ["Services", "pytest (test_services.py, test_excel_import.py)", "KPI, exports Excel/CSV, rejet d'un fichier invalide, réconciliation du classeur livré avec le modèle (17 indicateurs)", "5 / 5 réussis"],
          ["Application Dash", "pytest (test_app.py)", "16 pages × 3 scénarios × 2 thèmes ; 11 callbacks appelés par le client HTTP de Flask", "18 / 18 réussis"],
          ["Excel ↔ Python", "verify_formulas.py", "139 valeurs comparées (CPM, EVM, finance, risques, qualité, audit, contrôles), tolérance relative 10⁻⁶", "139 OK / 0 écart"],
          ["Scénarios dans Excel", "COM Excel (recalcul réel)", f"3 scénarios : VAN, TRI, WACC, IP, DSCR, TRI actionnaires comparés à Python ; contrôle global OK dans les 3 cas", f"écart relatif max {maxrel:.1e}"],
          ["Intégrité Excel", "Feuille Controles", "16 contrôles (poids, bouclages, cohérences)", "16 / 16 OK (3 scénarios)"],
          ["Erreurs de formule", "scan_errors.py", "Analyse de toutes les cellules du classeur", "Seules erreurs : #N/A voulus (EV/AC au-delà du mois 9, récupération actualisée inexistante au scénario pessimiste)"],
          ["Application en conditions réelles", "Navigateur intégré", "Démarrage du serveur, tableau de bord, page Risques, bascule en thème sombre, relance Monte Carlo (ex ante : P(VAN<0) 53,2 %)", "Fonctionnel ; défaut de lisibilité des listes déroulantes en thème sombre corrigé"],
          ["Livrables", "Contrôle visuel", "40 diapositives, 66 pages, 49 figures examinées sur planches contact", "Défauts corrigés (voir § 4)"]],
      cap="Tableau de synthèse des vérifications", widths=[2.2, 2.6, 6, 3], size=8.5)
callout(d, "Portée des tests.", "Les tests de callbacks passent par le client HTTP de Flask (requêtes /_dash-update-component) ; ils ne simulent pas un clic de souris dans tous les navigateurs. Seul un échantillon de pages a été parcouru visuellement dans le navigateur intégré.")
h(d, "2. Résultats de référence (scénario central)", 1)
table(d, [["Indicateur", "Valeur"], ["Durée CPM", f"{int(R['T'])} semaines, {len(R['critical'])} activités critiques"], ["Probabilité de finir en 78 semaines (PERT)", f"{R['pert']['p_on_time'] * 100:.1f} %"], ["CPI / SPI au mois 9", f"{R['evm']['CPI']:.3f} / {R['evm']['SPI']:.3f}"], ["EAC ascendant", f"{M(R['evm']['EAC_bottom_up'])} M MAD"],
          ["VAN / TRI / WACC", f"{M(C['npv'])} M MAD / {C['irr'] * 100:.1f} % / {C['wacc'] * 100:.2f} %"], ["DSCR minimal", f"{C['dscr_min']:.2f}"], ["Monte Carlo (conditionné) : P(VAN<0)", f"{R['mc']['p_npv_neg'] * 100:.1f} %"], ["Alertes critiques", f"{ncrit} sur 18"]], widths=[5, 6], size=9)
h(d, "3. Anomalies relevées dans les documents d'origine", 1)
para(d, f"L'audit de la présentation et du mémoire d'origine a identifié {len(R['anomalies'])} anomalies (2 critiques, 5 majeures, 3 moyennes, 3 mineures). Trois des six VAN du tableau de sensibilité d'origine étaient erronées.")
table(d, [["Id", "Gravité", "Localisation", "Constat", "Correction"]] + [[a[0], a[1], a[2], a[3], a[4]] for a in R["anomalies"]], cap="Anomalies et corrections", widths=[1, 1.6, 2.6, 5.6, 4.6], size=7.5, status_col=1)
h(d, "4. Défauts détectés pendant la construction et corrigés", 1)
bl(d, ["Diapositives : pied de page chevauchant les boutons de navigation ; étiquettes d'axe superposées aux barres négatives ; décimales perdues (« 78.0 » au lieu de 78) ; format du TRI ; tornado recentré sur l'écart par rapport à la base.", "Affirmations de la présentation corrigées après relecture : écart de coût total de possession des offres, intitulés des parties prenantes, gravité du test de stress combiné.", "Rapport : largeurs de colonnes des tableaux, équations trop longues scindées, cellules vides dans le tableau des bénéfices.", "Classeur : valeurs en cache absentes après génération (réenregistrement dans Excel) ; texte commençant par « = » interprété comme une formule.", "Application : tableau sans identifiant refusé par Dash ; couleur du texte des listes déroulantes en thème sombre.", "Relecture du rapport (66 pages) et des 40 diapositives, chiffres recomptés sur les données : affirmations fausses corrigées (TCO, RACI, probabilités, traçabilité, marges, seuil de l'étude géotechnique, reste à faire), écart VAN centrale / VAN simulée expliqué, équations en vraies formules, unités en M MAD, libellés tronqués."])
h(d, "5. Limites restantes (à connaître)", 1)
bl(d, ["**Budget rebasé** : les documents d'origine contenaient trois budgets incompatibles (8–12 M€, 5–12 M DH, 5 M DH dans les calculs). Le modèle retient BAC 80 M + contingence 8 M = base de coûts 88 M MAD (enveloppe 90 M avec 2 M de réserve de gestion) ; le cas 5 M DH est conservé et audité à part. Cette décision est une hypothèse de travail à valider avec l'encadrant.", "Données **fictives** : aucune conclusion ne vaut pour un projet réel.", "Taux d'impôt sur les sociétés (20 %), paramètres du marché marocain, références réglementaires et détails de la 8e édition du PMBOK : **à vérifier** avant tout usage hors exercice.", "Monte Carlo : tirages générés par Python (graine fixe) et non recalculés par Excel ; la corrélation repose sur une copule gaussienne dont la matrice est une hypothèse.", "Nivellement (CP-SAT) et crashing (LP) : calculés en Python seulement ; Solveur et Valeur cible d'Excel non automatisés.", "Pas de VBA, Power Query ni Power Pivot ; une cellule utilise XLOOKUP (Microsoft 365).", "Cosmétique : libellé « Mise en service » rogné sur la feuille de route, alignement des axes du graphique de trésorerie à double axe.", "Excel : un complément tiers (Crystal Ball) affichait une boîte de dialogue au démarrage de l'Excel de l'environnement de développement ; sans lien avec le classeur.", "dash_table.DataTable est annoncé obsolète à terme."])
h(d, "6. Reproduire la validation", 1)
p(d, "cd 06_Plotly_Dash\npython -m pytest -v\ncd ..\\08_Scripts_Generation\npython verify_formulas.py", size=10)
para(d, "Les journaux d'exécution (pytest_dash.log, verify_full.log, test_scenarios_excel_com.json, verif_excel_python.json) sont conservés dans ce dossier.")
finish(d, "Rapport_Validation")
