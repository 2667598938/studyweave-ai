# -*- coding: utf-8 -*-
from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-DS01-005", "K-DS01-006", "K-DS01-007"]
PACK = "W07b-408-DS01"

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
F("F-DS01-005","K-DS01-005","大O上界",r"T(n)\le c\cdot g(n)\ (n\ge n_0)",[("T(n)","时间函数","步"),("g(n)","比较函数",""),("c","常数",""),("n_0","起点","")],"存在c,n0。","渐近上界定义。",["E-DS01-005-01"]),
F("F-DS01-005b","K-DS01-005","Theta紧界",r"c_1g(n)\le T(n)\le c_2g(n)",[("c_1","下界常数",""),("c_2","上界常数",""),("g(n)","比较函数","")],"n足够大。","上下界同阶。",["E-DS01-005-02"]),
F("F-DS01-005c","K-DS01-005","1到n求和",r"\sum_{i=1}^{n}i=\frac{n(n+1)}{2}",[("n","项数","个")],"整数n≥1。","等差求和。",["E-DS01-005-03"]),
F("F-DS01-005d","K-DS01-005","折半次数",r"k=\lceil\log_2 n\rceil",[("n","规模","个"),("k","折半次数","次")],"每次减半到1。","n/2^k≈1。",["E-DS01-005-04"]),
F("F-DS01-005e","K-DS01-005","多项式紧阶",r"3n^2+5n+7=\Theta(n^2)",[("n","规模","个")],"n足够大。","只留最高阶。",["E-DS01-005-05"]),
F("F-DS01-006","K-DS01-006","总空间分解",r"S_{total}=S_{input}+S_{aux}+S_{env}",[("S_input","输入空间","B"),("S_aux","辅助空间","B"),("S_env","环境空间","B")],"忽略环境常数。","三部分相加。",["E-DS01-006-01"]),
F("F-DS01-006b","K-DS01-006","数组复制空间",r"S_{aux}=n\cdot s",[("n","元素数","个"),("s","元素字节","B"),("S_aux","辅助空间","B")],"复制一份数组。","n乘元素大小。",["E-DS01-006-02"]),
F("F-DS01-006c","K-DS01-006","矩阵存储空间",r"S=n\cdot m\cdot s",[("n","行数",""),("m","列数",""),("s","单元字节","B"),("S","空间","B")],"稠密矩阵。","行列乘单元大小。",["E-DS01-006-03"]),
F("F-DS01-006d","K-DS01-006","递归栈空间",r"S_{stack}=d\cdot f",[("d","最大深度","层"),("f","每帧字节","B"),("S_stack","栈空间","B")],"每帧等大。","深度乘帧大小。",["E-DS01-006-04"]),
F("F-DS01-006e","K-DS01-006","邻接表空间",r"S=\Theta(n+m)",[("n","顶点数","个"),("m","边数","条")],"无向图存2m边结点。","顶点表加边结点。",["E-DS01-006-05"]),
F("F-DS01-007","K-DS01-007","线性递归",r"T(n)=T(n-1)+1\Rightarrow\Theta(n)",[("n","规模","")],"T(1)=1。","展开n层。",["E-DS01-007-01"]),
F("F-DS01-007b","K-DS01-007","折半递归",r"T(n)=T(n/2)+1\Rightarrow\Theta(\log n)",[("n","规模","")],"每次减半。","层数log2n。",["E-DS01-007-02"]),
F("F-DS01-007c","K-DS01-007","归并递推",r"T(n)=2T(n/2)+n\Rightarrow\Theta(n\log n)",[("n","规模","")],"n为2的幂。","每层n，共log层。",["E-DS01-007-03"]),
F("F-DS01-007d","K-DS01-007","指数递归",r"T(n)=2T(n-1)+1\Rightarrow\Theta(2^n)",[("n","规模","")],"T(1)=1。","展开得2^n-1。",["E-DS01-007-04"]),
F("F-DS01-007e","K-DS01-007","主定理情形二",r"T(n)=aT(n/b)+f(n),\ f(n)=\Theta(n^{\log_b a})\Rightarrow\Theta(n^{\log_b a}\log n)",[("a","子问题数","个"),("b","规模因子",""),("f(n)","每层代价","")],"a≥1,b>1。","叶子项乘log层。",["E-DS01-007-05"]),
]

