# -*- coding: utf-8 -*-
from pathlib import Path
import csv,json
ROOT=Path(__file__).resolve().parent.parent
KIDS=["K-OS05-001","K-OS05-002","K-OS05-003","K-OS05-004"]
def jw(rel,obj):
 p=ROOT/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def cw(rel,head,rows):
 p=ROOT/rel; p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("w",encoding="utf-8",newline="") as f:
  w=csv.writer(f,quoting=csv.QUOTE_ALL); w.writerow(head); w.writerows(rows)
def F(l,k,t,tex,var,cond,der,ex):
 return {"label":l,"knowledge_id":k,"title":t,"tex":tex,"variables":[{"symbol":a,"meaning":b,"unit":c} for a,b,c in var],"conditions":cond,"derivation":der,"example_refs":ex,"status":"DRAFT","origin_type":"ORIGINAL_DERIVATION","source_refs":[]}
FS=[
F("F-OS05-001","K-OS05-001","定长记录地址",r"addr=base+i\times L",[("base","首地址","字节"),("i","记录号","整数"),("L","记录长","字节")],"从0开始，定长。","首地址加偏移。",["E-OS05-001-01"]),
F("F-OS05-001b","K-OS05-001","记录号反算",r"i=(addr-base)/L",[("addr","地址","字节")],"整除。","反解。",["E-OS05-001-02"]),
F("F-OS05-001c","K-OS05-001","索引组定位",r"g=\lfloor k/N\rfloor",[("k","记录序号","整数"),("N","每组记录数","整数")],"分组连续。","组号。",["E-OS05-001-03"]),
F("F-OS05-001d","K-OS05-001","索引顺序平均查找",r"T\approx\log_2 m+N/2",[("m","索引项数","项"),("N","组内记录数","条")],"均匀分布。","索引二分+组内顺序。",["E-OS05-001-04"]),
F("F-OS05-002","K-OS05-002","顺序读块数",r"B=\lceil N/R\rceil",[("N","记录数","条"),("R","每块记录数","条")],"记录不跨块。","向上取整。",["E-OS05-002-01"]),
F("F-OS05-002b","K-OS05-002","记录块号",r"b=\lfloor i\times L/B\rfloor",[("i","记录号","整数"),("L","记录长","字节"),("B","块大小","字节")],"从0开始。","偏移除块大小。",["E-OS05-002-02"]),
F("F-OS05-002c","K-OS05-002","块内偏移",r"o=(i\times L)\bmod B",[("o","块内偏移","字节")],"同左。","取余。",["E-OS05-002-03"]),
F("F-OS05-002d","K-OS05-002","索引访问I/O",r"I=I_{index}+I_{data}",[("I_index","索引I/O","次"),("I_data","数据I/O","次")],"索引在磁盘。","两段相加。",["E-OS05-002-04"]),
F("F-OS05-003","K-OS05-003","路径I/O",r"I\approx d+1",[("d","目录深度","层")],"每级一块，未缓存。","逐级加目标。",["E-OS05-003-01"]),
F("F-OS05-003b","K-OS05-003","线性目录查找",r"T=(n+1)/2",[("n","目录项数","项")],"顺序扫描。","平均一半。",["E-OS05-003-02"]),
F("F-OS05-003c","K-OS05-003","哈希目录查找",r"T\approx 1+\alpha/2",[("alpha","装填因子","比例")],"均匀哈希。","桶+链。",["E-OS05-003-03"]),
F("F-OS05-003d","K-OS05-003","目录块数",r"B=\lceil n/R\rceil",[("R","每块目录项","项")],"定长项。","向上取整。",["E-OS05-003-04"]),
F("F-OS05-004","K-OS05-004","FCB块数",r"B=\lceil n\times S/B_{blk}\rceil",[("n","文件数","个"),("S","FCB大小","字节"),("B_blk","块大小","字节")],"连续存放。","总字节除块。",["E-OS05-004-01"]),
F("F-OS05-004b","K-OS05-004","打开引用计数",r"R=R_{link}+R_{open}",[("R_link","链接计数","次"),("R_open","打开计数","次")],"释放需两者为0。","两计数相加。",["E-OS05-004-02"]),
F("F-OS05-004c","K-OS05-004","open元数据I/O",r"I=d+I_{inode}+I_{fcb}",[("d","目录深度","层")],"未缓存。","目录+inode+FCB。",["E-OS05-004-03"]),
]
EX=[
("E-OS05-001-01","K-OS05-001","计算","定长记录64B，首址1000，第10条（从0）地址？","1640。","EASY"),
("E-OS05-001-02","K-OS05-001","反算","首址500，记录32B，地址788是第几条？","第9条（从0）。","MEDIUM"),
("E-OS05-001-03","K-OS05-001","索引","10000条，每100条一组，第5000条组号？","50。","EASY"),
("E-OS05-001-04","K-OS05-001","平均","10000条，100组，平均查找次数？","约7+50=57。","HARD"),
("E-OS05-001-05","K-OS05-001","概念","逻辑结构与物理结构区别？","用户记录组织 vs 磁盘块组织。","MEDIUM"),
("E-OS05-002-01","K-OS05-002","计算","1000条，每块64条，顺序读几块？","16块。","EASY"),
("E-OS05-002-02","K-OS05-002","计算","记录64B，块4KB，第100条块号？","1（从0）。","EASY"),
("E-OS05-002-03","K-OS05-002","计算","同上，块内偏移？","2304。","MEDIUM"),
("E-OS05-002-04","K-OS05-002","索引","索引不在内存，查一条几次I/O？","约2次。","MEDIUM"),
("E-OS05-002-05","K-OS05-002","比较","顺序/直接/索引适用场景？","全量/单条/按键。","MEDIUM"),
("E-OS05-003-01","K-OS05-003","计算","路径/a/b/c，未缓存，几次目录I/O？","约4次。","EASY"),
("E-OS05-003-02","K-OS05-003","计算","1000项目录，线性平均查几项？","约500项。","EASY"),
("E-OS05-003-03","K-OS05-003","计算","哈希装填因子0.75，平均查找？","约1.4次。","MEDIUM"),
("E-OS05-003-04","K-OS05-003","计算","1000项，每块16项，目录几块？","63块。","EASY"),
("E-OS05-003-05","K-OS05-003","结构","树形与无环图区别？","是否允许多父目录（禁环）。","MEDIUM"),
("E-OS05-004-01","K-OS05-004","计算","1000文件，FCB128B，块4KB，几块？","32块。","EASY"),
("E-OS05-004-02","K-OS05-004","计数","链接2、打开3，何时释放？","两者都为0时。","MEDIUM"),
("E-OS05-004-03","K-OS05-004","计算","路径3层，未缓存，open几次元数据I/O？","约5次（3目录+inode+FCB）。","HARD"),
("E-OS05-004-04","K-OS05-004","概念","FCB与inode关系？","抽象与实现，不能画等号。","MEDIUM"),
("E-OS05-004-05","K-OS05-004","概念","rename改什么？","改目录项，不改FCB。","EASY"),
]
T=[]
td={
"K-OS05-001":[("逻辑结构","Logical structure"),("无结构文件","Unstructured file"),("顺序文件","Sequential file"),("索引文件","Indexed file"),("索引顺序文件","Indexed sequential file"),("记录","Record"),("定长记录","Fixed-length record"),("变长记录","Variable-length record"),("索引表","Index table"),("访问方式","Access method")],
"K-OS05-002":[("顺序访问","Sequential access"),("直接访问","Direct access"),("随机访问","Random access"),("索引访问","Indexed access"),("文件偏移","File offset"),("lseek","lseek"),("预读","Readahead"),("块号","Block number"),("块内偏移","Block offset"),("寻道","Seek")],
"K-OS05-003":[("目录","Directory"),("目录项","Directory entry"),("单级目录","Single-level directory"),("两级目录","Two-level directory"),("树形目录","Tree-structured directory"),("无环图目录","Acyclic graph directory"),("通用图目录","General graph directory"),("路径名","Path name"),("当前目录","Current directory"),("硬链接","Hard link")],
"K-OS05-004":[("文件控制块","FCB"),("索引节点","inode"),("打开文件表","Open file table"),("文件描述符","File descriptor"),("链接计数","Link count"),("打开计数","Open count"),("内存副本","In-memory copy"),("元数据","Metadata"),("文件属性","File attributes"),("权限位","Permission bits")],
}
n=0
for kid,arr in td.items():
 for zh,en in arr:
  n+=1; T.append((f"T-OS05-{n:03d}",zh,en,kid,f"{zh}的原创教学释义。"))
