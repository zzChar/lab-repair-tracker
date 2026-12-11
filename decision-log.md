# 实验室报修跟踪 · 决策日志

本日志共 **19 条**决策记录（`D-001` 至 `D-019`，满足讲义第 33、36 页 ≥ 15 条要求），其中明确可核验的**人工否决或实质修正共 6 条**（`D-004`、`D-012`、`D-016`、`D-017`、`D-018`、`D-019`，满足 ≥ 5 条硬性下限；`D-005` 为流程取舍，不计入否决数）。

### 人工否决 / 实质修正速查（6 条）

| 编号 | 日期 | 决策人 | 被否决的 AI 建议 | 人工拍板方案与核心依据 |
| --- | --- | --- | --- | --- |
| `D-004` | 2026-11-09 | 庄博文 | 仅拆出 3 史诗、7 条故事的示意拆分 | 否决并修正为 3 史诗、12 条故事、31 条可测 AC（讲义门槛 + `FR-1..9` / `NFR-1..2`） |
| `D-012` | 2026-11-17 / 12-05 | 陈欣源 | 强制拒绝所有缺少 `submission_id` 的旧新建报修 POST | 否决破坏性改动，保留兼容并补齐跨报修人作用域与非法 UUID 回归（`FR-1`、`ADR-005`） |
| `D-016` | 2026-12-11 | 陈欣源 | 在视图层直接查 `Ticket` 字段手写前置判权 | 否决视图层判权，在统一服务层新增 `ensure_ticket_action_allowed` 前置鉴权（`ADR-001`、`ADR-004`、`NFR-2`） |
| `D-017` | 2026-12-11 | 陈欣源 | 用全局 Django Middleware 捕获全部 `OperationalError` 统一返回 503 | 否决吞掉所有数据库异常，抽离严格锁守卫 `handle_locked_database` 仅拦截 `SQLITE_BUSY`/`SQLITE_LOCKED`（`ADR-002`、`NFR-1`） |
| `D-018` | 2026-12-11 | 陈欣源 | 报修 409 冲突时服务端自动替换新 `uuid4()` 允许原地重提 | 否决自动换 UUID（防破坏 `D-012` 防重），保持旧标识并在模板提供显式「重新打开新报修表单」链接（`FR-1`、`D-012`） |
| `D-019` | 2026-12-11 | 陈欣源 | 400 超限错误页直接将原始 `request.POST['content']` 无上限原样回显 | 否决无上限反射，仅对非空白超限输入按 `NOTE_LIMIT`（4000 字符）安全转义截断回显并明示截断（`D-013`、`D-014`） |

时间线与主体区分严格对齐 Git 历史：
- `D-001 ~ D-005`（2026-11-09）：前期需求与拆分对话，原始事件索引见[本地过程证据补录](_bmad-output/implementation-artifacts/process-evidence.md)。
- `D-006 ~ D-010`（2026-11-09 / 2026-11-17）：委托智能体落地的五条 ADR，2026-11-17 由汪凌志通过 PR #2（`78111ea`）完成架构收尾与 16 项回归，见[收尾规格](_bmad-output/implementation-artifacts/spec-6-10-completion.md)。
- `D-011 ~ D-015`（2026-11-09 / 2026-11-17 / 2026-12-05）：11-09 正式代码评审基线与 11-17 专项核验；其中 `D-011` 签名 Cookie 切换由汪凌志在 PR #2 实现、陈欣源在 PR #3 复跑核验，`D-012` 由陈欣源否决史诗 1 复盘的破坏性改动建议并关闭行动项，见[D-011 至 D-019 验证记录](_bmad-output/implementation-artifacts/d011-d015-verification.md)。
- `D-016 ~ D-019`（2026-12-11）：陈欣源在终期代码边界复核中针对 4 项真实缺陷亲自否决 AI 草率建议并落地代码与回归测试，原始裁决摘录见[2026-12-11 边界复核决策记录](_bmad-output/implementation-artifacts/session-evidence/2026-12-11-d016-d019-chen-xinyuan.md)。

---

## D-001 · 2026-11-09 · 用打印机卡纸模拟报修，明确进度断点

