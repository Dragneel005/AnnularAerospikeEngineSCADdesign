import subprocess
import numpy as np
import matplotlib as plot
from rocketcea.cea_obj import *

#define the ethanol card and enthalpy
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


#tune mixing ration sweep O/F rations to find peak

def MRsweep(isObj, chamber_pressure, eps_design, pamb):
    ox_fl = np.linspace(1.5, 8, 100)


    #sweep for the optimized mixing ration at cstar, isp_sea, isp_vacuum
    result = []
    for mr in  ox_fl:
        try:
            isp_vac, cstar, Tc = isObj.get_IvacCstrTc(Pc=chamber_pressure, MR=mr, eps=eps_design) 
            cf,cfamb,mode = isObj.get_PambCf(Pamb=14.7, Pc=chamber_pressure, MR=mr, eps=eps_design)

            isp_sea = cf * cstar / 32.174                  #convert characteristic velocity(ft/s),thrust coeficent(ft/s^2) into specific impulse at sea level (s)

            result.append({
                "MR":mr,
                "cstar":cstar,
                "isp_vac":isp_vac,
                "cf": cf,
                "isp_sea": isp_sea,
                "Tc": Tc,
                "mode" : mode
            })


        except Exception as e:
            print(f"MR={mr:.3f} failed: {e}")
            pass

    mr_arr = np.array([r["MR"] for r in result])
    isp_vac_arr = np.array([r["isp_vac"] for r in result])
    isp_sea_arr = np.array([r["isp_sea"] for r in result])
    cstar_arr = np.array([r["cstar"] for r in result])
    Tc_arr = np.array([r["mode"] for r in result])

    best_vac_idx = np.argmax(isp_vac_arr)
    best_sea_idx = np.argmax(isp_sea_arr)
    best_cstar_idx = np.argmax(cstar_arr)

    prev_mode = None
    for r in result:
        if r["mode"] != prev_mode:
            print(f"Mode change at MR={r['MR']:.3f}: now '{r['mode']}'")
            prev_mode = r["mode"]

    print(f"Best MR for vacuum Isp: {mr_arr[best_vac_idx]:.3f} -> {isp_vac_arr[best_vac_idx]:.1f} s")
    print(f"Best MR for sea-level Isp: {mr_arr[best_sea_idx]:.3f} -> {isp_sea_arr[best_sea_idx]:.1f} s")
    print(f"Best MR for c*: {mr_arr[best_cstar_idx]:.3f} -> {cstar_arr[best_cstar_idx]:.1f} ft/s")


