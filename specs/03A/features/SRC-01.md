# SRC-01 · 来源登记与目录

状态：L1候选工程设计；未实现生产业务。

## 1. 产品需求

内容编辑需要先发现资料，再判断它的来源是否可靠；平台所有者需要能够定位每个候选文件，而不是只看到仓库名。

## 2. 功能边界

登记一条具体资源：网页、Git固定提交下的文件、合同授权原件、原创稿件、官方信息页。仓库目录只作为待调查线索，不作为授权单元。只登记URL、标题、著作者等非内容元数据；未知权利不下载正文、不预览全文、不索引。私有学生文档走03G，不得借此转为公共语料。

## 3. UI视觉规格

A02/O05下新增二级页「来源目录」，桌面1440宽：左导航224、工作区自适应、详情抽屉420；顶栏路径与搜索，过滤行含科目、来源类型、审核态、到期态，主列表标题/资源类型/定位/权利状态/最近检查/操作，底部游标分页。新建表单分基本信息、精确定位、证据链接三段，Git必须显示commit与path；空态给出登记来源按钮，未知权利用橙色文字+图标，不用大图占位。390宽改列表与全屏详情，表单标签在字段上方。

## 4. UX与业务操作路径

编辑提交→服务端规范化→重复检测→创建候选条目与BLOCKED权利头→跳转详情→发起授权审核。仅编辑非实质元数据；URL、文件路径或固定版本变化新建条目，不覆盖原标识。重复提交返回原ID，异载荷同幂等键409。

## 5. 前端实现

SourceCatalogPage、SourceFilterBar、SourceRegisterDrawer、SourceDetail；props subjectCode?, filters, cursor；emit register(payload), filterChange, select(id), retry。Pinia只存筛选、页游标与抽屉选中项，服务器是权威。保存后invalidate目录；输入校验与服务端一致，失败保留草稿。

## 6. 后端实现

Java SourceCatalogController→SourceCatalogService→ResourceIdentityNormalizer→SourceCatalogRepository。事务插入kg_source_items、kg_rights_heads和outbox；稳定标识sha256按UTF8规范化JSON计算。查询投影联接权利头，不读密钥/正文。

## 7. API接口

kgCreateSource、kgListSources、kgGetSource；继承旧/admin/sources但改为内部快照提交适配，不允许直接登记即获得发布权。

## 8. 数据库

kg_source_items.identity_hash唯一；kg_rights_heads初始epoch=1,state=BLOCKED,current_revision_id=null。source_registry原表只在快照落地时写入。

## 9. 业务规则与事务

HTTPS URL去fragment、主机大小写规范、端口规范；不重排可能改变语义的query。带凭证/签名/secret的URL拒绝；Git仓库+完整commit SHA+规范相对路径，禁止..和符号链接跟随。原创与授权文件用受控对象引用或不透明合同项。相同内容hash不等同权利主体相同。

## 10. AI融合

允许本地规则给出来源类型提示；AI不得编造作者和许可证；源网页内容以后均为非可信数据。

## 11. 算法与性能

规范化身份使用确定性函数，不自动把镜像或相似标题合并；同URI不同提交分开。相似性候选仅提示人工。

## 12. 计费

不扣学生YC；登记操作不调用外部模型；平台承担元数据存储。

## 13. 权限与安全

CONTENT_EDITOR可登记，RIGHTS_REVIEWER可读受限证据；无权限返回404避免枚举；证据地址不向学生公开。日志禁止记录带令牌的URL。

## 14. 失败与恢复

重复键冲突后读取现存条目；DB失败无半条数据；旧版来源未迁移进入BLOCKED，不自动赋权。

## 15. 验收测试

|ID|场景|操作|预期|
|---|---|---|---|
|SRC-01-T01|重复登记相同固定资源|同一身份两次提交|返回原条目，目录只有一条|
|SRC-01-T02|无许可证候选|只登记标题和URL|没有正文抓取任务，权利BLOCKED|
|SRC-01-T03|Git分支名而非固定commit|输入main|422，提示选择完整commit|
|SRC-01-T04|同一hash不同来源|两种权利主体的资源|权利记录不合并|
|SRC-01-T05|重复键异载荷|重用同一幂等键|409，原记录不变|
|SRC-01-T06|无角色访问|学生请求管理详情|404，无证据泄漏|

## 16. 交付证据

提交前端实际截图及交互测试、后端请求/响应、SQL迁移与事务测试日志、权限拒绝证据、异常恢复记录。参考策略测试不能替代这些真实验收。以本功能全部测试编号逐项回填证据路径，不允许只写“已完成”。
