"""DL1-Q1 minimal open-quantum-system reference model."""
from __future__ import annotations
import math

def _v(name, value, nonnegative=False):
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be finite")
    value=float(value)
    if nonnegative and value<0: raise ValueError(f"{name} must be non-negative")
    return value

def simulate_two_level_dephasing(*,omega,gamma,initial_bloch,duration,dt):
    """Dimensionless H=(hbar*omega/2)*sigma_x with Markovian pure dephasing."""
    omega=_v("omega",omega); gamma=_v("gamma",gamma,True)
    duration=_v("duration",duration,True); dt=_v("dt",dt)
    if duration<=0 or dt<=0: raise ValueError("duration and dt must be positive")
    if not isinstance(initial_bloch,(tuple,list)) or len(initial_bloch)!=3:
        raise ValueError("initial_bloch must contain three values")
    s=tuple(_v(f"initial_bloch[{i}]",v) for i,v in enumerate(initial_bloch))
    if sum(v*v for v in s)>1+1e-12: raise ValueError("initial state outside physical Bloch ball")
    def rhs(q):
        x,y,z=q
        return (-gamma*x,-gamma*y-omega*z,omega*y)
    def add(a,b,h): return tuple(a[i]+h*b[i] for i in range(3))
    points=[{"time":0.0,"bloch":s,"purity":(1+sum(v*v for v in s))/2}]
    t=0.0
    while t<duration-1e-14:
        h=min(dt,duration-t); k1=rhs(s); k2=rhs(add(s,k1,h/2))
        k3=rhs(add(s,k2,h/2)); k4=rhs(add(s,k3,h))
        s=tuple(s[i]+h*(k1[i]+2*k2[i]+2*k3[i]+k4[i])/6 for i in range(3))
        t+=h; n2=sum(v*v for v in s)
        if n2>1+1e-8: raise ArithmeticError("state left physical Bloch ball; reduce dt")
        points.append({"time":t,"bloch":s,"purity":(1+n2)/2})
    return {"model":"two_level_transverse_hamiltonian_with_markovian_pure_dephasing",
      "parameters":{"omega_inverse_time":omega,"gamma_inverse_time":gamma,"duration":duration,"dt":dt},
      "initial_bloch":tuple(_v("initial",v) for v in initial_bloch),"points":points,
      "diagnostics":{"trace_preserving_by_bloch_representation":True,"bloch_ball_checked":True,
        "minimum_purity":min(p["purity"] for p in points),"maximum_purity":max(p["purity"] for p in points),
        "biological_parameters_supplied":False,"experimental_fit_performed":False},
      "limitations":["dimensionless reference only","not a DNA molecule or walker model",
        "Markovian pure-dephasing approximation only","no proton-transfer barrier modeled",
        "no biological coherence or quantum advantage established"]}