M=[]
md={
"K-OS05-001":["逻辑结构=物理结构","顺序文件只能顺序访问","无结构=无内容","记录地址忽略编号起点","索引表项数=记录数","索引一定更快","变长记录可直接算地址","逻辑结构由磁盘决定","索引文件=索引分配"],
"K-OS05-002":["顺序访问=顺序文件","直接访问=索引访问","记录号=块号","忘记块内偏移","记录一定不跨块","逻辑I/O=物理I/O","索引一定快","缓存不影响I/O","顺序读一定比随机快"],
"K-OS05-003":["目录=普通文件","目录项=FCB","树形不能共享","删除目录=删一项","路径只查一次目录","忽略符号链接","单级目录无重名","无环图允许环","通用图易回收"],
"K-OS05-004":["FCB=文件内容","目录项=FCB","FCB=inode","删除名字立即释放","rename复制数据","FCB只在磁盘","链接计数=打开计数","FCB只描述普通文件"],
}
for kid,arr in md.items():
 for x in arr:
  M.append((f"M-OS05-{len(M)+1:03d}",kid,x,"概念混淆","按正文口径纠正"))
# trim 35 exactly: 9+9+9+8 = 35
M=M[:35]
C=[]
qs={"K-OS05-001":["逻辑结构三类？","定长记录地址？","索引顺序折中？","逻辑vs物理？","变长记录定位？","索引表作用？","记录编号起点？"],
"K-OS05-002":["顺序访问代价？","直接访问代价？","索引访问代价？","块号公式？","块内偏移公式？","何时多读一块？","缓存影响？"],
"K-OS05-003":["目录项存什么？","单级缺点？","树形优点？","无环图？","路径I/O？","线性vs哈希？","符号链接？"],
"K-OS05-004":["FCB四组字段？","FCB与inode？","三层表？","链接vs打开计数？","删除打开文件？","rename改什么？","open步骤？"]}
ans={"K-OS05-001":["无结构/顺序/索引","base+i*L","索引定位组+组内顺序","用户视图vs磁盘块","扫描或索引","键→地址","先确认0/1"],"K-OS05-002":["N/R块","1块","索引+数据","floor(i*L/B)","(i*L)%B","记录跨块","命中则减I/O"],"K-OS05-003":["名字+inode号","重名/规模","分类/重名","多父禁环","d+1","线性O(n)/哈希O(1)","存路径可跨FS"],"K-OS05-004":["标识/定位/属性/使用","抽象vs实现","fd表/系统表/inode表","名字vs使用","close且链接0","目录项","查目录→读FCB→建表"]}
for kid in KIDS:
 for j,q in enumerate(qs[kid]):
  C.append({"card_id":f"FC-OS05-{len(C)+1:03d}","knowledge_id":kid,"front":q,"back":ans[kid][j],"tags":["OS05",kid],"status":"DRAFT","origin":"ORIGINAL"})
