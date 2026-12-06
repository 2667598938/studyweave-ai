# -*- coding: utf-8 -*-
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-DS01-005", "K-DS01-006", "K-DS01-007"]

def cw(rel, h, rows):
    p = ROOT / rel; p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL); w.writerow(h); w.writerows(rows)

kp = [
["K-DS01-005","DS01","数据结构·基础","5","渐近时间复杂度","Asymptotic Time Complexity","时间复杂度；大O；Theta；增长阶","MEDIUM","B","能对代码写复杂度并用O/Ω/Θ比较增长阶","K-DS01-004","K-DS01-006","W07b","DS01-B02","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003","DRAFT","O上界/Ω下界/Θ紧界；循环求和；最坏/平均；2T(n/2)+n=O(nlogn)。","content-assets/w07b/work-b/DS01/lessons/K-DS01-005.md"],
["K-DS01-006","DS01","数据结构·基础","6","空间复杂度","Space Complexity","空间复杂度；辅助空间；递归栈；原地","MEDIUM","B","能区分输入/辅助空间并对数组、矩阵、递归、链表估空间","K-DS01-005","K-DS01-007","W07b","DS01-B02","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003","DRAFT","通常指辅助空间；递归看栈深；归并O(n)；斐波那契时间O(2^n)空间O(n)。","content-assets/w07b/work-b/DS01/lessons/K-DS01-006.md"],
["K-DS01-007","DS01","数据结构·基础","7","递归复杂度","Recursive Complexity","递推式；递归树；主定理；分治","HARD","B","能把递归代码写成递推式并用展开/树/主定理估阶","K-DS01-005;K-DS01-006","K-DS02-001","W07b","DS01-B02","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-004","DRAFT","归并O(nlogn)；二分O(logn)；斐波那契O(2^n)空间O(n)；主定理有条件。","content-assets/w07b/work-b/DS01/lessons/K-DS01-007.md"],
]
cw("knowledge/knowledge-points.csv", ["knowledge_id","chapter_id","chapter_title","sequence","formal_name_zh","formal_name_en","aliases","difficulty","layer","learning_objective","prerequisites","successors","batch","syllabus_item","syllabus_scope","syllabus_evidence","source_refs","status","scope_note","content_path"], kp)

pre = [
["E-DS01-P-016","K-DS01-004","K-DS01-005","REQUIRED","HARD","K-DS01-005-B01","五性到复杂度","DRAFT"],
["E-DS01-P-017","K-DS01-005","K-DS01-006","REQUIRED","HARD","K-DS01-006-B01","渐近记号到空间","DRAFT"],
["E-DS01-P-018","K-DS01-006","K-DS01-007","REQUIRED","HARD","K-DS01-007-B01","栈深到递归空间","DRAFT"],
["E-DS01-P-019","K-DS01-005","K-DS01-007","REQUIRED","HARD","K-DS01-007-B02","渐近记号的递推式","DRAFT"],
["E-DS01-P-020","K-DS01-007","K-DS02-001","REQUIRED","HARD","K-DS02-001-B01","递归到线性表算法","DRAFT"],
["E-DS01-P-021","K-DS01-005","K-DS02-002","RECOMMENDED","SOFT","K-DS02-002-B01","顺序表插入O(n)","DRAFT"],
["E-DS01-P-022","K-DS01-005","K-DS02-005","RECOMMENDED","SOFT","K-DS02-005-B01","链表查找O(n)","DRAFT"],
["E-DS01-P-023","K-DS01-006","K-DS02-005","RECOMMENDED","SOFT","K-DS02-005-B02","链表指针空间","DRAFT"],
["E-DS01-P-024","K-DS01-007","K-DS03-001","RECOMMENDED","SOFT","K-DS03-001-B01","递归栈到栈结构","DRAFT"],
["E-DS01-P-025","K-DS01-007","K-DS04-001","RECOMMENDED","SOFT","K-DS04-001-B01","递归树到树遍历","DRAFT"],
["E-DS01-P-026","K-DS01-007","K-DS05-001","RECOMMENDED","SOFT","K-DS05-001-B01","递归DFS","DRAFT"],
["E-DS01-P-027","K-DS01-005","K-DS02-010","RECOMMENDED","SOFT","K-DS02-010-B01","合并O(n+m)","DRAFT"],
["E-DS01-P-028","K-DS01-006","K-DS03-008","RECOMMENDED","SOFT","K-DS03-008-B01","循环队列空间","DRAFT"],
["E-DS01-P-029","K-DS01-005","K-DS04-006","RECOMMENDED","SOFT","K-DS04-006-B01","树查找O(h)","DRAFT"],
["E-DS01-P-030","K-DS01-006","K-DS05-005","RECOMMENDED","SOFT","K-DS05-005-B01","邻接矩阵O(n^2)","DRAFT"],
]
cw("relations/prerequisites.csv", ["edge_id","from_id","to_id","strength","difficulty","anchor","reason","status"], pre)

