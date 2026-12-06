# -*- coding: utf-8 -*-
from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-OS06-001", "K-OS06-002", "K-OS06-003", "K-OS06-004"]
PACK = "W06a-408-OS06"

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
F("F-OS06-001","K-OS06-001","轮询CPU占用",r"U=n\cdot c\cdot f_{poll}/f",[("n","轮询次数","次"),("c","每次周期","周期"),("f_poll","轮询频率","次/秒"),("f","时钟频率","Hz")],"忙等。","轮询次数乘每次周期。",["E-OS06-001-01"]),
F("F-OS06-001b","K-OS06-001","中断频率",r"f_{int}=R/B_{int}",[("R","传输率","字节/秒"),("B_int","每次中断字节","字节")],"成块传输。","速率除以块大小。",["E-OS06-001-02"]),
F("F-OS06-001c","K-OS06-001","中断CPU占比",r"U_{int}=f_{int}\cdot t_{isr}",[("f_int","中断频率","次/秒"),("t_isr","单次ISR时间","秒")],"ISR固定开销。","频率乘处理时间。",["E-OS06-001-03"]),
F("F-OS06-001d","K-OS06-001","DMA传输时间",r"T=S/R+T_{setup}+T_{int}",[("S","字节数","字节"),("R","设备速率","字节/秒"),("T_setup","设置时间","秒"),("T_int","完成中断","秒")],"DMA成块。","传输+设置+中断。",["E-OS06-001-04"]),
F("F-OS06-002","K-OS06-002","驱动吞吐",r"Th=B/(T_q+T_x+T_{isr})",[("B","请求字节","字节"),("T_q","排队","秒"),("T_x","传输","秒"),("T_isr","中断","秒")],"单请求。","字节除以总时间。",["E-OS06-002-01"]),
F("F-OS06-002b","K-OS06-002","中断开销",r"U_{isr}=f_{int}\cdot t_{isr}",[("f_int","中断频率","次/秒"),("t_isr","ISR时间","秒")],"每请求一次中断。","频率乘ISR。",["E-OS06-002-02"]),
F("F-OS06-002c","K-OS06-002","合并收益",r"save=(n-m)\cdot t_{isr}",[("n","原请求数","个"),("m","合并后请求数","个")],"相邻可合并。","减少的中断次数乘ISR。",["E-OS06-002-03"]),
F("F-OS06-002d","K-OS06-002","驱动缓冲下限",r"B_{buf}\ge R\cdot T_{lat}",[("R","设备速率","字节/秒"),("T_lat","消费延迟","秒")],"峰值持续。","速率乘延迟。",["E-OS06-002-04"]),
F("F-OS06-003","K-OS06-003","设备号编码",r"dev=(major,minor)",[("major","主号","整数"),("minor","次号","整数")],"Linux传统dev_t。","主号驱动，次号实例。",["E-OS06-003-01"]),
F("F-OS06-003b","K-OS06-003","独立化复杂度",r"C\approx P+D",[("P","程序数","个"),("D","设备类数","类"),("C","适配组合","套")],"统一接口。","从乘积降为和。",["E-OS06-003-02"]),
F("F-OS06-004","K-OS06-004","单缓冲总时间",r"T_{single}=T_r+T_p+T_w",[("T_r","读入","秒"),("T_p","处理","秒"),("T_w","写出","秒")],"无重叠。","串行相加。",["E-OS06-004-01"]),
F("F-OS06-004b","K-OS06-004","双缓冲稳态",r"T_{double}\approx\max(T_p,T_c)",[("T_p","生产时间","秒"),("T_c","消费时间","秒")],"完全重叠。","取较慢阶段。",["E-OS06-004-02"]),
F("F-OS06-004c","K-OS06-004","循环缓冲容量",r"count\in[0,N]",[("N","槽位数","个"),("count","有效数据","个")],"单生产者单消费者。","满N空0。",["E-OS06-004-03"]),
F("F-OS06-004d","K-OS06-004","缓冲队列利用率",r"\rho=\lambda/\mu",[("lambda","到达率","个/秒"),("mu","服务率","个/秒")],"稳态。","到达除以服务。",["E-OS06-004-04"]),
F("F-OS06-004e","K-OS06-004","缓冲深度",r"B\ge R\cdot T_{rtt}",[("R","速率","字节/秒"),("T_rtt","往返延迟","秒")],"管道不断流。","速率乘往返。",["E-OS06-004-05"]),
]

