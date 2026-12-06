# -*- coding: utf-8 -*-
"""W04e：OS04 021–023 工作集/抖动/mmap 辅助资产（原创，非真题）。"""
from __future__ import annotations
import csv, json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
KIDS=["K-OS04-021","K-OS04-022","K-OS04-023"]
def jw(rel,obj):
    p=ROOT/rel; p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def cw(rel,header,rows):
    p=ROOT/rel; p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("w",encoding="utf-8",newline="") as f:
        w=csv.writer(f,quoting=csv.QUOTE_ALL); w.writerow(header); w.writerows(rows)
def formula(label,kid,title,tex,var,cond,der,ex):
    return {"label":label,"knowledge_id":kid,"title":title,"tex":tex,"variables":[{"symbol":a,"meaning":b,"unit":c} for a,b,c in var],"conditions":cond,"derivation":der,"example_refs":ex,"status":"DRAFT","origin_type":"ORIGINAL_DERIVATION","source_refs":[]}
F=[
 formula("F-OS04-021","K-OS04-021","工作集定义",r"W(t,\Delta)=\{p\mid p\text{ 在 }(t-\Delta,t]\text{ 被访问}\}",[("t","时刻","s"),("Delta","窗口","次/时间")],"窗口一致。","按访问历史取集合。",["E-OS04-021-01"]),
 formula("F-OS04-021b","K-OS04-021","工作集大小",r"WSS=|W(t,\Delta)|",[("WSS","不同页数","页")],"按页去重。","集合基数。",["E-OS04-021-01"]),
 formula("F-OS04-021c","K-OS04-021","总帧需求",r"F_{need}=\sum_{i}WSS_i",[("F_need","总需求","帧"),("WSS_i","进程 i 工作集","页")],"共享页分摊。","求和。",["E-OS04-021-02"]),
 formula("F-OS04-021d","K-OS04-021","最小帧集",r"F_i^{min}=WSS_i",[("F_i^{min}","保底帧","帧")],"阶段稳定。","等于工作集。",["E-OS04-021-03"]),
 formula("F-OS04-021e","K-OS04-021","窗口估计",r"\Delta=T_{phase}/T_{access}",[("T_phase","阶段时长","s"),("T_access","访问间隔","s")],"访问均匀。","覆盖一个阶段。",["E-OS04-021-04"]),
 formula("F-OS04-022","K-OS04-022","换页时间占比",r"\rho=\frac{T_f}{T_f+T_e}",[("T_f","缺页耗时","ms"),("T_e","两次缺页间执行","ms")],"长期平均。","时间占比。",["E-OS04-022-01"]),
 formula("F-OS04-022b","K-OS04-022","缺页率",r"p=N_f/N_a",[("N_f","缺页数","次"),("N_a","访问数","次")],"区间一致。","次数比。",["E-OS04-022-02"]),
 formula("F-OS04-022c","K-OS04-022","抖动判据",r"p>p_{high}\land R_{swap}>R_{high}",[("p","缺页率","比例"),("R_swap","换页速率","MB/s")],"连续多周期。","双阈值。",["E-OS04-022-03"]),
 formula("F-OS04-022d","K-OS04-022","供需条件",r"\sum WSS_i\le F_{total}-F_{reserve}",[("F_total","总帧","帧"),("F_reserve","余量","帧")],"稳定运行。","留余量。",["E-OS04-022-04"]),
 formula("F-OS04-022e","K-OS04-022","恢复收益",r"\Delta T=\frac{N_{fault}^{before}}{N_{fault}^{after}}",[("N","缺页数","次")],"负载可比。","前后比。",["E-OS04-022-05"]),
 formula("F-OS04-023","K-OS04-023","映射地址",r"addr=base+off",[("base","映射基址","地址"),("off","文件偏移","字节")],"页对齐。","线性偏移。",["E-OS04-023-01"]),
 formula("F-OS04-023b","K-OS04-023","COW 页数",r"N_{cow}=N_{written\ pages}",[("N_cow","复制页数","页")],"私有映射。","写一页复制一页。",["E-OS04-023-02"]),
 formula("F-OS04-023c","K-OS04-023","缺页成本",r"C=N_{miss}\times t_{fault}",[("C","总成本","ms"),("N_miss","缺页数","次")],"单次均值。","相乘。",["E-OS04-023-03"]),
 formula("F-OS04-023d","K-OS04-023","TLB 覆盖",r"R_{TLB}=\frac{T_{LB}\times P_{size}}{WSS}",[("T_LB","TLB 项","项"),("P_size","页大小","字节")],"全命中假设。","覆盖比例。",["E-OS04-023-04"]),
 formula("F-OS04-023e","K-OS04-023","映射开销",r"O=N_{VMA}+N_{fault}+N_{writeback}",[("N","次数","次")],"分项统计。","三项之和。",["E-OS04-023-05"]),
]
EX=[
 ("E-OS04-021-01","K-OS04-021","计算","引用串 1 2 3 4 1 2 5，Δ=4，t=7 的 WSS？","窗口 4,1,2,5，WSS=4。","MEDIUM"),
 ("E-OS04-021-02","K-OS04-021","分配","两进程 WSS 40/30，帧 80，如何分？","总 70≤80，按 40/30 分，留 10 余量。","MEDIUM"),
 ("E-OS04-021-03","K-OS04-021","判断","WSS=25，给 20 帧会怎样？","低于工作集，频繁缺页，应补到 25 以上。","EASY"),
 ("E-OS04-021-04","K-OS04-021","窗口","Δ 太大有什么问题？","跨阶段高估 WSS，挤压别人。","EASY"),
 ("E-OS04-021-05","K-OS04-021","概念","工作集与驻留集区别？","前者是最近访问集合，后者是实际占帧。","MEDIUM"),
 ("E-OS04-021-06","K-OS04-021","实现","如何近似工作集？","访问位+周期扫描/工作集时钟。","MEDIUM"),
 ("E-OS04-021-07","K-OS04-021","综合","四进程 WSS 40/30/25/20，帧 100，怎么办？","挂起 40 的，剩 75≤100。","HARD"),
 ("E-OS04-022-01","K-OS04-022","计算","Tf=6ms，Te=4ms，ρ？","0.6，紧张区。","EASY"),
 ("E-OS04-022-02","K-OS04-022","计算","1000 次访问缺页 300 次，p？","0.3。","EASY"),
 ("E-OS04-022-03","K-OS04-022","判断","p 高且 swap 高，判什么？","抖动，需降并发。","MEDIUM"),
 ("E-OS04-022-04","K-OS04-022","分配","总 WSS 90，帧 100，留 10，够吗？","刚好，建议再留余量或降并发。","MEDIUM"),
 ("E-OS04-022-05","K-OS04-022","恢复","挂起哪个进程？","WSS 大且恢复代价低者。","HARD"),
 ("E-OS04-022-06","K-OS04-022","诊断","CPU idle 高一定是 CPU 不够吗？","不一定，可能等换页。","MEDIUM"),
 ("E-OS04-022-07","K-OS04-022","综合","容器抖动看哪些指标？","memory.stat、pressure、majflt、si/so。","HARD"),
 ("E-OS04-023-01","K-OS04-023","计算","映射基址 0x1000，偏移 0x2000，地址？","0x3000。","EASY"),
 ("E-OS04-023-02","K-OS04-023","计算","私有映射写 100 页，COW 页数？","100 页（每页首次写复制）。","MEDIUM"),
 ("E-OS04-023-03","K-OS04-023","计算","缺页 200 次，每次 0.2ms，成本？","40ms。","EASY"),
 ("E-OS04-023-04","K-OS04-023","概念","mmap 建立时读文件吗？","不读，首次访问缺页才读。","EASY"),
 ("E-OS04-023-05","K-OS04-023","语义","SHARED 与 PRIVATE 写区别？","共享写回可见；私有 COW 不写回。","MEDIUM"),
 ("E-OS04-023-06","K-OS04-023","边界","访问文件末尾外为什么 SIGBUS？","文件无对应块。","MEDIUM"),
]
TERMS=[]
td={
"K-OS04-021":[("工作集","Working set"),("工作集窗口","Working-set window"),("工作集大小","WSS"),("驻留集","Resident set"),("局部性","Locality"),("时间局部性","Temporal locality"),("空间局部性","Spatial locality"),("阶段","Phase"),("帧分配","Frame allocation"),("固定分配","Fixed allocation"),("可变分配","Variable allocation"),("全局置换","Global replacement"),("局部置换","Local replacement"),("工作集时钟","Working-set clock")],
"K-OS04-022":[("抖动","Thrashing"),("换页","Paging"),("缺页率","Page-fault rate"),("多道程度","Degree of multiprogramming"),("换页速率","Swap rate"),("工作集预算","Working-set budget"),("准入控制","Admission control"),("挂起","Suspend"),("恢复","Resume"),("滞回","Hysteresis"),("内存压力","Memory pressure"),("OOM","Out of memory"),("吵闹邻居","Noisy neighbor")],
"K-OS04-023":[("内存映射","mmap"),("虚拟内存区域","VMA"),("页缓存","Page cache"),("共享映射","Shared mapping"),("私有映射","Private mapping"),("写时复制","Copy-on-write"),("匿名映射","Anonymous mapping"),("按需调页","Demand paging"),("缺页","Page fault"),("msync","msync"),("madvise","madvise"),("SIGBUS","SIGBUS"),("零拷贝","Zero-copy")],
}
n=160
for kid,arr in td.items():
 for zh,en in arr:
  n+=1; TERMS.append((f"T-OS04-{n:03d}",zh,en,kid,f"{zh}的原创教学释义。"))
