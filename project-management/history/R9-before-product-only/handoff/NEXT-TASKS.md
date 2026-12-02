# 豆包持续领取任务（R9，稳定入口）
每次任务完成、开始新任务、重新开启会话前，fetch origin main，核对当前远程提交，不覆盖本地工作树。直接读取 [机器可读实施队列](../project-management/IMPLEMENTATION-QUEUE.json)、[当前状态](../project-management/PROJECT-STATUS.md)、[任务表](../project-management/TASK-REGISTER.csv)、[授权表](../project-management/AUTHORIZATION-REGISTER.csv) 以及队列指定的实际合同路径及Git blob。旧聊天指令不得替代当前授权。文档更新不自动改变正在实施的已冻结范围；发现冲突停止受影响切片。
## 领取闸门
READY且合同明确冻结、真实Owner实施授权存在、全部依赖真实验收通过（或明确仅需执行前隔离检查）、当前门禁无阻断、逐项文件存在且摘要匹配，才可领取优先级最小的任务。UNKNOWN/缺文件/旧任务版本/未验收/未授权都不可自动实施。队列中的状态与真实批准证据矛盾时按更严格限制，报告缺口。领取记录写本地：task_id、队列revision、实际main SHA、合同blob、授权ref、执行前环境检查、独立本地branch及当前HEAD；不得未经授权推送。任务完成提交本地代码diff、日志、退出码及真实验收证据；不以自测代替ChatGPT审查或Owner授权。若另有完全独立READY任务，复核后可直接领取，不等待额外聊天指令；没有READY则停止未授权编码，只可做已授权任务的证据整理/整改及只读规范核查。不得自助把BLOCKED改READY。
## 当前任务
AUTH-A0是唯一READY实施任务，启动前核查隔离；完成后交付AUTH-A0-REVIEW，实际审查未完成前不得自判通过。A1 R9为候选，须A0真实验收、A1冻结及Owner明确授权后由ChatGPT发布新队列版本；A2-4及其他未来切片同样。当前A0的真实进度未收到，不能自报已完成。
## 分工
ChatGPT独立推进产品/工程研究及审查，持续归档非敏感成果；豆包独立实施已获授权的任务。Owner只确认实质新产品决策、实施或合并授权。双方没有直接通信或自动读取对方本地工作区的能力；若交付未获准远程上传，由Owner提交实际证据或授权其入库，不能假定ChatGPT已看到。
产品研究与工程研发并行，详见[双主线](../project-management/RESEARCH-TRACKS.md)；A0唯一READY。R9活动索引不产生任何额外授权。
