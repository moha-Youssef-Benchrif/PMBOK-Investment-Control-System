"""Jeu de données FICTIF cohérent : activités, risques, ressources, fournisseurs, parties prenantes, qualité."""
import numpy as np
from .config import *

# id, nom, phase, cat CBS, poids budget, O, M, P, prédécesseurs, ressources (id:unités), delta durée réelle (sem.), facteur coût réel k, prévision k restante
_A = [
("A01","Lancement, charte & gouvernance","1-Études & Permis","ETU",1.0,2,3,4,"","R01:1,R10:0.5",0,1.00,1.00),
("A02","Études géotechniques & topographie","1-Études & Permis","ETU",1.5,3,4,7,"A01","R02:2,R03:0.5",0,1.03,1.0),
("A03","Avant-projet sommaire & détaillé (APS/APD)","1-Études & Permis","ETU",4.0,5,7,10,"A01","R02:3,R01:0.5",0,1.04,1.0),
("A04","Études d'exécution structure & MEP (BET)","1-Études & Permis","ETU",4.0,6,8,12,"A02,A03","R02:3",0,1.06,1.0),
("A05","Permis de construire (Rokhas) & autorisations","1-Études & Permis","ETU",1.0,7,10,18,"A03","R01:0.5",3,1.0,1.0),
("A06","Étude d'impact environnemental (Loi 12-03)","1-Études & Permis","ETU",1.2,6,10,16,"A03","R02:1,R10:0.5",0,1.00,1.00),
("A07","Appel d'offres lot gros œuvre","1-Études & Permis","ETU",0.6,6,8,12,"A03","R01:0.5,R02:1",0,1.00,1.00),
("A08","Appel d'offres charpente métallique","1-Études & Permis","ETU",0.4,6,8,12,"A03","R01:0.5,R02:1",0,1.00,1.00),
("A09","Appel d'offres équipements & WMS","1-Études & Permis","ETU",0.5,8,10,16,"A03","R01:0.5,R09:1",0,1.00,1.00),
("A10","Assurances (TRC, décennale) & plan HSE/PSH","1-Études & Permis","ETU",3.0,3,3,5,"A05,A07","R10:1,R01:0.5",0,1.00,1.00),
("A11","Bouclage du financement bancaire","1-Études & Permis","ETU",1.2,4,6,10,"A03","R01:0.5",0,1.00,1.00),
("B01","Installation de chantier & clôture","2-Terrassement & Fondations","GO",2.0,1,2,4,"A10,A11","R03:1,R07:1",0,1.00,1.00),
("B02","Décapage & terrassements généraux","2-Terrassement & Fondations","GO",3.5,4,5,8,"B01,A02","R04:1,R07:2,R03:1",0,1.1,1.05),
("B03","Purges & amélioration de sol","2-Terrassement & Fondations","GO",2.5,2,3,8,"B02","R04:1,R07:2",1,1.18,1.1),
("B04","Fondations (semelles, longrines)","2-Terrassement & Fondations","GO",7.0,6,7,11,"B03,A04","R04:2,R03:1",0,1.09,1.05),
("B05","Réseaux enterrés & VRD primaires","2-Terrassement & Fondations","GO",4.0,4,6,9,"B02","R04:1,R07:1",0,1.06,1.03),
("C01","Fabrication de la charpente métallique (atelier)","3-Structure & Enveloppe","GO",12.0,10,14,19,"A08,A04","R05:0.5,R03:0.5",1,1.12,1.08),
("C02","Livraison & stockage charpente sur site","3-Structure & Enveloppe","GO",0.8,1,2,5,"C01","R07:1,R03:0.5",0,1.00,1.00),
("C03","Dallage industriel (planéité FM2)","3-Structure & Enveloppe","GO",8.0,6,8,12,"B04,B05","R04:2,R03:1",0,1.0,1.03),
("C04","Montage de la charpente métallique","3-Structure & Enveloppe","GO",3.5,8,9,13,"C02,B04","R05:2,R07:2,R03:1,R10:0.5",0,1.0,1.06),
("C05","Couverture, bardage & étanchéité","3-Structure & Enveloppe","GO",6.0,6,7,11,"C04","R05:2,R03:0.5",0,1.0,1.04),
("C06","Façades, quais & portes sectionnelles","3-Structure & Enveloppe","GO",4.0,4,6,9,"C04","R05:1,R04:1",0,1.00,1.00),
("D01","Réseau sprinklers & incendie","4-Second œuvre & Fluides","SO",4.0,6,8,12,"C05","R06:1.5,R03:0.5",0,1.00,1.00),
("D02","Électricité HT/BT & éclairage","4-Second œuvre & Fluides","SO",4.5,5,7,10,"C05","R06:1.5,R03:0.5",0,1.00,1.00),
("D03","CVC, ventilation & désenfumage","4-Second œuvre & Fluides","SO",2.5,4,6,9,"C05","R06:1,R03:0.5",0,1.00,1.00),
("D04","Plomberie, bureaux & locaux sociaux","4-Second œuvre & Fluides","SO",2.5,4,6,9,"C06","R06:1,R04:1",0,1.00,1.00),
("D05","Revêtements, marquage & finitions","4-Second œuvre & Fluides","SO",2.0,4,6,9,"C03,C05","R04:1,R06:0.5",0,1.00,1.00),
("D06","VRD finales, voirie & parking","4-Second œuvre & Fluides","GO",4.0,4,6,9,"B05,C06","R04:1,R07:1",0,1.00,1.00),
("D07","Courants faibles & sûreté (CCTV, accès)","4-Second œuvre & Fluides","SO",1.8,3,3,5,"D02","R06:1",0,1.00,1.00),
("E01","Fabrication & livraison des rayonnages","5-Équipements & WMS","EQP",10.0,10,12,18,"A09","R08:0.5",0,1.0,1.05),
("E02","Installation des rayonnages","5-Équipements & WMS","EQP",2.5,4,6,9,"E01,C05,C03","R08:2,R03:0.5",0,1.00,1.00),
("E03","Convoyeurs & automatisation (tri, navettes)","5-Équipements & WMS","EQP",12.0,6,8,12,"E01,C03,C05","R08:1.5,R06:0.5",0,1.0,1.04),
("E04","Déploiement WMS & interfaces ERP","5-Équipements & WMS","EQP",6.0,9,12,18,"A09","R09:2,R01:0.3",0,1.00,1.00),
("E05","Matériel de manutention & niveleurs de quai","5-Équipements & WMS","EQP",3.5,3,4,7,"C06,D05","R08:1",0,1.00,1.00),
("E06","Infrastructure IT, réseau, terminaux RF","5-Équipements & WMS","EQP",2.5,4,5,8,"C05","R09:1.5",0,1.00,1.00),
("F01","Essais & mise en service des fluides","6-Tests & Réception","SO",0.5,3,4,6,"D01,D02,D03","R06:1,R10:0.5",0,1.00,1.00),
("F02","Tests FAT/SAT équipements & WMS","6-Tests & Réception","EQP",0.8,4,5,8,"E02,E03,E04,E05,E06","R09:1.5,R08:1,R10:0.5",0,1.00,1.00),
("F03","OPR & levée des réserves","6-Tests & Réception","SO",0.5,3,4,7,"F01,F02,D06,D04,D07","R03:1,R10:1",0,1.00,1.00),
("F04","Formation & transfert à l'exploitation","6-Tests & Réception","EQP",0.7,2,3,5,"F02","R09:1,R01:0.5",0,1.00,1.00),
("F05","DOE, certificat de conformité & clôture","6-Tests & Réception","ETU",0.6,2,3,5,"F03,F04","R01:1,R10:0.5",0,1.00,1.00),
]
ACT_COLS = ["id","name","phase","cat","w","O","M","P","preds","res","delta","k_act","k_fc"]

