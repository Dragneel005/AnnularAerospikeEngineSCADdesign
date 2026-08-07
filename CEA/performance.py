import numpy as np
import matplotlib.pyplot as plt
from rocketcea.cea_obj_w_units import CEA_Obj
from rocketcea.cea_obj import add_new_fuel
 
try:
    from kneed import KneeLocator
    HAVE_KNEED = True
except ImportError:
    HAVE_KNEED = False
 
G0 = 9.80665          # m/s^2
PSIA = 6894.757       # Pa per psia


def aerospike_perf(C, Pc, MR, eps_design, Pamb, frozen=0, frozenAtThroat=0):
    """Ideal altitude-compensating performance at one ambient pressure.
 
    Below design altitude the plume boundary moves inboard and the engine
    runs matched (eps_eff < eps_design). Above it, the contour runs out and
    it behaves as a fixed nozzle, underexpanded.
    """
    f = dict(frozen=frozen, frozenAtThroat=frozenAtThroat)
 
    if Pamb <= 0.0:
        eps_eff = eps_design
    else:
        eps_matched = C.get_eps_at_PcOvPe(Pc=Pc, MR=MR, PcOvPe=Pc / Pamb, **f)
        eps_eff = min(eps_design, eps_matched)
    eps_eff = max(eps_eff, 1.0001)
 
    IspVac, cstar, Tc = C.get_IvacCstrTc(Pc=Pc, MR=MR, eps=eps_eff)
 
    CFvac = IspVac * G0 / cstar
    CF = CFvac - (Pamb / Pc) * eps_eff
    return dict(eps_eff=eps_eff, CF=CF, CFvac=CFvac,
                Isp=CF * cstar / G0, IspVac=IspVac, cstar=cstar, Tc=Tc)
