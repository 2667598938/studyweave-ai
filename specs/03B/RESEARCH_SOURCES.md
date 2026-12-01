# 研究依据及选型边界

- PyMuPDF 官方文本提取文档：https://pymupdf.readthedocs.io/en/latest/recipes-text.html 。原生PDF文本与坐标可提取，但阅读顺序不保证正确；03B采用原生优先、复杂版面单独复核。实际参考环境 PyMuPDF 1.26.7，仅在合成样本测试。
- PaddleOCR PP-StructureV3 官方使用文档：https://www.paddleocr.ai/latest/en/version3.x/pipeline_usage/PP-StructureV3.html 。提供版面、表格、公式等候选处理能力；03B不采用其官方分数作为研时准确率，未下载权重或运行OCR。
- python-docx、markdown-it-py、BeautifulSoup、Pillow 为本地参考依赖；版本见 reference/requirements.txt。选型以可复现输入输出为主，正式选型需对中文、数学公式、复杂表格实测。

来源为官方技术资料及本地实验。七科正式知识内容不在本批自动生成或核验。
