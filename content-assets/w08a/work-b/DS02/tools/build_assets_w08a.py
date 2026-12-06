# -*- coding: utf-8 -*-
from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-DS02-001", "K-DS02-002", "K-DS02-003", "K-DS02-004"]
PACK = "W08a-408-DS02"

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
F("F-DS02-001","K-DS02-001","线性表长度与位置",r"L=(a_1,a_2,\ldots,a_n),\quad n\ge 0",[("n","表长","个"),("a_i","第i个元素","")],"n为有限非负整数；i=1..n。","按位置序排列，n即length。",["E-DS02-001-01"]),
F("F-DS02-001b","K-DS02-001","长度容量约束",r"0\le length\le capacity",[("length","当前元素数","个"),("capacity","数组容量","个")],"顺序表实现。","length不能超过capacity。",["E-DS02-001-02"]),
F("F-DS02-001c","K-DS02-001","位置与下标映射",r"pos(a_i)=i,\quad data[i-1]=a_i",[("i","1-based位置",""),("data","0-based数组","")],"1-based位置口径。","位置i对应下标i-1。",["E-DS02-001-03"]),
F("F-DS02-001d","K-DS02-001","相邻关系计数",r"n个元素有n-1对相邻元素",[("n","表长","个")],"n≥1。","除首尾外各有前驱后继。",["E-DS02-001-04"]),
F("F-DS02-002","K-DS02-002","插入移动次数",r"m=n-i+1",[("n","插入前表长","个"),("i","插入位置",""),("m","后移元素数","个")],"1≤i≤n+1。","i之后含原第i个共n-i+1个。",["E-DS02-002-01"]),
F("F-DS02-002b","K-DS02-002","插入平均移动",r"m_{avg}=\frac{n}{2}",[("n","表长","个"),("m_avg","平均移动数","个")],"n+1个位置等概率。","(0+...+n)/(n+1)=n/2。",["E-DS02-002-02"]),
F("F-DS02-002c","K-DS02-002","插入最坏代价",r"T_{worst}(n)=n",[("n","表长","个")],"i=1表头插入。","全部元素后移。",["E-DS02-002-03"]),
F("F-DS02-002d","K-DS02-002","扩容均摊代价",r"T_{amortized}(n)=O(1)",[("n","连续插入次数","次")],"按倍数扩容。","复制总量几何级数O(n)。",["E-DS02-002-04"]),
F("F-DS02-003","K-DS02-003","删除移动次数",r"m=n-i",[("n","删除前表长","个"),("i","删除位置",""),("m","前移元素数","个")],"1≤i≤n。","i之后有n-i个元素。",["E-DS02-003-01"]),
F("F-DS02-003b","K-DS02-003","删除平均移动",r"m_{avg}=\frac{n-1}{2}",[("n","表长","个"),("m_avg","平均移动数","个")],"n个位置等概率。","(0+...+(n-1))/n=(n-1)/2。",["E-DS02-003-02"]),
F("F-DS02-003c","K-DS02-003","删除最坏代价",r"T_{worst}(n)=n-1",[("n","表长","个")],"i=1表头删除。","其余n-1个全部前移。",["E-DS02-003-03"]),
F("F-DS02-004","K-DS02-004","随机访问地址",r"Loc(a_i)=Loc(a_1)+(i-1)\cdot c",[("Loc(a_1)","首元素地址","B"),("c","元素字节","B"),("i","1-based位置",""),("Loc(a_i)","第i个地址","B")],"顺序存储且定长元素。","地址等差。",["E-DS02-004-01"]),
F("F-DS02-004b","K-DS02-004","按值查找平均",r"ASL_{succ}=\frac{n+1}{2}",[("n","表长","个"),("ASL_succ","成功平均比较","次")],"n个位置等概率成功。","1+...+n除以n。",["E-DS02-004-02"]),
F("F-DS02-004c","K-DS02-004","二分最大比较",r"k=\lceil\log_2(n+1)\rceil",[("n","表长","个"),("k","最大比较次数","次")],"有序且可随机访问，mid向下取整。","判定树高度。",["E-DS02-004-03"]),
F("F-DS02-004d","K-DS02-004","二分成功ASL近似",r"ASL_{succ}\approx\log_2(n+1)-1",[("n","表长","个")],"n较大且均匀。","判定树平均层数。",["E-DS02-004-04"]),
]