def activities():
    import pandas as pd
    df = pd.DataFrame(_A, columns=ACT_COLS)
    # budget : répartition des totaux CBS au prorata des poids, arrondi au millier, reliquat sur la plus grosse ligne
    b = np.zeros(len(df))
    for cat, sh in CBS_SHARE.items():
        m = (df.cat == cat).values
        raw = df.loc[m, "w"].values / df.loc[m, "w"].sum() * PMB * sh
        r = np.round(raw / 1000) * 1000
        r[np.argmax(r)] += PMB * sh - r.sum()
        b[m] = r
    df["budget"] = b
    df["wbs"] = [f"{p.split('-')[0]}.{i+1}" for i,(p) in enumerate(df.phase)]
    cnt = {}
    codes = []
    for p in df.phase:
        n = p.split("-")[0]; cnt[n] = cnt.get(n, 0) + 1; codes.append(f"{n}.{cnt[n]}")
    df["wbs"] = codes
    assert abs(df.budget.sum() - PMB) < 1
    return df

# --- Ressources (RBS)
RESOURCES = [  # id, nom, type, capacité (unités), coût indicatif / unité-semaine (MAD)
("R01","Chef de projet & PMO","Humaine - Management",3.0,13000),
("R02","Bureau d'études (ingénieurs)","Humaine - Ingénierie",6.0,9500),
("R03","Conducteurs de travaux / ingénieurs chantier","Humaine - Ingénierie",5.0,10000),
("R04","Équipes génie civil (8 pers.)","Humaine - Chantier",4.0,38000),
("R05","Équipes charpente & couverture (6 pers.)","Humaine - Chantier",3.0,33000),
("R06","Équipes MEP (5 pers.)","Humaine - Chantier",4.0,28000),
("R07","Engins lourds (pelle, grue, compacteur)","Matérielle",4.0,18000),
("R08","Installateurs racking & automatisation (6 pers.)","Humaine - Spécialisée",3.0,35000),
("R09","Consultants IT / WMS","Humaine - Spécialisée",4.0,12000),
("R10","HSE, qualité & sécurité","Humaine - Support",2.0,9000),
]
ROLES = ["Sponsor / CODIR","Chef de projet","PMO / Contrôle de gestion","MOE (architecte + BET)","Entreprise GO","Charpentier","Intégrateur WMS","Coordinateur SPS / HSE","Responsable qualité","Directeur exploitation"]
RACI = {  # lot -> rôle -> R/A/C/I
"Charte & gouvernance":      "A,R,C,I,-,-,-,-,-,C",
"Études & conception":       "I,A,C,R,-,-,C,C,C,C",
"Permis & autorisations":    "I,A,I,R,-,-,-,C,-,C",
"Appels d'offres & contrats":"A,R,C,C,-,-,-,I,I,I",
"Terrassement & fondations": "I,A,I,C,R,-,-,C,C,-",
"Charpente & enveloppe":     "I,A,I,C,C,R,-,C,C,-",
"Second œuvre & fluides":    "I,A,I,C,R,-,-,C,C,C",
"Équipements & WMS":         "I,A,I,C,-,-,R,C,C,C",
"Tests, OPR & réception":    "A,R,I,C,C,C,C,C,R,R",
"Pilotage coûts & délais":   "I,A,R,C,I,I,I,-,-,I",
"Gestion des risques":       "A,R,C,C,C,C,C,C,I,I",
"Communication & parties prenantes":"I,A,R,C,I,I,I,I,I,C",
}

