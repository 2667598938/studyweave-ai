# -*- coding: utf-8 -*-
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-DS02-001", "K-DS02-002", "K-DS02-003", "K-DS02-004"]

def cw(rel, h, rows):
    p = ROOT / rel; p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL); w.writerow(h); w.writerows(rows)

kp = [
["K-DS02-001","DS02","数据结构·线性表","1","线性表定义","Linear List Definition","线性表；表长；前驱后继；空表","EASY","B","能给出线性表四条件、区分逻辑结构与存储结构、写出List ADT","K-DS01-004","K-DS02-002;K-DS02-003;K-DS02-004","W08a","DS02-L01","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003","DRAFT","有限、同型、有序、一对一；length与capacity分离；栈队列是受限线性表。","content-assets/w08a/work-b/DS02/lessons/K-DS02-001.md"],
["K-DS02-002","DS02","数据结构·线性表","2","顺序表插入","Sequential List Insertion","顺序表；插入；后移；扩容","MEDIUM","B","能写1-based/0-based插入算法、算移动次数与平均移动次数、处理表满","K-DS02-001;K-DS01-005","K-DS02-003;K-DS02-006","W08a","DS02-L02","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003","DRAFT","m=n-i+1；平均n/2；最坏表头n；按倍数扩容均摊O(1)。","content-assets/w08a/work-b/DS02/lessons/K-DS02-002.md"],
["K-DS02-003","DS02","数据结构·线性表","3","顺序表删除","Sequential List Deletion","顺序表；删除；前移；缩容","MEDIUM","B","能写删除算法、算移动次数、处理空表/越界/删全部x","K-DS02-001;K-DS02-002;K-DS01-005","K-DS02-004;K-DS02-006","W08a","DS02-L02","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003","DRAFT","m=n-i；平均(n-1)/2；最坏表头n-1；删全部x用双指针O(n)。","content-assets/w08a/work-b/DS02/lessons/K-DS02-003.md"],
["K-DS02-004","DS02","数据结构·线性表","4","顺序表查找","Sequential List Search","按位查找；按值查找；二分查找；ASL","MEDIUM","B","能区分按位O(1)/按值O(n)、写二分、算成功/失败ASL","K-DS02-001;K-DS01-005","K-DS02-006;K-DS06-001","W08a","DS02-L02","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003","DRAFT","按位地址公式O(1)；按值成功(n+1)/2、失败n；二分⌈log2(n+1)⌉，前提有序。","content-assets/w08a/work-b/DS02/lessons/K-DS02-004.md"],
]
cw("knowledge/knowledge-points.csv", ["knowledge_id","chapter_id","chapter_title","sequence","formal_name_zh","formal_name_en","aliases","difficulty","layer","learning_objective","prerequisites","successors","batch","syllabus_item","syllabus_scope","syllabus_evidence","source_refs","status","scope_note","content_path"], kp)

