# ACTIVE · 主动学习与AI辅助渐隐专项
归属 P06/P07/P08/P11/P12/P13/P16–P19/P29/P34；优先级 P0。

## 教学目标与路径
自由阅读、快速答疑、基础精讲、强化、冲刺、诊断补弱、苏格拉底、费曼、严格测验、可视化、研究模式独立于模型选择。每个知识点有 learning_objective、prerequisite_ids、misconception_ids、approved_examples、assessment_blueprint、review_policy。微课以2–5分钟小段为建议而非强制时长；用户可选择节奏、暂停、恢复、跳过已会内容。拒绝用强制签到、无关动效、随机奖励刺激时长。

## 会话状态机
INIT→DIAGNOSE→EXPLAIN→PREDICT→EXPERIMENT→GUIDED_PRACTICE→INDEPENDENT→FEEDBACK→REVIEW_SCHEDULED→COMPLETED；PAUSED可从任一活动状态进入并恢复上次提交版本；ABANDONED不等于未掌握；EXPIRED仅用于过期会话。已掌握可跳到INDEPENDENT。服务端检查合法转换、session.version、考试模式；每次事件有client_event_id去重。模型不能自行把状态置COMPLETED。独立测验开始时冻结题目版本和工具清单，答案服务不返回解析，所有AI入口均读取assessment scope；退出后再提供反馈。不能保证用户未使用外部AI，独立条件按平台可观测范围描述。

## 提示阶梯与自适应决策
|级别|教学行为|证据与转换|
|---|---|---|
|H0|不提示，独立作答|记录首次作答、时间、版本、是否离开测验|
|H1|指出相关概念或方向，不泄露关键步骤|用户主动求助或明确卡住|
|H2|给部分步骤/反例/图示|仍错误，保留用户已有正确步骤|
|H3|完整讲解与示范|用户选择查看；不计独立通过|
下一轮用等难度新题重新尝试H0。支架渐隐由证据驱动，允许恢复帮助，不按固定次数机械降低。首次独立通过≠长期掌握；用延迟复测和迁移任务验证。提示成本可由已审内容/规则承担；主动高成本AI明确预算，不把必要质量验证另收费。

## 状态与数据
Java权威：learning_sessions(id,user_id,knowledge_version,mode,state,version,policy_version,checkpoint), learning_events(id,client_event_id,session_id,type,payload,occurred_at), attempts(id,question_version,session_id,first_answer,score,assistance_level,condition), review_tasks(id,knowledge_id,due_at,source_attempt_id)。个人状态按事实、用户自评、推断分开，推断含证据ID及不确定性。Python接收最小证据，策略建议不直接改状态。
接口候选：POST /learning/sessions；POST /learning/sessions/{id}/events (If-Match,client_event_id)；POST /assessments/{id}/submit；GET /learning/sessions/{id}/resume；POST /review/schedule。SSE推送下一步草稿，不允许重复发题或重复写作答。

## 五方向代表教学单元
|单元|预测/实验|独立测试|复测与错误处理|
|---|---|---|---|
|408 栈|预测出栈序列，Push/Pop，自定义容量|陌生合法序列判断|错误回放、换序列；空栈拒绝|
|数学 行列式|预测面积及方向，拖矩阵、寻找秩1|计算新矩阵并解释退化|定义域与数值容差；迁移到面积|
|控制 二阶系统|预测阻尼与超调，改变ζ/ωn|解释指定欠阻尼模型的响应|适用范围、稳定性条件|
|英语 长难句|圈主谓宾、重组从句|新句找主干及证据|允许多个合理分析；人工rubric|
|政治 概念辨析|从已审核材料提取关键词并匹配理论|新材料独立归纳|来源、年份、主观评分rubric|

## 指标与实验
主指标：独立测验得分（预先规定题型、难度与评分规则）、延迟复测得分、迁移得分；次指标：学习完成率、达到等价水平所需时间、主观负担和帮助使用比例。按用户/知识点划分，记录样本量和区间；辅助成绩与独立成绩不直接相减为依赖率。先20–30名自愿试点两周验证流程与测量，不用于宣称因果或录取率；正式研究按效应量做功效分析，随机分组、等价内容、预注册、知情同意和必要伦理审查。对照传统图文、视频、通用AI、互动、互动+自适应提示、互动+渐隐；资源不足先做两组。

## 强制验收
ACTIVE-T01 刷新/断网恢复不丢作答；T02 重复client_event_id只记一次；T03 严格模式所有页面和工具不能返回答案；T04 查看完整提示后不计独立证据；T05 延迟题不同于原题且测相同考点；T06 错误用户可继续学习不被锁死；T07 无AI仍能完成已审核课程；T08 低证据学情显示未知；T09 人工评分与自动评分差异可申诉；T10 试点记录实际用户许可、样本及缺失情况。每项必须提供原始事件、测试命令、环境、实际/预期和版本。
