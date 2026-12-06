# -*- coding: utf-8 -*-
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-DS02-005", "K-DS02-006", "K-DS02-007", "K-DS02-008"]

def cw(rel, h, rows):
    p = ROOT / rel; p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL); w.writerow(h); w.writerows(rows)

kp = [
["K-DS02-005","DS02","数据结构·线性表","5","单链表构造","Singly Linked List Construction","单链表；结点；头插；尾插；头结点","MEDIUM","B","能定义结点、写头插/尾插构造、处理空表与尾指针","K-DS02-001;K-DS02-002;K-DS01-005","K-DS02-006;K-DS02-007","W08b","DS02-L03","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003","DRAFT","头插逆序、尾插同序；构造O(n)；带头结点统一边界。","content-assets/w08b/work-b/DS02/lessons/K-DS02-005.md"],
["K-DS02-006","DS02","数据结构·线性表","6","单链表插入删除","Singly Linked List Insert/Delete","后插；前插；删后继；删当前；前驱","HARD","B","能写后插/删后继O(1)、说明前插/删当前为何O(n)，处理头尾边界","K-DS02-005;K-DS02-002;K-DS02-003","K-DS02-007;K-DS02-011","W08b","DS02-L03","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003","DRAFT","后插/删后继O(1)；前插/删当前需前驱O(n)；尾删O(n)。","content-assets/w08b/work-b/DS02/lessons/K-DS02-006.md"],
["K-DS02-007","DS02","数据结构·线性表","7","双链表","Doubly Linked List","双链表；prev；next；哨兵；四指针","MEDIUM","B","能写双链表四指针插入/两行删除、维护两条不变量、处理哨兵边界","K-DS02-005;K-DS02-006","K-DS02-008;K-DS02-011","W08b","DS02-L03","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003","DRAFT","已知p插/删O(1)；每结点多一个指针；哨兵消除端点特判。","content-assets/w08b/work-b/DS02/lessons/K-DS02-007.md"],
["K-DS02-008","DS02","数据结构·线性表","8","循环链表","Circular Linked List","循环链表；尾指针；闭环；约瑟夫环","MEDIUM","B","能写闭环/遍历终止、头插尾插头删、O(1)合并两环、处理空表/单结点","K-DS02-005;K-DS02-006;K-DS02-007","K-DS02-009;K-DS02-010","W08b","DS02-L03","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001","DRAFT","尾next指回头；遍历回到起点；有rear合并O(1)；尾删O(n)。","content-assets/w08b/work-b/DS02/lessons/K-DS02-008.md"],
]
cw("knowledge/knowledge-points.csv", ["knowledge_id","chapter_id","chapter_title","sequence","formal_name_zh","formal_name_en","aliases","difficulty","layer","learning_objective","prerequisites","successors","batch","syllabus_item","syllabus_scope","syllabus_evidence","source_refs","status","scope_note","content_path"], kp)

pre = [
["E-DS02-P-016","K-DS02-002","K-DS02-005","REQUIRED","MEDIUM","K-DS02-005-B02","顺序表到链式结点","DRAFT"],
["E-DS02-P-017","K-DS02-003","K-DS02-005","RECOMMENDED","SOFT","K-DS02-005-B04","删除边界到链表","DRAFT"],
["E-DS02-P-018","K-DS02-005","K-DS02-006","REQUIRED","MEDIUM","K-DS02-006-B02","构造到插删","DRAFT"],
["E-DS02-P-019","K-DS02-005","K-DS02-007","REQUIRED","MEDIUM","K-DS02-007-B02","单结点到双结点","DRAFT"],
["E-DS02-P-020","K-DS02-006","K-DS02-007","REQUIRED","MEDIUM","K-DS02-007-B03","找前驱痛点","DRAFT"],
["E-DS02-P-021","K-DS02-005","K-DS02-008","REQUIRED","MEDIUM","K-DS02-008-B02","单链表到闭环","DRAFT"],
["E-DS02-P-022","K-DS02-006","K-DS02-008","RECOMMENDED","SOFT","K-DS02-008-B05","头插尾插到环","DRAFT"],
["E-DS02-P-023","K-DS02-007","K-DS02-008","RECOMMENDED","SOFT","K-DS02-008-B09","双链表到循环双链表","DRAFT"],
["E-DS02-P-024","K-DS02-005","K-DS02-009","RECOMMENDED","SOFT","K-DS02-009-B01","结点数组模拟","DRAFT"],
["E-DS02-P-025","K-DS02-008","K-DS02-010","RECOMMENDED","SOFT","K-DS02-010-B01","环合并到有序合并","DRAFT"],
["E-DS02-P-026","K-DS02-006","K-DS02-011","RECOMMENDED","SOFT","K-DS02-011-B01","改链到逆置","DRAFT"],
["E-DS02-P-027","K-DS02-008","K-DS02-012","RECOMMENDED","SOFT","K-DS02-012-B01","环检测","DRAFT"],
["E-DS02-P-028","K-DS02-005","K-DS03-004","RECOMMENDED","SOFT","K-DS03-004-B01","链栈","DRAFT"],
["E-DS02-P-029","K-DS02-006","K-DS05-001","RECOMMENDED","SOFT","K-DS05-001-B01","邻接表边链","DRAFT"],
["E-DS02-P-030","K-DS02-007","K-DS07-001","RECOMMENDED","SOFT","K-DS07-001-B01","双链表插入排序","DRAFT"],
]
cw("relations/prerequisites.csv", ["edge_id","from_id","to_id","strength","difficulty","anchor","reason","status"], pre)

