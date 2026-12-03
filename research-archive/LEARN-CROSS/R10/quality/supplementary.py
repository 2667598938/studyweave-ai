"""Offline supplementary research only: Routh, Bayes, numeric integrals."""
from pathlib import Path
from fractions import Fraction as F
import numpy as np, math, csv, json, struct
P=Path(__file__).resolve().parents[1]; tests=[]
def check(name,actual,expected):
    ok=bool(actual==expected);tests.append(dict(id=name,actual=str(actual),expected=str(expected),passed=ok));assert ok,(name,actual,expected)
rows=[]
for k in [-1,0,1,2,5,6,7,10]:
    roots=np.roots([1,3,2,k]);expected='STABLE' if 0<k<6 else 'BOUNDARY' if k in (0,6) else 'UNSTABLE'
    mr=max(r.real for r in roots);actual='STABLE' if mr<-1e-8 else 'UNSTABLE' if mr>1e-8 else 'BOUNDARY';check(f'Routh-{k}',actual,expected);rows.append([k,str(F(6-k,3)),actual,*[str(complex(r)) for r in roots]])
with (P/'engine/routh-trace.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['k','first_col_third','classification','root1','root2','root3']);w.writerows(rows)
def bayes(p,l):
    a=[x*y for x,y in zip(p,l)];z=sum(a)
    if z==0:raise ValueError('zero evidence')
    return a[0]/z
check('Bayes example',bayes([F(1,5),F(4,5)],[F(3,4),F(1,4)]),F(3,7));check('Bayes exercise',bayes([F(1,3),F(2,3)],[F(3,4),F(1,8)]),F(3,4))
try:bayes([F(1,2),F(1,2)],[0,0]);rejected=False
except ValueError:rejected=True
check('Bayes zero evidence',rejected,True)
x=np.linspace(0,2,2001);f=x/(1+x*x);s=(x[1]-x[0])/3*(f[0]+f[-1]+4*f[1:-1:2].sum()+2*f[2:-1:2].sum());check('Simpson ln5/2',abs(s-math.log(5)/2)<1e-10,True)
check('Q13 float',struct.unpack('>f',bytes.fromhex('c8000000'))[0],-2**17)
check('Q44 instruction address',(0x10003>>12,(0x10003>>6)&63,0x10003&63),(16,0,3))
(P/'quality/supplementary-results.json').write_text(json.dumps(dict(total=len(tests),passed=sum(t['passed'] for t in tests),tests=tests),ensure_ascii=False,indent=2)+'\n');print(len(tests),'passed')
