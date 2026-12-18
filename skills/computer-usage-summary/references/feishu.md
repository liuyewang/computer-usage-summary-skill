# 可选的飞书日报扩展 / Optional Feishu daily export

默认关闭。普通日报、周报、月报和项目追溯都不调用飞书。飞书对话里的“总结今日”只要求回复，不代表同意写表。使用现有工作簿的读者会看到新表页。关闭扩展不会删除已写入的表页或撤销飞书账号的原有权限。

## 准备：lark-cli（外部 CLI）

飞书写表复用本机已登录的 lark-cli（飞书官方开源 CLI，仓库 https://github.com/larksuite/cli）。扩展默认关闭，不用飞书时不需要它。

1. 安装固定版本（Node ≥16）：`npm install -g @larksuite/cli@1.0.101`
2. 初始化自建应用凭据（应用需在飞书开放平台开通电子表格读写与云文档权限）：
   `lark-cli config init --app-id <你的飞书应用 app_id> --app-secret-stdin --brand feishu`
   按提示从 stdin 输入 app secret；不要把 secret 写进文件或聊天。
3. 设备流登录并核对身份：`lark-cli auth login --profile <PROFILE> --domain sheets`，再运行 `lark-cli auth status --profile <PROFILE>` 看到 user 身份有效。
4. 命令与参数以 `lark-cli --help` / `lark-cli sheets --help` 为准；本 Skill 只调用其 sheets 相关命令，profile 与工作簿目标来自私人配置。

同时先确认本机已有 lark-cli、已登录的用户身份和对应工作簿的读写权限。使用仓库外的私人 JSON 配置，可沿用旧的按月配置。不要把配置、真实表格链接或凭据提交到代码库。示例中的名称和链接均需替换。

```json
{"months":{"2026-01":{"lark_profile":"example","workbook_url":"https://example.feishu.cn/sheets/Example123","sheet_name_format":"auto"}}}
```

## 用户本人开启或关闭

从本 Skill 目录运行下列命令。仅用户本人可以运行 enable，在交互终端阅读说明并输入 YES。助手不得代为输入、修改开关文件或绕过扩展写表。

```bash
python3 scripts/feishu.py status
python3 scripts/feishu.py enable --config "$HOME/.config/computer-usage-summary/months.json"
python3 scripts/feishu.py disable
```

开关按本机操作系统用户生效，使用同一用户的不同助手共享。开启仅在 ~/.config/computer-usage-summary/feishu.json 记录配置路径、文件摘要和随机值。更改月份或目标配置后需要重新开启。缺少当月目标时停止。auto 根据已有页选择中文或 ISO 日期，也允许指定 cn 或 iso。

## 每次写入单独确认

1. 用户明确提出上传某天的日报后，核对日期、账号、工作簿和可见范围。只接受本 Skill 的单日 `--review --format json`。使用同一份内存快照分别通过 stdin 传给下方两条命令。只有用户明确要求保存时才落盘。已有经授权的私人快照可以通过输入重定向使用。
2. `python3 scripts/feishu.py preview` 读取工作簿元数据，不写入。向用户展示目标、表页和完整预览。内容为 11 列富表，包含日期、时间账单、活动类型、配置的项目标签与匹配分钟、当日统计、三条带证据结论、低效提示和次日计划。项目标签可能敏感，须明确提示并逐次确认。不发送原始窗口标题、网址、应用名、会话、提交内容和导入的自由文本；仅在用户私人配置开启 `matter_summary` 时，事项列可含本地提炼的 ≤20 字短摘要，预览须一并确认。
3. 等用户明确确认这一次预览，再将返回的 confirm 值传给 `python3 scripts/feishu.py upload --confirm VALUE`。确认值校验内容和目标，不能代替用户同意。内容变化、关闭后重新开启或目标变化时重新预览。不要后台定时上传。
4. 只新增当天表页，不覆盖、不追加、不删除。已有同日期页时停止。成功以同一身份逐行回读一致为准。部分成功、超时或读回失败时先核对实际工作簿，不自动重试。跨日补录按天分别确认。
5. 重写已有日期页只能由用户在明确选项里选定后走外层：先用 `lark-cli --profile PROFILE --as user sheets +sheet-delete --url URL --sheet-name '12月5' --dry-run` 核对目标，再带 `--yes` 删除并用 `+workbook-info` 确认该页已不存在，然后按第 2–3 步重新 preview → 确认 → upload；`feishu.py` 本身永远不删、不覆盖。
6. confirm 值是 state、profile、url 与含 rows 的整张 sheet 的哈希；改动 skill 代码（例如账单文案、事项规则）或私人配置后旧 confirm 全部失效，必须重新 preview 并让用户确认新预览。
7. 当天页：当天还没结束就上传会冻结在生成时刻（表头带「截止 HH:MM」），之后补全天只能走第 5 步删页重写；除非用户明确要部分日，等当天结束再写。已写入的部分日要在回复里说明截止时刻，并给出「收工后刷新今天」的下一步。

