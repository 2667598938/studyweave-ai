"""Offline research fixture only. No product implementation."""
from pathlib import Path
from collections import OrderedDict
from itertools import product
from math import isqrt, factorial
from fractions import Fraction
from PIL import Image,ImageDraw,ImageFont
import json,csv
p=Path(__file__).resolve().parents[1]
results=[]
def check(name,actual,expected,method='constant_or_formula'):
 results.append(dict(id=name,actual=actual,expected=expected,method=method,passed=actual==expected)); assert actual==expected,(name,actual,expected)
def lru(seq,c):
 if not isinstance(c,int) or isinstance(c,bool) or not 1<=c<=64: raise ValueError('capacity')
 if not 1<=len(seq)<=512 or any(type(x)!=int or x<0 for x in seq): raise ValueError('sequence')
 a=[]; out=[]; faults=replacements=0
 for i,x in enumerate(seq):
  ev=None;hit=x in a
  if hit:a.remove(x)
  else:
   faults+=1
   if len(a)==c:ev=a.pop(0);replacements+=1
  a.append(x);out.append(dict(step=i+1,page=x,event='hit' if hit else ('replace' if ev is not None else 'load'),evicted=ev,state=a[:],faults=faults,replacements=replacements))
 return out
def lru_clock(seq,c):
 a={};f=r=0;out=[]
 for i,x in enumerate(seq):
  ev=None;hit=x in a
  if not hit:
   f+=1
   if len(a)==c:ev=min(a,key=a.get);del a[ev];r+=1
  a[x]=i;out.append((sorted(a,key=a.get),f,r,ev,hit))
 return out
def cross(seq,c):
 a=lru(seq,c);b=lru_clock(seq,c)
 return [(x['state'],x['faults'],x['replacements'],x['evicted'],x['event']=='hit') for x in a]==b
seq=[0,1,2,7,0,5,3,5,0,2,7,6];trace=lru(seq,4)
check('Q29_LRU_cross',cross(seq,4),True,'list_vs_timestamp')
check('Q29_LRU_replacements',trace[-1]['replacements'],5)
check('Q29_LRU_faults',trace[-1]['faults'],9)
for n in range(1,6):
 for s in product(range(3),repeat=n):
  for c in (1,2,3):check(f'LRU_diff_{n}_{s}_{c}',cross(s,c),True,'list_vs_timestamp')
for c,s in [(0,[1]),(65,[1]),(True,[1]),(1,[]),(1,[-1]),(1,[1.5])]:
 try:lru(s,c);rejected=False
 except ValueError:rejected=True
 check(f'LRU_invalid_{c}_{s}',rejected,True,'boundary')
for n in (0,1,2,3,4,15,16,99,100,10000):
 x=0
 while n>=(x+1)**2:x+=1
 check(f'Q1_{n}',x,isqrt(n),'loop_vs_integer_sqrt')
