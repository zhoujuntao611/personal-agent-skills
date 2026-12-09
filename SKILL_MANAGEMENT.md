# Personal Agent Skills 管理说明

本目录统一保存个人技能、来源记录、部署工具和整理结果。初次整理保留技能正文及附属文件，不改系统或插件内置文件，不新增 `AGENTS.md` 规则。后续按用户要求新增科研 Supervisor 定制版；上游原包只供评估，没有整包安装。

## 目录与管理范围

```text
personal-agent-skills/
  skills/
    global/       全局通用
    research/     科研专用
    product/      产品开发专用
    archive/      实验及归档
  registry/
    managed-skills.json  当前19个个人技能的部署注册清单
    inventory.json       全机扫描得到的技能路径、元数据和来源证据
    script-audit.json    脚本静态风险线索
  scripts/               部署、校验和恢复工具
  evidence/              检查证据与验证结果
  backups/               调整前备份，Git 忽略
  state/                 部署收据及恢复隔离目录，Git 忽略
```

四类个人技能当前共19个：

- **全局通用（1）**：`write-without-padding`，保留防御性与冗余写作审查。
- **科研专用（6）**：`jupyter-notebook`、`matplotlib`、`scientific-visualization`、`patent-disclosure-skill`、`uav-gnss-research-advisor`、`uav-gnss-paper-supervisor`。
- **产品开发专用（2）**：`write-prd`、`babysit`。
- **实验及归档（10）**：`canvas`、`create-hook`、`create-rule`、`create-skill`、`create-subagent`、`migrate-to-skills`、`shell`、`statusline`、`update-cli-config`、`update-cursor-settings`。这些旧 Cursor 技能移出原发现目录，完整保留，部署工具不提供 archive 的批量启用。

另将 `hatch-pet` 和 `hatch-pet.broken-20260914-122738` 两个缺少 `SKILL.md` 的遗留目录完整归档到 `skills/archive/`。它们不属于上述19个完整技能，也不纳入正常技能部署。

全机扫描记录了 2,462 个 `SKILL.md` 路径、2,109 种不同正文，全部读取成功，包括安装、插件版本、源码仓库、测试样例、缓存和路径别名。这个数字不表示安装了 2,462 个技能，也不表示它们同时进入上下文。实际安装状态、去重口径和格式问题以 [SKILL_INVENTORY.md](SKILL_INVENTORY.md) 及注册数据为准。

系统、插件及其他应用内置技能只登记路径、版本、来源和风险，不复制进个人部署包，不修改其正文。调整前后比较的 499 个内置 `SKILL.md` 及 Codex 内置代码哈希均无变化。第三方源码副本和缓存也不自动提升为安装。

## 本机整理方式

调整前的配置和个人技能原件保存在 `backups/bootstrap-*/`；原件目录位于对应备份的 `originals/`。统一管理目录中的副本保留完整文件树，迁移验证比较正文和文件树哈希。

全局和产品技能保留原安装路径的 Windows junction。5 个科研技能的旧全局 junction 已移至 `state/retired-compat-20261208-124545/` 保留，不再作为全局技能入口。

Jupyter 的旧目录仅保留一个指向统一管理目录 `scripts/` 的子 junction，不含 `SKILL.md`；这让旧 `new_notebook.py` 路径可达，同时避免成为全局技能入口。其余 4 个科研技能的旧全局入口不存在。

5 个科研技能在全局配置中按**原 `SKILL.md` 绝对路径**禁用，保留该记录以防旧入口被重新导入。9 个已有科研项目各有 5 个 `.agents/skills/` junction，共 45 个项目入口。当前 Codex 会归并指向同一实际目录的全局与项目 junction，曾使全局禁用同时影响项目入口；最终通过移出科研旧全局入口解决，未创建或修改项目 `.codex/config.toml`，也未改 `AGENTS.md`。

分类与当前启用范围分开记录：本机 `write-prd`、`babysit` 保留原入口，其精确任务触发仍可全局选择；跨设备部署脚本要求将 product 安装到指定项目。归档技能的原发现入口已移出。

