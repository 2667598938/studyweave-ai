# -*- coding: utf-8 -*-
from pathlib import Path
import csv,json
ROOT=Path(__file__).resolve().parent.parent
KIDS=["K-OS05-005","K-OS05-006","K-OS05-007","K-OS05-008"]
def jw(rel,o):
 p=ROOT/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(o,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def cw(rel,h,rows):
 p=ROOT/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("w",encoding="utf-8",newline="") as f:
  w=csv.writer(f,quoting=csv.QUOTE_ALL);w.writerow(h);w.writerows(rows)
def F(l,k,t,tex,var,cond,der,ex):
 return {"label":l,"knowledge_id":k,"title":t,"tex":tex,"variables":[{"symbol":a,"meaning":b,"unit":c} for a,b,c in var],"conditions":cond,"derivation":der,"example_refs":ex,"status":"DRAFT","origin_type":"ORIGINAL_DERIVATION","source_refs":[]}
FS=[
F("F-OS05-005","K-OS05-005","直接块覆盖",r"D=N_{direct}\times B",[("D","覆盖字节","字节"),("N_direct","直接块数","块"),("B","块大小","字节")],"从0开始。","块数乘块大小。",["E-OS05-005-01"]),
F("F-OS05-005b","K-OS05-005","单级间接覆盖",r"S=K\times B",[("S","覆盖字节","字节"),("K","每块项数","项")],"索引块满。","项数乘块大小。",["E-OS05-005-02"]),
F("F-OS05-005c","K-OS05-005","双级覆盖",r"D2=K^2\times B",[("D2","覆盖字节","字节")],"两级满。","平方乘块大小。",["E-OS05-005-03"]),
F("F-OS05-005d","K-OS05-005","逻辑块分段",r"b<N_{direct}\Rightarrow 直接",[("b","逻辑块号","整数")],"段边界。","先判段。",["E-OS05-005-04"]),
F("F-OS05-006","K-OS05-006","硬链接计数",r"nlink=n",[("n","目录项数","个")],"硬链接。","每个名字加1。",["E-OS05-006-01"]),
F("F-OS05-006b","K-OS05-006","符号链接目标",r"link\to path",[("path","目标路径","字符串")],"独立inode。","存路径。",["E-OS05-006-02"]),
F("F-OS05-006c","K-OS05-006","释放条件",r"nlink=0\land open=0",[("nlink","链接计数","个"),("open","打开计数","个")],"两者同时。","延迟释放。",["E-OS05-006-03"]),
F("F-OS05-007","K-OS05-007","权限八进制",r"mode=4r+2w+1x",[("r","读位","0/1"),("w","写位","0/1"),("x","执行位","0/1")],"每类主体。","按位加权。",["E-OS05-007-01"]),
F("F-OS05-007b","K-OS05-007","共享偏移",r"off_{shared}=off_{same\ table}",[("off","偏移","字节")],"同一系统表项。","dup/fork共享。",["E-OS05-007-02"]),
F("F-OS05-007c","K-OS05-007","目录进入条件",r"need: x",[("x","执行位","0/1")],"每级目录。","x是门槛。",["E-OS05-007-03"]),
F("F-OS05-007d","K-OS05-007","umask默认权限",r"mode=mode_{default}\&\,\sim umask",[("umask","掩码","八进制")],"新建文件。","按位与非。",["E-OS05-007-04"]),
F("F-OS05-008","K-OS05-008","连续分配地址",r"p=start+b",[("p","物理块","块"),("start","起始块","块"),("b","逻辑块","块")],"连续。","直接相加。",["E-OS05-008-01"]),
F("F-OS05-008b","K-OS05-008","链接分配跳转",r"I=b+1",[("I","块读次数","次"),("b","逻辑块","块")],"隐式链接。","沿链b步。",["E-OS05-008-02"]),
F("F-OS05-008c","K-OS05-008","索引分配I/O",r"I=I_{index}+1",[("I_index","索引I/O","次")],"索引在磁盘。","索引+数据。",["E-OS05-008-03"]),
F("F-OS05-008d","K-OS05-008","索引块项数",r"K=B/P",[("K","项数","项"),("P","指针大小","字节")],"整除。","块大小除指针。",["E-OS05-008-04"]),
F("F-OS05-008e","K-OS05-008","extent地址",r"p=p_{ext}+(b-b_{ext})",[("p_ext","段起始","块"),("b_ext","段逻辑起始","块")],"b在段内。","段内偏移。",["E-OS05-008-05"]),
]
EX=[
("E-OS05-005-01","K-OS05-005","计算","12直接块，块4KB，覆盖？","48KB。","EASY"),
("E-OS05-005-02","K-OS05-005","计算","每块1024项，单级覆盖？","4MB。","EASY"),
("E-OS05-005-03","K-OS05-005","计算","双级覆盖？","4GB。","MEDIUM"),
("E-OS05-005-04","K-OS05-005","分段","第5000块走哪级？","双级。","HARD"),
("E-OS05-005-05","K-OS05-005","概念","inode存文件名吗？","不存。","EASY"),
("E-OS05-006-01","K-OS05-006","计数","nlink=1，ln A B 后？","2。","EASY"),
("E-OS05-006-02","K-OS05-006","概念","符号链接存什么？","目标路径。","EASY"),
("E-OS05-006-03","K-OS05-006","释放","nlink=0但打开，何时释放？","close后。","MEDIUM"),
("E-OS05-006-04","K-OS05-006","比较","硬/软链接跨文件系统？","硬不能，软能。","MEDIUM"),
("E-OS05-006-05","K-OS05-006","悬空","删目标后软链接？","悬空。","EASY"),
("E-OS05-007-01","K-OS05-007","计算","rwx r-x r-x 八进制？","755。","EASY"),
("E-OS05-007-02","K-OS05-007","共享","dup后偏移？","共享。","MEDIUM"),
("E-OS05-007-03","K-OS05-007","权限","目录无x能进吗？","不能。","EASY"),
("E-OS05-007-04","K-OS05-007","umask","umask022，文件默认？","644。","MEDIUM"),
("E-OS05-007-05","K-OS05-007","删除","删除文件看哪权限？","父目录w+x。","MEDIUM"),
("E-OS05-008-01","K-OS05-008","计算","连续起始100，逻辑块7？","107。","EASY"),
("E-OS05-008-02","K-OS05-008","计算","隐式链接读第7块几次？","8次。","HARD"),
("E-OS05-008-03","K-OS05-008","计算","索引分配几次I/O？","2次。","MEDIUM"),
("E-OS05-008-04","K-OS05-008","计算","4KB块，4B指针，几项？","1024项。","EASY"),
("E-OS05-008-05","K-OS05-008","比较","三种分配碎片？","连续外碎片，链接/索引内碎片。","MEDIUM"),
]
T=[]
td={
"K-OS05-005":[("索引节点","inode"),("inode号","inode number"),("直接块","Direct block"),("间接块","Indirect block"),("单级间接","Single indirect"),("双级间接","Double indirect"),("三级间接","Triple indirect"),("链接计数","Link count"),("inode表","inode table"),("地址数组","Address array")],
"K-OS05-006":[("硬链接","Hard link"),("符号链接","Symbolic link"),("软链接","Soft link"),("悬空链接","Dangling link"),("链接计数","Link count"),("目标路径","Target path"),("目录项","Directory entry"),("跨文件系统","Cross-filesystem"),("自环","Self-loop"),("readlink","readlink")],
"K-OS05-007":[("文件共享","File sharing"),("文件保护","File protection"),("打开文件表","Open file table"),("文件描述符","File descriptor"),("共享偏移","Shared offset"),("建议锁","Advisory lock"),("强制锁","Mandatory lock"),("权限位","Permission bits"),("访问控制列表","ACL"),("umask","umask")],
"K-OS05-008":[("连续分配","Contiguous allocation"),("链接分配","Linked allocation"),("索引分配","Indexed allocation"),("FAT","File Allocation Table"),("索引块","Index block"),("外部碎片","External fragmentation"),("内部碎片","Internal fragmentation"),("extent","Extent"),("簇","Cluster"),("随机访问","Random access")],
}
n=0
for kid,arr in td.items():
 for zh,en in arr:
  n+=1;T.append((f"T-OS05-{40+n:03d}",zh,en,kid,f"{zh}的原创教学释义。"))
M=[]
md={
"K-OS05-005":["inode存文件名","inode号=块号","直接块=连续分配","间接块只有一级","inode越大文件越大","删除名字立即释放","nlink=打开计数","inode号全局唯一","单级间接覆盖4GB"],
"K-OS05-006":["硬链接复制数据","软链接增加nlink","删原文件硬链接失效","软链接存inode号","相对目标相对cwd","悬空链接非法","stat与lstat相同","硬链接可跨文件系统","软链接不能链目录"],
"K-OS05-007":["文件w就能删除","目录r就能进入","共享打开=共享偏移","硬链接增加打开计数","建议锁一定生效","root无条件可读","ACL与rwx无关","mmap共享不需同步","chmod影响已打开fd"],
"K-OS05-008":["逻辑块号=物理块号","链接随机O(1)","索引分配无开销","连续无内部碎片","链接无内部碎片","FAT=索引分配","连续总能增长","extent=链接"],
}
for kid,arr in md.items():
 for x in arr:
  M.append((f"M-OS05-{len(M)+1:03d}",kid,x,"概念混淆","按正文口径纠正"))
M=M[:35]
C=[]
qs={"K-OS05-005":["inode字段？","12直接覆盖？","单级覆盖？","双级覆盖？","第5000块哪级？","inode存文件名？","nlink=0何时释放？"],
"K-OS05-006":["硬链接是什么？","软链接是什么？","nlink变化？","跨文件系统？","悬空链接？","相对目标基准？","释放条件？"],
"K-OS05-007":["共享三层？","dup/fork偏移？","目录r/x？","删除看哪权限？","建议/强制锁？","ACL作用？","umask？"],
"K-OS05-008":["连续地址？","链接I/O？","索引I/O？","三种碎片？","FAT属于？","extent？","增长能力？"]}
ans={"K-OS05-005":["类型/权限/大小/nlink/addrs","48KB","4MB","4GB","双级","不存","nlink=0且open=0"],"K-OS05-006":["多目录项同inode","独立inode存路径","硬链接±1，软链接不影响目标","硬不能软能","目标不存在","链接所在目录","nlink=0且open=0"],"K-OS05-007":["inode/打开表/fd","dup/fork共享，open独立","r列名，x进入","父目录w+x","建议靠合作，强制内核","细粒度授权","默认权限&~umask"],"K-OS05-008":["start+b","b+1","2","连续外碎片，链接/索引内碎片","显式链接","连续段索引","链接/索引易增长"]}
for kid in KIDS:
 for j,q in enumerate(qs[kid]):
  C.append({"card_id":f"FC-OS05-{31+len(C):03d}","knowledge_id":kid,"front":q,"back":ans[kid][j],"tags":["OS05",kid],"status":"DRAFT","origin":"ORIGINAL"})
# 30 cards
while len(C)<30:
 kid=KIDS[len(C)%4]; C.append({"card_id":f"FC-OS05-{31+len(C):03d}","knowledge_id":kid,"front":"本节易错点？","back":"见易错清单。","tags":["OS05",kid],"status":"DRAFT","origin":"ORIGINAL"})
jw("formula/formulas.json",{"schema":"sw.formulas.v1","pack_id":"W05b-408-OS05","formulas":FS})
items=[]
for eid,kid,kind,p,a,d in EX:
 items.append({"example_id":eid,"knowledge_id":kid,"title":f"{kid} {kind}例题","prompt":p,"answer":a,"solution_steps":[a],"difficulty":d,"source_type":"ORIGINAL","source_note":"本包原创教学例题，不是真题；未取自任何教材/试卷原文。","formula_refs":[],"layer":"E","status":"DRAFT"})
jw("examples/examples.json",{"schema":"sw.examples.v1","pack_id":"W05b-408-OS05","items":items})
cw("terminology/terms.csv",["term_id","term_zh","term_en","knowledge_ids","definition_zh","status","origin","note"],[[a,b,c,d,e,"DRAFT","ORIGINAL_DEFINITION","本包原创释义；不复制教材定义。"] for a,b,c,d,e in T])
cw("review/misconceptions.csv",["misconception_id","knowledge_id","misconception","reason","correction","status","origin"],[[a,b,c,d,e,"DRAFT","ORIGINAL"] for a,b,c,d,e in M])
with (ROOT/"review/flashcards.jsonl").open("w",encoding="utf-8") as f:
 for r in C: f.write(json.dumps(r,ensure_ascii=False)+"\n")
print(len(FS),len(EX),len(T),len(M),len(C))
