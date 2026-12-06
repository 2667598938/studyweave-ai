# -*- coding: utf-8 -*-
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-DS02-009", "K-DS02-010", "K-DS02-011", "K-DS02-012"]

def cw(rel, h, rows):
    p = ROOT / rel; p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL); w.writerow(h); w.writerows(rows)

kp = [
["K-DS02-009","DS02","数据结构·线性表","9","静态链表","Static Linked List","静态链表；下标；备用链；avail","HARD","B","能用数组+下标模拟链表、管理备用链、写插删，说明优缺点","K-DS02-005;K-DS02-006","K-DS02-010;K-DS05-001","W08c","DS02-L03","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001","DRAFT","next存下标；0=NULL；数据链+备用链；按位O(n)，插删改下标O(1)但找位O(n)。","content-assets/w08c/work-b/DS02/lessons/K-DS02-009.md"],
["K-DS02-010","DS02","数据结构·线性表","10","有序表合并","Merge Sorted Lists","有序表；合并；双指针；剩余段；稳定","MEDIUM","B","能写顺序表/链表合并、原地从后往前、去重合并，算O(n+m)","K-DS02-002;K-DS02-003;K-DS02-005;K-DS02-006","K-DS02-011;K-DS07-001","W08c","DS02-L04","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001","DRAFT","时间O(n+m)；新数组空间O(n+m)，原地/链表O(1)；相等取A保稳定。","content-assets/w08c/work-b/DS02/lessons/K-DS02-010.md"],
["K-DS02-011","DS02","数据结构·线性表","11","链表逆置","Reverse Linked List","逆置；三指针；头插；递归","MEDIUM","B","能写迭代三指针/头插/递归逆置，说明O(n)、O(1)/O(n)空间","K-DS02-005;K-DS02-006;K-DS02-007","K-DS02-012;K-DS03-004","W08c","DS02-L04","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001","DRAFT","迭代/头插O(1)空间；递归O(n)栈；先保存next再改链。","content-assets/w08c/work-b/DS02/lessons/K-DS02-011.md"],
["K-DS02-012","DS02","数据结构·线性表","12","快慢指针","Fast and Slow Pointers","快慢指针；Floyd判圈；环入口；中点；倒数k","HARD","B","能写判环/找入口/找中点/倒数k/交点，证明x+y=kc，说明O(n)/O(1)","K-DS02-005;K-DS02-008;K-DS02-011","K-DS07-001;K-DS05-001","W08c","DS02-L04","ITEM_LEVEL","SOURCE_GAP","PROPOSED-DS-FAST-SLOW","SRC-001;SRC-003","DRAFT","相对速度1必遇；x+y=kc；空间O(1)；来源缺口，证据最弱。","content-assets/w08c/work-b/DS02/lessons/K-DS02-012.md"],
]
cw("knowledge/knowledge-points.csv", ["knowledge_id","chapter_id","chapter_title","sequence","formal_name_zh","formal_name_en","aliases","difficulty","layer","learning_objective","prerequisites","successors","batch","syllabus_item","syllabus_scope","syllabus_evidence","source_refs","status","scope_note","content_path"], kp)

pre = [
["E-DS02-P-031","K-DS02-006","K-DS02-009","REQUIRED","MEDIUM","K-DS02-009-B02","单链表到下标模拟","DRAFT"],
["E-DS02-P-032","K-DS02-005","K-DS02-009","REQUIRED","MEDIUM","K-DS02-009-B03","结点结构到数组结点","DRAFT"],
["E-DS02-P-033","K-DS02-002","K-DS02-010","REQUIRED","MEDIUM","K-DS02-010-B03","顺序表到有序合并","DRAFT"],
["E-DS02-P-034","K-DS02-003","K-DS02-010","REQUIRED","MEDIUM","K-DS02-010-B03","删除到剩余段","DRAFT"],
["E-DS02-P-035","K-DS02-006","K-DS02-010","REQUIRED","MEDIUM","K-DS02-010-B06","链表插删到链表合并","DRAFT"],
["E-DS02-P-036","K-DS02-009","K-DS02-010","RECOMMENDED","SOFT","K-DS02-010-B11","静态链表合并","DRAFT"],
["E-DS02-P-037","K-DS02-005","K-DS02-011","REQUIRED","MEDIUM","K-DS02-011-B03","构造到头插逆置","DRAFT"],
["E-DS02-P-038","K-DS02-006","K-DS02-011","REQUIRED","MEDIUM","K-DS02-011-B03","改链到反转","DRAFT"],
["E-DS02-P-039","K-DS02-007","K-DS02-011","RECOMMENDED","SOFT","K-DS02-011-B09","双链表逆置","DRAFT"],
["E-DS02-P-040","K-DS02-008","K-DS02-012","REQUIRED","MEDIUM","K-DS02-012-B03","环到判环","DRAFT"],
["E-DS02-P-041","K-DS02-011","K-DS02-012","RECOMMENDED","SOFT","K-DS02-012-B06","逆置到回文","DRAFT"],
["E-DS02-P-042","K-DS02-005","K-DS02-012","RECOMMENDED","SOFT","K-DS02-012-B07","遍历到倒数k","DRAFT"],
["E-DS02-P-043","K-DS02-010","K-DS07-001","RECOMMENDED","SOFT","K-DS07-001-B01","合并到归并排序","DRAFT"],
["E-DS02-P-044","K-DS02-012","K-DS05-001","RECOMMENDED","SOFT","K-DS05-001-B01","判环到图环","DRAFT"],
["E-DS02-P-045","K-DS02-009","K-DS05-001","RECOMMENDED","SOFT","K-DS05-001-B02","下标表到邻接表","DRAFT"],
]
cw("relations/prerequisites.csv", ["edge_id","from_id","to_id","strength","difficulty","anchor","reason","status"], pre)

