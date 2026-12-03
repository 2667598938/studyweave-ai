# Offline synthetic reference reproduction only; no application code or network.
from fractions import Fraction as F
import math, itertools, json
results=[]
def add(k,case,inp,out,check,limit): results.append(dict(discipline=k,case=case,input=inp,result=out,reference_check=check,limitation=limit))
# DS stable insertion vs stable sorting
arr=[(3,'a'),(1,'b'),(3,'c'),(2,'d'),(1,'e')]; a=arr[:]; trace=[]
for i in range(1,len(a)):
 v=a[i];j=i-1
 while j>=0 and a[j][0]>v[0]: a[j+1]=a[j];j-=1
 a[j+1]=v;trace.append([list(x) for x in a])
assert a==sorted(arr,key=lambda x:x[0]);add('DS','稳定插入排序',arr,{'final':a,'trace':trace},'与Python稳定排序结果一致，重复键相对顺序保留','有限样例，不证明全部算法输入')
# CO
w=8; pairs=[(100,60),(-100,-60),(-4,3),(127,1),(-128,-1)]; out=[]
for x,y in pairs:
 m=(1<<w)-1; raw=(x+y)&m; signed=raw if raw<128 else raw-256; ov=not -128<=x+y<=127; ov2=(x<0)==(y<0) and (signed<0)!=(x<0);assert ov==ov2;out.append([x,y,raw,signed,ov])
add('CO','8位补码溢出',pairs,out,'精确整数范围与同号输入/异号结果规则一致','固定8位，未检验真实硬件')
# OS independent LRU algorithms
seq=[2,1,3,2,4,1,2,3]; cap=3; stack=[]; stamps={}; trace=[]
for i,x in enumerate(seq):
 hit=x in stack; hit2=x in stamps;assert hit==hit2
 if hit: stack.remove(x)
 elif len(stack)==cap: stack.pop(0)
 if not hit2 and len(stamps)==cap: del stamps[min(stamps,key=stamps.get)]
 stack.append(x);stamps[x]=i; assert stack==sorted(stamps,key=stamps.get); trace.append(dict(page=x,hit=hit,lru_order=stack[:]))
add('OS','LRU页面置换',{'capacity':cap,'refs':seq},{'trace':trace,'misses':sum(not r['hit'] for r in trace)},'有序队列与最后访问时刻字典独立对照','顺序是LRU次序非槽位；无真实OS验证')
# CN simple TCP half-open ranges via merging intervals vs byte set
segments=[(104,108),(100,104),(102,106),(112,114),(108,112)]; starts=100; pending=[]; seen=set(); ack=starts; trace=[]
for l,h in segments:
 pending.append((l,h));seen.update(range(l,h)); cursor=starts
 for lo,hi in sorted(pending):
  if lo>cursor: break
  cursor=max(cursor,hi)
 while ack in seen: ack+=1
 assert ack==cursor; trace.append(ack)
add('CN','简化TCP累计ACK',{'next':starts,'segments_half_open':segments},trace,'区间归并与逐字节集合交叉','已建连接、无限乱序缓冲、即时ACK、无回绕，非完整协议')
# CTRL analytic critically damped step vs RK4
wn=2.; dt=.002; y=v=0.; vals=[]; maxerr=0
f=lambda y,v:(v,wn*wn*(1-y)-2*wn*v)
for i in range(1001):
 t=i*dt; ref=1-(1+wn*t)*math.exp(-wn*t);maxerr=max(maxerr,abs(y-ref))
 if i%250==0: vals.append([t,y,ref])
 if i==1000:break
 k1=f(y,v);k2=f(y+dt*k1[0]/2,v+dt*k1[1]/2);k3=f(y+dt*k2[0]/2,v+dt*k2[1]/2);k4=f(y+dt*k3[0],v+dt*k3[1]);y+=dt*(k1[0]+2*k2[0]+2*k3[0]+k4[0])/6;v+=dt*(k1[1]+2*k2[1]+2*k3[1]+k4[1])/6
assert maxerr<1e-8;add('CTRL','临界阻尼二阶单位阶跃',{'wn_rad_s':wn,'zeta':1,'dt_s':dt,'zero_initial':True},{'sample':vals,'max_abs_error':maxerr,'reference_tolerance':1e-8},'解析式对RK4逐1001点比较','仅此模型、此步长与区间，不代表通用求解器或稳定判据')
# M1 exact conditional with equiprobable dice
sample=list(itertools.product(range(1,7),repeat=2)); B=[(a,b) for a,b in sample if (a+b)%2==0];AB=[(a,b) for a,b in B if a==b];p=F(len(AB),len(B));p2=F(1,6)/F(1,2);assert p==p2==F(1,3);add('M1','条件概率',{'two_fair_dice':True,'A':'两骰同点','B':'和为偶数'},{'B_count':len(B),'AB_count':len(AB),'P_A_given_B':str(p)},'枚举36等可能结果与解析概率一致','仅合成有限样本空间；正式考纲映射待核')
# M2 determinant area by polygon
M=[[-2,1],[1,1]];pts=[(0,0),(1,0),(1,1),(0,1)];out=[(M[0][0]*x+M[0][1]*y,M[1][0]*x+M[1][1]*y) for x,y in pts];det=M[0][0]*M[1][1]-M[0][1]*M[1][0];oriented=F(sum(x*y2-x2*y for (x,y),(x2,y2) in zip(out,out[1:]+out[:1])),2);assert oriented==det==-3;add('M2','矩阵变换面积及方向',M,{'vertices':out,'det':det,'oriented_area':str(oriented),'area':str(abs(oriented))},'行列式与鞋带公式一致','只核二维单位正方形；秩与奇异情况另验')
# three text anchor cases intentionally no automated semantic correctness claim
texts=[('E1','让步与主句','Although the sample was small, the team reported a preliminary result.','Although the sample was small','the team reported a preliminary result','语法关系与译文待独立学科审核'),('E2','限定语及证据','The survey counted visits, but it did not measure learning gains.','counted visits','did not measure learning gains','语义结论及选项评分待独立学科审核'),('POL','计划与结果','学校拟试行延时开放，并计划期末评估；材料未报告实施结果。','拟试行','未报告实施结果','虚构材料；理论映射和论证待独立学科审核')]
for k,c,t,a,b,lim in texts:
 spans=[]
 for frag in (a,b):
  start=t.index(frag);end=start+len(frag);assert t[start:end]==frag and t.count(frag)==1;spans.append({'start':start,'end_exclusive':end,'text':frag})
 add(k,c,t,{'unicode_code_point_spans':spans},'仅原文锚点精确回读及唯一位置核验',lim)

print(json.dumps({'scope':'离线原创合成样例；非业务软件、非学科人审','results':results},ensure_ascii=False,indent=2))
