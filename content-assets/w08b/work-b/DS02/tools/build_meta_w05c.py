# -*- coding: utf-8 -*-
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-OS05-009", "K-OS05-010", "K-OS05-011", "K-OS05-012"]

def cw(rel, h, rows):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(h); w.writerows(rows)

kp = [
["K-OS05-009","OS05","文件系统","9","空闲空间管理","Free Space Management","位图；空闲链表；成组链接；计数法","HARD","E","能计算位图容量与定位，并比较四类空闲管理方法","K-OS05-008","K-OS05-010","W05c","OS05-M04","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-002;SRC-008","DRAFT","位图1位/块；成组链接组长块不可用；计数法按段。","content-assets/w05c/work-b/OS05/lessons/K-OS05-009.md"],
["K-OS05-010","OS05","文件系统","10","文件系统层次","File System Layers","超级块；inode表；块组；页缓存；块层","HARD","E","能画出文件系统层次并计算块组/元数据容量","K-OS05-009","K-OS05-011","W05c","OS05-M04","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-002;SRC-003","DRAFT","纵向调用链与横向磁盘布局分开；write默认延迟写。","content-assets/w05c/work-b/OS05/lessons/K-OS05-010.md"],
["K-OS05-011","OS05","文件系统","11","虚拟文件系统","Virtual File System","VFS；superblock；dentry；file；操作表","HARD","E","能解释VFS四类对象、路径解析与I/O分派","K-OS05-010","K-OS05-012","W05c","OS05-M05","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-003;SRC-004;SRC-005","DRAFT","VFS是抽象层；dentry非inode；dup共享file。","content-assets/w05c/work-b/OS05/lessons/K-OS05-011.md"],
["K-OS05-012","OS05","文件系统","12","文件系统挂载","Mounting","挂载点；挂载表；命名空间；bind mount","HARD","E","能解释挂载覆盖、路径跨越与卸载EBUSY","K-OS05-011","K-OS05-013","W05c","OS05-M05","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-004;SRC-006;SRC-007","DRAFT","挂载只重定向命名空间；不复制不格式化。","content-assets/w05c/work-b/OS05/lessons/K-OS05-012.md"],
]
cw("knowledge/knowledge-points.csv", ["knowledge_id","chapter_id","chapter_title","sequence","formal_name_zh","formal_name_en","aliases","difficulty","layer","learning_objective","prerequisites","successors","batch","syllabus_item","syllabus_scope","syllabus_evidence","source_refs","status","scope_note","content_path"], kp)

pre = [
["E-OS05-P-031","K-OS05-008","K-OS05-009","REQUIRED","HARD","K-OS05-009-B01","分配需要空闲集合","DRAFT"],
["E-OS05-P-032","K-OS05-005","K-OS05-009","REQUIRED","SOFT","K-OS05-009-B02","inode地址与空闲块","DRAFT"],
["E-OS05-P-033","K-OS05-009","K-OS05-010","REQUIRED","HARD","K-OS05-010-B01","位图属于布局","DRAFT"],
["E-OS05-P-034","K-OS05-009","K-OS05-011","RECOMMENDED","SOFT","K-OS05-011-B01","VFS需知道块层","DRAFT"],
["E-OS05-P-035","K-OS05-010","K-OS05-011","REQUIRED","HARD","K-OS05-011-B01","层次中的抽象层","DRAFT"],
["E-OS05-P-036","K-OS05-010","K-OS05-012","RECOMMENDED","SOFT","K-OS05-012-B01","挂载读取超级块","DRAFT"],
["E-OS05-P-037","K-OS05-011","K-OS05-012","REQUIRED","HARD","K-OS05-012-B01","VFS命名空间","DRAFT"],
["E-OS05-P-038","K-OS05-009","K-OS05-012","RECOMMENDED","SOFT","K-OS05-012-B15","挂载与空闲管理无关但同层","DRAFT"],
["E-OS05-P-039","K-OS05-003","K-OS05-010","RECOMMENDED","SOFT","K-OS05-010-B03","目录是文件","DRAFT"],
["E-OS05-P-040","K-OS05-004","K-OS05-011","RECOMMENDED","SOFT","K-OS05-011-B03","FCB到inode对象","DRAFT"],
["E-OS05-P-041","K-OS05-006","K-OS05-011","RECOMMENDED","SOFT","K-OS05-011-B14","硬链接多dentry","DRAFT"],
["E-OS05-P-042","K-OS05-007","K-OS05-011","RECOMMENDED","SOFT","K-OS05-011-B06","权限检查在VFS","DRAFT"],
["E-OS05-P-043","K-OS05-011","K-OS05-013","REQUIRED","SOFT","K-OS05-013-B01","打开文件表是file对象","DRAFT"],
["E-OS05-P-044","K-OS05-012","K-OS05-013","RECOMMENDED","SOFT","K-OS05-013-B01","打开文件持有mount引用","DRAFT"],
["E-OS05-P-045","K-OS05-010","K-OS05-015","RECOMMENDED","SOFT","K-OS05-015-B01","格式化建立布局","DRAFT"],
]
cw("relations/prerequisites.csv", ["edge_id","from_id","to_id","strength","difficulty","anchor","reason","status"], pre)

