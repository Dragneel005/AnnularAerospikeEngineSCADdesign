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
eps_design = 40.0      #design area ratio

#tune mixing ration sweep O/F rations to find peak

ox_fl = np.linspace(1.5, 5.5, 100)

pamb = isObj.estimate_Ambient_Isp(Pc=chamber_pressure, )

result = []
for mr in  ox_fl:
    try:
        eps_ideal = isObj.get_eps
        isp_vac, cstar, Tc = isObj.get_IvacCstrTc(Pc=chamber_pressure, MR=mr, eps=eps_design)
        isp_del = isObj.get_Isp(Pc=chamber_pressure, MR=mr, eps=eps_design)
        cf = isObj.get_PambCf(Pamb=14.7, Pc=chamber_pressure, MR=mr, eps=eps_design)



    except Exception as e:
        pass




