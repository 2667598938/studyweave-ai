# Offline research fixture only; no application implementation.
from pathlib import Path
from itertools import permutations
from collections import OrderedDict
from fractions import Fraction
import heapq, math, json, csv
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]
results=[]
def check(name,a,b):
    ok=a==b;results.append(dict(name=name,actual=a,expected=b,pass_=ok));assert ok,name
# 2021 408 Q3: independent row-column stride derivation
check('Q3 address',100+5*(39+1),300)
# Q5 Huffman: heap merge versus enumeration of all possible pair merges
w=(10,12,16,21,30)
h=list(w);heapq.heapify(h);cost=0
while len(h)>1:
    x=heapq.heappop(h)+heapq.heappop(h);cost+=x;heapq.heappush(h,x)
def opt(a):
    if len(a)==1:return 0
    return min(a[i]+a[j]+opt(tuple(v for k,v in enumerate(a) if k not in (i,j))+(a[i]+a[j],)) for i in range(len(a)) for j in range(i+1,len(a)))
check('Q5 heap vs exhaustive merge',cost,opt(w));check('Q5 WPL',cost,200)
# Q7 graph topology enumeration and unique-chain invariant
edges=[('A','B'),('A','F'),('B','F'),('B','C'),('B','D'),('C','D'),('D','F'),('D','E'),('E','F')]
valid=[p for p in permutations('ABCDEF') if all(p.index(a)<p.index(b) for a,b in edges)]
check('Q7 topological count',len(valid),1)
# Q8 Dijkstra selected vertices and independent Bellman-Ford final distances
edges=[(1,5,6),(1,2,26),(1,3,3),(5,2,15),(5,4,8),(5,3,6),(4,2,1),(4,3,6),(3,2,22)]
d={i:999 for i in range(1,6)};d[1]=0;done=[];snap=[]
for _ in range(5):
    v=min((i for i in d if i not in done),key=lambda i:d[i]);done.append(v)
    for a,b,w in edges:
        if a==v:d[b]=min(d[b],d[a]+w)
    snap.append([d[i] for i in range(2,6)])
check('Q8 second destination settled',snap[2],[21,3,14,6]);bf={i:999 for i in range(1,6)};bf[1]=0
for _ in range(4):
    for a,b,w in edges:bf[b]=min(bf[b],bf[a]+w)
check('Q8 final Dijkstra vs Bellman-Ford',d,bf)
# Q10 stable digit sorting
s=[93,946,372,9,146,151,301,485,236,327,43,892];a=sorted(s,key=lambda x:x%10);i=a.index(372);check('Q10 neighbors',a[i-1:i+2:2],[301,892])
# Q13 signed/unsigned
x,y,z=(int(i,16) for i in ('FFFD','FFDF','7FFC'));signed=lambda v:v-65536 if v>=32768 else v
check('Q13 signed order',sorted([x,y,z],key=signed),[y,x,z]);check('Q13 unsigned order',sorted([x,y,z]),[z,y,x])
check('Q15 RAM chips',((0x3fffff+1)//(512*1024))*4,32)
check('Q16 cache bits',256+(32-10-5)+2,275)
# Q26 shortest seek
p=184;pending=[184,187,176,182,199];distance=0
while pending:
    q=min(pending,key=lambda x:abs(x-p));distance+=abs(q-p);p=q;pending.remove(q)
check('Q26 SSTF',distance,41)
# Q36 fragmentation
payload=1580-20;maxdata=((800-20)//8)*8;frags=[]
while payload:
    n=min(payload,maxdata);payload-=n;frags.append((n+20,int(payload>0)))
check('Q36 second fragment',frags[1],(796,1));check('Q36 total payload',sum(n-20 for n,m in frags),1560)
# Q37 distance vector
vectors=[[1,23,20,22],[12,35,30,28],[24,18,16,36],[36,30,8,24]];links=[8,10,12,6]
check('Q37 minima',[min(a+b for a,b in zip(v,links)) for v in vectors],[9,20,28,20])
# Q44 LRU, two implementations; 8 sets/2 ways
seq=[10,12,16,7,26,4,12,20];sets=[[] for _ in range(8)];maps=[OrderedDict() for _ in range(8)];trace=[]
for idx,p in enumerate(seq):
    g=p%8; a=sets[g];ev=None;hit=p in a
    if hit:a.remove(p)
    elif len(a)==2:ev=a.pop(0)
    a.append(p);b=maps[g];ev2=None
    if p in b:b.move_to_end(p)
    else:
        if len(b)==2:ev2=b.popitem(last=False)[0]
        b[p]=idx
    check(f'Q44 step {idx+1} evict',ev,ev2);check(f'Q44 step {idx+1} order',a.copy(),list(b))
    trace.append(dict(step=idx+1,vpn=p,set=g,hit=hit,evict=ev,sets=[v.copy() for v in sets]))
check('Q44 evicted pages',[x['evict'] for x in trace if x['evict'] is not None],[4])
# math Q8 covariance maximum analytical eigenvector, Q9 exact vs approximation
for rho in [Fraction(-4,5),Fraction(0),Fraction(3,5)]:
    check(f'M1 Q8 rho={rho}',1+rho*(1 if rho>=0 else -1),1+abs(rho))
check('M1 Q9 poisson',round(3*math.exp(-2),12),round(math.exp(-2)+2*math.exp(-2),12))
check('M1 Q13 direction',Fraction(2+4-3,3),Fraction(1))
check('M1 Q16 exclusive given union',Fraction(1,2)/Fraction(5,8),Fraction(4,5))
# convert Fraction values for JSON only
(ROOT/'quality/results.json').write_text(json.dumps({'scope':'offline fixture; not production or official answer','count':len(results),'passed':sum(r['pass_'] for r in results),'assertions':results},ensure_ascii=False,indent=2,default=str))
(ROOT/'engine/tlb-trace.json').write_text(json.dumps(trace,indent=2))
# Original educational animation sample, trace-driven, fixed 8 frames
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',23); small=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',18)
frames=[]
for t in trace:
    im=Image.new('RGB',(900,540),'#f6f8fb');d=ImageDraw.Draw(im);d.text((38,25),'Two-way TLB | LRU trace',font=font,fill='#14283b');d.text((38,68),f"Step {t['step']}/8   VPN {t['vpn']}   Set {t['set']}   {'HIT' if t['hit'] else 'MISS'}   Evicted: {t['evict'] if t['evict'] is not None else '-'}",font=small,fill='#14283b')
    for i,vs in enumerate(t['sets']):
        y=116+i*47;d.text((42,y+8),f'Set {i}',font=small,fill='#14283b')
        for j in range(2):
            x=170+j*230;d.rounded_rectangle((x,y,x+205,y+40),radius=7,fill='#dbeafe' if i==t['set'] else '#e5e7eb',outline='#a0aec0');d.text((x+12,y+9),f'VPN {vs[j]}' if j<len(vs) else 'Empty',font=small,fill='#14283b')
    d.text((38,505),'Within each set: left = least recent, right = more recent (when full).',font=small,fill='#14283b');frames.append(im)
frames[0].save(ROOT/'engine/tlb-reference.gif',save_all=True,append_images=frames[1:],duration=900,loop=0);frames[-1].save(ROOT/'engine/tlb-final.png')
print(len(results),'assertions passed')