MIS=[]
md={
"K-OS04-021":["工作集=驻留集","WSS=进程总页数","Δ越大越准","工作集=访问次数","共享页重复计入","工作集静态不变","低于WSS也能稳定","全局置换不用管WSS","WSS按字节算","窗口按CPU时间还是墙钟不分","工作集只算读","挂起后帧自动可用"],
"K-OS04-022":["缺页率高=抖动","swap用满=抖动","CPU idle高=加进程","抖动=单次缺页","加swap能治抖动","先扩容再降并发","容器meminfo=容器用量","阈值一刀切","只看一个周期","恢复不用滞回","挂起小进程总最优","OOM=抖动"],
"K-OS04-023":["mmap立即读整个文件","PRIVATE写回文件","SHARED写立即可见磁盘","mmap总比read快","close后映射失效","munmap可任意字节","超文件末尾SIGSEGV","COW页是文件页","madvise改变语义","mmap不需要同步","VMA=页表项"],
}
i=0
for kid,arr in md.items():
 for m in arr:
  i+=1; MIS.append((f"M-OS04-{i:03d}",kid,m,"概念混淆","按正文口径纠正"))
# 补足35
for kid in KIDS:
 while sum(1 for x in MIS if x[1]==kid)< (12 if kid!="K-OS04-023" else 11):
  i+=1; MIS.append((f"M-OS04-{i:03d}",kid,"边界条件遗漏","忽略边界","补边界"))
