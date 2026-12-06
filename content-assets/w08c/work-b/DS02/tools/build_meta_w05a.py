# -*- coding: utf-8 -*-
from pathlib import Path
import csv
ROOT=Path(__file__).resolve().parent.parent
KIDS=["K-OS05-001","K-OS05-002","K-OS05-003","K-OS05-004"]
def cw(rel,h,rows):
 p=ROOT/rel; p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("w",encoding="utf-8",newline="") as f:
  w=csv.writer(f,quoting=csv.QUOTE_ALL); w.writerow(h); w.writerows(rows)
kp=[
["K-OS05-001","OS05","文件系统","1","文件逻辑结构","File Logical Structure","逻辑结构；无结构；顺序；索引","MEDIUM","E","能区分无结构/顺序/索引并算记录地址","K-OS04-023","K-OS05-002","W05a","OS05-M01","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-002","DRAFT","逻辑结构是用户记录视图，不等于物理结构。","content-assets/w05a/work-b/OS05/lessons/K-OS05-001.md"],
["K-OS05-002","OS05","文件系统","2","顺序直接索引访问","Sequential/Direct/Indexed Access","顺序访问；直接访问；索引访问；块内偏移","MEDIUM","E","能算三种访问方式的地址与I/O次数","K-OS05-001","K-OS05-003","W05a","OS05-M01","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003","DRAFT","顺序=按序，直接=算地址，索引=查表。","content-assets/w05a/work-b/OS05/lessons/K-OS05-002.md"],
["K-OS05-003","OS05","文件系统","3","目录结构","Directory Structure","单级；两级；树形；无环图；路径","MEDIUM","E","能比较目录结构并算路径解析I/O","K-OS05-002","K-OS05-004","W05a","OS05-M02","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-004","DRAFT","目录项=名字+inode号；路径逐级查。","content-assets/w05a/work-b/OS05/lessons/K-OS05-003.md"],
["K-OS05-004","OS05","文件系统","4","文件控制块","File Control Block","FCB；inode；打开文件表；引用计数","MEDIUM","E","能解释FCB字段与打开文件表三层结构","K-OS05-003","K-OS05-005","W05a","OS05-M02","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-005","DRAFT","FCB是抽象，inode是实现；不画等号。","content-assets/w05a/work-b/OS05/lessons/K-OS05-004.md"],
]
cw("knowledge/knowledge-points.csv",["knowledge_id","chapter_id","chapter_title","sequence","formal_name_zh","formal_name_en","aliases","difficulty","layer","learning_objective","prerequisites","successors","batch","syllabus_item","syllabus_scope","syllabus_evidence","source_refs","status","scope_note","content_path"],kp)
pre=[
["E-OS05-P-001","K-OS04-023","K-OS05-001","REQUIRED","HARD","K-OS05-001-B01","mmap 连接文件与内存","DRAFT"],
["E-OS05-P-002","K-OS05-001","K-OS05-002","REQUIRED","HARD","K-OS05-002-B01","逻辑结构决定访问方式","DRAFT"],
["E-OS05-P-003","K-OS05-002","K-OS05-003","REQUIRED","HARD","K-OS05-003-B01","访问方式是目录查找基础","DRAFT"],
["E-OS05-P-004","K-OS05-003","K-OS05-004","REQUIRED","HARD","K-OS05-004-B01","目录项指向FCB","DRAFT"],
["E-OS05-P-005","K-OS05-004","K-OS05-005","REQUIRED","HARD","K-OS05-004-B03","inode是FCB实现","DRAFT"],
["E-OS05-P-006","K-OS05-004","K-OS05-006","RECOMMENDED","SOFT","K-OS05-004-B10","硬链接共享FCB","DRAFT"],
["E-OS05-P-007","K-OS05-003","K-OS05-006","RECOMMENDED","SOFT","K-OS05-003-B08","无环图与硬链接","DRAFT"],
["E-OS05-P-008","K-OS05-004","K-OS05-007","RECOMMENDED","SOFT","K-OS05-004-B12","FCB权限字段","DRAFT"],
["E-OS05-P-009","K-OS05-005","K-OS05-008","RECOMMENDED","SOFT","K-OS05-004-B16","inode块地址连接物理结构","DRAFT"],
["E-OS05-P-010","K-OS05-003","K-OS05-012","RECOMMENDED","SOFT","K-OS05-003-B16","挂载点目录","DRAFT"],
["E-OS05-P-011","K-OS05-004","K-OS05-013","RECOMMENDED","SOFT","K-OS05-004-B06","打开文件表","DRAFT"],
["E-OS05-P-012","K-OS05-002","K-OS05-009","RECOMMENDED","SOFT","K-OS05-002-B13","块访问连接空闲空间","DRAFT"],
["E-OS05-P-013","K-OS05-001","K-OS05-010","RECOMMENDED","SOFT","K-OS05-001-B15","逻辑结构连接层次","DRAFT"],
["E-OS05-P-014","K-OS05-003","K-OS05-011","RECOMMENDED","SOFT","K-OS05-003-B16","目录树连接VFS","DRAFT"],
["E-OS05-P-015","K-OS05-004","K-OS05-014","RECOMMENDED","SOFT","K-OS05-004-B16","FCB连接磁盘调度","DRAFT"],
]
cw("relations/prerequisites.csv",["edge_id","from_id","to_id","strength","difficulty","anchor","reason","status"],pre)
targets=["K-OS05-002","K-OS05-003","K-OS05-004","K-OS05-005","K-OS05-006","K-OS05-007","K-OS05-008","K-OS05-009","K-OS05-010","K-OS05-011","K-OS05-012","K-OS05-013","K-OS05-014","K-OS04-023","K-OS06-001","K-OS03-010"]
cross=[]
for i,t in enumerate(targets):
 cross.append([f"L-OS05-X-{i+1:03d}",KIDS[i%4],t,"OS05" if t.startswith("K-OS05") else "CROSS","FORWARD_DEPLOY","DOWNSTREAM" if i%2 else "UPSTREAM",f"跨章连接 {t}",f"K-OS05-{i%4+1:03d}-B16","LESSON_DRAFT_EXISTS" if t.startswith("K-OS05") else "PLANNED_NOT_PRODUCED","DRAFT"])
