from performance import aerospike_perf

def sweep_eps(C, Pc, MR, eps_list, Pamb_sl=101325.0):
    print(f"{'eps':>6} {'Isp_SL':>8} {'Isp_vac':>8} {'eps_eff@SL':>11}")
    print("-" * 36)
    out = []
    for ed in eps_list:
        sl = aerospike_perf(C, Pc, MR, ed, Pamb_sl)
        vac = aerospike_perf(C, Pc, MR, ed, 0.0)
        print(f"{ed:6.0f} {sl['Isp']:8.1f} {vac['Isp']:8.1f} "
              f"{sl['eps_eff']:11.2f}")
        out.append((ed, sl["Isp"], vac["Isp"]))
    return out
