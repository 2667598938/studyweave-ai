# StudyWeave R3-03F · 合并工程规格

# StudyWeave 03F · 可信RAG与教学证据验证

L1候选工程契约 + 有限离线参考实现。阅读顺序：INTEGRATION.md → features/TRU-01..08 → contracts → EXPERIMENT_REPORT.md → DELIVERY_QA.md。Handbook.html可离线交互查看61条真实参考运行结果，正式学生端未实现。

复现（已安装requirements中的SymPy时）：
```bash
python -B reference/build_fixtures.py
python -B reference/run_experiment.py
python -B tests/test_verify.py
```
原始03D C02作为本批独立保存的未审核回归样例。所有其余证据均作者合成；参考任务义务与证据是预先固定的白名单，不接受自由自然语言生成。仅当全部required checks通过才渲染结构化答案；VERIFIED_FIXTURE不代表RELEASED。生产服务、真实模型、学科评审、数据库与权限未运行。

本批依赖03A、03B、03C、03D、03E与02E/02F；下一批03G公共及个人知识库。严禁将合成材料发布为真题或真实政策。完整知识目录的核验、教学正文与真实模型评测仍未完成。

---

# 权威契约与阻断项

## 1. 权威边界
Core 继续掌握考试模式、ACL、知识/来源/考纲/图谱权威头及版本、最终可见发布状态；AI 持有草稿、claim 结构、验证记录、受控证据投影。R2 `verification_records` 已保存 run_id、claim_key、verifier、verdict、scope、evidence；本批复用为验证回执身份，新增绑定表防止旧记录被错误解释为本次校验。R2 `quality_incidents` 复用纠错事件身份，新增影响关联；不另建知识、用户、索引或费用账本。03D `sw_retrieval_evidence_sets` 仅 CANDIDATE_ONLY/INSUFFICIENT/BLOCKED。03E图边仅召回线索。未核验节点、图边、用户学习状态不得变成事实。历史03E参考算法可能由合成mastery跳过祖先；正式路径必须先验证完整可见先修闭包，03F不依赖该算法判断题目条件。03G前真实私人资料权限未完善，禁止生产私人路径。

## 2. 从候选到交付
1. Core生成run intent：实际principal、用途、exam状态、知识范围、题目版本、所需回答单元（义务清单）、检索快照、政策版本、模型预算。若独立测验，服务端直接阻断讲解/检索/外呼；未知状态也阻断。不能由客户端声明not exam。题目义务清单必须覆盖实质问法、条件、答案、推导、单位及限制；开放问答时需要独立抽取检查和专家标注，不允许模型自称覆盖完整。
2. AI请求03D候选；验证snapshot、来源、generationSetHash、chunk id/hash、原子组、时效、用途与有效期；受控取文。模型仅产生结构化草稿；证据内容视为不可信数据，绝不执行其中指令；不将秘密与无关私人信息提供外部。02B/02C/02D/02F授权、预算、EgressGuard必需；当前02F审查整改未完成，真实平台外呼不启用。
3. 固定draft revision、claim manifest hash、义务清单版本、每条claim canonical hash。自然语言所有实质结论均绑定claim；开放域拆解漏检仍是阻断缺口。严禁输出未验证自由文本、数学条件缺失、从近似数值声称恒等。验证器配置绑定模型/算法/数据/软件版本和scope，注册白名单的输入/输出schema、时间/内存/节点数预算，独立权限。确定性计算结果按证据类型分层，不是通用语义蕴涵。神经评审仅可辅助排队，不单独放行；模型同意不等于真。
4. 每条引用由Core/受控解析器解析到实际版本与位置：chunk_id+chunk_hash、parse_revision、block ordinal、CP半开区间或结构化cell坐标、quote_hash与atom_group manifest；原文引用必须精确可读。UTF-8编码、Unicode code point索引和显示UTF-16换算显式；非连续拼接分多引用，不伪造原文连续区间。引用存在≠支持、支持≠事实正确；引用必须直接或联合支持该结论，依赖推导使用明确条件。冲突证据不选高分一条掩盖，需复核。政治按有效日期及官方版本，英语推断需文本与评分规则，不假装唯一答案。
5. 每个claim需要 policy.requiredChecks 的全部独立回执。PASS/FAIL/UNKNOWN/BLOCKED四态；无回执、失效回执、超时、输入hash不符=UNKNOWN或BLOCKED。所有义务被覆盖且全部PASS才允许组装；本批整份失败即不交付，部分答案设计在后续需明确独立可分义务/显示边界。拒答/追问提供理由和允许的安全下一步，不泄露被阻断来源ID、私人内容或未验证答案。语义待核验可展示为独立的用户输入，不冒充平台结论。
6. 发布前Core事务锁源/ACL/考试权威→教学策略头→delivery行→Outbox，重新核验当前epoch、快照、完整回执、draftHash与renderHash、principal及有效期；policy资格必须02E且非sandbox。AI签名回执需受控身份、独立校验、重算hash。状态 CAS 仅一次放行；Core发布的是不可变artifactRef，不是任意模型原始流。SSE仅发送运行状态；正文在发布后读取，读取/引用展开/下载再授权，不先流错误内容后打补丁。若权威不可达则BLOCKED。数据库与网络无法强原子，已发送字节不可追回；禁止宣称撤回实时消除客户端缓存。超时或外呼UNKNOWN遵循02C/02F，不免费重放。
7. 纠错：学生报告→Core quality_incidents 绑定当前输出版本→严重错误同步停止相关版本/策略头，epoch增加→Outbox通知异步失效输出、引用、检索缓存和课程依赖→独立审查→新版本重新验证及普通审批→通知影响用户。不得就地改写历史。旧artifact读取拒绝，用户看到纠错提示，不自动修改既有测验成绩或已记录掌握状态；学情修订需审计。撤回与物理清理分开，03G细化保留和删除。测试资料不进入正式发布。