targets = ["K-DS02-001","K-DS02-002","K-DS02-005","K-DS02-010","K-DS03-001","K-DS03-008","K-DS04-001","K-DS04-006","K-DS05-001","K-DS05-005","K-DS01-004","K-DS01-005","K-DS01-006","K-OS03-001","K-OS04-021","K-OS05-014"]
cross = []
for i, t in enumerate(targets):
    cross.append([f"L-DS01-X-{17+i:03d}", KIDS[i % 3], t,
                  "DS01" if t.startswith("K-DS01") else "CROSS",
                  "FORWARD_DEPLOY", "DOWNSTREAM" if i % 2 else "UPSTREAM",
                  f"跨章连接 {t}", f"K-DS01-{5+i%3:03d}-B16",
                  "LESSON_DRAFT_EXISTS" if t.startswith("K-DS01") else "PLANNED_NOT_PRODUCED", "DRAFT"])
cw("relations/cross-chapter-links.csv", ["link_id","from_id","to_id","chapter","link_type","direction","reason","anchor","target_artifact_state","status"], cross)

src = [
["SRC-001","严蔚敏《数据结构》（C语言版，第2版，目录级）","严蔚敏、吴伟民","2007","清华大学出版社","https://www.tup.com.cn/","目录级已核，正文未核","TEXTBOOK_CATALOG","目录级已核，正文未核；§1.4.3 p.17、§1.4.4 p.20。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-002","2027 408 数据结构大纲（转载件）","佚名转载","2026","网络转载","https://example.invalid/408-ds-2027","转载件目录级已核，非官方原件","SYLLABUS_REPRINT","只给上位条目，不是官方大纲。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-003","Open Data Structures (in Java), Edition 0.1","Pat Morin","2013","CC BY","https://opendatastructures.org/","目录级已核，§1.2.3 p.6 可旁证","OPEN_TEXTBOOK","O/Ω/Θ 渐近记号旁证。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-004","Introduction to Algorithms, 3rd ed.（目录级）","Cormen et al.","2009","MIT Press","https://mitpress.mit.edu/","目录级已核，正文未核","TEXTBOOK_CATALOG","第4章递归式旁证。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-005","NIST Dictionary of Algorithms and Data Structures","NIST","2024","NIST","https://xlinux.nist.gov/dads/","页面级已核","REFERENCE_GLOSSARY","术语旁证，不替代教材定义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-006","MIT 6.006 Introduction to Algorithms（公开课程目录）","MIT OCW","2020","MIT OCW","https://ocw.mit.edu/","目录级已核","OPEN_COURSE","递归与复杂度教学旁证。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-007","OpenDSA / VisuAlgo 公开教学资源（目录级）","OpenDSA/VisuAlgo","2024","公开站点","https://visualgo.net/","目录级已核","OPEN_COURSE","可视化教学旁证，不引用具体数值。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-008","Work C DS01 预设计包（W07）","StudyWeave Work C","2026","GitHub","https://github.com/2667598938/studyweave-ai/tree/content/w07-c-ds01-teaching-assets","已核资产索引","WORK_C_ASSET","动画/实验/题库均为 DESIGN_ONLY、未验收。","NO_ORIGINAL_COPY","ASSET_INDEX_CHECKED","2026-06-30"],
]
cw("sources/source-references.csv", ["source_id","title","author","year","publisher","url","page_locator_verified","source_type","notes","copy_status","evidence_status","checked_at"], src)

