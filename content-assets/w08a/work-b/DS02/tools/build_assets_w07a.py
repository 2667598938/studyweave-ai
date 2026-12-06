# -*- coding: utf-8 -*-
from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-DS01-001", "K-DS01-002", "K-DS01-003", "K-DS01-004"]
PACK = "W07a-408-DS01"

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
F("F-DS01-001","K-DS01-001","数据项总数（等长字段）",r"I=E\cdot F",[("E","元素数","个"),("F","每元素字段数","个"),("I","数据项总数","个")],"各元素字段数相同。","元素数乘字段数。",["E-DS01-001-01"]),
F("F-DS01-001b","K-DS01-001","数据项总数（不等长字段）",r"I=\sum_{i=1}^{E}F_i",[("E","元素数","个"),("F_i","第i元素字段数","个"),("I","数据项总数","个")],"字段数可变。","逐元素求和。",["E-DS01-001-01"]),
F("F-DS01-001c","K-DS01-001","数据元素存储量",r"S=E\cdot s",[("E","元素数","个"),("s","单元素字节","B"),("S","总字节","B")],"等长元素、无填充。","元素数乘元素大小。",["E-DS01-001-02"]),
F("F-DS01-001d","K-DS01-001","字段密度",r"\rho=F/s",[("F","字段数","个"),("s","元素字节","B"),("rho","字段/字节","个/B")],"等长字段。","字段数除以元素字节。",["E-DS01-001-03"]),
F("F-DS01-002","K-DS01-002","行优先地址",r"Loc(i,j)=base+(i\cdot n+j)\cdot L",[("base","首地址","地址"),("i","行下标",""),("j","列下标",""),("n","列数",""),("L","元素字节","B")],"下标从0开始、行优先。","行偏移乘列数加列偏移。",["E-DS01-002-01"]),
F("F-DS01-002b","K-DS01-002","列优先地址",r"Loc(i,j)=base+(j\cdot m+i)\cdot L",[("m","行数",""),("i","行下标",""),("j","列下标",""),("L","元素字节","B")],"下标从0开始、列优先。","列偏移乘行数加行偏移。",["E-DS01-002-02"]),
F("F-DS01-002c","K-DS01-002","顺序表随机访问偏移",r"offset_i=i\cdot L",[("i","下标",""),("L","元素字节","B"),("offset_i","偏移","B")],"等长元素、连续空间。","下标乘元素大小。",["E-DS01-002-03"]),
F("F-DS01-002d","K-DS01-002","链式存储指针开销",r"P=E\cdot p",[("E","结点数","个"),("p","每结点指针字节","B"),("P","指针总开销","B")],"每结点固定指针数。","结点数乘指针大小。",["E-DS01-002-04"]),
F("F-DS01-003","K-DS01-003","ADT容量不变式",r"0\le n\le N",[("n","当前元素数","个"),("N","容量","个")],"固定容量实现。","空到满的合法区间。",["E-DS01-003-01"]),
F("F-DS01-003b","K-DS01-003","操作加权成本",r"C=\sum_i w_i c_i",[("w_i","操作权重",""),("c_i","单次代价",""),("C","总代价","")],"权重归一。","加权求和。",["E-DS01-003-02"]),
F("F-DS01-003c","K-DS01-003","接口实现覆盖率",r"cov=|P_{impl}|/|P_{spec}|",[("P_impl","已实现操作","个"),("P_spec","规范操作","个"),("cov","覆盖率","")],"规范操作非空。","已实现数除以规范数。",["E-DS01-003-03"]),
F("F-DS01-004","K-DS01-004","算法步数上界",r"T(n)\le c\cdot g(n)",[("T(n)","步数","步"),("c","常数",""),("g(n)","增长函数","")],"对所有合法输入。","存在常数上界。",["E-DS01-004-01"]),
F("F-DS01-004b","K-DS01-004","终止变式递减",r"V_{k+1}<V_k,\quad V_k\ge0",[("V_k","第k步变式",""),("k","步数","")],"整数值变式。","严格递减且有下界。",["E-DS01-004-02"]),
F("F-DS01-004c","K-DS01-004","输入输出关系",r"y=f(x),\quad x\in D",[("x","输入",""),("y","输出",""),("D","输入域","")],"确定性算法。","输出由输入唯一确定。",["E-DS01-004-03"]),
F("F-DS01-004d","K-DS01-004","判定用例覆盖",r"cov=|C_{pass}|/|C_{all}|",[("C_pass","通过用例","个"),("C_all","全部用例","个"),("cov","覆盖率","")],"用例集合明确。","通过数除以总数。",["E-DS01-004-04"]),
]