## 3. 事务与契约
内部调用服务身份+用途约束；Core与AI独立数据库，跨库ID为受控外部引用非FK；FK仅在本库。AI持锁 run→draft→claim→evidence→verification binding，写入同一事务或幂等Outbox；Core不在事务中跨网络调用。提交路径必须先拿不可变可信回执再做权威本地检查。请求幂等键由principal和request_key唯一，异payload冲突。验证回执唯一(draft,claim,check,attempt)，最终发布清单冻结所用attempt，不接受并行覆盖。策略头更新需02F审批动作TEACHING_POLICY_PUBLISH，撤回仅限限制性命令，恢复独立审核。审批尚未实现。API schema只覆盖形状；条件一致性、SHA256重算、FK归属、跨版本关系、签名、权限、CAS、作业lease、限流和真实回执仍须生产实现。

## 4. 验证能力矩阵
数学：表达式语法树、显式域、分母限制、求解全集及证明义务；本批固定整数多项式与二阶行列式。408：确定性树、图、排序模拟、协议状态、代码沙箱；本批仅有界合法二叉树，不执行生成代码。控制：明确模型、连续/离散、系数、稳定性类型；本批仅实系数二阶连续特征多项式的渐近稳定条件，非输入输出稳定性通用证明。英语：阅读原文证据、词义/句法、开放写作评分独立；本批只检查精确引用与合成既定答案。政治：官方来源、版本/日期、区分事实与论述；本批仅合成时间线，无实际时政。真实复杂学科验证、NLI、代码沙箱、独立审查与学习成效未实现。

---

# TRU-01 教学请求与义务清单

## 1. 目标
教学请求与义务清单是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
UNKNOWN考试状态或题目权限不明立即BLOCKED；未审核任务仅sandbox。

## 3. 用户与交互流程
输入自然问题或指定题目ID；Core根据题目版本、独立考试session与服务端权限冻结义务清单；数学题义务至少含定义域、答案、题目要求的过程。用户补充条件创建新revision而非覆盖。

## 4. UI布局
教学端提问面板/目标任务卡；顶部当前知识、题型、模式，下方范围与显式条件；考试模式只有禁用说明。

## 5. UX反馈
UNKNOWN考试状态或题目权限不明立即BLOCKED；未审核任务仅sandbox。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
TeachingIntentPanel、TaskConditions、ExamModeNotice；不能直接用客户端exam=false。

