"""Dimensionless 2D proton-vibration wavepacket reference simulator.

Finite-difference time-dependent Schrodinger equation on a bounded q,Q grid.
This is a numerical research fixture, not a parameterized molecule or DNA model.
"""
from __future__ import annotations
import math

def _real(name, x, positive=False, nonnegative=False):
    if isinstance(x, bool) or not isinstance(x, (int, float)) or not math.isfinite(x):
        raise ValueError(f"{name} must be finite and real")
    x=float(x)
    if positive and x <= 0: raise ValueError(f"{name} must be positive")
    if nonnegative and x < 0: raise ValueError(f"{name} must be non-negative")
    return x

def _norm(psi, dq, dQ):
    return sum(abs(v)**2 for row in psi for v in row)*dq*dQ

def simulate_proton_vibration(*, q_extent=4.0, Q_extent=4.0, n_q=25, n_Q=25,
    mass_q=1.0, mass_Q=1.0, well_separation=1.5, barrier=1.0,
    omega_v=1.0, coupling=0.0, duration=0.1, dt=0.0002):
    """Propagate a Gaussian packet for H=Tq+TQ+V(q,Q), with hbar=1.

    V=barrier*(q^2-a^2)^2/(4*a^4)+mass_Q*omega_v^2*Q^2/2
      + coupling*q*Q. All quantities are dimensionless and user-scaled.
    Dirichlet boundaries are imposed by zero-valued edge points.
    """
    q_extent=_real("q_extent",q_extent,positive=True); Q_extent=_real("Q_extent",Q_extent,positive=True)
    mass_q=_real("mass_q",mass_q,positive=True); mass_Q=_real("mass_Q",mass_Q,positive=True)
    well_separation=_real("well_separation",well_separation,positive=True)
    barrier=_real("barrier",barrier,nonnegative=True); omega_v=_real("omega_v",omega_v,nonnegative=True)
    coupling=_real("coupling",coupling); duration=_real("duration",duration,positive=True); dt=_real("dt",dt,positive=True)
    if type(n_q) is not int or type(n_Q) is not int or not (9<=n_q<=81 and 9<=n_Q<=81):
        raise ValueError("n_q and n_Q must be integers from 9 to 81")
    dq=2*q_extent/(n_q-1); dQ=2*Q_extent/(n_Q-1)
    qs=[-q_extent+i*dq for i in range(n_q)]; Qs=[-Q_extent+j*dQ for j in range(n_Q)]
    a=well_separation/2
    V=[[barrier*(q*q-a*a)**2/(4*a**4)+0.5*mass_Q*omega_v**2*Q*Q+coupling*q*Q
        for Q in Qs] for q in qs]
    # Initial normalized separable Gaussian packet centered in the left well.
    psi=[[complex(math.exp(-((q+a)**2+Q*Q)/1.0),0.0) for Q in Qs] for q in qs]
    norm0=_norm(psi,dq,dQ); psi=[[v/math.sqrt(norm0) for v in row] for row in psi]
    def H_apply(state):
        out=[[0j]*n_Q for _ in range(n_q)]
        for i in range(1,n_q-1):
            for j in range(1,n_Q-1):
                lapq=(state[i+1][j]-2*state[i][j]+state[i-1][j])/(dq*dq)
                lapQ=(state[i][j+1]-2*state[i][j]+state[i][j-1])/(dQ*dQ)
                out[i][j]=-(lapq/(2*mass_q)+lapQ/(2*mass_Q))+V[i][j]*state[i][j]
        return out
    def deriv(state):
        h=H_apply(state)
        return [[-1j*v for v in row] for row in h]
    def combine(s, terms):
        return [[s[i][j]+sum(c*k[i][j] for c,k in terms) for j in range(n_Q)] for i in range(n_q)]
    steps=math.ceil(duration/dt); h=duration/steps
    if steps>200000: raise ValueError("requested propagation exceeds 200000 steps")
    initial_norm=_norm(psi,dq,dQ)
    for _ in range(steps):
        k1=deriv(psi); k2=deriv(combine(psi,[(h/2,k1)]))
        k3=deriv(combine(psi,[(h/2,k2)])); k4=deriv(combine(psi,[(h,k3)]))
        psi=combine(psi,[(h/6,k1),(h/3,k2),(h/3,k3),(h/6,k4)])
    final_norm=_norm(psi,dq,dQ)
    left=right=0.0
    for i,q in enumerate(qs):
        for j in range(n_Q):
            p=abs(psi[i][j])**2*dq*dQ
            if q<0: left+=p
            else: right+=p
    return {"model":"dimensionless_2d_proton_vibration_tdse",
      "equation":"i*dpsi/dt=[-d2_q/(2*m_q)-d2_Q/(2*m_Q)+V(q,Q)]psi; hbar=1",
      "potential":"barrier*(q^2-a^2)^2/(4*a^4)+m_Q*omega_v^2*Q^2/2+coupling*q*Q",
      "parameters":{"q_extent":q_extent,"Q_extent":Q_extent,"n_q":n_q,"n_Q":n_Q,
        "mass_q":mass_q,"mass_Q":mass_Q,"well_separation":well_separation,"barrier":barrier,
        "omega_v":omega_v,"coupling":coupling,"duration":duration,"dt_actual":h},
      "observables":{"norm_initial":initial_norm,"norm_final":final_norm,
        "norm_drift":final_norm-initial_norm,"left_probability":left,"right_probability":right},
      "limitations":["dimensionless toy model; no molecular parameters supplied",
        "no photons, electronic states, solvent bath, or decoherence in this module",
        "finite-difference Dirichlet box; grid and timestep convergence required",
        "not evidence of proton tunneling in DNA or a DNA walker"]}
