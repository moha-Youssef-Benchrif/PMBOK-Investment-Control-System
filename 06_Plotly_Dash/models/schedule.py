"""CPM / PERT : passes avant-arrière, marges, chemin critique, simulation vectorisée, crashing (LP) et nivellement (CP-SAT)."""
import numpy as np, pandas as pd
from .config import *
from .dataset import activities, RESOURCES

def pert(df):
    df = df.copy()
    df["te"] = (df.O + 4*df.M + df.P) / 6
    df["var"] = ((df.P - df.O) / 6) ** 2
    return df

def _order(df):
    ids = list(df.id); preds = {r.id: [p for p in r.preds.split(",") if p] for r in df.itertuples()}
    done, order = set(), []
    while len(order) < len(ids):
        for i in ids:
            if i not in done and all(p in done for p in preds[i]):
                order.append(i); done.add(i)
    return order, preds

def cpm(df, dur_col="M"):
    """Retourne df avec ES, EF, LS, LF, TF (marge totale), FF (marge libre), critical. Relations FS sans décalage."""
    df = df.copy().set_index("id")
    order, preds = _order(df.reset_index())
    succ = {i: [] for i in df.index}
    for i, ps in preds.items():
        for p in ps: succ[p].append(i)
    d = df[dur_col].astype(float)
    ES, EF = {}, {}
    for i in order:
        ES[i] = max([EF[p] for p in preds[i]], default=0.0); EF[i] = ES[i] + d[i]
    T = max(EF.values())
    LS, LF = {}, {}
    for i in reversed(order):
        LF[i] = min([LS[s] for s in succ[i]], default=T); LS[i] = LF[i] - d[i]
    out = df.copy()
    out["dur"] = d; out["ES"] = pd.Series(ES); out["EF"] = pd.Series(EF); out["LS"] = pd.Series(LS); out["LF"] = pd.Series(LF)
    out["TF"] = out.LS - out.ES
    out["FF"] = [min([ES[s] for s in succ[i]], default=T) - EF[i] for i in out.index]
    out["critical"] = out.TF.abs() < 1e-9
    out["succ"] = [",".join(succ[i]) for i in out.index]
    return out.reset_index(), T

def critical_path(c):
    return list(c[c.critical].sort_values("ES").id)

def pert_stats(c_te, c_base_T):
    """Durée espérée du chemin critique PERT, variance, P(terminer ≤ cible)."""
    from scipy.stats import norm
    cr = c_te[c_te.critical]; mu = cr.dur.sum(); var = cr["var"].sum()
    return mu, var, lambda target: norm.cdf((target - mu) / np.sqrt(var))

def simulate_durations(df, n, rng, z_common=None, rho=0.3, delay_events=None):
    """Durées Beta-PERT échantillonnées (n × m). Copule gaussienne à facteur commun (productivité/météo)."""
    from scipy.stats import beta, norm
    m = len(df)
    zc = rng.standard_normal((n, 1)) if z_common is None else z_common.reshape(-1, 1)
    eps = rng.standard_normal((n, m))
    u = norm.cdf(np.sqrt(rho) * zc + np.sqrt(1 - rho) * eps)
    O, M, P = df.O.values, df.M.values, df.P.values
    a = 1 + 4 * (M - O) / (P - O); b = 1 + 4 * (P - M) / (P - O)
    D = O + (P - O) * beta.ppf(u, a, b)
    if delay_events is not None: D = D + delay_events
    return D

def cpm_vectorized(df, D):
    """Date de fin pour chaque simulation (n,), fréquence de criticité (m,)."""
    ids = list(df.id); idx = {i: k for k, i in enumerate(ids)}
    order, preds = _order(df)
    n = D.shape[0]; EF = np.zeros((n, len(ids))); ES = np.zeros((n, len(ids)))
    for i in order:
        k = idx[i]
        ES[:, k] = np.max([EF[:, idx[p]] for p in preds[i]], axis=0) if preds[i] else 0.0
        EF[:, k] = ES[:, k] + D[:, k]
    T = EF.max(axis=1)
    # criticité : activité sur un chemin critique si ES+marge nulle -> approximation via passe arrière
    succ = {i: [] for i in ids}
    for i, ps in preds.items():
        for p in ps: succ[p].append(i)
    LS = np.zeros((n, len(ids)))
    for i in reversed(order):
        k = idx[i]
        LF = np.min([LS[:, idx[s]] for s in succ[i]], axis=0) if succ[i] else T
        LS[:, k] = LF - D[:, k]
    crit = np.isclose(LS - ES, 0.0, atol=1e-9).mean(axis=0)
    return T, crit