- **触发**　`bmad-product-brief` 需求访谈（事件 76，UTC 06:01:42）。
- **智能体的建议**　优先用真实报修记录，手头没有记录时可以模拟公共打印机卡纸。
- **判断与依据**　**人工确认（庄博文）**。选择模拟公共打印机卡纸，并指出接单后没人更新是最容易断档的环节；依据 `FR-4`、`FR-6`，报修人必须能随时查到跟进人和最新处理进展。
- **结果**　简报用打印机卡纸贯穿报修流程；PRD 要求进度可多次追加，详情展示最新一条进度及其时间。
- **事后验证**　`RepairWorkflowTests.test_progress_history_and_successful_acceptance` 验证两次进度追加、历史排序与最新进度区独立时间。

## D-002 · 2026-11-09 · 验收失败退回原工单

- **触发**　`bmad-product-brief` 状态拆分（事件 88，UTC 06:03:12）。
- **智能体的建议**　报修人填写失败原因，将工单从「待确认」退回「处理中」，沿用原工单和原负责人。
- **判断与依据**　**人工确认（庄博文及组员）**。采纳原单退回方案；依据 `FR-7`、`FR-9`，保留原工单和原负责人可避免上下文割裂，便于沿既有历史复测。
- **结果**　简报和 PRD 增加失败退回与再次验收路径，`FR-9` 将失败原因列为必填。
- **事后验证**　`RepairWorkflowTests.test_return_retry_and_old_version_rejection` 验证空白退回原因拒绝、原负责人保留、复测与两轮历史。

## D-003 · 2026-11-09 · 第一版聚焦单实验室报修流程

- **触发**　`bmad-product-brief` 第一版范围确认（事件 100、142，UTC 06:04:06 / 06:14:35）。
- **智能体的建议**　第一版覆盖提交、查询、接单、更新进度、提交验收、关闭和退回；自动催更、图片附件、转派、设备台账和报表延后。
- **判断与依据**　**人工确认（庄博文及组员）**。确认按该范围起草简报与 PRD，优先保障 `FR-1` 至 `FR-9` 的核心闭环与并发/权限质量约束。
- **结果**　PRD 明确列出第一版范围与范围外事项，避免首版范围蔓延。
- **事后验证**　[正式代码评审](_bmad-output/implementation-artifacts/code-review.md) 与演示视频验证两条端到端路径闭环。

## D-004 · 2026-11-09 · 【人工实质修正 #1】否决 7 条故事示意，修正史诗与故事交付口径

- **触发**　简报转 PRD 前的讲义门槛核对（事件 142、154，UTC 06:14:35 / 06:15:53）及 `bmad-create-epics-and-stories`（事件 386，UTC 06:44:17）。
- **智能体的建议**　给出 3 个史诗、7 条故事的拆分示意，未能满足课程作业数量门槛。
- **判断与依据**　**人工否决并修正（庄博文）**。对照讲义第 32–33 页硬性门槛（至少 3 个史诗、12 个故事、可自动验证的验收标准），否决 7 条故事示意，明确要求围绕 `FR-1` 至 `FR-9` 与 `NFR-1`/`NFR-2` 拆出至少 3 个史诗、12 条故事，且每条验收标准可直接翻译为测试断言。
- **结果**　正式在方案阶段输出 3 个史诗、12 条故事及 31 条验收标准，见[史诗与故事](_bmad-output/planning-artifacts/epics.md)。
- **事后验证**　12 条故事全部落入[冲刺状态](_bmad-output/implementation-artifacts/sprint-status.yaml)并通过正式代码评审与自动化测试。

## D-005 · 2026-11-09 · 以现有 PRD 草稿继续进入架构设计（流程取舍）

- **触发**　`bmad-prd` 交付后的推进讨论（事件 288，UTC 06:34:20）。
- **智能体的建议**　先组织一次组内正式 PRD 评审，确认并发一致性、权限隔离及待确认项。
- **判断与依据**　**人工流程取舍（庄博文，不计入人工否决计数）**。鉴于简报范围、退回规则与两条验收路径已由组员确认，决定先以现有 PRD 进入架构设计，避免流程阻塞。
- **结果**　后续架构与故事拆分以该 PRD 为输入，NFR-1、NFR-2 细节在架构与测试阶段落地补齐。
- **事后验证**　[正式代码评审](_bmad-output/implementation-artifacts/code-review.md) 与自动化测试覆盖全部 FR-1~9 及两条 NFR。

## D-006 · 2026-11-09 · 采用 Django 服务端渲染分层单体

