# -*- coding: utf-8 -*-
from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-OS05-009", "K-OS05-010", "K-OS05-011", "K-OS05-012"]
PACK = "W05c-408-OS05"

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
F("F-OS05-009","K-OS05-009","位图字节数",r"bytes=\lceil N/8\rceil",[("N","磁盘块总数","块"),("bytes","位图字节","字节")],"块号0起始；每块1位。","N位除以8向上取整。",["E-OS05-009-01"]),
F("F-OS05-009b","K-OS05-009","位图定位",r"word=\lfloor b/W\rfloor,\ bit=b\bmod W",[("b","块号","整数"),("W","字长","位"),("word","字号","整数"),("bit","位号","整数")],"W为机器字位数。","块号按W分组。",["E-OS05-009-02"]),
F("F-OS05-009c","K-OS05-009","成组链接可用块",r"usable=S-1",[("S","每组块数","块"),("usable","可分配块","块")],"每组第一块存下一组表。","组长块不可同时作数据。",["E-OS05-009-03"]),
F("F-OS05-009d","K-OS05-009","计数法元数据",r"meta=2r",[("r","连续空闲段数","段"),("meta","整数字段数","个")],"每段记首块与长度。","每段两个整数。",["E-OS05-009-04"]),
F("F-OS05-010","K-OS05-010","块组数量",r"G=\lceil N/N_g\rceil",[("N","总块数","块"),("N_g","每组块数","块"),("G","组数","组")],"块号0起始。","每组覆盖N_g块，向上取整。",["E-OS05-010-01"]),
F("F-OS05-010b","K-OS05-010","inode表块数",r"I_{blk}=\lceil I_g S_i/B\rceil",[("I_g","每组inode数","个"),("S_i","inode大小","字节"),("B","块大小","字节"),("I_blk","inode表块数","块")],"inode表连续存放。","总字节除以块大小向上取整。",["E-OS05-010-02"]),
F("F-OS05-010c","K-OS05-010","路径解析I/O上界",r"I\le d_{dir}+d_{inode}",[("d_dir","未命中目录块数","次"),("d_inode","inode读取数","次")],"无dcache、无inode缓存。","每级目录块与inode各一次。",["E-OS05-010-03"]),
F("F-OS05-010d","K-OS05-010","每组元数据块",r"M=1+1+1+I_{blk}",[("M","元数据块数","块"),("I_blk","inode表块数","块")],"超级块/描述符、块位图、inode位图各1块。","三项固定加inode表。",["E-OS05-010-04"]),
F("F-OS05-011","K-OS05-011","VFS对象引用平衡",r"\Delta rc=+1\ \text{or}\ -1,\ \sum=0",[("rc","引用计数","次")],"每次get必须配对put。","生命周期由引用计数管理。",["E-OS05-011-01"]),
F("F-OS05-011b","K-OS05-011","dcache命中率",r"h=H/(H+M)",[("H","命中次数","次"),("M","未命中次数","次"),("h","命中率","0..1")],"统计窗口内。","命中数除以总查找数。",["E-OS05-011-02"]),
F("F-OS05-011c","K-OS05-011","VFS调用链",r"C=1+1+k",[("k","具体FS子调用数","次"),("C","总调用层数","层")],"系统调用到具体FS。","VFS加系统调用入口各一层。",["E-OS05-011-03"]),
F("F-OS05-012","K-OS05-012","挂载树节点",r"nodes=M,\ edges=M-1",[("M","mount实例数","个")],"单根命名空间。","每个子mount一条父边。",["E-OS05-012-01"]),
F("F-OS05-012b","K-OS05-012","挂载跨越次数",r"cross\le k",[("k","路径经过的挂载点数","个")],"每挂载点最多切换一次。","跨越是内存操作。",["E-OS05-012-02"]),
F("F-OS05-012c","K-OS05-012","卸载忙条件",r"busy=open+cwd+mmap+child>0",[("open","打开文件引用","个"),("cwd","当前目录引用","个"),("mmap","映射引用","个"),("child","子挂载数","个")],"普通umount。","任一项非零即EBUSY。",["E-OS05-012-03"]),
F("F-OS05-012d","K-OS05-012","绑定挂载引用",r"bind\to(superblock,dentry)",[("superblock","共享超级块","对象"),("dentry","源dentry","对象")],"bind mount复用已有对象。","不创建新superblock。",["E-OS05-012-04"]),
]