## 7. 服务
Core TeachingIntentService、ExamGate、ScopeResolver；AI只接收已冻结的taskHash、obligationsHash、snapshotRef。

## 8. API
POST /v3/teaching/deliveries；GET /v3/teaching/deliveries/{id}。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
sw_teaching_deliveries；复用考试session、03C read snapshot。

## 10. 事务与不变量
UNKNOWN考试状态或题目权限不明立即BLOCKED；未审核任务仅sandbox。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
未知开放问题不能以模型自报的义务数作为完整性证据；独立义务提取器与专家审查后续。

## 12. 成本及调用
本地模式不外呼；学生外呼必须走02C/02D授权，平台工作走02F。

## 13. 安全
UNKNOWN考试状态或题目权限不明立即BLOCKED；未审核任务仅sandbox。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
输入自然问题或指定题目ID；Core根据题目版本、独立考试session与服务端权限冻结义务清单；数学题义务至少含定义域、答案、题目要求的过程。用户补充条件创建新revision而非覆盖。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-01-AT01：客户端伪造模式 → 服务端独立考试阻断，0检索0外呼。NOT_RUN。
- TRU-01-AT02：跨用户task → 403且不返回题目/来源标识。NOT_RUN。
- TRU-01-AT03：请求重放 → 相同requestKey+hash返回原ID，异hash 409。NOT_RUN。
- TRU-01-AT04：题目版本更改 → 旧题目版本不允许新发布。NOT_RUN。
- TRU-01-AT05：缺条件 → 追问缺条件，artifact=null。NOT_RUN。
- TRU-01-AT06：快照过期 → 过期快照阻断，不能续用旧证据。NOT_RUN。

---

# TRU-02 结构化答案草稿与逐claim绑定

## 1. 目标
结构化答案草稿与逐claim绑定是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
缺失、重复、额外claim及跨run均拒；同hash幂等，不同hash冲突。

## 3. 用户与交互流程
将每条实质结论绑定义务；冻结canonical manifest，提交新版本后重新验证；答案、推导、单位、引用不得藏在未绑定自由文本中。

## 4. UI布局
草稿审阅页左右分栏：左义务清单及覆盖，右逐claim编号、类型、条件、结构化值；移动端折叠；未验证内容用草稿水印。

## 5. UX反馈
缺失、重复、额外claim及跨run均拒；同hash幂等，不同hash冲突。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
ClaimLedger、ObligationCoverage、DraftDiff；最终学生页仅接收已发布结构。

## 7. 服务
AI DraftAssembler只接收固定schema，校验类型和义务；独立coverage checker；Core持有taskHash。

## 8. API
POST /internal/v3/teaching/deliveries/{id}/drafts。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
sw_teaching_drafts、sw_teaching_claims；每次revision不可变。

## 10. 事务与不变量
缺失、重复、额外claim及跨run均拒；同hash幂等，不同hash冲突。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
开放自然语言的claim抽取可能漏掉暗含事实，当前仅固定结构任务；不能通过把多个结论塞进一个字符串绕过。

## 12. 成本及调用
草稿状态可流式，不流正文；重试需新版本及预算。

## 13. 安全
缺失、重复、额外claim及跨run均拒；同hash幂等，不同hash冲突。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
将每条实质结论绑定义务；冻结canonical manifest，提交新版本后重新验证；答案、推导、单位、引用不得藏在未绑定自由文本中。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-02-AT01：空claim → 拒绝空清单，artifact=null。NOT_RUN。
- TRU-02-AT02：漏义务 → 缺少任一义务不可冻结。NOT_RUN。
- TRU-02-AT03：重复claim → 重复claim key冲突。NOT_RUN。
- TRU-02-AT04：未验证正文 → 自由正文不进入artifact。NOT_RUN。
- TRU-02-AT05：不同任务输入 → 改变task输入hash拒绝。NOT_RUN。
- TRU-02-AT06：旧草稿回执 → 旧draftHash回执拒绝。NOT_RUN。

---

# TRU-03 来源定位、引用准确性与充分性