- **触发**　`bmad-architecture` 交付形态选型。
- **智能体的建议**　采用 Django 模板与表单的分层单体，工单读写收口至服务层与查询层，暂缓前后端分离部署。
- **判断与依据**　**委托智能体按 `ADR-001` 落地**（2026-11-17 汪凌志在 PR #2 `78111ea` 核查收尾，将详情历史读取进一步统一至查询层）。第一版以列表、详情与表单为主，单应用可满足 `FR-1` 至 `FR-9` 且降低评审机启动与联调成本。
- **结果**　页面、查询层、服务层与持久化同仓库交付；`repairs/queries.py` 新增 `ticket_history`。
- **事后验证**　按 README 四条命令即可启动完整双角色流程，70 项测试全部通过。

## D-007 · 2026-11-09 · 采用单机文件 SQLite 与短写事务

- **触发**　`bmad-architecture` 持久化选型。
- **智能体的建议**　使用 Python 内置 SQLite 单文件数据库与 `IMMEDIATE` 短写事务，暂缓独立 PostgreSQL 服务。
- **判断与依据**　**委托智能体按 `ADR-002` 落地**（2026-11-17 汪凌志 PR #2 核查收尾）。满足课程评审机零外部数据库运维约束，并以短事务及锁超时处理支撑 `NFR-1`。
- **结果**　`lab_repair/settings.py` 配置 `transaction_mode: 'IMMEDIATE'`，写锁超时统一映射为 HTTP 503。
- **事后验证**　`repairs/test_file_database.py` 使用独立进程与真实文件库验证并发与锁超时。

## D-008 · 2026-11-09 · 用预期状态和版本做条件更新

- **触发**　`bmad-architecture` 并发验收与跨轮旧请求设计。
- **智能体的建议**　把预期版本和预期状态放入同一 `UPDATE` 条件，更新零行时按冲突处理，否决“仅按当前状态更新”。
- **判断与依据**　**委托智能体按 `ADR-003` 落地**（2026-11-17 汪凌志 PR #2 补齐同状态旧版本回归）。工单退回后可再次进入「待确认」，仅检查状态无法防止上一轮旧页面误关新一轮验收（`NFR-1`）。
- **结果**　写表单携带读取时版本号，成功写入版本加一，零行更新返回 HTTP 409。
- **事后验证**　文件库测试验证关闭/退回双向并发胜出，`test_stale_handling_version_is_rejected_while_status_is_unchanged` 验证同状态旧版本拒绝。

## D-009 · 2026-11-09 · 服务端按登录会话和工单归属统一鉴权

- **触发**　`bmad-architecture` 对象授权设计。
- **智能体的建议**　使用服务端会话和负责人组判定角色，在查询与写入服务统一校验对象归属，否决仅靠前端隐藏按钮。
- **判断与依据**　**委托智能体按 `ADR-004` 落地**（2026-11-17 汪凌志 PR #2 补齐角色撤销、缺失 CSRF 与伪造字段回归）。直接请求详情或 POST 写接口必须被服务端拒绝（`NFR-2`）。
- **结果**　列表可见性、详情 404 隔离与写操作权限均由服务端强制校验（并在 `D-016` 进一步前置到表单校验之前）。
- **事后验证**　`MyTicketsTests`、`TicketDetailTests`、`RepairWorkflowTests` 全面覆盖列表隔离、直访 404 与越权 403。

## D-010 · 2026-11-09 · 工单摘要和追加式事件在同一事务提交

- **触发**　`bmad-architecture` 历史持久化设计。
- **智能体的建议**　工单摘要变更与追加式 `TicketEvent` 在同一事务提交或回滚，否决可覆盖单字段。
- **判断与依据**　**委托智能体按 `ADR-005` 落地**（2026-11-17 汪凌志 PR #2 补齐三类工作流事件失败回滚回归）。保留 `FR-6` 多次进度与 `FR-9` 多轮处理/退回历史，防止状态与事件分裂（`NFR-1`）。
- **结果**　`TicketEvent` 设 `(ticket, version)` 唯一约束，详情按工单读取版本截断事件历史。
- **事后验证**　`test_handling_and_return_event_failures_roll_back_all_fields` 及文件库失败写入回归全部通过。

## D-011 · 2026-11-09 / 2026-11-17 · 报修回执按登录会话隔离（由会话存储演进为签名 Cookie）

