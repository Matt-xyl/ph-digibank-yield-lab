import pathlib,random,sys,unittest
from datetime import date,timedelta
from fractions import Fraction as F
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]))
from transfer_schedule import Step,schedule,DEN

DAY=date(2026,1,1)


def exhaustive(a,b,steps,end):
    out=[]
    def visit(i,a,b,net):
        if i==len(steps): out.append(net); return
        s=steps[i]; a+=s.flow_a
        if a<0: return
        n=((steps[i+1].day if i+1<len(steps) else end)-s.day).days
        for m in range(max(-a,-s.move_cap),min(b,s.move_cap)+1):
            aa,bb=a+m,b-m
            gain=F(n*(aa*s.a_bp+bb*s.b_bp),DEN)-(s.fee if m else 0)
            visit(i+1,aa,bb,net+gain)
    visit(0,a,b,F(0))
    return max(out) if out else None


class ScheduleTests(unittest.TestCase):
    def test_independent_all_paths_and_conservation(self):
        rng=random.Random(73)
        for _ in range(100):
            a,b=rng.randrange(8),rng.randrange(6)
            ss=[Step(DAY+timedelta(days=30*i),rng.randrange(-3,4),rng.randrange(4),rng.randrange(2),
                     rng.randrange(1600),rng.randrange(1600)) for i in range(3)]
            end=DAY+timedelta(days=90);expected=exhaustive(a,b,ss,end)
            if expected is None:
                with self.assertRaises(ValueError): schedule(a,b,ss,end)
                continue
            net,path=schedule(a,b,ss,end)
            self.assertEqual(net,expected)
            total=a+b;gain=F(0)
            for row,s in zip(path,ss):
                _,ext,m,aa,bb,fee,interest=row
                self.assertGreaterEqual(a+ext,0);total+=ext
                self.assertEqual((aa,bb),(a+ext+m,b-m));self.assertEqual(aa+bb,total)
                self.assertLessEqual(abs(m),s.move_cap);self.assertGreaterEqual(min(aa,bb),0)
                self.assertEqual(fee,s.fee if m else 0);gain+=interest-fee;a,b=aa,bb
            self.assertEqual(gain,net)
    def test_single_period_unlimited_and_free_is_static_maximum(self):
        s=Step(DAY,0,999,0,410,700)
        net,path=schedule(80,20,[s],DAY+timedelta(days=10))
        self.assertEqual(net,F(100*700*10,DEN));self.assertEqual(path[0][3:5],(0,100))
    def test_no_move_is_not_charged_and_zero_cap_holds(self):
        s=Step(DAY,0,0,100,410,700)
        net,path=schedule(80,20,[s],DAY+timedelta(days=10))
        self.assertEqual(net,F((80*410+20*700)*10,DEN));self.assertEqual(path[0][5],0)
    def test_explicit_limits_and_date_validation(self):
        with self.assertRaises(ValueError): schedule(200001,0,[Step(DAY,0,0,0,0,0)],DAY+timedelta(days=1))
        with self.assertRaises(ValueError): schedule(10,0,[Step(DAY,0,0,0,0,0)],DAY)