EX = [
("E-OS05-009-01","K-OS05-009","计算","1TB磁盘，4KB块，位图多少字节？","32MB。","MEDIUM"),
("E-OS05-009-02","K-OS05-009","计算","W=64，块号100000的字号与位号？","字号1562，位号32。","EASY"),
("E-OS05-009-03","K-OS05-009","计算","每组100块，成组链接可分配多少块？","99块。","EASY"),
("E-OS05-009-04","K-OS05-009","概念","计数法两段[2000,2999]、[5000,5199]共多少空闲块？","1200块。","MEDIUM"),
("E-OS05-009-05","K-OS05-009","判断","位图说空闲但inode占用，信谁？","以扫描/inode为准，需fsck。","HARD"),
("E-OS05-010-01","K-OS05-010","计算","2^28块，每组32768块，几组？","8192组。","EASY"),
("E-OS05-010-02","K-OS05-010","计算","每组8192 inode，256B/个，4KB块，inode表几块？","512块。","MEDIUM"),
("E-OS05-010-03","K-OS05-010","计算","路径4级全未命中，至少几次目录块I/O？","4次。","EASY"),
("E-OS05-010-04","K-OS05-010","计算","上述参数每组元数据约几块？","514块。","MEDIUM"),
("E-OS05-010-05","K-OS05-010","概念","write返回成功等于落盘吗？","不等于，需fsync。","EASY"),
("E-OS05-011-01","K-OS05-011","概念","VFS四类对象？","superblock/inode/dentry/file。","EASY"),
("E-OS05-011-02","K-OS05-011","计算","1000次查找命中900次，命中率？","90%。","EASY"),
("E-OS05-011-03","K-OS05-011","概念","dup后fd偏移共享吗？","共享。","MEDIUM"),
("E-OS05-011-04","K-OS05-011","辨析","dentry与inode区别？","名字缓存 vs 元数据本体。","MEDIUM"),
("E-OS05-011-05","K-OS05-011","概念","negative dentry作用？","缓存不存在的名字。","HARD"),
("E-OS05-012-01","K-OS05-012","计算","3个mount，树几条父子边？","2条。","EASY"),
("E-OS05-012-02","K-OS05-012","概念","路径经2个挂载点，最多几次切换？","2次。","EASY"),
("E-OS05-012-03","K-OS05-012","判断","cwd在挂载点，umount成功吗？","不成功，EBUSY。","MEDIUM"),
("E-OS05-012-04","K-OS05-012","概念","bind mount创建新superblock吗？","不创建。","MEDIUM"),
("E-OS05-012-05","K-OS05-012","概念","挂载会复制文件吗？","不会。","EASY"),
]

TERMS = {
"K-OS05-009":[("空闲空间管理","Free space management"),("位图","Bitmap"),("空闲链表","Free list"),("成组链接","Grouped linking"),("计数法","Counting method"),("块号","Block number"),("字号","Word index"),("位号","Bit index"),("块泄漏","Block leak"),("一致性","Consistency")],
"K-OS05-010":[("文件系统层次","File system layers"),("超级块","Superblock"),("inode表","inode table"),("块组","Block group"),("组描述符","Group descriptor"),("页缓存","Page cache"),("缓冲区缓存","Buffer cache"),("块设备层","Block layer"),("延迟写","Delayed write"),("局部性","Locality")],
"K-OS05-011":[("虚拟文件系统","Virtual File System"),("VFS对象","VFS object"),("超级块对象","Superblock object"),("inode对象","inode object"),("目录项缓存","Dentry cache"),("文件对象","File object"),("操作表","Operations table"),("路径解析","Path resolution"),("负目录项","Negative dentry"),("引用计数","Reference count")],
"K-OS05-012":[("挂载","Mount"),("挂载点","Mount point"),("挂载表","Mount table"),("挂载命名空间","Mount namespace"),("绑定挂载","Bind mount"),("卸载","Unmount"),("跟随挂载","Follow mount"),("挂载传播","Mount propagation"),("根dentry","Root dentry"),("忙引用","Busy reference")],
}

MIS = {
"K-OS05-009":["位图每块占1字节","块号等于位号","成组链接每组S块可分配S块","空闲链表可O(1)取第k块","计数法可跨段连续分配","计数为0一定没有空闲块","回收只改位图不改计数","删除文件等于清零数据"],
"K-OS05-010":["VFS就是ext4","超级块只存磁盘大小","inode表就是数据区","write返回即落盘","块设备层就是驱动","块组只影响容量","路径每级只读一次磁盘","分层越多越好"],
"K-OS05-011":["VFS是一种文件系统格式","dentry就是inode","file对象就是inode","dup会复制偏移","dcache只缓存存在的名字","VFS自动支持所有操作","卸载只删挂载点","路径每级必读磁盘"],
"K-OS05-012":["挂载会复制文件","挂载会删除挂载点原内容","挂载点可以是普通文件","一个文件系统只能挂载一次","umount失败是内核bug","容器内挂载一定不影响宿主","挂载会格式化磁盘","跨挂载点解析要多读父目录"],
}

