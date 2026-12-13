# Investment Project Control System – PMBOK Intelligence (application Plotly Dash)

Application de pilotage d'un projet d'investissement (cas fictif : entrepôt logistique de 15 000 m² à Tanger) selon les dix domaines du PMBOK® 6e édition.
Elle utilise **exactement le même noyau de calcul** (`models/`) que le classeur Excel PMIS, la présentation et le rapport : un chiffre n'est calculé qu'une fois.

> Toutes les données sont fictives (à visée pédagogique). Les alertes sont des **règles déterministes** (`models/rules.py`), pas de l'intelligence artificielle.

## Installation et lancement

```powershell
cd 06_Plotly_Dash
python -m pip install -r requirements.txt
python app.py            # http://127.0.0.1:8050
```

Variables d'environnement facultatives : `PMIS_PORT` (8050), `PMIS_HOST`, `PMIS_DEBUG=1`, `PMIS_NO_CACHE=1` (ignore le cache de résultats), `PMIS_RESULTS_CACHE` (chemin d'un cache `R.pkl`), `PMIS_XLSX` (classeur utilisé par les tests).
Sans cache, le premier démarrage recalcule tout (CPM, EVM, finance, 2 × 10 000 tirages de Monte Carlo, nivellement CP-SAT) : compter une à deux minutes.

## Fonctionnalités

| Zone | Contenu |
|---|---|
| Barre d'outils | sélecteur de **scénario** (Pessimiste / Central / Optimiste), thème **clair / sombre**, **export Excel** et **CSV (zip)** des tables principales, **import d'un classeur PMIS** (.xlsx) |
| 16 modules | 1 Tableau de bord · 2 Audit initial · 3 Intégration · 4 Périmètre · 5 Échéancier · 6 Ressources · 7 Coûts – EVM · 8 Qualité · 9 Communications · 10 Risques · 11 Approvisionnements · 12 Parties prenantes · 13 Finance · 14 Sensibilité & stress · 15 Monte Carlo · 16 Alertes |
| Interactions | filtres (gravité, source, catégorie, statut, domaine, ressource), curseur d'échéance (probabilité PERT), poids de scoring modifiables, simulateur de VAN (prix, volume, opex, CAPEX, WACC), relance Monte Carlo (1 000 à 10 000 tirages, version ex ante ou conditionnée) |
| Import Excel | lit les plages nommées du classeur (valeurs en cache) et **réconcilie 17 indicateurs** avec le modèle Python (écart relatif, statut OK / ÉCART / ABSENT) |

## Architecture

```
app.py                  point d'entrée, routage, thème, export, import
pages/p01…p16_*.py      un module par page : layout(R, scenario, theme) + register(app) pour les callbacks
components/ui.py        cartes KPI, graphiques, tableaux, encadrés « Lecture / Recommandation »
services/               data_service (résultats + cache), export_service, excel_import
models/                 noyau de calcul partagé (config, dataset, schedule, evm, finance, montecarlo, analysis, rules, audit, pmbok, results)
assets/style.css        thèmes clair / sombre
tests/                  pytest (39 tests)
```

## Tests

```powershell
python -m pytest -q
```

Les 39 tests couvrent : CPM / PERT, identités EVM, niveaux de budget, WACC, ordre et cohérence des scénarios (VAN en forme fermée = tableau détaillé à 1 MAD près), reproductibilité de Monte Carlo, registre des risques, poids des offres, contrat des 18 règles, audit, exports, **réconciliation du classeur Excel avec le modèle**, rendu des 16 pages × 3 scénarios × 2 thèmes et callbacks (appelés par le client HTTP de Flask).

## Limites connues

- `dash_table.DataTable` est annoncé obsolète dans les versions futures de Dash (remplaçant : `dash-ag-grid`) ; il fonctionne avec Dash 4.5.
- Le nivellement (CP-SAT) et le crashing (programmation linéaire) sont calculés au démarrage ; ils ne sont pas relançables depuis l'interface.
- L'import Excel nécessite des valeurs en cache (classeur enregistré par Excel) ; un classeur généré sans calcul renvoie « ABSENT ».
- Pas d'authentification ni de persistance : application de démonstration mono-utilisateur.