media = []
for i in range(3):
    media.append([f"MR-DS01-{21+i:03d}", f"K-DS01-{5+i:03d}", "ANIMATION",
                  f"AN-DS01-{5+i:03d} 动画", "DESIGN_ONLY", "Work C",
                  "DESIGN_ONLY", "NOT_RENDERED", "NOT_ACCEPTED",
                  f"content-assets/w07/work-c/DS01/animations/storyboards/AN-DS01-{5+i:03d}.md；预设计，未渲染。"])
for i in range(3):
    media.append([f"MR-DS01-{24+i:03d}", f"K-DS01-{5+i:03d}", "EXPERIMENT",
                  f"EX-DS01-{5+i:03d} 实验", "DESIGN_ONLY", "Work C",
                  "DESIGN_ONLY", "NOT_IMPLEMENTED", "NOT_ACCEPTED",
                  f"content-assets/w07/work-c/DS01/experiments/guides/EX-DS01-{5+i:03d}.md；预设计，未实现。"])
for i in range(3):
    media.append([f"MR-DS01-{27+i:03d}", f"K-DS01-{5+i:03d}", "VIDEO",
                  f"DS01-{5+i:03d} 视频脚本", "DESIGN_ONLY", "Work C",
                  "DESIGN_ONLY", "NOT_PRODUCED", "NOT_ACCEPTED",
                  "content-assets/w07/work-c/DS01/ 视频目录；预设计，未生产。"])
for i in range(3):
    media.append([f"MR-DS01-{30+i:03d}", f"K-DS01-{5+i:03d}", "QUESTION_BANK",
                  f"DS01-{5+i:03d} 题库草案", "DESIGN_ONLY", "Work C",
                  "DESIGN_ONLY", "NOT_VALIDATED", "NOT_ACCEPTED",
                  "content-assets/w07/work-c/DS01/assessment/；预设计，未验证。"])
for i in range(8):
    media.append([f"MR-DS01-{33+i:03d}", f"K-DS01-{5+i%3:03d}", "ANIMATION",
                  f"DS01 复杂度参考图 {i+1}", "DESIGN_ONLY", "Work B",
                  "REFERENCE_ONLY", "NOT_ACCEPTED", "NOT_ACCEPTED",
                  "Work B 仅登记参考，不生产媒体。"])
cw("media/teaching-requirements.csv", ["requirement_id","knowledge_id","asset_type","title","status","owner","production_state","render_state","acceptance_state","note"], media)

cols = [("knowledge_points","knowledge_id","TEXT"),("knowledge_points","formal_name_zh","TEXT"),("examples","prompt","TEXT"),("examples","answer","TEXT"),("terms","term_zh","TEXT"),("terms","term_en","TEXT"),("relations","edge_id","TEXT"),("media","requirement_id","TEXT"),("sources","source_id","TEXT"),("review","misconception_id","TEXT"),("review","card_id","TEXT"),("import","batch","TEXT"),("quality","check_id","TEXT"),("knowledge_points","layer","TEXT"),("knowledge_points","status","TEXT"),("examples","difficulty","TEXT"),("terms","status","TEXT"),("relations","strength","TEXT"),("media","asset_type","TEXT"),("sources","evidence_status","TEXT"),("review","origin","TEXT"),("import","source_type","TEXT"),("quality","dimension","TEXT"),("knowledge_points","batch","TEXT"),("examples","source_type","TEXT"),("media","acceptance_state","TEXT")]
maps = []
for i, (t, c, d) in enumerate(cols):
    maps.append([f"MAP-DS01-{1+i:03d}", t, c, d, "CANDIDATE", f"direct:{c}",
                 "CANDIDATE 仅为候选，不得据此宣称可导入；待平台字段确认。", "字段映射候选"])
cw("import/field-mapping.csv", ["mapping_id","target_table","target_column","data_type","status","transform","note","purpose"], maps)

dims = ["内容准确性","编号一致性","来源限定","原创性","格式","边界条件","跨章衔接","术语一致","可检索性"]
check = []
for kid in KIDS:
    for i in range(36):
        check.append([f"EC-DS01-{109+len(check):03d}", kid, f"K-DS01-{kid[-3:]}-B{i%21+1:02d}",
                      dims[i%9], "SELF_CHECK", "SELF_CHECK", "自检仅格式/结构，非独立审稿。"])
cw("quality/editorial-checklist.csv", ["check_id","knowledge_id","anchor","dimension","method","result","note"], check)

print(len(kp), len(pre), len(cross), len(src), len(media), len(maps), len(check))
