# -*- coding: utf-8 -*-
from pathlib import Path
import csv
ROOT=Path(__file__).resolve().parent.parent
KIDS=["K-OS04-021","K-OS04-022","K-OS04-023"]
def cw(rel,header,rows):
 p=ROOT/rel; p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("w",encoding="utf-8",newline="") as f:
  w=csv.writer(f,quoting=csv.QUOTE_ALL); w.writerow(header); w.writerows(rows)
kp=[
 ["K-OS04-021","OS04","内存管理","21","工作集模型","Working Set Model","工作集；WSS；窗口","MEDIUM","E","能计算 WSS 并据此分配帧","K-OS04-014;K-OS04-015","K-OS04-022","W04e","OS04-M05","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-002;SRC-006","DRAFT","工作集=最近Δ窗口访问页集合；ΣWSS 是帧预算。","content-assets/w04e/work-b/OS04/lessons/K-OS04-021.md"],
 ["K-OS04-022","OS04","内存管理","22","抖动","Thrashing","抖动；换页；多道程度","MEDIUM","E","能识别抖动并给出降并发方案","K-OS04-021","K-OS04-023","W04e","OS04-M05","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-002;SRC-007","DRAFT","抖动=换页时间压过执行；先降多道程度再优化置换。","content-assets/w04e/work-b/OS04/lessons/K-OS04-022.md"],
 ["K-OS04-023","OS04","内存管理","23","内存映射文件","Memory-mapped Files","mmap；VMA；COW；页缓存","MEDIUM","E","能解释 mmap 缺页、共享/私有与 COW","K-OS04-022","K-OS05-001","W04e","OS04-M06","ITEM_LEVEL","PROVISIONAL_AGAINST_REPRODUCTION","SRC-001;SRC-003;SRC-008","DRAFT","mmap 建 VMA、按需缺页、共享写回、私有 COW。","content-assets/w04e/work-b/OS04/lessons/K-OS04-023.md"],
]
cw("knowledge/knowledge-points.csv",["knowledge_id","chapter_id","chapter_title","sequence","formal_name_zh","formal_name_en","aliases","difficulty","layer","learning_objective","prerequisites","successors","batch","syllabus_item","syllabus_scope","syllabus_evidence","source_refs","status","scope_note","content_path"],kp)
pre=[
 ["E-OS04-P-091","K-OS04-014","K-OS04-021","REQUIRED","HARD","K-OS04-021-B02","请求分页是工作集的前提","DRAFT"],
 ["E-OS04-P-092","K-OS04-015","K-OS04-021","REQUIRED","HARD","K-OS04-021-B02","缺页处理提供访问历史","DRAFT"],
 ["E-OS04-P-093","K-OS04-016","K-OS04-021","RECOMMENDED","SOFT","K-OS04-021-B16","置换算法对比工作集","DRAFT"],
 ["E-OS04-P-094","K-OS04-021","K-OS04-022","REQUIRED","HARD","K-OS04-022-B02","WSS 失衡导致抖动","DRAFT"],
 ["E-OS04-P-095","K-OS04-021","K-OS04-023","RECOMMENDED","SOFT","K-OS04-023-B06","工作集连接页缓存","DRAFT"],
 ["E-OS04-P-096","K-OS04-022","K-OS04-023","REQUIRED","HARD","K-OS04-023-B01","抖动控制影响映射性能","DRAFT"],
 ["E-OS04-P-097","K-OS04-013","K-OS04-021","RECOMMENDED","SOFT","K-OS04-021-B03","段页式提供地址空间","DRAFT"],
 ["E-OS04-P-098","K-OS04-011","K-OS04-023","RECOMMENDED","SOFT","K-OS04-023-B04","TLB 影响映射性能","DRAFT"],
 ["E-OS04-P-099","K-OS04-020","K-OS04-021","RECOMMENDED","SOFT","K-OS04-021-B16","Belady 对比工作集","DRAFT"],
 ["E-OS04-P-100","K-OS04-021","K-OS05-001","RECOMMENDED","SOFT","K-OS04-021-B14","文件系统页缓存","DRAFT"],
 ["E-OS04-P-101","K-OS04-022","K-OS05-008","RECOMMENDED","SOFT","K-OS04-022-B12","文件块分配影响换页","DRAFT"],
 ["E-OS04-P-102","K-OS04-023","K-OS05-002","RECOMMENDED","SOFT","K-OS04-023-B12","目录与文件映射","DRAFT"],
 ["E-OS04-P-103","K-OS04-012","K-OS04-021","RECOMMENDED","SOFT","K-OS04-021-B14","分段地址空间","DRAFT"],
 ["E-OS04-P-104","K-OS04-019","K-OS04-023","RECOMMENDED","SOFT","K-OS04-023-B18","Clock 与页缓存回收","DRAFT"],
 ["E-OS04-P-105","K-OS04-023","K-OS06-001","RECOMMENDED","SOFT","K-OS04-023-B12","设备 I/O 与映射","DRAFT"],
]
cw("relations/prerequisites.csv",["edge_id","from_id","to_id","strength","difficulty","anchor","reason","status"],pre)
cross=[]
targets=["K-OS04-021","K-OS04-022","K-OS04-023","K-OS05-001","K-OS05-002","K-OS05-008","K-OS06-001","K-OS04-014","K-OS04-015","K-OS04-016","K-OS04-019","K-OS04-020","K-OS03-010","K-OS02-010","K-OS01-005","K-OS06-003"]
for i,t in enumerate(targets,1):
 cross.append([f"L-OS04-X-{90+i:03d}",KIDS[(i-1)%3],t,"OS04" if t.startswith("K-OS04") else "CROSS","FORWARD_DEPLOY" if i%2 else "BACKWARD_REFERENCE","UPSTREAM" if i%2 else "DOWNSTREAM",f"跨章连接 {t}",f"K-OS04-{21+(i-1)%3:03d}-B14","LESSON_DRAFT_EXISTS" if t.startswith("K-OS04") else "PLANNED_NOT_PRODUCED","DRAFT"])