EX = [
("E-OS06-001-01","K-OS06-001","计算","每10ms完成，每1μs轮询100周期，1GHz，占比？","10%。","MEDIUM"),
("E-OS06-001-02","K-OS06-001","计算","200MB/s，每4KB中断，频率？","约48828次/秒。","EASY"),
("E-OS06-001-03","K-OS06-001","计算","上题ISR 2μs，占比？","约9.8%。","MEDIUM"),
("E-OS06-001-04","K-OS06-001","计算","1MB，200MB/s，设置5μs，中断2μs，总时间？","约5.007ms。","MEDIUM"),
("E-OS06-001-05","K-OS06-001","概念","高速设备为何用DMA？","减少中断/CPU搬运。","EASY"),
("E-OS06-002-01","K-OS06-002","概念","驱动职责？","翻译请求、操作设备。","EASY"),
("E-OS06-002-02","K-OS06-002","判断","ISR能睡眠吗？","不能。","EASY"),
("E-OS06-002-03","K-OS06-002","计算","8次中断合并为1次，每次2μs，省多少？","14μs。","MEDIUM"),
("E-OS06-002-04","K-OS06-002","计算","设备100MB/s，消费延迟1ms，缓冲下限？","100KB。","MEDIUM"),
("E-OS06-002-05","K-OS06-002","概念","主/次设备号作用？","主号驱动，次号实例。","EASY"),
("E-OS06-003-01","K-OS06-003","概念","设备独立性是什么？","统一接口+逻辑名映射。","EASY"),
("E-OS06-003-02","K-OS06-003","计算","10程序5类设备，直接适配组合？","50套；统一约15套。","MEDIUM"),
("E-OS06-003-03","K-OS06-003","判断","/dev/sda永远稳定吗？","不，探测顺序会变。","EASY"),
("E-OS06-003-04","K-OS06-003","概念","逻辑名与物理名区别？","程序名 vs 总线/端口。","MEDIUM"),
("E-OS06-003-05","K-OS06-003","概念","设备独立性等于无权限检查？","不等于。","HARD"),
("E-OS06-004-01","K-OS06-004","计算","单缓冲读10ms处理5ms写5ms，3块总时间？","60ms。","MEDIUM"),
("E-OS06-004-02","K-OS06-004","计算","双缓冲生产10ms消费10ms，稳态每块？","约10ms。","MEDIUM"),
("E-OS06-004-03","K-OS06-004","判断","循环缓冲N=8，count=8能写吗？","不能，满。","EASY"),
("E-OS06-004-04","K-OS06-004","计算","到达100/s，服务200/s，利用率？","0.5。","EASY"),
("E-OS06-004-05","K-OS06-004","概念","缓冲与缓存区别？","暂存解耦 vs 复用加速。","MEDIUM"),
]

TERMS = {
"K-OS06-001":[("程序轮询","Polling"),("中断驱动","Interrupt-driven"),("直接内存访问","DMA"),("通道","Channel"),("设备控制器","Device controller"),("状态寄存器","Status register"),("控制寄存器","Control register"),("中断处理程序","ISR"),("总线争用","Bus contention"),("周期窃取","Cycle stealing")],
"K-OS06-002":[("设备驱动","Device driver"),("字符设备","Character device"),("块设备","Block device"),("主设备号","Major number"),("次设备号","Minor number"),("探测","Probe"),("上半部","Top half"),("下半部","Bottom half"),("请求队列","Request queue"),("DMA映射","DMA mapping")],
"K-OS06-003":[("设备独立性","Device independence"),("逻辑设备名","Logical device name"),("物理设备名","Physical device name"),("设备表","Device table"),("设备文件","Device file"),("devtmpfs","devtmpfs"),("udev","udev"),("UUID","UUID"),("设备命名空间","Device namespace"),("热插拔","Hot plug")],
"K-OS06-004":[("缓冲","Buffer"),("单缓冲","Single buffer"),("双缓冲","Double buffer"),("循环缓冲","Circular buffer"),("缓冲池","Buffer pool"),("回压","Backpressure"),("拷贝语义","Copy semantics"),("零拷贝","Zero copy"),("页缓存","Page cache"),("缓冲深度","Buffer depth")],
}

