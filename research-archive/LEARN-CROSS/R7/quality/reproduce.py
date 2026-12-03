"""Offline research reproduction only. No application or network calls."""
from pathlib import Path
from fractions import Fraction as F
from itertools import combinations
from collections import Counter
import csv,json,heapq,cmath,math
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
B=Path(__file__).resolve().parents[1]
checks=[]
def ck(name,got,expected):
    ok=bool(got==expected); checks.append(dict(name=name,actual=str(got),expected=str(expected),pass_=ok)); assert ok,(name,got,expected)
def table(path,header,rows):
    with (B/path).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)
# exact probability; independently enumerate finite samples
S=set(range(1,13));A={i for i in S if i%3==0};C={i for i in S if i>9}
ck('union size',len(A|C),6);ck('intersection size',len(A&C),1);ck('conditional A|C',F(len(A&C),len(C)),F(1,3));ck('conditional C|A',F(len(A&C),len(A)),F(1,4));ck('combinations',len(list(combinations(range(6),2))),15);ck('red-red',F(sum(i<3 and j<3 for i,j in combinations(range(5),2)),10),F(3,10));ck('total probability',F(3,5)*F(2,100)+F(2,5)*F(5,100),F(32,1000));ck('Bayes posterior',F(200,320),F(5,8));ck('Bayes normalized',F(200,320)+F(120,320),F(1));ck('geometric triangle',F(1,2)*F(1,2)*F(1,2),F(1,8))
# 2023 paper Q4 and Q42. Replacement selection: frozen items become next run.
a=[51,94,37,92,14,63,15,99,48,56,23,60,31,17,43,8,90,166,100];m=4
h=a[:m];heapq.heapify(h);frozen=[];j=m;runs=[];run=[];trace=[]
while h:
    x=heapq.heappop(h);run.append(x);new=None
    if j<len(a):
        new=a[j];j+=1;heapq.heappush(h if new>=x else frozen,new)
    trace.append((len(trace)+1,len(runs)+1,x,new,sorted(h),sorted(frozen)))
    if not h:
        runs.append(run);run=[];h=frozen;frozen=[];heapq.heapify(h)
# independent list based method
j=m;pool=a[:m];later=[];r=[];r2=[]
while pool:
    x=min(pool);pool.remove(x);r.append(x)
    if j<len(a):
        new=a[j];j+=1;(pool if new>=x else later).append(new)
    if not pool:r2.append(r);r=[];pool=later;later=[]
ck('Q42 independent list trace runs',runs,r2);ck('Q42 record conservation',Counter(sum(runs,[])),Counter(a));ck('Q42 sorted runs',all(x==sorted(x) for x in runs),True);ck('Q42 work area bounds',all(len(t[4])+len(t[5])<=m for t in trace),True);ck('Q42 output count',len(trace),19)
h=[3,4,5,6,8,10];heapq.heapify(h);cost=0
while len(h)>1:
    s=heapq.heappop(h)+heapq.heappop(h);cost+=s;heapq.heappush(h,s)
ck('Q4 Huffman weighted average',F(cost,36),F(5,2))
# Q29 preemptive priority scheduling with unit-tick and independent event reference
jobs=[('P1',0,1,60),('P2',20,10,42),('P3',30,100,13)];remain={n:d for n,_,_,d in jobs};done={};slots=[];t=0
while any(remain.values()):
    ready=[(p,n) for n,arr,p,d in jobs if arr<=t and remain[n]]
    if ready:
        _,n=max(ready);remain[n]-=1;slots.append(n)
        if not remain[n]:done[n]=t+1
    else:slots.append('idle')
    t+=1
