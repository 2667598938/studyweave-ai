from pathlib import Path
import csv,json,hashlib,math,collections,itertools,zipfile,io
import numpy as np
from scipy.integrate import solve_ivp
from PIL import Image,ImageDraw,ImageFont
from fractions import Fraction as F
import sympy as sp
P=Path('/mnt/data/studyweave-learn-cross-r3'); R2=Path('/mnt/data/studyweave-learn-cross-r2')
def write(path,txt):
 p=P/path;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(txt,encoding='utf-8')
def js(path,x):write(path,json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def tab(path,head,rows):
 p=P/path;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('w',encoding='utf-8-sig',newline='') as f:w=csv.writer(f);w.writerow(head);w.writerows(rows)
# Exact source labels for ten selected chapter groups, read from pinned remote topics.csv, not fabricated IDs.
labels={
'DS03':'顺序栈|链栈|共享栈|括号匹配|中缀后缀转换|后缀表达式求值|递归调用栈|顺序队列|循环队列判空判满|链队列|双端队列|栈队列互相实现|数组地址计算|对称矩阵压缩|三角矩阵压缩|三对角矩阵压缩|稀疏矩阵存储',
'CO03':'存储层次|SRAM|DRAM刷新|ROM|Flash|存储芯片扩展|字扩展|位扩展|交叉编址|磁盘容量|磁盘访问时间|SSD基础|局部性|Cache直接映射|全相联|组相联|替换算法|写直达|写回|写分配|命中率与平均访问时间|虚拟地址转换|TLB|页式存储与Cache关联',
'OS04':'逻辑物理地址|重定位|内存保护|连续分配|首次适应|最佳适应|碎片|基本分页|页表|多级页表|快表|分段|段页式|请求分页|缺页处理|OPT|FIFO|LRU|Clock|Belady异常|工作集|抖动|内存映射文件',
'NET05':'端口与复用|UDP|TCP报文段|序号确认号|三次握手|四次挥手|TIME_WAIT|可靠传输|重传超时|TCP滑动窗口|流量控制|慢启动|拥塞避免|快重传快恢复',
'MA02':'导数定义|可导与连续|切线与法线|求导规则|复合函数求导|隐函数求导|参数方程求导|反函数求导|高阶导数|微分|费马定理|罗尔定理|拉格朗日中值定理|柯西中值定理|洛必达法则|泰勒公式|单调性|极值|最值|凹凸性|拐点|渐近线|函数图像|曲率',
'LA04':'齐次方程组|非齐次方程组|解的判定|基础解系|解空间|通解|高斯消元|参数方程组',
'EN03':'主旨|段落功能|细节定位|推理判断|作者态度|词义猜测|例证作用|观点与事实|逻辑衔接|转折让步|因果关系|同义替换|选项排除|偷换概念|范围扩大缩小|阅读证据定位|限时训练',
'EN06':'信息匹配候选题型|小标题匹配候选题型|篇章英译汉|上下文连贯翻译|图表作文|趋势比较|英语二限时套卷',
'CT03':'单位脉冲响应|单位阶跃响应|一阶系统|二阶标准系统|阻尼比|自然频率|欠阻尼临界过阻尼|上升时间|峰值时间|超调量|调节时间|高阶主导极点|稳定性|Routh表|零首项|全零行|稳态误差|系统型别|静态误差系数',
'PO06':'国内年度时政待更新|国际年度时政待更新|世界多极化|经济全球化|全球治理|和平发展|国际关系与国际秩序|人类命运共同体|年度重要文件索引任务|时政材料分析方法'}
exact={f'K-{ch}-{i:03}':v for ch,s in labels.items() for i,v in enumerate(s.split('|'),1)}
with (R2/'01-candidate-ledger.csv').open(encoding='utf-8-sig') as f:ledger=list(csv.DictReader(f))
assert set(exact)<=set(x['source_key'] for x in ledger)
# Source records: exact URL / located material, distinct from official scope.
sources=[
('MOE27','范围分类','https://www.moe.gov.cn/srcsite/A15/moe_778/s3261/202609/t20260923_1451734.html','第三十四条','正文核对；非考纲全文'),
('ZUA856','院校考纲','https://zdhxy.zua.edu.cn/info/1588/3914.htm','2026-10-10；第二部分（一）—（六）','网页正文已读；未取得固定原件字节'),
('NEPU819','院校考纲','https://dqxxgcxy.nepu.edu.cn/info/1045/5761.htm','2026-09-16；三、五及要求1—12','网页正文已读；未取得固定原件字节'),
('WHUT27','院校考纲','https://ai.whut.edu.cn/yjspy/zsdt/202607/t20260731_1413584.shtml','2026-07-31；第二部分一—九','网页正文已读；本页未给科目代码，待招生目录核'),
('DS','教学参考','https://opendsa.cs.vt.edu/ODSA/Books/fisd/cs3/fall-2020/CS3_-_Year_long_course/html/StackArray.html','9.8 Stacks','搜索结果定位；全文直开失败；正文为原创'),
('CO','教学参考','https://www.cs.cornell.edu/courses/cs3410/2026sp/notes/caches.html','Direct mapped cache / address fields','检索片段核对；不是中国考纲'),
('OS','教学参考','https://pages.cs.wisc.edu/~remzi/OSTEP/','第22章 Swapping: Policies','作者教材目录核对；正文为原创参考计算'),
('TCP','技术标准','https://www.rfc-editor.org/rfc/rfc9293.html','3.3.1 Sequence Numbers；累计ACK','标准文本核对；场景不实现完整协议'),
('MATH','教学参考','https://openstax.org/books/calculus-volume-1/pages/3-1-defining-the-derivative','3.1 Defining the Derivative','检索片段核对；推导原创'),
('LA','教学参考','https://ocw.mit.edu/courses/18-06sc-linear-algebra-fall-2011/pages/ax-b-and-the-four-subspaces/elimination-with-matrices/','Elimination with Matrices','检索片段核对；例题原创'),
('EN','语言参考','https://dictionary.cambridge.org/grammar/british-grammar/conjunctions-contrasting','Although/though；contrasting conjunctions','检索片段核对；阅读文章原创'),
('PO','官方文件','https://www.miit.gov.cn/xwfb/szyw/art/2026/art_a0f73af7d13b44b080ae9b71903939af.html','2026政府工作报告第三部分发展主要预期目标','原文正文核对；目标不是实际结果'),
('WCAG','标准','https://www.w3.org/TR/WCAG22/','1.4.3、1.4.10、1.4.11等','正式建议规范；并非软件合规结论')]
tab('scope/source-register.csv',['source_id','role','url','locator','status'],sources)
# Chapter-level mapping of actual official text: no claim of atomic completeness or code for WHUT.
scopes=[('CT01','控制基础','一','五-首项/要求1前的概念','一'),('CT02','建模与化简','二','五-建模/要求1–2','二'),('CT03','时域分析','三','五-二阶/要求3–5','三'),('CT04','根轨迹','四','五-根轨迹/要求6','四'),('CT05','频域','五','五-频域/要求7','五'),('CT06','校正','六','五-校正/要求8','六'),('CT07','非线性','未明列','五-非线性/要求9','八'),('CT08','离散控制','未明列','五-离散/要求10','七'),('CT09','现代控制','未明列','五-状态空间/要求11–12','九')]
tab('scope/three-school-chapter-comparison.csv',['chapter','concept_group','ZUA856_locator','NEPU819_locator','WHUT27_locator','status'],[(*x,'RESEARCH_MAPPING_NOT_SIGNED') for x in scopes])
# Local original small teaching units, each explicit boundaries and sample question. These are not entire chapters.
units=[
('DS','408·数据结构','栈与循环队列：状态、空满、括号匹配','DS03',[1,4,9],'DS',
'''### 目标与先修
能按状态表执行栈操作；能用环形下标判断队列空满；能用栈匹配括号。先修：数组、下标、取模。三项彼此独立，不能把栈的top规则套给队列。
### 正式表述
栈只在一端插入/删除，后进先出。容量C的数组栈采用top为元素数的约定：有效下标为0…top−1。入栈前检查top<C，出栈前检查top>0。每次操作O(1)，空间O(C)。另一种常见约定top为栈顶下标、初值−1，公式不同但语义一致。
循环队列用front指向队首、rear指向下一写入位置，保留一个空槽；数组长m≥2，空 iff front=rear，满 iff (rear+1) mod m=front，有效长度=(rear−front+m) mod m，容量m−1。若采用额外size计数，可存满m个，不能混用判满式。
### 例题与推导
m=4，依次入10、20、30、40，前三次成功，第四次拒绝；出队10后再入40，rear由3变0，此时逻辑顺序20、30、40。下标回绕不代表队列为空。
括号匹配：从左至右，左括号压栈；右括号必须与当前栈顶配对，成功才弹出；结尾空栈才成功。`([{}])`接受，`([)]`在第三字符拒绝。时间O(n)，额外空间O(n)最坏。
### 反例与自检
m=5、front=4、rear=1：长度2，而非−3。字符串`(()`在扫描结束仍有左括号；只比较括号数量不够。自检：front=2、rear=1、m=4是否满？答案：满；下一写入索引2等于front。公开例题，不进入独立题库。
### 视觉及实验
动态画面左侧保留逻辑队列、右侧展示物理环形下标；每步先预测、再展示指针和有效槽。轨迹以状态表为真值，满操作不得修改状态。区分环形存储位置与逻辑顺序。'''),
('CO','408·组成原理','Cache直接映射：地址分解、冲突及AMAT','CO03',[13,14,18,19,20,21],'CO',
'''### 目标与先修
给定地址和配置，算出块号/组号/tag/偏移；逐次判断命中；区分写策略和分配策略；核对平均访问时间。先修二进制、字节地址。
### 原理
对字节寻址、块长B、S个直接映射组，块号q=⌊A/B⌋，组号q mod S，tag=⌊q/S⌋，偏移A mod B。B和S为2的幂时可用位字段；若有效位为0即未命中，不管tag是否恰好相等。直接映射每组只有一行。局部性说明程序有重用或相邻访问倾向，不保证必然命中。
### 逐步例题
8位字节地址、B=4、S=4，tag4位/index2位/offset2位。冷启动只读序列0,1,16,0,4,4的命中结果M,H,M,M,M,H。16与0同组但tag不同；16替换0后再次访问0未命中。2/6命中。若命中访问2ns、未命中额外惩罚30ns，则AMAT=2+(4/6)×30=22ns。若题目给的是未命中总时间则须按总时间加权，不能重复计入2ns。
### 写策略
写直达更新下层；写回在脏块被替换时等规定时机回写，需脏位。写分配指写未命中先装块再写；非写分配则不装入本级。写回/写直达与写分配/非写分配是不同维度，不能由一种推导出另一种。当前计算轨迹仅支持只读；写策略教学为静态，不标实验完成。
### 反例与自检
地址0和16命中同一组不等于同一块。自检：A=31时q=7,index=3,tag=1,offset=3。若输入256超出8位地址范围，拒绝而非截断成0。'''),
('OS','408·操作系统','页面置换：FIFO、LRU与Belady异常','OS04',[14,15,16,17,18,20],'OS',
'''### 目标与先修
区分缺页与置换；计算FIFO、LRU及OPT；用反例解释FIFO不保证随页框数增加而减少缺页。假设请求页已确定、初始页框为空、忽略脏页和I/O延迟；不是实际操作系统内核。
### 原理
请求分页下访问不在内存的合法页触发缺页处理；空闲页框可直接装入，满时才选择牺牲页。FIFO按装入先后淘汰，命中不改装入顺序；LRU淘汰最近最久未访问的页，命中更新最近性；OPT在已知未来访问的条件下选择最晚再用或不再用的页，仅用于理论对照。
### 原创例题
引用串1,2,3,4,1,2,5,1,2,3,4,5；FIFO使用3个页框有9次缺页，4个页框有10次缺页，即Belady异常。逐步状态见CSV；队列顺序从最早装入到最新。LRU不是总比FIFO好，但具有栈包含性质；此处不把单序列推广为所有情况。
### 自检与反例
两页框序列1,2,1,3：FIFO淘汰1，LRU淘汰2。缺页计数不等于磁盘写次数；未说明脏位时不估算写回开销。OPT的相同最远未来距离可用预设tie-break；不能说现实内核知道未来。
### 视觉及实验
横轴每次访问，纵轴页框和管理顺序；命中/缺页使用文字+图形，逐步展示淘汰原因。保留3/4页框独立轨迹，允许对照，不能将排序后的集合冒充物理页框位置。'''),
('NET','408·计算机网络','TCP累计ACK、乱序与序号边界','NET05',[3,4,8,10,11],'TCP',
'''### 目标与先修
解释按字节编号、累计ACK及乱序缺口；区分接收窗口与拥塞窗口。假设连接已建立、普通数据段、接收端缓存乱序数据、即时产生示例ACK、无SYN/FIN、无回绕，省略定时器和拥塞算法。
### 原理
序号标识段首数据字节；累计确认值表示连续接收前缀的下一期待序号，而非最新到达段的末尾。若从100开始，收[104,108)时缺[100,104)，ACK仍100；补齐[100,104)后ACK108；收[108,110)后ACK110。若重复收[104,108)，累计ACK不倒退。SYN及FIN另占序号空间，正式协议使用32位模运算及窗口约束，不能直接用无限整数比较替代。
### 流量控制与拥塞控制
接收窗口反映接收端允许的数据范围；拥塞窗口是发送端网络拥塞控制约束。简化发送上界受两者共同制约，实际可发送新数据还须考虑在途数据、协议算法和其他约束。ACK不代表应用程序一定已处理数据。
### 例题与反例
下一期待号100，收[102,106)再收[100,103)，由于重叠仍可连续覆盖[100,106)，ACK为100、106；再次收到[100,103)不倒退。自检：下一期待号100，只有[120,124)时ACK是多少？100。不能把教学ACK立即回包设定当成所有真实TCP实现。
### 视觉及实验
用统一字节区间轴标连续前缀、乱序缓存、缺口与ACK；动画按实际到达顺序而非序号大小排序。窗口、SYN/FIN、回绕不在当前仿真域，越界明确拒绝。'''),
('MA','数学一·高数（共享事实候选）','导数定义、连续性与切线法线','MA02',[1,2,3,10],'MATH',
'''### 目标与先修
掌握双侧差商、可导与连续关系、切线及法线；区分微分与有限增量。先修极限、函数定义域。这里只研究实变量内点有限导数；端点单侧导数另审。
### 推导
导数 f′(a)=lim(h→0)[f(a+h)−f(a)]/h（h≠0）。若导数存在且有限，则 f(a+h)−f(a)=h[f′(a)+o(1)]→0，所以可导必连续；逆命题不成立。f(x)=x² 在a的差商为2a+h，左右极限均2a；在a=1切线 y=1+2(x−1)，法线 y=1−(x−1)/2。若f′(a)=0，切线水平，法线为x=a，不可除零。微分dy=f′(a)dx，有限增量Δy=dy+o(dx)，并非总相等。
### 反例
f(x)=|x|在0连续；h>0差商1，h<0差商−1，导数不存在。f(x)=√[3]{x}在0差商趋于正无穷，不存在有限导数；不要将竖直切线等同可导。若定义域只给[0,∞)，在0仅能谈相应单侧条件。
### 例题与自检
f=x²、a=2、h=−0.01：差商3.99，误差0.01。自检f=x³、a=1：导数3，切线y=3x−2，法线y=1−(x−1)/3。证明用因式分解 (1+h)³−1=3h+3h²+h³；不能凭图证明极限。
### 视觉及实验
同时展示左右差商，h不能为0；连续曲线和实际样本点分层；绝对值反例左右结果分列，不能平均为0。'''),
('LA','数学二·线代（共享事实候选）','线性方程组：秩、消元与参数边界','LA04',[1,2,3,4,5,6,7,8],'LA',
'''### 目标与先修
使用初等行变换求解，判断唯一/无穷/无解，写通解并验回代；先修矩阵、秩。数一与数二考试适用范围分别待核。
### 正式表述
A为m×n实矩阵，Ax=b有解当且仅当r(A)=r([A|b])；有解时r(A)=n则唯一，否则无穷多解。齐次方程总有零解，其解空间维数n−r(A)。非齐次有解集合是特解加零空间，未必是线性子空间。初等行操作交换、非零倍乘、行加倍数均保解；列变换一般会改变未知量解释。
### 例题与推导
x+y=2，2x+2y=c。第二行减去第一行的2倍得0=c−4。c≠4无解；c=4时令y=t，则(x,y)=(2−t,t)=(2,0)+t(−1,1)。不能在未知c−4是否为0时除以该表达式。
### 对照例
x+y=2、x−y=0得x=y=1，两个秩均2。参数矩阵[[1,1],[1,a]]，b=[2,2]：a≠1时y=0、x=2；a=1无穷多解。对a=1单独处理，不能将一般解强行延拓当完整解集。
### 自检与反例
若r(A)=1、r([A|b])=2则无解，即使n=3也不说“有两个自由变量”；只有有解时自由变量数n−r(A)。检验通解必须替回原系统。实验采用有理数精确消元，不以浮点阈值代替符号参数分支。'''),
('EN1','英语一·阅读（共享语言事实候选）','让步、主张、证据与选项范围','EN03',[1,3,4,8,10,13,15,16],'EN',
'''### 目标
识别让步从句与主句主张；定位证据句；区分事实、推论和过度概括。语言规则参考Cambridge，文章、选项、解释为原创。
### 原创阅读材料（句号编号固定）
S1 Although online tutorials are easy to access, they do not guarantee that students can solve unfamiliar problems. S2 In a small classroom exercise, learners who explained their reasoning before viewing a worked example made fewer errors on a later task than learners who only watched. S3 The exercise did not measure long-term retention, so its results cannot establish a lasting advantage.
### 逐句教学
S1 although引入让步，主要主张是“容易获取不保证解决陌生问题”；不能译成“教程难以获取”。S2限定小规模课堂练习及后续任务的错误差异；不是随机试验的保证。S3限定证据范围：没有测长期记忆，不能断定持久优势。英语允许though用于句末副词语义，但although一般不这样用；不要强制所有让步句同一种译法。
### 例题
问作者主要观点：A 获取便利不等于能迁移，需关注证据边界；B 教程对所有学生无效；C 解释推理保证长期记忆；D 实验已经证明永久优势。A较合适。S1与S3共同支持，B/C/D扩大范围或添加不存在的结论。原文并未证明因果。
### 自检与反例
“Although the task was short, it was demanding.” 可译为“任务虽短，却很有挑战性”。主句不是“任务短”。若把S2的fewer errors改为no errors，就引入了原文未给出的绝对断言。所有公开选项仅辅助教学，不用于正式独立测验。'''),
('EN2','英语二·图表写作','图表读数、变化量和证据约束','EN06',[5,6],'SELF',
'''### 目标
从原始图表准确提取数值，区分百分点与相对百分比，写客观描述、谨慎解释。数据为原创合成教学材料，不是真实调查，不声称是某年考研真题。
### 材料
某虚构学习活动每年调查100名不同受访者；2024年选择在线资料者40人、纸质资料60人，2025年分别55、45，2026年分别65、35。每人只能选一种。在线占比40%、55%、65%。从2024到2026上升25个百分点，相对增幅62.5%。不能称25%相对增幅；也不能推断同一批人改变了选择。
### 原创范文片段
The share of respondents choosing online materials rose from 40% in 2024 to 65% in 2026, an increase of 25 percentage points. Over the same period, the share choosing printed materials fell from 60% to 35%. The chart shows a shift in reported preferences, but it does not establish why the shift occurred.
### 结构与语言
首句对象、时间、单位；主体比较关键变化与对照类别；最后区分图中观察与解释假设。若讨论可访问性，写 may be related to…，明确是可能原因，不将其当图表事实。评分以数据准确、任务完成、语言连贯等候选维度描述，不制定正式阅卷分数。
### 自检
2025→2026增加10个百分点，相对增幅10/55≈18.18%；纸质从60%到35%下降25个百分点。反例：用两类总数比较推出整个社会趋势；样本不足以支持。'''),
('CTRL','控制工程·时域','二阶系统：阻尼、峰值及稳定性','CT03',[2,4,5,6,7,9,10,11,13],'NEPU819',
'''### 目标与条件
标准二阶闭环连续LTI传递函数G(s)=ωₙ²/(s²+2ζωₙs+ωₙ²)，零初值、单位阶跃、ωₙ>0。区分0<ζ<1、ζ=1、ζ>1；从极点与响应求性能指标；当前实验不含时延、零点、饱和及非线性。
### 推导
特征根为−ζωₙ±ωₙ√(ζ²−1)。当0<ζ<1，记ω_d=ωₙ√(1−ζ²)，响应 y(t)=1−e^(−ζωₙt)[cos(ω_dt)+(ζωₙ/ω_d)sin(ω_dt)]。求导得 y′(t)=ωₙ² e^(−ζωₙt)sin(ω_dt)/ω_d，首峰 t_p=π/ω_d，超调比例exp(−πζ/√(1−ζ²))。ζ=1时y=1−e^(−ωₙt)(1+ωₙt)，ζ>1为两负实根的指数叠加，单调趋近1。ζ=0持续振荡，不适用稳定终值；ζ<0不在当前实验输入域。
### 例题
ζ=0.5、ω_n=2 rad/s，极点−1±j√3，首峰约1.8138s，超调约16.3034%。2%调节时间定义为从该时刻起始终在[0.98,1.02]内，4/(ζωₙ)只是常见近似，不是精确最后越界点。欠阻尼包络给保守充分时间 ln(1/(0.02√(1−ζ²)))/(ζωₙ)。
### 反例与自检
ζ=1没有有限超调峰；ζ=0响应不会收敛。ωₙ增大并不改变相同ζ的理论超调比例，但缩短时间尺度。比较固定ζ=0.5、ωₙ=2与4，峰值时间减半。不能只凭有限时间曲线宣称系统稳定。
### 范围定位
东北石油819要求3；郑州航院856第二部分（三）第2项；武汉理工第二部分三·3(2)。这只是对应义务的局部教学覆盖，非整条独审。'''),
('POL','政治·年度材料分析','政策目标、文件事实与论证边界','PO06',[10],'PO',
'''### 目标与先修
辨别正式政策文件的时间、目标语义和执行事实，区分材料引用与分析判断。来源：2026政府工作报告第三部分。这里仅做真实材料阅读方法，未确认属于哪年考纲必考项。
### 材料与结构
报告提出2026年经济增长预期区间4.5%至5%，居民消费价格涨幅目标约2%。这两个值是同一文件的不同指标、不同量纲语义（增长率/涨幅）；属于事前目标，不能自动当作已实现结果。原文另涉及宏观政策、就业和发展等；本教学仅摘取必要事实并重新表达，不复制全文。
### 分析框架
先定位发布年度和文件部分，再区分“预期”“拟安排”等措辞与实际统计结果；然后判断材料能支持什么主张，说明尚不能证明什么。若使用年度结果，必须另核正式统计、统计时期、修订状态。不能由目标倒推出任意现实效果。
### 例题
命题A：文件提出经济增长预期区间4.5%至5%。支持。命题B：2026全年实际增速已被该报告证明为5%。不支持；把目标偷换为结果。命题C：预期区间可用于分析政策导向，但实现程度需独立数据。支持其方法论判断。
### 自检与反例
回答“这一报告可以证明某项政策已经成功吗？”不能仅凭提出目标便证明。开放论述需明确理论与材料依据；本样板不自动判断个人政治立场，不设正式得分。''')]
unit_index=[]; covered={}
for uid,subject,title,ch,nums,src,body in units:
 keys=[f'K-{ch}-{i:03}' for i in nums]; assert all(k in exact for k in keys)
 for k in keys: covered.setdefault(k,[]).append(uid)
 d=f'units/{uid}';write(d+'/lesson.md',f'# {subject}｜{title}\n\n研究草稿 R3；原创教学内容，范围、事实、权利、独审、发布未通过；非正式课程/独立题。\n\n来源定位：{src}；SELF表示原创合成材料。原始目录对应：'+ '；'.join(f'{k} {exact[k]}' for k in keys)+'。关联不代表完整生产。\n\n'+body+'\n')
 js(d+'/manifest.json',{'unit':uid,'subject':subject,'title':title,'source_keys':keys,'source_ids':[src],'scope':'PENDING_REVIEW','lesson':'ORIGINAL_DRAFT','review':'NOT_RUN','publication':'NOT_PUBLISHED','independent_item_eligible':False,'complete_chapter':False,'media':f'../../media/{uid}.png','trace':f'trace.csv','notes':'原始目录仅关联；每项独立资格均未通过。'})
 unit_index.append([uid,subject,title,ch,len(keys),';'.join(keys),'ORIGINAL_DRAFT','NOT_RUN','NOT_PUBLISHED'])
tab('units/index.csv',['id','subject','title','chapter','linked_candidates','keys','lesson','independent_review','publication'],unit_index)
tab('scope/selected-chapter-original-labels.csv',['key','original_label','linked_unit','scope_status','lesson_status'],[[k,v,';'.join(covered.get(k,[])),'UNCONFIRMED','DRAFT_LINK_ONLY' if k in covered else 'NOT_STARTED'] for k,v in exact.items()])
# Update copy of original R2 ledger without claiming original labels for unknown 57 chapters.
head=list(ledger[0])+['original_label_from_remote','research_unit_link','r3_qualification']
tab('scope/full-candidate-ledger-r3.csv',head,[[x[c] for c in ledger[0]]+[exact.get(x['source_key'],''),';'.join(covered.get(x['source_key'],[])),'DRAFT_LINK_ONLY' if x['source_key'] in covered else 'NOT_STARTED'] for x in ledger])
# Actual reference calculations with fixed test oracles and no software claims.
checks=[]
def check(id,unit,actual,expected,why):
 ok=actual==expected;checks.append(dict(id=id,unit=unit,actual=actual,expected=expected,result='PASS' if ok else 'FAIL',method=why));assert ok,(id,actual,expected)
def near(id,unit,a,b,tol,why):check(id,unit,abs(a-b)<=tol,True,why+f'; actual={a:.12g}; expected={b:.12g}; tol={tol}')
# DS queue state trace (one slot empty)
m=4; f=r=0; arr=[None]*m; rows=[]; logical=[]
for step,(op,value) in enumerate([('ENQ',10),('ENQ',20),('ENQ',30),('ENQ',40),('DEQ',None),('ENQ',40),('DEQ',None),('DEQ',None),('DEQ',None),('DEQ',None)],1):
 before=(f,r,list(arr));result='OK'
 if op=='ENQ':
  if (r+1)%m==f:result='FULL'
  else:arr[r]=value;r=(r+1)%m;logical.append(value)
 else:
  if f==r:result='EMPTY'
  else:result=f'OUT:{arr[f]}';arr[f]=None;f=(f+1)%m;logical.pop(0)
 seq=[arr[(f+i)%m] for i in range((r-f+m)%m)];assert seq==logical
 if result in ['FULL','EMPTY']:assert before==(f,r,arr)
 rows.append([step,op,value,result,f,r,len(seq),json.dumps(arr),json.dumps(seq)])
tab('units/DS/trace.csv',['step','operation','value','result','front','rear','length','physical','logical'],rows)
check('DS01','DS',[x[3] for x in rows],['OK','OK','OK','FULL','OUT:10','OK','OUT:20','OUT:30','OUT:40','EMPTY'],'manual expected event sequence + logical list oracle')
check('DS02','DS',rows[5][-1],'[20, 30, 40]','manual wrap case')
def brackets(s):
 a=[];mp={')':'(',']':'[','}':'{'}
 for i,c in enumerate(s):
  if c in '([{':a.append(c)
  elif not a or a.pop()!=mp[c]:return False
 return not a
for i,(s,v) in enumerate([('([{}])',True),('([)]',False),('(()',False),(')',False),('',True)],3):check(f'DS{i:02}','DS',brackets(s),v,'explicit hand cases')
# Cache
cache=[None]*4;cr=[]
for i,a in enumerate([0,1,16,0,4,4],1):
 q,o=divmod(a,4);t,s=divmod(q,4);hit=cache[s]==t;prev=cache[s];cache[s]=t;cr.append([i,a,q,s,t,o,'HIT' if hit else 'MISS',prev,json.dumps(cache)])
tab('units/CO/trace.csv',['step','byte_address','block','index','tag','offset','status','old_tag','tags_after'],cr)
check('CO01','CO',[x[6] for x in cr],['MISS','HIT','MISS','MISS','MISS','HIT'],'manual cache trace');check('CO02','CO',str(F(2)+F(4,6)*30),'22','exact AMAT');check('CO03','CO',list(divmod(31//4,4))+[31%4],[1,3,3],'manual tag,index,offset')
# OS queue orders not physical frame positions
def paging(seq,n,policy):
 a=[];out=[]
 for i,p in enumerate(seq):
  hit=p in a; victim=None
  if hit:
   if policy=='LRU':a.remove(p);a.append(p)
  else:
   if len(a)==n:
    if policy=='OPT':
     def nex(x):return seq.index(x,i+1) if x in seq[i+1:] else float('inf')
     victim=max(a,key=nex);a.remove(victim)
    else:victim=a.pop(0)
   a.append(p)
  out.append([i+1,p,'HIT' if hit else 'FAULT',victim,json.dumps(a)])
 return out
seq=[1,2,3,4,1,2,5,1,2,3,4,5];pr=[]
for pol,n in itertools.product(['FIFO','LRU','OPT'],[3,4]):
 rr=paging(seq,n,pol);pr.extend([[pol,n,*x] for x in rr]);
 if pol=='FIFO':check(f'OS{n}','OS',sum(x[2]=='FAULT' for x in rr),9 if n==3 else 10,'Belady canonical trace manually expected')
check('OS01','OS',paging([1,2,1,3],2,'FIFO')[-1][3],1,'FIFO hit does not refresh');check('OS02','OS',paging([1,2,1,3],2,'LRU')[-1][3],2,'LRU hit refreshes');check('OS05','OS',sum(x[2]=='FAULT' for x in paging(seq,3,'OPT')),7,'hand lookahead')
tab('units/OS/trace.csv',['policy','frames','step','page','result','victim','management_order'],pr)
# TCP simplified no wrap; keep byte set and next expected
nr=[]
for name,segments,expect in [('gap',[(104,108),(100,104),(108,110),(104,108)],[100,108,110,110]),('overlap',[(102,106),(100,103),(100,103)],[100,106,106])]:
 a=100;seen=set();out=[]
 for i,(l,h) in enumerate(segments,1):
  seen.update(range(l,h));old=a
  while a in seen:a+=1
  out.append(a);nr.append([name,i,l,h,old,a,json.dumps(sorted(x for x in seen if x>=a))])
 check('NET-'+name,'NET',out,expect,'manual interval union, no SYN/FIN/wrap')
tab('units/NET/trace.csv',['scenario','step','seq_start','seq_end_exclusive','ack_before','ack_after','buffered_bytes'],nr)
# Math exact rationals
mr=[]
for fun in ['square','abs']:
 for h in sorted(set([F(-1),F(-1,10),F(-1,100),F(1,100),F(1,10),F(1)]+[F(str(v)) for v in [.8,.4,.2,.1,.05,-.05,-.1,-.2,-.4,-.8]])):
  a=F(1) if fun=='square' else F(0);f=lambda x:x*x if fun=='square' else abs(x);v=(f(a+h)-f(a))/h;mr.append([fun,str(a),str(h),str(v),float(v)])
  check(f'MA-{fun}-{h}','MA',str(v),str(2*a+h if fun=='square' else (1 if h>0 else -1)),'exact Fraction difference quotient against identity')
tab('units/MA/trace.csv',['function','a','h','quotient_exact','quotient_decimal'],mr)
# Matrix cases exact sympy rref, compare to hand expected
lr=[]
for name,A,b,expected in [('unique',[[1,1],[1,-1]],[2,0],(2,2)),('infinite',[[1,1],[2,2]],[2,4],(1,1)),('none',[[1,1],[2,2]],[2,5],(1,2)),('parameter_1',[[1,1],[1,1]],[2,2],(1,1)),('parameter_2',[[1,1],[1,2]],[2,2],(2,2))]:
 M=sp.Matrix(A);B=M.row_join(sp.Matrix(b));ra,rb=M.rank(),B.rank();check('LA-'+name,'LA',[ra,rb],list(expected),'exact sympy rank vs manual row operations');lr.append([name,json.dumps(A),json.dumps(b),ra,rb,str(B.rref()[0]),'NONE' if ra!=rb else 'UNIQUE' if ra==len(A[0]) else 'INFINITE'])
tab('units/LA/trace.csv',['case','A','b','rank_A','rank_aug','rref_aug','classification'],lr)
# English source/claims; only deterministic evidence anchors, not automated language quality.
sentences=['Although online tutorials are easy to access, they do not guarantee that students can solve unfamiliar problems.','In a small classroom exercise, learners who explained their reasoning before viewing a worked example made fewer errors on a later task than learners who only watched.','The exercise did not measure long-term retention, so its results cannot establish a lasting advantage.']
anchors=['do not guarantee','made fewer errors','did not measure long-term retention'];enr=[]
for i,(s,a) in enumerate(zip(sentences,anchors),1):start=s.index(a);end=start+len(a);check(f'EN1-{i}','EN1',s[start:end],a,'exact Unicode codepoint evidence span only');enr.append([f'S{i}',s,start,end,a])
tab('units/EN1/trace.csv',['sentence_id','sentence','start_0','end_exclusive','anchor'],enr)
ert=[[2024,40,60],[2025,55,45],[2026,65,35]];tab('units/EN2/trace.csv',['year','online_pct','printed_pct'],ert)
check('EN2-01','EN2',65-40,25,'percentage points');check('EN2-02','EN2',str(F(65-40,40)), '5/8','relative increase fraction');check('EN2-03','EN2',[sum(x[1:]) for x in ert],[100]*3,'synthetic totals')
# Control analytic vs numerical ODE across regimes incl near critical.
def resp(t,z,w):
 if z==1:return 1-np.exp(-w*t)*(1+w*t)
 if z<1:
  wd=w*np.sqrt(1-z*z);return 1-np.exp(-z*w*t)*(np.cos(wd*t)+z*w/wd*np.sin(wd*t))
 d=np.sqrt(z*z-1);a=-w/(z+d);b=-w*(z+d);return 1+(b*np.exp(a*t)-a*np.exp(b*t))/(a-b)
ct=[];ct_summary=[];ts=np.linspace(0,12,241)
for z in [.2,.5,.9999,1,1.0001,2]:
 w=2.;y=resp(ts,z,w);r=solve_ivp(lambda t,x:[x[1],w*w*(1-x[0])-2*z*w*x[1]],(0,12),[0,0],t_eval=ts,rtol=1e-10,atol=1e-12,method='DOP853').y[0];err=float(np.max(np.abs(y-r)));near(f'CTRL-{z}','CTRL',err,0,1e-7,'analytic branch vs independent ODE integration across 241 grid points');ct.extend([[z,w,float(t),float(v),float(n),abs(float(v-n))] for t,v,n in zip(ts,y,r)]);ct_summary.append([z,err])
check('CTRL-peak','CTRL',round(math.pi/math.sqrt(3),4),1.8138,'hand rounded value');near('CTRL-overshoot','CTRL',100*math.exp(-math.pi/math.sqrt(3)),16.3034,0.0001,'hand rounded value')
tab('units/CTRL/trace.csv',['zeta','wn_rad_s','time_s','analytic','ode','abs_error'],ct)
# Political source facts transcribed minimally with claim type, not external truth prediction.
polrows=[['P1','2026','经济增长','4.5%–5%','预期目标','PO 第三部分','不等于实际结果'],['P2','2026','居民消费价格涨幅','约2%','预期目标','PO 第三部分','不等于实际结果']]
tab('units/POL/trace.csv',['fact_id','year','indicator','value','statement_type','source_anchor','boundary'],polrows)
check('POL-01','POL',[r[4] for r in polrows],['预期目标','预期目标'],'manually transcribed field consistency only; no automated source truth verification')
js('quality/reference-checks.json',{'status':'OFFLINE_RESEARCH_ONLY','tests':checks,'passed':sum(x['result']=='PASS' for x in checks),'total':len(checks),'limitations':'固定合成案例、文本锚点及本地字段检查；非真实软件、全参数测试、语言或政治独审。'})
# Graphical artifacts: reproducible data driven PNG; 6 actual GIFs, 4 static diagrams. Original diagram layouts.
fontp='/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc';boldp='/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
font=lambda s,b=False:ImageFont.truetype(boldp if b else fontp,s,index=2)
W,H=1120,680; ink='#14243a';muted='#506279';blue='#1d5ec4';teal='#087c70';red='#a33232';line='#c7d3df';bg='#f3f6fa';white='#ffffff'
def base(title,sub,footer):
 im=Image.new('RGB',(W,H),bg);d=ImageDraw.Draw(im);d.rounded_rectangle((26,24,W-26,H-24),radius=22,fill=white,outline=line,width=2);d.text((58,48),title,font=font(32,True),fill=ink);d.text((60,97),sub,font=font(19),fill=muted);d.line((60,135,W-60,135),fill=line,width=2);d.text((60,624),footer,font=font(17),fill=muted);return im,d
def txt(d,xy,s,size=22,color=ink,b=False):d.text(xy,str(s),font=font(size,b),fill=color)
def rect(d,box,fill='#e8f1ff',outline=blue):d.rounded_rectangle(box,12,fill=fill,outline=outline,width=2)
def saveframes(uid,frames):
 frames[-1].save(P/f'media/{uid}.png');frames[0].save(P/f'media/{uid}.gif',save_all=True,append_images=frames[1:],duration=1000,loop=0,disposal=2,optimize=True)
# DS frame each event
frames=[]
for step,op,val,res,f,r,n,physical,logical in rows:
 im,d=base('循环队列｜指针与空满','长度4，保留一空槽 · 实际最大容量3','原理：长度=(rear−front+m) mod m；满/空拒绝不改变原状态。')
 txt(d,(65,164),f'步骤 {step:02d}  {op} {val if val is not None else ""}  →  {res}',28,red if res in ['FULL','EMPTY'] else blue,True)
 for i,v in enumerate(json.loads(physical)):
  x=78+i*242;rect(d,(x,260,x+204,372),'#e8f1ff' if v is not None else '#f4f6f8',blue if v is not None else line);txt(d,(x+15,220),f'index {i}',20,muted);txt(d,(x+70,290),'空' if v is None else str(v),35,ink,True)
  if i==f:txt(d,(x+10,382),'front ↑',22,teal,True)
  if i==r:txt(d,(x+10,415),'rear ↑',22,blue,True)
 txt(d,(65,485),f'逻辑顺序：{logical}',27,ink,True);txt(d,(65,535),f'front={f}   rear={r}   length={n}',22,muted);frames.append(im)
saveframes('DS',frames)
# CO
frames=[]
for step,a,q,s,t,o,stat,prev,cache in cr:
 im,d=base('Cache｜直接映射','8位字节地址 · 4B块 · 4组 · 冷启动，只读','命中必须同时满足有效位与tag相等；未命中替换指定组。')
 txt(d,(64,156),f'步骤 {step}  地址 {a}  ({a:08b})  {stat}',27,teal if stat=='HIT' else red,True)
 for i,(name,val) in enumerate([('TAG',f'{t:04b}'),('INDEX',f'{s:02b}'),('OFFSET',f'{o:02b}')]):
  x=68+i*340;rect(d,(x,215,x+314,300));txt(d,(x+16,230),name,18,muted);txt(d,(x+160,234),val,30,ink,True)
 for i,v in enumerate(json.loads(cache)):
  x=68+i*250;rect(d,(x,364,x+220,478),'#e1f2ee' if i==s else '#f5f7fa',teal if i==s else line);txt(d,(x+14,378),f'组 {i}',20);txt(d,(x+14,421),'无效' if v is None else f'tag={v}',25,ink,True)
 txt(d,(66,520),f'访问块 {q} → 组 {s}；原tag={prev}，块内偏移 {o}',23);frames.append(im)
saveframes('CO',frames)
# OS
frames=[];a=paging(seq,3,'FIFO');b=paging(seq,4,'FIFO')
for i,(aa,bb) in enumerate(zip(a,b)):
 im,d=base('FIFO｜Belady异常','相同引用串、不同页框数；队列从最早装入到最新','图中顺序为FIFO管理顺序，不代表物理页框编号。')
 txt(d,(64,160),f'第 {i+1} 次访问：页 {aa[1]}',29,ink,True)
 for j,(rr,n,series) in enumerate([(aa,3,a),(bb,4,b)]):
  y=235+j*164;txt(d,(64,y),f'{n} 页框',25,ink,True);txt(d,(64,y+40),rr[2],19,red if rr[2]=='FAULT' else teal,True)
  for k,v in enumerate(json.loads(rr[-1])):
   x=250+k*115;rect(d,(x,y,x+96,y+76));txt(d,(x+30,y+18),str(v),31,ink,True)
  txt(d,(760,y+4),f'累计缺页 {sum(x[2]=="FAULT" for x in series[:i+1])}',25,ink,True);txt(d,(760,y+44),f'淘汰：{rr[3] if rr[3] is not None else "无"}',20,muted)
 frames.append(im)
saveframes('OS',frames)
# NET
frames=[];seen=set()
for name,i,l,h,old,ack,buff in nr[:4]:
 seen.update(range(l,h));im,d=base('TCP｜累计ACK与缺口','简化接收端：普通数据段、即时ACK、无序号回绕','ACK是下一期待序号；已缓存乱序字节不越过缺口确认。')
 txt(d,(64,160),f'步骤 {i}：收到 [{l}, {h})，ACK {old} → {ack}',29,ink,True)
 for k in range(10):
  v=100+k;x=65+k*99;status='连续' if v<ack else '缓存' if v in seen else '缺口';color=teal if status=='连续' else blue if status=='缓存' else line;rect(d,(x,280,x+88,375),'#e1f2ee' if status=='连续' else '#e8f1ff' if status=='缓存' else '#f4f6f8',color);txt(d,(x+14,238),v,20,muted);txt(d,(x+12,308),status,20,color if color!=line else muted,True)
 txt(d,(65,444),f'连续区间：[100, {ack})',28,teal,True);txt(d,(65,498),f'乱序缓存：{buff}',22,ink);frames.append(im)
saveframes('NET',frames)
# MAT plotting helper
def axes(d,x0,y0,x1,y1,xmin,xmax,ymin,ymax):
 def px(x):return x0+(x-xmin)/(xmax-xmin)*(x1-x0)
 def py(y):return y1-(y-ymin)/(ymax-ymin)*(y1-y0)
 for x in (range(int(xmin),int(xmax)+1) if xmin>=1900 else np.linspace(xmin,xmax,5)):d.line((px(x),y0,px(x),y1),fill='#e6ebf1',width=1);txt(d,(px(x)-10,y1+4),f'{x:g}',15,muted)
 for y in np.linspace(ymin,ymax,5):d.line((x0,py(y),x1,py(y)),fill='#e6ebf1',width=1);txt(d,(x0-48,py(y)-11),f'{y:g}',15,muted)
 d.line((x0,y0,x0,y1,x1,y1),fill=muted,width=2);return px,py
def plot(d,px,py,x,y,color):d.line([(px(float(a)),py(float(b))) for a,b in zip(x,y)],fill=color,width=4)
frames=[]
for h in [.8,.4,.2,.1,.05,-.05,-.1,-.2,-.4,-.8]:
 im,d=base('双侧导数｜差商趋近','f(x)=x²，a=1；切线与割线由同一公式计算','h≠0；有限差商趋近导数不等同有限增量完全相等。');px,py=axes(d,130,180,790,565,0,2,0,4);xs=np.linspace(0,2,180);plot(d,px,py,xs,xs**2,blue);xx=np.linspace(.5,1.5,100);plot(d,px,py,xx,1+2*(xx-1),teal);slope=2+h;xx=np.linspace(max(0,1-1/slope),min(2,1+3/slope),100);plot(d,px,py,xx,1+slope*(xx-1),red);d.ellipse((px(1+h)-6,py((1+h)**2)-6,px(1+h)+6,py((1+h)**2)+6),fill=red);txt(d,(830,197),f'h={h:+.2f}',24,ink,True);txt(d,(830,250),f'差商={2+h:.2f}',24,red,True);txt(d,(830,305),'导数=2',24,teal,True);txt(d,(830,365),'蓝：函数',19,blue);txt(d,(830,400),'绿：切线',19,teal);txt(d,(830,435),'红：割线',19,red);frames.append(im)
saveframes('MA',frames)
# Control display multi curves as each scenario
frames=[]
for z in [.2,.5,.9999,1,1.0001,2]:
 im,d=base('标准二阶系统｜阻尼响应','零初值 · 单位阶跃 · ω_n=2 rad/s','曲线来自解析模型；独立ODE误差见参考检查，非真实平台运行。');px,py=axes(d,120,180,790,560,0,12,0,2);plot(d,px,py,ts,resp(ts,z,2),blue);d.line((px(0),py(1),px(12),py(1)),fill=teal,width=2);txt(d,(820,205),f'ζ={z:g}',25,ink,True);txt(d,(820,265),'欠阻尼' if z<1 else '临界阻尼' if z==1 else '过阻尼',23,blue,True);txt(d,(820,322),f'超调 {100*math.exp(-math.pi*z/math.sqrt(1-z*z)):.2f}%' if z<1 else '超调 0%',22);txt(d,(820,378),'横轴：时间 s',18,muted);txt(d,(820,410),'纵轴：响应 y',18,muted);frames.append(im)
saveframes('CTRL',frames)
# Static text/matrix/plot diagrams
im,d=base('高斯消元｜参数分支','x+y=2，2x+2y=c','秩相等才有解；有解时自由变量数量为 n−rank(A)。')
for x,s in [(65,'1   1  |  2\n2   2  |  c'),(620,'1   1  |  2\n0   0  |  c−4')]:
 rect(d,(x,180,x+410,320));d.multiline_text((x+65,202),s,font=font(34,True),fill=ink,spacing=12)
txt(d,(500,224),'→',44,blue,True);txt(d,(65,350),'R2 ← R2 − 2R1',26,blue,True);rect(d,(65,425,520,550),'#e1f2ee',teal);rect(d,(600,425,1055,550),'#fcecec',red);txt(d,(85,445),'c=4：无穷多解',26,teal,True);txt(d,(85,493),'(x,y)=(2−t,t)',25);txt(d,(620,445),'c≠4：无解',26,red,True);txt(d,(620,493),'0=c−4 矛盾',25);im.save(P/'media/LA.png')
im,d=base('英语一｜让步与主张','原创语料 S1–S3；定位不等于完整语言独审','证据应绑定原始句子及字符范围，不能由AI重写后继续使用旧锚点。')
for i,(s,a) in enumerate(zip(['S1  Although online tutorials are easy to access,','S2  ... made fewer errors on a later task ...','S3  ... did not measure long-term retention ...'],['主句：不保证解决陌生问题','局部证据：错误较少，不是零错误','范围限制：不能断言长期优势'])):
 y=165+i*143;rect(d,(64,y,1056,y+117),'#f4f7fb',line);txt(d,(84,y+16),s,22,blue,True);txt(d,(84,y+64),a,23,ink)
im.save(P/'media/EN1.png')
im,d=base('英语二｜图表事实与变化量','原创合成数据 · 各年样本100人 · 互斥二选一','百分点：65−40=25；相对增长：25/40=62.5%；非真实调查。');px,py=axes(d,135,183,825,555,2024,2026,0,100);plot(d,px,py,[2024,2025,2026],[40,55,65],blue);plot(d,px,py,[2024,2025,2026],[60,45,35],teal)
for i,(yr,a,b) in enumerate(ert):
 for v,col,off in [(a,blue,-35),(b,teal,10)]:d.ellipse((px(yr)-5,py(v)-5,px(yr)+5,py(v)+5),fill=col);txt(d,(px(yr)-14,py(v)+off),f'{v}%',18,col,True)
txt(d,(855,245),'在线资料',22,blue,True);txt(d,(855,300),'纸质资料',22,teal,True);txt(d,(855,355),'纵轴：占比 %',17,muted);im.save(P/'media/EN2.png')
im,d=base('政治｜政策目标与实际结果','2026政府工作报告第三部分 · 已读原始网页','原始文件：工信部官网转载；考试适用性未核。')
for i,(title,v) in enumerate([('经济增长预期','4.5%–5%'),('居民消费价格涨幅目标','约 2%')]):
 x=65+i*500;rect(d,(x,184,x+455,345));txt(d,(x+20,208),title,23);txt(d,(x+20,263),v,39,blue,True)
rect(d,(65,390,1055,530),'#f4f7fb',line);txt(d,(88,412),'证据可支持：报告提出这些预期目标。',26,teal,True);txt(d,(88,474),'不能支持：年度实际结果已经等于目标。',26,red,True);im.save(P/'media/POL.png')
# storyboard is source-derived, actual rendered frames vs not interactive
story=[('DS','离散','10','操作结果、front/rear、物理与逻辑','units/DS/trace.csv'),('CO','离散','6','地址字段、命中、替换','units/CO/trace.csv'),('OS','离散','12','并排3/4页框、累计缺页','units/OS/trace.csv'),('NET','离散','4','到达区间、缓存、ACK','units/NET/trace.csv'),('MA','参数序列','10','左右h、差商、切线','units/MA/trace.csv'),('CTRL','参数序列','6','阻尼分类、解析响应','units/CTRL/trace.csv')]
tab('media/storyboard-index.csv',['unit','kind','frames','visible_state','trace','delivery'],[(*x,'FIXED_PRECOMPUTED_GIF_NOT_LIVE') for x in story])
# Cross-family audit on actual specimens, not software test.
case=[('X01','LEARN01→02','DS','章节17候选仅3链接','只展示局部草稿，不标整章完成'),('X02','LEARN01→02','MA','数学二共享事实未核正式范围','独立范围待核，不复制必考资格'),('X03','LEARN02→04','CO','8位地址条件变更','地址字段及动画版本均需重新验证'),('X04','LEARN02→04','NET','场景无回绕，输入跨2^32','阻未支持运行，不能默认ACK'),('X05','LEARN02→04','OS','管理队列排序当物理页框','视觉必须注明管理顺序'),('X06','LEARN02→04','MA','h=0或绝对值反例','阻除零，展示双侧不一致'),('X07','LEARN02→04','CTRL','近临界阻尼','分支/误差核验；禁用欠阻尼公式除零'),('X08','LEARN02→05','EN1','文章编辑导致旧字符锚点偏移','失效旧锚点，重算并复审'),('X09','LEARN02→05','POL','预期目标误写为完成事实','阻该教学块及下游口播'),('X10','LEARN04→05','CTRL','GIF被标为实时实验','只允许固定演示标签'),('X11','LEARN03→06','DS','公开自检题被用于独立题','独立资格为false'),('X12','LEARN03→05','EN2','AI给合成调查编造现实出处','注明合成；不能外推'),('X13','LEARN04→03','OS','回放后清除帮助曝光','曝光不可因回放清除'),('X14','LEARN05→06','LA','公开视频例题转正式练习','辅助曝光；未批准题库不得开放'),('X15','LEARN01→06','CTRL','院校范围版本变更','旧范围保留历史，当前重新筛选'),('X16','LEARN01→05','POL','政策源撤回','重验源资格，阻受影响新交付'),('X17','LEARN03→05','EN1','独立考试锁生效期间生成结果','交付前重验锁及权限'),('X18','LEARN02→05','MA','公式符号或定义域改变','重新验证讲义、静态图、字幕和微课'),('X19','LEARN01→04','CO','普通阅读时实验资源未知','只读讲义可继续，不能显示假运行'),('X20','LEARN06→03','LA','开放答案待评','不写0分，不猜错因')]
tab('quality/cross-family-specimen-audit.csv',['case','boundary','unit','scenario','expected','status'],[(*x,'DESK_REVIEW_ONLY_SOFTWARE_NOT_RUN') for x in case])
# Actual image mechanical checks and color contrast numeric test (not device render).
def lum(s):
 v=[int(s[i:i+2],16)/255 for i in (1,3,5)];v=[x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in v];return .2126*v[0]+.7152*v[1]+.0722*v[2]
visual=[]
for p in sorted((P/'media').glob('*')):
 if p.suffix not in ['.png','.gif']:continue
 with Image.open(p) as im:
  n=getattr(im,'n_frames',1);assert im.size==(W,H)
  for i in range(n):im.seek(i);im.load()
  visual.append({'file':p.name,'width':W,'height':H,'frames':n,'decode':'PASS'})
contrast=[]
for c,b in [(ink,white),(muted,white),(blue,white),(teal,white),(red,white),(teal,'#e1f2ee'),(red,'#fcecec')]:
 a,z=sorted([lum(c),lum(b)]);ratio=(z+.05)/(a+.05);contrast.append({'foreground':c,'background':b,'ratio':round(ratio,2),'4.5_candidate':ratio>=4.5})
js('quality/media-checks.json',{'decoded':visual,'contrast_samples':contrast,'not_run':['actual desktop/mobile rendering','screen-reader','keyboard','320 CSS px reflow','video accessibility and reduced motion','learner usability','full color pair check','independent visual inspection all frames']})
js('quality/r2-integrity.json',{'files_checked':15,'passed':all(hashlib.sha256((R2/line.split('  ',1)[1]).read_bytes()).hexdigest()==line.split('  ',1)[0] for line in (R2/'SHA256SUMS.txt').read_text().splitlines() if line.strip()),'baseline':'08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6'})
summary={'original_labels_verified_selected':len(exact),'selected_chapters':len(labels),'linked_unique_concepts':len(covered),'units':len(units),'ledger_rows':len(ledger),'scope_comparison_chapters':len(scopes),'official_school_pages':3,'offline_reference_checks':len(checks),'reference_pass':sum(x['result']=='PASS' for x in checks),'png':len(list((P/'media').glob('*.png'))),'gif':len(list((P/'media').glob('*.gif'))),'gif_frames':sum(x['frames'] for x in visual if x['file'].endswith('.gif')),'cross_family_desk_cases':len(case),'official_full_coverage':None,'software_acceptance':'NOT_RUN','independent_review':'NOT_RUN','github_writes':0};js('quality/summary.json',summary);print(summary)