targets = ["K-OS05-010","K-OS05-011","K-OS05-012","K-OS05-013","K-OS05-014","K-OS05-015","K-OS05-016","K-OS04-023","K-OS06-001","K-OS03-010","K-OS05-002","K-OS05-003","K-OS05-005","K-OS05-006","K-OS05-007","K-OS05-008"]
cross = []
for i, t in enumerate(targets):
    cross.append([f"L-OS05-X-{33+i:03d}", KIDS[i % 4], t,
                  "OS05" if t.startswith("K-OS05") else "CROSS",
                  "FORWARD_DEPLOY", "DOWNSTREAM" if i % 2 else "UPSTREAM",
                  f"跨章连接 {t}", f"K-OS05-{9+i%4:03d}-B16",
                  "LESSON_DRAFT_EXISTS" if t.startswith("K-OS05") else "PLANNED_NOT_PRODUCED", "DRAFT"])
cw("relations/cross-chapter-links.csv", ["link_id","from_id","to_id","chapter","link_type","direction","reason","anchor","target_artifact_state","status"], cross)

src = [
["SRC-001","Operating Systems: Three Easy Pieces（公开在线）","Remzi/Andrea Arpaci-Dusseau","2023","OSTEP","https://pages.cs.wisc.edu/~remzi/OSTEP/","目录级已核，正文未核","OPEN_TEXTBOOK","第17章Free Space Management、第39–40章；正文未核。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-002","Operating System Concepts（目录级）","Silberschatz et al.","2018","Wiley","https://www.os-book.com/","目录级已核，正文未核","TEXTBOOK_CATALOG","第13–14章；正文未核。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-003","Linux内核文档 VFS","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/filesystems/vfs.html","公开页面已核","KERNEL_DOC","VFS对象与操作表。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-004","Linux man-pages path_resolution(7)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man7/path_resolution.7.html","公开页面已核","MAN_PAGE","路径解析与挂载点跨越。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-005","Linux man-pages open(2)/dup(2)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man2/open.2.html","公开页面已核","MAN_PAGE","打开文件与dup语义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-006","Linux man-pages mount(2)/umount(2)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man2/mount.2.html","公开页面已核","MAN_PAGE","挂载/卸载参数与EBUSY。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-007","Linux man-pages mount_namespaces(7)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man7/mount_namespaces.7.html","公开页面已核","MAN_PAGE","挂载命名空间与传播。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-008","Linux ext4 文档（目录级）","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/filesystems/ext4/","目录级已核","KERNEL_DOC","块组与位图布局。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
]
cw("sources/source-references.csv", ["source_id","title","author","year","publisher","url","page_locator_verified","source_type","notes","copy_status","evidence_status","checked_at"], src)

types = ["ANIMATION","EXPERIMENT","VIDEO","QUESTION_BANK"]
media = []
for i in range(20):
    media.append([f"MR-OS05-{41+i:03d}", KIDS[i % 4], types[i % 4],
                  f"OS05 009–012 教学素材 {i+1}", "DRAFT", "Work C",
                  "PLANNED_NOT_PRODUCED", "NOT_ACCEPTED",
                  "Work C 未生产；本包不宣称媒体可用。"])
cw("media/teaching-requirements.csv", ["requirement_id","knowledge_id","asset_type","title","status","owner","production_state","acceptance_state","note"], media)

cols = [("knowledge_points","knowledge_id","TEXT"),("knowledge_points","title","TEXT"),("examples","prompt","TEXT"),("examples","answer","TEXT"),("terms","term_zh","TEXT"),("terms","term_en","TEXT"),("relations","edge_id","TEXT"),("media","requirement_id","TEXT"),("sources","source_id","TEXT"),("review","misconception_id","TEXT"),("review","card_id","TEXT"),("import","batch","TEXT"),("quality","check_id","TEXT"),("knowledge_points","layer","TEXT"),("knowledge_points","status","TEXT"),("examples","difficulty","TEXT"),("terms","status","TEXT"),("relations","strength","TEXT"),("media","asset_type","TEXT"),("sources","evidence_status","TEXT"),("review","origin","TEXT"),("import","source_type","TEXT"),("quality","dimension","TEXT"),("knowledge_points","batch","TEXT"),("examples","source_type","TEXT"),("media","acceptance_state","TEXT")]
maps = []
for i, (t, c, d) in enumerate(cols):
    maps.append([f"MAP-OS05-{53+i:03d}", t, c, d, "CANDIDATE", f"direct:{c}",
                 "CANDIDATE 仅为候选，不得据此宣称可导入；待 Work C/平台字段确认。", "字段映射候选"])
cw("import/field-mapping.csv", ["mapping_id","target_table","target_column","data_type","status","transform","note","purpose"], maps)

dims = ["内容准确性","编号一致性","来源限定","原创性","格式","边界条件","跨章衔接","术语一致","可检索性"]
check = []
for kid in KIDS:
    for i in range(27):
        check.append([f"EC-OS05-{217+len(check):03d}", kid, f"K-OS05-{kid[-3:]}-B{i%21+1:02d}",
                      dims[i%9], "SELF_CHECK", "SELF_CHECK", "自检仅格式/结构，非独立审稿。"])
cw("quality/editorial-checklist.csv", ["check_id","knowledge_id","anchor","dimension","method","result","note"], check)

print(len(kp), len(pre), len(cross), len(src), len(media), len(maps), len(check))
