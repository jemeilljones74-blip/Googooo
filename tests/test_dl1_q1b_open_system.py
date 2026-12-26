import pytest
from tools.dl1_q1b_open_system import simulate_open_two_level

def run(**kw):
    args=dict(duration=2.0,dt=0.001,detuning=0.0,rabi_peak=0.0,
              pulse_center=1.0,pulse_width=0.4)
    args.update(kw)
    return simulate_open_two_level(**args)["observables"]

def test_no_drive_no_bath_stationary():
    o=run(initial_excited=0.3)
    assert abs(o["excited_population"]-0.3)<1e-10
    assert abs(o["coherence_magnitude"])<1e-12

def test_dephasing_reduces_coherence():
    o0=run(rabi_peak=0.3,initial_excited=0.5,dephasing_rate=0.0)
    o1=run(rabi_peak=0.3,initial_excited=0.5,dephasing_rate=1.0)
    assert o1["coherence_magnitude"] < o0["coherence_magnitude"]

def test_relaxation_returns_population_to_ground():
    o=run(initial_excited=0.8,relaxation_rate=1.0)
    assert o["excited_population"] < 0.8

def test_trace_and_hermiticity():
    o=run(rabi_peak=0.4,dephasing_rate=0.2,relaxation_rate=0.1)
    assert abs(o["trace"]-1.0)<1e-9
    assert o["hermiticity_error"]<1e-12

def test_purity_physical_bounds():
    o=run(rabi_peak=0.5,dephasing_rate=0.3)
    assert 0.5-1e-8 <= o["purity"] <= 1.0+1e-8

def test_bad_rates_rejected():
    with pytest.raises(ValueError):
        run(dephasing_rate=-0.1)

def test_bad_initial_population_rejected():
    with pytest.raises(ValueError):
        run(initial_excited=1.1)