EX = [
("E-DS01-005-01","K-DS01-005","判断","3n+5是O(n)吗？","是，取c=4,n0=5。","EASY"),
("E-DS01-005-02","K-DS01-005","判断","n^2+3n是Θ(n^2)吗？","是。","EASY"),
("E-DS01-005-03","K-DS01-005","计算","1+2+...+100？","5050。","EASY"),
("E-DS01-005-04","K-DS01-005","计算","n=1024折半几次？","10次。","EASY"),
("E-DS01-005-05","K-DS01-005","计算","3n^2+5n+7的紧阶？","Θ(n^2)。","EASY"),
("E-DS01-005-06","K-DS01-005","计算","双层n循环复杂度？","O(n^2)。","EASY"),
("E-DS01-005-07","K-DS01-005","计算","外层n内层log n？","O(n log n)。","MEDIUM"),
("E-DS01-006-01","K-DS01-006","概念","空间复杂度通常指？","辅助空间。","EASY"),
("E-DS01-006-02","K-DS01-006","计算","复制n个4B元素，辅助空间？","4n B。","EASY"),
("E-DS01-006-03","K-DS01-006","计算","n×n矩阵每格4B，空间？","4n^2 B。","EASY"),
("E-DS01-006-04","K-DS01-006","计算","递归深度n，每帧32B，栈空间？","32n B。","EASY"),
("E-DS01-006-05","K-DS01-006","计算","n顶点m边无向图邻接表空间？","Θ(n+m)。","MEDIUM"),
("E-DS01-006-06","K-DS01-006","判断","递归斐波那契空间O(2^n)？","不，O(n)。","MEDIUM"),
("E-DS01-007-01","K-DS01-007","计算","T(n)=T(n-1)+1的阶？","O(n)。","EASY"),
("E-DS01-007-02","K-DS01-007","计算","T(n)=T(n/2)+1的阶？","O(log n)。","EASY"),
("E-DS01-007-03","K-DS01-007","计算","T(n)=2T(n/2)+n的阶？","O(n log n)。","MEDIUM"),
("E-DS01-007-04","K-DS01-007","计算","T(n)=2T(n-1)+1的阶？","O(2^n)。","MEDIUM"),
("E-DS01-007-05","K-DS01-007","判断","T(n)=T(n/3)+T(2n/3)+n能直接用主定理？","不能，规模不等。","HARD"),
("E-DS01-007-06","K-DS01-007","计算","归并排序空间？","O(n)（含临时数组）。","MEDIUM"),
("E-DS01-007-07","K-DS01-007","判断","尾递归一定O(1)空间？","不，取决于编译器是否优化。","MEDIUM"),
]

TERMS = {
"K-DS01-005":[("渐近分析","Asymptotic analysis"),("大O","Big-O"),("Omega","Big-Omega"),("Theta","Big-Theta"),("增长阶","Growth order"),("基本操作","Basic operation"),("最坏情况","Worst case"),("平均情况","Average case"),("最好情况","Best case"),("对数","Logarithm"),("多项式","Polynomial"),("指数","Exponential"),("均摊","Amortized")],
"K-DS01-006":[("空间复杂度","Space complexity"),("辅助空间","Auxiliary space"),("输入空间","Input space"),("原地算法","In-place algorithm"),("递归栈","Recursion stack"),("栈深","Stack depth"),("临时数组","Temporary array"),("空间换时间","Space-time tradeoff"),("滚动数组","Rolling array"),("邻接表空间","Adjacency-list space"),("稀疏存储","Sparse storage"),("峰值占用","Peak usage"),("内存限制","Memory limit")],
"K-DS01-007":[("递推式","Recurrence"),("基线条件","Base case"),("展开法","Iteration method"),("递归树","Recursion tree"),("替换法","Substitution method"),("主定理","Master theorem"),("子问题","Subproblem"),("分治","Divide and conquer"),("递归深度","Recursion depth"),("调用次数","Call count"),("几何级数","Geometric series"),("斐波那契","Fibonacci"),("汉诺塔","Tower of Hanoi"),("尾递归","Tail recursion")],
}

