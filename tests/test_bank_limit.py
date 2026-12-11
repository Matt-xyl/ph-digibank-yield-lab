"""Independent funded-bank limit checks. No accounts, remote data or extra packages."""
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import copy
import json
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from portfolio import D, oracle

IDS = [b["id"] for b in D["banks"]]
BASE = dict(deposit=25_000_000, days=22, mode="wallet", drag=10_000,
            transfers=[0]*5, enabled=IDS)

def pack(row):
    return (row["net"], -sum(x>0 for x in row["allocation"]),
            not row["used_boost"], tuple(row["allocation"]))

def js_batch(d, queries):
    code = """const fs=require('fs'),S=require('./solver.js'),{d,qs}=JSON.parse(fs.readFileSync(0,'utf8'));
console.log(JSON.stringify(qs.map(q=>{try{let r=S.prepare(d,q)(q.deposit);
return [String(r.best.net),String(r.den),r.best.allocation,r.best.used_boost]}
catch(e){return {error:e.message}}})));"""
    run = subprocess.run(["node","-e",code],input=json.dumps({"d":d,"qs":queries}),
                         cwd=ROOT/"docs",capture_output=True,encoding="utf8",check=True)
    return [a if isinstance(a,dict) else (Fraction(int(a[0]),int(a[1])),
            -sum(x>0 for x in a[2]),not a[3], tuple(a[2])) for a in json.loads(run.stdout)]

class BankLimitTests(unittest.TestCase):
    def test_every_eligible_subset_not_just_top_rate_banks(self):
        cases = [
            BASE, {**BASE,"mode":"base"}, {**BASE,"mode":"new","days":1,"drag":0},
            {**BASE,"deposit":10_000_001},
            {**BASE,"deposit":500_000_000,"transfers":[2,7,6,11,3]},
            {**BASE,"enabled":["own","go"],"transfers":[0,3,1,0,4]},
            {**BASE,"enabled":["mari"],"deposit":500_000},
            {**BASE,"deposit":57_765_769,"drag":10_000},
        ]
        queries, expected = [], []
        for q in cases:
            # Do NOT pass the new limit to the reference solves. Enumerate every
            # subset of allowed banks then compare its unconstrained optimum.
            candidates = []
            for n in range(1,len(q["enabled"])+1):
                for sub in combinations(q["enabled"],n):
                    try: result = oracle(**{**q,"enabled":list(sub)})
                    except ValueError as e:
                        if str(e) != 'no feasible allocation': raise
                        continue
                    candidates.append((n,pack(result["best"])))
            unlimited = oracle(**q)
            prev = None
            for cap in range(1,6):
                wanted=max(row for n,row in candidates if n<=cap)
                actual=pack(oracle(**q,max_banks=cap)["best"])
                self.assertEqual(actual,wanted)
                self.assertLessEqual(-actual[1],cap)
                if cap==1:self.assertEqual(actual,pack(unlimited["single"]))
                if cap==5:self.assertEqual(actual,pack(unlimited["best"]))
                if prev is not None:self.assertGreaterEqual(actual[0],prev)
                prev=actual[0];queries.append({**q,"max_banks":cap});expected.append(wanted)
        self.assertEqual(js_batch(D,queries),expected)

    def test_enumerates_every_integer_centavo_and_tie(self):
        # Tiny five-bank fixture allows every composition, independent of both
        # solvers' vertex rules. Equal banks test lexicographic and zero ties.
        d=copy.deepcopy(D); d.update(min_cents=1,max_cents=12,tax_bp=0)
        for i,b in enumerate(d["banks"]):
            b.update(basis=365,fee_cents=0,min_cents=1,
                     bands=[{"through":None,"bp":[500,500,400,300,200][i]}])
        def compositions(n,k):
            if k==1:yield (n,);return
            for z in range(n+1):
                for rest in compositions(n-z,k-1):yield (z,*rest)
        for tier in [False,True]:
            if tier:d["banks"][0]["bands"]=[{"through":3,"bp":900},{"through":None,"bp":100}]
            def merit(aa):
                answer=Fraction(0)
                for amount,b in zip(aa,d["banks"]):
                    lo=0
                    for seg in b["bands"]:
                        hi=amount if seg["through"] is None else min(amount,seg["through"])
                        answer+=Fraction((hi-lo)*seg["bp"],365*10_000);lo=hi
                return (answer,-sum(x>0 for x in aa),True,aa)
            batch=[];exp=[]
            for n in [1,4,12]:
                options=[merit(aa) for aa in compositions(n,5)]
                for cap in range(1,6):
                    q={**BASE,"deposit":n,"days":1,"mode":"base","drag":0,"max_banks":cap}
                    want=max(v for v in options if -v[1]<=cap);exp.append(want);batch.append(q)
                    self.assertEqual(pack(oracle(**q,d=d)["best"]),want)
                    if not tier:self.assertEqual(want[3],(n,0,0,0,0))
                    if tier and n==12 and cap>=2:self.assertEqual(want[3],(3,9,0,0,0))
            self.assertEqual(js_batch(d,batch),exp)

        # A capped high rate in every bank makes the third, fourth and fifth
        # account all useful. The tie rule keeps the larger balance first.
        for b in d["banks"]:
            b["bands"]=[{"through":2,"bp":900},{"through":None,"bp":100}]
        q={**BASE,"deposit":12,"mode":"base","days":1,"drag":0}
        vectors=list(compositions(12,5)); query_seq=[]; best_seq=[]
        for cap in range(1,6):
            candidates=[(Fraction(sum(900*min(v,2)+100*max(v-2,0) for v in a),365*10_000),
                         -sum(v>0 for v in a),True,a) for a in vectors if sum(v>0 for v in a)<=cap]
            winner=max(candidates)
            self.assertEqual(winner[3],(12-2*(cap-1),)+(2,)*(cap-1)+(0,)*(5-cap))
            self.assertEqual(pack(oracle(**q,d=d,max_banks=cap)["best"]),winner)
            if best_seq:self.assertGreater(winner[0],best_seq[-1][0])
            query_seq.append({**q,"max_banks":cap});best_seq.append(winner)
        self.assertEqual(js_batch(d,query_seq),best_seq)


    def test_rejects_non_integer_limits(self):
        bad=[0,6,1.5,True,None,"2"]
        for cap in bad:
            with self.assertRaises(ValueError):oracle(**BASE,max_banks=cap)
        self.assertTrue(all("error" in x for x in js_batch(D,[{**BASE,"max_banks":c} for c in bad])))