- **触发**　2026-11-09 `bmad-code-review` 发现切换账号残留未读回执；2026-11-17 收尾阶段复现工单提交后写会话库在锁竞争下返回 400/500。
- **智能体的建议**　2026-11-09 初次修正将默认消息存储改为数据库 `SessionStorage`；2026-11-17 收尾针对提交后锁故障改用绑定登录会话的签名 Cookie。
- **判断与依据**　**分阶段落实（11-09 评审初版 → 11-17 汪凌志 PR #2 `78111ea` 改用签名 Cookie → 11-17 陈欣源 PR #3 `48b0cab` 复跑核验并明确文档边界）**。依据 `NFR-1`（事务提交边界）、`NFR-2`（切换账号隔离）与 `ADR-002`（避免业务提交后再额外写 SQLite 会话表）。
- **结果**　由 `accounts/message_storage.py` 的 `SessionBoundCookieStorage` 接管消息存储，并在 `lab_repair/settings.py` 切换 `MESSAGE_STORAGE`；[验证记录](_bmad-output/implementation-artifacts/d011-d015-verification.md)明示防篡改非加密与容量边界。
- **事后验证**　`accounts.test_messages.ReceiptStorageTests`（11 项）及 `repairs.test_file_database` 提交后写锁/排他锁回归全部通过。

## D-012 · 2026-11-09 / 2026-11-17 / 2026-12-05 · 【人工否决 #2】按报修人和表单标识防重，否决强制拒绝无标识旧入口

- **触发**　2026-11-09 `bmad-code-review` 复现同一表单重发建重复工单；2026-11-17 / 2026-12-05 核查 `epic-1-retro-2026-11-09.md` 遗留行动项（`epic-1-retro-course-followup`）。
- **智能体的建议**　11-09 评审已为正常表单增加 `submission_id` 与联合唯一约束；随后史诗 1 复盘行动项建议**修改业务代码强制要求所有新建报修 POST 必须携带 `submission_id`，缺少则一律拒绝**。
- **判断与依据**　**人工否决（陈欣源，PR #3 `48b0cab` 与提交 `746a598`）**。依据 `FR-1`（报修可用性）与 `ADR-005`（避免在稳定收尾阶段对既有测试/调用入口引入破坏性变更），否决“一刀切拒绝无标识请求”的建议；正常浏览器表单均已自动生成 UUID 标识，决策保持无标识旧入口兼容，转为重点补齐跨报修人作用域隔离与非法 UUID 拦截回归，并在文档明示防重适用边界。
- **结果**　不改动 `create_ticket` 对 `submission_id=None` 的兼容逻辑；在 `repairs/tests.py` 新增作用域与非法标识回归，将[冲刺状态](_bmad-output/implementation-artifacts/sprint-status.yaml)中 `epic-1-retro-course-followup` 置为 `done`。
- **事后验证**　`test_same_form_retry_creates_only_one_ticket_and_event`、`test_submission_id_is_scoped_to_reporter`、`test_invalid_submission_id_does_not_write_and_keeps_report` 及文件库并发重试回归全部通过。

## D-013 · 2026-11-09 / 2026-11-17 · 限制新输入长度与列表分页并保留历史长字段可读

- **触发**　2026-11-09 `bmad-code-review` 发现超长字段和未分页列表放大页面负载；2026-11-17 PR #3 边界核验。
- **智能体的建议**　限制新输入上限（160 / 240 / 4000 字符）、列表每页 25 条且摘要显示长名称，详情保留全文。
- **判断与依据**　**11-09 基线实现，11-17 陈欣源 PR #3 `48b0cab` 核验并补齐边界覆盖**。依据 `FR-2`、`FR-3`、`FR-5`，确认不截断已有历史长字段，补足刚好等于上限、超 1 字符及三类操作文字的边界测试。
- **结果**　扩展 `test_report_fields_over_limit_are_rejected_without_writes` 并新增 3 项上下限与历史可读性回归测试。
- **事后验证**　`test_report_fields_at_limits_are_saved_in_full`、`test_legacy_long_fields_remain_readable_in_full`、`test_note_length_boundary_for_progress_result_and_return` 全部通过。

## D-014 · 2026-11-09 / 2026-11-17 · 409 冲突与普通写锁下安全回显草稿并提供恢复入口

- **触发**　2026-11-09 `bmad-code-review` 发现 409/503 错误页丢失已填内容；2026-11-17 PR #3 安全与真实锁核验。
- **智能体的建议**　在 409 冲突和写锁 503 错误页回显通过校验的草稿并提供工单详情链接。
- **判断与依据**　**11-09 基线实现，11-17 陈欣源 PR #3 `48b0cab` 核验安全转义与普通写锁边界**。依据 `FR-6`、`FR-7`、`FR-9` 与 `NFR-1`，验证含 `</textarea><script>` 等 HTML 特殊字符草稿严格转义且不绕过版本保护，响应禁止缓存。
- **结果**　新增 `test_conflict_draft_is_escaped_and_has_recovery_link` 及真实 `BEGIN IMMEDIATE` 写锁下的草稿回显与详情链接断言。
- **事后验证**　工作流测试与文件数据库锁测试全部通过（400 超限草稿边界在 `D-019` 进一步补齐）。

