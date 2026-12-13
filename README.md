<h1 align="center">PMBOK Investment Control System</h1>

<p align="center">
  <em>Pilotage intégré et optimisation de la performance d'un projet d'investissement<br/>selon les 10 domaines du PMBOK® 6e édition</em>
</p>

<p align="center">
  <a href="LICENSE"><img alt="Licence : MIT" src="https://img.shields.io/github/license/moha-Youssef-Benchrif/PMBOK-Investment-Control-System?label=licence"></a>
  <img alt="Python" src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="Plotly Dash" src="https://img.shields.io/badge/Plotly%20Dash-16%20modules-2563EB">
  <img alt="Tests" src="https://img.shields.io/badge/pytest-39%20tests-10B981">
  <img alt="Données" src="https://img.shields.io/badge/donn%C3%A9es-fictives-F59E0B">
</p>

<p align="center">
  <img src="docs/img/evm_courbes_en_S.gif" alt="Animation : courbes en S de la valeur planifiée, de la valeur acquise et du coût réel jusqu'au mois 9" width="760">
</p>

> **Cas fictif** : construction d'un entrepôt logistique de 15 000 m² à Tanger (budget de base 80 M MAD, 18 mois).
> Un **noyau de calcul unique** en Python alimente le classeur Excel, la présentation, le rapport et l'application web : un chiffre n'est calculé qu'une fois.
> Toutes les données sont fictives (à visée pédagogique).

