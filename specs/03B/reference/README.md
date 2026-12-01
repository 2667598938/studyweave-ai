# 运行参考解析器（合成测试样本）

在隔离环境安装 requirements.txt；从本批根目录执行 `python reference/make_fixtures.py` 与 `python tests/test_reference.py`。读取合成样本：`PYTHONPATH=reference python -c "from parser import parse; print(parse('fixtures/native.pdf'))"`。

仅供参考，不是经过安全加固的文件上传服务。PDF仅简单单栏、DOCX仅正文简单段表、Markdown仅基本CommonMark、HTML仅有限标签、图片只读尺寸及待OCR状态；未实现真实OCR、公式语义提取、复杂表格恢复、权限事务、远程服务或队列。PDF阅读顺序未验证，DOCX合并表格只报警并跳过，HTML外链不抓取。所有输出 NEEDS_REVIEW；没有实际知识候选自动匹配服务。不要用此脚本解析不可信生产文件。

合成样本和输出固定保存在fixtures；重新生成DOCX/PDF可能改变元数据及文件hash，不能据此误判内容变化。生产应版本化解析配置与对象快照。参考Block hash只用于本地重复性；跨语言生产规范使用明确的canonical JSON规则并测试。
