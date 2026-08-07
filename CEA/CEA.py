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

 
 
# --------------------------------------------------------------------------
# Propellants
# --------------------------------------------------------------------------
ethanol_card = """
fuel C2H5OH(L) C 2 H 6 O 1
h,cal=-66370.0   t(k)=298.15  rho,g/cc=0.789
"""
add_new_fuel("Ethanol", ethanol_card)
 
C = CEA_Obj(
    oxName="N2O", fuelName="Ethanol",
    pressure_units="Pa", isp_units="sec", cstar_units="m/s",
    temperature_units="K", density_units="kg/m^3",
    sonic_velocity_units="m/s", specific_heat_units="J/kg K",
)

if __name__ == "__CEA__":
    MR = 4.5
    Pamb_sl = 14.7 * PSIA
    Pc_nom = 435 * PSIA
    eps_design = 40.0
    Pc_psia = np.linspace(100, 1000, 50)
 
    # ---- sweeps ----------------------------------------------------------
    print("=== Pc sweep, FIXED spike (eps = 40) ===")
    fixed = sweep_Pc(C, MR, Pc_psia, Pamb_sl, eps_design=eps_design)
    xf = [r["Pc_psia"] for r in fixed]; yf = [r["Isp"] for r in fixed]
    kf = find_knee(xf, yf)
    print(f"  knee: {kf if kf is None else f'{kf:.1f} psia'}   "
          f"(bound-dependent -- see find_knee docstring)")
 
    print("\n=== Pc sweep, nozzle RE-MATCHED at each Pc ===")
    matched = sweep_Pc(C, MR, Pc_psia, Pamb_sl, eps_design=None)
    xm = [r["Pc_psia"] for r in matched]; ym = [r["Isp"] for r in matched]
    km = find_knee(xm, ym)
    print(f"  knee: {km if km is None else f'{km:.1f} psia'}")
    print(f"  eps range: {matched[0]['eps_design']:.2f} -> "
          f"{matched[-1]['eps_design']:.2f}")
 
    print(f"\n=== Design eps sweep at Pc = {Pc_nom/PSIA:.0f} psia ===")
    sweep_eps(C, Pc_nom, MR, [5, 10, 20, 40, 60, 100])
 
    pr = sweep_PR(C, Pc_nom, MR, eps_design)
 
    # ---- station properties ---------------------------------------------
    ch = chamber(C, Pc_nom, MR, eps_design)
    print(f"\n=== CHAMBER ===  Pc={ch['P']/1e6:.3f} MPa  Tc={ch['T']:.1f} K  "
          f"MW={ch['MW']:.2f}  gam_s={ch['gam_s']:.4f}")
 
    print(f"\n=== STATIONS, shifting equilibrium, eps_design={eps_design:.0f} ===")
    eq = build_table(C, Pc_nom, MR, eps_design, n=40, frozen=0)
    print_table(eq, every=3)
    write_csv(eq, "stations_equilibrium.csv")
 
    print(f"\n=== STATIONS, frozen at throat ===")
    fr = build_table(C, Pc_nom, MR, eps_design, n=40,
                     frozen=1, frozenAtThroat=1)
    print_table(fr, every=3)
    write_csv(fr, "stations_frozen.csv")
 
    # ---- contour-relevant summary ---------------------------------------
    t, e = eq[0], eq[-1]
    print("\n=== CONTOUR INPUTS ===")
    print(f"  throat : M=1.000  T={t['T']:7.1f} K  P={t['P']/1e6:.3f} MPa  "
          f"a={t['a']:.1f} m/s  MW={t['MW']:.2f}  gam_s={t['gam_s']:.4f}")
    print(f"  exit   : M={e['M']:.3f}  T={e['T']:7.1f} K  "
          f"P={e['P']/1e3:.2f} kPa  V={e['V']:.1f} m/s  "
          f"MW={e['MW']:.2f}  gam_s={e['gam_s']:.4f}")
    print(f"  nu_exit = {e['nu_deg']:.2f} deg  ->  spike turning angle "
          f"delta = {e['nu_deg']:.2f} deg")
    print(f"  mu_exit = {e['mu_deg']:.2f} deg")
    dg = 100.0 * (e["gam_s"] - t["gam_s"]) / t["gam_s"]
    print(f"  gam_s drift throat->exit: {t['gam_s']:.4f} -> {e['gam_s']:.4f} "
          f"({dg:+.2f}%)")
    print(f"  max continuity error: "
          f"{max(r['continuity_err'] for r in eq):.2e}")
    print(f"  max pressure residual: {max(r['P_resid'] for r in eq):.2e}")
    if abs(dg) > 2.0:
        print("  -> drift >2%: constant-gamma Angelino is marginal, "
              "consider variable-gamma MOC using the CSV")
 
    # ---- plots -----------------------------------------------------------
    fig, ax = plt.subplots(2, 3, figsize=(16, 8.5))
 
    ax[0, 0].plot(xf, yf, label=f"fixed eps={eps_design:.0f}")
    ax[0, 0].plot(xm, ym, "--", label="re-matched")
    for kk, c in ((kf, "C0"), (km, "C1")):
        if kk:
            ax[0, 0].axvline(kk, color=c, ls=":", alpha=0.7)
    ax[0, 0].set_xlabel("Pc, psia"); ax[0, 0].set_ylabel("Isp SL, s")
    ax[0, 0].legend()
 
    ax[0, 1].plot([r["PR"] for r in pr], [r["Isp"] for r in pr])
    ax[0, 1].set_xscale("log"); ax[0, 1].set_xlabel("Pc/Pamb")
    ax[0, 1].set_ylabel("Isp, s")
 
    ax[0, 2].plot([r["PR"] for r in pr], [r["eps_eff"] for r in pr])
    ax[0, 2].axhline(eps_design, ls="--", color="k", alpha=0.5)
    ax[0, 2].set_xscale("log"); ax[0, 2].set_xlabel("Pc/Pamb")
    ax[0, 2].set_ylabel("effective eps")
 
    E = [r["eps"] for r in eq]
    ax[1, 0].plot(E, [r["gam_s"] for r in eq], label="gam_s (use this)")
    ax[1, 0].plot(E, [r["gam_cpcv"] for r in eq], "--", label="Cp/Cv")
    ax[1, 0].set_xscale("log"); ax[1, 0].set_xlabel("eps")
    ax[1, 0].set_ylabel("gamma"); ax[1, 0].legend()
 
    ax[1, 1].plot(E, [r["T"] for r in eq], label="equilibrium")
    ax[1, 1].plot([r["eps"] for r in fr], [r["T"] for r in fr], "--",
                  label="frozen")
    ax[1, 1].set_xscale("log"); ax[1, 1].set_xlabel("eps")
    ax[1, 1].set_ylabel("T, K"); ax[1, 1].legend()
 
    ax[1, 2].plot([r["M"] for r in eq], [r["nu_deg"] for r in eq])
    ax[1, 2].set_xlabel("Mach"); ax[1, 2].set_ylabel("nu, deg")
 
    for a_ in ax.ravel():
        a_.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig("aerospike_full.png", dpi=140)
    print("\nwrote aerospike_full.png")