MIS = {
"K-DS01-005":["O是精确时间","O是下界","只看循环层数","O(n^2)写成O(n^3)更安全","对数底数不同阶","2^n与3^n同阶","最好情况是默认","平均等于最坏一半","递归次数就是时间","2T(n/2)+n是O(n)","空间算进时间","均摊等于最坏"],
"K-DS01-006":["输入算进辅助空间","递归次数等于空间","原地等于零空间","空间等于时间","只看数组忽略栈","O(n+m)简化成O(n)","最坏空间等于平均","空间一定低于时间","分配等于初始化","压缩没有开销","缓存免费","快速排序总是O(1)栈"],
"K-DS01-007":["递归次数等于时间","递归深度等于时间","斐波那契时间空间同阶","主定理万能","2T(n/2)+n是O(n)","T(n/2)+n是O(nlogn)","快排最坏是平均","归并空间O(logn)","基线可省略","结点数等于每层工作量","主定理情形三无正则条件","栈深等于调用总数"],
}

CARDS = {
"K-DS01-005":[("大O定义？","T≤c·g"),("Theta？","上下界同阶"),("常见阶序？","1<log<n<nlogn<n^2<2^n<n!"),("折半次数？","log2 n"),("双循环？","O(n^2)"),("外层n内层log？","O(nlogn)"),("最坏/平均？","默认最坏"),("2T(n/2)+n？","O(nlogn)"),("O与Θ？","上界vs紧界"),("对数底？","忽略常数")],
"K-DS01-006":[("空间复杂度指？","辅助空间"),("总空间？","输入+辅助+环境"),("递归空间看？","最大栈深"),("原地？","O(1)辅助"),("复制数组？","O(n)"),("矩阵？","O(n^2)"),("邻接表？","O(n+m)"),("斐波那契空间？","O(n)"),("归并空间？","O(n)"),("快排栈？","最坏O(n)")],
"K-DS01-007":[("线性递归？","T(n-1)+1=O(n)"),("折半递归？","T(n/2)+1=O(logn)"),("归并？","2T(n/2)+n=O(nlogn)"),("指数？","2T(n-1)+1=O(2^n)"),("主定理形式？","aT(n/b)+f(n)"),("情形二？","f=Θ(n^log_b a)"),("斐波那契空间？","O(n)"),("汉诺塔时间？","O(2^n)"),("基线作用？","终止递推"),("递归树看？","每层和×层数")],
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
        kid = KIDS[len(mrows) % 3]
        mrows.append((f"M-DS01-{1+len(mrows):03d}", kid, "本节边界不清", "概念混淆", "回看B01/B18", "DRAFT", "ORIGINAL"))
    cw("review/misconceptions.csv", ["misconception_id","knowledge_id","misconception","reason","correction","status","origin"], mrows[:35])

    cards = []
    for kid, arr in CARDS.items():
        for q, a in arr:
            if len(cards) >= 30: break
            cards.append({"card_id": f"FC-DS01-{1+len(cards):03d}", "knowledge_id": kid,
                          "front": q, "back": a, "tags": ["DS01", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    while len(cards) < 30:
        kid = KIDS[len(cards) % 3]
        cards.append({"card_id": f"FC-DS01-{1+len(cards):03d}", "knowledge_id": kid,
                      "front": "本节最易错点？", "back": "见易错清单。", "tags": ["DS01", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    with (ROOT / "review/flashcards.jsonl").open("w", encoding="utf-8") as f:
        for r in cards: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(len(FS), len(items), len(rows), len(mrows), len(cards))

if __name__ == "__main__":
    main()
