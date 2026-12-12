# 实验室报修跟踪

单实验室公共设备报修项目。成员提交报修，负责人接单、记录进度并提交验收，报修人试打后确认关闭或退回。

[下载 Word 版 README](README.docx)，查看庄博文与 BMAD 智能体的交互过程和最终项目文件结构。

## 与 BMAD 智能体的交互过程

以下从组员庄博文的操作角度记录关键输入、人工判断和产出。

| 阶段 | 我怎样与智能体交互 | 产出与核查 |
| --- | --- | --- |
| 确认需求 | 我用 `bmad-product-brief` 梳理模拟的「公共打印机卡纸」案例，指出接单后容易断档。我确认试打失败时须填写原因、退回原工单并由原负责人继续处理。组员确认范围与两条验收路径后，我再请 `bmad-prd` 整理需求。 | 产品简报与 PRD。原始对话和人工判断见[过程证据](_bmad-output/implementation-artifacts/process-evidence.md)与[决策日志](decision-log.md)。 |
| 设计与拆分 | 智能体早期给出 7 条故事。我对照讲义后要求至少 3 个史诗、12 条故事，并要求验收标准能转成测试断言。随后让 BMAD 根据 PRD 和架构拆分故事、补充项目规约，再用 `bmad-sprint-planning` 做实施就绪检查。 | 5 条架构决策、3 个史诗、12 条故事、31 条验收标准，以及[冲刺状态](_bmad-output/implementation-artifacts/sprint-status.yaml)。 |
| 实施与评审 | 我从登录和报修开始，用 `bmad-build` 按故事推进。12 条故事进入待评审后，我要求用 `bmad-code-review` 核查、修复并复测，再更新为完成。 | [正式代码评审](_bmad-output/implementation-artifacts/code-review.md)记录两条验收路径，包含直接关闭，以及退回原单、再次提交验收后关闭。测试同时覆盖并发验收和权限隔离。 |
| 实验与复盘 | 我委托 Codex 自动复跑实验 A。X 组使用完整 BMAD 产物实现追加进度，Y 组根据口述需求实现填写结果并提交验收。两组使用同一代码基线，按共同标准评审。 | [终期复盘](retrospective.md#2026-12-01-实验-a-自动复跑)与[复跑证据](_bmad-output/implementation-artifacts/experiment-a/rerun-2026-12-01/)，包含操作方式、补丁、检查结果和实验限制。 |

## 最终项目文件结构

以下按仓库目录层级列出主要文件。同类迁移、模板和故事卡合并展示。

```text
lab-repair-tracker/
├── README.docx                        课程要求的交互过程与项目文件结构说明
├── README.md                          项目说明、运行步骤与课程交付索引
├── manage.py                          Django 管理入口
├── pyproject.toml / uv.lock            依赖声明与版本锁定
├── lab_repair/                         Django 项目配置与服务入口
│   ├── settings.py                    应用、SQLite 与中间件配置
│   ├── urls.py                        页面与业务操作路由
│   └── asgi.py / wsgi.py              服务入口
├── accounts/                           登录、角色与演示账号
│   ├── roles.py / views.py             角色校验与账号页面
│   ├── message_storage.py             登录会话隔离的操作提示
│   └── management/commands/
│       └── seed_demo_accounts.py      初始化演示账号
├── repairs/                            报修主业务
│   ├── models.py / forms.py            工单、事件和表单校验
│   ├── services.py / queries.py        工单写入、状态流转和查询
│   ├── views.py / guards.py            请求处理与数据库锁保护
│   ├── migrations/ / templates/        数据迁移与页面模板
│   └── tests.py / test_workflow.py / test_file_database.py
│                                       功能、流程与文件 SQLite 测试
├── .agents/skills/ / _bmad/            BMAD 技能、配置、脚本与自定义核查工作流（bmad-course-audit）
├── _bmad-output/
│   ├── planning-artifacts/             简报、PRD、架构、史诗与开发规约
│   └── implementation-artifacts/
│       ├── spec-*.md                   故事规格与收尾记录
│       ├── sprint-status.yaml          冲刺状态
│       ├── code-review.md              正式评审
│       ├── traceability-matrix.md      全量 FR/NFR→ADR→故事→测试追溯矩阵
│       ├── custom-workflow-audit.md    自定义工作流自动核查报告
│       ├── process-evidence.md         人工决策与状态流转记录
│       ├── session-evidence/           补充决策与真实使用者核对凭据
│       └── experiment-a/               实验输入、首轮补丁和检查输出
├── decision-log.md                     人机决策日志
├── retrospective.md                    终期复盘
└── demo/                               十分钟终期演示
```

## 本地启动

准备 Python 3.12 和 `uv`，在包含 `manage.py` 的练习目录中运行：

```powershell
uv sync --locked --python 3.12
uv run --locked python manage.py migrate
uv run --locked python manage.py seed_demo_accounts
uv run --locked python manage.py runserver 127.0.0.1:8000
```

打开 [登录页](http://127.0.0.1:8000/login/)。项目依赖由 `uv.lock` 锁定为 Django 5.2.19 及其传递依赖，SQLite 由当前 Python 提供。可以用以下命令查看实际版本：

```powershell
uv run --locked python -c "import sys, sqlite3, django; print(sys.version.split()[0], django.get_version(), sqlite3.sqlite_version)"
```

## 演示账号

| 角色 | 用户名 | 本地演示密码 |
| --- | --- | --- |
| 普通成员 | `demo_member` | `LabDemo-Member-2026!` |
| 负责人 | `demo_handler` | `LabDemo-Handler-2026!` |

上述账号和开发服务器配置仅用于本机演示。账号存于根目录的 `db.sqlite3`。停止服务器后重新运行最后一条启动命令即可继续登录。重复执行初始化命令会保留现有账号和密码。遇到同名账号状态或角色冲突，或负责人组已有额外权限时，命令会报错。

## 验证

成功提示使用绑定当前登录会话的签名 Cookie，不再为提示额外写入数据库会话。退出或切换账号后，旧提示不会显示给新会话。提示按 Cookie 容量保留最近记录；工单详情中的事件历史是持久记录。

```powershell
uv run --locked python manage.py check
uv run --locked python manage.py test
```

D-011 至 D-019 的逐项代码与测试对应、边界修复和复跑命令见 [验证记录](_bmad-output/implementation-artifacts/d011-d015-verification.md)。D-011 由汪凌志在 PR #2 切换为绑定登录会话的签名 Cookie、陈欣源在 PR #3 复跑核验；D-012 及 D-016 至 D-019 的人工裁决原始凭据见[2026-12-11 决策摘录](_bmad-output/implementation-artifacts/session-evidence/2026-12-11-d016-d019-chen-xinyuan.md)。

1. 在未登录时直接打开 [应用首页](http://127.0.0.1:8000/)，应跳到登录页。
2. 用普通成员登录，首页显示「普通成员」。直接访问 [负责人入口](http://127.0.0.1:8000/handler/) 应收到 403。
3. 退出后用负责人登录，首页显示「负责人」，可以打开负责人入口。
4. 按 `Ctrl+C` 停止开发服务器并重新启动，两个账号应仍能登录。

## 提交报修

升级已有练习目录后，先按启动步骤执行 `migrate`。用普通成员登录，在首页打开「提交公共设备报修」。填写设备名称「公共打印机」、位置「实验室公共区」和故障描述「卡纸，无法打印」。提交后，首页会显示新工单编号和「待接单」。留空任一项会提示补填，已填写的内容会保留。

在首页打开「我提交的工单」，可以按最近更新时间查看自己提交的记录。待接单工单的跟进人显示「尚无跟进人」。点击工单编号可核对设备名称、位置、故障描述、状态和最近更新时间。自动化测试使用两个普通成员账号验证，直接访问别人的工单详情和访问不存在的工单都会收到同样的 404 页面。

工单列表每页 25 条。新报修的设备名称、位置和故障描述分别最多 160、240 和 4000 字符。较长的历史设备名称在列表显示摘要，详情保留全文。同一份报修表单重试会返回原工单，另报一张工单时请重新打开报修表单。

用负责人账号登录，从首页打开「负责人入口」，可切换「待接单工单」和「我接下的工单」，并点击编号查看详情。普通成员使用「我提交的工单」查看自己提交的记录。

负责人在待接单工单详情点击「接单」后，工单进入「处理中」并出现在「我接下的工单」。报修人刷新详情即可看到跟进人。若另一位负责人已接下同一张工单，旧页面提交时会提示刷新待接单列表。

## 用打印机卡纸验收

1. 用普通成员账号提交「公共打印机卡纸」。用负责人账号接单，在详情追加一条或多条处理进度。报修人在详情可看到跟进人、最新进度和记录时间。
2. 负责人填写处理结果并点击「提交验收」。报修人试打一页，成功时点「确认修好并关闭」。
3. 用另一张工单验证失败路径。报修人填写「试打仍卡纸」并点击「退回继续处理」。原负责人在原工单上继续处理并再次提交验收。复测通过后由报修人关闭，详情保留前后两轮处理结果及退回原因。

`uv run --locked python manage.py test` 会验证两条路径、角色权限和旧页面提交。独立的临时 SQLite 文件测试还会验证同轮关闭与退回竞争、事件写入失败回滚和真实写锁超时。

操作遇到版本冲突或数据库暂时不可用时，错误页提供详情入口。已经填好的有效进度、处理结果或退回原因可从页面复制，再按最新工单状态重新提交。单条进度、处理结果和退回原因最多 4000 字符。

## 课程交付物

| 阶段 | 文件 |
| --- | --- |
| 分析与规划 | [产品简报](_bmad-output/planning-artifacts/briefs/brief-BMAD-Codex-练习-20261108-2026-11-09/brief.md) · [PRD](_bmad-output/planning-artifacts/prds/prd-BMAD-Codex-练习-20261108-2026-11-09/prd.md) |
| 方案 | [架构及五条 ADR](_bmad-output/planning-artifacts/architecture/architecture-BMAD-Codex-练习-20261108-2026-11-09/architecture.md) · [三个史诗和十二条故事](_bmad-output/planning-artifacts/epics.md) · [项目上下文](_bmad-output/planning-artifacts/project-context.md) |
| 实施与验证 | [故事卡目录](_bmad-output/implementation-artifacts/) · [冲刺状态](_bmad-output/implementation-artifacts/sprint-status.yaml) · [正式代码评审](_bmad-output/implementation-artifacts/code-review.md) · [全量双向可追溯性矩阵](_bmad-output/implementation-artifacts/traceability-matrix.md) |
| 复盘与演示 | [决策日志](decision-log.md) · [终期复盘](retrospective.md) · [实验 A 原始证据](_bmad-output/implementation-artifacts/experiment-a/) · [10 分钟演示](demo/实验室报修跟踪-终期演示.mp4) |
| 自定义工作流（加分项） | [bmad-course-audit 工作流](.agents/skills/bmad-course-audit/SKILL.md) · [团队覆盖配置](_bmad/custom/bmad-course-audit.toml) · [自动化核查报告](_bmad-output/implementation-artifacts/custom-workflow-audit.md) |

验收抽查可查阅完整的[双向可追溯性矩阵（覆盖全部 FR-1 至 FR-9 及 NFR-1、NFR-2）](_bmad-output/implementation-artifacts/traceability-matrix.md)，以下为两条代表性抽查链路：

- FR-6 追加进度 → ADR-001、ADR-003、ADR-005 → Story 2.3（AC-2.3a 至 AC-2.3c）→ [进度及权限测试](repairs/test_workflow.py)（`RepairWorkflowTests.test_progress_history_and_successful_acceptance` 等）。
- FR-9 失败退回 → ADR-003、ADR-004、ADR-005 → Story 3.2（AC-3.2a 至 AC-3.2d）→ [退回、复测及旧请求测试](repairs/test_workflow.py)（`RepairWorkflowTests.test_return_retry_and_old_version_rejection` 等）。[文件 SQLite 测试](repairs/test_file_database.py)进一步验证 NFR-1 的并发胜出结果、写入回滚与读写锁超时；NFR-2 覆盖[登录与消息测试](accounts/tests.py)、[列表、详情和写入权限测试](repairs/tests.py)与[工作流前置鉴权测试](repairs/test_workflow.py)。

演示使用真实浏览器操作的分段画面和合成中文旁白。00:00 介绍案例和范围，01:00 开始报修与接单，04:30 展示两条验收路径，06:30 检查越权，07:00 介绍两条 NFR、架构取舍、评审和实验 A。

## 终期核对与边界说明

以下按分工汇总终期核对状态与诚实边界说明（按本组收到的课程口径，实验 B 和第三周临时需求变更免做）；所有可公开记录均已归档至[课程过程证据](_bmad-output/implementation-artifacts/process-evidence.md)。

| 负责人 | 终期核对状态与边界说明 | 对应凭据 |
| --- | --- | --- |
| 吴方博 | **已完成（2026-12-11）。** 以实验室日常公共设备普通报修成员的真实业务角色完成场景、群聊痛点与第一版功能需求确认并归档（明确标注组员业务角色、不虚构外部访谈）；按课程要求（不含实验 B）补齐全量双向可追溯性矩阵、构建并运行自定义工作流 `bmad-course-audit`，修复 2 处 Markdown 失效锚点与 5 处规划文档残留草稿表述，实现全库检查项 100% 通过。 | [真实使用者确认与终期自检记录](_bmad-output/implementation-artifacts/session-evidence/2026-12-11-real-user-and-audit-wu-fangbo.md) · [双向可追溯性矩阵](_bmad-output/implementation-artifacts/traceability-matrix.md) · [自定义工作流核查报告](_bmad-output/implementation-artifacts/custom-workflow-audit.md) |
| 陈欣源 | **已完成（2026-12-11）。** 已对照 Git 历史校准 D-011 至 D-015 的真实时间线与主体（还原 D-011 为汪凌志 PR #2 实现、保留 D-012 真实否决），并在终期代码复核中亲自裁决并落地 D-016 至 D-019（4 项真实代码边界修复 + 回归测试），全库有效人工否决/实质修正已达 **6 条**（D-004、D-012、D-016、D-017、D-018、D-019）。 | [决策日志](decision-log.md) · [2026-12-11 边界复核决策记录](_bmad-output/implementation-artifacts/session-evidence/2026-12-11-d016-d019-chen-xinyuan.md) · [验证记录](_bmad-output/implementation-artifacts/d011-d015-verification.md) |
| 汪凌志 | **已归档本地冲刺证据与收尾记录。** 11-09 全部本地状态流转检查点（`backlog:12 → review:6 → review:12 → done:12`）与 PR #2 架构收尾（16 项回归测试）均已归档；课堂 M1–M4 现场安排以实际课程记录为准，仓库不事后虚构线下会议记录。 | [课程过程证据](_bmad-output/implementation-artifacts/process-evidence.md#首笔-git-提交前的冲刺状态) · [冲刺状态](_bmad-output/implementation-artifacts/sprint-status.yaml) · [收尾规格](_bmad-output/implementation-artifacts/spec-6-10-completion.md) |
| 庄博文 | **已归档两轮实验 A 证据并同步演示视频（2026-12-11）。** 11-09 与 12-01 两轮隔离实验的基线补丁、首轮补丁、共同检查器与运行日志已完整归档，并在[终期复盘](retrospective.md)中如实说明委托 Codex 发起的实验限制；演示视频已同步更新测试数与签名 Cookie 口径。 | [终期复盘](retrospective.md) · [实验 A 复跑证据](_bmad-output/implementation-artifacts/experiment-a/rerun-2026-12-01/) · [10 分钟演示](demo/实验室报修跟踪-终期演示.mp4) |

## 小组分工

| 组员 | 姓名 | 实际负责事项及产物 |
| --- | --- | --- |
| 1 | 陈欣源 | 负责 D-011 至 D-015 边界核验与回归补齐（2026-11-17 提交 `48b0cab` / PR #3、2026-12-05 `746a598`）及 D-016 至 D-019 终期边界缺陷修复与人工裁决（2026-12-11）：① 复跑核验 D-011 签名 Cookie 与 D-013~D-015 既有边界，新增 6 项回归及 `_verify_locked_write_endpoints`（60 → 66 项），并就 D-012 否决史诗 1 复盘一刀切拒绝无 `submission_id` 旧入口的建议，关闭 `epic-1-retro-course-followup`；② 2026-12-11 针对 4 项真实边界缺陷亲自否决 AI 草率建议并落地代码与回归（66 → **70 项**）：在 `repairs/services.py` 新增 `ensure_ticket_action_allowed` 前置对象鉴权，消除无权非法 POST 返回 400 泄漏（D-016）；抽离 `repairs/guards.py::handle_locked_database` 并保护 4 个读入口在 `BEGIN EXCLUSIVE` 下返回无缓存 503 且不吞非锁异常（D-017）；在 `submit.html` 409 冲突页保留旧 `submission_id` 并提供显式新表单恢复链接（D-018）；在 `update_ticket` 400 超限场景实现 4000 字符受控转义草稿截断回显（D-019）。产物见[锁守卫](repairs/guards.py)、[服务层](repairs/services.py)、[视图](repairs/views.py)、[验证记录](_bmad-output/implementation-artifacts/d011-d015-verification.md)、[2026-12-11 决策摘录](_bmad-output/implementation-artifacts/session-evidence/2026-12-11-d016-d019-chen-xinyuan.md)与[70 项完整测试输出](_bmad-output/implementation-artifacts/d011-d015-verification/test-output.txt)。 |
| 2 | 庄博文 | 负责需求确认、课程要求核对和交付协调。选定「公共打印机卡纸」作为验收案例，明确接单后进度更新容易中断。确认第一版聚焦单实验室报修，验收失败时退回原工单并保留原负责人。核对讲义后，将故事拆分目标从 7 条调整为至少 12 条，并确认以现有 PRD 作为后续设计输入。要求 12 条故事完成正式代码评审、修复及复测后再更新冲刺状态。委托 Codex 复跑实验 A，发起对历史对话和冲刺记录的核查与归档，并委托 Codex 整理本页的 BMAD 交互过程和项目文件结构。提交前负责确认实验 A 的操作口径、汇总小组核对结果并提交仓库链接。详见[决策日志 D-001 至 D-005](decision-log.md)、[过程证据](_bmad-output/implementation-artifacts/process-evidence.md)和[实验 A 复盘](retrospective.md#2026-12-01-实验-a-自动复跑)。 |
| 3 | 汪凌志 | 负责 D-006 至 D-010 架构落实与收尾（提交 `78111ea`）：核查并收尾五条 ADR 实现；成功提示改用绑定当前登录会话的签名 Cookie 存储（[消息存储](accounts/message_storage.py)、[消息测试](accounts/test_messages.py)）；将详情历史与最新进度读取统一至查询层（[查询层](repairs/queries.py)、[视图](repairs/views.py)）；补齐同状态旧版本、无 CSRF、事件异常回滚、角色撤销、伪造身份及提交后写锁/排他锁等 16 项回归测试（[工作流测试](repairs/test_workflow.py)、[文件 SQLite 测试](repairs/test_file_database.py)）；输出[收尾规格](_bmad-output/implementation-artifacts/spec-6-10-completion.md)并同步架构文档、[决策日志](decision-log.md)、[终期复盘](retrospective.md)及[冲刺状态](_bmad-output/implementation-artifacts/sprint-status.yaml)。 |
| 4 | 吴方博 | 负责任务拆分、端到端验收、项目复盘、演示交付及 2026-12-11 终期核查与自定义工作流落地（GitHub `WuF1125`）：整理[功能模块与任务拆解](_bmad-output/planning-artifacts/epics.md)（3 个模块、12 项功能点、31 条验收标准）、[项目开发规范](_bmad-output/planning-artifacts/project-context.md)及[实施记录目录](_bmad-output/implementation-artifacts/)；执行普通成员/负责人双角色和「公共打印机卡纸」两条完整验收路径及越权检查，整理[正式代码评审](_bmad-output/implementation-artifacts/code-review.md)；汇总各阶段复盘（[阶段 1](_bmad-output/implementation-artifacts/epic-1-retro-2026-11-09.md)、[阶段 2](_bmad-output/implementation-artifacts/epic-2-retro-2026-11-09.md)、[阶段 3](_bmad-output/implementation-artifacts/epic-3-retro-2026-11-09.md)）、[终期复盘](retrospective.md)与[实验 A 原始证据](_bmad-output/implementation-artifacts/experiment-a/)，完成[10 分钟演示](demo/实验室报修跟踪-终期演示.mp4)与交付物归档；2026-12-11 补录实验室普通报修成员真实场景需求确认（[确认与自检记录](_bmad-output/implementation-artifacts/session-evidence/2026-12-11-real-user-and-audit-wu-fangbo.md)），补齐全量[双向可追溯性矩阵](_bmad-output/implementation-artifacts/traceability-matrix.md)，构建 BMAD 自定义交付物核查工作流 [bmad-course-audit](.agents/skills/bmad-course-audit/SKILL.md) 与[团队覆盖配置](_bmad/custom/bmad-course-audit.toml)，定位并修复 2 处失效 Markdown 锚点与 5 处已批准规划文档草稿残留表述，输出[自动化核查报告](_bmad-output/implementation-artifacts/custom-workflow-audit.md)。 |

## AI 使用声明

小组确认了简报范围、验收失败退回规则和两条验收路径。开发与验证过程使用的 AI 工具及模型版本包括：Codex（`gpt-6.1-sol`，通过 BMAD 技能辅助起草规划文档、拆分故事、实现 Django 应用、补充自动化测试、执行代码评审与复盘，并制作演示）以及 Antigravity（Gemini 4 Hydrogen 与 Gemini 4 Neon，用于作业核查、D-016 至 D-019 边界代码修复、文档口径与断链修复及 `bmad-course-audit` 自定义工作流构建）。人工判断和委托给智能体的判断分开记录。实验 A 于 11 月 9 日执行，12 月 1 日由庄博文委托 Codex 在两个隔离目录自动复跑。两轮分别保留运行记录、首轮补丁和评审结果。详见[终期复盘](retrospective.md)和[12 月 1 日复跑证据](_bmad-output/implementation-artifacts/experiment-a/rerun-2026-12-01/)。

本地 Git 的首笔提交保存的是此前已通过评审的实现快照，后续提交记录实际收尾和复盘。首笔提交前的状态流转、需求讨论与人工取舍来源见[本地过程证据补录](_bmad-output/implementation-artifacts/process-evidence.md)。早期逐故事 Git 提交和成员贡献按实际记录核对。