# --- Registre des risques (25)
# id, nom, catégorie RBS, activité liée, P_inh, P_res, coût (min,mode,max) MAD, retard sem. (min,mode,max), stratégie, réponse, responsable, mode MC
_R = [
("R01","Sol inadapté / études géotechniques insuffisantes","Technique","B03",.40,.25,(0.8,2.0,6.0),(2,4,10),"Atténuer","Campagne de sondages complémentaires + clause de révision de fondations","MOE","event"),
("R02","Retard du permis de construire (Rokhas)","Réglementaire","A05",.60,.40,(0.1,0.3,1.0),(3,6,14),"Atténuer","Dépôt anticipé, dossier complet, suivi Agence Urbaine","Chef de projet","event"),
("R03","Hausse des prix acier / béton","Approvisionnement","C01",.55,.35,(0,0,0),(0,0,0),"Transférer","Clause de révision de prix, pré-commande acier, achats groupés","Achats","continuous"),
("R04","Retard de livraison de la charpente","Approvisionnement","C02",.30,.18,(0.2,0.6,2.0),(3,6,12),"Atténuer","Pré-commande 3 mois avant besoin, fournisseur de secours","Achats","event"),
("R05","Non-conformité réglementaire (incendie / Protection civile)","Réglementaire","F03",.15,.08,(0.3,1.0,3.0),(2,5,12),"Éviter","Coordinateur SPS, bureau de contrôle, audits de conformité","HSE","event"),
("R06","Dépassement global du budget CAPEX","Gestion de projet","B04",.45,.30,(0,0,0),(0,0,0),"Atténuer","Contingence 10 %, EVM mensuel, gel du scope","PMO","continuous"),
("R07","Opposition de riverains / recours","Parties prenantes","B01",.15,.08,(0.05,0.2,0.8),(2,4,10),"Atténuer","Plan de communication riverains, enquête publique soignée","Chef de projet","event"),
("R08","Dérive du périmètre (scope creep)","Gestion de projet","C04",.50,.25,(0.3,1.0,3.5),(1,3,8),"Atténuer","WBS strict, comité de changement, gel du scope après APD","Chef de projet","event"),
("R09","Défaillance / retard du fournisseur WMS","Fournisseur","E04",.25,.15,(0.3,0.9,3.0),(3,6,14),"Transférer","Pénalités contractuelles, garantie de bonne exécution, éditeur de secours","Achats","event"),
("R10","Variation du taux de change EUR/MAD (équipements importés)","Financier","E01",.50,.30,(0,0,0),(0,0,0),"Transférer","Couverture de change à terme sur 60 % des équipements","DAF","continuous"),
("R11","Hausse des taux d'intérêt","Financier","A11",.40,.30,(0,0,0),(0,0,0),"Transférer","Taux fixe ou swap sur 50 % de la dette","DAF","continuous"),
("R12","Accident du travail grave / arrêt de chantier","HSE","C04",.20,.10,(0.2,0.6,2.5),(1,3,10),"Atténuer","PPSPS, formation, coordinateur SPS, audits hebdomadaires","HSE","event"),
("R13","Sinistre de chantier (incendie, dommage)","HSE","C05",.06,.04,(0.05,0.2,0.8),(2,6,16),"Transférer","Assurance Tous Risques Chantier (franchise)","DAF","event"),
("R14","Retard de raccordement aux réseaux (électricité, eau)","Réglementaire","D02",.30,.20,(0.05,0.25,0.9),(2,5,12),"Atténuer","Demande anticipée au gestionnaire de réseau, suivi mensuel","MOE","event"),
("R15","Défaillance financière d'une entreprise (GO / charpente)","Fournisseur","C04",.08,.05,(0.5,1.5,5.0),(4,10,24),"Transférer","Cautions bancaires, retenue de garantie, évaluation financière","Achats","event"),
("R16","Béton non conforme (RC28) / reprises","Qualité","C03",.25,.12,(0.1,0.4,1.5),(1,3,8),"Éviter","Contrôles béton, laboratoire agréé, plan qualité","Qualité","event"),
("R17","Intempéries (pluies hivernales)","Externe","B02",.35,.25,(0.05,0.15,0.5),(1,2,6),"Accepter","Planning saisonnier, drainage provisoire","Conducteur travaux","event"),
("R18","Pénurie de main-d'œuvre qualifiée / arrêts de travail","Ressources","D02",.25,.15,(0.1,0.4,1.5),(1,3,8),"Atténuer","Sous-traitants de secours, planning de renfort","Conducteur travaux","event"),
("R19","Retard de livraison racking / convoyeurs (import)","Approvisionnement","E01",.30,.20,(0.2,0.5,1.8),(3,6,14),"Atténuer","Commande ferme anticipée, suivi logistique, Incoterms DAP","Achats","event"),
("R20","Intégration WMS-ERP / cybersécurité","Technique","F02",.25,.15,(0.1,0.4,1.5),(1,3,8),"Atténuer","Tests d'interface précoces, recette en pré-production","DSI","event"),
("R21","Taux d'occupation inférieur au plan","Commercial","F05",.35,.25,(0,0,0),(0,0,0),"Atténuer","Pré-commercialisation, baux longue durée (10-15 ans)","Direction commerciale","continuous"),
("R22","Pression concurrentielle sur les tarifs","Commercial","F05",.30,.25,(0,0,0),(0,0,0),"Accepter","Contrats indexés, différenciation par services (WMS)","Direction commerciale","continuous"),
("R23","Évolution fiscale / réglementaire défavorable","Externe","F05",.15,.10,(0,0,0),(0,0,0),"Accepter","Veille fiscale, clause de stabilité dans les baux","DAF","qualitative"),
("R24","Vol / vandalisme sur chantier","Externe","C05",.20,.10,(0.05,0.15,0.5),(0,1,3),"Atténuer","Gardiennage, vidéosurveillance provisoire, stockage sécurisé","HSE","event"),
("R25","Perte de compétences clés (turnover équipe projet)","Ressources","C04",.15,.08,(0.05,0.2,0.7),(1,2,6),"Atténuer","Plan de relève, documentation, binômes","RH","event"),
]
def risks():
    import pandas as pd
    rows = []
    for r in _R:
        (rid,name,cat,act,pi,pr,c,d,strat,resp,own,mode) = r
        rows.append(dict(id=rid,name=name,category=cat,activity=act,p_inh=pi,p_res=pr,
            c_min=c[0]*1e6,c_mode=c[1]*1e6,c_max=c[2]*1e6,d_min=d[0],d_mode=d[1],d_max=d[2],
            strategy=strat,response=resp,owner=own,mc_mode=mode))
    df = pd.DataFrame(rows)
    sc = lambda p: int(np.digitize(p, [0.10, 0.20, 0.35, 0.55]) + 1)       # 1..5
    df["P_score"] = df.p_inh.apply(sc); df["P_score_res"] = df.p_res.apply(sc)
    # Impact (1..5) selon max(coût moyen MAD, retard sem.) ; pour les risques continus, impact estimé par expert
    cexp = {"R03":2.5e6,"R06":3.0e6,"R10":1.2e6,"R11":0.8e6,"R21":4.0e6,"R22":3.0e6,"R23":1.0e6}
    df["c_mean"] = [ (a+b+c)/3 if m=="event" else cexp.get(i,0) for i,a,b,c,m in zip(df.id,df.c_min,df.c_mode,df.c_max,df.mc_mode)]
    df["d_mean"] = (df.d_min+df.d_mode+df.d_max)/3
    def imp(c, d):
        ic = int(np.digitize(c, [0.3e6, 1.0e6, 2.0e6, 4.0e6]) + 1); idd = int(np.digitize(d, [2, 4, 8, 14]) + 1)
        return max(ic, idd)
    df["I_score"] = [imp(c, d) for c, d in zip(df.c_mean, df.d_mean)]
    df["score"] = df.P_score * df.I_score
    df["score_res"] = df.P_score_res * df.I_score
    df["emv_inh"] = df.p_inh * df.c_mean; df["emv_res"] = df.p_res * df.c_mean
    df["level"] = pd.cut(df.score, [0, 5, 11, 14, 26], labels=["Faible","Modéré","Majeur","Critique"])
    df["level_res"] = pd.cut(df.score_res, [0, 5, 11, 14, 26], labels=["Faible","Modéré","Majeur","Critique"])
    return df

