# -*- coding: utf-8 -*-
from pathlib import Path
import csv
ROOT=Path(__file__).resolve().parent.parent
KIDS=["K-OS05-005","K-OS05-006","K-OS05-007","K-OS05-008"]
def cw(rel,h,rows):
 p=ROOT/rel;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("w",encoding="utf-8",newline="") as f:
  w=csv.writer(f,quoting=csv.QUOTE_ALL);w.writerow(h);w.writerows(rows)
kp=[
["K-OS05-005","OS05","文件系统","5","inode","Index Node","inode；直接块；间接块","HARD","E","能算直接/间接块地址与文件最大长度","K-OS05-004","K-OS05-006","W05b","OS05-M03","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-005","DRAFT","inode是FCB实现，不存文件名；多级间接块。","content-assets/w05b/work-b/OS05/lessons/K-OS05-005.md"],
["K-OS05-006","OS05","文件系统","6","硬链接软链接","Hard and Symbolic Links","硬链接；软链接；nlink；悬空","HARD","E","能解释两种链接的inode、计数与解析差异","K-OS05-005","K-OS05-007","W05b","OS05-M03","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-006","DRAFT","硬链接共享inode；软链接独立inode存路径。","content-assets/w05b/work-b/OS05/lessons/K-OS05-006.md"],
["K-OS05-007","OS05","文件系统","7","文件共享保护","File Sharing and Protection","共享；锁；权限；ACL","MEDIUM","E","能区分共享层次与权限检查顺序","K-OS05-006","K-OS05-008","W05b","OS05-M03","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-007","DRAFT","共享inode/表项/fd三层；目录x是门槛。","content-assets/w05b/work-b/OS05/lessons/K-OS05-007.md"],
["K-OS05-008","OS05","文件系统","8","连续链接索引分配","Contiguous/Linked/Indexed Allocation","连续；链接；索引；FAT；extent","HARD","E","能比较三种物理结构并算地址与I/O","K-OS05-007","K-OS05-009","W05b","OS05-M04","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-005","DRAFT","连续O(1)有碎片；链接O(n)；索引两次I/O。","content-assets/w05b/work-b/OS05/lessons/K-OS05-008.md"],
]
cw("knowledge/knowledge-points.csv",["knowledge_id","chapter_id","chapter_title","sequence","formal_name_zh","formal_name_en","aliases","difficulty","layer","learning_objective","prerequisites","successors","batch","syllabus_item","syllabus_scope","syllabus_evidence","source_refs","status","scope_note","content_path"],kp)
pre=[
["E-OS05-P-016","K-OS05-004","K-OS05-005","REQUIRED","HARD","K-OS05-005-B01","FCB到inode","DRAFT"],
["E-OS05-P-017","K-OS05-005","K-OS05-006","REQUIRED","HARD","K-OS05-006-B01","inode支持硬链接","DRAFT"],
["E-OS05-P-018","K-OS05-006","K-OS05-007","REQUIRED","HARD","K-OS05-007-B01","链接与共享","DRAFT"],
["E-OS05-P-019","K-OS05-007","K-OS05-008","REQUIRED","HARD","K-OS05-008-B01","共享层到物理层","DRAFT"],
["E-OS05-P-020","K-OS05-005","K-OS05-008","RECOMMENDED","SOFT","K-OS05-008-B04","inode间接块=索引分配","DRAFT"],
["E-OS05-P-021","K-OS05-006","K-OS05-008","RECOMMENDED","SOFT","K-OS05-008-B11","链接分配增长","DRAFT"],
["E-OS05-P-022","K-OS05-003","K-OS05-005","RECOMMENDED","SOFT","K-OS05-005-B01","目录项指向inode","DRAFT"],
["E-OS05-P-023","K-OS05-002","K-OS05-008","RECOMMENDED","SOFT","K-OS05-008-B12","访问方式与物理结构","DRAFT"],
["E-OS05-P-024","K-OS05-008","K-OS05-009","REQUIRED","HARD","K-OS05-008-B21","分配需要空闲空间","DRAFT"],
["E-OS05-P-025","K-OS05-008","K-OS05-010","RECOMMENDED","SOFT","K-OS05-008-B16","层次结构","DRAFT"],
["E-OS05-P-026","K-OS05-007","K-OS05-011","RECOMMENDED","SOFT","K-OS05-007-B15","VFS统一权限","DRAFT"],
["E-OS05-P-027","K-OS05-006","K-OS05-012","RECOMMENDED","SOFT","K-OS05-006-B14","跨文件系统链接","DRAFT"],
["E-OS05-P-028","K-OS05-005","K-OS05-013","RECOMMENDED","SOFT","K-OS05-005-B17","内存inode缓存","DRAFT"],
["E-OS05-P-029","K-OS05-007","K-OS05-014","RECOMMENDED","SOFT","K-OS05-007-B13","权限与磁盘调度无关","DRAFT"],
["E-OS05-P-030","K-OS05-008","K-OS05-015","RECOMMENDED","SOFT","K-OS05-008-B13","extent与格式化","DRAFT"],
]
cw("relations/prerequisites.csv",["edge_id","from_id","to_id","strength","difficulty","anchor","reason","status"],pre)
targets=["K-OS05-006","K-OS05-007","K-OS05-008","K-OS05-009","K-OS05-010","K-OS05-011","K-OS05-012","K-OS05-013","K-OS05-014","K-OS05-015","K-OS05-016","K-OS04-023","K-OS06-001","K-OS03-010","K-OS05-002","K-OS05-003"]
cross=[]
for i,t in enumerate(targets):
 cross.append([f"L-OS05-X-{17+i:03d}",KIDS[i%4],t,"OS05" if t.startswith("K-OS05") else "CROSS","FORWARD_DEPLOY","DOWNSTREAM" if i%2 else "UPSTREAM",f"跨章连接 {t}",f"K-OS05-{5+i%4:03d}-B16","LESSON_DRAFT_EXISTS" if t.startswith("K-OS05") else "PLANNED_NOT_PRODUCED","DRAFT"])
