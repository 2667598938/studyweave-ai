# 研究依据与门禁
内部已核：main 08449e5cb1e7a3bd33598e3d66a16cf44fdaaff6 的 S1 capability tree、deep-binding crosswalk、03G KB04/05/06、PRIV05签核；KNOW02本地R1及Owner最新补充。外部核查2026-12-02：
- OWASP File Upload Cheat Sheet https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html ：类型验证、隔离、扫描及适用净化，多层防护。不是StudyWeave实现证据。
- OWASP LLM Prompt Injection Prevention https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html ：间接注入、最小权限、受控工具与不可信输入。
- OWASP RAG Security https://cheatsheetseries.owasp.org/cheatsheets/RAG_Security_Cheat_Sheet.html ：摄取、索引、检索、生成及下游工具安全。过滤不保证完全防御。
- W3C PDF3 https://www.w3.org/WAI/WCAG21/Techniques/pdf/PDF3 ：阅读顺序；PDF7 https://www.w3.org/WAI/WCAG22/Techniques/pdf/PDF7 ：扫描PDF OCR后仍需核实际文字与阅读顺序。用于候选可达性要求，不是合规认证。
门禁：正式资产与许可、扫描与安全渲染、恶意文件/注入安全测试、资源性能、权限撤回竞态、解析与引用准确性独审、外发/计量/模型准入、无障碍与跨端、真实用户效果全部未验。LEARN-CROSS暂停，10项实施PAUSED，READY=0。不得将合成参考核对视为正式验收。
