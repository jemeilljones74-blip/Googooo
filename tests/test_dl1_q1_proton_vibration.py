import unittest
from tools.dl1_q1_proton_vibration import simulate_proton_vibration
class ProtonVibrationTests(unittest.TestCase):
 def test_probability_norm_near_one_for_short_run(self):
  r=simulate_proton_vibration(n_q=15,n_Q=15,duration=.002,dt=.00002)
  self.assertAlmostEqual(r["observables"]["norm_initial"],1.,places=10)
  self.assertLess(abs(r["observables"]["norm_drift"]),2e-4)
 def test_probability_partition(self):
  r=simulate_proton_vibration(n_q=15,n_Q=15,duration=.001,dt=.00002)
  o=r["observables"]
  self.assertAlmostEqual(o["left_probability"]+o["right_probability"],o["norm_final"],places=8)
 def test_zero_coupling_recorded(self):
  r=simulate_proton_vibration(coupling=0.,n_q=9,n_Q=9,duration=.001,dt=.0001)
  self.assertEqual(r["parameters"]["coupling"],0.)
 def test_bad_mass_rejected(self):
  with self.assertRaises(ValueError): simulate_proton_vibration(mass_q=0.)
 def test_bad_grid_rejected(self):
  with self.assertRaises(ValueError): simulate_proton_vibration(n_q=5)
if __name__=="__main__": unittest.main()