## D-015 · 2026-11-09 / 2026-11-17 · 在身份解析外层捕获写入口 SQLite 排他锁并返回通用 503

- **触发**　2026-11-09 `bmad-code-review` 复现排他锁使登录会话读取提前抛 500；2026-11-17 PR #3 全写入口锁粒度核验。
- **智能体的建议**　在工单写入口的 `login_required` 外层捕获 SQLite 锁异常并返回通用 503，不回显未经身份和表单校验的 POST 草稿。
- **判断与依据**　**11-09 基线实现，11-17 陈欣源 PR #3 `48b0cab` 系统核验全部 6 个写入口的两种锁粒度**。依据 `ADR-002` 与 `NFR-2`，区分普通写锁（可回显已校验草稿）与排他锁（阻塞身份解析，返回通用 503），验证无数据变更。
- **结果**　在 `repairs/test_file_database.py` 新增 `_verify_locked_write_endpoints`，系统覆盖 6 个写入口在 `BEGIN IMMEDIATE` 与 `BEGIN EXCLUSIVE` 下的 503、无缓存与全表快照不变。
- **事后验证**　`FileDatabaseAcceptanceTests.test_concurrent_outcomes_and_failed_writes` 全部通过（读入口排他锁缺口在 `D-017` 补齐）。

## D-016 · 2026-12-11 · 【人工否决 #3】否决视图层手写判权，在统一服务层前置对象操作权限校验

- **触发**　2026-12-11 终期代码边界复核（第 1 轮）：发现 `repairs/views.py` 的 `update_ticket` 先执行 `form.is_valid()` 再调用服务层鉴权，导致无关成员或非跟进人发送非法 POST（如空白内容或坏版本号）时返回 `HTTP 400`（并附带 `detail_url` 甚至 `draft_content`），而非 `HTTP 403`。
- **智能体的建议**　直接在 `repairs/views.py` 中查询 `Ticket` 字段手写 `if ticket.reporter_id != request.user.pk` 做前置拦截，理由是改动面最小、无需改动服务层。
- **判断与依据**　**人工否决并指定方案（陈欣源，见[2026-12-11 决策摘录](_bmad-output/implementation-artifacts/session-evidence/2026-12-11-d016-d019-chen-xinyuan.md)）**。依据 `ADR-001`（项目规约第 1 条：对象权限与写入规则必须收口在服务/查询层，禁止散落在视图层）及 `ADR-004` / `NFR-2`（每次变更先按身份与归属校验权限），否决视图层手写判权；要求在 `repairs/services.py` 新增统一前置鉴权函数 `ensure_ticket_action_allowed`，无权用户无论表单是否合法一律返回干净 `403`（无草稿、无详情链接），同时保留事务内原有二次校验。
- **结果**　在 `repairs/services.py` 新增 `ensure_ticket_action_allowed`，在 `repairs/views.py` 的 `update_ticket` 中将其置于 `form.is_valid()` 之前；在 `repairs/test_workflow.py` 新增 `test_unauthorized_invalid_action_post_returns_403_without_draft_or_detail_link`。
- **事后验证**　4 组越权+非法表单组合均返回 `403`、`Cache-Control: no-store`、无 `detail_url` 且无草稿回显，工单及事件快照不变。

## D-017 · 2026-12-11 · 【人工否决 #4】否决全局捕获所有 OperationalError，将严格 SQLite 锁守卫复用到 4 个受保护读入口

