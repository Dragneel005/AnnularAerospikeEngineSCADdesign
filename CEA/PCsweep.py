import subprocess
import numpy as np
import matplotlib as plot
from rocketcea.cea_obj import *
from kneed import KneeLocator

#in this file we do a sweep for the chamber pressure using our idealize mizing ration from before

ethanol_card = """
fuel C2H5OH(L) C 2 H 6 O 1
h,cal=-66370.0   t(k)=298.15  rho,g/cc=0.789
"""
add_new_fuel("Ethanol", ethanol_card)

#intialize propellant system
isObj = CEA_Obj(oxName= 'N2O', fuelName='Ethanol')             #declare a cea object and define your oxidizer and liquid fuel

#intialize rocket parameters
chamber_pressure = 435 #in psia roughly 30 bars
eps_design = 40.0      #design area ratio we will call this the intial rough esitmate and sweep for this later
pamb = 14.7              #ins psia we will set this as our intial ambient pressure

MR = 4.5

PC_array = np.linspace(100,1000,50)

result = []

for pc in PC_array:
    try:
        PcOPe = pc / pamb
        eps_des = isObj.get_eps_at_PcOvPe(Pc=pc,MR=MR,PcOvPe=PcOPe)

        isp_vac, cstar, Tc = isObj.get_IvacCstrTc(Pc=pc, MR=MR, eps=eps_des)
        cf,cfamb,mode = isObj.get_PambCf(Pamb=14.7, Pc=chamber_pressure, MR=MR, eps=eps_des)
        
        isp_sea = cf * cstar / 32.174 

        result.append({
            "Pc": pc,
            "eps": eps_des,
            "cstar": cstar,
            "isp_vac": isp_vac,
            "isp_sea": isp_sea,
            "Tc": Tc,
            "mode": mode,
        })

    except Exception as e:
        print(f"Pc={pc:.1f} failed: {e}")
        continue

Pc_arr      = np.array([r["Pc"] for r in result])
eps_arr     = np.array([r["eps"] for r in result])
isp_vac_arr = np.array([r["isp_vac"] for r in result])
isp_sea_arr = np.array([r["isp_sea"] for r in result])
cstar_arr   = np.array([r["cstar"] for r in result])
Tc_arr      = np.array([r["Tc"] for r in result])

kl = KneeLocator(Pc_arr, isp_sea_arr, curve='concave', direction='increasing')        #use the kneedle algorithm to idetcy the knee in the graph
Pc_knee = kl.knee
print(f"Knee at Pc = {Pc_knee:.1f} psia")