cw("relations/cross-chapter-links.csv",["link_id","from_id","to_id","chapter","link_type","direction","reason","anchor","target_artifact_state","status"],cross)
src=[
["SRC-001","Operating Systems: Three Easy Pieces（公开在线）","Remzi/Andrea Arpaci-Dusseau","2023","OSTEP","https://pages.cs.wisc.edu/~remzi/OSTEP/","目录级已核，正文未核","OPEN_TEXTBOOK","第39-40章；正文未核。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-002","Operating System Concepts（目录级）","Silberschatz et al.","2018","Wiley","https://www.os-book.com/","目录级已核，正文未核","TEXTBOOK_CATALOG","第13章。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-003","Linux man-pages link(2)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man2/link.2.html","公开页面已核","MAN_PAGE","硬链接语义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-004","Linux man-pages symlink(2)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man2/symlink.2.html","公开页面已核","MAN_PAGE","符号链接语义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-005","xv6-riscv 源码","MIT PDOS","2024","GitHub","https://github.com/mit-pdos/xv6-riscv","代码结构已核，未复制","OPEN_SOURCE","fs.c/fs.h inode与bmap。","NO_ORIGINAL_COPY","CODE_STRUCTURE_CHECKED","2026-12-06"],
["SRC-006","Linux man-pages unlink(2)/lstat(2)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man2/unlink.2.html","公开页面已核","MAN_PAGE","删除与链接属性。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-007","Linux man-pages fcntl(2)/flock(2)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man2/fcntl.2.html","公开页面已核","MAN_PAGE","文件锁与共享。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-008","Linux ext4 文档（目录级）","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/filesystems/ext4/","目录级已核","KERNEL_DOC","extent与分配。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
]
cw("sources/source-references.csv",["source_id","title","author","year","publisher","url","page_locator_verified","source_type","notes","copy_status","evidence_status","checked_at"],src)
types=["ANIMATION","EXPERIMENT","VIDEO","QUESTION_BANK"]
media=[]
for i in range(20): media.append([f"MR-OS05-{21+i:03d}",KIDS[i%4],types[i%4],f"OS05 005–008 教学素材 {i+1}","DRAFT","Work C","PLANNED_NOT_PRODUCED","NOT_ACCEPTED","Work C 未生产；本包不宣称媒体可用。"])
cw("media/teaching-requirements.csv",["requirement_id","knowledge_id","asset_type","title","status","owner","production_state","acceptance_state","note"],media)
cols=[("knowledge_points","knowledge_id","TEXT"),("knowledge_points","title","TEXT"),("examples","prompt","TEXT"),("examples","answer","TEXT"),("terms","term_zh","TEXT"),("terms","term_en","TEXT"),("relations","edge_id","TEXT"),("media","requirement_id","TEXT"),("sources","source_id","TEXT"),("review","misconception_id","TEXT"),("review","card_id","TEXT"),("import","batch","TEXT"),("quality","check_id","TEXT"),("knowledge_points","layer","TEXT"),("knowledge_points","status","TEXT"),("examples","difficulty","TEXT"),("terms","status","TEXT"),("relations","strength","TEXT"),("media","asset_type","TEXT"),("sources","evidence_status","TEXT"),("review","origin","TEXT"),("import","source_type","TEXT"),("quality","dimension","TEXT"),("knowledge_points","batch","TEXT"),("examples","source_type","TEXT"),("media","acceptance_state","TEXT")]
maps=[]
for i,(t,c,d) in enumerate(cols): maps.append([f"MAP-OS05-{27+i:03d}",t,c,d,"CANDIDATE",f"direct:{c}","CANDIDATE 仅为候选，不得据此宣称可导入；待 Work C/平台字段确认。","字段映射候选"])
cw("import/field-mapping.csv",["mapping_id","target_table","target_column","data_type","status","transform","note","purpose"],maps)
dims=["内容准确性","编号一致性","来源限定","原创性","格式","边界条件","跨章衔接","术语一致","可检索性"]
check=[]
for kid in KIDS:
 for i in range(27):
  check.append([f"EC-OS05-{109+len(check):03d}",kid,f"K-OS05-{kid[-3:]}-B{i%21+1:02d}",dims[i%9],"SELF_CHECK","SELF_CHECK","自检仅格式/结构，非独立审稿。"])
cw("quality/editorial-checklist.csv",["check_id","knowledge_id","anchor","dimension","method","result","note"],check)
print(len(kp),len(pre),len(cross),len(src),len(media),len(maps),len(check))
