# E04–E07 独立质量审计工具 V0.1
2026-12-04。独立审计分支 audit/e01-e03-20261204；控制及Muse开发分支不变，不新增门禁，不修改业务代码。不调用浏览器、数据库、外部AI或生产。以固定Git提交的14份真实输入及可选外部合成/真实证据清单为数据源。
## 实现范围
|编号|已可执行|仍缺实际环境证据|
|---|---|---|
|E04|页面/组件/属性关联检查、待审属性清点、离线RGBA像素比较（尺寸、变化比例、通道阈值）|自动浏览器截图、真实响应式/无障碍/行为回归、设计系统实际组件实现|
|E05|144组跨两份台账对账、候选意图限定、schema/handler/ACL/approval/billing/receipt声明及正负例检查；非DIRECT组拒绝标为直接AI写入|真实冻结命令注册、运行时权限/计量/回执、独立审核|
|E06|R11来源引用、范围/题目/草稿登记、质量门计数；外部资产版本/摘要/范围/来源/权利/审稿声明检查|正式完整考纲、全部真题、知识正文、逐知识点映射及语义准确性独立审核|
|E07|5个有界独立参考算法：LRU、FIFO、直接映射Cache、补码加法、栈；限制场景ID与oracle对应；输入拒绝及实际导出结果对比|15模型全部参考算法、43场景真实引擎及视觉同步、独立模型资格|
声明完整性、像素相似度和参考值匹配均不等于独立实际验收。未提供实际运行证据时覆盖率为null。
## 使用
在可信隔离环境、工具已审阅、Git与受支持Node安装完成后，使用已获取的固定控制及开发提交（不切换分支）：
```sh
node audit.mjs --self-test
node audit.mjs --repo /path/to/repo --control FULL_CONTROL_SHA --development FULL_DEV_SHA --out /path/to/new-dir
```
可选末尾 `--manifest /path/to/evidence.json`。输出必须为仓库外的新目录；只读取Git blob，不运行仓库脚本。报告输出audit.json。示例[example-manifest.json](example-manifest.json)是刻意不通过的合成例，替换SHA也不代表真实证据。visual_cases输入已解码RGBA数组，单图不超过262144像素（只用于小图/裁剪/明确采样，不覆盖整幅高清图），显式声明browser、viewport、baseline/current_ref、allowed_fraction；不得把采样冒充整页。AI action_cases按候选意图组提供正例与unauthorized/exam_locked/revoked/duplicate/unknown_receipt声明，实际适用边界仍按原合同审查；混合组需后续逐意图冻结方能扩展写权限。本工具不自动启用工具或执行任何AI命令。knowledge_assets检查声明的摘要格式、原范围、来源定位、权利与审核；不自动证实摘要或内容正确。model_cases仅支持 E01栈、E05 Cache、E06补码、E10 LRU/FIFO，不将算法用于不相容场景。任何实际证据先独立核实来源、环境、commit、版本及数据资格。
## 本轮结果
控制 d6b256c5e1abf688c99378def9e182da1c255b13，开发 21bd8fbdee3b4e8512c91a1fce87bf39b17e832c。真实输入路径/blob见[报告](reports/baseline-audit.json)。最终工具blob a206d280d47efdea0f5e552012dcb45a2ca72f16；隔离JS执行环境运行24项纯函数自测及12项真实固定台账+合成声明检查（含视觉差异、直接越权写入、未知意图、不完整资产、错误模型输出、错场景和过期SHA），全部通过。不是36项软件验收。原LRU轨迹使用不同的队列算法复算12/12，9缺页、5置换，与原记录一致；仅独立参考复算。
59页面族（35用户、24 Owner）、143用户组件、437候选属性、43需审核；144动作对应144追踪组均未冻结；R11有7来源登记、上海海事804范围9模块均BLOCKED、2019 408 47条题目映射（19部分参考、28仅主题）、7未审核知识草稿；43教学场景、15参考模型、22视觉门。静态关联问题0，不等无真实缺口。未运行本地Node/Git CLI或浏览器、Muse代码或实际引擎；未部署服务、未修改原验收状态。E01–E03继续使用原工具。