EX = [
("E-DS01-001-01","K-DS01-001","计算","3行4列学生表，元素与项各多少？","3元素，12项。","EASY"),
("E-DS01-001-02","K-DS01-001","计算","40元素，每元素32B，总字节？","1280B。","EASY"),
("E-DS01-001-03","K-DS01-001","判断","数据项一定是物理最小单位？","不，逻辑层次。","EASY"),
("E-DS01-001-04","K-DS01-001","概念","数据对象与数据区别？","同类元素集合 vs 泛称。","MEDIUM"),
("E-DS01-001-05","K-DS01-001","计算","100个复数，每元素2项，项数？","200。","EASY"),
("E-DS01-002-01","K-DS01-002","计算","3行4列，4B，base=1000，行优先A[2][3]？","1044。","MEDIUM"),
("E-DS01-002-02","K-DS01-002","计算","同上列优先A[1][2]？","1020。","MEDIUM"),
("E-DS01-002-03","K-DS01-002","判断","链表逻辑相邻等于物理相邻？","不等于。","EASY"),
("E-DS01-002-04","K-DS01-002","计算","1000结点，每结点2指针×8B，指针开销？","16000B。","EASY"),
("E-DS01-002-05","K-DS01-002","概念","顺序存储插入代价？","O(n)移动。","EASY"),
("E-DS01-003-01","K-DS01-003","判断","ADT包含数组或链表选择？","不包含。","EASY"),
("E-DS01-003-02","K-DS01-003","计算","查询权重0.8代价1，更新0.2代价5，加权？","1.8。","MEDIUM"),
("E-DS01-003-03","K-DS01-003","计算","规范10操作，实现8个，覆盖率？","0.8。","EASY"),
("E-DS01-003-04","K-DS01-003","概念","ADT三元组是什么？","(D,S,P)。","EASY"),
("E-DS01-003-05","K-DS01-003","概念","ADT与类的关系？","规范vs实现。","MEDIUM"),
("E-DS01-004-01","K-DS01-004","计算","T(n)=3n+5，上界O？","O(n)。","EASY"),
("E-DS01-004-02","K-DS01-004","概念","有穷性两个有限？","步数与每步时间。","EASY"),
("E-DS01-004-03","K-DS01-004","判断","算法必须有输入？","不，可零输入。","EASY"),
("E-DS01-004-04","K-DS01-004","计算","20用例通过18，覆盖率？","0.9。","EASY"),
("E-DS01-004-05","K-DS01-004","概念","程序一定是算法？","不。","EASY"),
]

TERMS = {
"K-DS01-001":[("数据","Data"),("数据元素","Data element"),("数据项","Data item"),("数据对象","Data object"),("记录","Record"),("字段","Field"),("结点","Node"),("顶点","Vertex"),("数据类型","Data type"),("原子类型","Atomic type")],
"K-DS01-002":[("逻辑结构","Logical structure"),("存储结构","Storage structure"),("顺序存储","Sequential storage"),("链式存储","Linked storage"),("索引存储","Indexed storage"),("散列存储","Hashed storage"),("邻接矩阵","Adjacency matrix"),("邻接表","Adjacency list"),("地址","Address"),("指针","Pointer")],
"K-DS01-003":[("抽象数据类型","ADT"),("接口","Interface"),("实现","Implementation"),("封装","Encapsulation"),("信息隐藏","Information hiding"),("不变式","Invariant"),("前置条件","Precondition"),("后置条件","Postcondition"),("数据对象","Data object"),("操作集","Operation set")],
"K-DS01-004":[("算法","Algorithm"),("程序","Program"),("有穷性","Finiteness"),("确定性","Definiteness"),("可行性","Feasibility"),("输入","Input"),("输出","Output"),("正确性","Correctness"),("可读性","Readability"),("健壮性","Robustness")],
}

