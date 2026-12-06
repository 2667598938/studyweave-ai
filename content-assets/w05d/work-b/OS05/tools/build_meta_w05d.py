# -*- coding: utf-8 -*-
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-OS05-013", "K-OS05-014", "K-OS05-015", "K-OS05-016"]

def cw(rel, h, rows):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(h); w.writerows(rows)

kp = [
["K-OS05-013","OS05","文件系统","13","打开文件表","Open File Table","fd；file对象；引用计数；dup；fork","HARD","E","能说明fd/打开文件表/inode三级关系及dup/fork/close语义","K-OS05-011","K-OS05-014","W05d","OS05-M05","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-003;SRC-004;SRC-005","DRAFT","fd是下标；dup共享file；close逐级释放。","content-assets/w05d/work-b/OS05/lessons/K-OS05-013.md"],
["K-OS05-014","OS05","文件系统","14","磁盘调度","Disk Scheduling","FCFS；SSTF；SCAN；C-SCAN；LOOK","HARD","E","能计算各调度算法总寻道并判断饥饿/适用场景","K-OS05-013","K-OS05-015","W05d","OS05-M06","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-002;SRC-006","DRAFT","按柱面算寻道；SCAN到端点，LOOK到最远请求；SSD不适用。","content-assets/w05d/work-b/OS05/lessons/K-OS05-014.md"],
["K-OS05-015","OS05","文件系统","15","磁盘格式化","Disk Formatting","低级格式化；分区；高级格式化；快速格式化","MEDIUM","E","能区分三层格式化并计算元数据容量","K-OS05-014","K-OS05-016","W05d","OS05-M06","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-002;SRC-007","DRAFT","格式化建立元数据；元数据块必须标已用；SSD用TRIM。","content-assets/w05d/work-b/OS05/lessons/K-OS05-015.md"],
["K-OS05-016","OS05","文件系统","16","SSD磨损均衡","SSD Wear Leveling","闪存页/块；FTL；GC；写放大；TRIM","HARD","E","能解释FTL/磨损均衡/GC/TRIM并估算写放大与寿命","K-OS05-015","K-OS06-001","W05d","OS05-M07","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-008","DRAFT","页读写块擦除；FTL映射；静态均衡迁冷数据；TRIM非擦除。","content-assets/w05d/work-b/OS05/lessons/K-OS05-016.md"],
]
cw("knowledge/knowledge-points.csv", ["knowledge_id","chapter_id","chapter_title","sequence","formal_name_zh","formal_name_en","aliases","difficulty","layer","learning_objective","prerequisites","successors","batch","syllabus_item","syllabus_scope","syllabus_evidence","source_refs","status","scope_note","content_path"], kp)

pre = [
["E-OS05-P-046","K-OS05-011","K-OS05-013","REQUIRED","HARD","K-OS05-013-B01","VFS file对象展开","DRAFT"],
["E-OS05-P-047","K-OS05-012","K-OS05-013","RECOMMENDED","SOFT","K-OS05-013-B02","file持有mount引用","DRAFT"],
["E-OS05-P-048","K-OS05-013","K-OS05-014","REQUIRED","HARD","K-OS05-014-B01","I/O请求从file生成","DRAFT"],
["E-OS05-P-049","K-OS05-010","K-OS05-014","REQUIRED","SOFT","K-OS05-014-B01","块设备层","DRAFT"],
["E-OS05-P-050","K-OS05-014","K-OS05-015","REQUIRED","HARD","K-OS05-015-B01","格式化与设备","DRAFT"],
["E-OS05-P-051","K-OS05-009","K-OS05-015","RECOMMENDED","SOFT","K-OS05-015-B03","位图初始化","DRAFT"],
["E-OS05-P-052","K-OS05-015","K-OS05-016","REQUIRED","HARD","K-OS05-016-B01","格式化与SSD","DRAFT"],
["E-OS05-P-053","K-OS05-014","K-OS05-016","RECOMMENDED","SOFT","K-OS05-016-B05","调度匹配介质","DRAFT"],
["E-OS05-P-054","K-OS05-008","K-OS05-014","RECOMMENDED","SOFT","K-OS05-014-B04","分配局部性","DRAFT"],
["E-OS05-P-055","K-OS05-005","K-OS05-013","RECOMMENDED","SOFT","K-OS05-013-B03","inode与file","DRAFT"],
["E-OS05-P-056","K-OS05-006","K-OS05-013","RECOMMENDED","SOFT","K-OS05-013-B14","nlink与f_count","DRAFT"],
["E-OS05-P-057","K-OS05-007","K-OS05-013","RECOMMENDED","SOFT","K-OS05-013-B05","打开权限与锁","DRAFT"],
["E-OS05-P-058","K-OS05-013","K-OS05-016","RECOMMENDED","SOFT","K-OS05-016-B06","写模式影响WA","DRAFT"],
["E-OS05-P-059","K-OS05-016","K-OS06-001","REQUIRED","SOFT","K-OS06-001-B01","SSD作为设备","DRAFT"],
["E-OS05-P-060","K-OS05-015","K-OS06-001","RECOMMENDED","SOFT","K-OS06-001-B01","设备识别","DRAFT"],
]
cw("relations/prerequisites.csv", ["edge_id","from_id","to_id","strength","difficulty","anchor","reason","status"], pre)