ck('Q29 completion',done,{'P3':43,'P2':75,'P1':115});ck('Q29 average turnaround',F(sum(done[n]-arr for n,arr,p,d in jobs),3),F(61));ck('Q25 bitmap bytes',16*2**30//(4*2**10)//8,512*1024)
# CT04 analytical versus numeric root sets, including repeated root.
rootrows=[]
for i,k in enumerate([0,.01,.1,.25,.5,.75,.99,1,1.01,1.5,2,3,4,5,6,8,10,16,25]):
    analytic=[-1+cmath.sqrt(1-k),-1-cmath.sqrt(1-k)];numeric=list(np.roots([1,2,k]));error=min(max(abs(analytic[0]-numeric[j]),abs(analytic[1]-numeric[1-j])) for j in (0,1));ck(f'root set K={k}',error<1e-7,True);ck(f'characteristic residual K={k}',max(abs(s*s+2*s+k) for s in analytic)<1e-10,True)
    for s in analytic:rootrows.append((k,s.real,s.imag,error))
ck('cubic marginal roots',all(abs(s**3+3*s*s+2*s+6)<1e-9 for s in [-3,1j*math.sqrt(2),-1j*math.sqrt(2)]),True)
# Math II 2025 Q3: scan is second order; compare exact criterion and numeric roots away from boundary.
for x in [-3,-2.1,-1.9,-1,-.5,.1,1,3]:
    ck(f'MathII Q3 sample a={x}',max(np.roots([1,-2*x,x+2]).real)<0,-2<x<0)
# policy table, design oracle only, not product authorization tests
cases=[('ordinary local trace',1,1,0,0,1,1,1),('stale version',1,0,0,0,1,1,0),('exam locked',1,1,1,0,1,1,0),('foreign private asset',0,1,0,0,1,1,0),('external without grant',1,1,0,1,0,1,0),('external grant',1,1,0,1,1,1,1),('late generation',1,1,0,0,1,0,0),('exam and expired',1,0,1,0,1,1,0)]
for n,acl,version,lock,external,grant,current,expected in cases:ck('synthetic gate '+n,int(bool(acl and version and not lock and (not external or grant) and current)),expected)
table('engine/ai-gate-cases.csv',['case','acl','version','exam_lock','external','grant','current_generation','expected_allow'],cases)
table('engine/q42-replacement-trace.csv',['step','run','output','incoming','active_after','frozen_after'],trace)
table('engine/root-locus.csv',['K','real','imag','set_error'],rootrows)
(B/'papers/selected-reference-results.md').write_text(f'''# Selected reference solutions (not official answers)\n2023 408 Q4 weighted average: {F(cost,36)}. Q25 bitmap: 512 KiB. Q29 turnaround: 61 ms; completion P3 43, P2 75, P1 115 ms. Q42 replacement selection runs: {runs}. First run length minimum m, maximum n under n≥m with distinct records and adequate ordering; decreasing vs nondecreasing sequences realize the extremes. Q43 scan declaration a[24][24] conflicts with j<64: do not infer intended array dimension.\n2025 Math II Q3: image says second-order, characteristic polynomial s²−2as+a+2. Every solution integrable on [0,∞) iff both roots have negative real parts, hence −2<a<0. A nondecaying root admits a real solution whose improper integral does not converge. Text-layer third derivative is rejected pending original verification.\n''',encoding='utf-8')
# Actual fixed reference visualization: render from same trace (English labels avoid unverified CJK fonts).
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';big=ImageFont.truetype(font,32);normal=ImageFont.truetype(font,21);small=ImageFont.truetype(font,17)
frames=[]
for step,rid,x,new,active,frozen in trace:
    im=Image.new('RGB',(920,540),'#f6f8fc');d=ImageDraw.Draw(im);d.text((38,27),'Replacement selection',font=big,fill='#152b45');d.text((40,78),f'2023 CS 408 Q42  /  Step {step:02d} of 19  /  Run {rid}',font=normal,fill='#475569')
    for title,vals,y,col in [('ACTIVE HEAP (sorted display)',active,140,'#dbeafe'),('FROZEN FOR NEXT RUN',frozen,250,'#fef3c7')]:
        d.text((40,y),title,font=small,fill='#334155')
        for i in range(4):
            xx=40+i*144;d.rounded_rectangle((xx,y+30,xx+128,y+94),radius=10,fill=col if i<len(vals) else '#ffffff',outline='#cbd5e1');d.text((xx+64,y+62),str(vals[i]) if i<len(vals) else '—',font=big,anchor='mm',fill='#152b45')
    d.rounded_rectangle((640,145,880,344),radius=15,fill='#ffffff',outline='#cbd5e1');d.text((660,165),'EMITTED',font=small,fill='#334155');d.text((760,221),str(x),font=big,anchor='mm',fill='#0b766e');d.text((660,275),f'Incoming: {new if new is not None else "none"}',font=normal,fill='#475569')
    d.text((40,380),'Output so far',font=normal,fill='#334155');d.text((40,416),'  '.join(str(q[2]) for q in trace[:step]),font=small,fill='#152b45');d.text((40,492),'Fixed reference trace • active and frozen share four record slots',font=small,fill='#475569');frames.append(im)
frames[0].save(B/'engine/q42-replacement.gif',save_all=True,append_images=frames[1:],duration=650,loop=0);frames[-1].save(B/'engine/q42-final.png')
fig,ax=plt.subplots(figsize=(8,5));k=np.linspace(0,10,401);s=-1+np.sqrt(1-k+0j);ax.plot(s.real,s.imag,label='Branch 1');ax.plot((-2-s).real,(-2-s).imag,label='Branch 2');ax.scatter([0,-2], [0,0],marker='x',s=80,label='Open-loop poles');ax.scatter([-1],[0],s=40,label='K=1 repeated root');ax.axvline(0,color='gray',lw=.8);ax.axhline(0,color='gray',lw=.8);ax.set(xlabel='Real part (1/s)',ylabel='Imaginary part (rad/s)',title='Root locus: s² + 2s + K = 0, 0 ≤ K ≤ 10');ax.set_aspect('equal');ax.grid(alpha=.2);ax.legend();fig.tight_layout();fig.savefig(B/'engine/root-locus.png',dpi=150);plt.close(fig)
# probability tree fixed frames from exact mass counts
frames=[]
for i in range(3):
 im=Image.new('RGB',(920,480),'#f6f8fc');d=ImageDraw.Draw(im);d.text((40,25),'Bayes: conditioning on defects',font=big,fill='#152b45');nodes=[(100,220,'10,000'),(380,130,'Line A: 6,000'),(380,310,'Line B: 4,000'),(720,90,'Defective: 120'),(720,170,'Other: 5,880'),(720,270,'Defective: 200'),(720,350,'Other: 3,800')];edges=[(0,1),(0,2),(1,3),(1,4),(2,5),(2,6)]
 for a,b in edges[:2 if i==0 else 6]:d.line((nodes[a][0]+65,nodes[a][1],nodes[b][0]-65,nodes[b][1]),fill='#94a3b8',width=3)
 for j,(x,y,l) in enumerate(nodes[:3 if i==0 else 7]):
  d.rounded_rectangle((x-88,y-24,x+88,y+24),radius=8,fill='#ccfbf1' if i==2 and j in (3,5) else '#ffffff',outline='#94a3b8');d.text((x,y),l,font=small,anchor='mm',fill='#152b45')
 d.text((40,420),['Step 1: split the reference population','Step 2: apply each conditional defect rate','Step 3: 200 / (120 + 200) = 5/8'][i],font=normal,fill='#152b45');frames.append(im)
frames[0].save(B/'engine/bayes.gif',save_all=True,append_images=frames[1:],duration=1300,loop=0);frames[-1].save(B/'engine/bayes-final.png')
(B/'quality/results.json').write_text(json.dumps({'scope':'offline reference assertions and synthetic policy cases; NOT_RUN application tests','total':len(checks),'passed':sum(c['pass_'] for c in checks),'checks':checks},indent=2),encoding='utf-8');print(len(checks),'passed',runs)
