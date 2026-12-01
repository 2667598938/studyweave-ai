# 03G · 并发、物理清理及引用交付专题
与22共同构成R2研究设计。所有状态与轨迹为手工推演，未运行数据库、分布式系统或对象存储。
## 1. 文档与索引双CAS：不能只检查目标文档
同一owner的完整索引世代包含多个文档。假设活动映射G10={A1,B1}，上传A2和B2并发，分别构建GA={A2,B1}、GB={A1,B2}。若只锁各自doc，后一提交会复活A1。故每次激活请求冻结(owner namespace, membership_version, expected index_head version, every member revision+acl epoch, source/handoff/chunk manifest, build profile)。构建不占数据库长锁；提交必须持有统一owner成员守卫，复核所有成员及head，不允许将仅目标doc的新版本当作全库新状态。
轨迹：GA先提交，A head=A2, index=GA, membership++；GB基于旧head失败；重建GB'={A2,B2}再提交。用户B仍可读B1，候选B2可保持待激活。删除A发生在GB'发布前时，GB'也因成员变化失败；不能恢复A2。旧世代不得直接作为回滚源，必须重新验证所有成员及现行权限；回滚意味着新的一次权威选择，不是改Qdrant alias。
锁序提案：私人owner成员守卫→按稳定doc ID升序锁源/ACL及相关head→03B handoff→03C chunk_set→namespace/head→build→任务/Outbox。既有03C源→head序仍保持；涉及多owner的内部操作先按owner ID排序，MVP不开放跨owner共享。禁止其他入口先锁namespace再请求owner guard。对整库成员的CAS检查要防止新增成员phantom；所有成员变动必须经过守卫。若迁移不能保证锁序，全链私人检索仍禁用。Outbox在Core同一事务写入，消费者按event_id幂等，按aggregate version/epoch忽略旧事件；不跨网络持锁。
## 2. 授权截止点与在途数据
强保证定义为：在撤回权威提交之后发起的任何新授权决定不得允许被撤回内容。不是保证撤回后网络上再无一个字节。检索前生成允许的doc/rev集合并硬过滤；若向量/全文后端无法表达可授权集合，阻断整个受影响namespace，直到干净世代激活，不能先全库取正文后过滤。候选ID、分数及统计也不得直接返回用户。
每次取文、模型发送前、发布前、引用展开及下载开始前，重新校验相应权限与epoch。撤回与外呼之间无法构建跨网络强事务：以受控Egress入口授权检查为线性化边界，记录短期lease、接收方、requestId、发送状态；禁止新发送，尽力取消尚未发送的任务；已发送、供应商留存及客户端缓存不可保证消除。应用代理流可以尽力中断后续块，不承诺追回已传输字节。对有敏感历史引用的旧回答，如果原版本普通升级且仍可历史读，可显示明确历史标识；新教学不再复用该回答；若撤回或删除相关依赖，全文或相应可证明独立段落按03F政策阻断，MVP整份阻断以保守为先。不得仅把引用按钮变灰但仍显示被撤回正文。
## 3. 清理清单不是一次枚举
阶段：REQUESTED→ACCESS_BLOCKED→DRAINING→INVENTORY_RECONCILING→CLEARING→VERIFYING→CLEARED 或 RESTRICTED_RETENTION；FAILED_RETRYABLE不解除访问屏障，UNKNOWN不算清理。对普通文档和账户删除分别独立作用域。
A 接受请求时先冻结依赖预览及版本，若预览后资产发生变化必须重新确认；同一事务标记删除、增加ACL epoch、登记墓碑和Outbox；拒绝所有新写入许可。
B Worker在外部写入前必须取得特定目标的短期、可撤回写入许可，预登记预期目标（包括multipart upload ID/随机前缀、向量世代、解析对象及可能产生的缓存）；写入路径不得绕过登记。撤回后拒绝续租/提交，候选外部写入只能进入不可读staging。不能假定旧worker收到取消通知。
C 等待所有已发出写入许可结束、取消、过期并按存储后端实际能力确认在途状态；过期不等价于已停止写入。无法证明关闭的许可视UNKNOWN。对已登记目标及真实存储库存逐次对账，追加迟到对象并提高inventory_revision；原清单不允许静默覆盖。每类副本各自真实身份，包含所有版本及具体缓存/向量/全文分段。03C sw_index_cleanup_tasks可为子任务，但父case必须等待具体目标证明，不将一个类别ACK当完成。
D 逐目标清理、验证结果，与库存进行再次对账。对象开启版本化时需枚举实际object version及delete marker，普通404或delete marker不证明物理删除；后端延迟、复制、归档和备份未过期需单列。外部供应商无证明时保留限制状态，不承诺清除。
E 完成条件：新写入许可永久阻断；已发出许可已可证明关闭；当前清单与库存一致，无未登记目标；每一目标有可信回执及实际验证；留存已合法审查且独立受限。全清条件不允许UNKNOWN/FAILED/留存项；受限留存终态不是全清，必须设置复核/到期清理。若后续库存发现残留，保持墓碑，case重新进入清理，审计并通知，不恢复访问。
## 4. 恢复与导出
恢复在隔离环境：恢复备份→重放截至当前的删除墓碑与权限事件→验证每个owner成员与active head→库存对账/删除残留→独立审批开放流量。墓碑最小身份必须独立于待删除内容存储，保留期覆盖所有可能恢复的备份；保留期限依据适用政策确定，不保留正文。缺失当前水位时不允许恢复服务。
短期预签名URL不是天然一次性，也不能在应用层撤回授权后保证URL立即失效；优先采用受控代理下载（短期应用票据、原子核销、现行权限），原件上传可采用严格作用域、方法、大小和期限的签名策略，隔离staging；票据泄露须审计。备份/导出对象的真实清理仍按库存对账。是否采用S3兼容实现需后续选型，不从AWS行为推断所有厂商相同。
## 5. 依赖处理示例
学生删除教材A：原件与派生向量清理；AI摘要含A正文→阻断；独立原创笔记N→保留；混合笔记M的原文引用片段→遮蔽并可供本人审查；独立作答T→保留；依赖A错误答案的评分证据S→标失效，学情服务按版本重算，不改写学生原答；导出E含A→撤销旧grant，清理其服务端副本。对用户全账户数据请求另行全量处置，不能沿用普通单资料保留策略。所有日志最小化，无原文。合法留存条件不明确时升级审查，限制服务用途。
## 6. 依据与限制
E25 AWS版本化对象删除：https://docs.aws.amazon.com/AmazonS3/latest/userguide/DeletingObjectVersions.html
E26 AWS预签名URL：https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html
E27 AWS Transactional outbox pattern：https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html
E07 OWASP RAG security：https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html
官方文档支持风险机制、签名有效期及Outbox重复交付，不证明本项目已有这些能力。锁序、代理下载、墓碑、清单闭合均为项目设计推论。数据库锁、队列、外部写入fence、恢复及实际物理清理需后续开发验证，本次未实施。
