"""Hypothèses générales du projet (SOURCE UNIQUE). Toutes les données sont FICTIVES / PÉDAGOGIQUES,
construites à partir du cadrage des documents de l'étudiant (entrepôt 15 000 m², 18 mois, Tanger)."""
from datetime import date

PROJECT = dict(
    name="Construction d'un entrepôt logistique de 15 000 m² (Tanger)",
    short="Entrepôt Benchrif",
    start=date(2026, 1, 5),          # lundi
    area_m2=15000,
    duration_months=18,
    duration_weeks=78,               # 18 mois = 78 semaines (4,333 sem./mois)
    status_week=39,                  # date d'état = fin du mois 9
    status_month=9,
    currency="MAD",
    seed=20260105,
    n_sims=10000,
    author="Mohamed Youssef Benchrif",
    tutor="Prof. Rachid EL FELLAHI",
)
WEEKS_PER_MONTH = PROJECT["duration_weeks"] / PROJECT["duration_months"]

# --- Budget (PMBOK : baseline des coûts = budgets des lots + contingence ; réserve de management hors baseline)
PMB = 80_000_000              # Performance Measurement Baseline = BAC (EVM), hors contingence
CONTINGENCY_PCT = 0.10        # 10 % (diapo 8 du document initial)
CONTINGENCY = PMB * CONTINGENCY_PCT
COST_BASELINE = PMB + CONTINGENCY          # 88 M
MGMT_RESERVE = 2_000_000                   # hors baseline (autorisation du sponsor)
FUNDING = COST_BASELINE + MGMT_RESERVE     # 90 M
CBS_SHARE = {"ETU": 0.085, "GO": 0.45, "SO": 0.185, "EQP": 0.28}   # parts du PMB
CBS_LABEL = {"ETU": "Études, ingénierie, permis, assurances & PM", "GO": "Gros œuvre (terrassement→VRD)",
             "SO": "Second œuvre & fluides", "EQP": "Équipements & automatisation (racking, WMS)"}
BUILDING_SHARE = CBS_SHARE["ETU"] + CBS_SHARE["GO"] + CBS_SHARE["SO"]   # amortissable 20 ans
EQUIP_SHARE = CBS_SHARE["EQP"]                                            # amortissable 10 ans
DELAY_COST_PER_MONTH = 350_000   # frais de chantier/MOE/PM prolongés (MAD / mois de retard)
MATERIAL_EXPOSURE = 0.30         # part du coût GO+SO sensible au prix acier/béton

# --- Exploitation (10 ans)
OPS = dict(
    horizon_years=10,
    occupancy_ramp=[0.55, 0.75, 0.85, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90, 0.90],
    tariff_storage=800.0,      # MAD / m² occupé / an (≈ 67 MAD/m²/mois), à la mise en service
    tariff_services=2400.0,    # MAD / m² occupé / an (manutention, préparation de commandes, VAS : modèle 3PL)
    price_inflation=0.02,
    cost_inflation=0.025,
    fixed_opex=dict(personnel=5_200_000, energie=1_400_000, maintenance_GER=800_000, assurances=500_000,
                    IT_WMS=900_000, frais_generaux=1_400_000, taxes_locales=500_000),
    var_cost_per_m2=1100.0,    # MAD / m² occupé / an (intérimaires, consommables, énergie variable)
    tax_rate=0.20,             # IS 20 % (<100 M DH de bénéfice ; LF 2023→2026) — à valider
    bfr_pct=0.08,              # BFR = 8 % du chiffre d'affaires
    dep_building_years=20,
    dep_equipment_years=10,
    residual_building_pct=1.00,   # valeur de revente à N=10 = coût bâtiment (inflation ≈ vétusté)
    nbv_building_end=0.50,        # VNC bâtiment à N=10
)
# --- Financement / WACC
FIN = dict(equity_pct=0.45, debt_pct=0.55, kd=0.060, rf=0.038, erp=0.065, beta_u=0.85, size_premium=0.020,
           debt_years=10, upfront_fee=0.01)

SCENARIOS = {  # multiplicateurs appliqués au cas central
    "Pessimiste": dict(capex_mult=1.10, delay_m=4, price_mult=0.95, vol_mult=0.90, opex_mult=1.05, wacc_shift=0.008, rv_mult=0.90, kd_shift=0.012),
    "Central":    dict(capex_mult=1.00, delay_m=1, price_mult=1.00, vol_mult=1.00, opex_mult=1.00, wacc_shift=0.000, rv_mult=1.00, kd_shift=0.0),
    "Optimiste":  dict(capex_mult=0.95, delay_m=0, price_mult=1.03, vol_mult=1.03, opex_mult=0.97, wacc_shift=-0.004, rv_mult=1.05, kd_shift=-0.004),
}
THRESHOLDS = dict(cpi_warn=0.95, cpi_crit=0.90, spi_warn=0.95, spi_crit=0.90, eac_over_bac_warn=0.05, eac_over_bac_crit=0.10,
                  risk_critical_score=15, dscr_min=1.20, contingency_burn_warn=0.60)