jw("formula/formulas.json",{"schema":"sw.formulas.v1","pack_id":"W05a-408-OS05","formulas":FS})
items=[]
for eid,kid,kind,p,a,d in EX:
 items.append({"example_id":eid,"knowledge_id":kid,"title":f"{kid} {kind}例题","prompt":p,"answer":a,"solution_steps":[a],"difficulty":d,"source_type":"ORIGINAL","source_note":"本包原创教学例题，不是真题；未取自任何教材/试卷原文。","formula_refs":[],"layer":"E","status":"DRAFT"})
jw("examples/examples.json",{"schema":"sw.examples.v1","pack_id":"W05a-408-OS05","items":items})
cw("terminology/terms.csv",["term_id","term_zh","term_en","knowledge_ids","definition_zh","status","origin","note"],[[a,b,c,d,e,"DRAFT","ORIGINAL_DEFINITION","本包原创释义；不复制教材定义。"] for a,b,c,d,e in T])
cw("review/misconceptions.csv",["misconception_id","knowledge_id","misconception","reason","correction","status","origin"],[[a,b,c,d,e,"DRAFT","ORIGINAL"] for a,b,c,d,e in M])
with (ROOT/"review/flashcards.jsonl").open("w",encoding="utf-8") as f:
 for r in C: f.write(json.dumps(r,ensure_ascii=False)+"\n")
print(len(FS),len(EX),len(T),len(M),len(C))
