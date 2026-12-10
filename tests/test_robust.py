import copy
from fractions import Fraction as F
from itertools import product
import pathlib
import random
import sys
import unittest
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from robust_allocation import Market, solve, CASES
from portfolio import oracle, D


class MaximinTests(unittest.TestCase):
    def test_independent_exhaustive_grid(self):
        rng=random.Random(4811)
        for _ in range(160):
            total=rng.randint(2,30); days=rng.randint(1,366)
            caps=rng.randint(0,total),rng.randint(0,total)
            fees=(rng.randrange(3),rng.randrange(3))
            cases=[Market(str(i),rng.randint(0,1300),rng.randint(0,1300)) for i in range(4)]
            candidates=[]
            for x in range(total+1):
                if x>caps[0] or total-x>caps[1]: continue
                profits=[F(days,365)*(F(x*m.a_bp,10000)+F((total-x)*m.b_bp,10000))
                         -(fees[0] if x else 0)-(fees[1] if total-x else 0) for m in cases]
                candidates.append((min(profits),-(int(x>0)+int(total-x>0)),x))
            if candidates:
                want=max(candidates); got=solve(total,cases,days,caps,fees)
                self.assertEqual((got["worst"],got["A"]),(want[0],want[2]))
            else:
                with self.assertRaises(ValueError): solve(total,cases,days,caps,fees)
    def test_one_scenario_reduces_to_historical_engine_on_same_synthetic_terms(self):
        d=copy.deepcopy(D)
        d["min_cents"]=1;d["max_cents"]=1000;d["tax_bp"]=0;d["boosts"]={}
        d["banks"]=d["banks"][:2]
        for rates in ((0,0),(331,510),(800,200)):
            cases=[Market("only",*rates)]
            for b,r in zip(d["banks"],rates):
                b.update(min_cents=1,basis=365,bands=[{"through":None,"bp":r}])
            got=solve(95,cases,4)
            old=oracle(95,days=4,mode="base",drag=0,transfers=(0,0),d=d)["best"]
            self.assertEqual(([got["A"],got["B"]],got["worst"]),(old["allocation"],old["net"]))
    def test_crossing_and_nominal_difference(self):
        self.assertEqual(solve(1100,CASES[:1],20)["A"],1100)
        self.assertEqual(solve(1100,CASES,20)["A"],400)
    def test_ties_and_invalid_inputs(self):
        self.assertEqual(solve(500,[Market("tie",200,200)],15)["A"],500)
        for invalid in ([],[Market("dup",1,1)]*2):
            with self.assertRaises(ValueError): solve(100,invalid,1)
        with self.assertRaises(ValueError): solve(100,CASES,1,(20,20))
        with self.assertRaises(ValueError): solve(True,CASES,1)