pre = [
["E-DS02-P-001","K-DS01-004","K-DS02-001","REQUIRED","EASY","K-DS02-001-B01","算法五性到线性表","DRAFT"],
["E-DS02-P-002","K-DS01-005","K-DS02-002","REQUIRED","MEDIUM","K-DS02-002-B01","复杂度到插入移动","DRAFT"],
["E-DS02-P-003","K-DS01-005","K-DS02-003","REQUIRED","MEDIUM","K-DS02-003-B01","复杂度到删除移动","DRAFT"],
["E-DS02-P-004","K-DS01-005","K-DS02-004","REQUIRED","MEDIUM","K-DS02-004-B01","复杂度到查找ASL","DRAFT"],
["E-DS02-P-005","K-DS02-001","K-DS02-002","REQUIRED","MEDIUM","K-DS02-002-B02","定义到顺序表结构","DRAFT"],
["E-DS02-P-006","K-DS02-001","K-DS02-003","REQUIRED","MEDIUM","K-DS02-003-B02","定义到删除位置","DRAFT"],
["E-DS02-P-007","K-DS02-001","K-DS02-004","REQUIRED","MEDIUM","K-DS02-004-B01","定义到查找","DRAFT"],
["E-DS02-P-008","K-DS02-002","K-DS02-003","REQUIRED","MEDIUM","K-DS02-003-B11","插入删除互逆","DRAFT"],
["E-DS02-P-009","K-DS02-002","K-DS02-004","RECOMMENDED","SOFT","K-DS02-004-B12","插入与查找配合","DRAFT"],
["E-DS02-P-010","K-DS02-003","K-DS02-004","RECOMMENDED","SOFT","K-DS02-004-B12","删除与查找配合","DRAFT"],
["E-DS02-P-011","K-DS02-001","K-DS02-005","RECOMMENDED","SOFT","K-DS02-005-B01","顺序到链式","DRAFT"],
["E-DS02-P-012","K-DS02-002","K-DS02-006","RECOMMENDED","SOFT","K-DS02-006-B01","插入到链表插入","DRAFT"],
["E-DS02-P-013","K-DS02-003","K-DS02-006","RECOMMENDED","SOFT","K-DS02-006-B02","删除到链表删除","DRAFT"],
["E-DS02-P-014","K-DS02-004","K-DS02-011","RECOMMENDED","SOFT","K-DS02-011-B01","查找遍历到逆置","DRAFT"],
["E-DS02-P-015","K-DS02-004","K-DS02-012","RECOMMENDED","SOFT","K-DS02-012-B01","扫描到快慢指针","DRAFT"],
]
cw("relations/prerequisites.csv", ["edge_id","from_id","to_id","strength","difficulty","anchor","reason","status"], pre)

targets = ["K-DS02-005","K-DS02-006","K-DS02-007","K-DS02-010","K-DS02-011","K-DS03-001","K-DS03-004","K-DS04-001","K-DS04-006","K-DS05-001","K-DS06-001","K-DS06-002","K-DS07-001","K-DS01-005","K-OS04-015","K-OS05-005"]
cross = []
for i, t in enumerate(targets):
    cross.append([f"L-DS02-X-{1+i:03d}", KIDS[i % 4], t,
                  "DS02" if t.startswith("K-DS02") else "CROSS",
                  "FORWARD_DEPLOY", "DOWNSTREAM" if i % 2 else "UPSTREAM",
                  f"跨章连接 {t}", f"K-DS02-{1+i%4:03d}-B14",
                  "LESSON_DRAFT_EXISTS" if t.startswith("K-DS02") or t.startswith("K-DS01") else "PLANNED_NOT_PRODUCED", "DRAFT"])
cw("relations/cross-chapter-links.csv", ["link_id","from_id","to_id","chapter","link_type","direction","reason","anchor","target_artifact_state","status"], cross)

