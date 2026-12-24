# BUILD-SCAN 1.0 — Verification Matrix

| ID | Test | Fixture / reference | Pass condition |
|---|---|---|---|
| BS-001 | Scale required | Uncalibrated single image | No metric dimensions emitted |
| BS-002 | Unit preservation | Mesh with declared mm coordinates | Report retains mm; no silent conversion |
| BS-003 | Registration transform | Synthetic point cloud with known rigid transform | Recovered transform/residual within declared test bound |
| BS-004 | Surface deviation | Two synthetic planes with known offset | Mean, RMS, P95 and max match analytic values |
| BS-005 | Coverage | Partial/occluded geometry | Unobserved region flagged; no invented surface measurement |
| BS-006 | Provenance | Repeated input | SHA-256 and source identifiers stable |
| BS-007 | Invalid registration | Unrelated/no-overlap point clouds | Comparison rejected or marked insufficient |
| BS-008 | Tolerance source | No project tolerance supplied | No pass/fail construction conformance claim |
| BS-009 | Reproducibility | Same inputs and pinned versions | Numeric outputs stable within declared numerical tolerance |
| BS-010 | Human review | Completed discrepancy report | Review status remains pending until reviewer action |

Synthetic geometry tests verify mathematics and software behavior only. They do not validate accuracy on real buildings. Field validation requires independent reference measurements.