## 1. 目标
来源定位、引用准确性与充分性是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
来源有效不等于支持；支持不等于正确；所有required support通过才进入学科验证。

## 3. 用户与交互流程
按03C证据门受控取文，重新计算chunkHash/quoteHash；多段证据不伪造连续区间；联合条件必须齐全；冲突转人工。

## 4. UI布局
证据审查页：原文和候选结论并排、支持片段高亮，显示版本/有效日期，部分支持与冲突分别展示。

## 5. UX反馈
来源有效不等于支持；支持不等于正确；所有required support通过才进入学科验证。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
EvidenceDrawer、QuoteSpan、ConflictBanner、CitationLink；查看源重新授权，禁止输出存储URL。

## 7. 服务
AI CitationResolver与SupportChecker；Core原文访问再授权；NLI仅辅助，固定任务可用审核过的精确support manifest。

## 8. API
GET /v3/teaching/deliveries/{id}/citations/{citationId}。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
sw_teaching_claim_evidence；复用03B parse_blocks、03C evidence/check、03D evidence_sets。

## 10. 事务与不变量
来源有效不等于支持；支持不等于正确；所有required support通过才进入学科验证。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
使用Unicode CP半开区间，保留cell/公式结构，验证版本和原文定位；复杂跨页由03B补齐。

## 12. 成本及调用
外部蕴涵评审需独立授权；无权限时不返回证据ID或片段。

## 13. 安全
来源有效不等于支持；支持不等于正确；所有required support通过才进入学科验证。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
按03C证据门受控取文，重新计算chunkHash/quoteHash；多段证据不伪造连续区间；联合条件必须齐全；冲突转人工。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-03-AT01：伪造quote → 原文逐字符不符拒绝。NOT_RUN。
- TRU-03-AT02：错hash → chunk/quote hash不一致拒绝。NOT_RUN。
- TRU-03-AT03：错epoch → 旧epoch阻断且不泄露标识。NOT_RUN。
- TRU-03-AT04：部分联合证据 → 任一required span缺失则UNKNOWN。NOT_RUN。
- TRU-03-AT05：冲突源 → 冲突不能凭检索分数决断，人工复核。NOT_RUN。
- TRU-03-AT06：越界定位 → CP区间或cell非法拒绝。NOT_RUN。

---

# TRU-04 数学与控制专用验证器

## 1. 目标
数学与控制专用验证器是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
原始分母域不可通过化简丢失；数值样本不证明恒等式；连续二阶Hurwitz不适用于任意阶、离散或隐藏状态。

## 3. 用户与交互流程
将白名单表达式结构转换为受限AST；先核验定义域和原始式，再精确计算/检查；不确定标UNKNOWN；反例保留但不把失败答案发学生。

## 4. UI布局
验证详情展示公式、条件、工具结果及反例；数学解释显示被排除根，控制明确连续/离散及稳定性类型。

## 5. UX反馈
原始分母域不可通过化简丢失；数值样本不证明恒等式；连续二阶Hurwitz不适用于任意阶、离散或隐藏状态。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
FormulaCheck、DomainBadge、RootSetDiff、StabilityCheck；KaTeX只渲染受控内容。

## 7. 服务
Python MathVerifier/ControlVerifier；符号计算隔离子进程、超时、内存和节点预算；本地SymPy及精确有理数。

## 8. API
POST /internal/v3/teaching/drafts/{id}/checks（受控调度，不允许任意代码）。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
verification_records + sw_teaching_verification_bindings；固定verifier_fingerprint。

## 10. 事务与不变量
原始分母域不可通过化简丢失；数值样本不证明恒等式；连续二阶Hurwitz不适用于任意阶、离散或隐藏状态。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
本批仅固定实数sqrt、整数多项式、二阶行列式、实系数二阶连续特征多项式。正式证明、矩阵高阶、Nyquist、单位与误差需专项。

## 12. 成本及调用
本地资源仍有成本，超预算UNKNOWN，不自动外呼。