# --- Fournisseurs : appel d'offres charpente métallique (8 offres fictives)
SUPPLIER_CRITERIA = ["Prix","Qualité","Délais","Fiabilité","Risques","Capacité technique","TCO"]
SUPPLIER_WEIGHTS = [0.20, 0.15, 0.15, 0.10, 0.10, 0.10, 0.20]
_S = [  # nom, prix MAD, délai sem., qualité /10, fiabilité /10, risque /10 (10 = faible risque), capacité /10, maintenance+garantie 10 ans MAD, pénalité retard attendue MAD, logistique MAD
("Atlas Charpentes (fictif)",         7_350_000, 14, 8.5, 8.0, 7.5, 8.5, 380_000, 150_000, 210_000),
("Maghreb Métal Industries (fictif)", 6_900_000, 17, 7.0, 6.5, 6.0, 7.5, 520_000, 410_000, 190_000),
("Tanger Structures (fictif)",        7_050_000, 15, 8.0, 8.5, 8.0, 8.0, 350_000, 120_000, 120_000),
("Rif Acier & Montage (fictif)",      6_700_000, 18, 6.5, 6.0, 5.5, 6.5, 560_000, 520_000, 180_000),
("EuroSteel Maroc (fictif)",          8_200_000, 12, 9.2, 9.0, 8.5, 9.5, 260_000,  60_000, 340_000),
("Casa Charpente Pro (fictif)",       7_200_000, 16, 7.8, 7.5, 7.0, 8.0, 410_000, 230_000, 260_000),
("MedSteel Industries (fictif)",      7_600_000, 13, 8.8, 8.2, 7.8, 9.0, 300_000,  90_000, 300_000),
("Oriental Métal (fictif)",           6_550_000, 19, 6.0, 5.5, 5.0, 6.0, 610_000, 640_000, 230_000),
]
def suppliers():
    import pandas as pd
    df = pd.DataFrame(_S, columns=["supplier","price","lead_weeks","quality","reliability","risk","capacity","maint","penalty","logistics"])
    df["tco"] = df.price + df.maint + df.penalty + df.logistics
    return df

