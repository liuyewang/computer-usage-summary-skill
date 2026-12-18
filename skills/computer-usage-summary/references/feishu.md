# 可选的飞书日报扩展 / Optional Feishu daily export

默认关闭。普通日报、周报、月报和项目追溯都不调用飞书。飞书对话里的“总结今日”只要求回复，不代表同意写表。使用现有工作簿的读者会看到新表页。关闭扩展不会删除已写入的表页或撤销飞书账号的原有权限。此开关与复用统计独立。

## 用户本人开启或关闭

先确认本机已有 lark-cli、已登录的用户身份和对应工作簿的读写权限。使用仓库外的私人 JSON 配置，可沿用旧的按月配置。不要把配置、真实表格链接或凭据提交到代码库。示例中的名称和链接均需替换。

```json
{"months":{"2026-01":{"lark_profile":"example","workbook_url":"https://example.feishu.cn/sheets/Example123","sheet_name_format":"auto"}}}
```

从本 Skill 目录运行下列命令。仅用户本人可以运行 enable，在交互终端阅读说明并输入 YES。助手不得代为输入、修改开关文件或绕过扩展写表。

```bash
python3 scripts/feishu.py status
python3 scripts/feishu.py enable --config "$HOME/.config/computer-usage-summary/months.json"
python3 scripts/feishu.py disable
```

开关按本机操作系统用户生效，使用同一用户的不同助手共享。开启仅在 ~/.config/computer-usage-summary/feishu.json 记录配置路径、文件摘要和随机值。更改月份或目标配置后需要重新开启。缺少当月目标时停止。auto 根据已有页选择中文或 ISO 日期，也允许指定 cn 或 iso。

## 每次写入单独确认

1. 用户明确提出上传某天的日报后，核对日期、账号、工作簿和可见范围。只接受本 Skill 的单日 `--review --format json`。使用同一份内存快照分别通过 stdin 传给下方两条命令。只有用户明确要求保存时才落盘。已有经授权的私人快照可以通过输入重定向使用。
2. `python3 scripts/feishu.py preview` 读取工作簿元数据，不写入。向用户展示目标、表页和完整预览。仅包含日期、时段、活跃及离开汇总、切换统计与固定提示。窗口标题、项目名、应用名、会话、Git 记录、原始事件和自定义文本不会发送。
3. 等用户明确确认这一次预览，再将返回的 confirm 值传给 `python3 scripts/feishu.py upload --confirm VALUE`。确认值校验内容和目标，不能代替用户同意。内容变化、关闭后重新开启或目标变化时重新预览。不要后台定时上传。
4. 只新增当天表页，不覆盖、不追加、不删除。已有同日期页时停止。成功以同一身份逐行回读一致为准。部分成功、超时或读回失败时先核对实际工作簿，不自动重试。跨日补录按天分别确认。

Feishu is off by default. Only the user may enable it interactively. Never treat a summary, a configured workbook, or past consent as permission to upload. Preview the exact daily projection and destination and obtain fresh approval before each write. Never use a fallback writer.