EX = [
("E-DS02-001-01","K-DS02-001","判断","空表是线性表吗？","是，n=0的线性表，长度0。","EASY"),
("E-DS02-001-02","K-DS02-001","计算","顺序表length=5,capacity=8，还能插几个不扩容？","3个。","EASY"),
("E-DS02-001-03","K-DS02-001","计算","1-based第3个元素对应数组下标？","2。","EASY"),
("E-DS02-001-04","K-DS02-001","计算","n=6的线性表有几对相邻元素？","5对。","EASY"),
("E-DS02-001-05","K-DS02-001","概念","栈和队列是线性表吗？","是受限线性表。","MEDIUM"),
("E-DS02-002-01","K-DS02-002","计算","n=5，i=1插入，移动几次？","5次。","EASY"),
("E-DS02-002-02","K-DS02-002","计算","n=10等概率插入，平均移动几次？","5次。","EASY"),
("E-DS02-002-03","K-DS02-002","计算","n=6，i=7插入，移动几次？","0次。","EASY"),
("E-DS02-002-04","K-DS02-002","判断","按2倍扩容，连续插入均摊O(1)？","是。","MEDIUM"),
("E-DS02-002-05","K-DS02-002","计算","n=5，i=3插入，移动几次？","3次。","EASY"),
("E-DS02-003-01","K-DS02-003","计算","n=5，i=1删除，移动几次？","4次。","EASY"),
("E-DS02-003-02","K-DS02-003","计算","n=10等概率删除，平均移动几次？","4.5次。","MEDIUM"),
("E-DS02-003-03","K-DS02-003","计算","n=5，i=5删除，移动几次？","0次。","EASY"),
("E-DS02-003-04","K-DS02-003","判断","删除后capacity自动减1？","不，除非显式缩容。","MEDIUM"),
("E-DS02-003-05","K-DS02-003","算法","删除全部值为x的元素，复杂度？","O(n)双指针压缩。","MEDIUM"),
("E-DS02-004-01","K-DS02-004","计算","首地址1000，元素4B，第5个元素地址？","1016。","EASY"),
("E-DS02-004-02","K-DS02-004","计算","n=10成功等概率，平均比较几次？","5.5次。","EASY"),
("E-DS02-004-03","K-DS02-004","计算","n=15有序表二分最多几次？","4次。","MEDIUM"),
("E-DS02-004-04","K-DS02-004","计算","顺序表(2,4,6,8)查找8比较几次？","4次。","EASY"),
("E-DS02-004-05","K-DS02-004","判断","无序表可以二分查找？","不可以，必须先有序。","EASY"),
]

TERMS = {
"K-DS02-001":[("线性表","Linear list"),("表长","Length"),("表头","Head"),("表尾","Tail"),("前驱","Predecessor"),("后继","Successor"),("空表","Empty list"),("数据元素","Data element"),("逻辑结构","Logical structure"),("存储结构","Storage structure")],
"K-DS02-002":[("顺序表","Sequential list"),("插入","Insertion"),("后移","Shift right"),("表满","Full"),("扩容","Resize"),("容量","Capacity"),("均摊","Amortized"),("位置","Position"),("下标","Index"),("移动次数","Move count")],
"K-DS02-003":[("删除","Deletion"),("前移","Shift left"),("被删元素","Removed element"),("缩容","Shrink"),("空洞","Hole"),("双指针压缩","Two-pointer compaction"),("按值删除","Delete by value"),("按位删除","Delete by position"),("析构","Destruction"),("长度减一","Decrement length")],
"K-DS02-004":[("按位查找","Get by index"),("按值查找","Locate by value"),("随机访问","Random access"),("顺序查找","Sequential search"),("二分查找","Binary search"),("平均查找长度","ASL"),("判定树","Decision tree"),("有序表","Sorted list"),("比较次数","Comparison count"),("查找失败","Search failure")],
}

