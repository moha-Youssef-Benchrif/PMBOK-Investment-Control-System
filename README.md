<h1 align="center">PMBOK Investment Control System</h1>

<p align="center">
  <em>Pilotage intégré et optimisation de la performance d'un projet d'investissement<br/>selon les 10 domaines du PMBOK® 6e édition</em>
</p>

<p align="center">
  <a href="LICENSE"><img alt="Licence : MIT" src="https://img.shields.io/github/license/moha-Youssef-Benchrif/PMBOK-Investment-Control-System?label=licence"></a>
  <img alt="Python 3.11" src="https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white">
  <img alt="Plotly Dash, 16 modules" src="https://img.shields.io/badge/Plotly%20Dash-16%20modules-2563EB">
  <img alt="39 tests pytest réussis" src="https://img.shields.io/badge/pytest-39%20tests%20OK-10B981">
  <img alt="Validation Excel contre Python : 139 sur 139" src="https://img.shields.io/badge/validation%20Excel%20%E2%86%94%20Python-139%2F139-10B981">
  <img alt="Données fictives" src="https://img.shields.io/badge/donn%C3%A9es-fictives-F59E0B">
</p>

<p align="center">
  <img alt="Rapport de 66 pages" src="https://img.shields.io/badge/rapport-66%20pages-1E3A8A?logo=microsoftword&logoColor=white">
  <img alt="Présentation de 40 diapositives" src="https://img.shields.io/badge/pr%C3%A9sentation-40%20diapositives-C2410C?logo=microsoftpowerpoint&logoColor=white">
  <img alt="Classeur Excel de 32 feuilles" src="https://img.shields.io/badge/classeur%20Excel-32%20feuilles-15803D?logo=microsoftexcel&logoColor=white">
  <img alt="49 figures" src="https://img.shields.io/badge/figures-49%20PNG%20%2F%20SVG-7C3AED">
  <img alt="7 fichiers CSV" src="https://img.shields.io/badge/donn%C3%A9es-7%20CSV-0891B2">
  <img alt="7 animations" src="https://img.shields.io/badge/animations-7%20GIF-DB2777">
</p>

<p align="center">
  <img alt="PMBOK 6e édition" src="https://img.shields.io/badge/PMBOK%C2%AE-6e%20%C3%A9dition-0F172A">
  <img alt="Valeur acquise" src="https://img.shields.io/badge/EVM-CPI%20%C2%B7%20SPI%20%C2%B7%20EAC-2563EB">
  <img alt="Chemin critique" src="https://img.shields.io/badge/CPM%20%2F%20PERT-chemin%20critique-2563EB">
  <img alt="Monte Carlo" src="https://img.shields.io/badge/Monte%20Carlo-10%20000%20tirages-2563EB">
  <img alt="Finance" src="https://img.shields.io/badge/finance-WACC%20%C2%B7%20VAN%20%C2%B7%20TRI%20%C2%B7%20DSCR-2563EB">
  <img alt="18 règles d'alerte" src="https://img.shields.io/badge/alertes-18%20r%C3%A8gles-EF4444">
</p>

<p align="center">
  <img alt="pandas" src="https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white">
  <img alt="NumPy" src="https://img.shields.io/badge/NumPy-013243?logo=numpy&logoColor=white">
  <img alt="SciPy" src="https://img.shields.io/badge/SciPy-8CAAE6?logo=scipy&logoColor=white">
  <img alt="Plotly" src="https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white">
  <img alt="OR-Tools" src="https://img.shields.io/badge/OR--Tools-4285F4">
  <img alt="openpyxl" src="https://img.shields.io/badge/openpyxl-217346?logo=microsoftexcel&logoColor=white">
  <img alt="Matplotlib" src="https://img.shields.io/badge/Matplotlib-11557C">
  <img alt="pytest" src="https://img.shields.io/badge/pytest-0A9EDC?logo=pytest&logoColor=white">
</p>

<p align="center">
  <img alt="Dernier commit" src="https://img.shields.io/github/last-commit/moha-Youssef-Benchrif/PMBOK-Investment-Control-System?label=dernier%20commit">
  <img alt="Taille du dépôt" src="https://img.shields.io/github/repo-size/moha-Youssef-Benchrif/PMBOK-Investment-Control-System?label=taille">
  <img alt="Langage principal" src="https://img.shields.io/github/languages/top/moha-Youssef-Benchrif/PMBOK-Investment-Control-System?label=langage">
