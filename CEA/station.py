import csv
import math
 
import numpy as np
import matplotlib.pyplot as plt
from rocketcea.cea_obj_w_units import CEA_Obj
from rocketcea.cea_obj import add_new_fuel
 
try:
    from kneed import KneeLocator
    HAVE_KNEED = True
except ImportError:
    HAVE_KNEED = False
 
G0 = 9.80665            # m/s^2
PSIA = 6894.757         # Pa per psia
R_U = 8314.462618       # J/(kmol*K)

def station(C, Pc, MR, eps, frozen=0, frozenAtThroat=0):
    """Gas properties at the station whose area ratio is `eps`.
 
    RocketCEA defines its 'exit' station by the eps argument, so sweeping eps
    and reading the exit getters walks you down the nozzle.
 
    Pressure is recovered from P = rho*R_u*T/MW, exact within CEA's own
    thermally-perfect assumption, and cross-checked against get_PcOvPe().
    """
    f = dict(frozen=frozen, frozenAtThroat=frozenAtThroat)
 
    _, _, T = C.get_Temperatures(Pc=Pc, MR=MR, eps=eps, **f)
    _, _, rho = C.get_Densities(Pc=Pc, MR=MR, eps=eps, **f)
    _, _, a = C.get_SonicVelocities(Pc=Pc, MR=MR, eps=eps, **f)
    _, _, Cp = C.get_HeatCapacities(Pc=Pc, MR=MR, eps=eps, **f)
    MW, gam_s = C.get_exit_MolWt_gamma(Pc=Pc, MR=MR, eps=eps, **f)
    M = C.get_MachNumber(Pc=Pc, MR=MR, eps=eps, **f)
 
    R_spec = R_U / MW
    P = rho * R_spec * T
    P_check = Pc / C.get_PcOvPe(Pc=Pc, MR=MR, eps=eps, **f)
 
    return dict(eps=eps, M=M, T=T, P=P, rho=rho, a=a, V=M * a, MW=MW,
                R_spec=R_spec, gam_s=gam_s, Cp=Cp,
                gam_cpcv=Cp / (Cp - R_spec),
                P_resid=abs(P - P_check) / P_check,
                mflux=rho * M * a)
