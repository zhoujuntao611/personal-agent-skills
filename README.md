# Personal Agent Skills

个人技能版本库，供多台电脑同步。GitHub 保存技能主版本和管理工具；每台电脑单独部署全局、科研和产品入口。归档技能不自动启用。

仓库：<https://github.com/zhoujuntao611/personal-agent-skills>（Public，所有者于2026-12-09明确授权直接公开并保留历史）。许可按各包记录；未声明许可的目录不作统一开源授权。

## 另一台 Windows：首次使用

准备 Git 和 Python 3.11 或更新版本。公开克隆无需登录；推送修改仍需有仓库写权限的 GitHub 账号，不把凭据写进命令或配置文件。

在 PowerShell 中执行：

```powershell
git clone https://github.com/zhoujuntao611/personal-agent-skills.git "$env:USERPROFILE\personal-agent-skills"
Set-Location "$env:USERPROFILE\personal-agent-skills"
python scripts/manage.py verify
python scripts/manage.py deploy --profile global --mode link --apply
```

这一步只启用全局写作审查技能。已有同名自建技能时拒绝覆盖；已有其他全局根的同名入口时也停止，提示沿用原根。

为某个已存在的科研项目启用六个科研技能，将下面的项目路径换成新电脑上的真实路径：

```powershell
python scripts/manage.py plan --profile research --project 'D:/科研项目' --mode link
python scripts/manage.py deploy --profile research --project 'D:/科研项目' --mode link --apply
```

产品项目使用 `--profile product`。每台电脑独立选择项目，原电脑的 D: 路径、配置和部署收据不会应用到新电脑。

`link` 在 Windows 使用目录 junction，不要求创建管理员符号链接；macOS/Linux 使用目录符号链接。保留克隆目录位置，移动它会让旧入口失效。此前的 `copy` 模式仍保留：复制出的技能不会随 Git 拉取自动更新，也不会被脚本静默覆盖。

## 日常同步

两台电脑开始工作前都先拉取；默认命令仅查看状态：

```powershell
python scripts/sync.py
python scripts/sync.py pull
```

本机已有的全局/产品入口，以及科研项目入口，均链接到本机仓库。新电脑使用 `--mode link` 部署后，拉取会更新这些链接所指的文件，无需重复复制。

修改后检查 diff，按需要更新技能注册哈希并验证。明确提交已审阅的文件，再推送：

```powershell
python scripts/manage.py verify
git diff
git add <已审阅的文件路径>
git commit -m "说明本次修改"
python scripts/sync.py push
```

`<已审阅的文件路径>` 是说明占位符，不能原样执行。同步工具不自动暂存、提交、强推、合并冲突或覆盖未提交工作。两台电脑同时改动产生分叉时停止，先人工核对，不丢弃任一方的提交。`status` 的领先/落后数量依据本地远端引用；`pull` 会先获取最新状态。

同步脚本只操作登记的 `origin/main`，推送前验证全部已注册技能包，并检查意外跟踪的本机配置、备份和常见密钥格式。检查不能替代对 diff 的审阅。GitHub 登录由本机 Git 凭据管理器负责。

## Codex 与 ChatGPT Work

