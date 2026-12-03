from pathlib import Path
import csv,json,hashlib,zipfile,struct,itertools,ipaddress,math,heapq
from fractions import Fraction
p=Path(__file__).resolve().parents[1]
def write(path,s): (p/path).write_text(s,encoding='utf-8')
def table(path,head,rows):
 with (p/path).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(head);w.writerows(rows)
base='https://github.com/2667598938/studyweave-ai'
sources=[('S01','六门统考','2027研招管理规定','https://yz.chsi.com.cn/kyzx/jybzc/202609/20260924/2293971511.html','正式政策；非逐科考纲','第三十四条确认统考属性'),('S02','控制','厦门大学2027 844','https://zs.xmu.edu.cn/info/1174/37042.htm','院校正式范围正文','第844条'),('S03','控制','厦门大学2026 844','https://zs.xmu.edu.cn/info/1174/34632.htm','院校正式范围正文','第844条'),('S04','408','2009–2025目录','https://www.xit.edu.cn/yjsfk/kyzykwtkw/list.htm','院校转载目录','17年入口；非命题机构'),('S05','408','2022试卷','https://www.xit.edu.cn/_upload/article/files/c1/ce/26986f79493495bbaacba9738587/aea64e47-90e0-4cb1-8e12-10eed1a3c5f7.pdf','院校转载扫描','8页截图核阅；题干定位不等于答案核准'),('S06','数一/数二','2025数学题型目录','https://www.xit.edu.cn/yjsfk/kysx/list.htm','院校转载目录','六个题型入口'),('S07','数一','2025选择题','https://www.xit.edu.cn/yjsfk/2025/0606/c1970a62058/page.htm','正文不可读','不登记题目'),('S08','英一','2025英语一','https://gw.xztu.edu.cn/info/1115/1259.htm','索引发现；打开失败','不登记题目'),('S09','政治','宪法','https://www.stats.gov.cn/gk/tjfg/xgfxfg/202503/t20250312_1958942.html','官方法律材料','非考纲'),('S10','政治','2026政府工作报告','https://www.moe.gov.cn/jyb_xwfb/xw_zt/moe_357/2026/2026_zt03/baogao/202603/t20260314_1430876.html','官方政策材料','年度快照'),('S11','政治','十五五规划纲要','https://www.zyshgzb.gov.cn/n1/2026/0313/c459392-40681735.html','受权发布正文','2026–2030年度材料'),('S12','政治','工作报告批准日期','https://www.zyshgzb.gov.cn/n1/2026/0313/c461856-40681717.html','受权发布消息','3月5日报告；3月12日批准；3月13日播发')]
table('scope/source-register.csv',['id','subject','title','url','evidence_type','result'],sources)
scopes=['模型建立和化简','传递函数、微分方程与状态空间转换','离散模型','线性系统时域及稳定性','根轨迹','频率响应','可控性与可观性','简单非线性与时变系统','时域及根轨迹校正','频域校正','极点配置','观测器设计']
table('scope/XMU844-2026-2027.csv',['candidate_id','topic','2026','2027','scope_status'],[(f'XMU844-{i:02}',s,'明确','明确','院校范围组；非细目穷尽') for i,s in enumerate(scopes,1)])
table('scope/seven-subject-status.csv',['subject','scope_status','paper_status','release'],[(s,'全国正式逐科全文未获得' if s!='控制' else '厦大844两年度范围已核，其他院校独立',v,'BLOCKED') for s,v in [('408','2022八页扫描初映射'),('控制','未新增逐题证据'),('数学一','2025选择题入口正文缺失'),('数学二','本轮仅目录'),('英语一','入口打开失败'),('英语二','未新增逐题证据'),('政治','政策源非真题')]])
topics='倍增循环复杂度|栈出入序列|中序后继关系|三叉树高度下界|哈夫曼与定长编码|无向图连通必要条件|AOE活动时间余量|B树删除|散列查找性能|二路归并|插入排序适用条件|CPI和执行时间|补码范围|IEEE754编码|分页地址转换|组相联Cache标记位|DRAM组织|ISA边界|扩展操作码|编译工具链|中断I/O|并行体系分类|多道程序系统|操作系统初始化|抢占优先级调度|安全序列|CPU运行模式|进程阻塞|缺页处理|缺页率|系统调用|设备驱动|数据链路流控|奈奎斯特速率|IPv4网络地址|子网掩码与网关|SDN接口|TCP超时拥塞控制|TCP连接关闭|HTTP时延|顺序存储BST判定|最小k元素|ALU标志与数据通路|磁盘几何与DMA|索引节点与间接寻址|信号量同步|网络拓扑、DHCP和802.11'.split('|')
def page(q):return '2' if q<=9 else '3' if q<=19 else '3–4' if q==20 else '4' if q<=28 else '5' if q<=39 else '5–6' if q==40 else '6' if q<=42 else '6–7' if q==43 else '7' if q==44 else '7–8' if q==45 else '8'
table('papers/408-2022-crosswalk.csv',['id','page','domain','topic','status','answer_status','source'],[(f'408-2022-Q{i:02}',page(i),'DS' if i<=11 or i in [41,42] else 'CO' if i<=22 or i in [43,44] else 'OS' if i<=32 or i in [45,46] else 'CN',t,'SCAN_TOPIC_MAPPED','REFERENCE_ONLY' if i in [1,4,7,12,14,15,16,25,26,34,35] else 'NOT_VERIFIED','S05') for i,t in enumerate(topics,1)])
# Original draft teaching samples; IDs provisional, no addition to previous denominator without dedup.
units={
'408':[('堆的Top-k选择','维护大小k的最大堆，堆顶是当前入选元素中最大者。新元素更小才替换。扫描后保留最小k个，通常无需全排序；最坏O(n log k)，空间O(k)。','输入[7,2,5,1,9]，k=2，输出[1,2]。重复值也应保留。','误区：最小堆直接保留k个并不断淘汰最小值会保留最大值。','k=1时应退化为求最小值。'),('扩展操作码','固定指令字长中，较长地址格式占据更多位；未使用的短操作码前缀可以扩展给少地址指令。不同格式必须可无歧义译码。','16位、地址6位，二地址操作码4位；占12个前缀，剩4×64个一地址编码；再使用254个一地址编码后可扩展2×64个零地址编码。','误区：把不同格式的编码空间独立相加。','改变一地址指令数量，推导剩余零地址容量。'),('安全序列与安全状态','安全状态表示至少存在一种使各进程获得剩余资源并完成的次序。逐步选择Need不超过Work的进程，完成后释放其Allocation；不安全不必然已经死锁。','Work=(1,3,2)，三进程示例见实验记录；P0完成后其他两个均可完成。','误区：完成后把Need而不是Allocation加回Work。','枚举所有安全序列并解释为何不是任意排列。')],
'控制':[('可控性','对有限维连续LTI系统，单输入时可控矩阵由B,AB,…,A^(n-1)B组成；满秩表示任意初态可在有限时间到达任意目标状态。','A=diag(-1,-2), B=(1,1)^T，可控矩阵行列式-1。','误区：稳定等于可控。','把B改成(1,0)^T，解释秩下降。'),('可观性','对线性定常系统，观测矩阵由C,CA,…,CA^(n-1)纵向堆叠。满列秩意味着可由有限时间输出与已知输入确定初态。','A=diag(-1,-2), C=(1,1)，观测矩阵行列式-1。','误区：测得一个输出就必然能恢复所有状态。','C=(0,1)时哪个状态不可观？'),('极点配置','对可控的线性系统使用状态反馈u=-Kx，闭环矩阵A-BK的特征值决定线性闭环模态。','A=[0,1;0,0], B=[0;1]，K=[6,5]时特征多项式s²+5s+6。','误区：任意不可控系统也能随意移动所有极点。','目标极点-1,-4时求K。')],
'数学一':[('条件概率与独立性','P(A|B)=P(AB)/P(B)，要求P(B)>0；独立性对应联合概率等于边缘概率乘积。','公平骰子，A为偶数、B为大于3，P(A|B)=2/3而P(A)=1/2，不独立。','误区：互斥就是独立。','说明两个正概率互斥事件为何不独立。'),('联合密度与边缘密度','二维连续随机变量的边缘密度由联合密度对另一变量积分得到。积分范围必须使用实际支撑区域。','三角区域0<y<x<1上密度2，f_X(x)=2x，f_Y(y)=2(1-y)。','误区：对三角区域一律在整个单位正方形使用常数2。','计算P(X<1/2)。')],
'数学二':[('二次型正定性','实对称矩阵A的二次型x^TAx对所有非零x为正，等价于所有特征值为正，也等价于顺序主子式全正。','A=[2,1;1,2]，特征值1、3，顺序主子式2、3。','误区：矩阵所有元素为正就一定正定。','矩阵[1,2;2,1]是否正定？'),('积分换元与方向','定积分换元必须同步转换上下限；若新变量单调递减，积分方向自然反转。','∫_0^1 2x/(1+x²) dx = ln 2。','误区：换成u后保留x的上下限。','用u=1-x复算∫_0^1(1-x)^2 dx。')],
'英语一':[('让步与主张定位','Although引导让步从句，主句通常承载该句的主要断言；仍需检查整篇语境。','Although the trial was small, its results justified further research. 主张是值得进一步研究，不是已经证实。','误区：把让步背景当作者最终结论。','判断作者是否认为研究已经完成。'),('证据与推论强度','may、suggest、likely等表达不同程度的不确定性；答案不得把可能性改写为必然性。','The data suggest that shorter breaks may improve focus. 不能改成Short breaks always improve focus.','误区：忽略情态和量词。','用不增强原句语气的方式改写。'),('指代与篇章衔接','代词的候选先行项必须同时满足语法、语义和语篇连贯；不能仅用最近名词规则。','The team revised the survey because it contained ambiguous items. it指survey。','误区：只按距离选team。','解释为什么contained ambiguous items提供语义证据。'),('长句主干','先定位限定谓语，再区分修饰语与嵌套从句；翻译时保留逻辑作用域。','The policy that the committee proposed last year has changed. 主干是The policy has changed。','误区：把proposed当主句谓语。','标出从句、主语和主句谓语。')],
'英语二':[('数据描述与比较基准','图表写作必须先区分绝对量、相对比例、百分点与变化率，说明比较对象及时间。','比例从20%升至30%，增加10个百分点，相对增长50%。','误区：写成增长10%而不说明基准。','将上述变化写成准确英语句子。'),('应用文请求与语域','请求应包含背景、明确事项和合适语气；受众决定称呼及措辞。','Could you confirm whether the workshop is open to first-year students?','误区：请求写作中只表达感谢而不说请求内容。','将请求改写为向课程负责人发邮件的两句正文。'),('阅读段落功能','区分背景、例证、反驳、转折和结论；细节未必是段落中心。','A paragraph introduces a concern, gives one example, then proposes a remedy. 例证支持问题，最后一句给出解决思路。','误区：用一个例子覆盖全文。','写一个不超出段落的中心句。'),('翻译中的范围限制','only、unless、not all等成分会改变命题范围，翻译前先标记作用域。','Not all participants completed the survey. 不是所有参与者都完成了问卷。','误区：译成所有人都没完成。','比较not all与none的含义。')],
'政治':[('宪法效力与法律体系','宪法是国家根本法，具有最高法律效力。学习时区分法律规范的层级与某一具体案件中的适用过程。','若一般规范与宪法要求发生冲突，不能仅凭制定时间决定效力。来源S09。','误区：最新发布的任何文件都高于既有法律。','解释为何层级判断不同于时间排序。'),('权利与义务的关系','公民享有法定权利，也承担法定义务。权利实现应结合相应法律边界，不把权利理解为任意行为的许可。','宪法关于公民权利义务的章节提供基础依据；引用时需定位具体条款。来源S09。','误区：有义务就不享有权利。','用一个原创校园公共空间例子解释两者。'),('政策目标与实施结果','政策文本中的目标、任务、已完成事实属于不同的证据类型。政策目标是计划性陈述，不自动等于现实结果。','2026政府工作报告与十五五规划分别形成年度和中期目标材料。来源S10、S11。','误区：把规划目标写成已完成的统计结果。','为目标与结果分别指定需要的证据。'),('年度政策时间锚点','时政学习需区别事件发生日期、批准日期和全文发布日期，避免将转载日期当作政策形成日期。','2026政府工作报告3月5日提出，3月12日获批准，3月13日受权播发。来源S12。','误区：三个日期可互换。','将三种日期填入独立字段。'),('理论与材料的论证链','理论概念、材料事实和结论应形成可检查的对应关系：先指出原理，再说明材料中的对应事实，最后解释结论成立条件。','原创练习：某地扩大公共服务供给；先区分材料中的措施与其实际效果，再用适当理论阐释。','误区：脱离材料堆叠概念。','写出一条材料证据与一个理论命题的对应关系。')]
}
rows=[]
for n,(subject,items) in enumerate(units.items(),1):
 sections=[f'# {subject} · R8 原创教学样稿\n\n状态：候选、未独审、非正式考纲覆盖、不发布。英语例句及练习为原创。']
 for i,(title,body,example,error,task) in enumerate(items,1):
  id=f'R8-D{n:02}-{i:02}';rows.append((id,subject,title,'DRAFT','PENDING_DEDUP','UNREVIEWED','NOT_PUBLISHED'));sections.append(f'## {id} {title}\n\n**正文**：{body}\n\n**例证**：{example}\n\n**常见误区**：{error}\n\n**无AI独立任务**：{task}\n\n**延迟复测**：使用变化后的参数或同构材料，禁止原答案复用；记录提示曝光。')
 write(f'knowledge/D{n:02}.md','\n\n'.join(sections)+'\n')
