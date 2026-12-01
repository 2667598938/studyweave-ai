# FSRS与记忆调度（R2）
参考固定版本Wiki https://github.com/open-spaced-repetition/fsrs4anki/wiki/The-Algorithm/bccece8e7888c8121784ef9d9e8022d4961baf83 （搜索索引提供FSRS-6曲线，打开固定页缓存未命中，未逐项核实完整更新式）；https://github.com/open-spaced-repetition/r-fsrs （检索说明默认decay及归一化）；Ye, Su & Cao 2022, KDD, DOI https://doi.org/10.1145/3534678.3539081 （论文记录/项目入口，非全文复现）。不宣称FSRS-6为当前最新版；正式库版本和许可证、完整状态更新与复现实验待验。
## 记忆模型
D难度、S稳定度（以天计，R(S)=0.9）、R可提取概率；以FSRS-6曲线为固定研究例：R(t,S)=(1+f*t/S)^(-d), f=0.9^(-1/d)-1, d>0,S>0,t>=0。目标保持率r∈(0,1)对应连续间隔I=S*(r^(-1/d)-1)/f。目标不是事实保持率；实际排程还需版本化取整、最小/最大间隔及用户时间。S=7d、d=.1542是合成参数，仅核曲线及逆式，不实现D/S状态更新、同日复习、fuzz或优化器。目标.85/.9/.95对应13.3450/7.0000/2.8179天；提高目标一般缩短间隔、增加负担。09 4项断言实际通过。
## 适用边界
优先词汇、定义、可独立提取的事实和概念卡；数学证明、控制综合题、作文、政治材料论证采用独立题族/技能复测，不能用卡片记忆曲线替代。卡片记忆状态与BKT知识状态分离，不能互乘或平均为统一掌握度。一个事实的多卡片重复曝光需记录，不视为独立迁移。复习前明确先回忆再揭示答案；Again/Hard/Good/Easy按用户评价语义记录（具体库映射待核），客观作答独立保存；不能把自动评分或辅助后正确直接变成Good。没有评价不更新记忆状态。复习迟到按实际时间，不以计划due代替实际reviewed_at；跨设备去重、离线事件时间可信度、时区及同日复习政策需版本化。
## 状态与数据
review_event_id, card/version, learner_ref, reviewed_at, rating, actual_elapsed, prior exposure, source, valid, scheduler_version, parameter_set_version；预测D/S/R、due_candidate、reason、evidence_cutoff。初始化使用已批准库参数或简单固定间隔基线，冷启动说明。重放按实际有效事件顺序，复评/撤回重新计算，保留历史。算法推荐到期日和计划实际安排日分开；排课可以因容量延期但不得重写记忆事件或自动标已复习。积压显示风险和可选调整。
## 验证和Owner
固定间隔基线 vs 固定版本FSRS；用时间切分的真实回忆记录测试logloss/Brier和校准，离线预测不能证明复习负担下降；前瞻试点比较延迟保持与复习次数/时间、失访及可用时间。O15参数集/适用卡片族/目标保持率，O19版本发布，O05卡片模板，O12费率；可调目标与间隔界限需经验证白名单，用户可配置复习负担、拒绝建议。禁止把目标保持率当实际结果。真实生产参数、完整算法库和许可证均未冻结。普通自动调度的平台归属待审，显式AI分析依D14/D16；Owner只计量。

## R2证据复核补充
本轮另外成功打开固定Wiki修订 https://github.com/open-spaced-repetition/awesome-fsrs/wiki/The-Algorithm/5bf70e459e45152d40988c670fa7c4625b5e8577 （2025-07-21编辑；FSRS-6章节明确21参数、w20衰减及R(S)=.9），与09曲线及逆式一致。Anki官方手册 https://docs.ankiweb.net/deck-options.html#fsrs 已打开；FSRS-6只是固定研究基线，当前Wiki存在后续FSRS-7章节，不能混用公式。仍未完整验证状态更新、库版本与许可。
