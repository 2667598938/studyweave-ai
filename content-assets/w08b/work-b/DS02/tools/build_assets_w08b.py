# -*- coding: utf-8 -*-
from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-DS02-005", "K-DS02-006", "K-DS02-007", "K-DS02-008"]
PACK = "W08b-408-DS02"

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
F("F-DS02-005","K-DS02-005","结点大小",r"S_{node}=s_{data}+s_{ptr}+pad",[("s_data","数据域字节","B"),("s_ptr","指针域字节","B"),("pad","对齐填充","B")],"同一类型结点。","两域相加加对齐。",["E-DS02-005-01"]),
F("F-DS02-005b","K-DS02-005","头插次序",r"L=(a_n,\ldots,a_2,a_1)",[("a_i","第i个输入",""),("n","元素数","个")],"逐个头插。","每次插到最前，逆序。",["E-DS02-005-02"]),
F("F-DS02-005c","K-DS02-005","尾插次序",r"L=(a_1,a_2,\ldots,a_n)",[("a_i","第i个输入",""),("n","元素数","个")],"逐个尾插保持 tail。","每次接尾，保序。",["E-DS02-005-03"]),
F("F-DS02-005d","K-DS02-005","构造时间",r"T_{build}(n)=O(n)",[("n","结点数","个")],"每个结点O(1)改链。","n次插入线性累加。",["E-DS02-005-04"]),
F("F-DS02-006","K-DS02-006","后插改链",r"s.next=p.next;\ p.next=s",[("s","新结点",""),("p","已知结点","")],"p非空，s游离。","先接旧后继再改p。",["E-DS02-006-01"]),
F("F-DS02-006b","K-DS02-006","删后继改链",r"q=p.next;\ p.next=q.next",[("q","被删结点",""),("p","前驱","")],"p.next非空。","跨过q再释放。",["E-DS02-006-02"]),
F("F-DS02-006c","K-DS02-006","找前驱代价",r"T_{pred}(n)=O(n)",[("n","表长","个")],"单链表无prev。","从头走到p前驱。",["E-DS02-006-03"]),
F("F-DS02-006d","K-DS02-006","按位置插删",r"T(n)=O(n)+O(1)=O(n)",[("n","表长","个")],"先找第i-1个。","遍历O(n)，改链O(1)。",["E-DS02-006-04"]),
F("F-DS02-007","K-DS02-007","双链表结点",r"S_{node}=s_{data}+2s_{ptr}+pad",[("s_data","数据域","B"),("s_ptr","单指针","B"),("pad","对齐","B")],"prev/next各一。","比单链表多一个指针。",["E-DS02-007-01"]),
F("F-DS02-007b","K-DS02-007","后插四指针",r"s.prev=p;\ s.next=p.next;\ p.next.prev=s;\ p.next=s",[("s","新结点",""),("p","已知结点","")],"p.next存在。","先接外再改内。",["E-DS02-007-02"]),
F("F-DS02-007c","K-DS02-007","删除两指针",r"p.prev.next=p.next;\ p.next.prev=p.prev",[("p","被删结点","")],"p非哨兵。","双向跨过p。",["E-DS02-007-03"]),
F("F-DS02-007d","K-DS02-007","双链表额外指针空间",r"S_{extra}=n\cdot s_{ptr}",[("n","结点数","个"),("s_ptr","单指针字节","B"),("S_extra","额外空间","B")],"每结点多一个prev。","n乘指针大小。",["E-DS02-007-01"]),
F("F-DS02-008","K-DS02-008","闭环条件",r"rear.next=head",[("rear","尾结点",""),("head","首元/头结点","")],"循环单链表。","尾指回头成环。",["E-DS02-008-01"]),
F("F-DS02-008b","K-DS02-008","合并两环",r"p=ra.next;\ ra.next=rb.next;\ rb.next=p",[("ra","表A尾",""),("rb","表B尾",""),("p","A首元","")],"两表均非空。","剪开交叉接。",["E-DS02-008-02"]),
F("F-DS02-008c","K-DS02-008","遍历步数",r"n步回到起点",[("n","结点数","个")],"无断环。","环长n。",["E-DS02-008-03"]),
]

