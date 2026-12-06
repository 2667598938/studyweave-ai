# -*- coding: utf-8 -*-
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-OS06-005", "K-OS06-006", "K-OS06-007", "K-OS06-008"]

def cw(rel, h, rows):
    p = ROOT / rel; p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL); w.writerow(h); w.writerows(rows)

kp = [
["K-OS06-005","OS06","I/O管理","5","单缓冲、双缓冲与循环缓冲","Single/Double/Circular Buffering","单缓冲；双缓冲；循环缓冲；环形缓冲","HARD","D","能区分三种缓冲结构并计算单/双缓冲稳态时间","K-OS06-004","K-OS06-006","W06b","OS06-D01","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-005","DRAFT","单缓冲互斥；双缓冲交替；循环缓冲N槽+count；长期速率差不能靠容量消除。","content-assets/w06b/work-b/OS06/lessons/K-OS06-005.md"],
["K-OS06-006","OS06","I/O管理","6","SPOOLing","SPOOLing","假脱机；输入井；输出井；虚拟设备","MEDIUM","D","能说明SPOOLing四层结构、提交/输出流程与容量边界","K-OS06-003;K-OS06-005","K-OS06-007","W06b","OS06-D03","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-006","DRAFT","磁盘井+后台进程；提交与打印解耦；独占设备虚拟共享；非实时。","content-assets/w06b/work-b/OS06/lessons/K-OS06-006.md"],
["K-OS06-007","OS06","I/O管理","7","设备分配","Device Allocation","设备分配；SDT；DCT；COCT；CHCT；LUT","HARD","D","能画出四张表链路并说明独占/共享/虚拟设备的分配与死锁边界","K-OS06-002;K-OS06-003","K-OS06-008","W06b","OS06-D02","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-007","DRAFT","能力过滤→选择→整链占用→释放唤醒；静态/动态；顺序申请防环。","content-assets/w06b/work-b/OS06/lessons/K-OS06-007.md"],
["K-OS06-008","OS06","I/O管理","8","磁盘缓存","Disk Cache","磁盘缓存；页缓存；缓冲区缓存；写回；写直达","MEDIUM","D","能计算命中率对平均访问时间的影响并说明写回一致性边界","K-OS06-004;K-OS06-005","K-OS05-014","W06b","OS06-D01","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-002;SRC-008","DRAFT","缓存是副本；命中率×未命中代价主导；写回有脏页窗口；fsync/O_DIRECT边界。","content-assets/w06b/work-b/OS06/lessons/K-OS06-008.md"],
]
cw("knowledge/knowledge-points.csv", ["knowledge_id","chapter_id","chapter_title","sequence","formal_name_zh","formal_name_en","aliases","difficulty","layer","learning_objective","prerequisites","successors","batch","syllabus_item","syllabus_scope","syllabus_evidence","source_refs","status","scope_note","content_path"], kp)

pre = [
["E-OS06-P-016","K-OS06-004","K-OS06-005","REQUIRED","HARD","K-OS06-005-B01","缓冲总论到三种结构","DRAFT"],
["E-OS06-P-017","K-OS06-005","K-OS06-006","REQUIRED","HARD","K-OS06-006-B01","缓冲到磁盘井","DRAFT"],
["E-OS06-P-018","K-OS06-003","K-OS06-006","REQUIRED","HARD","K-OS06-006-B03","设备独立到虚拟设备","DRAFT"],
["E-OS06-P-019","K-OS06-002","K-OS06-007","REQUIRED","HARD","K-OS06-007-B01","驱动/设备号到分配","DRAFT"],
["E-OS06-P-020","K-OS06-003","K-OS06-007","REQUIRED","HARD","K-OS06-007-B09","逻辑名到物理资源","DRAFT"],
["E-OS06-P-021","K-OS06-004","K-OS06-008","REQUIRED","HARD","K-OS06-008-B01","缓冲到磁盘缓存","DRAFT"],
["E-OS06-P-022","K-OS06-005","K-OS06-008","RECOMMENDED","SOFT","K-OS06-008-B16","缓冲结构复用","DRAFT"],
["E-OS06-P-023","K-OS06-006","K-OS06-007","RECOMMENDED","SOFT","K-OS06-007-B10","SPOOLing与逻辑设备分配","DRAFT"],
["E-OS06-P-024","K-OS05-014","K-OS06-008","RECOMMENDED","SOFT","K-OS06-008-B16","磁盘调度与缓存","DRAFT"],
["E-OS06-P-025","K-OS05-013","K-OS06-008","RECOMMENDED","SOFT","K-OS06-008-B11","fd到页缓存","DRAFT"],
["E-OS06-P-026","K-OS05-011","K-OS06-007","RECOMMENDED","SOFT","K-OS06-007-B18","VFS设备文件","DRAFT"],
["E-OS06-P-027","K-OS06-006","K-OS06-008","RECOMMENDED","SOFT","K-OS06-008-B16","输出井与回写","DRAFT"],
["E-OS06-P-028","K-OS05-010","K-OS06-007","RECOMMENDED","SOFT","K-OS06-007-B04","块层与控制器","DRAFT"],
["E-OS06-P-029","K-OS04-023","K-OS06-008","RECOMMENDED","SOFT","K-OS06-008-B07","页面替换与缓存替换","DRAFT"],
["E-OS06-P-030","K-OS06-007","K-OS06-008","RECOMMENDED","SOFT","K-OS06-008-B16","设备链与缓存层","DRAFT"],
]
cw("relations/prerequisites.csv", ["edge_id","from_id","to_id","strength","difficulty","anchor","reason","status"], pre)