Feishu is off by default. Only the user may enable it interactively. Never treat a summary, a configured workbook, or past consent as permission to upload. Preview the exact daily projection and destination and obtain fresh approval before each write. Never use a fallback writer.

## 月度目标与补录

- 私人配置默认为 `~/.config/computer-usage-summary/months.json`。每月只追加已核实的月份、身份及工作簿，不复制上月链接充当新目标。内容改变后由用户重新启用。Sheet1 为独立汇总，禁止选择或修改。只允许新建日期页。
- 若 profile 位于隔离的配置目录（例如某个宿主环境为 lark-cli 单独指定了配置根环境变量），登录、查询状态、preview 和 upload 必须在同一个指定该环境变量的环境中运行。先用 `lark-cli auth status --profile PROFILE` 核对应用和用户身份。找不到 profile 时先检查环境，不切换默认账号或自动重建。
- 计划写入前，由用户本人运行 `lark-cli auth login --profile PROFILE --domain sheets` 完成授权，PROFILE 取对应月份的 lark_profile。确认实际账号和权限。若需要保留其他业务域，先核对现有范围再选择授权命令。授权与预览确认不能互相替代。
- 批量 **本地** 草稿用 `python3 scripts/activitywatch_summary.py --review --start YYYY-MM-DD --end YYYY-MM-DD --format json`，查看每个 `days[].ledger`。单日同版式离线检查可用 `python3 scripts/activitywatch_summary.py --review --date YYYY-MM-DD --format json | python3 scripts/feishu.py draft`，不开启也不联网访问飞书。
- 正式补录按天重新生成单日 JSON，同一份输入先 preview，获得当前预览的明确确认后再 upload。遇到已有表页跳过，任何不确定回执先核查。禁止以定时任务、循环或旧仓库脚本批量写入。
- 批量时把每天的 `{sheet: {file, confirm}}` 记在私人临时文件里，只向用户要一次确认；逐日 upload 仍喂同一份日 JSON。preview 之后如果改了 skill 代码或私人配置，旧 confirm 全部作废，重新 preview 并再次确认。
- 连续多天补录时，单日 preview+upload（写入加回读）约 15–30 秒，十几张会超过前台 600 秒上限：把整批脚本放到后台进程并落日志文件，用后台等待工具收尾，不要因为超时重跑（已写入的日期页会让重跑停在「Date sheet already exists」）。
- 用户明确授权改写多天并声明无需逐日确认时，仍按同一流程跑 preview 并用 confirm 值上传，只是不再停下来等确认：① 对每个目标日期页先 `+sheet-delete --dry-run` 核对再 `--yes` 删除，用 `+workbook-info` 确认整段日期页已不存在；② 用当前代码重新生成每天的单日 `--review --format json`；③ 逐个 preview 并把 confirm 记入私人文件；④ 逐日 upload，每个回执必须 `verified: true`；⑤ 最后 `+workbook-info` 列页签并 `+table-get` 抽查表头首行与结论区。中途改了账单代码或配置，回到 ② 重来。
- 开口承诺写表或跑 preview 之前先运行 `python3 scripts/feishu.py status`：返回 `disabled` 时停止，把 enable 命令原样交给用户本人执行，不预览、不问确认、不替用户改开关文件；`lark-cli auth status` 里 user 身份为空或 ok=false 时同理，先让用户本人完成设备流授权。
