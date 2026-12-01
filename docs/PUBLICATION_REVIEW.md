# 公开版归档与安全检查

实际读取10个源ZIP，所有CRC检查通过。公开版将它们展开到独立目录，移除重复嵌套ZIP、历史R1 PDF（含旧项目引用的风险）及旧的包内文件级清单；保留源ZIP哈希、生成新的公开版文件哈希。保留历史规范名称与ID。仅使用已有研发规范、参考脚本、合成测试样例和工程手册，不包含原项目源码。

已对文本文件执行常见凭据标记及已知个人标识的静态扫描，未发现匹配的真实密钥格式；这不是全面DLP或安全审计。已将以下历史私有仓库链接替换为中性描述：

- R2/baseline/Yanshi_V5_Final_R1/00_项目章程与最高研发指令/README.md
- R2/baseline/Yanshi_V5_Final_R1/START_HERE.md
- R2/baseline/Yanshi_V5_Final_R1/Yanshi_Final_R1_Combined.md
- R2/baseline/Yanshi_V5_Final_R1/Yanshi_Final_R1_Interactive.html

## 排除内容
- R2/R2_MANIFEST.sha256：重复包、历史PDF或旧清单；公开版单独计算校验
- R2/baseline/Yanshi_V5_Final_R1/MANIFEST.sha256：重复包、历史PDF或旧清单；公开版单独计算校验
- R2/baseline/Yanshi_V5_Final_R1/Yanshi_Final_R1_Whitepaper.pdf：重复包、历史PDF或旧清单；公开版单独计算校验
- 01/00_基线与审计/R2_original.zip：重复包、历史PDF或旧清单；公开版单独计算校验
- 01/MANIFEST.sha256：重复包、历史PDF或旧清单；公开版单独计算校验
- 02A/MANIFEST.sha256：重复包、历史PDF或旧清单；公开版单独计算校验
- 02B/MANIFEST.sha256：重复包、历史PDF或旧清单；公开版单独计算校验
- 02C/MANIFEST.sha256：重复包、历史PDF或旧清单；公开版单独计算校验
- 02D/MANIFEST.sha256：重复包、历史PDF或旧清单；公开版单独计算校验
- 02E/MANIFEST.sha256：重复包、历史PDF或旧清单；公开版单独计算校验
- 02F/MANIFEST.sha256：重复包、历史PDF或旧清单；公开版单独计算校验
- 03A/SHA256SUMS.txt：重复包、历史PDF或旧清单；公开版单独计算校验
- 03B/SHA256SUMS.txt：重复包、历史PDF或旧清单；公开版单独计算校验

历史QA及BASELINE_SHA256指向原包，不能据此宣称公开版与原始包完全相同。本次未重新执行全部历史测试、未对每份图片与二进制作全面人工审查、未选定许可证，也未创建远程仓库。发布前可再次检查保留的合成fixtures与截图。

## 03D增量整理
本次验证03C、03D原包ZIP CRC，新增公开版完整文件清单。源包历史QA保留当时的GitHub状态，不能作为当前上传状态。移除增量包内旧MANIFEST以避免与公开版清单混淆。未重新执行全部历史测试；未做全面二进制人工检查。

本次公开仓库采用完整展开目录，不仅上传合并文档。以最终 Git 树与本地 Git blob SHA 的一致性检查作为上传核验；旧批次文档中的历史上传状态不代表当前状态。

## 03E 增量
新增作者候选图与合成算法演示、参考代码、独立规格、候选契约和浏览器截图。无真实个人资料或生产密钥；未重新人工审查历史二进制，未改变许可证。