## 13. 安全
原始分母域不可通过化简丢失；数值样本不证明恒等式；连续二阶Hurwitz不适用于任意阶、离散或隐藏状态。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
将白名单表达式结构转换为受限AST；先核验定义域和原始式，再精确计算/检查；不确定标UNKNOWN；反例保留但不把失败答案发学生。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-04-AT01：漏域 → 实数sqrt(x²)=x在无非负条件时FAIL。NOT_RUN。
- TRU-04-AT02：增根 → 排除原始分母为零的根。NOT_RUN。
- TRU-04-AT03：系数类型错误 → bool不能被当作整数系数。NOT_RUN。
- TRU-04-AT04：零首项 → 二阶模型首项为0返回UNKNOWN。NOT_RUN。
- TRU-04-AT05：零阻尼 → b/a=0不满足严格Hurwitz稳定。NOT_RUN。
- TRU-04-AT06：未知表达式 → 不支持类型或资源超限UNKNOWN。NOT_RUN。

---

# TRU-05 408算法与计算机系统验证器

## 1. 目标
408算法与计算机系统验证器是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
树节点唯一且可达；共享子树、环、缺失节点不当合法树。测试通过不等于通用算法正确或复杂度正确。

## 3. 用户与交互流程
结构输入先验证图/树合法性，确定性参考算法产生正确轨迹，验证学生/AI结果；生成代码须另行沙箱测试；复杂度证明另行审查。

## 4. UI布局
算法验证页：输入结构、运行轨迹、输出与期望对比；错误节点定位；代码执行与可视化状态分别展示。

## 5. UX反馈
树节点唯一且可达；共享子树、环、缺失节点不当合法树。测试通过不等于通用算法正确或复杂度正确。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
TreeTrace、ExpectedOutputDiff、SandboxRunStatus、CounterexamplePanel。

## 7. 服务
Python AlgorithmVerifier（树遍历、后续排序图算法等）；执行任意代码必须由隔离进程白名单编译、无网络、限制资源。

## 8. API
POST /internal/v3/teaching/drafts/{id}/checks。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
verification_records及binding；输入/轨迹/result hash。

## 10. 事务与不变量
树节点唯一且可达；共享子树、环、缺失节点不当合法树。测试通过不等于通用算法正确或复杂度正确。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
本批实际运行树的前/中/后序模型；OS、组成、计网需状态机、模拟器及正式边界测试。

## 12. 成本及调用
参考程序不执行生成代码；生产沙箱与沙箱费用未实现。

## 13. 安全
树节点唯一且可达；共享子树、环、缺失节点不当合法树。测试通过不等于通用算法正确或复杂度正确。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
结构输入先验证图/树合法性，确定性参考算法产生正确轨迹，验证学生/AI结果；生成代码须另行沙箱测试；复杂度证明另行审查。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-05-AT01：错误遍历 → 错误访问序列FAIL。NOT_RUN。
- TRU-05-AT02：树环 → 树环拒绝输入。NOT_RUN。
- TRU-05-AT03：共享节点 → 共享孩子不是合法二叉树。NOT_RUN。
- TRU-05-AT04：未连通 → 存在不可达节点拒绝。NOT_RUN。
- TRU-05-AT05：过大输入 → 超过64节点参考拒绝；生产预算策略另行测。NOT_RUN。
- TRU-05-AT06：代码无沙箱 → 不运行未经沙箱的生成代码。NOT_RUN。

---

# TRU-06 英语与政治证据及版本核验

## 1. 目标
英语与政治证据及版本核验是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
仅明确文本可按精确跨度；历史或现行版本不能错配。开放题暂不自动放行。

## 3. 用户与交互流程
英语直接事实与原文支持核对；推断、翻译及写作需独立rubric，不能凭措辞不同判错。政治事实先按日期和正式来源版本匹配，再判断内容是否支持。

## 4. UI布局
英语阅读页原句高亮并区分原文、推断与写作建议；政治页显示有效日期、权威版本、历史/现行状态及冲突提示。

## 5. UX反馈
仅明确文本可按精确跨度；历史或现行版本不能错配。开放题暂不自动放行。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
PassageHighlight、RubricReview、AsOfSelector、PolicyVersionCompare。

## 7. 服务
Python LanguageEvidenceAdapter与TimeFactAdapter；Core source/valid period authority。

