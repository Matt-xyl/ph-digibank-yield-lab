"""Offline two-account transfer scheduling with dated, known synthetic yields and cash flows."""
from collections import deque
from dataclasses import dataclass
from datetime import date
from fractions import Fraction

DEN=365*10000
MAX_CENTS=200_000
MAX_STEPS=24


@dataclass(frozen=True)
class Step:
    day: date
    flow_a: int       # signed external principal deposited in A before rebalancing
    move_cap: int     # absolute transfer limit, in centavos
    fee: int          # paid from a separate expense ledger per nonzero transfer
    a_bp: int         # flat after-tax annual basis points
    b_bp: int


def checked(name,v,minimum=0):
    if type(v) is not int or (minimum is not None and v<minimum):
        raise ValueError(f"invalid {name}")


def windows(items, size, cap, reverse):
    """Best reachable previous state in the next cap entries on one side, excluding self."""
    q=deque()
    for y in (range(size,-1,-1) if reverse else range(size+1)):
        j=y+(1 if reverse else -1)
        if j in items:
            val=(*items[j],j)
            while q and q[-1][0]<=val: q.pop()
            q.append((val,j))
        while q and abs(q[0][1]-y)>cap: q.popleft()
        if q: yield y,q[0][1]


def schedule(initial_a,initial_b,steps,end):
    checked("initial A",initial_a);checked("initial B",initial_b)
    steps=tuple(steps)
    if not 1<=len(steps)<=MAX_STEPS: raise ValueError("use 1 to 24 decision dates")
    dates=[s.day for s in steps]+[end]
    if any(type(d) is not date for d in dates) or any(d>=e for d,e in zip(dates,dates[1:])):
        raise ValueError("dates must be strictly increasing")
    total=initial_a+initial_b
    if total>MAX_CENTS: raise ValueError("initial principal exceeds exact-grid budget")
    prev={initial_a:(0,0)}  # (net numerator, negative number of moves)
    parents=[];totals=[]
    for s,nxt in zip(steps,dates[1:]):
        checked("flow",s.flow_a,None)
        for key,v in (("cap",s.move_cap),("fee",s.fee),("A rate",s.a_bp),("B rate",s.b_bp)): checked(key,v)
        newtotal=total+s.flow_a
        if not 0<=newtotal<=MAX_CENTS: raise ValueError("principal outside 0..200000 centavos")
        before={x+s.flow_a:k for x,k in prev.items() if x+s.flow_a>=0}
        if not before: raise ValueError("infeasible pre-transfer cash flow on "+s.day.isoformat())
        daycount=(nxt-s.day).days
        # Best predecessor for each A balance, including keeping the same position.
        choices={x:(*k,x) for x,k in before.items()}
        for rev in (False,True):
            for y,z in windows(before,newtotal,s.move_cap,rev):
                val=(before[z][0]-s.fee*DEN,before[z][1]-1,z)
                if y not in choices or val>choices[y]: choices[y]=val
        parent={}
        prev={}
        for y,(base,neg_moves,z) in choices.items():
            interest=daycount*(y*s.a_bp+(newtotal-y)*s.b_bp)
            prev[y]=(base+interest,neg_moves);parent[y]=z-s.flow_a
        parents.append(parent);totals.append(newtotal);total=newtotal
    y=max(prev,key=lambda y:(*prev[y],y))
    best=Fraction(prev[y][0],DEN)
    path=[]
    for j in range(len(steps)-1,-1,-1):
        s=steps[j];x=parents[j][y]
        move_to_a=y-(x+s.flow_a)
        interest=Fraction((dates[j+1]-s.day).days*(y*s.a_bp+(totals[j]-y)*s.b_bp),DEN)
        path.append((s.day,s.flow_a,move_to_a,y,totals[j]-y,s.fee if move_to_a else 0,interest))
        y=x
    path.reverse()
    return best,path


def demo():
    d=date.fromisoformat
    steps=[Step(d("2026-01-01"),0,20_000,20,100,1200),
           Step(d("2026-01-31"),5_000,10_000,20,1200,100)]
    net,path=schedule(50_000,0,steps,d("2026-03-02"))
    print("Synthetic, after-tax, noncompounding. Signed transfers are positive into A.")
    for day,flow,m,a,b,fee,interest in path:
        print(f"{day}: external A {flow/100:+.2f}; transfer to A {m/100:+.2f}; "
              f"A {a/100:.2f}, B {b/100:.2f}; fee {fee/100:.2f}; interest {float(interest/100):.4f} pesos")
    print(f"Total modeled net earnings: {float(net/100):.4f} pesos")
if __name__=="__main__": demo()
