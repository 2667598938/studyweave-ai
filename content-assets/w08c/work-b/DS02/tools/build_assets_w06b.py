# -*- coding: utf-8 -*-
from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-OS06-005", "K-OS06-006", "K-OS06-007", "K-OS06-008"]
PACK = "W06b-408-OS06"

def jw(rel, o):
    p = ROOT / rel; p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def cw(rel, h, rows):
    p = ROOT / rel; p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL); w.writerow(h); w.writerows(rows)

def F(label, kid, title, tex, var, cond, der, ex):
    return {"label": label, "knowledge_id": kid, "title": title, "tex": tex,
            "variables": [{"symbol": a, "meaning": b, "unit": c} for a, b, c in var],
            "conditions": cond, "derivation": der, "example_refs": ex,
            "status": "DRAFT", "origin_type": "ORIGINAL_DERIVATION", "source_refs": []}

FS = [
F("F-OS06-005","K-OS06-005","单缓冲每块时间",r"T_{single}=\max(T,C)+M",[("T","读入","ms"),("C","处理","ms"),("M","取出","ms")],"提取后缓冲可复用。","读入与处理重叠，取出串行。",["E-OS06-005-01"]),
F("F-OS06-005b","K-OS06-005","双缓冲每块时间",r"T_{double}=\max(T,C+M)",[("T","读入","ms"),("C","处理","ms"),("M","取出","ms")],"两槽交替、完全重叠。","取较慢阶段。",["E-OS06-005-02"]),
F("F-OS06-005c","K-OS06-005","循环缓冲容量",r"Cap=N\cdot S",[("N","槽位数","个"),("S","槽位字节","B")],"N槽环形。","槽位数乘槽大小。",["E-OS06-005-03"]),
F("F-OS06-005d","K-OS06-005","循环队列长度",r"count=(in-out+N)\bmod N",[("in","写指针","索引"),("out","读指针","索引"),("N","槽位数","个")],"单生产者单消费者。","指针差模N。",["E-OS06-005-04"]),
F("F-OS06-006","K-OS06-006","输出井可排队任务数",r"N=\left\lfloor C(1-r)/S\right\rfloor",[("C","井容量","B"),("r","保留比例",""),("S","任务大小","B")],"任务大小均匀。","扣除保留后除以任务大小。",["E-OS06-006-01"]),
F("F-OS06-006b","K-OS06-006","打印服务率",r"\mu=p/P",[("p","每分钟页数","页/分"),("P","每任务页数","页")],"任务页数均匀。","页速率除以每任务页数。",["E-OS06-006-02"]),
F("F-OS06-006c","K-OS06-006","SPOOLing稳定条件",r"\lambda<\mu",[("lambda","任务到达率","个/分"),("mu","服务率","个/分")],"长期运行。","到达小于服务。",["E-OS06-006-03"]),
F("F-OS06-006d","K-OS06-006","Little定律排队长度",r"L=\lambda W",[("lambda","到达率","个/分"),("W","平均等待","分"),("L","平均队长","个")],"稳态。","到达率乘停留时间。",["E-OS06-006-04"]),
F("F-OS06-007","K-OS06-007","设备利用率",r"U=B/T",[("B","忙时间","s"),("T","观察窗口","s")],"单设备。","忙时间除以窗口。",["E-OS06-007-01"]),
F("F-OS06-007b","K-OS06-007","设备总容量",r"Cap=m\cdot\mu",[("m","设备数","台"),("mu","单台服务率","个/s")],"同类同速。","台数乘单台服务率。",["E-OS06-007-02"]),
F("F-OS06-007c","K-OS06-007","整链瓶颈容量",r"Cap=\min(Cap_{dev},Cap_{ctl},Cap_{ch})",[("Cap_dev","设备容量","个/s"),("Cap_ctl","控制器容量","个/s"),("Cap_ch","通道容量","个/s")],"串联资源。","取最小容量。",["E-OS06-007-03"]),
F("F-OS06-007d","K-OS06-007","排队利用率",r"U=\lambda S",[("lambda","到达率","个/s"),("S","服务时间","s")],"单台稳定。","到达率乘服务时间。",["E-OS06-007-04"]),
F("F-OS06-008","K-OS06-008","平均访问时间",r"T=hT_h+(1-h)T_m",[("h","命中率",""),("T_h","命中时间","ms"),("T_m","未命中代价","ms")],"命中/未命中二态。","加权平均。",["E-OS06-008-01"]),
F("F-OS06-008b","K-OS06-008","缓存条目数",r"N=C/B",[("C","缓存容量","B"),("B","块大小","B")],"定长块。","容量除以块大小。",["E-OS06-008-02"]),
F("F-OS06-008c","K-OS06-008","脏页回写时间",r"T_w=dC/R",[("d","脏页比例",""),("C","缓存容量","B"),("R","回写带宽","B/s")],"理想带宽。","脏数据量除以带宽。",["E-OS06-008-03"]),
]