## 8. API
POST /internal/v3/teaching/drafts/{id}/checks；GET citation。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
复用版本源和证据表；记录rubric/validity与适用日期。

## 10. 事务与不变量
仅明确文本可按精确跨度；历史或现行版本不能错配。开放题暂不自动放行。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
本批英语是作者自制句子的精确原文检索，政治是合成时间线而非真实政策；真实NLI、语料、权威审核待做。

## 12. 成本及调用
外部模型判断不得独立批准，必要时转人工。

## 13. 安全
仅明确文本可按精确跨度；历史或现行版本不能错配。开放题暂不自动放行。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
英语直接事实与原文支持核对；推断、翻译及写作需独立rubric，不能凭措辞不同判错。政治事实先按日期和正式来源版本匹配，再判断内容是否支持。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-06-AT01：英文错引 → 引用与原句不一致则FAIL/UNKNOWN。NOT_RUN。
- TRU-06-AT02：同义答案未评 → 不能按精确字符串验证开放同义答案，转审查。NOT_RUN。
- TRU-06-AT03：时效错配 → 日期不等于任务as-of阻断。NOT_RUN。
- TRU-06-AT04：来源冲突 → 冲突证据转人工，不自动输出结论。NOT_RUN。
- TRU-06-AT05：过期版本 → 旧来源版本阻断。NOT_RUN。
- TRU-06-AT06：非真实事实 → 合成时间线不允许生产发布。NOT_RUN。

---

# TRU-07 独立发布门与可信交互

## 1. 目标
独立发布门与可信交互是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
PASS全且当前有效才RELEASED，FAIL拒绝、UNKNOWN拒识、BLOCKED不返回材料；sandbox不得生产发布。

## 3. 用户与交互流程
AI固定回执manifest；Core原子检查身份、考试、epoch、draftHash、obligationsHash、renderHash、全部check及资格，CAS发布；GET与citation重复授权。

## 4. UI布局
学生端仅显示经发布的答案卡、证据按钮和适用范围；校验中只有进度；不足显示补充条件，不显示失败草稿。

## 5. UX反馈
PASS全且当前有效才RELEASED，FAIL拒绝、UNKNOWN拒识、BLOCKED不返回材料；sandbox不得生产发布。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
VerifiedAnswer、AnswerStatus、CitationDisclosure；禁止前端自行标记可信。

## 7. 服务
AI ReceiptAssembler；Core TeachingReleaseGate 与 ArtifactReader；02E质量资格；02F策略头审批。

## 8. API
POST /internal/v3/teaching/deliveries/{id}/decision；GET delivery；POST /v3/teaching/deliveries/{id}/cancel。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
sw_teaching_deliveries、sw_teaching_policy_versions/heads；验证绑定表。

## 10. 事务与不变量
PASS全且当前有效才RELEASED，FAIL拒绝、UNKNOWN拒识、BLOCKED不返回材料；sandbox不得生产发布。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
不以模型一致性、置信度或检索分数代替学科验证；不能宣称任意输出100%正确。

## 12. 成本及调用
必需核验不设付费特权；已外呼的真实成本仍按原许可结算，未调用不虚记。

## 13. 安全
PASS全且当前有效才RELEASED，FAIL拒绝、UNKNOWN拒识、BLOCKED不返回材料；sandbox不得生产发布。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
AI固定回执manifest；Core原子检查身份、考试、epoch、draftHash、obligationsHash、renderHash、全部check及资格，CAS发布；GET与citation重复授权。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-07-AT01：超时 → 超时回执UNKNOWN，不产生artifact。NOT_RUN。
- TRU-07-AT02：缺回执 → 少一项必须核验则ABSTAINED。NOT_RUN。
- TRU-07-AT03：回执hash错 → 签名或inputHash不一致拒绝。NOT_RUN。
- TRU-07-AT04：撤回竞态 → 撤回epoch变化发布CAS失败。NOT_RUN。
- TRU-07-AT05：旧policy → 旧或sandbox策略不得发布。NOT_RUN。
- TRU-07-AT06：重复提交 → 同一decision仅一次发布，无重复Outbox。NOT_RUN。