targets = ["K-OS05-014","K-OS05-015","K-OS05-016","K-OS06-001","K-OS06-002","K-OS04-023","K-OS03-010","K-OS05-002","K-OS05-003","K-OS05-005","K-OS05-006","K-OS05-007","K-OS05-008","K-OS05-009","K-OS05-010","K-OS05-011"]
cross = []
for i, t in enumerate(targets):
    cross.append([f"L-OS05-X-{49+i:03d}", KIDS[i % 4], t,
                  "OS05" if t.startswith("K-OS05") else "CROSS",
                  "FORWARD_DEPLOY", "DOWNSTREAM" if i % 2 else "UPSTREAM",
                  f"跨章连接 {t}", f"K-OS05-{13+i%4:03d}-B16",
                  "LESSON_DRAFT_EXISTS" if t.startswith("K-OS05") else "PLANNED_NOT_PRODUCED", "DRAFT"])
cw("relations/cross-chapter-links.csv", ["link_id","from_id","to_id","chapter","link_type","direction","reason","anchor","target_artifact_state","status"], cross)

src = [
["SRC-001","Operating Systems: Three Easy Pieces（公开在线）","Remzi/Andrea Arpaci-Dusseau","2023","OSTEP","https://pages.cs.wisc.edu/~remzi/OSTEP/","目录级已核，正文未核","OPEN_TEXTBOOK","第37–38章磁盘、第44章Flash SSD；正文未核。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-002","Operating System Concepts（目录级）","Silberschatz et al.","2018","Wiley","https://www.os-book.com/","目录级已核，正文未核","TEXTBOOK_CATALOG","第11章Mass-Storage、第13章；正文未核。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-003","Linux man-pages open(2)/dup(2)/close(2)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man2/open.2.html","公开页面已核","MAN_PAGE","fd/file/dup/close语义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-004","Linux man-pages fork(2)/fcntl(2)/flock(2)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man2/fork.2.html","公开页面已核","MAN_PAGE","fork继承与锁对象。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-005","Linux 内核 VFS 文档","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/filesystems/vfs.html","公开页面已核","KERNEL_DOC","file对象与引用。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-006","Linux 块层文档","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/block/","公开页面已核","KERNEL_DOC","请求队列与调度。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-007","Linux man-pages mkfs.ext4/mke2fs","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man8/mke2fs.8.html","公开页面已核","MAN_PAGE","格式化参数。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-008","Linux 内核 f2fs/ext4 TRIM 文档（目录级）","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/filesystems/ext4/","目录级已核","KERNEL_DOC","TRIM/discard。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
]
cw("sources/source-references.csv", ["source_id","title","author","year","publisher","url","page_locator_verified","source_type","notes","copy_status","evidence_status","checked_at"], src)

types = ["ANIMATION","EXPERIMENT","VIDEO","QUESTION_BANK"]
media = []
for i in range(20):
    media.append([f"MR-OS05-{61+i:03d}", KIDS[i % 4], types[i % 4],
                  f"OS05 013–016 教学素材 {i+1}", "DRAFT", "Work C",
                  "PLANNED_NOT_PRODUCED", "NOT_ACCEPTED",
                  "Work C 未生产；本包不宣称媒体可用。"])
cw("media/teaching-requirements.csv", ["requirement_id","knowledge_id","asset_type","title","status","owner","production_state","acceptance_state","note"], media)

cols = [("knowledge_points","knowledge_id","TEXT"),("knowledge_points","title","TEXT"),("examples","prompt","TEXT"),("examples","answer","TEXT"),("terms","term_zh","TEXT"),("terms","term_en","TEXT"),("relations","edge_id","TEXT"),("media","requirement_id","TEXT"),("sources","source_id","TEXT"),("review","misconception_id","TEXT"),("review","card_id","TEXT"),("import","batch","TEXT"),("quality","check_id","TEXT"),("knowledge_points","layer","TEXT"),("knowledge_points","status","TEXT"),("examples","difficulty","TEXT"),("terms","status","TEXT"),("relations","strength","TEXT"),("media","asset_type","TEXT"),("sources","evidence_status","TEXT"),("review","origin","TEXT"),("import","source_type","TEXT"),("quality","dimension","TEXT"),("knowledge_points","batch","TEXT"),("examples","source_type","TEXT"),("media","acceptance_state","TEXT")]
maps = []
for i, (t, c, d) in enumerate(cols):
    maps.append([f"MAP-OS05-{79+i:03d}", t, c, d, "CANDIDATE", f"direct:{c}",
                 "CANDIDATE 仅为候选，不得据此宣称可导入；待 Work C/平台字段确认。", "字段映射候选"])
cw("import/field-mapping.csv", ["mapping_id","target_table","target_column","data_type","status","transform","note","purpose"], maps)

dims = ["内容准确性","编号一致性","来源限定","原创性","格式","边界条件","跨章衔接","术语一致","可检索性"]
check = []
for kid in KIDS:
    for i in range(27):
        check.append([f"EC-OS05-{325+len(check):03d}", kid, f"K-OS05-{kid[-3:]}-B{i%21+1:02d}",
                      dims[i%9], "SELF_CHECK", "SELF_CHECK", "自检仅格式/结构，非独立审稿。"])
cw("quality/editorial-checklist.csv", ["check_id","knowledge_id","anchor","dimension","method","result","note"], check)

print(len(kp), len(pre), len(cross), len(src), len(media), len(maps), len(check))
