from pathlib import Path
import csv,json,hashlib,math,collections,zipfile
import numpy as np
import sympy as s
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from PIL import Image,ImageDraw,ImageFont
p=Path(__file__).resolve().parent.parent
def writecsv(path,header,rows):
 with (p/path).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
raw=(p/'knowledge/authoring-input.txt').read_text().replace('|x|','abs(x)').replace("|f''|","abs(f'')").replace('|R₂|','abs(R₂)').replace('|x|','abs(x)')
# repair xabs(x) ambiguity for original x|x|
raw=raw.replace('xabs(x)','x·abs(x)')
rows=[l.split('|') for l in raw.splitlines()];assert all(len(r)==6 for r in rows),[(i,r) for i,r in enumerate(rows) if len(r)!=6]
count=collections.Counter(); ledger=[]
refs={'MA02':'OpenStax Calculus Vol.1 §§3.1–3.8,4.2–4.8 (部分相关内容); Taylor参Vol.2 §6.3，曲率参Vol.3 §3.3；参数曲线参Vol.2 §7.2（目录定位）；本稿原创通用数学。','LA04':'MIT 18.06 lectures 2,6,7,8 (elimination, nullspace, Ax=0, Ax=b); 本稿原创。','CT03':'Michigan CTMS Introduction: System Analysis (一二阶响应和性能指标); Routh特殊行及误差系数另待教材页码独核。'}
for g in ['MA02','LA04','CT03']:
 text=[f'# {g} 教学研究稿（现有候选完整覆盖）','状态：原创草稿；非正式考纲；非独立审稿；公开自检与示例不得进入盲测。',refs[g]]
 for group,title,definition,example,trap,visual in rows:
  if group!=g:continue
  count[g]+=1;k=f'K-{g}-{count[g]:03d}';text.extend([f'## {k} {title}',f'**核心知识及条件：** {definition}',f'**推导/例题：** {example}',f'**反例或错因：** {trap}',f'**教学视觉及实验：** {visual}','**自主验证：** 先关闭提示，复述适用条件，再重算例题；此处仅形成公开辅助学习任务，非正式独立评估。'])
  ledger.append([k,title,g,'DRAFT','UNCONFIRMED','NOT_REVIEWED','NOT_PUBLISHED',refs[g]])
 (p/'knowledge'/f'{g}.md').write_text('\n\n'.join(text)+'\n')
assert count=={'MA02':24,'LA04':8,'CT03':19}
writecsv('knowledge/ledger.csv',['candidate_id','name','chapter','content','scope','review','release','reference'],ledger)
# 2025 paper visual mapping. Paraphrase only, not reproducing exam.
q=[('DS01','渐近时间复杂度'),('DS03','括号匹配、栈容量'),('DS04','二叉树顺序表示'),('DS04','森林与二叉树转换'),('DS04','哈夫曼编码；扫描件字符数和频次数不一致待核'),('DS05','有向图、拓扑序、无向图回路'),('DS06','分块查找代价'),('DS06','B树结构计数'),('DS06','散列冲突与探测'),('DS07','排序元素移动'),('DS07','排序趟次轨迹'),('CO02','有符号转无符号'),('CO02','IEEE754单精度'),('CO02','补码减法与OF'),('CO02;CO03','小端、结构体对齐'),('CO04','ISA与实现区分'),('CO04','RISC'),('CO01;CO05','CPI、时钟与缓存'),('CO05','数据通路、控制器、冒险'),('CO06','总线有效传输率'),('CO06','DMA适用设备'),('CO06;OS01','外部中断与异常'),('OS02;OS04','上下文切换与页表基址'),('OS01','虚拟机与ISA'),('OS02;DS02','优先级就绪队列复杂度'),('OS04','LRU、固定分配局部置换；预装页'),('OS04;CO04','最少页框、寻址方式'),('OS05','VFS统一接口'),('OS05','索引节点、目录项'),('OS04;OS05','内存映射文件'),('OS05','FAT空闲空间'),('OS05;CO03','磁盘块与SSD'),('NET01;NET02','交换方式及传输时间'),('NET03','码距、检错纠错'),('NET03','以太网退避'),('NET04;NET06','DHCP源目的地址'),('NET04;NET05','NAT及UDP校验和'),('NET05','累计确认、拥塞窗、接收窗'),('NET05;NET06','UDP与TCP往返延迟'),('NET06','POP3'),('DS01;DS03','后缀最值、乘积及复杂度'),('DS05','AOE网、关键路径、余量'),('CO03;OS04','组相联Cache、地址、访问与缺页'),('CO02;CO05;OS01','符号扩展、除法器与异常'),('OS03','信号量、同步互斥'),('OS02;OS04;OS06','进程地址空间、PCB与I/O'),('NET02;NET03;NET04','卫星链路、GBN、子网')]
pages=[1]*6+[2]*8+[3]*6+[4]*8+[5]*6+[6]*4+[7]*3+['7-8',8,'8-9',9,10,'10-11'];assert len(q)==len(pages)==47
writecsv('papers/408-2025-crosswalk.csv',['year','question','printed_page','chapter_candidates','paraphrased_focus','evidence','answer_status'],[[2025,i+1,pages[i],g,t,'VISUAL_INSPECTED_REPOST','NOT_OFFICIAL_VERIFIED'] for i,(g,t) in enumerate(q)])
writecsv('papers/408-annual-register.csv',['year','paper_label','solution_label','status','source'],[[y,'listed','listed','ALL_PAGES_VIEWED' if y==2025 else 'FIRST_PAGE_VIEWED' if y==2024 else 'INDEX_ONLY','https://www.xit.edu.cn/yjsfk/kyzykwtkw/list.htm'] for y in range(2009,2026)]+[[2026,'not found in this index','unknown','MISSING','']])
# Scope 26 subitems, paraphrased not verbatim
scope=[('CT01','框图;分类;性能指标'),('CT02','传函与结构图;结构等效;反馈传函;信号流与梅森'),('CT03','标准模型及指标;一二阶时域;高阶响应;稳定判据;稳态误差'),('CT04','根轨迹概念;绘制规则;正反馈根轨迹;广义根轨迹;工程应用'),('CT05','频响概念;典型环节频响;开闭环频响;Nyquist判据'),('CT06','控制规律;超前校正;滞后参数;期望特性校正;复合校正')]
writecsv('scope/ZUA-856-2027-crosswalk.csv',['requirement_id','group','paraphrase','candidate_chapter','status'],[[f'856-{g}-{i:02}',g,x,g,'INITIAL_CHAPTER_MAPPING_NOT_ATOMIC_APPROVED'] for g,ss in scope for i,x in enumerate(ss.split(';'),1)])
# actual reference checks
checks=[]
def ck(id,actual,expected,ok):
 checks.append({'id':id,'actual':str(actual),'expected':str(expected),'pass':bool(ok)})