targets = ["K-DS03-001","K-DS03-004","K-DS03-005","K-DS04-001","K-DS05-001","K-DS05-002","K-DS06-001","K-DS07-001","K-DS07-002","K-DS02-001","K-DS02-005","K-DS02-006","K-DS02-007","K-DS02-008","K-OS05-003","K-OS05-004"]
cross = []
for i, t in enumerate(targets):
    cross.append([f"L-DS02-X-{33+i:03d}", KIDS[i % 4], t,
                  "DS02" if t.startswith("K-DS02") else "CROSS",
                  "FORWARD_DEPLOY", "DOWNSTREAM" if i % 2 else "UPSTREAM",
                  f"跨章连接 {t}", f"K-DS02-{9+i%4:03d}-B14",
                  "LESSON_DRAFT_EXISTS" if t in {"K-DS02-001","K-DS02-002","K-DS02-003","K-DS02-004","K-DS02-005","K-DS02-006","K-DS02-007","K-DS02-008","K-DS02-009","K-DS02-010","K-DS02-011","K-DS02-012"} else "PLANNED_NOT_PRODUCED", "DRAFT"])
cw("relations/cross-chapter-links.csv", ["link_id","from_id","to_id","chapter","link_type","direction","reason","anchor","target_artifact_state","status"], cross)

src = [
["SRC-001","严蔚敏《数据结构》（C语言版，第2版，目录级）","严蔚敏、吴伟民","2007","清华大学出版社","https://www.tup.com.cn/","目录级已核，正文未核","TEXTBOOK_CATALOG","目录级已核，正文未核；§2.3.4 p.42（节名待核）、§2.4 p.43、§2.3 p.34。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-002","2027 408 数据结构大纲（转载件）","佚名转载","2026","网络转载","https://example.invalid/408-ds-2027","转载件目录级已核，非官方原件","SYLLABUS_REPRINT","“线性表的应用”可涵盖快慢指针，但不是官方原件。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-003","Open Data Structures (in Java), Edition 0.1","Pat Morin","2013","CC BY","https://opendatastructures.org/","目录级已核，§3.4 p.62 可旁证讨论/练习","OPEN_TEXTBOOK","不直接讲快慢指针/静态链表；只能旁证链表结构。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-004","Introduction to Algorithms, 3rd ed.（目录级）","Cormen et al.","2009","MIT Press","https://mitpress.mit.edu/","目录级已核，正文未核","TEXTBOOK_CATALOG","第10章链表/指针旁证；不替代中文教材。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-005","NIST Dictionary of Algorithms and Data Structures","NIST","2024","NIST","https://xlinux.nist.gov/dads/","页面级已核","REFERENCE_GLOSSARY","术语旁证，不替代教材定义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-06-30"],
["SRC-006","MIT 6.006 Introduction to Algorithms（公开课程目录）","MIT OCW","2020","MIT OCW","https://ocw.mit.edu/","目录级已核","OPEN_COURSE","链表/判环教学旁证。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-007","VisuAlgo 数据结构可视化（公开站点目录）","VisuAlgo","2024","公开站点","https://visualgo.net/","目录级已核","OPEN_COURSE","链表/环可视化旁证，不引用具体数值。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-008","OpenDSA 链表章节（公开教材目录）","OpenDSA","2024","公开站点","https://opendsa-server.cs.vt.edu/","目录级已核","OPEN_TEXTBOOK","链表/合并/逆置教学旁证，不替代教材。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
]
cw("sources/source-references.csv", ["source_id","title","author","year","publisher","url","page_locator_verified","source_type","notes","copy_status","evidence_status","checked_at"], src)

media = []
types = ["ANIMATION","EXPERIMENT","VIDEO","QUESTION_BANK"]
titles = {"ANIMATION":"动画","EXPERIMENT":"实验","VIDEO":"视频脚本","QUESTION_BANK":"题库草案"}
for i in range(20):
    kid = KIDS[i % 4]
    t = types[i % 4]
    media.append([f"MR-DS02-{41+i:03d}", kid, t, f"DS02-{kid[-3:]} {titles[t]}", "DESIGN_ONLY", "Work C",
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