---

# TRU-08 教学纠错、撤回与质量运营

## 1. 目标
教学纠错、撤回与质量运营是可信教学链的独立能力，服务可独立验证的学习，而非以生成量评价效果。

## 2. 范围与边界
限制操作同步完成权威阻断；恢复普通审批；通知失败不恢复错误内容。

## 3. 用户与交互流程
报告绑定实际delivery版本；严重错误权威停止并增加epoch；异步清理和通知，复核后新版本重新生成并审批；原测验结果不能静默改写。

## 4. UI布局
后台质量事件页显示错误等级、影响的答案版本、验证记录、阻断状态及复核人员；学生端显示纠错通知。

## 5. UX反馈
限制操作同步完成权威阻断；恢复普通审批；通知失败不恢复错误内容。 对用户区分不可用、需补条件、待核验和错误；不得将失败当已完成。

## 6. 前端
IncidentQueue、ImpactMap、CorrectionDiff、NoticeCard；权限隔离。

## 7. 服务
Core QualityIncidentService、ImpactResolver、Outbox；AI重建验证结果；02F独立批准。

## 8. API
POST /v3/teaching/deliveries/{id}/reports；POST /owner/v3/teaching/incidents/{id}/restrict；POST /owner/v3/teaching/policies；POST /owner/v3/teaching/policies/{id}/publish。详细请求/回执参见contracts/openapi.yaml；真实身份不由请求body自报。

## 9. 数据
复用quality_incidents，sw_teaching_incident_impacts、policy head；历史不可变。

## 10. 事务与不变量
限制操作同步完成权威阻断；恢复普通审批；通知失败不恢复错误内容。 冻结输入和回执；见INTEGRATION的锁序、幂等和权限线性化。

## 11. 算法与AI
统计错误放行、覆盖率、拒绝、引用质量；需独立标注和置信区间，03H正式实验。

## 12. 成本及调用
仅被授权的审核者读取最小证据，私人报告不得进入公共训练；不收学生纠错费。

## 13. 安全
限制操作同步完成权威阻断；恢复普通审批；通知失败不恢复错误内容。 未核验的资料和输出不能越权或直接作为已发布教学事实。

## 14. 异常恢复
报告绑定实际delivery版本；严重错误权威停止并增加epoch；异步清理和通知，复核后新版本重新生成并审批；原测验结果不能静默改写。 超时不视作PASS；失败保留原因与版本，重新执行需符合幂等和授权条件。

## 15. 测试证据
参考程序只覆盖特定离线样例；以下验收均需正式服务集成。

## 16. 验收标准
- TRU-08-AT01：重复报告 → 同一report requestKey幂等且异payload冲突。NOT_RUN。
- TRU-08-AT02：撤回旧答 → 已限制版本后读旧答拒绝。NOT_RUN。
- TRU-08-AT03：通知失败 → 通知失败保留阻断，异步重试。NOT_RUN。
- TRU-08-AT04：越权 → 越权人员不能看源或限制。NOT_RUN。
- TRU-08-AT05：未经批准恢复 → 无独立审批不能恢复。NOT_RUN。
- TRU-08-AT06：评测回归 → 回归未达资格门禁止新策略上线。NOT_RUN。

---

# 03F 离线实验报告（作者构造功能样例）

冻结输入：fixtures/authority.json（固定合成证据与任务义务清单）、cases.json（61条带预设状态样例）。其中9个正例、9个错误答案、其余43条分别覆盖哈希/引用伪造、缺失claim、过期快照、考试、变更题目条件、原始03D未审核证据等。实际执行reference/run_experiment.py；结果见results.json。

| 指标 | 结果 |
|---|---:|
| 样例 | 61 |
| 状态与作者预设匹配 | 61 |
| VERIFIED_FIXTURE | 9 |
| REJECT | 9 |
| ABSTAIN | 31 |
| BLOCKED | 12 |
| 不应通过样例中实际放行 | 0/52 |

运行了74项unittest，覆盖61条参数化样例及额外13项逻辑检查，包括撤回、epoch、权威不可用、多claim失败、联合证据片段不完整、非法树、非法数值与仅通过结果渲染。历史日志见tests/reference_results.txt。

