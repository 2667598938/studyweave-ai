# 03F 研究依据
- Gao, Yen, Yu, Chen. Enabling Large Language Models to Generate Text with Citations. EMNLP 2023. https://aclanthology.org/2023.emnlp-main.398/ ：ALCE将正确性与引用质量分开评估；本批未运行ALCE或任何通用蕴涵模型。
- SymPy solveset 官方文档 https://docs.sympy.org/latest/modules/solvers/solveset.html ：显式域、集合解、domain_check与未定解；参考代码使用有界整数系数构造表达式，不接收自由字符串、不用eval或sympify解析不可信输入。实际版本见requirements.txt。
- R3 02E质量资格、03C索引读取快照、03D候选证据集、03E关系图谱与03A来源治理，均以主仓库7adafe26b4800058d04abca8f738f38b147ea84f为设计输入。03D C02真实测试片段保持未审核，不作为正式教学资料。其余证据为本次独立存储的作者合成样例。
