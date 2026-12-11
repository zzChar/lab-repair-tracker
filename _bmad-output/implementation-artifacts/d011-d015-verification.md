# D-011 至 D-019 核验与边界收尾记录

- 第一轮核验日期：2026-11-17（基线 `f6df988bf464667b63e2cbad3d784f34b133c4b2`，PR #3 `48b0cab`）；第二轮边界修复日期：2026-12-11（基线 `cd33b33`，针对 `D-016 ~ D-019`）。
- 责任分工与主体区分：
  - 第一轮（2026-11-17）：Codex 在基线上补齐 `D-011 ~ D-015` 边界与锁故障回归（60 → 66 项），不改动业务代码；陈欣源就 `D-012` 否决史诗 1 复盘关于一刀切拒绝无 `submission_id` 请求的建议并关闭行动项（`746a598`）。`D-011` 的 `SessionBoundCookieStorage` 实现归属汪凌志 PR #2（`78111ea`），本轮仅作复跑核验。
  - 第二轮（2026-12-11）：陈欣源在终期代码复核中亲自否决 4 项 AI 草率方案并拍板落地 `D-016 ~ D-019`（详见[2026-12-11 边界复核决策记录](session-evidence/2026-12-11-d016-d019-chen-xinyuan.md)），落地对应代码改动并将自动化测试扩充至 **70 项**。
- 环境：Python 3.12.14、Django 5.2.19、SQLite 3.53.1；依赖按现有 `uv.lock` 安装。

## 结论与两轮工作

第一轮（2026-11-17）在已有 60 项测试基线上新增 6 项测试并扩展真实文件库锁测试（达到 66 项），未改动业务代码。第二轮（2026-12-11）修正了 4 项真实边界缺陷并新增 4 项单元测试及 4 个受保护读入口的真实排他锁验证（达到 70 项），依赖与数据库迁移均无新增变更。

D-011 至 D-019 的时间线、实施主体与人工裁决已在[决策日志](../../decision-log.md)中逐条对齐，消除此前将 11-09 基线或 11-17 PR #2 归属混淆的表述。

## 逐项证据