EX = [
("E-OS06-005-01","K-OS06-005","计算","T=8,C=5,M=2ms，单缓冲每块？","10ms。","MEDIUM"),
("E-OS06-005-02","K-OS06-005","计算","同上双缓冲每块？","8ms。","MEDIUM"),
("E-OS06-005-03","K-OS06-005","计算","N=16, S=4KB，容量？","64KB。","EASY"),
("E-OS06-005-04","K-OS06-005","计算","in=13,out=5,N=16，count？","8。","EASY"),
("E-OS06-005-05","K-OS06-005","概念","双缓冲是否一定快一倍？","不一定，受瓶颈约束。","EASY"),
("E-OS06-006-01","K-OS06-006","计算","1GB,保留10%,任务16MB，可排？","约57个。","MEDIUM"),
("E-OS06-006-02","K-OS06-006","计算","20页/分,每任务40页，服务率？","0.5个/分。","EASY"),
("E-OS06-006-03","K-OS06-006","判断","到达0.4/分，服务0.5/分，稳定？","稳定。","EASY"),
("E-OS06-006-04","K-OS06-006","计算","λ=0.2/分,W=10分，L？","2个。","MEDIUM"),
("E-OS06-006-05","K-OS06-006","概念","SPOOLing等于缓冲扩大？","不等于。","EASY"),
("E-OS06-007-01","K-OS06-007","计算","忙8s，窗口10s，U？","0.8。","EASY"),
("E-OS06-007-02","K-OS06-007","计算","3台,单台0.5/分，总容量？","1.5个/分。","EASY"),
("E-OS06-007-03","K-OS06-007","计算","设备2,控制器1.5,通道3个/s，瓶颈？","1.5个/s。","MEDIUM"),
("E-OS06-007-04","K-OS06-007","计算","λ=0.9/s,S=0.9s，U？","0.81。","MEDIUM"),
("E-OS06-007-05","K-OS06-007","概念","设备空闲等于整链可用？","不等于。","EASY"),
("E-OS06-008-01","K-OS06-008","计算","h=0.9,Th=0.1,Tm=10ms，T？","1.09ms。","MEDIUM"),
("E-OS06-008-02","K-OS06-008","计算","512MB,4KB块，条目？","131072。","EASY"),
("E-OS06-008-03","K-OS06-008","计算","1GB,脏20%,200MB/s，回写？","1s。","MEDIUM"),
("E-OS06-008-04","K-OS06-008","判断","缓存越大命中率必高？","不一定。","EASY"),
("E-OS06-008-05","K-OS06-008","概念","write返回等于落盘？","不等于。","EASY"),
]

TERMS = {
"K-OS06-005":[("单缓冲","Single buffer"),("双缓冲","Double buffer"),("循环缓冲","Circular buffer"),("生产者消费者","Producer-consumer"),("背压","Backpressure"),("稳态吞吐","Steady throughput"),("槽位","Slot"),("读指针","Read pointer"),("写指针","Write pointer"),("空满判定","Empty-full test")],
"K-OS06-006":[("SPOOLing","SPOOLing"),("输入井","Input well"),("输出井","Output well"),("输入进程","Input process"),("输出进程","Output process"),("逻辑设备","Logical device"),("物理设备","Physical device"),("虚拟设备","Virtual device"),("作业表项","Job entry"),("幂等重试","Idempotent retry")],
"K-OS06-007":[("设备分配","Device allocation"),("系统设备表","SDT"),("设备控制表","DCT"),("控制器控制表","COCT"),("通道控制表","CHCT"),("逻辑设备表","LUT"),("独占设备","Exclusive device"),("共享设备","Shared device"),("静态分配","Static allocation"),("动态分配","Dynamic allocation")],
"K-OS06-008":[("磁盘缓存","Disk cache"),("页缓存","Page cache"),("缓冲区缓存","Buffer cache"),("命中率","Hit ratio"),("写直达","Write-through"),("写回","Write-back"),("脏页","Dirty page"),("预读","Read-ahead"),("替换算法","Replacement policy"),("直接I/O","Direct I/O")],
}