CARDS = {
"K-OS05-009":[("位图字节公式？","ceil(N/8)"),("块号b的字号位号？","floor(b/W), b mod W"),("成组链接可用块？","S-1"),("计数法每段几个整数？","2个"),("位图1位代表什么？","1个磁盘块"),("空闲链表随机访问？","O(k)"),("计数为0代表真满？","不一定，可能计数错误")],
"K-OS05-010":[("VFS与ext4区别？","抽象层 vs 具体FS"),("超级块存什么？","块大小/根inode/位图位置等"),("inode表存什么？","定长inode记录数组"),("块组作用？","局部性与元数据管理"),("write默认落盘？","否，延迟写"),("块层职责？","请求合并与调度"),("路径I/O上界？","目录块+inode各d次")],
"K-OS05-011":[("VFS四对象？","superblock/inode/dentry/file"),("dentry是什么？","名字到inode的缓存"),("file是什么？","打开实例，存偏移"),("dup共享偏移？","是，共享file"),("open共享偏移？","否，新file"),("negative dentry？","缓存不存在的名字"),("VFS是具体FS吗？","不是，是抽象层"),("卸载忙原因？","打开文件/cwd/mmap/子挂载")],
"K-OS05-012":[("挂载做什么？","子FS根接到挂载点"),("挂载点原内容？","被覆盖但不删除"),("路径跨挂载点？","切换mount与dentry"),("bind mount新superblock？","不创建"),("umount EBUSY原因？","仍有引用"),("mount namespace？","隔离挂载视图"),("chroot隔离挂载树？","不隔离"),("挂载会复制文件？","不会")],
}

def main():
    # formulas
    jw("formula/formulas.json", {"schema": "sw.formulas.v1", "pack_id": PACK, "formulas": FS})

    # examples
    items = []
    for eid, kid, kind, prompt, ans, diff in EX:
        items.append({"example_id": eid, "knowledge_id": kid, "title": f"{kid} {kind}例题",
                      "prompt": prompt, "answer": ans, "solution_steps": [ans],
                      "difficulty": diff, "source_type": "ORIGINAL",
                      "source_note": "本包原创教学例题，不是真题；未取自任何教材/试卷原文。",
                      "formula_refs": [], "layer": "E", "status": "DRAFT"})
    jw("examples/examples.json", {"schema": "sw.examples.v1", "pack_id": PACK, "items": items})

    # terms
    rows = []
    for kid, arr in TERMS.items():
        for zh, en in arr:
            rows.append((f"T-OS05-{81+len(rows):03d}", zh, en, kid, f"{zh}的原创教学释义。",
                         "DRAFT", "ORIGINAL_DEFINITION", "本包原创释义；不复制教材定义。"))
    cw("terminology/terms.csv", ["term_id","term_zh","term_en","knowledge_ids","definition_zh","status","origin","note"], rows)

    # misconceptions: 35 total, 8/9 per kid
    mrows = []
    for kid, arr in MIS.items():
        for x in arr:
            mrows.append((f"M-OS05-{161+len(mrows):03d}", kid, x, "概念混淆", "按正文口径纠正", "DRAFT", "ORIGINAL"))
    while len(mrows) < 35:
        kid = KIDS[len(mrows) % 4]
        mrows.append((f"M-OS05-{161+len(mrows):03d}", kid, "本节边界不清", "概念混淆", "回看B01/B09", "DRAFT", "ORIGINAL"))
    mrows = mrows[:35]
    cw("review/misconceptions.csv", ["misconception_id","knowledge_id","misconception","reason","correction","status","origin"], mrows)

    # flashcards: 30
    cards = []
    for kid, arr in CARDS.items():
        for q, a in arr:
            if len(cards) >= 30:
                break
            cards.append({"card_id": f"FC-OS05-{61+len(cards):03d}", "knowledge_id": kid,
                          "front": q, "back": a, "tags": ["OS05", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    while len(cards) < 30:
        kid = KIDS[len(cards) % 4]
        cards.append({"card_id": f"FC-OS05-{61+len(cards):03d}", "knowledge_id": kid,
                      "front": "本节最易错点？", "back": "见易错清单。", "tags": ["OS05", kid], "status": "DRAFT", "origin": "ORIGINAL"})
    with (ROOT / "review/flashcards.jsonl").open("w", encoding="utf-8") as f:
        for r in cards:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    print(len(FS), len(items), len(rows), len(mrows), len(cards))

if __name__ == "__main__":
    main()