check('Q3_leaves',(115+1)//2,58)
# AOE: topological forward/reverse and independent full path enumeration.
edges=[(1,2,3),(3,2,4),(1,3,8),(2,4,7),(2,5,6),(3,5,10),(4,6,6),(5,6,9)];order=[1,3,2,4,5,6]
e={i:0 for i in order}
for a in order:
 for u,v,w in edges:
  if u==a:e[v]=max(e[v],e[u]+w)
l={i:e[6] for i in order}
for a in order[::-1]:
 for u,v,w in edges:
  if u==a:l[u]=min(l[u],l[v]-w)
def paths(u):
 if u==6:return [0]
 return [w+q for a,v,w in edges if a==u for q in paths(v)]
check('Q5_total',e[6],max(paths(1)),'dynamic_vs_enumeration');check('Q5_d_start',[e[2],l[4]-7],[12,14])
# Hash table uses seven possible initial positions, table of eleven slots.
ht=[None]*11
for x in [87,40,30,6,11,22,98,20]:
 j=x%7
 while ht[j] is not None:j=(j+1)%11
 ht[j]=x
probes=[]
for j in range(7):
 k=1
 while ht[j] is not None:j=(j+1)%11;k+=1
 probes.append(k)
check('Q8_failed_probe_total',sum(probes),42)
# KMP comparison trace. Count every actual text/pattern character comparison.
t='abaabaabcabaabc';s='abaabc';pi=[0]*len(s)
for i in range(1,len(s)):
 j=pi[i-1]
 while j and s[i]!=s[j]:j=pi[j-1]
 if s[i]==s[j]:j+=1
 pi[i]=j
i=j=comp=0
while i<len(t):
 comp+=1
 if t[i]==s[j]:i+=1;j+=1
 elif j:j=pi[j-1]
 else:i+=1
 if j==len(s):break
check('Q9_match_index',i-j,t.find(s),'KMP_vs_builtin');check('Q9_comparisons',comp,10)
check('Q11_dummy_runs',(-(120-1))%11,2)
check('Q15_low_byte_address',hex(0xf0000000+int.from_bytes(bytes.fromhex('ff12'),'big',signed=True)+3),'0xefffff15')
check('Q19_bandwidth_MBps',3*1333*8,31992)
check('Q21_cpu_percent',str(Fraction(50000,4)*1000/Fraction(10**9)*100),'5/4')
check('Q27_avg_wait', (20+10)/2,15.0)
va=0x20501225;check('Q31_fields',[(va>>22)&1023,(va>>12)&1023],[0x81,0x101]);check('Q35_recv_window',2**3-5,3)
check('Q36_literal_oneway_us',str(Fraction(128*8*10**6,2*10**7)),'256/5');check('Q36_choice_conflict',Fraction(256,5) not in [Fraction('2.56'),Fraction('5.12'),Fraction('10.24'),Fraction('20.48')],True)
check('Q39_ack',2046+1,2047)
check('Q44_capacity',300*10*200*512,307200000)
clusters=[100260,60005,101660,110560];pos=85;order=[]
while clusters:
 x=min(clusters,key=lambda n:abs(n//1000-pos));clusters.remove(x);order.append(x);pos=x//1000
check('Q44_SSTF',order,[100260,101660,110560,60005]);check('Q44_zero_based_CHS',[100530//1000,(100530*2%2000)//200,100530*2%200],[100,5,60])
check('Q45_mod_32bit',factorial(13)%2**32,1932053504);check('Q46_set',(0x401025>>6)&15,0)
# Original lessons: exact rational integrals evaluated as monomials on 0<y<x<1.
def moment(a,b):return Fraction(2,(b+1)*(a+b+2))
ex,ey=moment(1,0),moment(0,1);vx=moment(2,0)-ex*ex;vy=moment(0,2)-ey*ey;co=moment(1,1)-ex*ey
check('MA1_moments',[str(x) for x in (ex,ey,vx,vy,co)],['2/3','1/3','1/18','1/18','1/36']);check('MA1_var_difference',str(vx+vy-2*co),'1/18')
# Animation: static research frames, all state read from trace, no business UI.
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';font=ImageFont.truetype(fontpath,25);small=ImageFont.truetype(fontpath,18);big=ImageFont.truetype(fontpath,36)
frames=[]
for row in trace:
 im=Image.new('RGB',(760,390),'#f8fafc');d=ImageDraw.Draw(im);d.text((32,22),'LRU page replacement | research fixture',font=font,fill='#142c45');d.text((32,68),f"Step {row['step']}/{len(trace)}   Access {row['page']}   {row['event'].upper()}",font=font,fill='#142c45');d.text((32,115),'Oldest  →  newest (logical order, not physical slots)',font=small,fill='#455970')
 for i in range(4):
  x=32+i*180;y=155;val=row['state'][i] if i<len(row['state']) else None;fill='#d7e9ff' if val==row['page'] else '#e3e8ee';d.rounded_rectangle((x,y,x+158,y+91),radius=12,fill=fill,outline='#50708e',width=2);d.text((x+58,y+20),str(val) if val is not None else '-',font=big,fill='#142c45')
 d.text((32,275),f"Faults {row['faults']}   Replacements {row['replacements']}   Evicted {row['evicted'] if row['evicted'] is not None else '-'}",font=font,fill='#142c45');d.text((32,340),'2019 repost Q29 | reference calculation, not official key',font=small,fill='#455970');frames.append(im)
frames[0].save(p/'engine/lru-reference.gif',save_all=True,append_images=frames[1:],duration=650,loop=0);frames[-1].save(p/'engine/lru-final.png')
with (p/'engine/lru-trace.json').open('w') as f:json.dump(trace,f,indent=2)
with (p/'quality/results.json').open('w') as f:json.dump(dict(total=len(results),passed=sum(x['passed'] for x in results),assertions=results),f,indent=2)
print('PASS',len(results),'Q8',ht,probes,'Q9',comp,'Q29',trace[-1])