targets = ["K-OS06-006","K-OS06-007","K-OS06-008","K-OS05-010","K-OS05-011","K-OS05-013","K-OS05-014","K-OS04-021","K-OS04-023","K-OS06-001","K-OS06-002","K-OS06-003","K-OS06-004","K-OS07-001","K-OS06-005","K-OS05-009"]
cross = []
for i, t in enumerate(targets):
    cross.append([f"L-OS06-X-{17+i:03d}", KIDS[i % 4], t,
                  "OS06" if t.startswith("K-OS06") else "CROSS",
                  "FORWARD_DEPLOY", "DOWNSTREAM" if i % 2 else "UPSTREAM",
                  f"跨章连接 {t}", f"K-OS06-{5+i%4:03d}-B16",
                  "LESSON_DRAFT_EXISTS" if t.startswith("K-OS06") else "PLANNED_NOT_PRODUCED", "DRAFT"])
cw("relations/cross-chapter-links.csv", ["link_id","from_id","to_id","chapter","link_type","direction","reason","anchor","target_artifact_state","status"], cross)

src = [
["SRC-001","Operating Systems: Three Easy Pieces（公开在线）","Remzi/Andrea Arpaci-Dusseau","2023","OSTEP","https://pages.cs.wisc.edu/~remzi/OSTEP/","目录级已核，正文未核","OPEN_TEXTBOOK","第36章I/O Devices、第40章Caching；正文未核。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-002","Operating System Concepts（目录级）","Silberschatz et al.","2018","Wiley","https://www.os-book.com/","目录级已核，正文未核","TEXTBOOK_CATALOG","第6章I/O Systems、第11章；正文未核。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-003","Linux man-pages read(2)/write(2)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man2/read.2.html","公开页面已核","MAN_PAGE","读写/拷贝语义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-004","Linux 内核 VFS 文档","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/filesystems/vfs.html","公开页面已核","KERNEL_DOC","设备文件与VFS对象。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-005","xv6-riscv 源码/文档","MIT PDOS","2024","GitHub","https://github.com/mit-pdos/xv6-riscv","代码结构已核，未复制","OPEN_SOURCE","console/文件缓冲结构。","NO_ORIGINAL_COPY","CODE_STRUCTURE_CHECKED","2026-12-06"],
["SRC-006","CUPS 打印队列文档（目录级）","OpenPrinting","2024","OpenPrinting","https://www.cups.org/","目录级已核","OPEN_DOC","打印队列与调度旁证。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-007","Linux 内核驱动/设备模型文档（目录级）","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/driver-api/","目录级已核","KERNEL_DOC","driver/device模型。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-008","Linux man-pages fsync(2)/open(2) O_DIRECT","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man2/fsync.2.html","公开页面已核","MAN_PAGE","持久化与直接I/O语义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
]
cw("sources/source-references.csv", ["source_id","title","author","year","publisher","url","page_locator_verified","source_type","notes","copy_status","evidence_status","checked_at"], src)

types = ["ANIMATION","EXPERIMENT","VIDEO","QUESTION_BANK"]
media = []
for i in range(20):
    media.append([f"MR-OS06-{21+i:03d}", KIDS[i % 4], types[i % 4],
                  f"OS06 005–008 教学素材 {i+1}", "DRAFT", "Work C",
                  "PLANNED_NOT_PRODUCED", "NOT_ACCEPTED",
                  "Work C 未生产；本包不宣称媒体可用。"])
cw("media/teaching-requirements.csv", ["requirement_id","knowledge_id","asset_type","title","status","owner","production_state","acceptance_state","note"], media)

cols = [("knowledge_points","knowledge_id","TEXT"),("knowledge_points","title","TEXT"),("examples","prompt","TEXT"),("examples","answer","TEXT"),("terms","term_zh","TEXT"),("terms","term_en","TEXT"),("relations","edge_id","TEXT"),("media","requirement_id","TEXT"),("sources","source_id","TEXT"),("review","misconception_id","TEXT"),("review","card_id","TEXT"),("import","batch","TEXT"),("quality","check_id","TEXT"),("knowledge_points","layer","TEXT"),("knowledge_points","status","TEXT"),("examples","difficulty","TEXT"),("terms","status","TEXT"),("relations","strength","TEXT"),("media","asset_type","TEXT"),("sources","evidence_status","TEXT"),("review","origin","TEXT"),("import","source_type","TEXT"),("quality","dimension","TEXT"),("knowledge_points","batch","TEXT"),("examples","source_type","TEXT"),("media","acceptance_state","TEXT")]
maps = []
for i, (t, c, d) in enumerate(cols):
    maps.append([f"MAP-OS06-{1+i:03d}", t, c, d, "CANDIDATE", f"direct:{c}",
                 "CANDIDATE 仅为候选，不得据此宣称可导入；待平台字段确认。", "字段映射候选"])
cw("import/field-mapping.csv", ["mapping_id","target_table","target_column","data_type","status","transform","note","purpose"], maps)

dims = ["内容准确性","编号一致性","来源限定","原创性","格式","边界条件","跨章衔接","术语一致","可检索性"]
check = []
for kid in KIDS:
    for i in range(27):
        check.append([f"EC-OS06-{109+len(check):03d}", kid, f"K-OS06-{kid[-3:]}-B{i%21+1:02d}",
                      dims[i%9], "SELF_CHECK", "SELF_CHECK", "自检仅格式/结构，非独立审稿。"])
cw("quality/editorial-checklist.csv", ["check_id","knowledge_id","anchor","dimension","method","result","note"], check)

print(len(kp), len(pre), len(cross), len(src), len(media), len(maps), len(check))