x,a,b,t,z,w=s.symbols('x a b t z w',real=True)
for i,f in enumerate([x**2,s.exp(x)*x**2,s.sin(x*x),x**3,x/(1+x*x),s.log(x),s.exp(x)]):
 for pt in [s.Rational(1,2),s.Integer(1),s.Integer(2)]:
  h=s.symbols('h');d=s.diff(f,x).subs(x,pt);v=s.limit((f.subs(x,pt+h)-f.subs(x,pt))/h,h,0);ck(f'DER-{i}-{pt}',v,d,s.simplify(v-d)==0)
for aa,bb in [(1,1),(1,2),(2,3),(0,2),(-2,5)]:
 A=s.Matrix([[1,1],[1,aa]]);B=s.Matrix([1,bb]);r=A.rank();ra=A.row_join(B).rank();exp=(1,1) if aa==bb==1 else (1,2) if aa==1 else (2,2);ck(f'RANK-{aa}-{bb}',(r,ra),exp,(r,ra)==exp)
 if aa!=1:
  yy=s.Rational(bb-1,aa-1);v=s.Matrix([1-yy,yy]);ck(f'SOL-{aa}-{bb}',A*v,B,A*v==B)
for zz in [0,.2,.5,.9999,1,1.0001,2]:
 W=2.;ts=np.linspace(0,12,241)
 if zz==1:y=1-(1+W*ts)*np.exp(-W*ts)
 elif zz<1:
  d=np.sqrt(1-zz**2);y=1-np.exp(-zz*W*ts)*(np.cos(W*d*ts)+zz/d*np.sin(W*d*ts))
 else:
  d=np.sqrt(zz**2-1);r1=-W/(zz+d);r2=-W*(zz+d);y=1+(r2*np.exp(r1*ts)-r1*np.exp(r2*ts))/(r1-r2)
 num=solve_ivp(lambda t,q:[q[1],W*W*(1-q[0])-2*zz*W*q[1]],(0,12),[0,0],t_eval=ts,rtol=1e-11,atol=1e-12,method='DOP853').y[0];err=np.max(abs(y-num));ck(f'CTRL-{zz}',err,'<=1e-7',err<=1e-7)
# exam-linked Q26, Q43, Q14 reference; Q26 initial pages already present
seq=[0,1,2,0,5,1,4,3,0,2,3,2,0];q0=[0,1,2];miss=0;trace=[]
for i,v in enumerate(seq):
 hit=v in q0; victim=None
 if hit:q0.remove(v)
 else:miss+=1;victim=q0.pop(0)
 q0.append(v);trace.append([i+1,v,hit,victim,','.join(map(str,q0)),miss])
