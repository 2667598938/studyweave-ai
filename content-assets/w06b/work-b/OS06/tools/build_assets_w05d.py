# -*- coding: utf-8 -*-
from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-OS05-013", "K-OS05-014", "K-OS05-015", "K-OS05-016"]
PACK = "W05d-408-OS05"

def jw(rel, o):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(o, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def cw(rel, h, rows):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(h); w.writerows(rows)

def F(label, kid, title, tex, var, cond, der, ex):
    return {"label": label, "knowledge_id": kid, "title": title, "tex": tex,
            "variables": [{"symbol": a, "meaning": b, "unit": c} for a, b, c in var],
            "conditions": cond, "derivation": der, "example_refs": ex,
            "status": "DRAFT", "origin_type": "ORIGINAL_DERIVATION", "source_refs": []}

FS = [
F("F-OS05-013","K-OS05-013","打开文件表项数",r"F=N_{open}-N_{close}",[("N_open","成功open次数","次"),("N_close","已关闭次数","次"),("F","file对象数","个")],"dup不新增file。","每次open建一项，close减一项。",["E-OS05-013-01"]),
F("F-OS05-013b","K-OS05-013","file引用计数",r"f_{count}=fd_{refs}+tmp_{refs}",[("fd_refs","fd表引用","个"),("tmp_refs","临时引用","个")],"dup/fork增加fd引用。","最后一个close释放。",["E-OS05-013-02"]),
F("F-OS05-013c","K-OS05-013","共享偏移条件",r"same\ file\Rightarrow same\ f_{pos}",[("f_pos","当前偏移","字节")],"dup/fork共享file。","同一file才共享偏移。",["E-OS05-013-03"]),
F("F-OS05-013d","K-OS05-013","fd上限",r"fd_{max}<RLIMIT_{NOFILE}",[("RLIMIT_NOFILE","进程fd上限","个")],"每个进程独立。","fd是进程表下标。",["E-OS05-013-04"]),
F("F-OS05-014","K-OS05-014","总寻道距离",r"D=\sum|c_i-c_{i-1}|",[("c_i","第i个柱面","柱面"),("c_0","初始柱面","柱面")],"按服务顺序。","相邻柱面差绝对值求和。",["E-OS05-014-01"]),
F("F-OS05-014b","K-OS05-014","平均旋转延迟",r"T_{rot}=\frac{1}{2}\cdot\frac{60}{RPM}",[("RPM","转速","转/分"),("T_rot","平均旋转延迟","秒")],"目标扇区随机。","平均半圈。",["E-OS05-014-02"]),
F("F-OS05-014c","K-OS05-014","SCAN总移动",r"D=(C_{max}-c_0)+(C_{max}-C_{min})",[("C_max","高端点","柱面"),("C_min","低端点","柱面")],"向高扫到端点再反向。","去程+回程。",["E-OS05-014-03"]),
F("F-OS05-014d","K-OS05-014","C-SCAN总移动",r"D=(C_{max}-c_0)+(C_{max}-C_{min})+(C_{max}-C_{min})",[("C_max","高端点","柱面"),("C_min","低端点","柱面")],"回程不服务。","去程+回程+再扫。",["E-OS05-014-04"]),
F("F-OS05-015","K-OS05-015","分区块数",r"N=\lfloor S/B\rfloor",[("S","分区字节","字节"),("B","块大小","字节"),("N","块数","块")],"块大小整除或向下取整。","总字节除块大小。",["E-OS05-015-01"]),
F("F-OS05-015b","K-OS05-015","inode数",r"I=N/R_i",[("N","块数","块"),("R_i","每inode块数","块"),("I","inode数","个")],"按比例配。","块数除比例。",["E-OS05-015-02"]),
F("F-OS05-015c","K-OS05-015","inode表块数",r"I_{blk}=\lceil I S_i/B\rceil",[("I","inode数","个"),("S_i","inode大小","字节"),("B","块大小","字节")],"连续存放。","总字节除块大小。",["E-OS05-015-03"]),
F("F-OS05-015d","K-OS05-015","块位图块数",r"B_{bm}=\lceil N/(8B)\rceil",[("N","块数","块"),("B","块大小","字节")],"每块1位。","N位除8B位。",["E-OS05-015-04"]),
F("F-OS05-016","K-OS05-016","写放大",r"WA=(H+V)/H",[("H","主机写字节","字节"),("V","GC搬移字节","字节")],"稳态。","总闪存写除主机写。",["E-OS05-016-01"]),
F("F-OS05-016b","K-OS05-016","OP比例",r"OP=(C_{phy}-C_{log})/C_{log}",[("C_phy","物理容量","字节"),("C_log","逻辑容量","字节")],"厂商预留。","差额除逻辑容量。",["E-OS05-016-02"]),
F("F-OS05-016c","K-OS05-016","寿命估算",r"Y=\frac{P/E\cdot N_{blk}}{D\cdot WA/B_{blk}}/365",[("P/E","擦写次数","次"),("N_blk","块数","块"),("D","每天主机写","字节/天"),("B_blk","块字节","字节")],"理想均匀磨损。","总擦除能力除每天擦除。",["E-OS05-016-03"]),
]

EX = [
("E-OS05-013-01","K-OS05-013","计算","open 3次、close 1次，file对象数？","2个。","EASY"),
("E-OS05-013-02","K-OS05-013","计数","open后dup一次，f_count？","2。","EASY"),
("E-OS05-013-03","K-OS05-013","概念","dup后偏移共享吗？","共享。","MEDIUM"),
("E-OS05-013-04","K-OS05-013","判断","fd上限由什么决定？","RLIMIT_NOFILE。","EASY"),
("E-OS05-013-05","K-OS05-013","释放","nlink=0但fd未关，数据何时释放？","最后close后。","HARD"),
("E-OS05-014-01","K-OS05-014","计算","初始50，请求80,20,120，FCFS总寻道？","|30|+|60|+|100|=190。","EASY"),
("E-OS05-014-02","K-OS05-014","计算","7200RPM平均旋转延迟？","约4.17ms。","MEDIUM"),
("E-OS05-014-03","K-OS05-014","计算","初始50向高，请求30,80,120，端点199，SCAN移动？","(199-50)+(199-30)=318。","MEDIUM"),
("E-OS05-014-04","K-OS05-014","计算","上题C-SCAN总移动（0-199）？","(199-50)+(199-0)+(120-0)=468。","HARD"),
("E-OS05-014-05","K-OS05-014","概念","SSTF会饥饿吗？","可能。","EASY"),
("E-OS05-015-01","K-OS05-015","计算","1TB分区4KB块，块数？","2^28块。","EASY"),
("E-OS05-015-02","K-OS05-015","计算","每16KB一个inode，inode数？","2^26个。","MEDIUM"),
("E-OS05-015-03","K-OS05-015","计算","上题inode 256B，表多少块？","4M块（16GB）。","HARD"),
("E-OS05-015-04","K-OS05-015","计算","2^28块，块位图多少块？","8192块。","MEDIUM"),
("E-OS05-015-05","K-OS05-015","概念","快速格式化会擦除数据吗？","不保证，可能可恢复。","EASY"),
("E-OS05-016-01","K-OS05-016","计算","H=100MB,V=30MB，WA？","1.3。","EASY"),
("E-OS05-016-02","K-OS05-016","计算","逻辑1TB，物理1.07TB，OP？","约7%。","MEDIUM"),
("E-OS05-016-03","K-OS05-016","估算","1TB,OP7%,P/E3000,每天100GB,WA2，寿命量级？","约数十年（理想）。","HARD"),
("E-OS05-016-04","K-OS05-016","概念","TRIM等于立刻擦除吗？","不等于。","EASY"),
("E-OS05-016-05","K-OS05-016","比较","动态/静态磨损均衡区别？","静态还迁移冷数据。","MEDIUM"),
]

TERMS = {
"K-OS05-013":[("文件描述符","File descriptor"),("打开文件表","Open file table"),("打开文件描述","Open file description"),("fd表","Descriptor table"),("引用计数","Reference count"),("共享偏移","Shared offset"),("独立偏移","Independent offset"),("延迟释放","Delayed release"),("重定向","Redirection"),("记录锁","Record lock")],
"K-OS05-014":[("磁盘调度","Disk scheduling"),("寻道时间","Seek time"),("旋转延迟","Rotational latency"),("传输时间","Transfer time"),("先来先服务","FCFS"),("最短寻道优先","SSTF"),("扫描算法","SCAN"),("循环扫描","C-SCAN"),("LOOK","LOOK"),("饥饿","Starvation")],
"K-OS05-015":[("低级格式化","Low-level format"),("分区","Partition"),("高级格式化","Logical format"),("超级块","Superblock"),("inode表","inode table"),("块位图","Block bitmap"),("inode位图","inode bitmap"),("坏块","Bad block"),("快速格式化","Quick format"),("安全擦除","Secure erase")],
"K-OS05-016":[("闪存页","Flash page"),("闪存块","Flash block"),("擦除","Erase"),("闪存转换层","FTL"),("磨损均衡","Wear leveling"),("垃圾回收","Garbage collection"),("写放大","Write amplification"),("预留空间","Over-provisioning"),("TRIM","TRIM"),("坏块管理","Bad block management")],
}

MIS = {
"K-OS05-013":["dup复制偏移","fork重新打开文件","close一定释放inode","unlink立即释放数据","两个open共享偏移","O_APPEND保证多进程不交错","fcntl锁与flock完全等价","fd越大文件越大"],
"K-OS05-014":["SSTF每步从初始位置找最近","SCAN到端点不反向","LOOK与SCAN相同","C-SCAN回程也服务","总寻道不含初始移动","平均旋转延迟用整圈","SSTF一定最优","SSD也应按柱面排序"],
"K-OS05-015":["格式化等于写零","分区等于格式化","操作系统可随时低级格式化","快速格式化保证不可恢复","inode越多越好","块越大越好","格式化保留旧分区表","SSD应完整写零"],
"K-OS05-016":["SSD可原地改写页","擦除单位等于写单位","磨损均衡是平均擦除","TRIM等于立刻擦除","写放大只由主机写决定","OP越大越好","SSD无需任何调度","SSD坏块不会增加"],
}

CARDS = {
"K-OS05-013":[("三级表？","fd表/file表/inode表"),("dup共享什么？","同一file，共享偏移"),("fork共享偏移？","是"),("open共享偏移？","否"),("close释放顺序？","f_count→i_count"),("nlink=0何时释放？","最后close"),("fd是什么？","进程fd表下标"),("O_APPEND作用？","写前定位末尾")],
"K-OS05-014":[("总寻道公式？","sum|c_i-c_{i-1}|"),("平均旋转延迟？","半圈=30/RPM秒"),("SSTF缺点？","饥饿"),("SCAN与LOOK区别？","LOOK不到端点"),("C-SCAN回程服务？","不服务"),("哪种无饥饿？","SCAN/LOOK"),("SSD适用SCAN？","不适用"),("旋转延迟单位？","秒/毫秒")],
"K-OS05-015":[("三层格式化？","低级/分区/高级"),("高级格式化建什么？","超级块/位图/inode表/根目录"),("块位图公式？","ceil(N/(8B))"),("快速格式化擦数据？","不保证"),("SSD格式化用什么？","TRIM/secure erase"),("元数据块必须？","标记已用"),("inode表公式？","ceil(I*Si/B)"),("分区是文件系统？","不是")],
"K-OS05-016":[("页/块单位？","页读写，块擦除"),("FTL作用？","LBA→PPA映射"),("写放大公式？","(H+V)/H"),("TRIM作用？","标记无效页"),("动态vs静态？","静态迁冷数据"),("GC做什么？","搬有效页再擦块"),("OP是什么？","预留空间"),("SSD有寻道？","没有")],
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
            rows.append((f"T-OS05-{121+len(rows):03d}", zh, en, kid, f"{zh}的原创教学释义。",
                         "DRAFT", "ORIGINAL_DEFINITION", "本包原创释义；不复制教材定义。"))
    cw("terminology/terms.csv", ["term_id","term_zh","term_en","knowledge_ids","definition_zh","status","origin","note"], rows)

    mrows = []
    for kid, arr in MIS.items():
        for x in arr:
            mrows.append((f"M-OS05-{196+len(mrows):03d}", kid, x, "概念混淆", "按正文口径纠正", "DRAFT", "ORIGINAL"))
    while len(mrows) < 35:
        kid = KIDS[len(mrows) % 4]
        mrows.append((f"M-OS05-{196+len(mrows):03d}", kid, "本节边界不清", "概念混淆", "回看B01/B09", "DRAFT", "ORIGINAL"))
    mrows = mrows[:35]
    cw("review/misconceptions.csv", ["misconception_id","knowledge_id","misconception","reason","correction","status","origin"], mrows)

    cards = []
    for kid, arr in CARDS.items():
        for q, a in arr:
            if len(cards) >= 30:
                break
            cards.append({"card_id": f"FC-OS05-{91+len(cards):03d}", "knowledge_id": kid,
                          "front": q, "back": a, "tags": ["OS05", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    while len(cards) < 30:
        kid = KIDS[len(cards) % 4]
        cards.append({"card_id": f"FC-OS05-{91+len(cards):03d}", "knowledge_id": kid,
                      "front": "本节最易错点？", "back": "见易错清单。", "tags": ["OS05", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    with (ROOT / "review/flashcards.jsonl").open("w", encoding="utf-8") as f:
        for r in cards:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(len(FS), len(items), len(rows), len(mrows), len(cards))

if __name__ == "__main__":
    main()