# --- Parties prenantes : id, nom, pouvoir 1-5, intérêt 1-5, engagement actuel, souhaité (1 Inconscient,2 Résistant,3 Neutre,4 Favorable,5 Moteur), attentes, stratégie
STAKEHOLDERS = [
("S01","Direction générale / CODIR",5,5,4,5,"Rentabilité, respect du budget et des délais","Gérer de près : revue mensuelle, dashboard exécutif"),
("S02","Banques & financeurs",5,4,4,4,"Respect des covenants (DSCR), reporting trimestriel","Gérer de près : reporting financier, visites de chantier"),
("S03","Chef de projet / PMO",4,5,5,5,"Clarté du mandat, moyens, décisions rapides","Impliquer en continu"),
("S04","Maître d'œuvre (architecte + BET)",4,5,4,5,"Études validées à temps, honoraires, périmètre stable","Gérer de près : revues de conception"),
("S05","Entreprise gros œuvre",3,5,3,4,"Paiements à temps, accès chantier, plans fiables","Informer et motiver : réunions hebdo"),
("S06","Charpentier métallique",3,5,3,4,"Commande ferme, acomptes, planning de montage","Informer et motiver"),
("S07","Intégrateur WMS / automatisation",3,4,3,4,"Spécifications stables, accès site, interfaces ERP","Informer : ateliers de conception"),
("S08","Agence Urbaine / Rokhas / Commune",5,2,3,4,"Dossier conforme, respect des PLU et normes","Maintenir satisfait : dépôt anticipé, suivi"),
("S09","Protection civile / Inspection du travail",4,2,3,4,"Conformité sécurité incendie et Code du travail","Maintenir satisfait : audits préventifs"),
("S10","Gestionnaire de réseaux (élec./eau)",3,2,2,3,"Demandes de raccordement anticipées","Surveiller : calendrier de raccordement"),
("S11","Assureurs (TRC, décennale)",3,3,3,4,"Plan de prévention, conformité, déclarations","Surveiller : audits de risque"),
("S12","Riverains & collectivité",2,4,2,4,"Nuisances limitées, circulation, emploi local","Informer : réunions publiques, charte chantier"),
("S13","Clients logistiques futurs (locataires)",3,4,2,4,"Date de livraison, capacités, services","Impliquer : pré-commercialisation, visites"),
("S14","Bureau de contrôle",3,3,4,4,"Accès aux contrôles, documents à jour","Surveiller : planning des contrôles"),
("S15","Coordinateur SPS / HSE",3,4,4,5,"Plan de prévention appliqué, formation","Impliquer"),
]