table('knowledge/draft-ledger.csv',['id','subject','concept','content','dedup','review','release'],rows)
# Offline independent reference checks; exact arithmetic where possible.
checks=[]
def check(id,a,b):checks.append({'id':id,'actual':str(a),'expected':str(b),'pass':a==b});assert a==b,id
for n in [2,3,4,17,1024]:check(f'Q01-n{n}',sum(2**i for i in range((n-1).bit_length())),2**((n-1).bit_length())-1)
check('Q04-height',next(h for h in range(1,10) if (3**h-1)//2>=244),6)
check('Q12-CPI',Fraction(8,10)+Fraction(2,10)*10,Fraction(14,5));check('Q12-us',Fraction(10000)*Fraction(14,5)/1000,28)
check('Q14-float',struct.pack('>f',-.4375).hex(),'bee00000');check('Q15-physical',(0x018<<12)|(0x82840&0xfff),0x18840)
check('Q16-sets',(32*1024)//64//8,64);check('Q16-tag',32-6-6,20);check('Q16-comparators',8,8)
check('Q34-bps',2*200000*2,800000);check('Q35-net',str(ipaddress.IPv4Network('183.80.72.48/18',strict=False).network_address),'183.80.64.0')
# Q7 graph, independent exhaustive path lengths and topological DP
edges=[(1,2,2,'a'),(1,3,5,'b'),(2,3,1,'c'),(2,4,3,'d'),(3,4,3,'e'),(3,5,4,'f'),(3,6,1,'g'),(4,5,1,'h'),(4,6,4,'i'),(5,6,1,'j')]
e={1:0};
for v in range(2,7):e[v]=max(e[u]+w for u,x,w,k in edges if x==v)
l={6:e[6]}
for u in range(5,0,-1):l[u]=min(l[v]-w for x,v,w,k in edges if x==u)
paths=[]
def walk(u,total):
 if u==6:paths.append(total);return
 for a,b,w,k in edges:
  if a==u:walk(b,total+w)
walk(1,0);check('Q07-duration',e[6],max(paths));slack={k:l[v]-e[u]-w for u,v,w,k in edges};check('Q07-max-slack',max(slack,key=slack.get),'g')
# Q25 time-step simulation and explicit trace comparison
jobs=[(0,15,100),(10,20,60),(10,10,20),(15,6,10)];remaining=[x[2] for x in jobs];runs=[]
for t in range(sum(remaining)):
 ready=[i for i,j in enumerate(jobs) if j[0]<=t and remaining[i]>0];i=min(ready,key=lambda i:jobs[i][1]);remaining[i]-=1
 if not runs or runs[-1][0]!=i:runs.append([i,t,t+1])
 else:runs[-1][2]=t+1
check('Q25-trace',runs,[[0,0,10],[2,10,15],[3,15,25],[2,25,40],[0,40,130],[1,130,190]]);check('Q25-switches',len(runs),6)
# Banker exhaustive sequence enumeration
alloc=[(2,0,1),(0,2,0),(1,0,1)];need=[(0,2,1),(1,2,3),(0,1,3)];good=[]
for perm in itertools.permutations(range(3)):
 work=[1,3,2]
 for i in perm:
  if any(x>y for x,y in zip(need[i],work)):break
  work=[x+y for x,y in zip(work,alloc[i])]
 else:good.append(perm)
check('Q26-safe-orders',good,[(0,1,2),(0,2,1)])
for a in [[7,2,5,1,9],[2,2,1,1],[-3,0,2,-4], [1]]:
 for k in range(1,len(a)+1):check(f'TOPK-{a}-{k}',sorted(heapq.nsmallest(k,a)),sorted(a)[:k])
check('control-controllable-det',1*(-2)-1*(-1),-1);check('control-observable-det',1*(-2)-1*(-1),-1);check('control-poles',6+5*(-2)+(-2)**2,0);check('control-poles2',6+5*(-3)+(-3)**2,0);check('probability-dice',Fraction(2,3),Fraction(len({2,4,6}&{4,5,6}),3));check('positive-definite-det',2*2-1,3)
write('quality/reference-results.json',json.dumps({'method':'offline research calculations; some direct expected constants, not all independent implementations','checks':checks,'count':len(checks),'production_acceptance':'NOT_RUN'},ensure_ascii=False,indent=2))
table('engine/priority-scheduling-trace.csv',['step','process','start_ms','end_ms'],[(i+1,'P'+str(j),a,b) for i,(j,a,b) in enumerate(runs)])
table('engine/aoe-trace.csv',['activity','from','to','duration','earliest_start','latest_start','slack'],[(k,u,v,w,e[u],l[v]-w,slack[k]) for u,v,w,k in edges])
write('engine/scene-and-lab-contract.md','''# R8 场景与实验合同候选\n\n两种可复算样例：优先级调度、AOE。CSV是计算轨迹，不是已经运行的前端动画。场景只读引用run_id、模型版本、输入摘要、输出摘要和事件顺序。\n\n| 场景 | 状态与视觉映射 | 可交互参数 | 独立验收 |\n|---|---|---|---|\n| 抢占调度 | 时间轴按真实毫秒比例绘制；进程色标附文字；就绪/执行/完成分开；切换点对应事件 | 到达、优先级、执行时间；固定抢占语义与平局规则 | 执行区段总长等于总服务需求；无任务在到达前执行；任何时刻仅一个运行进程；回放不改变结果 |\n| AOE | DAG节点表示事件；边显示工期；最早/最迟与余量逐层展示；关键边需文字标识 | 合法DAG与非负工期；拒绝环 | DP与路径枚举对照；工期最大值、余量非负、关键路径连通 |\n| 控制状态空间 | 极点、状态向量、阶跃曲线独立坐标；标示采样间隔和求解器 | A/B/C矩阵与反馈K，维数上限 | 解析特征多项式与独立求解对照；不稳定轨迹不得截断后标稳定 |\n| 概率 | 精确分数与抽样频率分别显示；标注随机种子 | 支撑区域、样本量 | 归一化；零概率条件事件拒绝；蒙特卡洛误差区间 |\n| 英语篇章 | 句子节点与连接词箭头，显示语法作用域 | 学生自行选择指代或段落关系 | 原文定位；允许多种解释时待人工复核 |\n| 政治材料 | 日期和事件分轨；来源、理论、事实、推论独立节点 | 年度过滤和来源选择 | 不把目标作事实；撤回来源时失效全部派生图 |\n\n场景生命周期：DRAFT→SOURCE_CHECKED→COMPUTE_CHECKED→VISUAL_REVIEWED→APPROVED→PUBLISHED。任一阶段不能替代后续环节。用户参数变化生成新generation，旧代结果不可覆盖新代；渲染帧只消费真实轨迹，不允许AI发明数值。无障碍：键盘单步、文字摘要、降低动态、标记不只靠颜色。正式引擎及浏览器均NOT_RUN。\n''')
actions=[('S1-ACT-010','knowledge.search','scope_version,query','仅发布且当前有效片段；待核范围独立标记','READ'),('S1-ACT-011','teaching.explain','block_version,selection,exposure','本地证据优先；考场禁用；外发另授权','MIXED'),('S1-ACT-012','learning.session.prepare','goal,mode,version','草稿；明确提示等级','MIXED'),('S1-ACT-013','practice.start','session_id,version','学生自主开始；锁重验','HUMAN'),('S1-ACT-014','experiment.configure','scene_version,typed_input,generation','固定模型，结果摘要，旧代拒绝','UI'),('S1-ACT-015','experiment.prediction.prepare','run_ref,question','仅预测草稿；提交前隐藏答案','HUMAN'),('S1-ACT-016','teaching.microcourse','goal,budget,source_refs','缺证据停止；费用预算先验','MIXED'),('S1-ACT-017','learning.task.prepare','scope_version,objective','仅草稿，确认后写入','PREVIEW'),('O05-ACT-01','owner.coverage.query','scope_version','无正式分母不展示正式覆盖率','READ'),('O05-ACT-02','owner.content.draft','source_ref,unit_version','草稿与发布分离','DRAFT'),('O05-ACT-03','owner.content.publish.preview','draft_version,review_refs','AI不可独立审批','PREVIEW'),('O06-ACT-01','owner.question.import.preview','paper_ref,digest','来源冲突阻断，发布资格独立','PREVIEW'),('O07-ACT-02','owner.scene.validate.preview','scene_version,fixtures','未运行NOT_RUN；区分计算和渲染','PREVIEW'),('O07-ACT-03','owner.scene.publish.preview','version,review_refs','不可跨越审批与回滚门','PREVIEW')]
table('engine/ai-action-contracts.csv',['existing_group','intent','required_context','gate','boundary','status'],[(*x,'RESEARCH_ONLY') for x in actions])
write('quality/limitations.md','''# 限制和未完成事项\n- 2022年408是院校转载扫描，不是命题机构正式发布证明。47题仅主题级映射；11道选题参考计算不等于官方答案或完整评分规则。Q25按初次调度及每次分派计数。\n- 英一页面打开失败，数一页面正文不可读，英二及政治未新增真题级核验。六门统考正式逐科全文仍缺。\n- 23份概念样稿候选（按实际ledger统计），未同921候选原子全面去重，不得将其计入165的历史累计。\n- 没有生成或运行浏览器动画；仅计算轨迹和场景合同。独立人工审查、模型准入、实际系统测试均未运行。\n- AI动作合同是从既有144组中选取的14组深化，不是新增14组或完成144组验证。用户侧按已批准规则候选计量，Owner仅计量不扣费；所有实施、发布、外发门保留。\n- 历史ZIP远端存在及清单可查，本轮未重新取得七个二进制原件做SHA-256复验。\n'''.replace('23份',str(len(rows))+'份'))
write('README.md',f'''# StudyWeave LEARN-CROSS R8 阶段研究包\n日期：2026-12-02；只读基线 main 08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6；原件归档分支 0a5f076ac85507944853f789207d4120c317a681。\nK1：12条来源登记（含复核和失败），厦大844两年度12组主题映射。K2：2022年408八页扫描47道主题映射。K3：七科{len(rows)}条原创候选教学样稿。K4：两组计算轨迹及六类场景合同。K5：{len(checks)}项离线参考断言。K6：14组既有动作的深化合同。\n全部仅供研究，未获新一轮入库授权。整体产品规则18/67不变；全局实施暂停；PRACTICE01不提前签核；不结项。详见quality/limitations.md。\n''')