# cards 30
C=[]
qs={"K-OS04-021":["工作集定义？","WSS 怎么算？","Δ 太大？","工作集与驻留集？","低于 WSS？","总需求超帧？","如何近似？","共享页？","最小帧集？","阶段切换？"],
"K-OS04-022":["抖动定义？","ρ 公式？","判据？","为什么先降并发？","挂起谁？","容器看什么？","阈值怎么定？","滞回作用？","swap 用满=抖动？","恢复顺序？"],
"K-OS04-023":["mmap 建立读盘吗？","SHARED 语义？","PRIVATE 语义？","COW 是什么？","SIGBUS 条件？","mmap vs read？","VMA 是什么？","msync 作用？","madvise 作用？","零拷贝含义？"]}
ans={"K-OS04-021":["最近Δ窗口访问页集合","不同页数","跨阶段高估","需求 vs 供给","频繁缺页","挂起/降并发","访问位+扫描","去重/分摊","等于WSS","缩短窗口/重置"],"K-OS04-022":["换页时间压过执行","Tf/(Tf+Te)","p高且swap高","打断正反馈","WSS大且代价低","cgroup+pressure+majflt","按设备/负载实测P95","防振荡","不一定","先降并发再优化"],"K-OS04-023":["不读，缺页才读","共享写回可见","COW不写回","写时复制","文件无对应块","随机mmap/顺序read","虚拟内存区域","强制同步","访问模式提示","避免用户-内核拷贝"]}
for kid in KIDS:
 for j,q in enumerate(qs[kid]):
  C.append({"card_id":f"FC-OS04-{31+len(C):03d}","knowledge_id":kid,"front":q,"back":ans[kid][j],"tags":["OS04",kid],"status":"DRAFT","origin":"ORIGINAL"})
jw("formula/formulas.json",{"schema":"sw.formulas.v1","pack_id":"W04e-408-OS04","formulas":F})
items=[]
for eid,kid,kind,prompt,answer,diff in EX:
 items.append({"example_id":eid,"knowledge_id":kid,"title":f"{kid} {kind}例题","prompt":prompt,"answer":answer,"solution_steps":[answer],"difficulty":diff,"source_type":"ORIGINAL","source_note":"本包原创教学例题，不是真题；未取自任何教材/试卷原文。","formula_refs":[],"layer":"E","status":"DRAFT"})
jw("examples/examples.json",{"schema":"sw.examples.v1","pack_id":"W04e-408-OS04","items":items})
cw("terminology/terms.csv",["term_id","term_zh","term_en","knowledge_ids","definition_zh","status","origin","note"],[[a,b,c,d,e,"DRAFT","ORIGINAL_DEFINITION","本包原创释义；不复制教材定义。"] for a,b,c,d,e in TERMS])
cw("review/misconceptions.csv",["misconception_id","knowledge_id","misconception","reason","correction","status","origin"],[[a,b,c,d,e,"DRAFT","ORIGINAL"] for a,b,c,d,e in MIS])
with (ROOT/"review/flashcards.jsonl").open("w",encoding="utf-8") as f:
 for r in C: f.write(json.dumps(r,ensure_ascii=False)+"\n")
print(len(F),len(EX),len(TERMS),len(MIS),len(C))
