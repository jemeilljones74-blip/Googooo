import unittest
from tools.dl1_q1_reference import simulate_two_level_dephasing
class Q1ReferenceTests(unittest.TestCase):
 def run_model(self,**kw):
  d=dict(omega=1.,gamma=0.,initial_bloch=(0.,0.,1.),duration=1.,dt=.001);d.update(kw)
  return simulate_two_level_dephasing(**d)
 def test_closed_system_purity(self):
  p=[x["purity"] for x in self.run_model()["points"]];self.assertLess(max(p)-min(p),1e-8)
 def test_dephasing_reduces_transverse_component(self):
  r=self.run_model(initial_bloch=(1.,0.,0.),omega=0.,gamma=2.)
  self.assertLess(abs(r["points"][-1]["bloch"][0]),1.)
 def test_zero_parameters_stationary(self):
  s=(.2,-.3,.4);r=self.run_model(omega=0.,gamma=0.,initial_bloch=s)
  for p in r["points"]:
   for a,b in zip(p["bloch"],s): self.assertAlmostEqual(a,b,places=12)
 def test_physical_purity(self):
  r=self.run_model(gamma=.8)
  self.assertTrue(all(.5-1e-10<=p["purity"]<=1+1e-8 for p in r["points"]))
 def test_invalid_state(self):
  with self.assertRaises(ValueError): self.run_model(initial_bloch=(1.,1.,1.))
 def test_negative_rate(self):
  with self.assertRaises(ValueError): self.run_model(gamma=-1.)
 def test_step_convergence(self):
  a=self.run_model(dt=.01)["points"][-1]["bloch"];b=self.run_model(dt=.002)["points"][-1]["bloch"]
  self.assertLess(max(abs(x-y) for x,y in zip(a,b)),1e-7)
if __name__=="__main__": unittest.main()