**Navigation :**
[Résultats](#-résultats-en-un-coup-dœil) ·
[Schémas](#-schémas-explicatifs) ·
[Animations](#-animations) ·
[Galerie](#-galerie-de-figures) ·
[Livrables](#-livrables) ·
[Démarrage](#-démarrage-rapide) ·
[Qualité](#-qualité-et-vérification) ·
[Limites](#-limites)

---

## 📊 Résultats en un coup d'œil

État du projet au **mois 9** sur 18 (scénario central, 10 000 simulations de Monte Carlo).

| Domaine | Indicateur | Valeur | Lecture |
|---|---|---|---|
| Coûts | CPI · SPI | **0,95** · **0,93** | léger surcoût et léger retard |
| Coûts | Estimation à terminaison (EAC) | **82,7 M MAD** | +3,4 % par rapport au budget de base de 80 M |
| Coûts | P(coût final > baseline de 88 M) | **25,4 %** | dépassement possible mais minoritaire |
| Échéancier | Durée du chemin critique (CPM) · espérée (PERT) | **78** · **83,3 semaines** | la durée espérée dépasse la baseline |
| Échéancier | P(terminer en 78 semaines) | **4,9 %** | il faut annoncer une date P80 (≈ 86 semaines) |
| Finance | VAN · TRI · WACC | **9,0 M MAD** · **11,8 %** · **10,17 %** | marge de sécurité de 1,6 point de taux |
| Finance | P(VAN < 0) | **46,4 %** | la rentabilité est fragile |
| Finance | DSCR minimal (central · pessimiste) | **1,43** · **0,41** | la dette ne serait pas servie au scénario pessimiste |

### Trois scénarios financiers

| Indicateur | Pessimiste | **Central** | Optimiste |
|---|---:|---:|---:|
| CAPEX (M MAD) | 96,8 | **88,0** | 83,6 |
| WACC | 11,5 % | **10,2 %** | 9,6 % |
| VAN (M MAD) | −30,3 | **9,0** | 29,7 |
| TRI | 5,8 % | **11,8 %** | 15,0 % |
| Récupération simple | 9,2 ans | **6,7 ans** | 5,7 ans |
| DSCR minimal | 0,41 | **1,43** | 1,85 |

---

## 🧭 Schémas explicatifs

### 1. Un noyau de calcul, cinq livrables

```mermaid
flowchart LR
    subgraph IN["Données et hypothèses"]
        CFG["config + dataset<br/>(cas fictif)"]
    end
    subgraph CORE["Noyau de calcul (06_Plotly_Dash/models)"]
        SCH["schedule<br/>CPM · PERT · nivellement"]
        EVM["evm<br/>CPI · SPI · EAC"]
        FIN["finance<br/>WACC · VAN · TRI · DSCR"]
        MC["montecarlo<br/>10 000 tirages corrélés"]
        ANA["analysis<br/>sensibilité · stress tests"]
    end
    RES[("results<br/>un seul jeu de résultats")]
    RUL["rules<br/>18 alertes déterministes"]
    CFG --> SCH & EVM & FIN
    SCH --> MC
    EVM --> MC
    FIN --> MC
    FIN --> ANA
    MC --> RES
    ANA --> RES
    RES --> RUL
    RES --> XLS["Classeur Excel PMIS<br/>32 feuilles"]
    RES --> PPT["Présentation<br/>40 diapositives"]
    RES --> DOC["Rapport<br/>66 pages"]
    RES --> DASH["Application Dash<br/>16 modules"]
    RES --> FIG["Figures<br/>PNG · SVG · HTML"]
    RUL --> DASH
```

### 2. Le cycle de pilotage

```mermaid
flowchart LR
    M["1. Mesurer<br/>avancement et coûts réels"] --> C["2. Comparer<br/>valeur acquise : CPI, SPI"]
    C --> P["3. Prévoir<br/>PERT, EAC, Monte Carlo"]
    P --> A["4. Alerter<br/>18 règles à deux seuils"]
    A --> D["5. Décider<br/>comité, changements, contingence"]
    D --> M
```

### 3. Les 10 domaines du PMBOK® et ce que le projet en tire

```mermaid
mindmap
  root((PMBOK 10 domaines))
    Intégration
      Charte et contrôle des changements
      8 demandes dont 6 approuvées
    Périmètre
      WBS de 40 lots
      22 exigences tracées
    Échéancier
      CPM 78 semaines
      PERT 83,3 semaines
    Coûts
      EVM CPI 0,95 et SPI 0,93
      EAC 82,7 M MAD
    Qualité
      Carte I-MR et Cpk 0,81
      Conformité 89,6 %
    Ressources
      RACI et nivellement
      Crashing de 4 activités
    Communications
      15 acteurs et 105 canaux
    Risques
      25 risques et EMV
      Monte Carlo 10 000 tirages
    Approvisionnements
      8 offres et coût total TCO
    Parties prenantes
      15 parties
      Écart moyen d'engagement 0,93
```

### 4. Calendrier de la baseline (phases du WBS)

```mermaid
gantt
    title Baseline de 78 semaines - démarrage fictif le 5 janvier 2026
    dateFormat  YYYY-MM-DD
    axisFormat  %m/%y
    section Phases
    Études et permis            :p1, 2026-01-05, 2026-06-14
    Terrassement et fondations  :p2, 2026-06-15, 2026-10-11
    Structure et enveloppe      :p3, 2026-05-11, 2027-01-31
    Second œuvre et fluides     :p4, 2027-01-25, 2027-04-11
    Équipements et WMS          :p5, 2026-05-25, 2027-04-11
    Tests et réception          :p6, 2027-03-29, 2027-07-04
    section Jalons
    Date d'état mois 9           :milestone, m9, 2026-10-05, 0d
    Fin de baseline 78 semaines :milestone, m78, 2027-07-04, 0d
    Fin probable P80 86 semaines :milestone, m86, 2027-08-30, 0d
```

### 5. Un exemple de décision : faut-il commander une étude géotechnique ?

```mermaid
flowchart TD
    Q(["Commander une étude géotechnique complémentaire ?"])
    Q -->|"Oui, coût de 0,35 M MAD"| Y["Valeur espérée du coût (EMV) : 0,76 M MAD"]
    Q -->|"Non"| N["Valeur espérée du coût (EMV) : 1,09 M MAD"]
    Y --> V["Valeur de l'information : 0,34 M MAD<br/>L'étude est rentable dès que la probabilité d'un sol défavorable dépasse 15 %"]
    N --> V
```

---

## 🎬 Animations

Les quatre animations sont générées à partir des résultats du modèle (aucune valeur saisie à la main).

<table>
  <tr>
    <td width="50%" align="center">
      <img src="docs/img/monte_carlo_convergence.gif" alt="Animation : histogramme de la VAN qui se construit de 30 à 10 000 tirages" width="100%"><br/>
      <sub><b>Monte Carlo</b> : l'histogramme de la VAN se construit tirage après tirage ; P(VAN &lt; 0) se stabilise à 46,4 %.</sub>
    </td>
    <td width="50%" align="center">
      <img src="docs/img/van_scenarios.gif" alt="Animation : VAN cumulée actualisée selon les scénarios pessimiste, central et optimiste" width="100%"><br/>
      <sub><b>Création de valeur</b> : flux cumulés actualisés des trois scénarios ; le point d'arrivée est la VAN.</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="docs/img/tornado_sensibilite.gif" alt="Animation : diagramme tornado de sensibilité de la VAN" width="60%"><br/>
      <sub><b>Sensibilité</b> : le prix domine (de −8,8 à +26,7 M MAD pour ±10 %) ; le retard de mise en service pèse le moins.</sub>
    </td>
  </tr>
</table>

### Alertes au mois 9

```mermaid
%%{init: {"themeVariables": {"pie1": "#EF4444", "pie2": "#F59E0B", "pie3": "#10B981", "pieSectionTextColor": "#FFFFFF"}}}%%
pie showData
    title 18 règles d'alerte déterministes, aucune IA
    "Critique" : 4
    "Attention" : 8
    "Dans la cible" : 6
```

| Alerte critique | Indicateur | Valeur | Action recommandée |
|---|---|---:|---|
| AL06 | Probabilité de terminer en 78 semaines | 4,9 % | annoncer une date P80 et prévoir une réserve de délai |
| AL09 | EMV résiduelle ÷ contingence restante | 1,31 | renforcer la contingence ou transférer des risques |
| AL14 | Conformité au premier contrôle | 89,6 % | renforcer l'autocontrôle et les points d'arrêt |
| AL15 | Cpk de la résistance du béton | 0,81 | revoir la formulation et la mise en œuvre |

---

## 🎨 Galerie de figures

49 figures sont fournies en PNG et SVG dans [`05_Visualisations/`](05_Visualisations) ; voici une sélection.

<table>
  <tr>
    <td width="50%"><a href="05_Visualisations/PNG/c06_gantt.png"><img src="05_Visualisations/PNG/c06_gantt.png" alt="Diagramme de Gantt" width="100%"></a><br/><sub><b>Échéancier</b> : diagramme de Gantt des 40 activités.</sub></td>
    <td width="50%"><a href="05_Visualisations/PNG/c07_reseau_PERT_CPM.png"><img src="05_Visualisations/PNG/c07_reseau_PERT_CPM.png" alt="Réseau PERT/CPM" width="100%"></a><br/><sub><b>Chemin critique</b> : réseau PERT/CPM (15 activités critiques).</sub></td>
  </tr>
  <tr>
    <td width="50%"><a href="05_Visualisations/PNG/c13_matrice_risques.png"><img src="05_Visualisations/PNG/c13_matrice_risques.png" alt="Matrice des risques" width="100%"></a><br/><sub><b>Risques</b> : matrice 5×5 du registre de 25 risques ; 5 risques critiques avant réponse, 2 après.</sub></td>
    <td width="50%"><a href="05_Visualisations/PNG/c11_waterfall_ecarts.png"><img src="05_Visualisations/PNG/c11_waterfall_ecarts.png" alt="Cascade des écarts de coût" width="100%"></a><br/><sub><b>Coûts</b> : écarts budgétaires par poste ; l'EAC dépasse le budget de base de 2,7 M MAD, surtout sur le gros œuvre.</sub></td>
  </tr>
  <tr>
    <td width="50%"><a href="05_Visualisations/PNG/c09_sankey_financement.png"><img src="05_Visualisations/PNG/c09_sankey_financement.png" alt="Sankey du financement" width="100%"></a><br/><sub><b>Financement</b> : emplois de 90,4 M MAD financés à 44 % par fonds propres et 56 % par dette.</sub></td>
    <td width="50%"><a href="05_Visualisations/PNG/c37_dashboard_global.png"><img src="05_Visualisations/PNG/c37_dashboard_global.png" alt="Tableau de bord global" width="100%"></a><br/><sub><b>Pilotage</b> : tableau de bord global du comité.</sub></td>
  </tr>
</table>

Les dix graphiques **interactifs** (Plotly, au format HTML) sont dans [`05_Visualisations/HTML/`](05_Visualisations/HTML) : téléchargez le dépôt et ouvrez `index.html` dans un navigateur (GitHub n'exécute pas les pages HTML).

---

## 📦 Livrables

| Dossier | Contenu | Pour qui |
|---|---|---|
| [`01_Presentation`](01_Presentation) | [Présentation (PDF)](01_Presentation/Presentation_PMBOK.pdf) et PowerPoint, 40 diapositives, graphiques modifiables, notes de l'orateur | soutenance (≈ 30 min) |
| [`02_Rapport`](02_Rapport) | [Rapport (PDF)](02_Rapport/Rapport_PMBOK.pdf) et Word, 66 pages, 49 figures | lecture complète |
| [`03_Excel`](03_Excel) | `Investment_Control_System.xlsx` : classeur PMIS de 32 feuilles, scénarios par liste déroulante | pilotage au quotidien |
| [`04_Data`](04_Data) | 7 fichiers CSV | réutilisation des données |
| [`05_Visualisations`](05_Visualisations) | 49 figures PNG et SVG, 10 graphiques HTML interactifs | présentations, articles |
| [`06_Plotly_Dash`](06_Plotly_Dash) | application web (16 modules), 39 tests pytest, [README dédié](06_Plotly_Dash/README.md) | exploration interactive |
| [`07_Documentation`](07_Documentation) | [guide utilisateur](07_Documentation/Guide_Utilisateur.pdf), [documentation technique](07_Documentation/Documentation_Technique.pdf), [rapport de validation](07_Documentation/Rapport_Validation.pdf) | prise en main et audit |
| [`08_Scripts_Generation`](08_Scripts_Generation) | scripts qui régénèrent les livrables depuis le noyau de calcul, dont [`make_gifs.py`](08_Scripts_Generation/make_gifs.py) pour les animations du README (≈ 2 min) | reproductibilité |

**Par où commencer ?** Le [guide utilisateur](07_Documentation/Guide_Utilisateur.pdf), puis le [rapport de validation](07_Documentation/Rapport_Validation.pdf) (ce qui a été testé, ce qui ne l'a pas été, les hypothèses à valider).

### L'application Dash : 16 modules

| Pilotage | Planification et coûts | Risques et qualité | Parties prenantes et achats | Finance et incertitude |
|---|---|---|---|---|
| 1 Tableau de bord<br/>2 Audit initial<br/>3 Intégration | 4 Périmètre<br/>5 Échéancier<br/>6 Ressources<br/>7 Coûts – EVM | 8 Qualité<br/>10 Risques | 9 Communications<br/>11 Approvisionnements<br/>12 Parties prenantes | 13 Finance<br/>14 Sensibilité et stress<br/>15 Monte Carlo<br/>16 Alertes |

---

## 🚀 Démarrage rapide

Prérequis : Python 3.11 (version utilisée pour les tests).

```powershell
git clone https://github.com/moha-Youssef-Benchrif/PMBOK-Investment-Control-System.git C:\PMBOK
cd C:\PMBOK\06_Plotly_Dash
python -m pip install -r requirements.txt
python app.py            # http://127.0.0.1:8050
```

Lancer les tests :

```powershell
python -m pytest -q
```

> **Chemin court recommandé** : le projet est profond ; clonez-le dans un chemin court (comme `C:\PMBOK`) pour éviter la limite de 260 caractères de Windows.
> Sans cache de résultats, le premier démarrage recalcule tout (CPM, EVM, finance, 2 × 10 000 tirages, nivellement) : comptez une à deux minutes.

---

## ✅ Qualité et vérification

| Contrôle | Résultat |
|---|---|
| Tests automatiques (`pytest`) | 39 tests : CPM/PERT, identités EVM, WACC, scénarios, reproductibilité de Monte Carlo, 18 règles, exports, rendu des 16 pages |
| Classeur Excel contre modèle Python | 139 valeurs comparées, 139 concordantes |
| Contrôles d'intégrité internes au classeur | 16 contrôles, 16 satisfaits |
| Essai dans Excel réel avec les 3 scénarios | écarts relatifs ≤ 4·10⁻⁸ par rapport à Python |
| Relecture du rapport (66 pages) et des 40 diapositives | chiffres recomptés sur les données, affirmations fausses corrigées |

Le détail, y compris les limites, figure dans le [rapport de validation](07_Documentation/Rapport_Validation.pdf).

---

## 🚧 Limites

- **Données fictives** : les conclusions ne sont pas transposables à un projet réel. Les valeurs sensibles (taux d'IS, loyers, prime de risque, coût de la dette) sont à valider avant toute décision réelle.
- **Pas d'intelligence artificielle** : les alertes sont des règles déterministes à deux seuils (`models/rules.py`).
- **Excel** : pas de VBA ni de Power Query ; les tirages de Monte Carlo sont figés (la VAN de chaque ligne est recalculée en formule) et relançables dans l'application Dash. Les seules erreurs `#N/A` du classeur sont volontaires.
- **PMBOK® 8e édition** : citée à titre de comparaison seulement ; ses détails restent à vérifier sur le guide publié.
- **Application Dash** : démonstration mono-utilisateur, sans authentification ni persistance.

---

## 📄 Licence

Projet distribué sous licence MIT (voir [LICENSE](LICENSE)). « PMBOK » est une marque du Project Management Institute (PMI) ; ce projet n'est ni affilié à ni approuvé par le PMI. Toutes les données du cas sont fictives.