cw("relations/cross-chapter-links.csv",["link_id","from_id","to_id","chapter","link_type","direction","reason","anchor","target_artifact_state","status"],cross)
src=[
["SRC-001","Operating Systems: Three Easy Pieces（公开在线）","Remzi/Andrea Arpaci-Dusseau","2023","OSTEP","https://pages.cs.wisc.edu/~remzi/OSTEP/","目录级已核，正文未核","OPEN_TEXTBOOK","第39-40章文件系统；正文未核；未复制正文。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-002","Operating System Concepts（目录级）","Silberschatz et al.","2018","Wiley","https://www.os-book.com/","目录级已核，正文未核","TEXTBOOK_CATALOG","第13章文件系统接口/实现。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-003","Linux man-pages read(2)/lseek(2)","Linux man-pages project","2024","man7.org","https://man7.org/linux/man-pages/man2/read.2.html","公开页面已核","MAN_PAGE","文件偏移与访问语义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-004","Linux man-pages mkdir(2)/readdir(3)","Linux man-pages project","2024","man7.org","https://man7.org/linux/man-pages/man2/mkdir.2.html","公开页面已核","MAN_PAGE","目录操作语义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-005","xv6-riscv 源码（结构参考）","MIT PDOS","2024","GitHub","https://github.com/mit-pdos/xv6-riscv","代码结构已核，未复制","OPEN_SOURCE","fs.c/fs.h 目录项与inode结构。","NO_ORIGINAL_COPY","CODE_STRUCTURE_CHECKED","2026-12-06"],
["SRC-006","Linux ext4 文档（目录级）","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/filesystems/ext4/","目录级已核","KERNEL_DOC","ext4目录/inode结构。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-007","2027 408 操作系统大纲（转载件）","公开转载","2026","网络转载","https://example.org/408-outline","目录级已核，非官方原件","SYLLABUS_REPRINT","仅条目线索；非官方原件。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-008","现代操作系统（目录级）","Tanenbaum et al.","2015","Pearson","https://www.pearson.com/","目录级已核，正文未核","TEXTBOOK_CATALOG","文件系统章节结构。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
]
cw("sources/source-references.csv",["source_id","title","author","year","publisher","url","page_locator_verified","source_type","notes","copy_status","evidence_status","checked_at"],src)
types=["ANIMATION","EXPERIMENT","VIDEO","QUESTION_BANK"]
media=[]
for i in range(20):
 media.append([f"MR-OS05-{i+1:03d}",KIDS[i%4],types[i%4],f"OS05 001–004 教学素材 {i+1}","DRAFT","Work C","PLANNED_NOT_PRODUCED","NOT_ACCEPTED","Work C 未生产；本包不宣称媒体可用。"])
cw("media/teaching-requirements.csv",["requirement_id","knowledge_id","asset_type","title","status","owner","production_state","acceptance_state","note"],media)
cols=[("knowledge_points","knowledge_id","TEXT"),("knowledge_points","title","TEXT"),("examples","prompt","TEXT"),("examples","answer","TEXT"),("terms","term_zh","TEXT"),("terms","term_en","TEXT"),("relations","edge_id","TEXT"),("media","requirement_id","TEXT"),("sources","source_id","TEXT"),("review","misconception_id","TEXT"),("review","card_id","TEXT"),("import","batch","TEXT"),("quality","check_id","TEXT"),("knowledge_points","layer","TEXT"),("knowledge_points","status","TEXT"),("examples","difficulty","TEXT"),("terms","status","TEXT"),("relations","strength","TEXT"),("media","asset_type","TEXT"),("sources","evidence_status","TEXT"),("review","origin","TEXT"),("import","source_type","TEXT"),("quality","dimension","TEXT"),("knowledge_points","batch","TEXT"),("examples","source_type","TEXT"),("media","acceptance_state","TEXT")]
maps=[]
for i,(t,c,d) in enumerate(cols):
 maps.append([f"MAP-OS05-{i+1:03d}",t,c,d,"CANDIDATE",f"direct:{c}","CANDIDATE 仅为候选，不得据此宣称可导入；待 Work C/平台字段确认。","字段映射候选"])
cw("import/field-mapping.csv",["mapping_id","target_table","target_column","data_type","status","transform","note","purpose"],maps)
dims=["内容准确性","编号一致性","来源限定","原创性","格式","边界条件","跨章衔接","术语一致","可检索性"]
check=[]
for kid in KIDS:
 for i in range(27):
  check.append([f"EC-OS05-{len(check)+1:03d}",kid,f"K-OS05-{kid[-3:]}-B{i%21+1:02d}",dims[i%9],"SELF_CHECK","SELF_CHECK","自检仅格式/结构，非独立审稿。"])
cw("quality/editorial-checklist.csv",["check_id","knowledge_id","anchor","dimension","method","result","note"],check)
print("meta",len(kp),len(pre),len(cross),len(src),len(media),len(maps),len(check))
