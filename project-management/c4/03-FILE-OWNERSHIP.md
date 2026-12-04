# 文件所有权与冲突控制
远端已核实开发基线 48ed28b9c1d64e65b892addfbd039b532a81e593；WorkBuddy本地HEAD、未提交文件未知。以下为保留边界，不代表路径已经存在。
|路径|写入责任|
|---|---|
|apps/core/src/main/java/com/studyweave/a0/**|WorkBuddy|
|apps/core/src/main/resources/**|WorkBuddy|
|apps/core/pom.xml、mvnw、.mvn/**|WorkBuddy|
|apps/web/**、infra/**、tests/evidence/**|WorkBuddy|
|apps/core/src/main/java/com/studyweave/domain/**|ChatGPT候选，逐任务领取后生效|
|packages/engines/**、knowledge-assets/**|ChatGPT候选，先核实架构|
|tools/independent-audit/**|ChatGPT，原审计分支保持不变|
|engineering-spec/**|原合同保护，禁止擅改|
|project-management/**|控制文件单一协调者，原任务池不覆盖|
共享接口、应用层、依赖、迁移由WorkBuddy集成，ChatGPT提供补丁建议。领取记录须含任务ID、基线SHA、精确文件列表、负责人、状态、交接证据。双方先交换git status与diff文件名；重叠文件冻结新增写入，现有工作保留，协商单一写者。禁止强推及直接main写入。