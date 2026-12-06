# -*- coding: utf-8 -*-
from pathlib import Path
import csv

ROOT = Path(__file__).resolve().parent.parent
KIDS = ["K-OS06-001", "K-OS06-002", "K-OS06-003", "K-OS06-004"]

def cw(rel, h, rows):
    p = ROOT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(h); w.writerows(rows)

kp = [
["K-OS06-001","OS06","I/O管理","1","I/O控制方式","I/O Control Methods","轮询；中断；DMA；通道","HARD","E","能比较四种I/O控制方式的CPU开销与适用场景","K-OS05-014","K-OS06-002","W06a","OS06-I02","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-002;SRC-005","DRAFT","轮询忙等；中断有现场开销；DMA成块；通道执行程序。","content-assets/w06a/work-b/OS06/lessons/K-OS06-001.md"],
["K-OS06-002","OS06","I/O管理","2","设备驱动","Device Drivers","驱动；字符/块设备；主次设备号；ISR","HARD","E","能说明驱动职责、接口、注册与中断处理流程","K-OS06-001","K-OS06-003","W06a","OS06-I03","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003;SRC-005","DRAFT","驱动是翻译层；字符按字节，块经块层；ISR不可睡眠。","content-assets/w06a/work-b/OS06/lessons/K-OS06-002.md"],
["K-OS06-003","OS06","I/O管理","3","设备独立性","Device Independence","逻辑设备名；物理设备名；设备表；主次号","MEDIUM","E","能解释设备独立性的层次、映射与命名稳定性","K-OS06-002","K-OS06-004","W06a","OS06-I03","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003;SRC-004","DRAFT","统一接口+逻辑名映射；独立性不等于无权限；命名用UUID稳定。","content-assets/w06a/work-b/OS06/lessons/K-OS06-003.md"],
["K-OS06-004","OS06","I/O管理","4","缓冲","Buffering","单缓冲；双缓冲；循环缓冲；回压","HARD","E","能解释缓冲目的、类型与时序，并计算单/双缓冲开销","K-OS06-003","K-OS06-005","W06a","OS06-D01","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-006;SRC-007","DRAFT","缓冲≠缓存；单缓冲串行；双缓冲可重叠；read通常两次拷贝。","content-assets/w06a/work-b/OS06/lessons/K-OS06-004.md"],
]
cw("knowledge/knowledge-points.csv", ["knowledge_id","chapter_id","chapter_title","sequence","formal_name_zh","formal_name_en","aliases","difficulty","layer","learning_objective","prerequisites","successors","batch","syllabus_item","syllabus_scope","syllabus_evidence","source_refs","status","scope_note","content_path"], kp)

pre = [
["E-OS06-P-001","K-OS05-014","K-OS06-001","REQUIRED","SOFT","K-OS06-001-B01","磁盘I/O到控制方式","DRAFT"],
["E-OS06-P-002","K-OS06-001","K-OS06-002","REQUIRED","HARD","K-OS06-002-B01","控制方式由驱动实现","DRAFT"],
["E-OS06-P-003","K-OS06-002","K-OS06-003","REQUIRED","HARD","K-OS06-003-B01","驱动与统一接口","DRAFT"],
["E-OS06-P-004","K-OS06-003","K-OS06-004","REQUIRED","HARD","K-OS06-004-B01","设备独立软件层含缓冲","DRAFT"],
["E-OS06-P-005","K-OS06-001","K-OS06-004","RECOMMENDED","SOFT","K-OS06-004-B05","中断/DMA数据落点","DRAFT"],
["E-OS06-P-006","K-OS06-002","K-OS06-004","RECOMMENDED","SOFT","K-OS06-004-B06","驱动缓冲","DRAFT"],
["E-OS06-P-007","K-OS05-013","K-OS06-002","RECOMMENDED","SOFT","K-OS06-002-B05","fd到驱动","DRAFT"],
["E-OS06-P-008","K-OS05-011","K-OS06-003","RECOMMENDED","SOFT","K-OS06-003-B05","VFS统一接口","DRAFT"],
["E-OS06-P-009","K-OS05-010","K-OS06-002","RECOMMENDED","SOFT","K-OS06-002-B05","块层与驱动","DRAFT"],
["E-OS06-P-010","K-OS05-014","K-OS06-002","RECOMMENDED","SOFT","K-OS06-002-B06","块设备请求队列","DRAFT"],
["E-OS06-P-011","K-OS06-004","K-OS06-005","REQUIRED","HARD","K-OS06-005-B01","单/双/循环展开","DRAFT"],
["E-OS06-P-012","K-OS06-003","K-OS06-006","RECOMMENDED","SOFT","K-OS06-006-B01","逻辑设备到SPOOLing","DRAFT"],
["E-OS06-P-013","K-OS06-003","K-OS06-007","RECOMMENDED","SOFT","K-OS06-007-B01","设备表与分配","DRAFT"],
["E-OS06-P-014","K-OS06-004","K-OS06-008","RECOMMENDED","SOFT","K-OS06-008-B01","缓冲与磁盘缓存","DRAFT"],
["E-OS06-P-015","K-OS06-002","K-OS06-007","RECOMMENDED","SOFT","K-OS06-007-B05","驱动与设备占用","DRAFT"],
]
cw("relations/prerequisites.csv", ["edge_id","from_id","to_id","strength","difficulty","anchor","reason","status"], pre)