技能采用通用 `SKILL.md` 格式。官方文档说明 ChatGPT 与 Codex 都支持 Skills；独立技能可用于桌面端，打包到插件后的技能还可用于网页和移动端的 Chat / Work。ChatGPT 使用 `@` 选择技能，Codex CLI/IDE 使用 `$` 或 `/skills`。[官方技能文档](https://learn.chatgpt.com/docs/build-skills)

本仓库的 `manage.py` 面向本地 Codex 技能目录。Work 使用单独的插件包 `plugins/uav-gnss-supervisor/`，只包含这一个科研技能、参考资源与来源许可；不包含论文、私人数据、MCP 服务或自动安装器。本次准备安装源，没有在 Work 中安装。

**桌面 Work**：在已安装 Codex CLI 的电脑执行：

```powershell
codex plugin marketplace add zhoujuntao611/personal-agent-skills --ref main
```

重启 ChatGPT 桌面端，在 Plugins 中选择 **Personal Agent Skills** 来源，安装 **UAV/GNSS Paper Supervisor**。新建 Work 聊天，用 `@` 选择插件或其中的技能，提供当前稿件和本次要求。[官方本地市场与安装说明](https://developers.openai.com/plugins/build/plugins#add-a-marketplace-from-the-cli)

**网页/团队 Work**：工作区管理员在 **Admin → Plugins → Add → Import marketplace** 输入本仓库 URL，Path 留空，分支选 `main`；导入后安装该插件，再用 `@` 选择。没有管理员入口时使用桌面方案，或由管理员导入。[官方 GitHub 导入步骤](https://learn.chatgpt.com/docs/enterprise/plugin-management)

Codex 已有项目技能时，无需再为 Codex 安装此插件。插件副本额外设置 Codex 显式调用策略，避免与项目技能重复自动匹配；科研主版本仍在 `skills/research/`，原八个文件保持一致。维护时运行 `python scripts/verify_work_plugin.py` 检查副本，更新后增加插件版本并刷新市场；插件缓存不会仅因普通 `git pull` 自动更新。

## 备份、恢复与已知边界

`backups/`、`evidence/`、`state/`、凭据和完整用户配置不进入 Git。仓库保留历史审计文档、来源记录及其中的本机路径，它们用于追溯，不是新电脑的部署目标。GitHub 不是原电脑完整备份的替代品。

原有18个技能正文保持不变。特别是 Jupyter 入口仍假设旧全局 helper 路径：原电脑已有无 `SKILL.md` 的 helper 兼容目录；新电脑需要使用本仓库内 `skills/research/jupyter-notebook/scripts/new_notebook.py` 的真实路径。部署不会自行安装 Python/npm 依赖或连接外部服务。

初次部署后，按 `state/` 的本机收据恢复；Git 更新后内容版本变化，旧收据可能拒绝恢复，应先核对对应版本。恢复会保留内容，不永久删除。原电脑初始迁移的恢复必须使用原电脑的本地备份，不能在另一台电脑运行硬编码的 `bootstrap_local.py`、`finalize_research_scope.py` 或 `restore_bootstrap.py`。

详细历史与规则：[SKILL_INVENTORY.md](SKILL_INVENTORY.md)、[SKILL_MANAGEMENT.md](SKILL_MANAGEMENT.md)、[CHANGELOG.md](CHANGELOG.md)。

## 科研 Supervisor 定制版

当前登记19个完整技能：全局1、科研6、产品2、归档10，另保留2个不完整归档目录。初次全机审计的18个包属于历史快照，原内容未改。

新增 [uav-gnss-paper-supervisor](skills/research/uav-gnss-paper-supervisor/SKILL.md)，参考固定版本的 Supervisor-Skills 作领域改编。默认主要学习 Gallon、Taylor–Gross、Kozhaya 三篇获奖论文，以及已核读相关章节的 Hu–Leus（IEEE TSP 2017）；其余三篇保留作理论或同题技术补充。它负责研究贡献、论文结构和证据对齐，保留现有文献顾问和全局冗余审查的职责。

本机只在当前 ION 科研项目启用；普通目录与其他已部署项目保持现有组合。新电脑选择 research 配置时会部署当前6个科研技能。原包没有整包安装，原有18个技能正文和当前论文均未修改。

[上游评价与改编说明](SUPERVISOR_REVIEW.md) · [公开决定与历史复核](PUBLICATION_REVIEW.md)。定制技能保留 CC BY-NC-SA 4.0 署名、非商业和相同方式共享条件。

流程：确定本次范围 → 核对研究问题、贡献和证据 → 按需学习范文 → 起草或修改 → 检查科学边界 → 做一次必要精简。可只做引言、某一段或仅评审。