- **触发**　2026-12-11 终期代码边界复核（第 2 轮）：发现 `home`、`handler_home`、`my_tickets`、`ticket_detail` 四个受保护读入口未包裹 SQLite 锁异常守卫，在 `BEGIN EXCLUSIVE` 排他锁下读取登录会话时直接抛 `HTTP 500`（`DEBUG=True` 下暴露堆栈）。
- **智能体的建议**　新增全局 Django Middleware 捕获全部 `OperationalError` 并统一返回 503，理由是一处中间件即可覆盖所有入口、代码改动最少。
- **判断与依据**　**人工否决并指定方案（陈欣源，见[2026-12-11 决策摘录](_bmad-output/implementation-artifacts/session-evidence/2026-12-11-d016-d019-chen-xinyuan.md)）**。依据 `ADR-002`（明确区分 SQLite 锁等待超时与其他数据库异常）与 `NFR-1`，否决吞掉所有 `OperationalError` 的全局中间件方案（否则会掩盖缺表、损坏或 SQL 缺陷）；要求抽离严格判断 `SQLITE_BUSY`/`SQLITE_LOCKED` 的共享装饰器 `handle_locked_database` 并显式包裹 4 个受保护读入口，仅把锁超时转为无缓存 503，其余 `OperationalError` 继续抛出。
- **结果**　新增 `repairs/guards.py` 提供 `handle_locked_database`，在 `repairs/views.py` 与 `accounts/views.py` 的 4 个读入口及 3 个写入口统一复用；在 `repairs/test_file_database.py` 新增 `_verify_locked_read_endpoints`，在 `repairs/tests.py` 新增 `test_non_lock_operational_error_on_read_endpoint_is_not_swallowed`。
- **事后验证**　4 个读入口在真实 `BEGIN EXCLUSIVE` 下均返回无缓存 503 且无堆栈泄漏；非锁 `OperationalError` 正常向上抛出。

## D-018 · 2026-12-11 · 【人工否决 #5】否决报修 409 冲突自动刷新 UUID，改为显式提供新表单恢复链接

- **触发**　2026-12-11 终期代码边界复核（第 3 轮）：复现同一 `submission_id` 修改内容重提触发 `HTTP 409` 后，`submit.html` 仅保留已占用的旧 UUID 且无新建链接，用户直接点提交会反复 409。
- **智能体的建议**　在 `submit_repair` 捕获 `TicketWriteConflict` 时自动给表单换一个新的 `uuid4()`，理由是用户无需跳页即可原地再次点击提交。
- **判断与依据**　**人工否决并指定方案（陈欣源，见[2026-12-11 决策摘录](_bmad-output/implementation-artifacts/session-evidence/2026-12-11-d016-d019-chen-xinyuan.md)）**。依据 `FR-1` 与 `D-012` 防重边界，否决服务端自动替换 `submission_id`（误点回退/连点时自动换 UUID 会破坏防重机制并制造重复工单）；决定保持 409 表单中的旧 UUID 不变，在模板显式提供 `重新打开新报修表单` GET 链接，由用户主动打开新表单获取新 UUID，同时保留已填文字便于复制。
- **结果**　更新 `repairs/views.py`（409 分支传入 `fresh_submit_url`）与 `repairs/templates/repairs/submit.html`；新增 `test_submission_conflict_keeps_token_and_offers_fresh_form_link`。
- **事后验证**　测试确认 409 响应保留原 `submission_id`、再次提交仍被 409 拦截不新增工单，同时页面提供 `重新打开新报修表单` 链接并保留用户输入。

## D-019 · 2026-12-11 · 【人工否决 #6】否决 400 超限错误页无上限原样回显，改为 4000 字符受控截断草稿

- **触发**　2026-12-11 终期代码边界复核（第 4 轮）：发现进度、处理结果或退回原因超过 `NOTE_LIMIT`（4000 字符，如 4001 字符）时，`form.cleaned_data` 不含 `content`，导致 400 错误页彻底丢弃用户已填内容。
- **智能体的建议**　直接将 `request.POST['content']` 原样无上限回显到 `ticket_action_error.html`，理由是实现最直接且能完整保留用户已填文本。
- **判断与依据**　**人工否决并指定方案（陈欣源，见[2026-12-11 决策摘录](_bmad-output/implementation-artifacts/session-evidence/2026-12-11-d016-d019-chen-xinyuan.md)）**。依据 `D-013`（防止超大文本放大服务端与响应负载）与 `D-014`（避免合法操作者因超限丢失草稿），否决无上限原样反射原始 POST；要求在已鉴权用户的 `400 max_length` 场景下，仅将非空白超限输入截断至前 `NOTE_LIMIT`（4000 字符）后经模板自动转义回显，并明确提示“已按 4000 字符上限截断”，空白超限仍不回显。
- **结果**　更新 `repairs/views.py`（`update_ticket` 受控截断逻辑）与 `repairs/templates/repairs/ticket_action_error.html`；新增 `test_over_limit_note_returns_400_with_bounded_escaped_draft`。
- **事后验证**　进度/结果/退回三类入口提交含 `<script>` 的 4050 字符输入均返回 `400`、截断为 4000 字符安全转义草稿并显示截断提示与详情入口；4005 个空白字符返回 `400` 且不回显草稿，数据库零写入。
