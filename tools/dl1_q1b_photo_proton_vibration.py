"""LUMEN-DL1 Q1B-02: coupled optical/electronic/proton-vibration model.

Program owner / originator: Jemeill Llamar Jones.
Dimensionless research fixture; not a fitted DNA or molecular model.

Two nuclear wavefunctions (ground/excited electronic surfaces) are coupled
by a phase-defined semiclassical Gaussian optical pulse:
  i d/dt [psi_g] = [T + V_g, -mu E(t)] [psi_g]
      [psi_e]   [-mu E(t), T + V_e] [psi_e]
with hbar=1. The field is classical; no quantized photon mode is included.
"""
from __future__ import annotations
import math

def _real(name, value, positive=False, nonnegative=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{name} must be finite and real")
    value = float(value)
    if positive and value <= 0:
        raise ValueError(f"{name} must be positive")
    if nonnegative and value < 0:
        raise ValueError(f"{name} must be non-negative")
    return value

def _norm(state, area):
    return sum(abs(x)**2 for surface in state for row in surface for x in row) * area

def simulate_photo_proton_vibration(*, n_q=17, n_Q=17, q_extent=3.0, Q_extent=3.0,
        mass_q=1.0, mass_Q=1.0, well_separation=1.5, barrier=1.0,
        omega_v=1.0, qv_coupling=0.0, excited_offset=1.0,
        excited_q_shift=0.15, dipole=0.25, field_amplitude=0.2,
        laser_frequency=1.0, pulse_center=0.05, pulse_width=0.03,
        phase=0.0, duration=0.1, dt=0.0001):
    """Propagate coupled ground/excited 2D nuclear wavefunctions.

    All inputs are dimensionless. E(t)=E0 exp[-(t-t0)^2/(2 sigma^2)]
    cos(omega_L*(t-t0)+phase); H_ge=-dipole*E(t).
    """
    if type(n_q) is not int or type(n_Q) is not int or not (9 <= n_q <= 41 and 9 <= n_Q <= 41):
        raise ValueError("n_q and n_Q must be integers from 9 to 41")
    vals = {
        "q_extent": _real("q_extent", q_extent, positive=True),
        "Q_extent": _real("Q_extent", Q_extent, positive=True),
        "mass_q": _real("mass_q", mass_q, positive=True),
        "mass_Q": _real("mass_Q", mass_Q, positive=True),
        "well_separation": _real("well_separation", well_separation, positive=True),
        "barrier": _real("barrier", barrier, nonnegative=True),
        "omega_v": _real("omega_v", omega_v, nonnegative=True),
        "qv_coupling": _real("qv_coupling", qv_coupling),
        "excited_offset": _real("excited_offset", excited_offset),
        "excited_q_shift": _real("excited_q_shift", excited_q_shift),
        "dipole": _real("dipole", dipole),
        "field_amplitude": _real("field_amplitude", field_amplitude),
        "laser_frequency": _real("laser_frequency", laser_frequency, nonnegative=True),
        "pulse_center": _real("pulse_center", pulse_center),
        "pulse_width": _real("pulse_width", pulse_width, positive=True),
        "phase": _real("phase", phase),
        "duration": _real("duration", duration, positive=True),
        "dt": _real("dt", dt, positive=True),
    }
    # Resolve the carrier sufficiently to avoid an under-resolved optical drive.
    if vals["laser_frequency"] * vals["dt"] > 0.1:
        raise ValueError("dt is too large for the selected laser_frequency; require omega_L*dt <= 0.1")
    dq = 2 * vals["q_extent"] / (n_q - 1)
    dQ = 2 * vals["Q_extent"] / (n_Q - 1)
    qs = [-vals["q_extent"] + i*dq for i in range(n_q)]
    Qs = [-vals["Q_extent"] + j*dQ for j in range(n_Q)]
    a = vals["well_separation"] / 2
    vg, ve = [], []
    for q in qs:
        rowg, rowe = [], []
        for Q in Qs:
            base = (vals["barrier"]*(q*q-a*a)**2/(4*a**4)
                    + 0.5*vals["mass_Q"]*vals["omega_v"]**2*Q*Q
                    + vals["qv_coupling"]*q*Q)
            rowg.append(base)
            qe = q - vals["excited_q_shift"]
            rowe.append(base + vals["excited_offset"]
                        + vals["barrier"]*((qe*qe-a*a)**2-(q*q-a*a)**2)/(4*a**4))
        vg.append(rowg); ve.append(rowe)
    # Start in the left well on the electronic ground surface.
    psi_g = [[complex(math.exp(-((q+a)**2+Q*Q)), 0.0) for Q in Qs] for q in qs]
    psi_e = [[0j for _ in Qs] for _ in qs]
    area = dq*dQ
    n0 = _norm([psi_g, psi_e], area)
    psi_g = [[z/math.sqrt(n0) for z in row] for row in psi_g]
    state = [psi_g, psi_e]

    def field(t):
        tau = t - vals["pulse_center"]
        envelope = math.exp(-0.5*(tau/vals["pulse_width"])**2)
        return vals["field_amplitude"]*envelope*math.cos(vals["laser_frequency"]*tau+vals["phase"])

    def deriv(s, t):
        out = [[[0j]*n_Q for _ in range(n_q)] for _ in range(2)]
        e_coupling = -vals["dipole"]*field(t)
        for surf, potential in enumerate((vg, ve)):
            other = s[1-surf]
            for i in range(1, n_q-1):
                for j in range(1, n_Q-1):
                    lapq = (s[surf][i+1][j]-2*s[surf][i][j]+s[surf][i-1][j])/(dq*dq)
                    lapQ = (s[surf][i][j+1]-2*s[surf][i][j]+s[surf][i][j-1])/(dQ*dQ)
                    kinetic = -(lapq/(2*vals["mass_q"])+lapQ/(2*vals["mass_Q"]))
                    hpsi = kinetic + potential[i][j]*s[surf][i][j] + e_coupling*other[i][j]
                    out[surf][i][j] = -1j*hpsi
        return out

    def add_scaled(s, terms):
        return [[[s[k][i][j]+sum(c*x[k][i][j] for c,x in terms)
                  for j in range(n_Q)] for i in range(n_q)] for k in range(2)]

    steps = math.ceil(vals["duration"]/vals["dt"])
    h = vals["duration"]/steps
    if steps > 100000:
        raise ValueError("requested propagation exceeds 100000 steps")
    for step in range(steps):
        t = step*h
        k1 = deriv(state, t)
        k2 = deriv(add_scaled(state, [(h/2, k1)]), t+h/2)
        k3 = deriv(add_scaled(state, [(h/2, k2)]), t+h/2)
        k4 = deriv(add_scaled(state, [(h, k3)]), t+h)
        state = add_scaled(state, [(h/6,k1),(h/3,k2),(h/3,k3),(h/6,k4)])

    ng = sum(abs(z)**2 for row in state[0] for z in row)*area
    ne = sum(abs(z)**2 for row in state[1] for z in row)*area
    left = right = 0.0
    for i, q in enumerate(qs):
        for j in range(n_Q):
            p = (abs(state[0][i][j])**2+abs(state[1][i][j])**2)*area
            if q < 0: left += p
            else: right += p
    nf = ng+ne
    return {
        "model": "dimensionless_coupled_photo_proton_vibration_tdse",
        "owner_originator": "Jemeill Llamar Jones",
        "equation": "i*d(Psi)/dt = [[T+Vg,-mu*E(t)],[-mu*E(t),T+Ve]] Psi; hbar=1",
        "field": "E0*exp(-(t-t0)^2/(2*sigma^2))*cos(omega_L*(t-t0)+phase)",
        "parameters": {**vals, "dt_actual": h, "n_q": n_q, "n_Q": n_Q},
        "observables": {
            "ground_population": ng, "excited_population": ne,
            "total_norm_initial": 1.0, "total_norm_final": nf,
            "norm_drift": nf-1.0, "left_probability": left, "right_probability": right,
            "field_at_pulse_center": field(vals["pulse_center"])
        },
        "limitations": [
            "dimensionless model parameters are illustrative, not measured molecular values",
            "semiclassical optical field; no quantized photon mode or cavity",
            "no solvent bath, Lindblad decoherence, temperature, or realistic molecular geometry",
            "electronic surfaces are analytic toy potentials, not quantum-chemistry results",
            "grid, timestep, box-size, and propagation convergence remain to be demonstrated",
            "not evidence of quantum-assisted DNA-walker locomotion or a biological mechanism"
        ]
    }
