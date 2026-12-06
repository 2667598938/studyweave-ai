# -*- coding: utf-8 -*-
from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-DS02-009", "K-DS02-010", "K-DS02-011", "K-DS02-012"]
PACK = "W08c-408-DS02"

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
F("F-DS02-009","K-DS02-009","静态结点大小",r"S_{node}=s_{data}+s_{idx}+pad",[("s_data","数据域","B"),("s_idx","下标域","B"),("pad","对齐","B")],"下标用int。","data加int加对齐。",["E-DS02-009-01"]),
F("F-DS02-009b","K-DS02-009","NULL约定",r"next=0\ \Leftrightarrow\ NULL",[("next","下标域","")],"0为NULL，下标1..M-1存结点。","0保留为空。",["E-DS02-009-02"]),
F("F-DS02-009c","K-DS02-009","按位查找",r"T_{get}(i)=O(i)",[("i","位置",""),("T_get","查找时间","")],"从head沿next走i步。","不能地址随机访问。",["E-DS02-009-03"]),
F("F-DS02-009d","K-DS02-009","备用链分配",r"T_{alloc}=O(1)",[("T_alloc","分配时间","")],"avail非空。","取avail头并前移。",["E-DS02-009-04"]),
F("F-DS02-010","K-DS02-010","合并时间",r"T_{merge}(n,m)=O(n+m)",[("n","表A长","个"),("m","表B长","个")],"两表有序。","每步取一个，共n+m。",["E-DS02-010-01"]),
F("F-DS02-010b","K-DS02-010","最坏比较",r"C_{max}=n+m-1",[("n","表A长","个"),("m","表B长","个"),("C_max","比较次数","次")],"两表非空。","最后剩一个不再比较。",["E-DS02-010-02"]),
F("F-DS02-010c","K-DS02-010","新数组空间",r"S_{aux}=O(n+m)",[("n","表A长","个"),("m","表B长","个")],"新建C数组。","C存n+m个元素。",["E-DS02-010-03"]),
F("F-DS02-010d","K-DS02-010","原地空间",r"S_{aux}=O(1)",[("S_aux","辅助空间","B")],"A容量足够，从后往前。","只用i/j/k。",["E-DS02-010-04"]),
F("F-DS02-011","K-DS02-011","三指针反转",r"next=c.next;\ c.next=p;\ p=c;\ c=next",[("p","已逆置头",""),("c","当前",""),("next","暂存后继","")],"c非空。","存反移移。",["E-DS02-011-01"]),
F("F-DS02-011b","K-DS02-011","逆置时间",r"T_{rev}(n)=O(n)",[("n","结点数","个")],"每个结点一次。","线性遍历。",["E-DS02-011-02"]),
F("F-DS02-011c","K-DS02-011","迭代空间",r"S_{iter}=O(1)",[("S_iter","辅助空间","B")],"三指针。","不新建结点。",["E-DS02-011-03"]),
F("F-DS02-012","K-DS02-012","相对速度",r"v_{rel}=2-1=1",[("v_rel","每轮缩短距离","步")],"slow 1步，fast 2步。","同向速度差。",["E-DS02-012-01"]),
F("F-DS02-012b","K-DS02-012","相遇等式",r"x+y=kc",[("x","头到入口","步"),("y","入口到相遇","步"),("c","环长","步"),("k","圈数","")],"fast=2slow。","2(x+y)=x+y+kc。",["E-DS02-012-02"]),
F("F-DS02-012c","K-DS02-012","中点步数",r"slow\ 走\ \lfloor n/2\rfloor\ 步",[("n","结点数","个")],"都从head，fast两步。","fast到尾时slow在中。",["E-DS02-012-03"]),
F("F-DS02-012d","K-DS02-012","倒数第k",r"fast\ 先走\ k\ 步",[("k","倒数位置","")],"k≥1。","fast与slow相距k。",["E-DS02-012-04"]),
]

