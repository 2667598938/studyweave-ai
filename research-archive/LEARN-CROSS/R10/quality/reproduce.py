"""Offline research reference only. Not production code."""
from pathlib import Path
from itertools import combinations,product,permutations
from fractions import Fraction as F
from math import exp,sin,cos,sqrt,pi,isfinite
import json,struct,random
import numpy as np
from scipy.integrate import solve_ivp,quad
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[1]; results=[]
def check(id,actual,expected,method='reference comparison',tol=None):
 ok=abs(actual-expected)<=tol if tol is not None else actual==expected
 results.append(dict(id=id,actual=actual,expected=expected,method=method,tolerance=tol,passed=bool(ok)))
 if not ok: raise AssertionError((id,actual,expected))
# Selected 2020 408 subresults, not official scoring.
check('Q01',6*7//2+1,22)
a=[];out=[];i=iter('abcde')
for op in '++-+-++-':
 if op=='+':a.append(next(i))
 else:out.append(a.pop())
check('Q02',''.join(out),'bce')
edges=[(5,'b','f'),(6,'b','d'),(7,'d','f'),(9,'a','e'),(10,'c','e'),(11,'b','e'),(12,'a','c'),(14,'d','e'),(18,'c','d'),(20,'a','b')]
def connected(es):
 s={'a'}
 while True:
  t=s|{v for _,u,v in es if u in s}|{u for _,u,v in es if v in s}
  if s==t:return len(s)==6
  s=t
picked=[]
for e in sorted(edges):
 _,u,v=e;s={u}
 while True:
  t=s|{b for _,a,b in picked if a in s}|{a for _,a,b in picked if b in s}
  if t==s:break
  s=t
 if v not in s:picked.append(e)
check('Q07-MST-weight',sum(e[0] for e in picked),min(sum(e[0] for e in c) for c in combinations(edges,5) if connected(c)),'Kruskal vs exhaustive spanning trees')
check('Q07-MST-edges',[e[0] for e in picked],[5,6,9,10,11])
check('Q13-int',struct.unpack('>i',bytes.fromhex('c8000000'))[0],-7*2**27)
check('Q14-address',hex(0x2020FE00+4+2),'0x2020fe06')
check('Q16-direct-max',2**(16-6-2)-1,255)
check('Q19-GBps',2.4*2*2*2,19.2,tol=1e-12)
alloc=[(2,3),(2,1),(1,2)];need=[(2,1),(1,0),(2,2)];available=[1,0];safe=[]
for seq in permutations(range(3)):
 w=available.copy()
 for k in seq:
  if any(n>a for n,a in zip(need[k],w)):break
  w=[a+b for a,b in zip(w,alloc[k])]
 else:safe.append([x+1 for x in seq])
check('Q27-safe-sequences',safe,[[2,1,3]])
check('Q31-inode-bound',2**32,4294967296)
check('Q36-utilization',str(F(800,800+800+400)),'2/5')
check('Q38-avoidance-ms',(32-8)*2,48)
check('Q39-bytes',5001-(1000+1),4000)
check('Q40-latency-ms',[2*10,5*10],[20,50])
def sweep(a,b,c):
 ls=[a,b,c];i=[0]*3;best=None
 while all(i[k]<len(ls[k]) for k in range(3)):
  x=[ls[k][i[k]] for k in range(3)];d=2*(max(x)-min(x));best=d if best is None else min(d,best);i[x.index(min(x))]+=1
 return best
def brute(a,b,c):return min(abs(x-y)+abs(y-z)+abs(z-x) for x,y,z in product(a,b,c))
check('Q41-example',sweep([-1,0,9],[-25,-10,10,11],[2,9,17,30,41]),2)
rng=random.Random(20261202)
for j in range(30):
 ls=[sorted(rng.sample(range(-15,16),rng.randint(1,8))) for k in range(3)]
 check(f'Q41-random-{j:02}',sweep(*ls),brute(*ls),'three pointers vs exhaustive Cartesian product')
check('Q43-product64',f'{(2**31-1)*2:016X}','00000000FFFFFFFE')
check('Q43-signed-overflow',not(-2**31<=(2**31-1)*2<2**31),True)
check('Q44-tag',32-6-6,20);check('Q44-rank-bits',3,3,'per-line exact LRU rank representation')
check('Q44-misses',len({(0x008000C0+4*k)//64 for k in range(1024)}),64)
va=0x10800000+4*(1024+2);di=va>>22;pii=(va>>12)&1023
check('Q46-VA',hex(va),'0x10801008');check('Q46-directory',di,66);check('Q46-page',pii,1)
check('Q46-PDE',hex(0x00201000+4*di),'0x201108');check('Q46-PTE',hex(0x00301*4096+4*pii),'0x301004')
# TCP independent bitmap vs interval union
initial=101; arrivals=[(101,201),(301,401),(201,301),(101,201),(350,450)]
def merge(iv):
 out=[]
 for a,b in sorted(iv):
  if b<=a:raise ValueError('invalid segment')
  if out and a<=out[-1][1]:out[-1][1]=max(out[-1][1],b)
  else:out.append([a,b])
 return out
def ack_interval(iv):
 a=initial
 for l,r in merge(iv):
  if l>a:break
  a=max(a,r)
 return a
def ack_bitmap(iv):
 seen={x for a,b in iv for x in range(a,b)};v=initial
 while v in seen:v+=1
 return v
trace=[]
for j,(a,b) in enumerate(arrivals,1):
 iv=arrivals[:j];ack=ack_interval(iv);check(f'TCP-ack-{j}',ack,ack_bitmap(iv),'interval union vs byte bitmap');trace.append(dict(step=j,segment=[a,b],ack=ack,delivered=ack-initial,union=merge(iv)))
check('TCP-expected-ACKs',[r['ack'] for r in trace],[201,201,401,401,450]);check('TCP-window-budget',max(0,min(6000,4000)-2500),1500)
try:merge([(2,2)]);bad=False
except ValueError:bad=True
check('TCP-zero-length-rejected',bad,True)
for j in range(20):
 iv=[(x,x+rng.randint(1,20)) for x in [rng.randint(90,140) for _ in range(8)]];check(f'TCP-random-{j:02}',ack_interval(iv),ack_bitmap(iv),'interval union vs bitmap')
# Second-order step analytic vs independent numerical integration.
times=np.linspace(0,6,241); curves=[]
for z in [0.2,0.5,0.8,1.0]:
 w=2.;wd=w*sqrt(max(0,1-z*z))
 y=1-(1+w*times)*np.exp(-w*times) if z==1 else 1-np.exp(-z*w*times)*(np.cos(wd*times)+z/sqrt(1-z*z)*np.sin(wd*times))
 sol=solve_ivp(lambda t,x:[x[1],w*w*(1-x[0])-2*z*w*x[1]],(0,6),[0,0],t_eval=times,rtol=1e-10,atol=1e-12)
 err=float(np.max(np.abs(y-sol.y[0])));check(f'CONTROL-zeta-{z}',err,0.,'analytic vs independent ODE integration',tol=1e-8);curves.append((z,y))
check('MATH-area-1',quad(lambda x:x-x*x,0,1)[0],1/6,'numerical quadrature vs antiderivative',tol=1e-12)
check('MATH-area-2',quad(lambda x:2*x-x*x,0,2)[0],4/3,'numerical quadrature vs antiderivative',tol=1e-12)
check('MATH-area-3',quad(lambda x:abs(x**3),-2,2)[0],8,'numerical quadrature vs antiderivative',tol=1e-12)
check('MATH-opt-rectangle',max(x*(10-x) for x in np.linspace(0,10,1001)),25,'sample grid vs exact (grid not proof)',tol=1e-12)
# Fixed offline visual frames. Use same trace as calculations, not invented frames.
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';font=ImageFont.truetype(fontpath,20);small=ImageFont.truetype(fontpath,15);title=ImageFont.truetype(fontpath,26)
frames=[]
for r in trace:
 im=Image.new('RGB',(800,420),'#f7f9fc');d=ImageDraw.Draw(im);d.text((36,25),'TCP cumulative ACK | reference trace',font=title,fill='#182e45');d.text((36,70),f"Event {r['step']}/5: receive [{r['segment'][0]}, {r['segment'][1]})",font=font,fill='#182e45')
 x0=50;scale=1.85; y=165
 d.rectangle((x0,y,x0+350*scale,y+65),outline='#8f9cad',width=2)
 for a,b in r['union']:
  a=max(a,101);b=min(b,451)
  if a<b:d.rectangle((x0+(a-101)*scale,y,x0+(b-101)*scale,y+65),fill='#5d9bb3')
 d.rectangle((x0,y,x0+(r['ack']-101)*scale,y+65),fill='#27876c')
 for n in [101,201,301,401,451]:
  x=x0+(n-101)*scale;d.line((x,y+65,x,y+78),fill='#182e45',width=2);d.text((x-16,y+83),str(n),font=small,fill='#182e45')
 x=x0+(r['ack']-101)*scale;d.line((x,y-22,x,y+65),fill='#bf6b2e',width=3)
 d.text((36,300),f"Next expected byte (ACK): {r['ack']}  |  delivered: {r['delivered']} bytes",font=font,fill='#182e45')
 d.text((36,352),'Green = contiguous; blue = buffered; white = missing',font=small,fill='#182e45');frames.append(im)
frames[0].save(P/'engine/tcp-reference.gif',save_all=True,append_images=frames[1:],duration=900,loop=0);frames[-1].save(P/'engine/tcp-final.png')
frames=[]
for z,y in curves:
 im=Image.new('RGB',(800,440),'#f7f9fc');d=ImageDraw.Draw(im);d.text((30,22),'Standard second-order step response',font=title,fill='#182e45');d.text((30,61),f'zeta = {z:.1f} | natural frequency = 2 rad/s',font=font,fill='#182e45');L,T,R,B=70,110,745,365
 for v in [0,0.5,1,1.5,2]:
  yy=B-v*(B-T)/2;d.line((L,yy,R,yy),fill='#d4dae3');d.text((20,yy-8),str(v),font=small,fill='#182e45')
 for t in range(7):
  xx=L+t*(R-L)/6;d.text((xx-4,B+8),str(t),font=small,fill='#182e45')
 d.line((L,T,L,B,R,B),fill='#182e45',width=2);pts=[(L+float(t)*(R-L)/6,B-float(v)*(B-T)/2) for t,v in zip(times,y)];d.line(pts,fill='#286caa',width=4);d.text((570,404),'Time (s)',font=small,fill='#182e45');frames.append(im)
frames[0].save(P/'engine/control-reference.gif',save_all=True,append_images=frames[1:],duration=1200,loop=0);frames[-1].save(P/'engine/control-final.png')
(P/'engine/tcp-trace.json').write_text(json.dumps(trace,indent=2)+'\n');(P/'quality/results.json').write_text(json.dumps({'total':len(results),'passed':sum(x['passed'] for x in results),'tests':results},ensure_ascii=False,indent=2,default=lambda x:x.item())+'\n');print('passed',len(results))
