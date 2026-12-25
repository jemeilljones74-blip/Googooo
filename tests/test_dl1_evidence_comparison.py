import unittest
from tools.dl1_molecular_evidence_registry import EVIDENCE
from tools.dl1_evidence_comparison import compatibility, validate_registry

class EvidenceComparisonTests(unittest.TestCase):
    def test_registry_schema(self): self.assertEqual(validate_registry(EVIDENCE),[])
    def test_mechanisms_never_cross_pool(self):
        a=next(x for x in EVIDENCE if x["id"]=="KIN-VISSCHER-1999")
        b=next(x for x in EVIDENCE if x["id"]=="DNA-JUNG-2016")
        self.assertFalse(compatibility(a,b,"step_size")["comparable"])
    def test_missing_conditions_block_comparison(self):
        a=next(x for x in EVIDENCE if x["id"]=="KIN-VISSCHER-1999")
        b=next(x for x in EVIDENCE if x["id"]=="KIN-KOJIMA-1997")
        self.assertFalse(compatibility(a,b,"step_size")["comparable"])
    def test_missing_observable_rejected(self):
        a=next(x for x in EVIDENCE if x["id"]=="KIN-VISSCHER-1999")
        b=next(x for x in EVIDENCE if x["id"]=="DNA-JUNG-2016")
        with self.assertRaises(ValueError): compatibility(a,b,"force_velocity")
    def test_identical_complete_conditions_pass(self):
        a={"mechanism_class":"protein_motor","observable":["step_size"],"conditions":{"construct":"x","assay_geometry":"x","atp_uM":1,"temperature_C":25,"load_pN":0}}
        b={"mechanism_class":"protein_motor","observable":["step_size"],"conditions":{"construct":"x","assay_geometry":"x","atp_uM":1,"temperature_C":25,"load_pN":0}}
        self.assertTrue(compatibility(a,b,"step_size")["comparable"])
    def test_duplicate_ids_detected(self):
        self.assertTrue(any("duplicate id" in e for e in validate_registry([EVIDENCE[0],EVIDENCE[0]])))
if __name__=="__main__": unittest.main()