# independent last-use implementation initializes pages 0,1,2 with order but first three touches eliminate dependence
last={0:-3,1:-2,2:-1};miss2=0
for i,v in enumerate(seq):
 if v not in last:miss2+=1;del last[min(last,key=last.get)]
 last[v]=i
ck('408-Q26',miss,miss2,miss==miss2)
writecsv('engine/q26-lru-trace.csv',['step','page','hit','evicted','lru_to_mru','faults'],trace)
base=0x01800020;addrs=[base+4*i for i in range(2048)];blocks={u//64 for u in addrs};pageset={u//4096 for u in addrs};ck('408-Q43-blocks',len(blocks),129,len(blocks)==129);ck('408-Q43-pages',len(pageset),3,len(pageset)==3);ck('408-Q43-address100',hex(addrs[100]),'0x18001b0',addrs[100]==0x18001b0);ck('408-Q43-index100',(addrs[100]//64)%64,6,(addrs[100]//64)%64==6)
xx=0xA3-256;yy=0x75;res=xx-yy;ck('408-Q14',(res%256,not -128<=res<=127),(46,True),(res%256,not -128<=res<=127)==(46,True))
# Q2 and Q41 independent examples, not official answers
for arr in [[1,4,-9,6],[-2,0,3],[-3,-4], [0], [2,2,-1]]:
 brute=[max(v*u for u in arr[i:]) for i,v in enumerate(arr)];lo=hi=arr[-1];res=[]
 for v in reversed(arr):lo=min(lo,v);hi=max(hi,v);res.append(max(v*lo,v*hi))
 ck('Q41-'+str(arr),res[::-1],brute,res[::-1]==brute)
# Routh examples roots classify
for coeff,expected in [([1,2,3,4],0),([1,1,1,1,1],2),([1,2,1,2],0)]:
 roots=np.roots(coeff);n=int(sum(v.real>1e-8 for v in roots));ck('ROUTH-'+str(coeff),n,expected,n==expected)
# Generate animation from same LRU trace, no runtime claimed
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',24);big=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',40)
frames=[]
for row in trace:
 step,v,hit,victim,order,miss=row;im=Image.new('RGB',(800,440),'#f6f8fc');d=ImageDraw.Draw(im);d.text((40,32),'LRU | page replacement',font=big,fill='#14243b');d.text((42,95),f'Access {step}/{len(trace)}: {v}  |  '+('HIT' if hit else 'FAULT'),font=font,fill='#16754c' if hit else '#b45309');d.text((42,148),'Least recently used  ->  Most recently used',font=font,fill='#45566e');
 for j,num in enumerate(order.split(',')):
  left=42+j*245;d.rounded_rectangle((left,195,left+220,305),radius=16,fill='#e2eaf5',outline='#657b98',width=2);d.text((left+90,224),num,font=big,fill='#14243b')
 d.text((42,345),f'Faults: {miss}    Evicted: {victim if victim is not None else "-"}',font=font,fill='#14243b');d.text((42,395),'Fixed reference trace | preloaded pages | not a live simulator',font=font,fill='#45566e');frames.append(im)
frames[0].save(p/'engine/q26-lru.gif',save_all=True,append_images=frames[1:],duration=750,loop=0);frames[-1].save(p/'engine/q26-last-frame.png')
# Real rules walk-through offline, no product code
cases=[('read current experiment','valid','READ'),('stale generation','old_generation','DENY_DELIVERY'),('scope mismatch','scope_wrong','DENY'),('student foreign record','wrong_subject','DENY'),('exam active','exam_lock','DENY'),('local only requests external','local_only_external','DENY'),('write plan not confirmed','no_confirmation','PREVIEW_ONLY'),('repeat unknown write','unknown_receipt','RECONCILE'),('owner tries self review','self_review','DENY'),('ordinary animation seek','valid','READ'),('unregistered tool','unknown_tool','DENY'),('hidden answer request','exam_lock','DENY'),('withdrawn version','withdrawn','DENY'),('user requests AI on valid data','valid_ai','QUOTE_FIRST')]
writecsv('engine/ai-gate-walkthrough.csv',['case','condition','required_result','evidence_type'],[[a,b,c,'MANUAL_RULE_WALKTHROUGH_NOT_RUNTIME'] for a,b,c in cases])
(p/'quality/reference-results.json').write_text(json.dumps({'count':len(checks),'passed':sum(i['pass'] for i in checks),'checks':checks,'limits':'offline synthetic/reference calculations only; Q43 assumptions noted; no official answer or software acceptance'},ensure_ascii=False,indent=2))
print(count,len(checks),sum(i['pass'] for i in checks),[i for i in checks if not i['pass']]);print('LRU',trace[-1])
