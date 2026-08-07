def throat(C, Pc, MR, eps_ref=40.0, frozen=0, frozenAtThroat=0):
    """Throat properties. Under equilibrium these are independent of eps_ref."""
    f = dict(frozen=frozen, frozenAtThroat=frozenAtThroat)
 
    _, T, _ = C.get_Temperatures(Pc=Pc, MR=MR, eps=eps_ref, **f)
    _, rho, _ = C.get_Densities(Pc=Pc, MR=MR, eps=eps_ref, **f)
    _, a, _ = C.get_SonicVelocities(Pc=Pc, MR=MR, eps=eps_ref, **f)
    _, Cp, _ = C.get_HeatCapacities(Pc=Pc, MR=MR, eps=eps_ref, **f)
    MW, gam_s = C.get_Throat_MolWt_gamma(Pc=Pc, MR=MR, eps=eps_ref,
                                         frozen=frozen)
 
    R_spec = R_U / MW
    return dict(eps=1.0, M=1.0, T=T, P=rho * R_spec * T, rho=rho, a=a, V=a,
                MW=MW, R_spec=R_spec, gam_s=gam_s, Cp=Cp,
                gam_cpcv=Cp / (Cp - R_spec), P_resid=0.0, mflux=rho * a)
 
 
def chamber(C, Pc, MR, eps_ref=40.0):
    """Stagnation conditions, for reference."""
    Tc, _, _ = C.get_Temperatures(Pc=Pc, MR=MR, eps=eps_ref)
    rho, _, _ = C.get_Densities(Pc=Pc, MR=MR, eps=eps_ref)
    MW, gam_s = C.get_Chamber_MolWt_gamma(Pc=Pc, MR=MR, eps=eps_ref)
    return dict(T=Tc, rho=rho, MW=MW, gam_s=gam_s, P=Pc)
