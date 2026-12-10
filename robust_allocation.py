"""Two-account maximin allocation on integer centavos, for synthetic scenarios only."""
import argparse
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations


@dataclass(frozen=True)
class Market:
    name: str
    a_bp: int
    b_bp: int


def integer(name, value, low=0):
    if type(value) is not int or value < low:
        raise ValueError(f"{name} must be an integer >= {low}")


def gains(x, total, cases, days, fees):
    """A tuple of exact modeled net centavos, before any posting rounding."""
    fixed = (fees[0] if x else 0) + (fees[1] if x < total else 0)
    return tuple(Fraction(days * (m.a_bp*x + m.b_bp*(total-x)), 365*10000) - fixed
                 for m in cases)


def solve(total, cases, days, caps=None, fees=(0,0)):
    """Maximize the minimum net interest across cases; no probabilities assigned."""
    integer("total", total, 1)
    integer("days", days, 1)
    cases = tuple(cases)
    if not cases or len({m.name for m in cases}) != len(cases):
        raise ValueError("distinct named scenarios required")
    for m in cases:
        if not m.name or not isinstance(m.name, str): raise ValueError("case name required")
        integer("A bp", m.a_bp); integer("B bp", m.b_bp)
    caps = (total,total) if caps is None else tuple(caps)
    if len(caps)!=2 or len(fees)!=2: raise ValueError("two accounts required")
    for v in (*caps,*fees): integer("cap or fee",v)
    lo,hi=max(0,total-caps[1]),min(total,caps[0])
    if lo>hi: raise ValueError("infeasible: deposit exceeds the combined caps")

    # Each scenario is an affine function of A's balance on a fixed activation
    # pattern. The lower envelope can change slope only at an intersection.
    candidates = {lo,hi}
    L,H=max(lo,1),min(hi,total-1)
    if L<=H:
        candidates.update((L,H))
        for r,s in combinations(cases,2):
            den=r.a_bp-r.b_bp-s.a_bp+s.b_bp
            if not den: continue
            cross=Fraction(total*(s.b_bp-r.b_bp),den)
            floor=cross.numerator//cross.denominator
            candidates.update(n for n in (floor,floor+1) if L<=n<=H)
    def key(x):
        net=gains(x,total,cases,days,fees)
        return min(net), -int(x>0)-int(x<total), x
    x=max(candidates,key=key)
    net=gains(x,total,cases,days,fees)
    return {"A":x,"B":total-x,"worst":min(net),"by_case":dict(zip((m.name for m in cases),net)),
            "centavo_splits_checked":len(candidates)}


CASES=(Market("ordinary",700,400),Market("A holds",800,200),Market("B holds",100,600))
def demo():
    total=11_000_000
    central=solve(total,CASES[:1],20)
    robust=solve(total,CASES,20)
    for label,r in (("ordinary-only",central),("maximin",robust)):
        net=gains(r["A"],total,CASES,20,(0,0))
        print(f'{label}: A {r["A"]/100:,.2f}, B {r["B"]/100:,.2f} pesos; '
              f'worst among all three cases {float(min(net)/100):,.2f} pesos')
if __name__=="__main__":
    argparse.ArgumentParser(description=__doc__).parse_args()
    demo()