Codex 按技能描述选择技能，选中后才读取完整正文；支持用户级和项目级技能目录、链接目录，以及通过 `[[skills.config]]` 按路径禁用技能。修改启用配置后应重启，再查看选择列表。具体加载和禁用语义参见 [官方技能文档](https://learn.chatgpt.com/docs/build-skills)。

初次整理时的独立 CLI 结果为普通目录15项、科研目录20项。加入 Supervisor 定制后，普通目录仍为15项，当前 `ion投稿` 项目21项（6个科研技能，均为 repo），`报告` 项目仍20项；三处均0错误。这些是受测 CLI 配置下的发现结果；本聊天已注入的技能清单与独立进程不同，不能据此判断是否已重载。重启 Codex 客户端后，应用新的技能目录与配置。

## 跨设备部署

部署工具只使用本仓库已经保存的个人技能，不联网取包，不安装 Python/npm 依赖。先将仓库克隆到新设备，进入仓库根目录；管理器仅需 Python 3 标准库。跨设备持续同步推荐显式使用 --mode link，首次部署、日常拉取与推送命令见 README.md。

以下命令适用于 PowerShell；将示例项目路径换成实际目录。未加 `--apply` 的部署和恢复只预演。

```powershell
python scripts/manage.py --help
python scripts/manage.py verify
```

本机已有 `D:/Codex/.codex/skills/` 兼容入口，检查全局部署应沿用该根目录，避免另建一份同名入口：

```powershell
python scripts/manage.py plan --profile global --skills-root 'D:/Codex/.codex/skills'
```

新设备尚未部署时，global 默认部署到当前用户的 `.agents/skills/`：

```powershell
python scripts/manage.py plan --profile global
python scripts/manage.py deploy --profile global --apply
```

科研和产品技能必须指定项目：

```powershell
python scripts/manage.py plan --profile research --project 'D:/科研项目'
python scripts/manage.py deploy --profile research --project 'D:/科研项目' --apply
python scripts/manage.py deploy --profile product --project 'D:/产品项目' --apply
```

默认使用完整复制，适合跨设备。Windows 本机需要共享同一份源文件时，可显式选择 junction：

```powershell
python scripts/manage.py deploy --profile research --project 'D:/科研项目' --mode junction --apply
```

新设备需要自定义全局目录时，可通过 `--skills-root` 指定实际发现目录；先确认标准用户根没有同名入口。本机已有全局安装，不能将任意临时目录当作第二套全局部署目标。

research/product 的目标固定为所选项目的 `.agents/skills/`；若同时提供 `--skills-root`，必须恰好指向该目录。`--repo` 可指定另一份本仓库根目录。PowerShell 包装 `scripts/deploy.ps1` 提供同义参数，Python 命令是排查问题的基准。

部署前校验注册清单及源内容。目标同名且内容一致则跳过；同名有任何差异就拒绝，保留目标原样。工具不把同名自建技能当作可覆盖对象。每次实际部署生成 `state/` 收据，用于追踪本次新增的目录。新建 global 入口前，还检查当前 `USERPROFILE` / `Path.home()` 下的 `.agents/skills/`、`.codex/skills/` 及环境变量 `CODEX_HOME/skills/`；其他标准用户根已有同名入口时，即使内容相同也拒绝重复部署，并提示沿用原根目录。这项检查不涵盖所有外部应用或任意自定义根目录，更换全局根目录前仍应查看主清单和 Codex 选择列表。

新设备还需核对技能自身的路径和环境依赖。特别是 Jupyter 的旧 helper 路径：本机仅通过 `scripts/` 子 junction 保持兼容，项目复制部署不会自动改写技能正文，也不会额外创建全局兼容入口。必要时使用已部署技能内 `scripts/new_notebook.py` 的实际路径。业务工具、MCP 连接、浏览器、字体和 API 凭据均需另行核对。

## 恢复与停用

跨设备部署的恢复使用对应收据，先预演，再执行：

```powershell
python scripts/manage.py restore --manifest 'D:/Codex/personal-agent-skills/state/<部署收据>.json'
python scripts/manage.py restore --manifest 'D:/Codex/personal-agent-skills/state/<部署收据>.json' --apply
```

恢复只处理该收据记录的新部署目录，将其移至 `state/restored/<收据标识>/<技能名>/`，不永久删除。部署后有改动的目录会被拒绝恢复，以免丢失新内容。同内容跳过的既有技能不属于本次新增项，不纳入恢复。copy 部署可跨卷搬移恢复；junction 恢复使用重命名，跨卷会安全失败并保留原入口，需依据收据人工处理。

上述 restore 用于部署收据，不能替代本次初始迁移的恢复。本次整理使用以下专用恢复命令，先预演；确认当前状态与清单一致后才加 `--apply`：

```powershell
python scripts/restore_bootstrap.py --manifest 'D:/Codex/personal-agent-skills/state/bootstrap-20261208-124059.json'
python scripts/restore_bootstrap.py --manifest 'D:/Codex/personal-agent-skills/state/bootstrap-20261208-124059.json' --apply
```

脚本使用 `backups/bootstrap-20261208-124059/` 内的原件及配置备份，按原路径恢复。恢复前检查配置、文件树和入口是否已变化；保留后来修改，不用旧备份整体覆盖。专用恢复的预演及验证结果见 [CHANGELOG.md](CHANGELOG.md) 和 `evidence/`。

暂时停用个人技能时，优先使用可恢复的配置禁用或将入口移出发现目录。不要仅改成 `skill.disabled` 等名字后继续留在会递归扫描的目录里，也不要把备份放入 `.agents/skills/`。启用归档技能前先复核其平台、触发范围和目标路径，单独恢复所需项。

## 写作技能怎样协作

领域技能决定事实、证据、术语和必要格式；`write-without-padding` 在交付前做一次必要的冗余与防御性表述审查。用户指定的模板、修改范围及语气优先。已清楚的文本不反复润色，不设固定删减比例，不通过删除必要限定来强化结论。

PRD 的验收行为、专利的技术关系、论文的证据边界均应保留。重复免责声明可以合并，影响理解的条件应留在需要独立阅读的位置。评审任务交付问题和定位，改稿任务交付修改结果，不额外叠加多套通用写作流程。

科研图形优先用 `scientific-visualization` 管理数据表达、可读性和导出检查；只有需要细调 Matplotlib API 时再加载 `matplotlib`。两者的版本示例不能当作必须同时安装的环境约束，使用项目已有锁文件和实际兼容版本。

专利技能要求固定摘要及反复追加交互引导，属于尚未修改的源级冗余；详见清单。此次保留原内容，不通过新增另一套全局润色技能解决它。

## 来源、许可证与脚本风险

来源以本地 manifest、安装记录、Git remote/revision、许可证文件及其哈希为证据。缺证据标记 unknown，不根据目录名、作者名或依赖库的许可推定技能许可。所有者已于2026-12-09明确授权现有仓库直接公开；包级许可与缺口仍逐项保留，不为整个仓库赋予统一许可。

本次没有运行被审计技能的安装器。尤其是专利技能 `tools/oa/book_to_skill_setup.py` 仍保留原始风险：读取远程 README 决定未固定版本的安装命令，并在 clone 回退时删除同名目标目录。`ensure-skill --no-install` 也会联网取 README。不要将这个脚本用作离线发现或验收命令；未来确需安装其依赖时，应先单独审阅来源和目标，取得明确授权并备份。

`registry/script-audit.json` 是静态启发式结果。网络请求、subprocess、删除函数等匹配项需要人工结合调用链复核；它既不是恶意代码判定，也不证明未命中的代码安全。禁用和科研范围限制只控制发现与选择，不能阻止用户或其他程序直接执行文件，也不构成安全沙盒。

## 验证与后续维护

每次变更后先运行 `python scripts/manage.py verify`，检查全部四类的基础 frontmatter 必需字段、正文哈希、文件树哈希和源目录链接边界。解析器检查 `name`、`description`，并非完整 YAML 规范校验；文件树哈希覆盖正文、脚本、引用和资源，忽略 `.git`、`__pycache__`、`*.pyc`。这个命令不执行业务脚本。更新个人技能后，应人工确认 diff、更新注册哈希，再重新校验，不能只为消除校验失败而接受未知内容。

实际验收还包括：在普通项目查看全局技能，在科研项目查看科研入口，显式选择目标技能，并用边界任务确认不会误选。插件业务调用依赖联网工具及服务权限；未经实际调用的功能只标记为静态通过或未测试。完整发现、选择与调用结果及未解决问题以 `evidence/` 和 [SKILL_INVENTORY.md](SKILL_INVENTORY.md) 为准，不将目录可读或静态校验等同于全部业务调用成功。

版本变更应同时记录 [CHANGELOG.md](CHANGELOG.md)，包括旧路径、新路径、范围、备份位置、验证结果及遗留问题。提交前检查 diff，不提交凭据、完整用户配置、备份或运行态收据；未明确授权时不推送远端。

本仓库使用 `.gitattributes` 保留原文件字节与换行。已从 Git 索引导出独立副本并通过 18 个包的完整校验，避免 Windows 换行设置影响跨设备部署。扫描与报告重建使用现有 PyYAML；部署管理器本身仅需 Python 标准库，不会安装依赖。

专用初始恢复脚本按步骤写入 `state/restored-*/restore-journal.json`。中途中断后可用同一命令继续；已完成动作需通过哈希和目标复核。11 项隔离测试覆盖移除入口、搬回原件、保留 helper、恢复配置后的中断，以及拒绝新内容、未知配置和不完整复制。复制不完整时保留双方并停止，需人工处理。

## GitHub 与跨设备同步（2026-12-08）

2026-12-08 首次同步到私有仓库；2026-12-09 所有者明确授权该仓库直接公开： https://github.com/zhoujuntao611/personal-agent-skills 。跨设备以本机克隆目录为主版本，用 `--mode link` 创建入口：Windows 使用 junction，macOS/Linux 使用目录符号链接；原 `copy` 模式仍不覆盖旧内容，复制部署不会自动跟随仓库更新。

`python scripts/sync.py` 查看状态；`pull` 仅在工作区干净、main 可以快进时拉取；`push` 仅推送已提交且通过完整性与出站检查的 main，不自动提交或强推。每台设备独立选择自己的全局目录和项目，不同步凭据、完整用户配置、原始备份或 state 收据。历史审计元数据中的旧路径仅供追溯。

ChatGPT Work 同样支持 Skills，本地部署脚本仍面向 Codex。已另备 `.agents/plugins/marketplace.json` 和只含科研 Supervisor 的 Work 插件包，尚未实际在 Work 安装。桌面添加市场、界面安装及网页管理员导入步骤见 README.md；公开 GitHub 本身不会自动安装到 Work。

## Supervisor 定制与公开边界

新增科研技能 `uav-gnss-paper-supervisor`，只在当前 ION 项目增加入口，未覆盖原有18个包，也未改变旧项目组合。原始上游版本只保存在忽略的 evidence/，不作为安装。变更前备份位置与校验记录保存在 evidence/supervisor-customization/。

定制版的八个文件只包含领域规则、来源许可与七篇写法案例，没有个人路径、私人稿件作者名单、未发表结果或论文全文。补充 IEEE TSP 与 Automatica 案例，并明确后者仅核读作者稿的缓存章节、未复核正式版版式。所有者选择直接公开原仓库并保留历史；原路径和未明许可记录不因此删除。详细解释见 SUPERVISOR_REVIEW.md 和 PUBLICATION_REVIEW.md。

Work 插件中的八个源文件与科研主版本逐字节相同，另有 `agents/openai.yaml` 限制 Codex 隐式调用。用 `python scripts/verify_work_plugin.py` 核对副本、清单与许可，更新源文件时同步维护发布副本和版本。插件只提供安装源，不写入当前用户的插件配置或系统内置目录。

2026-12-09 按用户要求，写法学习默认优先三篇已核实获奖论文与 Hu–Leus（IEEE TSP 2017）。Bishop 保留为理论补充，两篇 ITM 保留为同题技术/实验对照；七篇资源均保留，主范文清单与选用依据记录在 `references/papers.json`。Work 插件同步升级为1.0.1。