EX = [
("E-DS02-005-01","K-DS02-005","计算","data 4B、next 8B、无对齐，结点多大？","12B。","EASY"),
("E-DS02-005-02","K-DS02-005","判断","头插(1,2,3)得到？","(3,2,1)。","EASY"),
("E-DS02-005-03","K-DS02-005","判断","尾插(1,2,3)得到？","(1,2,3)。","EASY"),
("E-DS02-005-04","K-DS02-005","计算","n=100构造链表时间？","O(n)。","EASY"),
("E-DS02-005-05","K-DS02-005","概念","带头结点空表条件？","L->next==NULL。","EASY"),
("E-DS02-006-01","K-DS02-006","代码","在p后插入s写两行？","s->next=p->next; p->next=s;","EASY"),
("E-DS02-006-02","K-DS02-006","代码","删除p的后继写三行？","q=p->next; p->next=q->next; free(q);","MEDIUM"),
("E-DS02-006-03","K-DS02-006","计算","只给p删除p，O(1)做法前提？","p不是尾结点，用后继覆盖。","MEDIUM"),
("E-DS02-006-04","K-DS02-006","计算","按位置i删除的复杂度？","O(n)。","EASY"),
("E-DS02-006-05","K-DS02-006","判断","单链表有tail时尾删O(1)？","不，O(n)找前驱。","MEDIUM"),
("E-DS02-007-01","K-DS02-007","计算","data4B、两个8B指针，结点多大？","20B（忽略对齐）。","EASY"),
("E-DS02-007-02","K-DS02-007","代码","在p后插入s写四行？","s->prev=p; s->next=p->next; p->next->prev=s; p->next=s;","MEDIUM"),
("E-DS02-007-03","K-DS02-007","代码","删除p写两行？","p->prev->next=p->next; p->next->prev=p->prev;","MEDIUM"),
("E-DS02-007-04","K-DS02-007","判断","双链表删当前O(1)？","是，已知p。","EASY"),
("E-DS02-007-05","K-DS02-007","概念","带头尾哨兵空表条件？","head->next==tail且tail->prev==head。","MEDIUM"),
("E-DS02-008-01","K-DS02-008","概念","循环单链表尾结点next指向？","头结点/首元。","EASY"),
("E-DS02-008-02","K-DS02-008","代码","合并两循环链表写三行？","p=ra->next; ra->next=rb->next; rb->next=p;","MEDIUM"),
("E-DS02-008-03","K-DS02-008","计算","n=5循环链表从任一结点走几步回起点？","5步。","EASY"),
("E-DS02-008-04","K-DS02-008","判断","循环链表遍历可判p->next==NULL？","不可以，会死循环。","EASY"),
("E-DS02-008-05","K-DS02-008","概念","带头结点循环单链表空表条件？","head->next==head。","MEDIUM"),
]

TERMS = {
"K-DS02-005":[("单链表","Singly linked list"),("结点","Node"),("头指针","Head pointer"),("头结点","Dummy head"),("首元结点","First element node"),("尾结点","Tail node"),("头插法","Head insertion"),("尾插法","Tail insertion"),("空表","Empty list"),("自环","Self-loop")],
"K-DS02-006":[("后插","Insert after"),("前插","Insert before"),("前驱","Predecessor"),("后继","Successor"),("删后继","Delete successor"),("删当前","Delete current"),("偷梁换柱","Copy successor trick"),("断链","Broken link"),("悬空指针","Dangling pointer"),("按位置插入","Insert by position")],
"K-DS02-007":[("双链表","Doubly linked list"),("prev指针","Previous pointer"),("next指针","Next pointer"),("哨兵","Sentinel"),("头哨兵","Head sentinel"),("尾哨兵","Tail sentinel"),("四指针","Four-pointer update"),("反向遍历","Reverse traversal"),("不变量","Invariant"),("双端队列","Deque")],
"K-DS02-008":[("循环链表","Circular linked list"),("尾指针","Rear pointer"),("闭环","Cycle closure"),("约瑟夫环","Josephus ring"),("循环双链表","Circular doubly linked list"),("合并","Merge"),("轮转","Rotation"),("死循环","Infinite loop"),("环断","Broken cycle"),("dummy自环","Dummy self-loop")],
}

MIS = {
"K-DS02-005":["头插保持正序","尾插得到逆序","空表条件L->next==NULL（不带头）","头插先改L->next","尾插不维护tail也是O(n)","头结点data是首元","尾结点next不为NULL（单链表）","构造空间O(1)（含链表）","构造后忘记返回头指针"],
"K-DS02-006":["后插先改p->next","删除先free再改链","只给p删p一定O(1)","尾删有tail也O(1)","按位置插入走i步","插入范围1..n","删除范围1..n+1","删除后不用释放","删除后表长不减"],
"K-DS02-007":["双链表插入只改next","双链表删除只改prev","四指针顺序可任意","双链表空表条件与单链表同","有哨兵时哨兵可当元素","双链表一定循环","双链表删当前要O(n)","双链表比单链表省空间","删除单结点哨兵不互指"],
"K-DS02-008":["循环链表尾next为NULL","循环链表可判NULL终止","空表条件与单链表同","头插空表不令s->next=s","合并两环O(n)","尾删有rear也O(1)","循环双链表删除只改next","遍历while(p!=head)先判会漏首元","合并后还遍历原表"],
}

CARDS = {
"K-DS02-005":[("结点组成？","data+next"),("带头结点空表？","L->next==NULL"),("不带头空表？","L==NULL"),("头插次序？","逆序"),("尾插次序？","同序"),("头插两行？","s->next=L->next; L->next=s"),("尾插两行？","tail->next=s; tail=s"),("构造时间？","O(n)")],
"K-DS02-006":[("后插两行？","s->next=p->next; p->next=s"),("删后继三行？","q=p->next; p->next=q->next; free(q)"),("删当前O(1)技巧？","后继覆盖再删后继"),("前提？","p非尾"),("找前驱？","O(n)"),("按位置插？","O(n)找i-1"),("尾删？","O(n)找前驱"),("头插？","O(1)")],
"K-DS02-007":[("双链表结点？","prev+data+next"),("后插四行？","s->prev=p; s->next=p->next; p->next->prev=s; p->next=s"),("删除两行？","p->prev->next=p->next; p->next->prev=p->prev"),("删当前？","O(1)"),("空表双哨兵？","head->next==tail"),("反向遍历？","p=p->prev"),("比单链表多？","一个指针"),("适用？","频繁删当前/前插")],
"K-DS02-008":[("闭环？","rear->next=head"),("空表带头？","head->next==head"),("遍历终止？","回到起点"),("合并三行？","p=ra->next; ra->next=rb->next; rb->next=p"),("头插？","O(1)"),("尾删？","O(n)"),("约瑟夫？","环删除模拟"),("风险？","死循环/环断")],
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