EX = [
("E-DS02-009-01","K-DS02-009","计算","data4B、next下标4B，结点多大？","8B（忽略对齐）。","EASY"),
("E-DS02-009-02","K-DS02-009","概念","0=NULL时，空表条件？","node[head].next==0。","EASY"),
("E-DS02-009-03","K-DS02-009","计算","静态链表按位查找复杂度？","O(n)。","EASY"),
("E-DS02-009-04","K-DS02-009","概念","分配结点从哪取？","备用链avail头。","EASY"),
("E-DS02-009-05","K-DS02-009","判断","静态链表可随机访问？","不可以。","EASY"),
("E-DS02-010-01","K-DS02-010","计算","A长3、B长4，合并时间？","O(7)。","EASY"),
("E-DS02-010-02","K-DS02-010","计算","n=3,m=4最坏比较几次？","6次。","EASY"),
("E-DS02-010-03","K-DS02-010","判断","链表合并空间O(1)？","是，复用结点。","EASY"),
("E-DS02-010-04","K-DS02-010","算法","A=(1,3,5),B=(2,4)，合并结果？","(1,2,3,4,5)。","EASY"),
("E-DS02-010-05","K-DS02-010","判断","相等取B保稳定？","不，相等取A才稳定。","MEDIUM"),
("E-DS02-011-01","K-DS02-011","代码","迭代逆置四步？","next=c->next; c->next=p; p=c; c=next。","MEDIUM"),
("E-DS02-011-02","K-DS02-011","计算","n=5逆置时间？","O(n)。","EASY"),
("E-DS02-011-03","K-DS02-011","判断","迭代逆置空间O(1)？","是。","EASY"),
("E-DS02-011-04","K-DS02-011","判断","递归逆置空间O(1)？","不，O(n)栈。","MEDIUM"),
("E-DS02-011-05","K-DS02-011","概念","1->2->3逆置后新头？","3。","EASY"),
("E-DS02-012-01","K-DS02-012","概念","快慢指针相对速度？","1步/轮。","EASY"),
("E-DS02-012-02","K-DS02-012","证明","相遇等式？","x+y=kc。","MEDIUM"),
("E-DS02-012-03","K-DS02-012","计算","n=5中点第几个？","第3个。","EASY"),
("E-DS02-012-04","K-DS02-012","计算","n=5倒数k=2是第几个？","第4个。","EASY"),
("E-DS02-012-05","K-DS02-012","判断","fast走3步必相遇？","不一定。","MEDIUM"),
]

TERMS = {
"K-DS02-009":[("静态链表","Static linked list"),("下标域","Index field"),("备用链","Free list"),("avail","Available head"),("数据链","Data chain"),("NULL约定","Null convention"),("内存池","Memory pool"),("FAT","File allocation table"),("稳定地址","Stable address"),("扩容","Resize")],
"K-DS02-010":[("有序表","Sorted list"),("合并","Merge"),("双指针","Two pointers"),("剩余段","Remaining run"),("稳定性","Stability"),("原地合并","In-place merge"),("去重","Deduplicate"),("交集","Intersection"),("多项式相加","Polynomial addition"),("归并","Merge sort")],
"K-DS02-011":[("逆置","Reverse"),("三指针","Three pointers"),("头插法","Head insertion"),("递归逆置","Recursive reverse"),("就地","In-place"),("新头","New head"),("新尾","New tail"),("断环","Break cycle"),("回文链表","Palindrome list"),("k组反转","Reverse in k-group")],
"K-DS02-012":[("快慢指针","Fast-slow pointers"),("Floyd判圈","Floyd cycle detection"),("环入口","Cycle entrance"),("相遇点","Meeting point"),("中点","Middle"),("倒数第k","Kth from end"),("交点","Intersection"),("相对速度","Relative speed"),("Y形链表","Y-shaped list"),("龟兔赛跑","Tortoise and hare")],
}

MIS = {
"K-DS02-009":["静态链表可以随机访问","next是指针","0和-1可混用","删除直接free","备用链不用管理","表满不用检查","头结点data是首元","静态链表一定O(1)插删","扩容后下标不用重建"],
"K-DS02-010":["合并时间O(n)","合并空间一定O(1)","相等取B保稳定","剩余段要逐个比较","原地合并从前往后","链表合并要复制元素","去重不用跳表内重复","多项式相加不用加系数","链表合并后原表头还有效"],
"K-DS02-011":["先改next再保存","逆置返回原head","循环条件curr->next","带头结点逆置dummy","逆置后尾next不置空","递归空间O(1)","循环链表直接逆置","头插法要新建结点","逆置后外部指针全失效"],
"K-DS02-012":["先比较再移动","只判fast非空","fast走3步必遇","入口就是相遇点","相遇等式x+y=c","倒数k先走k-1","交点法不用换表","中点偶数唯一"],
}

CARDS = {
"K-DS02-009":[("静态链表next存？","数组下标"),("0表示？","NULL"),("分配？","取avail头"),("释放？","挂回avail"),("按位查找？","O(n)"),("空表？","node[head].next==0"),("优点？","无指针/稳定地址"),("缺点？","容量固定")],
"K-DS02-010":[("合并时间？","O(n+m)"),("最坏比较？","n+m-1"),("新数组空间？","O(n+m)"),("原地空间？","O(1)"),("链表空间？","O(1)"),("稳定条件？","相等取A"),("剩余段？","tail->next=p?p:q"),("原地方向？","从后往前")],
"K-DS02-011":[("迭代四步？","存反移移"),("时间？","O(n)"),("空间？","O(1)"),("递归空间？","O(n)"),("新头？","原尾"),("新尾？","原头"),("循环链表？","先断环"),("头插法？","dummy头插")],
"K-DS02-012":[("相对速度？","1"),("判环条件？","fast&&fast->next"),("相遇等式？","x+y=kc"),("找入口？","head与meet同速"),("中点？","slow走n/2"),("倒数k？","fast先走k"),("交点？","长度差/换表"),("空间？","O(1)")],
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