| 决策 | 已有实现 | 验证与本轮补充 |
| --- | --- | --- |
| D-011 | `accounts/message_storage.py` 的 `SessionBoundCookieStorage`；`lab_repair/settings.py` 配置；`accounts/views.py` 首页禁止缓存 | `accounts.test_messages.ReceiptStorageTests` 的 11 项测试覆盖退出、换号、同账号不同会话、篡改、过期、容量及不额外保存会话。文件库测试验证业务提交后出现真实写锁和排他锁，仍正确重定向且提示仅消费一次。上述实现和测试来自基线，本轮复跑。 |
| D-012 | 报修 GET 生成 UUID；`create_ticket` 按报修人与标识查重；模型及迁移 `0005` 有联合唯一约束 | 基线覆盖相同表单重试、同标识不同内容冲突、新表单新建以及两个独立连接并发重试。本轮新增 `test_submission_id_is_scoped_to_reporter`、`test_invalid_submission_id_does_not_write_and_keeps_report`，验证不同报修人可使用同一标识且彼此独立，无效标识不写入并保留表单。 |
| D-013 | 设备名称 160、位置 240、故障描述及操作文字 4000 字符；`ticket_list_page` 每页 25 条；列表仅预览长名称，详情读全文 | 扩展 `test_report_fields_over_limit_are_rejected_without_writes` 至三个报修字段；新增 `test_report_fields_at_limits_are_saved_in_full`、`test_legacy_long_fields_remain_readable_in_full`、`test_note_length_boundary_for_progress_result_and_return`。分别核对等于上限可保存、超出一字符不写入、历史长字段可读及三类操作文字限制。基线分页测试验证 27 条记录分为 25 和 2 条，列表名称摘要与详情全文不同。 |
| D-014 | `update_ticket` 在表单校验后保留有效草稿，409 或服务层 503 返回可复制文字和详情入口；模板自动转义 | 基线覆盖旧版本进度、处理结果、退回。本轮新增 `test_conflict_draft_is_escaped_and_has_recovery_link`，核对包含 HTML 的草稿安全回显、详情入口、禁止缓存及数据不变。扩展文件库验收，实际持有写锁，验证进度、处理结果、退回的有效草稿和详情入口，另验证报修表单保留内容。 |
| D-015 | `_handle_locked_database` 位于 `login_required` 外层，捕获身份读取时的 SQLite 锁异常并返回 503；非锁 OperationalError 继续抛出 | 第一轮新增 `_verify_locked_write_endpoints`，对 6 个写入口分别持有 `BEGIN IMMEDIATE` 与 `BEGIN EXCLUSIVE` 验证 503、无缓存及全表快照不变；第二轮将其抽离至 `repairs/guards.py::handle_locked_database` 供读写入口复用。 |
| D-016 | `repairs/services.py::ensure_ticket_action_allowed`；`repairs/views.py::update_ticket` 前置鉴权 | 第二轮（2026-12-11）新增：无权用户提交非法表单时优先返回干净 `403`（无草稿、无详情链接）。`test_unauthorized_invalid_action_post_returns_403_without_draft_or_detail_link` 验证 4 组越权+非法表单场景。 |
| D-017 | `repairs/guards.py::handle_locked_database` 包裹 `home`、`handler_home`、`my_tickets`、`ticket_detail` | 第二轮（2026-12-11）新增：`_verify_locked_read_endpoints` 在真实 `BEGIN EXCLUSIVE` 下验证 4 个受保护读入口返回无缓存 503 且无堆栈；`test_non_lock_operational_error_on_read_endpoint_is_not_swallowed` 验证非锁 `OperationalError` 正常抛出。 |
| D-018 | `repairs/views.py::submit_repair` 409 分支传 `fresh_submit_url`；`repairs/templates/repairs/submit.html` 展示新表单链接 | 第二轮（2026-12-11）新增：`test_submission_conflict_keeps_token_and_offers_fresh_form_link` 验证 409 保持原 `submission_id`（不破坏防重）并提供 `重新打开新报修表单` 恢复入口。 |
| D-019 | `repairs/views.py::update_ticket` 在 400 超限时按 `NOTE_LIMIT`（4000 字符）截断回显非空白草稿；`ticket_action_error.html` 显示截断提示 | 第二轮（2026-12-11）新增：`test_over_limit_note_returns_400_with_bounded_escaped_draft` 验证三类入口 4050 字符含 `<script>` 输入返回 400、截断为 4000 字符安全转义草稿；空白超限不回显草稿。 |

## 边界说明

- 防重针对正常表单携带的提交标识；为兼容旧提交入口，缺少标识的请求仍可创建工单，不承诺防重。
- 普通写锁下，身份与表单可先解析，已经校验的有效草稿可回显。排他锁可能在身份解析时就失败，此时返回通用 503，不承诺回显未经校验的 POST 内容。锁测试区分这两个路径。
- 签名 Cookie 防篡改而非加密，容量受限；它只承载短期提示，工单与事件历史才是持久记录。
- 文件数据库测试使用临时目录、独立 SQLite 连接和子进程，不读写项目的业务库。
- 第一轮自动化核验（2026-11-17）未进行人工浏览器操作；`D-012` 与第二轮 `D-016 ~ D-019` 的人工否决/实质修正由组员陈欣源亲自裁决，原始记录见[2026-12-11 决策摘录](session-evidence/2026-12-11-d016-d019-chen-xinyuan.md)并同步至[决策日志](../../decision-log.md)。

## 复跑命令

在包含 `manage.py` 的项目根目录执行：

```bash
uv sync --locked --python 3.12
uv run --locked python manage.py test --verbosity 2
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check --dry-run
git diff --check
```

若仅抽查 D-011 至 D-015，可运行：

```bash
uv run --locked python manage.py test accounts.test_messages repairs.tests repairs.test_workflow repairs.test_file_database --verbosity 2
```

本次依赖安装后直接使用同一虚拟环境的 `.venv/bin/python` 执行检查；对应 Windows 为 `.venv\Scripts\python.exe`。

## 最终验证

- 第一轮基线（2026-11-17）：60 项测试通过，扩充至 66 项通过（耗时 14.121 秒）。
- 第二轮全套（2026-12-11，含 `D-016 ~ D-019` 代码与回归）：**70 项测试全部通过**（耗时 16.594 秒）；[完整测试输出](d011-d015-verification/test-output.txt)。
- `manage.py check`：`System check identified no issues (0 silenced).`。
- `manage.py makemigrations --check --dry-run`：`No changes detected`。
- `git diff --check`：通过。
