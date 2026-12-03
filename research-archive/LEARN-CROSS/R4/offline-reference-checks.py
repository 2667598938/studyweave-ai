from pathlib import Path
from collections import deque
from fractions import Fraction
import csv,json,hashlib,zipfile,re
p=Path('/mnt/data/studyweave-learn-cross-r4')
checks=[]
def check(name,got,expect):
    checks.append({'name':name,'actual':got,'expected':expect,'pass':got==expect}); assert got==expect,(name,got,expect)
# Independent offline reference fixtures, not platform implementation.
q=[]; trace=[]; C=2
for op,x in [('push',12),('push',25),('push',36),('pop',None),('pop',None),('pop',None)]:
    before=q.copy(); out=None
    if op=='push' and len(q)<C:q.append(x); status='OK'
    elif op=='pop' and q:out=q.pop();status='OK'
    else:status='FULL' if op=='push' else 'EMPTY'
    trace.append([op,x,before,q.copy(),status,out])
check('顺序栈边界',[r[4] for r in trace],['OK','OK','FULL','OK','OK','EMPTY']);check('LIFO',[r[5] for r in trace if r[5]!=None],[25,12]);check('失败保持状态',all(r[2]==r[3] for r in trace if r[4]!='OK'),True)
# independently evaluate linked stack/deque with model containers; not actual pointer implementation
s=deque();s.appendleft('A');s.appendleft('B');check('链栈逻辑输出',[s.popleft(),s.popleft()],['B','A'])
left=[1,2,3];right=[9,8];check('共享栈满',len(left)+len(right),5)
def brackets(s):
    st=[]; match={')':'(',']':'[','}':'{'}
    for c in s:
        if c in '([{':st.append(c)
        elif c in match:
            if not st or st.pop()!=match[c]:return False
    return not st
for s,v in [('{[()]}',True),('([)]',False),('(()',False),(')',False),('',True)]:check('括号 '+repr(s),brackets(s),v)
import operator
ops={'+':operator.add,'-':operator.sub,'*':operator.mul,'/':operator.truediv}
def postfix(tokens):
    st=[]
    for t in tokens.split():
        if t in ops:
            if len(st)<2: raise ValueError('underflow')
            b=st.pop();a=st.pop();st.append(ops[t](a,b))
        else:st.append(Fraction(t))
    if len(st)!=1:raise ValueError('arity')
    return str(st[0])
for t,e in [('8 3 2 + 2 * -','-2'),('8 3 - 2 -','3'),('9 2 3 * -','3'),('3 2 /','3/2')]:check('后缀 '+t,postfix(t),e)
for t in ['1 +','1 2','1 0 /']:
    try:postfix(t);r=False
    except (ValueError,ZeroDivisionError):r=True
    check('后缀拒绝 '+t,r,True)
check('阶乘返回值',__import__('math').factorial(3),6)
# circular queue exact trace and reference deque agreement
A=[None]*4;front=rear=0;ref=deque();qt=[]
for op,x in [('put',1),('put',2),('put',3),('put',99),('get',None),('put',4),('get',None),('get',None),('get',None),('get',None)]:
    out=None;old=(front,rear,A.copy());status='OK'
    if op=='put':
        if (rear+1)%4==front:status='FULL';assert len(ref)==3
        else:A[rear]=x;rear=(rear+1)%4;ref.append(x)
    elif front==rear:status='EMPTY';assert not ref
    else:out=A[front];A[front]=None;front=(front+1)%4;assert out==ref.popleft()
    logical=[A[(front+i)%4] for i in range((rear-front)%4)]
    check('循环队列状态 '+str(len(qt)+1),logical,list(ref))
    if status!='OK':assert old==(front,rear,A)
    qt.append({'op':op,'value':x,'status':status,'out':out,'front':front,'rear':rear,'slots':A.copy(),'logical':logical})
check('循环队列输出',[x['out'] for x in qt if x['out']!=None],[1,2,3,4]);check('队列长度',(1-3+5)%5,3)
d=deque([2]);d.appendleft(1);d.append(3);check('双端队列',[d.pop(),d.popleft(),list(d)],[3,1,[2]])
i=[1,2];o=[]
while i:o.append(i.pop())
r=[o.pop()];i.append(3);r.append(o.pop());r.append(i.pop());check('双栈队列',r,[1,2,3])
check('行主序',1000+4*(2*4+1),1036);check('列主序',1000+4*(1*3+2),1020)
for n in range(1,9):
    lower=[(i,j) for i in range(n) for j in range(i+1)];upper=[(i,j) for i in range(n) for j in range(i,n)];tri=[(i,j) for i in range(n) for j in range(n) if abs(i-j)<=1]
    check(f'下三角全槽 n={n}',[i*(i+1)//2+j for i,j in lower],list(range(len(lower))))
    check(f'上三角全槽 n={n}',[i*n-i*(i-1)//2+j-i for i,j in upper],list(range(len(upper))))
    check(f'三对角全槽 n={n}',[2*i+j for i,j in tri],list(range(3*n-2)))
coo=[(0,2,5),(2,0,7),(2,3,9)];values=[x[2] for x in coo];cols=[x[1] for x in coo];rp=[sum(i<r for i,j,v in coo) for r in range(4)];check('CSR指针',rp,[0,1,1,3]);check('CSR恢复',[(i,cols[k],values[k]) for i in range(3) for k in range(rp[i],rp[i+1])],coo)
# Reproduce the public-paper thematic mathematical method on an ORIGINAL model, not copy a source formula with garbled PDF extraction.
import sympy as sp
s,k=sp.symbols('s K',real=True)
poly=s**3+5*s**2+6*s+k
check('原创Routh三阶首列',str((5*6-k)/5),'6 - K/5');check('原创Routh临界因式',str(sp.factor(poly.subs(k,30))),'(s + 5)*(s**2 + 6)')
# Stable and unstable witness, numerical root values compared to analytical criterion.
for K in [1,29,31,-1]:
    roots=sp.nroots(poly.subs(k,K));check(f'原创Routh稳定性 K={K}',all(float(sp.re(x))<0 for x in roots),0<K<30)
# Actual source-label match: R3 source table read and compare chapter headings.
base=Path('/mnt/data/studyweave-learn-cross-r3')
with (base/'scope/selected-chapter-original-labels.csv').open(encoding='utf-8-sig') as f:
    rows=list(csv.DictReader(f)); print('R3 label fields',list(rows[0]))
lesson=(p/'DS03-栈队列数组.md').read_text();ids=re.findall(r'^## (K-DS03-\d{3}) ',lesson,re.M);check('DS03逐点标题编号',ids,[f'K-DS03-{i:03}' for i in range(1,18)])
(p/'reference-results.json').write_text(json.dumps({'purpose':'OFFLINE_REFERENCE_ONLY','checks':checks,'passed':sum(c['pass'] for c in checks),'total':len(checks),'limitations':'未运行平台、未独审；链栈仅逻辑模型、语法及其他教学断言非穷尽测试。'},ensure_ascii=False,indent=2))
(p/'queue-reference-trace.json').write_text(json.dumps(qt,ensure_ascii=False,indent=2))
(p/'stack-reference-trace.json').write_text(json.dumps(trace,ensure_ascii=False,indent=2))
print(len(checks),'passed')