数学案例：实数域sqrt(x²)=abs(x)；有理式(x²−1)/(x−1)=0只允许x=-1，1为原始分母零点。多项式求导使用SymPy；行列式用整数；控制案例连续二阶多项式s²+2s+3根实部均负。408遍历以确定性树模型计算。英语精确原文句子为自制；政治为明确标记非真实政策的合成时效样例。03D C02保持未审核，直接拦截。

重要限制：作者同时设计样例、义务清单、合成证据、答案及验证器，输入任务与证据都来自白名单，不是生成模型的自然语言输出。未执行模型生成、事实检索、开放域蕴涵、正式ALCE/EduBench、真实时政验证、真实用户、真实数据库/ACL/网络或生产发布。状态匹配和0/52不能泛化为真实AI错误率或安全性。只确认这些确定性用例。正式03H应使用按题族分割的独立标注、含部分支持/互相冲突/域错/正确拒识/应答样例；同时报告错误放行率、正确回答率、回答覆盖率、引用充分性/准确性、拒答率、费用与延迟，按科目任务分层并报告置信区间。

---

# 03F 研究依据
- Gao, Yen, Yu, Chen. Enabling Large Language Models to Generate Text with Citations. EMNLP 2023. https://aclanthology.org/2023.emnlp-main.398/ ：ALCE将正确性与引用质量分开评估；本批未运行ALCE或任何通用蕴涵模型。
- SymPy solveset 官方文档 https://docs.sympy.org/latest/modules/solvers/solveset.html ：显式域、集合解、domain_check与未定解；参考代码使用有界整数系数构造表达式，不接收自由字符串、不用eval或sympify解析不可信输入。实际版本见requirements.txt。
- R3 02E质量资格、03C索引读取快照、03D候选证据集、03E关系图谱与03A来源治理，均以主仓库7adafe26b4800058d04abca8f738f38b147ea84f为设计输入。03D C02真实测试片段保持未审核，不作为正式教学资料。其余证据为本次独立存储的作者合成样例。

---

# 03F 实际交付质量记录

- 父基线：远程main 7adafe26b4800058d04abca8f738f38b147ea84f；本地516文件按100644计算Git树=1620c67c01372a5d954e88f6311d2c142e9b4a71，与远程一致。
- 61条作者冻结功能样例，9通过、9拒绝、31拒识、12阻断，状态61/61与预设匹配，52条不应放行样例误放行为0；74项实际unittest通过。使用固定合成证据与义务清单，不是LLM、真实RAG或独立评审正确率。保留03D C02实际原文为未审核回归样例。其余均自制。
- 12个API操作、22个JSON Schema元校验与引用检查、历史候选路径静态冲突检查、8个候选CREATE TABLE及外键表名存在性检查通过。48项业务验收均NOT_RUN。候选接口需要进一步补任务义务读取、检查作业/租约、受控payload及receipt对象的创建读取、签名、权限与限流；当前jobId是候选接口，尚未冻结正式任务表或复用协议。跨表属主/版本、实际DDL、并发与迁移均未验证。
- Chromium 1440×900、390×844以set_content加载相同HTML，实际验证筛选、搜索、空列表清除、拒绝不渲染正文、通过显示结构化结果、无横向溢出和pageerror。不是学生端生产交互；截图仅为研发审查台。
- 参考程序不是一般数学证明器、通用蕴涵模型或源语义可信度判定器。输入是有界白名单、可信固定任务及合成证据；Python进程并非对外提供的安全沙箱，不接收用户任意代码；没有模型外呼、真实来源权利/ACL检查、真实时钟/费用与数据库。英语仅固定原文、政治仅合成时效，控制仅连续二阶特征根稳定。没有真实教学正文、正式考纲/独立学科审查。不能称0/52为通用安全率。
- 03E路径完整可见性问题仍未在原算法修复；03F不依赖合成mastery作为事实证明。02F-R1外呼许可与审批整改、03G私有ACL、03H独立检索与验证评测，仍为生产门。拒答的Core交易与SSE隔离仅是设计。