# --- Qualité
NCR_CAUSES = [("Béton : résistance / ségrégation",9),("Soudures charpente",7),("Étanchéité toiture",6),("Planéité dallage",5),("Documentation manquante",4),("Réseau incendie : essais",3),("Peinture / finitions",3),("Autres",1)]
COQ = dict(prevention=1.15e6, appraisal=1.60e6, internal_failure=0.95e6, external_failure=0.30e6)  # MAD (à date d'état)
def concrete_samples(seed=7):
    rng = np.random.default_rng(seed)
    x = rng.normal(36.0, 2.6, 30); x[17] -= 4.5      # un lot anormal (maintenance du malaxeur)
    return np.round(x, 1)

# --- Communication
COMM_PLAN = [  # information, destinataires, fréquence, canal, responsable
("Rapport d'avancement chantier","MOE, GO, PMO","Hebdomadaire","Réunion de chantier + CR","Conducteur travaux"),
("Tableau de bord CODIR (EVM, risques)","CODIR, DAF","Mensuel","Dashboard + comité de pilotage","Chef de projet"),
("Reporting financier bancaire","Banques","Trimestriel","Rapport + visite","DAF"),
("Registre des risques mis à jour","Équipe projet, CODIR","Bimensuel","Atelier risques","PMO"),
("Bulletin riverains","Riverains, commune","Mensuel","Affichage + réunion","Chef de projet"),
("Rapport HSE","Direction, SPS, inspection","Hebdomadaire","Causerie sécurité + registre","Coordinateur HSE"),
("Demandes de changement","Comité des changements","À l'événement","Formulaire + registre","PMO"),
("Alertes d'escalade (CPI/SPI < seuil)","CODIR → Sponsor","À l'événement (24 h)","Email + réunion d'urgence","Chef de projet"),
]

