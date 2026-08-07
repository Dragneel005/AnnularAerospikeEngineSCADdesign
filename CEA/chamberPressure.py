import numpy as np
import matplotlib.pyplot as plt
from rocketcea.cea_obj_w_units import CEA_Obj
from rocketcea.cea_obj import add_new_fuel
from performance import aerospike_perf
 
try:
    from kneed import KneeLocator
    HAVE_KNEED = True
except ImportError:
    HAVE_KNEED = False
 
G0 = 9.80665          # m/s^2
PSIA = 6894.757       # Pa per psia

def sweep_Pc(C, MR, Pc_psia, Pamb, eps_design=None):
    """If eps_design is None, the nozzle is re-matched to Pamb at every Pc
    (an 'optimum nozzle' curve). If it's a number, the same physical spike is
    flown at every Pc -- which is what you actually build."""
    rows = []
    for p in Pc_psia:
        Pc = p * PSIA
        try:
            if eps_design is None:
                ed = C.get_eps_at_PcOvPe(Pc=Pc, MR=MR, PcOvPe=Pc / Pamb)
            else:
                ed = eps_design
            r = aerospike_perf(C, Pc, MR, ed, Pamb)
            r["Pc_psia"] = p
            r["eps_design"] = ed
            rows.append(r)
        except Exception as e:
            print(f"  Pc={p:.1f} psia failed: {e}")
    return rows
 
 
def find_knee(x, y):
    if not HAVE_KNEED:
        return None
    kl = KneeLocator(np.asarray(x), np.asarray(y),
                     curve="concave", direction="increasing")
    return kl.knee
 
def sweep_PR(C, Pc, MR, eps_design, PR_lo=5.0, PR_hi=3000.0, n=60):
    rows = []
    for PR in np.logspace(np.log10(PR_lo), np.log10(PR_hi), n):
        r = aerospike_perf(C, Pc, MR, eps_design, Pc / PR)
        r["PR"] = PR
        rows.append(r)
    return rows