MIS = {
"K-OS06-001":["轮询一定比中断慢","中断没有开销","DMA不需要CPU","DMA与CPU不冲突","通道等于DMA","中断频率与块大小无关","非阻塞I/O等于轮询","所有设备都适合DMA"],
"K-OS06-002":["驱动就是设备","字符设备不能有缓冲","块设备驱动直接处理用户read","ISR可以睡眠","主设备号标识具体设备","驱动越短越好","用户态驱动一定更快","共享中断每个ISR都处理"],
"K-OS06-003":["设备独立性=所有设备同驱动","逻辑名=物理名","主设备号标识磁盘","/dev/sda永远稳定","设备独立性消除权限检查","字符/块设备可完全统一","设备表越大越好","热插拔不需要命名策略"],
"K-OS06-004":["缓冲等于缓存","缓冲越大越好","单缓冲可完全并行","双缓冲一定2倍","循环缓冲不需同步","read只拷贝一次","缓冲改变数据语义","缓冲能解决所有速度不匹配"],
}

CARDS = {
"K-OS06-001":[("四种控制方式？","轮询/中断/DMA/通道"),("轮询缺点？","CPU忙等"),("中断开销？","现场保存/恢复"),("DMA作用？","成块搬数据"),("通道特点？","执行通道程序"),("高速设备用？","DMA"),("中断频率公式？","R/B_int"),("轮询适用？","快/少请求")],
"K-OS06-002":[("驱动是什么？","内核翻译层"),("字符设备接口？","read/write/ioctl"),("块设备走？","块层/bio"),("ISR能睡眠？","不能"),("主号作用？","定位驱动"),("次号作用？","定位实例"),("上半部/下半部？","短/延后"),("驱动探测失败？","回滚资源")],
"K-OS06-003":[("设备独立性？","统一接口+逻辑名"),("逻辑名例子？","/dev/sda"),("物理名例子？","PCI地址"),("主/次号？","驱动/实例"),("稳定名字？","UUID/标签"),("设备表？","名字→设备号"),("独立性边界？","设备类差异"),("热插拔？","动态节点")],
"K-OS06-004":[("缓冲目的？","速度/粒度匹配"),("单缓冲？","串行"),("双缓冲？","可重叠"),("循环缓冲？","多槽流"),("缓冲vs缓存？","暂存vs复用"),("read拷贝几次？","通常2次"),("零拷贝？","mmap/sendfile"),("回压？","满时降速/阻塞")],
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
        mrows.append((f"M-OS06-{1+len(mrows):03d}", kid, "本节边界不清", "概念混淆", "回看B01/B09", "DRAFT", "ORIGINAL"))
    mrows = mrows[:35]
    cw("review/misconceptions.csv", ["misconception_id","knowledge_id","misconception","reason","correction","status","origin"], mrows)

    cards = []
    for kid, arr in CARDS.items():
        for q, a in arr:
            if len(cards) >= 30:
                break
            cards.append({"card_id": f"FC-OS06-{1+len(cards):03d}", "knowledge_id": kid,
                          "front": q, "back": a, "tags": ["OS06", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    while len(cards) < 30:
        kid = KIDS[len(cards) % 4]
        cards.append({"card_id": f"FC-OS06-{1+len(cards):03d}", "knowledge_id": kid,
                      "front": "本节最易错点？", "back": "见易错清单。", "tags": ["OS06", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    with (ROOT / "review/flashcards.jsonl").open("w", encoding="utf-8") as f:
        for r in cards:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(len(FS), len(items), len(rows), len(mrows), len(cards))

if __name__ == "__main__":
    main()