targets = ["K-OS06-002","K-OS06-003","K-OS06-004","K-OS06-005","K-OS06-006","K-OS06-007","K-OS06-008","K-OS05-010","K-OS05-011","K-OS05-013","K-OS05-014","K-OS04-023","K-OS03-010","K-OS05-005","K-OS05-009","K-OS06-001"]
cross = []
for i, t in enumerate(targets):
    cross.append([f"L-OS06-X-{1+i:03d}", KIDS[i % 4], t,
                  "OS06" if t.startswith("K-OS06") else "CROSS",
                  "FORWARD_DEPLOY", "DOWNSTREAM" if i % 2 else "UPSTREAM",
                  f"跨章连接 {t}", f"K-OS06-{1+i%4:03d}-B16",
                  "LESSON_DRAFT_EXISTS" if t.startswith("K-OS06") else "PLANNED_NOT_PRODUCED", "DRAFT"])
cw("relations/cross-chapter-links.csv", ["link_id","from_id","to_id","chapter","link_type","direction","reason","anchor","target_artifact_state","status"], cross)

src = [
["SRC-001","Operating Systems: Three Easy Pieces（公开在线）","Remzi/Andrea Arpaci-Dusseau","2023","OSTEP","https://pages.cs.wisc.edu/~remzi/OSTEP/","目录级已核，正文未核","OPEN_TEXTBOOK","第36章I/O Devices、第40章Caching；正文未核。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-002","Operating System Concepts（目录级）","Silberschatz et al.","2018","Wiley","https://www.os-book.com/","目录级已核，正文未核","TEXTBOOK_CATALOG","第6章I/O Systems、第11章；正文未核。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
["SRC-003","Linux man-pages read(2)/write(2)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man2/read.2.html","公开页面已核","MAN_PAGE","读写/拷贝语义。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-004","Linux 内核 VFS 文档","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/filesystems/vfs.html","公开页面已核","KERNEL_DOC","设备文件与VFS对象。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-005","xv6-riscv 源码/文档","MIT PDOS","2024","GitHub","https://github.com/mit-pdos/xv6-riscv","代码结构已核，未复制","OPEN_SOURCE","第5章中断与驱动。","NO_ORIGINAL_COPY","CODE_STRUCTURE_CHECKED","2026-12-06"],
["SRC-006","Linux 块层文档","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/block/","公开页面已核","KERNEL_DOC","请求队列与缓冲。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-007","Linux man-pages ioctl(2)","Linux man-pages","2024","man7.org","https://man7.org/linux/man-pages/man2/ioctl.2.html","公开页面已核","MAN_PAGE","设备控制接口。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
["SRC-008","Linux 内核设备模型文档（目录级）","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/driver-api/","目录级已核","KERNEL_DOC","driver/device模型。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
]
cw("sources/source-references.csv", ["source_id","title","author","year","publisher","url","page_locator_verified","source_type","notes","copy_status","evidence_status","checked_at"], src)

types = ["ANIMATION","EXPERIMENT","VIDEO","QUESTION_BANK"]
media = []
for i in range(20):
    media.append([f"MR-OS06-{1+i:03d}", KIDS[i % 4], types[i % 4],
                  f"OS06 001–004 教学素材 {i+1}", "DRAFT", "Work C",
                  "PLANNED_NOT_PRODUCED", "NOT_ACCEPTED",
                  "Work C 未生产；本包不宣称媒体可用。"])
cw("media/teaching-requirements.csv", ["requirement_id","knowledge_id","asset_type","title","status","owner","production_state","acceptance_state","note"], media)

cols = [("knowledge_points","knowledge_id","TEXT"),("knowledge_points","title","TEXT"),("examples","prompt","TEXT"),("examples","answer","TEXT"),("terms","term_zh","TEXT"),("terms","term_en","TEXT"),("relations","edge_id","TEXT"),("media","requirement_id","TEXT"),("sources","source_id","TEXT"),("review","misconception_id","TEXT"),("review","card_id","TEXT"),("import","batch","TEXT"),("quality","check_id","TEXT"),("knowledge_points","layer","TEXT"),("knowledge_points","status","TEXT"),("examples","difficulty","TEXT"),("terms","status","TEXT"),("relations","strength","TEXT"),("media","asset_type","TEXT"),("sources","evidence_status","TEXT"),("review","origin","TEXT"),("import","source_type","TEXT"),("quality","dimension","TEXT"),("knowledge_points","batch","TEXT"),("examples","source_type","TEXT"),("media","acceptance_state","TEXT")]
maps = []
for i, (t, c, d) in enumerate(cols):
    maps.append([f"MAP-OS06-{1+i:03d}", t, c, d, "CANDIDATE", f"direct:{c}",
                 "CANDIDATE 仅为候选，不得据此宣称可导入；待 Work C/平台字段确认。", "字段映射候选"])
cw("import/field-mapping.csv", ["mapping_id","target_table","target_column","data_type","status","transform","note","purpose"], maps)

dims = ["内容准确性","编号一致性","来源限定","原创性","格式","边界条件","跨章衔接","术语一致","可检索性"]
check = []
for kid in KIDS:
    for i in range(27):
        check.append([f"EC-OS06-{1+len(check):03d}", kid, f"K-OS06-{kid[-3:]}-B{i%21+1:02d}",
                      dims[i%9], "SELF_CHECK", "SELF_CHECK", "自检仅格式/结构，非独立审稿。"])
cw("quality/editorial-checklist.csv", ["check_id","knowledge_id","anchor","dimension","method","result","note"], check)

print(len(kp), len(pre), len(cross), len(src), len(media), len(maps), len(check))