MIS = {
"K-DS02-001":["线性表必须连续存储","线性表就是数组","栈不是线性表","队列不是线性表","线性表必须有序","长度等于容量","空表不是线性表","前驱后继按值大小","线性表元素可不同型"],
"K-DS02-002":["插入从前往后移","插入范围1..n","表尾插入移动n次","插入平均移动n次","扩容后capacity不变","均摊O(1)等于每次O(1)","插入不用检查表满","空表不能插入","插入后length不变"],
"K-DS02-003":["删除范围1..n+1","删除从后往前移","先减length再循环","删除中间返回末位","删除后capacity减1","删除平均移动n次","空表可删除","按值删全部边遍历边删","删除不用length--"],
"K-DS02-004":["按值查找O(1)","按位查找O(n)","无序表可二分","二分循环low<high","未找到返回0与-1随意","成功平均n次","失败比较1次","查找最大值初始化为0","有序表只能二分不能顺序","ASL就是最坏比较","按位查找也要扫描"],
}

CARDS = {
"K-DS02-001":[("线性表四条件？","有限、同型、有序、一对一"),("表长？","元素个数n"),("空表？","n=0"),("前驱后继？","直接相邻"),("逻辑vs存储？","逻辑结构vs实现"),("线性表含栈队列？","是受限线性表"),("length与capacity？","元素数vs容量"),("位置与下标？","i与i-1")],
"K-DS02-002":[("插入移动公式？","m=n-i+1"),("平均移动？","n/2"),("最好插入？","表尾0次"),("最坏插入？","表头n次"),("扩容均摊？","O(1)"),("循环方向？","从后往前"),("合法i？","1..n+1"),("表满处理？","扩容或报错")],
"K-DS02-003":[("删除移动公式？","m=n-i"),("平均移动？","(n-1)/2"),("最好删除？","表尾0次"),("最坏删除？","表头n-1次"),("循环方向？","从前往后"),("合法i？","1..n"),("删全部x？","双指针O(n)"),("capacity变？","不变除非缩容")],
"K-DS02-004":[("按位查找？","O(1)地址公式"),("按值查找？","O(n)扫描"),("成功ASL？","(n+1)/2"),("失败比较？","n次"),("二分前提？","有序+随机访问"),("二分最大？","⌈log2(n+1)⌉"),("地址公式？","base+(i-1)c"),("无序二分？","不可以")],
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
            rows.append((f"T-DS02-{1+len(rows):03d}", zh, en, kid, f"{zh}的原创教学释义。",
                         "DRAFT", "ORIGINAL_DEFINITION", "本包原创释义；不复制教材定义。"))
    cw("terminology/terms.csv", ["term_id","term_zh","term_en","knowledge_ids","definition_zh","status","origin","note"], rows)

    mrows = []
    for kid, arr in MIS.items():
        for x in arr:
            mrows.append((f"M-DS02-{1+len(mrows):03d}", kid, x, "概念混淆", "按正文口径纠正", "DRAFT", "ORIGINAL"))
    while len(mrows) < 35:
        kid = KIDS[len(mrows) % 4]
        mrows.append((f"M-DS02-{1+len(mrows):03d}", kid, "本节边界不清", "概念混淆", "回看B01/B18", "DRAFT", "ORIGINAL"))
    cw("review/misconceptions.csv", ["misconception_id","knowledge_id","misconception","reason","correction","status","origin"], mrows[:35])

    cards = []
    for kid, arr in CARDS.items():
        for q, a in arr:
            if len(cards) >= 30: break
            cards.append({"card_id": f"FC-DS02-{1+len(cards):03d}", "knowledge_id": kid,
                          "front": q, "back": a, "tags": ["DS02", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    while len(cards) < 30:
        kid = KIDS[len(cards) % 4]
        cards.append({"card_id": f"FC-DS02-{1+len(cards):03d}", "knowledge_id": kid,
                      "front": "本节最易错点？", "back": "见易错清单。", "tags": ["DS02", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    with (ROOT / "review/flashcards.jsonl").open("w", encoding="utf-8") as f:
        for r in cards: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(len(FS), len(items), len(rows), len(mrows), len(cards))

if __name__ == "__main__":
    main()