</p>

<p align="center">
  <img src="docs/img/dashboard_mensuel.gif" alt="Animation : tableau de bord mensuel du mois 1 au mois 9, avec courbes en S, CPI et SPI, écarts cumulés et indicateurs" width="820"><br/>
  <sub>Tableau de bord mensuel du mois 1 au mois 9 : courbes en S, CPI et SPI avec leurs seuils d'alerte, écarts de coût et de délai.</sub>
</p>

> **Cas fictif** : construction d'un entrepôt logistique de 15 000 m² à Tanger (budget de base 80 M MAD, 18 mois).
> Un **noyau de calcul unique** en Python alimente le classeur Excel, la présentation, le rapport et l'application web : un chiffre n'est calculé qu'une fois.
> Toutes les données sont fictives (à visée pédagogique).

**Navigation :**
[Résultats](#-résultats-en-un-coup-dœil) ·
[Application](#-lapplication-en-images) ·
[Schémas](#-schémas-explicatifs) ·
[Animations](#-animations) ·
[Alertes](#-les-18-alertes) ·
[Galerie](#-galerie-de-figures) ·
[Livrables](#-livrables) ·
[Démarrage](#-démarrage-rapide) ·
[Qualité](#-qualité-et-vérification) ·
[Limites](#-limites)

---

## 📊 Résultats en un coup d'œil

État du projet au **mois 9** sur 18 (scénario central, 10 000 simulations de Monte Carlo). Les étiquettes reprennent les couleurs du tableau de bord : vert = dans la cible, orange = attention, rouge = critique, bleu = information.

<p align="center">
  <img alt="CPI 0,95" src="https://img.shields.io/badge/CPI-0%2C95-F59E0B?style=for-the-badge">
  <img alt="SPI 0,93" src="https://img.shields.io/badge/SPI-0%2C93-F59E0B?style=for-the-badge">
  <img alt="EAC 82,7 M MAD" src="https://img.shields.io/badge/EAC-82%2C7%20M%20MAD-2563EB?style=for-the-badge">
  <img alt="VAN 9,0 M MAD" src="https://img.shields.io/badge/VAN-9%2C0%20M%20MAD-10B981?style=for-the-badge">
  <img alt="TRI 11,8 %" src="https://img.shields.io/badge/TRI-11%2C8%20%25-10B981?style=for-the-badge"><br/>
  <img alt="P(VAN négative) 46,4 %" src="https://img.shields.io/badge/P%28VAN%20%3C%200%29-46%2C4%20%25-F59E0B?style=for-the-badge">
  <img alt="P(fin en 78 semaines) 4,9 %" src="https://img.shields.io/badge/P%28fin%20en%2078%20sem.%29-4%2C9%20%25-EF4444?style=for-the-badge">
  <img alt="DSCR minimal 1,43" src="https://img.shields.io/badge/DSCR%20min.-1%2C43-10B981?style=for-the-badge">
  <img alt="4 alertes critiques sur 18" src="https://img.shields.io/badge/alertes%20critiques-4%20%2F%2018-EF4444?style=for-the-badge">
</p>

| | Domaine | Indicateur | Valeur | Lecture |
|---|---|---|---|---|
| 🟠 | Coûts | CPI · SPI | **0,95** · **0,93** | léger surcoût et léger retard |
| 🟢 | Coûts | Estimation à terminaison (EAC) | **82,7 M MAD** | +3,4 % par rapport au budget de base de 80 M |
| 🟠 | Coûts | P(coût final > baseline de 88 M) | **25,4 %** | dépassement possible mais minoritaire |
| 🟠 | Échéancier | Durée du chemin critique (CPM) · espérée (PERT) | **78** · **83,3 semaines** | la durée espérée dépasse la baseline |
| 🔴 | Échéancier | P(terminer en 78 semaines) | **4,9 %** | il faut annoncer une date P80 (≈ 86 semaines) |
| 🟢 | Finance | VAN · TRI · WACC | **9,0 M MAD** · **11,8 %** · **10,17 %** | marge de sécurité de 1,6 point de taux |
| 🟠 | Finance | P(VAN < 0) | **46,4 %** | la rentabilité est fragile |
| 🟢 | Finance | DSCR minimal (central) | **1,43** | au-dessus du covenant de 1,20 |
| 🔴 | Finance | DSCR minimal (pessimiste) | **0,41** | la dette ne serait pas servie au scénario pessimiste |

### Trois scénarios financiers

| Indicateur | 🔴 Pessimiste | 🔵 **Central** | 🟢 Optimiste |
|---|---:|---:|---:|
| CAPEX (M MAD) | 96,8 | **88,0** | 83,6 |
| WACC | 11,5 % | **10,2 %** | 9,6 % |
| VAN (M MAD) | −30,3 | **9,0** | 29,7 |
| TRI | 5,8 % | **11,8 %** | 15,0 % |
| Récupération simple | 9,2 ans | **6,7 ans** | 5,7 ans |
| DSCR minimal | 0,41 | **1,43** | 1,85 |

---

## 💻 L'application en images

Captures de l'**application Dash réelle** (scénario central, thème clair sauf mention contraire), prises sur les seize modules livrés. Cliquez sur une image pour l'agrandir. Pour lancer l'application : voir le [démarrage rapide](#-démarrage-rapide).

<p align="center">
  <a href="docs/img/app_dashboard.png"><img src="docs/img/app_dashboard.png" alt="Capture du module Tableau de bord : indicateurs clés, courbes en S, VAN par scénario et alertes les plus graves" width="100%"></a><br/>
  <sub><b>1. Tableau de bord exécutif</b> : huit indicateurs clés, courbes en S, VAN par scénario et six alertes les plus graves.</sub>
</p>

<p align="center"><b>Thème sombre</b> : un clic sur « Sombre » dans la barre du haut ; les couleurs de statut et les graphiques restent lisibles.</p>

<table>
  <tr>
    <td width="50%" align="center"><a href="docs/img/app_dashboard_sombre.png"><img src="docs/img/app_dashboard_sombre.png" alt="Capture du module Tableau de bord en thème sombre" width="100%"></a><br/><sub><b>1. Tableau de bord</b> en thème sombre.</sub></td>
    <td width="50%" align="center"><a href="docs/img/app_montecarlo_sombre.png"><img src="docs/img/app_montecarlo_sombre.png" alt="Capture du module Monte Carlo en thème sombre" width="100%"></a><br/><sub><b>15. Monte Carlo</b> en thème sombre.</sub></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/img/app_alerts_sombre.png"><img src="docs/img/app_alerts_sombre.png" alt="Capture du module Alertes en thème sombre" width="100%"></a><br/><sub><b>16. Alertes</b> en thème sombre : les statuts CRITIQUE (rouge) et ATTENTION (orange) restent bien contrastés.</sub></td>
    <td width="50%" align="center"><a href="docs/img/app_risks_sombre.png"><img src="docs/img/app_risks_sombre.png" alt="Capture du module Risques en thème sombre" width="100%"></a><br/><sub><b>10. Risques</b> en thème sombre : matrice 5 × 5, dix plus grandes EMV et registre filtré.</sub></td>
  </tr>
</table>

<table>
  <tr>
    <td width="50%" align="center"><a href="docs/img/app_evm.png"><img src="docs/img/app_evm.png" alt="Capture du module Coûts et valeur acquise" width="100%"></a><br/><sub><b>7. Coûts – EVM</b> : PV, EV, AC, CPI et SPI mensuels avec le seuil critique.</sub></td>
    <td width="50%" align="center"><a href="docs/img/app_schedule.png"><img src="docs/img/app_schedule.png" alt="Capture du module Échéancier avec le diagramme de Gantt" width="100%"></a><br/><sub><b>5. Échéancier</b> : Gantt baseline (rouge = critique) contre prévisionnel (bleu).</sub></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/img/app_risks.png"><img src="docs/img/app_risks.png" alt="Capture du module Risques avec la matrice 5 par 5" width="100%"></a><br/><sub><b>10. Risques</b> : matrice 5 × 5, classement par EMV, vue inhérente ou résiduelle.</sub></td>
    <td width="50%" align="center"><a href="docs/img/app_finance.png"><img src="docs/img/app_finance.png" alt="Capture du module Finance" width="100%"></a><br/><sub><b>13. Finance</b> : flux d'exploitation, VAN par scénario et DSCR annuel contre le covenant.</sub></td>
  </tr>
  <tr>
    <td width="50%" align="center"><a href="docs/img/app_montecarlo.png"><img src="docs/img/app_montecarlo.png" alt="Capture du module Monte Carlo" width="100%"></a><br/><sub><b>15. Monte Carlo</b> : distribution de la VAN (P10, P50, P90) et fonction de répartition du coût final.</sub></td>
    <td width="50%" align="center"><a href="docs/img/app_alerts.png"><img src="docs/img/app_alerts.png" alt="Capture du module Alertes" width="100%"></a><br/><sub><b>16. Alertes</b> : répartition des statuts, filtres et actions recommandées.</sub></td>
  </tr>
</table>

---

## 🧭 Schémas explicatifs

### Architecture

#### 1. Un noyau de calcul, cinq livrables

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

#### 2. Dépendances entre les modules du noyau

Chaque flèche signifie « utilise ». Le module `results` assemble le tout en un seul dictionnaire, lu par tous les livrables.

```mermaid
flowchart TD
    config[("config<br/>constantes et seuils")]
    dataset["dataset<br/>40 activités · 25 risques<br/>15 parties · 8 offres"]
    schedule["schedule<br/>CPM · PERT · nivellement"]
    evm["evm<br/>CPI · SPI · EAC"]
    finance["finance<br/>WACC · VAN · TRI · DSCR"]
    montecarlo["montecarlo<br/>10 000 tirages"]
    analysis["analysis<br/>sensibilité · stress · décision"]
    audit["audit<br/>cas d'origine corrigé"]
    pmbok["pmbok<br/>49 processus"]
    results(["results.compute_all()"])
    rules["rules<br/>18 alertes"]
    config --> dataset
    dataset --> schedule
    dataset --> evm
    schedule --> evm
    evm --> finance
    schedule --> montecarlo
    evm --> montecarlo
    finance --> montecarlo
    finance --> analysis
    analysis --> pmbok
    schedule --> results
    evm --> results
    finance --> results
    montecarlo --> results
    analysis --> results
    audit --> results
    results --> rules
```

#### 3. Structure du classeur Excel PMIS (32 feuilles)

Le classeur suit l'ordre des domaines : on saisit les hypothèses (cellules jaunes), les feuilles intermédiaires calculent, les feuilles de pilotage restituent.

```mermaid
flowchart TD
    subgraph A["Accueil"]
        A1["Accueil<br/>Guide"]
    end
    subgraph B["Cadrage"]
        B1["Hypotheses<br/>Charte<br/>PMBOK_49<br/>WBS_CBS"]
    end
    subgraph C["Planification"]
        C1["Echeancier<br/>Gantt<br/>Ressources"]
    end
    subgraph D["Coûts"]
        D1["EVM<br/>EVM_Mensuel"]
    end
    subgraph E["Finance"]
        E1["Flux_Tresorerie<br/>Financement<br/>Scenarios<br/>Sensibilite<br/>Monte_Carlo"]
    end
    subgraph F["Risques et qualité"]
        F1["Risques<br/>Matrice_Risques<br/>Qualite"]
    end
    subgraph G["Parties et achats"]
        G1["Approvisionnements<br/>Parties_Prenantes<br/>Communication<br/>Registres"]
    end
    subgraph H["Pilotage"]
        H1["Alertes · KPI<br/>Dash_Executif<br/>Dash_Financier<br/>Dash_Projet<br/>Dash_Risques"]
    end
    subgraph I["Contrôle"]
        I1["Audit_Initial<br/>Controles<br/>Dictionnaire"]
    end
    A --> B & C & D & E & F & G
    B & C & D & E & F & G --> H
    H --> I
```

### Méthode

#### 4. Le cycle de pilotage

```mermaid
flowchart LR
    M["1. Mesurer<br/>avancement et coûts réels"] --> C["2. Comparer<br/>valeur acquise : CPI, SPI"]
    C --> P["3. Prévoir<br/>PERT, EAC, Monte Carlo"]
    P --> A["4. Alerter<br/>18 règles à deux seuils"]
    A --> D["5. Décider<br/>comité, changements, contingence"]
    D --> M
```

#### 5. Un mois de pilotage, étape par étape

```mermaid
sequenceDiagram
    autonumber
    actor PM as Chef de projet
    participant XL as Classeur Excel PMIS
    participant AP as Application Dash
    participant PY as Noyau Python
    actor CO as Comité de pilotage
    PM->>XL: Saisit avancement et coûts réels (cellules jaunes)
    XL-->>PM: Recalcule EVM, finance et alertes (formules natives)
    PM->>AP: Importe le classeur (.xlsx)
    AP->>PY: Compare 17 indicateurs du classeur au modèle
    PY-->>AP: Écarts éventuels entre Excel et Python
    AP->>PY: Relance la simulation de Monte Carlo (au choix)
    PY-->>AP: Résultats et 18 alertes
    AP-->>CO: Tableau de bord, alertes, exports Excel et CSV
    CO->>PM: Décisions : changements, contingence, actions
```

#### 6. Vie d'une alerte

Chaque règle a deux seuils. Exemple pour le CPI : attention sous 0,95, critique sous 0,90.

```mermaid
stateDiagram-v2
    state "Dans la cible" as OK
    state "Attention" as ATT
    state "Critique" as CRIT
    state "Action recommandée<br/>et suivi en comité" as ACT
    [*] --> OK
    OK --> ATT: seuil d'attention franchi
    ATT --> CRIT: seuil critique franchi
    CRIT --> ATT: repasse sous le seuil critique
    ATT --> OK: repasse sous le seuil d'attention
    ATT --> ACT: recommandation affichée
    CRIT --> ACT: recommandation affichée
    ACT --> OK: indicateur rétabli
```

#### 7. Comment fonctionne la simulation de Monte Carlo

Chaque tirage décrit un « avenir possible » du projet. Les incertitudes sont corrélées par une copule gaussienne (matrice 11 × 11 factorisée par Cholesky), puis propagées dans l'échéancier, les coûts et la finance. La graine du générateur aléatoire est fixée (20260105) : deux exécutions donnent exactement les mêmes résultats.

```mermaid
flowchart TD
    subgraph IN["Entrées incertaines"]
        D["Durées des activités<br/>loi Beta-PERT, facteur commun (ρ = 0,3)"]
        K["Événements du registre des risques<br/>probabilité résiduelle, coût et retard triangulaires"]
        C["Incertitudes continues (triangulaires)<br/>matériaux · gros œuvre · second œuvre · équipements<br/>volume · prix · charges · valeur résiduelle"]
        T["Taux<br/>écart de dette et de fonds propres"]
    end
    COP["Copule gaussienne<br/>corrélations entre les variables"]
    COND["Conditionnement au mois 9<br/>activités terminées = valeurs réelles"]
    COP --> D
    COP --> C
    COP --> T
    D --> DUR["Durées simulées"]
    COND -.-> DUR
    K -->|"retards"| DUR
    DUR --> CPM["CPM vectorisé<br/>durée du projet et retard de mise en service"]
    C --> COUT["Coût final = réel à date<br/>+ reste à faire × multiplicateurs<br/>+ coût des événements + coût du retard"]
    K -->|"coûts"| COUT
    CPM --> COUT
    CPM --> FLUX["Flux de trésorerie, WACC ajusté<br/>VAN et TRI"]
    COUT --> FLUX
    C --> FLUX
    T --> FLUX
    FLUX --> OUT["Résultats sur 10 000 tirages<br/>P(VAN &lt; 0) = 46,4 %<br/>P(coût &gt; 88 M) = 25,4 %<br/>contingence P80 = 8,5 M MAD"]
```

#### 8. Les 10 domaines du PMBOK® et ce que le projet en tire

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

### Projet

#### 9. Décomposition du travail (WBS) en six phases

Les phases se chevauchent : la structure démarre à la semaine 18, avant la fin des fondations (semaine 40), et les équipements courent de la semaine 20 à la semaine 66.

```mermaid
flowchart TD
    ROOT["Entrepôt logistique de 15 000 m²<br/>BAC 80,0 M MAD · 40 lots · 78 semaines"]
    ROOT --> P1["1. Études et permis<br/>11 lots · 6,6 M MAD<br/>semaines 0 à 23 · 4 critiques"]
    ROOT --> P2["2. Terrassement et fondations<br/>5 lots · 11,9 M MAD<br/>semaines 23 à 40 · 4 critiques"]
    ROOT --> P3["3. Structure et enveloppe<br/>6 lots · 21,5 M MAD<br/>semaines 18 à 56 · 2 critiques"]
    ROOT --> P4["4. Second œuvre et fluides<br/>7 lots · 16,5 M MAD<br/>semaines 55 à 66 · 1 critique"]
    ROOT --> P5["5. Équipements et WMS<br/>6 lots · 21,5 M MAD<br/>semaines 20 à 66 · 1 critique"]
    ROOT --> P6["6. Tests et réception<br/>5 lots · 1,9 M MAD<br/>semaines 64 à 78 · 3 critiques"]
    classDef ph fill:#EFF6FF,stroke:#2563EB,color:#0F172A
    class P1,P2,P3,P4,P5,P6 ph
```

#### 10. Calendrier de la baseline (phases du WBS)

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

#### 11. Plan de financement (scénario central)

Les fonds propres et la dette couvrent les emplois de 90,4 M MAD. La dette de 50,3 M se rembourse en 10 annuités de 7,4 M (taux effectif de 6,0 %, première année : intérêts seuls) ; le DSCR moyen est de 2,01 et le minimum de 1,43.

```mermaid
flowchart LR
    subgraph S["Ressources : 90,4 M MAD"]
        EQ["Fonds propres<br/>40,1 M (44 %)"]
        DT["Dette bancaire<br/>50,3 M (56 %)"]
    end
    subgraph U["Emplois : 90,4 M MAD"]
        CX["CAPEX<br/>88,0 M"]
        ID["Intérêts intercalaires<br/>1,9 M"]
        FE["Frais de dossier<br/>0,5 M"]
    end
    EQ --> CX
    DT --> CX
    DT --> ID
    DT --> FE
    DT --> RB["Remboursement<br/>10 annuités de 7,4 M<br/>DSCR minimal 1,43"]
```

#### 12. Un exemple de décision : faut-il commander une étude géotechnique ?

```mermaid
flowchart TD
    Q(["Commander une étude géotechnique complémentaire ?"])
    Q -->|"Oui, coût de 0,35 M MAD"| Y["Valeur espérée du coût (EMV) : 0,76 M MAD"]
    Q -->|"Non"| N["Valeur espérée du coût (EMV) : 1,09 M MAD"]
    Y --> V["Valeur de l'information : 0,34 M MAD<br/>L'étude est rentable dès que la probabilité d'un sol défavorable dépasse 15 %"]
    N --> V
```

### Données et qualité

#### 13. Les sept fichiers de données

Colonnes principales ; les fichiers sont séparés par des points-virgules dans [`04_Data`](04_Data). Le seul lien entre fichiers est l'activité d'un risque (`activity`), qui renvoie à l'identifiant d'un lot du WBS.

```mermaid
erDiagram
    PROJECT_DATA ||--o{ RISK_DATA : "activity = id"
    PROJECT_DATA {
        string id PK
        string phase
        float budget
        float dur
        bool critical
    }
    RISK_DATA {
        string id PK
        string activity FK
        float p_inh
        float p_res
        float emv_inh
        float emv_res
    }
    STAKEHOLDER_DATA {
        string id PK
        int power
        int interest
        int current
        int desired
    }
    SUPPLIER_SCORING {
        string supplier PK
        float price
        float tco
        float Score
        int Rang
    }
    EVM_CURVES {
        int month PK
        float pv
        float ev
        float ac
    }
    FINANCIAL_DATA {
        string scenario
        string period
        float fcf
        float cum_pv
    }
    MONTECARLO_DRAWS {
        float final_cost
        float finish_weeks
        float npv
        float irr
    }
```

#### 14. Comment les résultats sont vérifiés

```mermaid
flowchart LR
    PY["Noyau Python"] --> REF["Valeurs de référence"]
    XL["Classeur Excel<br/>formules natives"] -->|"recalcul dans Excel réel<br/>3 scénarios"| XV["Valeurs Excel"]
    REF --> CMP{"139 comparaisons"}
    XV --> CMP
    CMP -->|"écart relatif ≤ 4·10⁻⁸"| R1["139 sur 139 concordantes"]
    XL --> INT["16 contrôles d'intégrité<br/>internes au classeur"] --> R2["16 sur 16 satisfaits"]
    PY --> TST["39 tests pytest<br/>CPM, EVM, finance, Monte Carlo, règles, pages"] --> R3["39 sur 39 réussis"]
```

---

## 🎬 Animations

Les sept animations (la première, le tableau de bord mensuel, ouvre ce document) sont générées à partir des résultats du modèle (aucune valeur saisie à la main) par [`make_gifs.py`](08_Scripts_Generation/make_gifs.py). Chacune s'ouvre sur son résultat final, puis se reconstruit en boucle.

<p align="center">
  <img src="docs/img/evm_courbes_en_S.gif" alt="Animation : courbes en S de la valeur planifiée, de la valeur acquise et du coût réel" width="720"><br/>
  <sub><b>Courbes en S</b> : PV, EV et AC jusqu'au mois 9 ; le losange rouge est l'EAC (82,7 M MAD).</sub>
</p>

<p align="center">
  <img src="docs/img/chemin_critique.gif" alt="Animation : le diagramme de Gantt se construit lot par lot, puis les activités critiques passent au rouge" width="720"><br/>
  <sub><b>Chemin critique</b> : le Gantt se construit lot par lot ; les 15 activités critiques (rouge) fixent les 78 semaines.</sub>
</p>

<p align="center">
  <img src="docs/img/monte_carlo_convergence.gif" alt="Animation : histogramme de la VAN qui se construit de 30 à 10 000 tirages" width="720"><br/>
  <sub><b>Monte Carlo</b> : l'histogramme de la VAN se construit tirage après tirage ; P(VAN &lt; 0) se stabilise à 46,4 %.</sub>
</p>

<p align="center">
  <img src="docs/img/risques_avant_apres.gif" alt="Animation : les 25 risques glissent de leur cellule inhérente vers leur cellule résiduelle dans la matrice 5 par 5" width="720"><br/>
  <sub><b>Risques</b> : les 25 risques glissent de leur cellule inhérente à leur cellule résiduelle ; 5 risques critiques avant réponse, 2 après.</sub>
</p>

<p align="center">
  <img src="docs/img/van_scenarios.gif" alt="Animation : VAN cumulée actualisée selon les scénarios pessimiste, central et optimiste" width="720"><br/>
  <sub><b>Création de valeur</b> : flux cumulés actualisés des trois scénarios ; le point d'arrivée est la VAN.</sub>
</p>

<p align="center">
  <img src="docs/img/tornado_sensibilite.gif" alt="Animation : diagramme tornado de sensibilité de la VAN" width="720"><br/>
  <sub><b>Sensibilité</b> : le prix domine (de −8,8 à +26,7 M MAD pour ±10 %) ; le retard de mise en service pèse le moins.</sub>
</p>

---

## 🚦 Les 18 alertes

Les alertes sont des **règles déterministes** à deux seuils (`models/rules.py`), pas de l'intelligence artificielle. État au mois 9 : 4 critiques, 8 en attention, 6 dans la cible.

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
| 🔴 AL06 | Probabilité de terminer en 78 semaines | 4,9 % | annoncer une date P80 et prévoir une réserve de délai |
| 🔴 AL09 | EMV résiduelle ÷ contingence restante | 1,31 | renforcer la contingence ou transférer des risques |
| 🔴 AL14 | Conformité au premier contrôle | 89,6 % | renforcer l'autocontrôle et les points d'arrêt |
| 🔴 AL15 | Cpk de la résistance du béton | 0,81 | revoir la formulation et la mise en œuvre |

<details>
<summary><b>Voir les 18 règles, leurs seuils et leur statut</b></summary>

<br/>

| Réf. | Domaine | Indicateur | Valeur | Seuils (attention · critique) | Statut |
|---|---|---|---:|---|---|
| AL01 | Coûts | CPI (indice de performance des coûts) | **0,947** | &lt; 0,95 · &lt; 0,90 | 🟠 Attention |
| AL02 | Échéancier | SPI (indice de performance des délais) | **0,929** | &lt; 0,95 · &lt; 0,90 | 🟠 Attention |
| AL03 | Coûts | EAC / BAC − 1 (dépassement prévisionnel) | **3,4 %** | &gt; 5,0 % · &gt; 10,0 % | 🟢 Dans la cible |
| AL04 | Coûts | Contingence consommée (EAC − BAC) / contingence | **33,8 %** | &gt; 60,0 % · &gt; 100,0 % | 🟢 Dans la cible |
| AL05 | Échéancier | Retard prévisionnel de fin (semaines) | **4,0** | &gt; 2,0 · &gt; 6,0 | 🟠 Attention |
| AL06 | Échéancier | Probabilité de terminer dans les 78 semaines (PERT) | **4,9 %** | &lt; 50,0 % · &lt; 20,0 % | 🔴 Critique |
| AL07 | Coûts | TCPI (sur BAC) : performance requise pour finir au budget | **1,04** | &gt; 1,05 · &gt; 1,10 | 🟢 Dans la cible |
| AL08 | Risques | Risques résiduels de score ≥ seuil critique | **2** | &gt; 0 · &gt; 3 | 🟠 Attention |
| AL09 | Risques | EMV résiduelle / contingence restante | **1,31** | &gt; 0,70 · &gt; 1,00 | 🔴 Critique |
| AL10 | Financement | DSCR minimal (couverture du service de la dette) | **1,43** | &lt; 1,30 · &lt; 1,20 | 🟢 Dans la cible |
| AL11 | Rentabilité | VAN / CAPEX (scénario actif) | **10,2 %** | &lt; 5,0 % · &lt; 0,0 % | 🟢 Dans la cible |
| AL12 | Risques | Probabilité de VAN négative (Monte Carlo) | **46,4 %** | &gt; 30,0 % · &gt; 50,0 % | 🟠 Attention |
| AL13 | Coûts | P(coût final > baseline avec contingence) (Monte Carlo) | **25,4 %** | &gt; 20,0 % · &gt; 40,0 % | 🟠 Attention |
| AL14 | Qualité | Taux de conformité au premier contrôle | **89,6 %** | &lt; 95,0 % · &lt; 90,0 % | 🔴 Critique |
| AL15 | Qualité | Capabilité Cpk de la résistance du béton | **0,81** | &lt; 1,33 · &lt; 1,00 | 🔴 Critique |
| AL16 | Parties prenantes | Écart moyen d'engagement (souhaité − actuel) | **0,93** | &gt; 0,80 · &gt; 1,50 | 🟠 Attention |
| AL17 | Intégration | Contingence absorbée par les changements approuvés | **23,2 %** | &gt; 30,0 % · &gt; 60,0 % | 🟢 Dans la cible |
| AL18 | Qualité | Coût de non-qualité / dépenses réelles | **3,6 %** | &gt; 3,0 % · &gt; 6,0 % | 🟠 Attention |

</details>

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
| [`08_Scripts_Generation`](08_Scripts_Generation) | scripts qui régénèrent les livrables depuis le noyau de calcul, dont [`make_gifs.py`](08_Scripts_Generation/make_gifs.py) (animations) et [`capture_app.py`](08_Scripts_Generation/capture_app.py) (captures de l'application) | reproductibilité |
| [`docs/img`](docs/img) | les 7 animations et 7 captures utilisées dans ce README | illustration |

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

Régénérer les animations et les captures de ce README (facultatif) :

```powershell
python -m pip install matplotlib pillow websockets
python 08_Scripts_Generation/make_gifs.py          # 7 animations dans docs/img, environ 3 minutes
python 08_Scripts_Generation/capture_app.py        # 7 captures (application lancée sur le port 8050, Microsoft Edge requis)
python 08_Scripts_Generation/capture_app.py 8050 dashboard,montecarlo,alerts,risks docs/img sombre   # captures en thème sombre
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
| Animations et captures | produites par script à partir du modèle et de l'application réelle, pas dessinées à la main |

Le détail, y compris les limites, figure dans le [rapport de validation](07_Documentation/Rapport_Validation.pdf).

---

## 🚧 Limites

- **Données fictives** : les conclusions ne sont pas transposables à un projet réel. Les valeurs sensibles (taux d'IS, loyers, prime de risque, coût de la dette) sont à valider avant toute décision réelle.
- **Pas d'intelligence artificielle** : les alertes sont des règles déterministes à deux seuils (`models/rules.py`).
- **Excel** : pas de VBA ni de Power Query ; les tirages de Monte Carlo sont figés (la VAN de chaque ligne est recalculée en formule) et relançables dans l'application Dash. Les seules erreurs `#N/A` du classeur sont volontaires.
- **PMBOK® 8e édition** : citée à titre de comparaison seulement ; ses détails restent à vérifier sur le guide publié.
- **Application Dash** : démonstration mono-utilisateur, sans authentification ni persistance.
- **Captures** : prises en thème clair avec le scénario central (quatre captures en thème sombre : tableau de bord, Monte Carlo, alertes et risques) ; l'application propose deux autres scénarios.

---

## 📄 Licence

Projet distribué sous licence MIT (voir [LICENSE](LICENSE)). « PMBOK » est une marque du Project Management Institute (PMI) ; ce projet n'est ni affilié à ni approuvé par le PMI. Toutes les données du cas sont fictives.
