# C4 R2 预检与并发验证（2026-12-04）
基线 C4 cb2dccadcdb9794b017cb126dc79455d2d1f0330；原开发远端 HEAD 48ed28b9c1d64e65b892addfbd039b532a81e593。账本 rev=0，未收到WorkBuddy ACK，不伪造。
## 实际验证
- Node v22.16.0 实际运行本轮原创 preflight.mjs --selftest，PASS 16 preflight assertions，退出0。Git blob 6be711f60000bff7df3c96eae9297efd70e54158；远端提交 efd7f93edef046e652a191974918636c29b232a5 回读同一blob。断言覆盖陈旧控制版本、责任表版本、代理身份不一致、停止或未知、陈旧交接、越界文件、路径穿越、准入、PREP隔离、对方dirty、交付diff及提交SHA。
- Git 2.47.3 本地临时裸仓库+两个独立工作树，同一父提交分别修改ledger，同时普通push control；A退出1（cannot lock ref: is at ... but expected ...），B退出0；最终ledger为rev1-b，验证仅一个写入成功。未连接真实GitHub；未修改任何真实账本。
- R1核心24项合成断言为历史证据，不等于R2的16项Node验证；R1完整CLI、真实远端并发和WorkBuddy互审仍NOT_RUN。
## R2执行约定
每次操作前读取真实控制HEAD、原授权/停止指令、责任表blob及双方实际分支HEAD/dirty；由操作者在独立可信渠道核实代理身份，生成live.json。不得把自报字段当可信鉴权。event新增control_head字段。先执行 node tools/c4/preflight.mjs STATE EVENT OWNERSHIP LIVE，再执行 node tools/c4/control.mjs STATE EVENT 输出候选，任一步非零均不得提交；复核差异后以普通fast-forward提交同一共享ref。失败后重读并重算，不force。不得直接覆盖输入文件。
live字段：control_head、ownership_blob、authenticated_actor、stop_checked、stopped、agents{ChatGPT,WorkBuddy}{head,branch,dirty}、a0_preflight；DELIVER另需changed实际diff文件（含重命名两端）。更新ACK以反映当前真实HEAD和dirty。PREP仅限c4-preparation/<agent>/内非业务准备资料；AUDIT仅tools/independent-audit；A0实施限原边界和真实预检；其他实施仍以原合同及门禁为准，目前控制工具未开放。路径边界若影响现有任务，登记后由双方协调，不直接迁移或删除既有文件。
## 未闭环/已知限制
本工具是客户端辅助检查，live字段可伪造、不能自动核验实际GitHub身份/权限/停止指令/文件内容语义、不能保证所有调用都经过预检。R1独立调用仍可绕过R2，取消任务仅凭对方声明仍不足，真实验收另行独立签核；服务端强制策略、访问控制、真实跨代理并发及WorkBuddy交叉审计尚未确认。未授权修改分支保护、CI或WorkBuddy工作树。下一步优先收到WorkBuddy真实交接记录，按现有A0整改推进，不新增业务门禁，不以协同工具测试代替A0验收。