cw("relations/cross-chapter-links.csv",["link_id","from_id","to_id","chapter","link_type","direction","reason","anchor","target_artifact_state","status"],cross)
src=[
 ["SRC-001","Operating Systems: Three Easy Pieces（公开在线目录）","Remzi Arpaci-Dusseau / Andrea Arpaci-Dusseau","2023","OSTEP","https://pages.cs.wisc.edu/~remzi/OSTEP/","目录级已核，正文未核","OPEN_TEXTBOOK","公开在线目录；正文未核；未复制正文。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
 ["SRC-002","Operating System Concepts（目录级）","Silberschatz et al.","2018","Wiley","https://www.os-book.com/","目录级已核，正文未核","TEXTBOOK_CATALOG","仅目录/章节标题线索；未复制正文。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
 ["SRC-003","Linux man-pages mmap(2)","Linux man-pages project","2024","man7.org","https://man7.org/linux/man-pages/man2/mmap.2.html","公开页面已核，版本相关","MAN_PAGE","接口语义参考；未复制全文。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
 ["SRC-004","Linux man-pages msync(2)/madvise(2)","Linux man-pages project","2024","man7.org","https://man7.org/linux/man-pages/man2/msync.2.html","公开页面已核，版本相关","MAN_PAGE","同步/建议接口参考。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
 ["SRC-005","Denning 工作集模型原始论文（题录）","Peter J. Denning","1968","ACM","https://dl.acm.org/doi/10.1145/363095.363143","题录级已核，正文未核","PAPER","工作集概念来源；未复制正文。","NO_ORIGINAL_COPY","CATALOG_ONLY","2026-12-06"],
 ["SRC-006","Linux 内核文档 admin-guide/mm","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/admin-guide/mm/","目录级已核","KERNEL_DOC","内存管理/换页公开文档。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
 ["SRC-007","cgroup v2 memory.stat / memory.pressure","Linux Kernel Documentation","2024","kernel.org","https://docs.kernel.org/admin-guide/cgroup-v2.html","公开页面已核","KERNEL_DOC","容器内存指标参考。","NO_ORIGINAL_COPY","PUBLIC_DOC_CHECKED","2026-12-06"],
 ["SRC-008","xv6-riscv 源码（结构参考）","MIT PDOS","2024","GitHub","https://github.com/mit-pdos/xv6-riscv","代码结构已核，未复制","OPEN_SOURCE","只参考页表/内存结构，不复制代码。","NO_ORIGINAL_COPY","CODE_STRUCTURE_CHECKED","2026-12-06"],
]
cw("sources/source-references.csv",["source_id","title","author","year","publisher","url","page_locator_verified","source_type","notes","copy_status","evidence_status","checked_at"],src)
types=["ANIMATION","EXPERIMENT","VIDEO","QUESTION_BANK"]
media=[]
for i in range(20):
 media.append([f"MR-OS04-{81+i:03d}",KIDS[i%3],types[i%4],f"OS04 021–023 教学素材 {i+1}","DRAFT","Work C","PLANNED_NOT_PRODUCED","NOT_ACCEPTED","Work C 未生产；本包不宣称媒体可用。"])
cw("media/teaching-requirements.csv",["requirement_id","knowledge_id","asset_type","title","status","owner","production_state","acceptance_state","note"],media)
mapping=[]
cols=[("knowledge_points","knowledge_id","TEXT"),("knowledge_points","title","TEXT"),("examples","prompt","TEXT"),("examples","answer","TEXT"),("terms","term_zh","TEXT"),("terms","term_en","TEXT"),("relations","edge_id","TEXT"),("media","requirement_id","TEXT"),("sources","source_id","TEXT"),("review","misconception_id","TEXT"),("review","card_id","TEXT"),("import","batch","TEXT"),("quality","check_id","TEXT"),("knowledge_points","layer","TEXT"),("knowledge_points","status","TEXT"),("examples","difficulty","TEXT"),("terms","status","TEXT"),("relations","strength","TEXT"),("media","asset_type","TEXT"),("sources","evidence_status","TEXT"),("review","origin","TEXT"),("import","source_type","TEXT"),("quality","dimension","TEXT"),("knowledge_points","batch","TEXT"),("examples","source_type","TEXT"),("media","acceptance_state","TEXT")]
for i,(t,c,d) in enumerate(cols,1):
 mapping.append([f"MAP-OS04-{i:03d}",t,c,d,"CANDIDATE",f"direct:{c}","CANDIDATE 仅为候选，不得据此宣称可导入；待 Work C/平台字段确认。","字段映射候选"])
cw("import/field-mapping.csv",["mapping_id","target_table","target_column","data_type","status","transform","note","purpose"],mapping)
check=[]
dims=["内容准确性","编号一致性","来源限定","原创性","格式","边界条件","跨章衔接","术语一致","可检索性"]
for kid in KIDS:
 for i in range(36):
  check.append([f"EC-OS04-{len(check)+1:03d}",kid,f"K-OS04-{kid[-3:]}-B{i%21+1:02d}",dims[i%9],"SELF_CHECK","SELF_CHECK","自检仅格式/结构，非独立审稿。"])
cw("quality/editorial-checklist.csv",["check_id","knowledge_id","anchor","dimension","method","result","note"],check)
print("meta",len(kp),len(pre),len(cross),len(src),len(media),len(mapping),len(check))