MIS = {
"K-OS06-005":["双缓冲一定快一倍","循环缓冲无限容量","缓冲等于缓存","单缓冲没有重叠","count=N表示空","循环缓冲不需要同步","槽位越多延迟越小","双缓冲不会阻塞"],
"K-OS06-006":["SPOOLing就是内存缓冲","SPOOLing能真正并行打印","输出井不会满","提交成功等于打印完成","SPOOLing没有安全风险","守护进程崩溃不影响任务","输入井和输出井是同一区域","SPOOLing适合硬实时"],
"K-OS06-007":["设备空闲等于整链可用","静态分配能消除所有死锁","主设备号标识具体设备","共享设备要整台分配","设备分配等于打开文件","优先级不会导致饥饿","按编号申请一定不死锁","控制器等于设备"],
"K-OS06-008":["磁盘缓存等于设备缓存","缓存越大命中率必高","write返回等于落盘","O_DIRECT没有缓存","脏页会立即写盘","命中率只由容量决定","预读越多越好","fsync保证介质写入"],
}

CARDS = {
"K-OS06-005":[("单缓冲每块时间？","max(T,C)+M"),("双缓冲每块？","max(T,C+M)"),("循环缓冲满？","count=N"),("空？","count=0"),("双缓冲作用？","重叠读写"),("循环缓冲优点？","吸收突发"),("缓冲vs缓存？","暂存vs复用"),("背压？","满时降速")],
"K-OS06-006":[("SPOOLing全称？","同时外围联机操作"),("两个井？","输入井/输出井"),("谁操作设备？","后台进程"),("逻辑设备？","虚拟共享"),("提交后？","可继续运行"),("井满？","阻塞/拒绝"),("适合？","打印等慢设备"),("风险？","磁盘/安全/故障")],
"K-OS06-007":[("四张表？","SDT/DCT/COCT/CHCT"),("LUT？","逻辑到物理"),("独占设备？","整台分配"),("共享设备？","按请求排队"),("静态分配？","开始前分配"),("动态分配？","按需申请"),("死锁修复？","顺序/回退"),("整链容量？","取最小")],
"K-OS06-008":[("平均访问？","hTh+(1-h)Tm"),("写直达？","同时写盘"),("写回？","标脏后回写"),("脏页？","未回写"),("预读？","提前读相邻"),("替换？","LRU/CLOCK"),("fsync？","强制回写等待"),("O_DIRECT？","绕过页缓存")],
}

def main():
    jw("formula/formulas.json", {"schema": "sw.formulas.v1", "pack_id": PACK, "formulas": FS})
    items = []
    for eid, kid, kind, prompt, ans, diff in EX:
        items.append({"example_id": eid, "knowledge_id": kid, "title": f"{kid} {kind}例题",
                      "prompt": prompt, "answer": ans, "solution_steps": [ans],
                      "difficulty": diff, "source_type": "ORIGINAL",
                      "source_note": "本包原创教学例题，不是真题；未取自任何教材/试卷原文。",
                      "formula_refs": [], "layer": "E", "status": "DRAFT"})
    jw("examples/examples.json", {"schema": "sw.examples.v1", "pack_id": PACK, "items": items})

    rows = []
    for kid, arr in TERMS.items():
        for zh, en in arr:
            rows.append((f"T-OS06-{1+len(rows):03d}", zh, en, kid, f"{zh}的原创教学释义。",
                         "DRAFT", "ORIGINAL_DEFINITION", "本包原创释义；不复制教材定义。"))
    cw("terminology/terms.csv", ["term_id","term_zh","term_en","knowledge_ids","definition_zh","status","origin","note"], rows)

    mrows = []
    for kid, arr in MIS.items():
        for x in arr:
            mrows.append((f"M-OS06-{1+len(mrows):03d}", kid, x, "概念混淆", "按正文口径纠正", "DRAFT", "ORIGINAL"))
    while len(mrows) < 35:
        kid = KIDS[len(mrows) % 4]
        mrows.append((f"M-OS06-{1+len(mrows):03d}", kid, "本节边界不清", "概念混淆", "回看B01/B18", "DRAFT", "ORIGINAL"))
    cw("review/misconceptions.csv", ["misconception_id","knowledge_id","misconception","reason","correction","status","origin"], mrows[:35])

    cards = []
    for kid, arr in CARDS.items():
        for q, a in arr:
            if len(cards) >= 30: break
            cards.append({"card_id": f"FC-OS06-{1+len(cards):03d}", "knowledge_id": kid,
                          "front": q, "back": a, "tags": ["OS06", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    while len(cards) < 30:
        kid = KIDS[len(cards) % 4]
        cards.append({"card_id": f"FC-OS06-{1+len(cards):03d}", "knowledge_id": kid,
                      "front": "本节最易错点？", "back": "见易错清单。", "tags": ["OS06", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    with (ROOT / "review/flashcards.jsonl").open("w", encoding="utf-8") as f:
        for r in cards: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(len(FS), len(items), len(rows), len(mrows), len(cards))

if __name__ == "__main__":
    main()
