"""Test separate exact solver implementations, future-dataset cases, schema refusals and loopback API. Stdlib + Node."""
import sys,json,subprocess,random,copy,threading,contextlib,io
from urllib.request import urlopen, Request
from urllib.error import HTTPError
from pathlib import Path
from functools import partial
from http.server import ThreadingHTTPServer
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from portfolio import *
from serve import Handler
rng=random.Random(1211);ids=[b['id'] for b in D['banks']]
def case(p=25000000,n=22,m='wallet',drag=10000,tx=None,en=None):return dict(deposit=p,days=n,mode=m,drag=drag,transfers=tx or [0]*5,enabled=en or ids)
cases=[case(p=p,n=n,m=m) for p in (500000,3373659,3373660,9999999,10000000,10000001,10000099,10000100,57765768,57765769,99999999,100000000,100000001,500000000) for n in (1,22) for m in ('wallet','new','base')]
cases+= [case(n=rng.randint(1,22),p=rng.randint(500000,500000000),m=rng.choice(['wallet','new','base']),drag=rng.randint(0,60000),tx=[rng.choice([0,2,3,10,11,20,21]) for _ in ids],en=rng.sample(ids,k=rng.randint(2,5))) for _ in range(110)]
def compare(d,qs):
 js="""const fs=require('fs'),S=require('./solver.js'),{d,qs}=JSON.parse(fs.readFileSync(0,'utf8'));
 console.log(JSON.stringify(qs.map(q=>{const r=S.prepare(d,q)(q.deposit);function pack(p){return [p.allocation,p.used_boost,String(p.net),String(r.den),S.round(p.net,r.den)]}return [pack(r.best),pack(r.single),Object.fromEntries(Object.entries(r.single_by).map(([k,v])=>[k,pack(v)]))]})));"""
 jsr=json.loads(subprocess.run(['node','-e',js],input=json.dumps(dict(d=d,qs=qs)),cwd=P,text=True,encoding='utf8',check=True,capture_output=True).stdout)
 for q,arr in zip(qs,jsr):
  y=oracle(**q,d=d)
  for got,v in [(arr[0],y['best']),(arr[1],y['single']),*[(x,y['single_by'][k]) for k,x in arr[2].items()]]:
   a,u,n,h,c=got
   assert sum(a)==q['deposit'] and a==v['allocation'] and u==v['used_boost'] and Q(int(n),int(h))==v['net'] and c==round_cents(v['net']),(q,got,v)
  assert set(y['single_by'])==set(arr[2])
compare(D,cases)
# Generically exercise non-monotone marginal yields and fixed costs beyond the actual issuer dataset.
shock=copy.deepcopy(D);shock['banks'][2]['bands']=[{'through':5000000,'bp':210},{'through':15000000,'bp':915},{'through':None,'bp':110}]
shock['banks'][2]['fee_cents']=2100;shock['banks'][2]['quota_window']='none';validate(shock);compare(shock,cases[:50])
checks=0
for q in [case(499999),case(500000001),case(n=0),case(n=23),case(m='fake'),case(drag=-1),case(tx=[0,0,0,101,0]),case(tx=[0,0,0,11,0],en=['cimb'])]:
 try:oracle(**q)
 except ValueError:checks+=1
 else:raise Exception(q)
muts=[lambda d:d.update({'oops':0}),lambda d:d.update({'tax_bp':True}),lambda d:d.update({'tax_bp':10001}),lambda d:d['banks'][1].update({'id':'maya'}),lambda d:d['banks'][2]['bands'][0].update({'through':0}),lambda d:d['banks'][2]['bands'][-1].update({'through':999}),lambda d:d.update({'end':'2027-01-01'}),lambda d:d['sources']['C1'].update({'checked':'2026-10-03'}),lambda d:d['banks'][0].update({'sources':['none']})]
for fn in muts:
 d=copy.deepcopy(D);fn(d)
 try:validate(d)
 except ValueError:checks+=1
 else:raise Exception('invalid rate structure accepted')
class Quiet(Handler):
 def log_message(self,*args):pass
srv=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(P)));threading.Thread(target=srv.serve_forever,daemon=True).start();url='http://127.0.0.1:'+str(srv.server_port)+'/api/optimize'
try:
 data=json.dumps(cases[0]).encode()
 def post(data,**heads):return urlopen(Request(url,data,headers={'Content-Type':'application/json',**heads}),timeout=12)
 assert json.load(post(data))['best']['net']['rounded_cents']==round_cents(oracle(**cases[0])['best']['net'])
 for cap in [1,2]:
  q=case();q['max_banks']=cap
  best=json.load(post(json.dumps(q).encode()))['best']
  ref=oracle(**q)['best'];assert best['allocation']==ref['allocation'] and best['net']['rounded_cents']==round_cents(ref['net'])
 try:post(json.dumps({**case(),'max_banks':0}).encode())
 except HTTPError as e:assert e.code==400
 else:raise Exception('API accepted an invalid funded-bank limit')
 for src,status,headers in [(b'{}',400,{}),(data,403,{'Origin':'https://example.org'}),(b'x'*4500,413,{}),(b'no',400,{})]:
  try:post(src,**headers)
  except HTTPError as e:assert e.code==status
  else:raise Exception('API accepted bad input')
finally:srv.shutdown();srv.server_close()
print(f'{len(cases)} actual-schema exact portfolio/single/individual-bank/centavo parity scenarios + 50 nonmonotone synthetic; {checks} refusals; 8 loopback API tests passed.')
