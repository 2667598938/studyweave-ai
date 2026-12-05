# 交付 Work C：OS04–OS06 教学资产说明

> Work A / W02 / `content-assets/w02/work-a`｜只给需求与边界，不做动画/实验/题库
>
> 状态：**DRAFT ｜ NOT_REVIEWED ｜ NOT_IMPORTABLE**


## 一、先读什么

1. `os04-06-research-outline.md` — 三章教学簇、顺序、来源强度。
2. `knowledge-catalog.csv` — 47 点状态；先筛 `SOURCE_MAPPED_PRIMARY`。
3. `missing-evidence.csv` — 6 个 TOC_ONLY 点不要做“精确轨迹”动画。
4. `exam-question-mapping.csv` — 25 题只作教学映射，无官方答案。
5. `formula-source-clues.csv` — 公式线索；`CLUE_ONLY` 不得直接驱动实验。

## 二、你方当前进度

- Work C W02 分支 HEAD `7da4174`，W02a 只覆盖 OS03 K-001..006；W02b/c 未生产。本批 OS04–OS06 研究不要求你方立即消费。
- 等你方推进到 OS04 时，再用本批 `os04-source-map.csv` 与 `os04-06-research-outline.md`。

## 三、可优先设计的教学资产

| 资产簇 | 候选点 | 形态建议 | 风险 |
| --- | --- | --- | --- |
| 地址翻译 | OS04-001/002/008/009/011 | 分页地址拆分、页表查询、TLB命中/未命中动画 | 低 |
| 缺页与置换 | OS04-014/015/016/017/018/020 | 缺页控制流、OPT/FIFO/LRU访问串演示、Belady反例 | 中（访问串需自编） |
| 分段/段页式 | OS04-012/013 | 段表查询、段页式两级拆分 | 中（段页式教材正文缺） |
| mmap | OS04-023 | 文件映射到虚拟地址、缺页调入 | 低 |
| inode/链接 | OS05-005/006 | inode与目录项、硬/软链接解析 | 低 |
| VFS/挂载 | OS05-011/012 | VFS对象、挂载点接入命名空间 | 低（Linux实现） |
| 空闲空间 | OS05-009 | 位图分配/回收 | 低 |
| 磁盘调度 | OS05-014 | FCFS/SSTF/SCAN/C-SCAN磁头轨迹 | LEGACY，标注历史拓展 |
| I/O控制 | OS06-001 | 轮询/中断/DMA三条时间轴 | 低 |
| 驱动 | OS06-002 | 驱动抽象与设备交互 | 低 |

## 四、暂缓或只做概念级

- OS04-005/006（首次/最佳适应）、OS04-019（CLOCK）：只有教材目录；不要做精确分配/扫描轨迹。
- OS06-005（单/双/循环缓冲）：不要给缓冲时序数值；只能做概念对比分镜。
- OS06-006（SPOOLing）、OS06-007（设备分配）：不要画“已实现系统”或真实队列；只能做结构示意。

## 五、状态标签

| 标签 | 用法 |
| --- | --- |
| `DESIGN_ONLY` / `NOT_RENDERED` | 有分镜/时间轴，无组件 |
| `SCRIPT_ONLY` / `DESIGN_TIMING` | 有脚本/字幕，无视频 |
| `GUIDE_ONLY_NOT_IMPLEMENTED` | 只有实验指导书，无运行时 |
| `REFERENCE_IMPL_UNVERIFIED` | 有参考模型/内部复算，未独立验收 |
| `DRAFT_INTERNAL` / `NOT_REVIEWED` | 内容已生成，未学科审核 |
| `NOT_IMPORTABLE` | 缺契约/外键/API |

## 六、硬约束

1. 不得直接复用汤小丹/OSTEP/xv6 插图；所有图原创重绘。
2. 不得把 25 道真题映射当作官方答案；不得复制题面大段。
3. 不得把 `CLUE_ONLY` 公式当作已验收公式；单/双缓冲公式暂缓。
4. 不得把 LEGACY 磁盘调度/SSD 写成 2027 主线。
5. 不得声称动画已渲染、实验已运行、视频已生成、题库已校验。
6. 输出目录用 `content-assets/w0X/work-c/...`，不覆盖本批文件。

## 七、机器校验建议

```bash
cd content-assets/w02/work-a
python3 tools/validate_w02.py
```

校验 47 点覆盖、来源映射闭合、CSV/JSONL 可解析、SHA256；格式通过不等于教学正确。
