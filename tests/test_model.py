import unittest
from pathlib import Path
import tempfile
import numpy as np
from innovation_lab.model import load_config, shocks, operations, evaluate, pareto, sensitivity
from innovation_lab.report import render

class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.a,self.c=load_config(Path(__file__).parents[1]/"config/concepts.json")
        self.a={**self.a,"trials":180}
    def test_baseline_zero(self):
        rows,dist=evaluate(self.a,self.c)
        np.testing.assert_allclose(dist["Baseline"],0)
        self.assertEqual(rows[0]["npv_median"],0)
    def test_reproducibility(self):
        self.assertEqual(evaluate(self.a,self.c),evaluate(self.a,self.c))
    def test_mass_balance_and_demand(self):
        n=shocks(self.a)
        for c in self.c:
            o=operations(self.a,c,n)
            self.assertTrue(np.all(o["good"]>=0))
            self.assertTrue(np.all(o["rejects"]>=0))
            self.assertTrue(np.all(o["good"]<=self.a["demand_units_per_year"]*n["demand"]+1e-6))
            self.assertTrue(np.all((o["oee"]>=0)&(o["oee"]<=1)))
            self.assertTrue(np.all(o["energy"]>0))
    def test_capex_monotonicity(self):
        c=[self.c[0],dict(self.c[1])]
        _,old=evaluate(self.a,c)
        c[1]["capex"]*=2
        _,new=evaluate(self.a,c)
        self.assertTrue(np.all(np.array(new[c[1]["name"]])<np.array(old[c[1]["name"]])))
    def test_pareto(self):
        rows=[{"name":"Baseline","npv_median":0,"energy_intensity_reduction_pct":0,"capex":0},
              {"name":"X","npv_median":10,"energy_intensity_reduction_pct":2,"capex":5},
              {"name":"Y","npv_median":8,"energy_intensity_reduction_pct":1,"capex":6}]
        self.assertEqual(pareto(rows),["X"])
    def test_stress_capex(self):
        s=sensitivity(self.a,self.c,self.c[1]["name"])
        ref=next(x for x in s if x["scenario"]=="Reference")
        high=next(x for x in s if x["scenario"]=="CAPEX +30%")
        self.assertLess(high["median_npv"],ref["median_npv"])
    def test_report_render(self):
        r,d=evaluate(self.a,self.c)
        data={"assumptions":self.a,"results":r,"pareto":pareto(r),"pilot":None,"stress_target":self.c[1]["name"],"sensitivity":sensitivity(self.a,self.c,self.c[1]["name"])}
        with tempfile.TemporaryDirectory() as directory:
            p=Path(directory)/"index.html"
            render(data,d,p)
            self.assertIn("Packaging innovation portfolio",p.read_text())
            self.assertNotIn("const data=DATA;",p.read_text())
if __name__=="__main__":
    unittest.main()
