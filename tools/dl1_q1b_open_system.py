"""LUMEN-DL1 Q1B-03 reduced electronic Lindblad benchmark.

Owner/originator: Jemeill Llamar Jones.
This is a reduced two-level electronic subsystem, not yet the full
proton-vibration density operator. hbar=1; rotating-frame Hamiltonian.
"""
from __future__ import annotations
import math

def _finite(name,x,nonnegative=False):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x):
        raise ValueError(f"{name} must be finite")
    x=float(x)
    if nonnegative and x<0: raise ValueError(f"{name} must be non-negative")
    return x

def simulate_open_two_level(*,duration=10.0,dt=0.002,detuning=0.0,
    rabi_peak=0.2,pulse_center=5.0,pulse_width=1.0,phase=0.0,
    dephasing_rate=0.0,relaxation_rate=0.0,initial_excited=0.0):
    """Integrate a driven two-level Lindblad master equation.

    H(t)=[[0, Omega(t)e^{-i phase}/2],[Omega(t)e^{i phase}/2, detuning]]
    with Gaussian Omega(t). Rates are dimensionless inverse-time units.
    """
    vals={k:_finite(k,v,k in ("dt","pulse_width","dephasing_rate","relaxation_rate"))
      for k,v in dict(duration=duration,dt=dt,detuning=detuning,rabi_peak=rabi_peak,
        pulse_center=pulse_center,pulse_width=pulse_width,phase=phase,
        dephasing_rate=dephasing_rate,relaxation_rate=relaxation_rate,
        initial_excited=initial_excited).items()}
    if vals["duration"]<=0 or vals["dt"]<=0 or vals["pulse_width"]<=0:
        raise ValueError("duration, dt and pulse_width must be positive")
    if not 0<=vals["initial_excited"]<=1:
        raise ValueError("initial_excited must lie in [0,1]")
    steps=math.ceil(vals["duration"]/vals["dt"])
    if steps>500000: raise ValueError("propagation exceeds 500000 steps")
    h=vals["duration"]/steps
    # Matrix represented as tuple of tuples; rho is Hermitian and trace one.
    e=vals["initial_excited"]
    rho=((complex(1-e),0j),(0j,complex(e)))
    def mat_add(a,b): return tuple(tuple(a[i][j]+b[i][j] for j in range(2)) for i in range(2))
    def scale(c,a): return tuple(tuple(c*a[i][j] for j in range(2)) for i in range(2))
    def mm(a,b): return tuple(tuple(sum(a[i][k]*b[k][j] for k in range(2)) for j in range(2)) for i in range(2))
    def deriv(r,t):
        tau=t-vals["pulse_center"]
        omega=vals["rabi_peak"]*math.exp(-0.5*(tau/vals["pulse_width"])**2)
        c=0.5*omega*complex(math.cos(vals["phase"]),-math.sin(vals["phase"]))
        H=((0j,c),(c.conjugate(),complex(vals["detuning"])))
        comm=mat_add(mm(H,r),scale(-1,mm(r,H)))
        out=scale(-1j,comm)
        # Pure dephasing: off-diagonal decay rate gamma_phi.
        gp=vals["dephasing_rate"]
        relax=vals["relaxation_rate"]
        d00=relax*r[1][1].real
        d11=-relax*r[1][1].real
        d01=-(gp+relax/2)*r[0][1]
        dissip=((complex(d00),d01),(d01.conjugate(),complex(d11)))
        return mat_add(out,dissip)
    for n in range(steps):
        t=n*h
        k1=deriv(rho,t)
        k2=deriv(mat_add(rho,scale(h/2,k1)),t+h/2)
        k3=deriv(mat_add(rho,scale(h/2,k2)),t+h/2)
        k4=deriv(mat_add(rho,scale(h,k3)),t+h)
        rho=mat_add(rho,scale(h/6,mat_add(mat_add(k1,scale(2,k2)),mat_add(scale(2,k3),k4))))
    p0=rho[0][0].real; p1=rho[1][1].real
    coh=abs(rho[0][1])
    purity=(p0*p0+p1*p1+2*coh*coh)
    return {"model":"reduced_driven_two_level_lindblad",
      "owner_originator":"Jemeill Llamar Jones",
      "equation":"drho/dt=-i[H,rho]+gamma_phi/2*(sigma_z*rho*sigma_z-rho)+gamma_1*(sigma_-rho sigma_+ - {sigma_+sigma_-,rho}/2)",
      "parameters":{**vals,"dt_actual":h,"hbar":1.0},
      "observables":{"ground_population":p0,"excited_population":p1,
        "coherence_magnitude":coh,"purity":purity,"trace":p0+p1,
        "hermiticity_error":abs(rho[1][0]-rho[0][1].conjugate())},
      "limitations":["reduced electronic two-level subsystem only; no nuclear coordinates",
        "rotating-frame, Gaussian-envelope drive; dimensionless parameters",
        "phenomenological Markovian Lindblad bath",
        "no molecular parameter fit, solvent spectral density, or experimental validation",
        "does not yet calculate proton-transfer probability or DNA-walker behavior"]}
