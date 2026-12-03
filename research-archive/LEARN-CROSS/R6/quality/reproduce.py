"""Offline research only. No application handlers, network or business writes."""
from pathlib import Path
import csv,json,itertools,random,math
from fractions import Fraction
from PIL import Image,ImageDraw,ImageFont
root=Path(__file__).resolve().parents[1]
checks=[]
def check(n,a,b):
    checks.append({'id':n,'actual':a,'expected':b,'pass':a==b})
    assert a==b,(n,a,b)
def dump(path,rows,headers):
    with (root/path).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(rows)
# Source: 2024 Q17 and Q45; local interpretation, not official marking.
check('Q17 TLB tag',32-10-int(math.log2(32//4)),19)
P=1<<22; va=0x12345678; pa=0xBAB45678; vb=0xB8C00000; pb=0x65400000
vpn,off=divmod(va,P);pfn,off2=divmod(pa,P)
check('Q45 offset preserved',off,off2)
check('Q45 virtual PTE',hex(vb+4*vpn),'0xb8c00120')
check('Q45 physical PTE',hex(pb+4*vpn),'0x65400120')
check('Q45 updated PFN',hex(pfn),'0x2ea')
check('Q45 page table VPN',hex(vb//P),'0x2e3')
check('Q45 self PTE VA',hex(vb+4*(vb//P)),'0xb8c00b8c')
check('Q45 self PFN',hex(pb//P),'0x195')
# Q42 quadratic probing, all actual operands from question; never reuse answer page as oracle.
keys=[20,3,11,18,9,14,7]; table=[None]*11; trace=[]; snapshots=[]
for key in keys:
    base=key*3%11
    for k in range(11):
        i=(base+k*k)%11
        hit=table[i] is None
        trace.append([len(trace)+1,key,k,i,'INSERT' if hit else 'COLLISION',table[i]])
        if hit: table[i]=key
        snapshots.append((key,k,i,hit,table.copy()))
        if hit: break
    else: raise RuntimeError('probe exhausted')
check('Q42 table',table,[11,None,14,7,None,20,9,None,None,3,18])
check('Q42 load',str(Fraction(sum(x is not None for x in table),11)),'7/11')
def lookup(key):
    comparisons=[]
    for k in range(11):
        i=(key*3+k*k)%11
        if table[i] is None:return comparisons,i,False
        comparisons.append(table[i])
        if table[i]==key:return comparisons,i,True
    return comparisons,None,False
check('Q42 search 14',lookup(14),([3,18,14],2,True))
check('Q42 search 8 failure address',lookup(8)[1],7)
dump('engine/q42-probe-trace.csv',trace,['step','key','k','index','event','previous_value'])
# Q41 independently enumerate permutations vs Kahn for all 3-node directed simple graphs.
def unique(n,edges):
    ind=[0]*n;adj=[[] for _ in range(n)]
    for a,b in edges:adj[a].append(b);ind[b]+=1
    avail=[i for i in range(n) if ind[i]==0];num=0;amb=False
    while avail:
        if len(avail)>1:amb=True
        v=avail.pop(0);num+=1
        for j in adj[v]:
            ind[j]-=1
            if ind[j]==0:avail.append(j)
    return 'CYCLE' if num<n else 'MULTIPLE' if amb else 'UNIQUE'
all_edges=list(itertools.permutations(range(3),2));perms=list(itertools.permutations(range(3)))
for mask in range(64):
    edges=[e for i,e in enumerate(all_edges) if mask>>i&1]
    valid=sum(all(p.index(a)<p.index(b) for a,b in edges) for p in perms)
    check('Q41 exhaustive graph '+str(mask),unique(3,edges),'CYCLE' if valid==0 else 'UNIQUE' if valid==1 else 'MULTIPLE')
# Q44 little endian and cross page; Q43 arithmetic
check('Q44 element VA',hex(0x13DFF0+5*4),'0x13e004')
val=int.from_bytes(bytes.fromhex('DC EC FF FF'),'little');check('Q44 element',hex(val),'0xffffecdc')
check('Q44 sum',hex((val+0x1332)&0xffffffff),'0xe')
check('Q44 VPN',hex(0x13e004//4096),'0x13e')
check('Q44 pages',0x13e004//4096-0x13dff0//4096+1,2)
a,b=0x87654321,0x98765432;s=a+b;check('Q43 result',hex(s&0xffffffff),'0x1fdb9753');check('Q43 carry',s>>32,1);check('Q43 signed overflow',int(((a^b)&0x80000000)==0 and ((a^s)&0x80000000)!=0),1)
# Animation: every visual frame references a probe event. Font chosen for ASCII exact labels.
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
f=lambda s:ImageFont.truetype(font,s); fb=lambda s:ImageFont.truetype(bold,s)
frames=[]
for idx,(key,k,i,ok,arr) in enumerate(snapshots):
    im=Image.new('RGB',(1100,420),'#f5f7fb');d=ImageDraw.Draw(im)
    d.rounded_rectangle((30,25,1070,395),radius=22,fill='white',outline='#d8e1ed',width=2)
    d.text((62,48),'StudyWeave / Hash table lab',font=fb(29),fill='#192b42')
    d.text((62,98),f'2024 Q42 | Probe {idx+1} / {len(snapshots)} | key = {key} | k = {k}',font=f(22),fill='#475569')
    d.text((62,141),f'h(k) = (3 x {key} + {k}^2) mod 11 = {i}',font=f(25),fill='#172f57')
    for j,v in enumerate(arr):
        x=62+89*j; y=205
        color=('#d4f5e6' if ok else '#ffe5c6') if j==i else '#eaf0f7'
        d.rounded_rectangle((x,y,x+80,y+78),radius=9,fill=color,outline='#087e68' if j==i and ok else '#a86213' if j==i else '#c6d3e3',width=3 if j==i else 1)
        d.text((x+40,y+39),str(v) if v is not None else '--',font=fb(25),fill='#182d45',anchor='mm')
        d.text((x+40,y+96),str(j),font=f(17),fill='#536379',anchor='mm')
    d.text((62,339),'INSERT into empty slot' if ok else 'COLLISION: keep existing key; probe next',font=fb(22),fill='#087e68' if ok else '#98530b')
    frames.append(im)
frames[0].save(root/'engine/q42-quadratic-probing.gif',save_all=True,append_images=frames[1:],duration=1000,loop=0,disposal=2)
frames[-1].save(root/'engine/q42-final.png')
(root/'quality/results.json').write_text(json.dumps({'scope':'offline reference checks only','count':len(checks),'pass':sum(x['pass'] for x in checks),'animation_frames':len(frames),'checks':checks},ensure_ascii=False,indent=2),encoding='utf-8')
print(len(checks),len(frames),table,lookup(14),lookup(8))