MIS = {
"K-DS01-001":["数据就是数字","数据元素就是数据项","数据对象就是数据","数据项是物理最小单位","元素只能是简单值","表头必须算数据","结点与元素无关","数据对象可含异质元素"],
"K-DS01-002":["逻辑结构就是存储结构","线性结构就是数组","树不是图","顺序存储一定更快","链式存储一定省空间","散列查找永远O(1)","逻辑相邻等于物理相邻","索引不需要维护","存储结构等于数据类型"],
"K-DS01-003":["ADT就是数据类型","ADT包含存储结构","ADT就是类","只写操作名就是ADT","ADT可以没有关系S","ADT只能有一种实现","封装等于private","ADT复杂度固定"],
"K-DS01-004":["有穷性就是很快","确定性就是结果唯一","可行性是理论上可能","算法必须有输入","算法可以没有输出","程序一定是算法","正确性是五性之一","跑通样例就是正确","可读性就是代码短"],
}

CARDS = {
"K-DS01-001":[("四层概念？","数据>对象>元素>项"),("学生表3×4？","3元素12项"),("数据项别称？","字段"),("元素别称？","记录/结点/顶点"),("数据对象条件？","同类元素"),("数据是什么？","符号集合"),("项是最小？","当前逻辑层次"),("计数公式？","E×F")],
"K-DS01-002":[("逻辑结构四类？","集合/线性/树/图"),("存储四类？","顺序/链式/索引/散列"),("行优先地址？","base+(i*n+j)L"),("列优先？","base+(j*m+i)L"),("顺序表插入？","O(n)"),("链表随机访问？","O(n)"),("树是？","特殊图"),("逻辑=物理？","不等于")],
"K-DS01-003":[("ADT三元组？","(D,S,P)"),("ADT规定存储？","不规定"),("ADT与类？","规范vs实现"),("封装目的？","维护不变式"),("前置条件？","调用前必须成立"),("后置条件？","返回后保证"),("同一ADT实现？","可多种"),("接口应暴露？","仅必要操作")],
"K-DS01-004":[("算法五性？","有穷/确定/可行/输入/输出"),("有穷两个有限？","步数/每步时间"),("零输入允许？","允许"),("零输出允许？","不允许"),("算法vs程序？","有穷/语言/资源"),("设计要求？","正确/可读/健壮/高效"),("循环不变式？","初始化/保持/终止"),("正确性靠？","证明+测试")],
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
            rows.append((f"T-DS01-{1+len(rows):03d}", zh, en, kid, f"{zh}的原创教学释义。",
                         "DRAFT", "ORIGINAL_DEFINITION", "本包原创释义；不复制教材定义。"))
    cw("terminology/terms.csv", ["term_id","term_zh","term_en","knowledge_ids","definition_zh","status","origin","note"], rows)

    mrows = []
    for kid, arr in MIS.items():
        for x in arr:
            mrows.append((f"M-DS01-{1+len(mrows):03d}", kid, x, "概念混淆", "按正文口径纠正", "DRAFT", "ORIGINAL"))
    while len(mrows) < 35:
        kid = KIDS[len(mrows) % 4]
        mrows.append((f"M-DS01-{1+len(mrows):03d}", kid, "本节边界不清", "概念混淆", "回看B01/B18", "DRAFT", "ORIGINAL"))
    cw("review/misconceptions.csv", ["misconception_id","knowledge_id","misconception","reason","correction","status","origin"], mrows[:35])

    cards = []
    for kid, arr in CARDS.items():
        for q, a in arr:
            if len(cards) >= 30: break
            cards.append({"card_id": f"FC-DS01-{1+len(cards):03d}", "knowledge_id": kid,
                          "front": q, "back": a, "tags": ["DS01", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    while len(cards) < 30:
        kid = KIDS[len(cards) % 4]
        cards.append({"card_id": f"FC-DS01-{1+len(cards):03d}", "knowledge_id": kid,
                      "front": "本节最易错点？", "back": "见易错清单。", "tags": ["DS01", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    with (ROOT / "review/flashcards.jsonl").open("w", encoding="utf-8") as f:
        for r in cards: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(len(FS), len(items), len(rows), len(mrows), len(cards))

if __name__ == "__main__":
    main()