targets = ["K-DS02-009","K-DS02-010","K-DS02-011","K-DS02-012","K-DS03-004","K-DS03-005","K-DS04-001","K-DS04-003","K-DS05-001","K-DS05-002","K-DS06-001","K-DS07-001","K-DS07-002","K-DS02-001","K-OS03-004","K-OS05-003"]
cross = []
for i, t in enumerate(targets):
    cross.append([f"L-DS02-X-{17+i:03d}", KIDS[i % 4], t,
                  "DS02" if t.startswith("K-DS02") else "CROSS",
                  "FORWARD_DEPLOY", "DOWNSTREAM" if i % 2 else "UPSTREAM",
                  f"跨章连接 {t}", f"K-DS02-{5+i%4:03d}-B14",
                  "LESSON_DRAFT_EXISTS" if t in {"K-DS02-001","K-DS02-002","K-DS02-003","K-DS02-004","K-DS02-005","K-DS02-006","K-DS02-007","K-DS02-008"} else "PLANNED_NOT_PRODUCED", "DRAFT"])
cw("relations/cross-chapter-links.csv", ["link_id","from_id","to_id","chapter","link_type","direction","reason","anchor","target_artifact_state","status"], cross)

src = [
["SRC-001","严蔚敏《数据结构》（C语言版，第2版，目录级）","严蔚敏、吴伟民","2007","清华大学出版社","https://www.tup.com.cn/","目录级已核，正文未核","TEXTBOOK_CATALOG","目录级已核，正文未核；§2.3.1 p.34、§2.3.2 p.39、§2.3.3 p.40。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-002","2027 408 数据结构大纲（转载件）","佚名转载","2026","网络转载","https://example.invalid/408-ds-2027","转载件目录级已核，非官方原件","SYLLABUS_REPRINT","只给“链表/线性表应用”上位条目，不是官方大纲。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-003","Open Data Structures (in Java), Edition 0.1","Pat Morin","2013","CC BY","https://opendatastructures.org/","目录级已核，§3.1 p.43、§3.2 p.46 可旁证","OPEN_TEXTBOOK","SLList/DLList 结构旁证；不覆盖循环链表、任意位置插删全部情形。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-004","Introduction to Algorithms, 3rd ed.（目录级）","Cormen et al.","2009","MIT Press","https://mitpress.mit.edu/","目录级已核，正文未核","TEXTBOOK_CATALOG","第10章链表/指针实现旁证；不替代中文教材。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-005","NIST Dictionary of Algorithms and Data Structures","NIST","2024","NIST","https://xlinux.nist.gov/dads/","页面级已核","REFERENCE_GLOSSARY","术语旁证，不替代教材定义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-06-30"],
["SRC-006","MIT 6.006 Introduction to Algorithms（公开课程目录）","MIT OCW","2020","MIT OCW","https://ocw.mit.edu/","目录级已核","OPEN_COURSE","链表/指针教学旁证。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-007","VisuAlgo 数据结构可视化（公开站点目录）","VisuAlgo","2024","公开站点","https://visualgo.net/","目录级已核","OPEN_COURSE","链表可视化旁证，不引用具体数值。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-008","OpenDSA 链表章节（公开教材目录）","OpenDSA","2024","公开站点","https://opendsa-server.cs.vt.edu/","目录级已核","OPEN_TEXTBOOK","单/双/循环链表教学旁证，不替代教材。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
]
cw("sources/source-references.csv", ["source_id","title","author","year","publisher","url","page_locator_verified","source_type","notes","copy_status","evidence_status","checked_at"], src)

media = []
types = ["ANIMATION","EXPERIMENT","VIDEO","QUESTION_BANK"]
titles = {"ANIMATION":"动画","EXPERIMENT":"实验","VIDEO":"视频脚本","QUESTION_BANK":"题库草案"}
for i in range(20):
    kid = KIDS[i % 4]
    t = types[i % 4]
    media.append([f"MR-DS02-{21+i:03d}", kid, t, f"DS02-{kid[-3:]} {titles[t]}", "DESIGN_ONLY", "Work C",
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
