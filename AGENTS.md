# Computer Usage Summary Skill — 项目规则

## 接续与开发

- 开发检查及按问题检索的经验见 [CONTRIBUTING.md](CONTRIBUTING.md)；恢复任务先读 [现有检查点](docs/superpowers/checkpoints/2026-11-10-computer-usage-summary-optimization.md)，再核对 Git 和外部状态。历史设计/计划是证据，不是新授权。
- 保留 `skills/computer-usage-summary/scripts/activitywatch_summary.py` 入口与兼容导出；实现位于同级 `summary_core/`，运行逻辑使用标准库（时区数据依赖见 `requirements.txt`）。

## 隐私与输出口径

- 数据边界以 [PRIVACY.md](PRIVACY.md)、[SECURITY.md](SECURITY.md) 和技能输出契约为准：仅本地 loopback ActivityWatch，禁止将真实活动数据放入仓库、测试或发布包；不把前台区间说成启动次数或连续工作。

## 发布渠道

- 提交、推送、平台更新、部署分别核对授权和结果；平台限于 Awesome Codex Plugins、HOL Registry、skills.sh、SkillsMP、LobeHub、ClawHub、Cursor Directory，不向 OpenAI 平台投稿。目录镜像交由上游 generator，不手工复制包。

## 自动进化（会话内事件驱动）

- 接续、新需求、用户纠正、实现/配置/依赖/数据变化、故障修复及测试/发布复验时，按全局「项目自动进化」比较实物与原约定，执行检查→诊断→最小调整→验证→复审；无变化则在现有检查点写明维持理由并结束，不凭空重构。
- 按问题查 CONTRIBUTING 的回归经验。活动报告重点核对日期/时区、bucket历史覆盖与重叠、标题脱敏及输出契约；当前实现按类型选最近bucket，不能据此保证跨设备历史完整。浏览器识别规则变化先用合成事件验证，不自动采集真实记录。代码、依赖和Skill改动须在对应任务已有授权内执行，本模式不新增授权。
- 证据与状态只更新现有检查点：触发、来源日期、前后变化、适用范围、验证、遗留项、下一步和恢复办法；复用经验合并到 CONTRIBUTING 或相关回归测试，不另建知识库，不将私有标题/事件或凭据写入仓库。新证据推翻旧结论时标明替代关系及复核条件。
- 已有 `.github/workflows/test.yml` 在push/PR执行编译及单测；`hol-plugin-scanner.yml` 在main/master的push/PR配置扫描。两者都不是定时自修复，也不保证本机规则已加载；执行结果按当次回执核对。仅在会话运行或已授权调度实际执行时检查，不新增cron、常驻循环或每日采集。
- 沿用现有负责人/锁及未提交改动归属；真实活动读取/飞书写入、外部模型费用、提交/推送、合并、平台发布和部署分别核对原授权。写入超时先查回执，不因检查失败自动重传或升版；恢复先读检查点再核对Git，回退仅限本轮改动并保留其他改动。