# --- Exigences (traçabilité) : id, exigence, source, lot WBS (activités), critère de test
REQUIREMENTS = [
("Q01","Surface utile de 15 000 m² et hauteur libre ≥ 12 m","Direction","C04,C05","Métré de réception"),
("Q02","Capacité de stockage +40 % vs site actuel","Direction","E01,E02","Comptage des positions palettes"),
("Q03","Dallage industriel planéité FM2, charge 5 t/m²","Exploitation","C03","Mesures de planéité et essais de charge"),
("Q04","Quais de chargement (≥ 18) avec niveleurs","Exploitation","C06,E05","Essai de fonctionnement"),
("Q05","Résistance béton ≥ 30 MPa à 28 jours (RC28)","MOE / NM 10.1.008","B04,C03","Essais d'écrasement"),
("Q06","Conformité parasismique RPS 2000","Réglementation","B04,C04","Note de calcul visée"),
("Q07","Sprinklers conformes à la Protection civile","Réglementation","D01,F01","PV d'essai hydraulique"),
("Q08","Désenfumage et compartimentage incendie","Réglementation","D03,F01","PV de réception du bureau de contrôle"),
("Q09","Étanchéité toiture garantie 10 ans","Assureurs","C05","Essai d'arrosage + garantie"),
("Q10","Raccordement électrique BT/HT dimensionné pour l'automatisation","Exploitation","D02","Rapport Consuel/organisme"),
("Q11","Système WMS interfacé à l'ERP","Direction / Exploitation","E04,F02","Recette SAT"),
("Q12","Convoyeurs de tri ≥ 4 000 colis/heure","Exploitation","E03","Essai de performance FAT/SAT"),
("Q13","Rayonnages conformes à la norme de charge","Exploitation","E01,E02","Certificat de conformité"),
("Q14","Infrastructure réseau/RF avec couverture complète","DSI","E06","Test de couverture"),
("Q15","Plan HSE/PSH et coordination sécurité","Code du travail (loi 65-99)","A10,B01","Audits HSE"),
("Q16","Étude d'impact environnemental validée","Loi 12-03","A06","Décision d'acceptabilité"),
("Q17","Permis de construire (Rokhas)","Urbanisme","A05","Autorisation délivrée"),
("Q18","Assurances TRC et décennale","Assureurs / DOC art. 769","A10","Polices signées"),
("Q19","VRD, voirie poids lourds et parkings","Exploitation","B05,D06","PV de réception VRD"),
("Q20","Bureaux et locaux sociaux conformes","Code du travail","D04","Visite de conformité"),
("Q21","Dossier des ouvrages exécutés (DOE) numérique","MOA","F05","Revue documentaire"),
("Q22","Formation des équipes d'exploitation","Direction exploitation","F04","Feuilles de présence + évaluation"),
]
CHANGES = [  # id, date (semaine), objet, impact coût (MAD), impact délai (sem.), statut, décision
("CH01",12,"Ajout d'une dalle renforcée pour allée automatisée",420_000,1,"Approuvé","CODIR"),
("CH02",15,"Remplacement du bardage par panneaux sandwich 100 mm",-180_000,0,"Approuvé","Comité de pilotage"),
("CH03",19,"Études complémentaires du sol (sondages)",350_000,0,"Approuvé","Chef de projet"),
("CH04",22,"Révision du prix de l'acier (clause)",960_000,0,"Approuvé","CODIR"),
("CH05",26,"Extension des quais (+4)",640_000,2,"Rejeté","CODIR"),
("CH06",29,"Éclairage LED haute efficacité",210_000,0,"Approuvé","Comité de pilotage"),
("CH07",33,"Câblage fibre supplémentaire pour WMS",95_000,0,"Approuvé","Chef de projet"),
("CH08",37,"Poste de transformation dédié",780_000,3,"En analyse","Comité de pilotage"),
]
DECISIONS = [
("D01",2,"Choix du site de Tanger et de l'emprise de 15 000 m²","CODIR"),("D02",4,"Mode de réalisation : lots séparés (GO, charpente, MEP, équipements)","CODIR"),
("D03",8,"Gel du périmètre à l'APD","Comité de pilotage"),("D04",14,"Dépôt anticipé du dossier Rokhas","Chef de projet"),
("D05",18,"Attribution du lot gros œuvre","CODIR"),("D06",20,"Pré-commande de l'acier (3 mois avant besoin)","CODIR"),
("D07",24,"Couverture de change sur 60 % des équipements","DAF"),("D08",28,"Attribution du lot charpente métallique","CODIR"),
("D09",31,"Contingence consommée à 25 % : revue mensuelle renforcée","Comité de pilotage"),("D10",36,"Report de l'extension des quais à la phase 2","CODIR"),
]
BENEFITS = [  # indicateur, cible, unité, valeur actuelle (illustrative), horizon
("Capacité de stockage (positions palettes)",1.40,"x vs actuel",1.00,"Mise en service"),
("Taux d'occupation année 4",0.90,"%",0.0,"Année 4"),
("EBITDA année 4 (M DH)",21.5,"M DH",0.0,"Année 4"),
("VAN du projet (M DH)",9.0,"M DH",None,"Revue annuelle"),
("Délai de mise en service (mois)",18,"mois",None,"Mise en service"),
("Taux de conformité au premier contrôle",0.95,"%",0.896,"Continu"),
]
