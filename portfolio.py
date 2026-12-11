"""Exact independent vertex oracle, CLI & data validator (Python stdlib). All monetary inputs are integer centavos."""
import json, sys, itertools, re
from datetime import date
from fractions import Fraction as Q
from pathlib import Path
P=Path(__file__).resolve().parent / "docs"
def read(n):return json.loads((P/n).read_text(encoding='utf8'))
def schema(v,s):
 if 'anyOf' in s:
  for child in s['anyOf']:
   try:schema(v,child);return
   except ValueError:pass
  raise ValueError('union shape')
 def check(ok,msg):
  if not ok:raise ValueError(msg)
 if 'type' in s:check(type(v) is {'integer':int,'object':dict,'array':list,'string':str,'null':type(None)}[s['type']],'type')
 if 'const' in s:check(type(v) is type(s['const']) and v==s['const'],'const')
 if 'enum' in s:check(any(type(v) is type(x) and v==x for x in s['enum']),'enum')
 if type(v) is int:check(s.get('minimum',v)<=v<=s.get('maximum',v),'integer range')
 if type(v) is str:
  check(s.get('minLength',0)<=len(v)<=s.get('maxLength',len(v)),'string length')
  if 'pattern' in s:check(re.search(s['pattern'],v),'pattern')
  if s.get('format')=='date':check(bool(re.fullmatch('[0-9]{4}-[0-9]{2}-[0-9]{2}',v)) and date.fromisoformat(v).isoformat()==v,'ISO date')
 if type(v) is list:
  check(s.get('minItems',0)<=len(v)<=s.get('maxItems',len(v)),'array length')
  if s.get('uniqueItems'):check(len(set(map(str,v)))==len(v),'uniqueness')
  for x in v:schema(x,s['items'])
 if type(v) is dict:
  check(set(s.get('required',[]))<=set(v) and len(v)>=s.get('minProperties',0),'missing property')
  for k,x in v.items():
   child=s.get('properties',{}).get(k,s.get('additionalProperties',True));check(child is not False,'unknown property '+k)
   if type(child) is dict:schema(x,child)
def validate(data):
 schema(data,read('data/rates.schema.json'))
 if not (data['as_of']==data['start']<=data['end'] and data['start'][:7]==data['end'][:7]):raise ValueError('snapshot coverage')
 if len({i['id'] for i in data['banks']})!=5:raise ValueError('bank uniqueness')
 if data['tax_source'] not in data['sources']:raise ValueError('tax source')
 for src in data['sources'].values():
  if not src['url'].startswith('https://') or src['checked']!=data['as_of']:raise ValueError('receipt date')
 for i in [*data['banks'],*data['boosts'].values()]:
  ends=[q['through'] for q in i['bands']]
  if ends[-1] is not None or None in ends[:-1] or sorted(set(ends[:-1]))!=ends[:-1] or not set(i['sources'])<=set(data['sources']):raise ValueError('invalid knots or source')
 for b in data['banks']:
  if b['quota_window']=='unlimited' and b['fee_cents']!=0:raise ValueError('unlimited fee')
 return data
D=validate(read('data/rates.json'))
def checkargs(deposit,days,mode,drag,transfers,enabled,d):
 def integer(v,a,b):return type(v) is int and a<=v<=b
 ids=[b['id'] for b in d['banks']]
 maxdays=1+(date.fromisoformat(d['end'])-date.fromisoformat(d['start'])).days
 if not (integer(deposit,d['min_cents'],d['max_cents']) and integer(days,1,maxdays) and mode in ['base',*d['boosts']] and integer(drag,0,100000000) and len(transfers)==len(ids) and all(integer(x,0,100) for x in transfers) and enabled and len(set(enabled))==len(enabled) and set(enabled)<=set(ids)):raise ValueError('invalid scenario; see README')
def profiles(b,mode,d):
 yield (False,b['min_cents'],b['bands'])
 if mode in d['boosts'] and d['boosts'][mode]['bank']==b['id']:
  k=d['boosts'][mode];yield (True,max(b['min_cents'],k['min_cents']),k['bands'])
def merit(x,b,prof,days,drag,n,d):
 boost,mi,bands=prof
 if not x:return Q(0)
 if x<mi:return None
 total=0;lo=0
 for seg in bands:
  hi=x if seg['through'] is None else min(x,seg['through'])
  total+=max(0,hi-lo)*seg['bp'];lo=hi
 fees=max(0,n-b['free_transfers'])*b['fee_cents']
 return Q(total*days*(10000-d['tax_bp']),b['basis']*10000**2)-fees-(drag if boost else 0)
def oracle(deposit,days=22,mode='wallet',drag=10000,transfers=(0,0,0,0,0),enabled=None,d=None,max_banks=5):
 d=D if d is None else d;bs=d['banks'];ids=[b['id'] for b in bs];enabled=ids if enabled is None else enabled
 checkargs(deposit,days,mode,drag,transfers,enabled,d)
 if type(max_banks) is not int or not 1<=max_banks<=len(bs): raise ValueError('funded-bank limit must be an integer from 1 to 5')
 best=single=None;single_by={}; evals=0
 for profs in itertools.product(*(profiles(b,mode,d) for b in bs)):
  knots=[]
  for b,(boost,mi,bands) in zip(bs,profs):
   vals={0}
   if b['id'] in enabled and (b['max_daily_tx'] is None or transfers[len(knots)]<=b['max_daily_tx']):vals.update(x for x in [mi,deposit,*[s['through'] for s in bands if s['through'] is not None]] if mi<=x<=deposit)
   knots.append(sorted(vals))
  cand=set()
  for pivot,b in enumerate(bs):
   if b['id'] not in enabled or (b['max_daily_tx'] is not None and transfers[pivot]>b['max_daily_tx']):continue
   for part in itertools.product(*(knots[i] if i!=pivot else [0] for i in range(len(bs)))):
    resid=deposit-sum(part)
    if resid<0:continue
    a=list(part);a[pivot]=resid;cand.add(tuple(a))
  for a in cand:
   gain=Q(0);actual=False
   for i,(b,p) in enumerate(zip(bs,profs)):
    v=merit(a[i],b,p,days,drag,transfers[i],d)
    if v is None:break
    gain+=v;actual|= p[0] and a[i]>0
   else:
    cnt=sum(x>0 for x in a);key=(gain,-cnt,not actual,a);evals+=1
    if cnt<=max_banks and (best is None or key>best):best=key
    if cnt==1:
     bank=ids[next(i for i,x in enumerate(a) if x)];single_by[bank]=max(single_by.get(bank,key),key)
     if single is None or key>single:single=key
 def pack(k):return {'net':k[0],'allocation':list(k[3]),'used_boost':not k[2]}
 if not best:raise ValueError('no feasible allocation')
 return {'best':pack(best),'single':pack(single) if single else None,'single_by':{i:pack(v) for i,v in single_by.items()},'vertices_checked':evals}
def round_cents(f):
 n=abs(f.numerator);d=f.denominator;v=(2*n+d)//(2*d);return -v if f<0 else v
if __name__=='__main__':
 if sys.argv[1:]==['validate']: print('OK: JSON Schema + dates, receipt references, marginal tranches & five distinct bank identities')
 else:
  args=json.loads(sys.argv[1]) if len(sys.argv)>1 else {'deposit':25000000}
  print(json.dumps(oracle(**args),default=str,indent=2))