src = [
["SRC-001","严蔚敏《数据结构》（C语言版，第2版，目录级）","严蔚敏、吴伟民","2007","清华大学出版社","https://www.tup.com.cn/","目录级已核，正文未核","TEXTBOOK_CATALOG","目录级已核，正文未核；§2.1 p.22、§2.2 p.25、§2.3.1 p.34、§2.3.3 p.40、§2.4 p.43。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-002","2027 408 数据结构大纲（转载件）","佚名转载","2026","网络转载","https://example.invalid/408-ds-2027","转载件目录级已核，非官方原件","SYLLABUS_REPRINT","只给“线性表/顺序表/链表”上位条目，不是官方大纲。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-003","Open Data Structures (in Java), Edition 0.1","Pat Morin","2013","CC BY","https://opendatastructures.org/","目录级已核，§1.1.2 p.2、§2.1 p.16 可旁证","OPEN_TEXTBOOK","List接口与ArrayStack add/remove代价旁证；不覆盖按值查找/二分。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-004","Introduction to Algorithms, 3rd ed.（目录级）","Cormen et al.","2009","MIT Press","https://mitpress.mit.edu/","目录级已核，正文未核","TEXTBOOK_CATALOG","第2章顺序统计/查找旁证；不替代中文教材。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-005","NIST Dictionary of Algorithms and Data Structures","NIST","2024","NIST","https://xlinux.nist.gov/dads/","页面级已核","REFERENCE_GLOSSARY","术语旁证，不替代教材定义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-06-30"],
["SRC-006","MIT 6.006 Introduction to Algorithms（公开课程目录）","MIT OCW","2020","MIT OCW","https://ocw.mit.edu/","目录级已核","OPEN_COURSE","数组/链表/查找教学旁证。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-007","VisuAlgo 数据结构可视化（公开站点目录）","VisuAlgo","2024","公开站点","https://visualgo.net/","目录级已核","OPEN_COURSE","顺序表/链表可视化旁证，不引用具体数值。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-008","OpenDSA 线性表章节（公开教材目录）","OpenDSA","2024","公开站点","https://opendsa-server.cs.vt.edu/","目录级已核","OPEN_TEXTBOOK","线性表/数组/链表教学旁证，不替代教材。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
]
cw("sources/source-references.csv", ["source_id","title","author","year","publisher","url","page_locator_verified","source_type","notes","copy_status","evidence_status","checked_at"], src)

media = []
types = ["ANIMATION","EXPERIMENT","VIDEO","QUESTION_BANK"]
titles = {"ANIMATION":"动画","EXPERIMENT":"实验","VIDEO":"视频脚本","QUESTION_BANK":"题库草案"}
for i in range(20):
    kid = KIDS[i % 4]
    t = types[i % 4]
    media.append([f"MR-DS02-{1+i:03d}", kid, t, f"DS02-{kid[-3:]} {titles[t]}", "DESIGN_ONLY", "Work C",
                  "DESIGN_ONLY", "NOT_RENDERED", "NOT_ACCEPTED",
                  "Work C DS02 预设计；未渲染、未实现、未验收；数值不得伪造。"])
cw("media/teaching-requirements.csv", ["requirement_id","knowledge_id","asset_type","title","status","owner","production_state","render_state","acceptance_state","note"], media)

cols = [("knowledge_points","knowledge_id","TEXT"),("knowledge_points","formal_name_zh","TEXT"),("examples","prompt","TEXT"),("examples","answer","TEXT"),("terms","term_zh","TEXT"),("terms","term_en","TEXT"),("relations","edge_id","TEXT"),("media","requirement_id","TEXT"),("sources","source_id","TEXT"),("review","misconception_id","TEXT"),("review","card_id","TEXT"),("import","batch","TEXT"),("quality","check_id","TEXT"),("knowledge_points","layer","TEXT"),("knowledge_points","status","TEXT"),("examples","difficulty","TEXT"),("terms","status","TEXT"),("relations","strength","TEXT"),("media","asset_type","TEXT"),("sources","evidence_status","TEXT"),("review","origin","TEXT"),("import","source_type","TEXT"),("quality","dimension","TEXT"),("knowledge_points","batch","TEXT"),("examples","source_type","TEXT"),("media","acceptance_state","TEXT")]
maps = []
for i, (t, c, d) in enumerate(cols):
    maps.append([f"MAP-DS02-{1+i:03d}", t, c, d, "CANDIDATE", f"direct:{c}",
                 "CANDIDATE 仅为候选，不得据此宣称可导入；待平台字段确认。", "字段映射候选"])
cw("import/field-mapping.csv", ["mapping_id","target_table","target_column","data_type","status","transform","note","purpose"], maps)

dims = ["内容准确性","编号一致性","来源限定","原创性","格式","边界条件","跨章衔接","术语一致","可检索性"]
check = []
for kid in KIDS:
    for i in range(27):
        check.append([f"EC-DS02-{1+len(check):03d}", kid, f"{kid}-B{i%21+1:02d}",
                      dims[i%9], "SELF_CHECK", "SELF_CHECK", "自检仅格式/结构，非独立审稿。"])
cw("quality/editorial-checklist.csv", ["check_id","knowledge_id","anchor","dimension","method","result","note"], check)

print(len(kp), len(pre), len(cross), len(src), len(media), len(maps), len(check))
