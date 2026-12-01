# BKT知识追踪：数学、证据与配置合同（R2）
固定基线 07ffc43b44f9a6e07937f0fa50e8bded42c2642a。继承P16/P17与02证据设计。参考Corbett & Anderson 1994, Knowledge tracing: Modeling the acquisition of procedural knowledge, https://doi.org/10.1007/BF01099821 （出版记录及摘要）；Knowledge Tracing: A Survey https://doi.org/10.1145/3569576 （检索可见四参数及模型说明）；pyBKT教程 https://www.mdpi.com/2624-8611/5/3/770 （检索摘要）；非全文系统综述。经典BKT仅为候选，不是已训练或已验证的研序模型。
## 数学
p=P(K_t=1|history)为当前作答前的隐状态估计；g=P(correct|not learned)，s=P(wrong|learned)，T=P(learn|not learned after opportunity)，初始p0。P(correct)=p(1-s)+(1-p)g。
正确后q=p(1-s)/[p(1-s)+(1-p)g]；错误后q=ps/[ps+(1-p)(1-g)]。在此约定的学习机会转移后p_next=q+(1-q)T。经典无遗忘转移；q与p_next、下一题预测概率三者不同。分母0是模型/观测冲突，不能填0或1。参数合法域[0,1]，生产估计需约束退化、可识别性、g+s<1的解释条件及校准；不硬编码作者值。注意即使错误导致q降低，学习机会转移也可能改变净趋势；不声称错题一定降低下一状态。
## 数据及冷启动
Core有效attempt、skill mapping版本、题/题族、提示暴露、评分版本、条件、时间、validity、sequence、source；先从单技能、H0且有效的客观二值作答验证，不把提示成功、读题时长、缺测或待评当正确/错误；未见/已曝光按条件分层，重复提交同一attempt不增加证据。多技能题不得把整个错题归因到所有技能；可仅保留综合证据或独立子步骤，未来研究多技能模型。开放评分不随意二值化。缺少证据UI显示未知，即使模型内部有先验。训练参数按技能族/人群共享或层级化，按用户/时间/题族分组拆分防泄漏，EM/最大似然多初值候选；比较规则、经验正确率、BKT，报告logloss/Brier/AUC、校准、覆盖、样本及不确定性。只有经审核参数与有效证据才展示模型估计，绝非掌握事实/长期记忆/录取概率。
## 复算与权威
Python以有序有效证据快照计算候选预测，返回evidence_cutoff/model_version/parameter_set_version/skill_version/input_hash、p_prior/p_posterior/p_next、预测概率、样本量、适用/未知原因。Core校验依据版本并保存可追溯投影；同attempt重复不更新，迟到证据、复评、撤回触发从最近合法checkpoint重放，禁止覆盖原答或用旧模型结果污染新投影。算法故障回退证据规则。
## D17及计费
O15候选参数集、模型版本、样本阈值、适用题型、上线比例、校准和回滚；O05/O06技能映射和题型，O19发布，O12费率。不能手动改学生的真实正确率或用调高T伪造掌握。策略变更新版本，历史预测可查，重算另留版本。普通系统例行学情更新的平台承担归属建议待审；学生主动AI分析按D14/D16报价，Owner AI只计量不扣费。算法本身无需外部模型。
## 合成计算
p0=.3,T=.15,g=.2,s=.1，顺序正确、正确、错误、正确；09真实执行的JS算例记录prior、q、next及predict。首次正确q=0.658537, next=0.709756；第三次错误q=0.621259。4项算术断言通过；不能证明参数有效、真实准确率或系统集成。
