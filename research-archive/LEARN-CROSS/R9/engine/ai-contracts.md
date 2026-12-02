# 既有动作深化（不增加权威动作数）
所有动作仍是研究候选，不能触发生产执行。用户侧本地与外部独立计量；Owner仅计量不扣费。场景访问必须经过主体、资源、考试锁、用途和版本校验。

| 既有动作 | 研究输入 | 真实输出及拒绝条件 |
|---|---|---|
| S1-ACT-010 | scope_version, query | 搜索知识与来源版本；未证实范围不标覆盖 |
| S1-ACT-011 | knowledge_version, block_id, run_ref | 引用证据；不得补造轨迹；考试锁拒绝 |
| S1-ACT-012 | objective, learner_context_version | 本地恢复或课程草稿；不得直接读取无权资源 |
| S1-ACT-013 | mode, current_session_version | 本人进入独立检验；AI不得代提交 |
| S1-ACT-014 | scene_version, typed_params, generation | 受限计算轨迹及摘要；旧generation丢弃 |
| S1-ACT-015 | run_ref, prediction_prompt | 仅准备预测；本人作答后才揭示答案 |
| S1-ACT-016 | source_refs, objective, budget | 微课预览及引用；超预算拒绝，缺来源降级 |
| S1-ACT-017 | subject, scope_version, skill | 专用任务草稿；用户确认正式动作 |
| O05-ACT-01 | school_scope, version | 覆盖矩阵；未知保留未知 |
| O07-ACT-02 | scene_version, fixture_id | 运行证据及精度报告；未运行不得PASS |

反例：学生要求在模考中展示Q44完整轨迹，应拒绝提示而允许交卷后查看；他人run_ref拒绝；Owner让AI代替独审发布，拒绝；只读动作不得生成正式账本写入；实验已完成但界面切换场景，丢弃旧generation结果。以上为规范反例，非生产测试。