def pert_deadline_probability(c_te):
    mu, var, f = pert_stats(c_te, None); return mu, np.sqrt(var), f

# --- Crashing : LP temps-coût (scipy.optimize.linprog) -----------------------------------------------
NON_CRASHABLE = {"A01","A02","A05","A06","A09","A10","A11","C01","E01","E04"}   # délais administratifs / fabrication / logiciel
def crashing_lp(df, target_T, max_crash_frac=0.25, crash_cost_frac_per_week=0.03):
    """Minimise le coût d'accélération (semaines réduites × 3 % du budget du lot par semaine) pour atteindre target_T.
    Variables : t_i (début), y_i (semaines réduites), T (fin). Programme linéaire résolu par HiGHS."""
    from scipy.optimize import linprog
    ids = list(df.id); m = len(ids); idx = {i: k for k, i in enumerate(ids)}
    d = df.M.values.astype(float); budget = df.budget.values
    slope = crash_cost_frac_per_week * budget
    ymax = np.where(df.id.isin(NON_CRASHABLE).values, 0.0, np.floor(d * max_crash_frac))
    nv = 2*m + 1; c = np.zeros(nv); c[m:2*m] = slope
    A, b = [], []
    order, preds = _order(df)
    for i in ids:
        for p in preds[i]:
            row = np.zeros(nv); row[idx[p]] = 1; row[m + idx[p]] = -1; row[idx[i]] = -1
            A.append(row); b.append(-d[idx[p]])
        row = np.zeros(nv); row[idx[i]] = 1; row[m + idx[i]] = -1; row[-1] = -1
        A.append(row); b.append(-d[idx[i]])
    bounds = [(0, None)]*m + [(0, ymax[k]) for k in range(m)] + [(target_T, target_T)]
    res = linprog(c, A_ub=np.array(A), b_ub=np.array(b), bounds=bounds, method="highs")
    y = res.x[m:2*m] if res.success else np.zeros(m)
    return dict(success=bool(res.success), cost=float(res.fun) if res.success else float("nan"), crash_weeks={i: float(round(v, 2)) for i, v in zip(ids, y)})

# --- Nivellement des ressources : RCPSP CP-SAT (OR-Tools) -----------------------------------------------
def resource_usage(df):
    out = {}
    for r in df.itertuples():
        out[r.id] = {kv.split(":")[0]: float(kv.split(":")[1]) for kv in r.res.split(",") if kv}
    return out

def weekly_load(c, usage, horizon=None):
    horizon = horizon or int(np.ceil(c.EF.max())) + 1
    L = {rid: np.zeros(horizon) for rid, *_ in RESOURCES}
    for r in c.itertuples():
        for rid, u in usage[r.id].items():
            L[rid][int(round(r.ES)):int(round(r.EF))] += u
    return L

def level_rcpsp(c, usage, capacity, time_limit=20, scale=1):
    """Minimise la durée sous contraintes de précédence et de capacité (unités ×10 pour entiers)."""
    from ortools.sat.python import cp_model
    ids = list(c.id); dur = {r.id: int(round(r.dur)) for r in c.itertuples()}
    H = int(sum(dur.values()))
    m = cp_model.CpModel(); S, I = {}, {}
    for i in ids:
        S[i] = m.NewIntVar(0, H, f"s_{i}"); I[i] = m.NewFixedSizeIntervalVar(S[i], dur[i], f"i_{i}")
    for r in c.itertuples():
        for p in [p for p in r.preds.split(",") if p]: m.Add(S[r.id] >= S[p] + dur[p])
    for rid, cap in capacity.items():
        dem = [(I[i], int(round(usage[i].get(rid, 0)*10))) for i in ids if usage[i].get(rid, 0) > 0]
        if dem: m.AddCumulative([x for x, _ in dem], [q for _, q in dem], int(round(cap*10)))
    T = m.NewIntVar(0, H, "T"); m.AddMaxEquality(T, [S[i] + dur[i] for i in ids]); m.Minimize(T)
    s = cp_model.CpSolver(); s.parameters.max_time_in_seconds = time_limit; s.parameters.num_workers = 8; s.parameters.random_seed = 7
    st = s.Solve(m)
    ok = st in (cp_model.OPTIMAL, cp_model.FEASIBLE)
    return dict(status=s.StatusName(st), makespan=s.Value(T) if ok else None,
                start={i: s.Value(S[i]) for i in ids} if ok else None, optimal=(st == cp_model.OPTIMAL))
