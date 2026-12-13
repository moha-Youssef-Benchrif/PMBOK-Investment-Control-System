import sys, traceback
from viz_common import *
import charts_a
from models.results import compute_all

R = compute_all()
fns = [charts_a.c_scurve, charts_a.c_cpi_spi, charts_a.c_waterfall, charts_a.c_cashflows, charts_a.c_npv_rate, charts_a.c_tornado, charts_a.c_mc_hist,
       charts_a.c_mc_cdf, charts_a.c_fan, charts_a.c_box, charts_a.c_riskmap, charts_a.c_matrix_npv, charts_a.c_surface, charts_a.c_scen,
       charts_a.c_pareto, charts_a.c_control, charts_a.c_conformity, charts_a.c_coq, charts_a.c_sankey]
try:
    import charts_b
    fns += charts_b.ALL
except ImportError:
    pass
for fn in fns:
    try:
        fn(R); print("ok", fn.__name__)
    except Exception as e:
        print("FAIL", fn.__name__, e); traceback.print_exc()
finish_catalog()
