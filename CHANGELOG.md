# CHANGELOG

## 2026-12-09 · 主范文优先级收紧

- 按用户“主要用获奖论文/确认优质论文”的要求，将 Gallon（2022）、Taylor–Gross（2024）、Kozhaya（2025）三篇已核实获奖论文与已核读相关章节的 Hu–Leus（IEEE TSP 2017）设为默认写作主范文。
- Bishop（Automatica 2010）暂作理论补充；Smith（ITM 2024）与 Lee–Seo（ITM 2023）暂作同题技术/实验对照。七篇资料、出处、阅读范围和限制均保留，不强制凑齐七篇或套用全部结构。
- 同步更新科研主版本、书目角色和 Work 发布副本，插件版本1.0.0 → 1.0.1；保留既有调用策略和许可证，未安装其他技能或修改当前稿件。
- 调整前备份位于本机 backups/reference-priority-20261209/；更新注册哈希和当前科研项目收据，并保留旧哈希与副本。验证包括结构、19包完整性、主范文角色、Work副本一致性、发现范围和恢复计划预检。

## 2026-12-09 · 按所有者要求公开与准备 Work 安装源

- 用户明确要求现有仓库直接公开；GitHub 可见性已改为 Public，仓库及历史保留，没有创建替代仓库或重写历史。调整前7个文档/配置/脚本已备份到本机 backups/publication-20261209/。
- 公开前检查3个历史提交的383个不同文件对象，未命中所检查的常见密钥格式；本机证据、备份、完整用户配置和 state 继续忽略。历史路径与未明许可证记录保留，不为全仓库赋予统一开源许可。
- sync-policy.json 改记 public；同步器允许登记的 public/private，可见性变化不放宽固定仓库、origin/main、干净工作区、快进和出站检查。12项本地 Git 同步测试通过。
- 新增 .agents/plugins/marketplace.json 与 plugins/uav-gnss-supervisor/ 安装源：只打包现有科研 Supervisor，八个源文件与主版本逐字节相同，另加 Codex 显式调用策略。保留 CC BY-NC-SA 4.0；不带 MCP、hook、自动安装器或论文。
- 新增 scripts/verify_work_plugin.py 校验发布副本、清单、版本和许可；19个注册技能保持原样并通过完整性检查。没有修改系统或已安装插件，也未实际安装到另一台电脑或 Work。
- README 补充另一台 Windows 的克隆、按项目部署、桌面 Work 市场命令、网页管理员导入步骤及精简流程说明；PUBLICATION_REVIEW.md 保留旧建议并明确记录新的用户决定。

## 2026-12-08 · 科研 Supervisor 定制与公开复核

- 用户确认评估 HKUSTDial/Supervisor-Skills 并由代理选择范文。固定上游 revision 364d96236dab51eacbeb45bcfb56ebd7e3938d5c，只在忽略的证据目录读取，不安装原包或运行其脚本。
- 新增 skills/research/uav-gnss-paper-supervisor/：66行入口、领域/证据/七篇写法案例/书目资源及署名许可，共8个文件。以 CC BY-NC-SA 4.0 保留原作者、版本和修改说明。原路径为无（本次新建），当前项目入口为 ion投稿/.agents/skills/uav-gnss-paper-supervisor，链接到统一目录。
- 按用户要求不限于 ION，补入 IEEE TSP 2017 的未知传播参数论文和 Automatica 2010 的定位几何论文。重核7个 DOI 与正式/机构记录；六篇本地全文共108页，只精读相关章节和页面。Automatica 作者稿只核读缓存章节，直接下载404，未验证其正式版版式；论文 PDF、图像和原段落不进入技能包。
- 新增 SUPERVISOR_REVIEW.md 与 PUBLICATION_REVIEW.md：记录固定模板、机械词表、无证据优越性措辞等适配点，及原私有仓库的路径/许可/历史公开风险。没有更改 GitHub 可见性或创建公开仓库。
- managed-skills.json 增加1项，现为19项；原有18个技能完整树哈希保持一致。变更前完整备份位于 backups/supervisor-customization-20261208-133809/，本机证据不进入 Git。
- 当前 ION 科研项目只新增1个链接，其余5个入口跳过同内容；未全局部署，也未改变其他科研项目配置或当前论文。
- 最终运行时复测：普通目录15、ION项目21、报告项目20，均0解析错误；新技能只在ION项目出现且 scope=repo。结构校验、19包完整性与恢复计划预检通过。独立行为试用完成5项，未发现实质问题；范围与局限见 registry/customizations.json。
- 补充期刊案例后更新初次部署收据的预期树哈希，旧收据另行备份并保留修订记录；未实际撤销部署。报告生成器保留后续 CHANGELOG，初始盘点继续使用18包迁移快照，当前注记读取19包注册清单；针对性检查通过。
- 原有私有 GitHub 同步与 Windows 链接部署继续沿用；本次新增内容提交到同一私有版本库，不向公开来源或 Work 上传论文。

## 2026-12-08 · GitHub 与 Windows 跨设备同步

- 按用户明确要求，将仓库同步到本人私有 GitHub： https://github.com/zhoujuntao611/personal-agent-skills 。原审计提交和版本标签保留。
- 增加 `registry/sync-policy.json`，固定个人私有仓库、origin 和 main；完整配置、凭据、备份、证据及 state 不提交。私有仓库保留历史审计元数据，不向新设备应用旧绝对路径。
- `manage.py` 和 PowerShell 包装新增 `--mode link`：Windows 使用 junction，macOS/Linux 使用目录符号链接。现有技能正文、源内容哈希与当前部署入口不变。
- 新增 `scripts/sync.py`：默认只看状态；拉取只允许工作区干净且可快进；推送前校验技能与出站文件，不自动提交、强推或覆盖本地修改。
- 新增 Windows 首次克隆、按项目启用与日常同步步骤；说明 copy 部署不会随 Git 更新，持续同步使用 link 部署。
- 官方文档确认 ChatGPT Work 也支持 Skills；本次仅提供兼容性说明，没有向 Work 安装新插件或修改其设置。
- 管理器 19 项测试与 Git 同步 10 项真实本地仓库测试通过；GitHub 回读与克隆校验结果保存在本机 evidence/。
- 本次只操作当前可访问电脑；另一台 Windows 尚未连接，本机的独立克隆部署验证不代表已经在另一台电脑安装。

## 2026-12-08 · 初次全机审计与可恢复整理

### 已实际完成

- 全盘读取 2,462 个 SKILL.md、2,109 种正文，静态读取 2,791 个代码文件；登记完整元数据、触发语句、来源、依赖、许可及哈希。
- 建立 D:/Codex/personal-agent-skills 本地版本管理目录与跨设备管理脚本。未下载或安装新技能，未修改技能正文、系统插件或其他应用配置。
- 调整前备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059`。原件以完整目录保留；用户配置完整备份未进入 Git。
- 18 个个人技能迁入四类目录：1 全局、5 科研、2 产品、10 实验归档。另归档 2 个无 SKILL.md 的 hatch-pet 遗留目录。
- write-without-padding 原文与完整目录哈希保持一致，全局可用。Supervisor-Skills 经用户确认尚未下载，本次跳过。

### 原路径 → 新路径

- **update-cursor-settings**（实验及归档）：`C:\Users\FGFGFH\.agents\skills\update-cursor-settings` → `D:\Codex\personal-agent-skills\skills\archive\update-cursor-settings`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\archive\update-cursor-settings`；移出发现目录，可恢复归档。
- **update-cli-config**（实验及归档）：`C:\Users\FGFGFH\.agents\skills\update-cli-config` → `D:\Codex\personal-agent-skills\skills\archive\update-cli-config`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\archive\update-cli-config`；移出发现目录，可恢复归档。
- **statusline**（实验及归档）：`C:\Users\FGFGFH\.agents\skills\statusline` → `D:\Codex\personal-agent-skills\skills\archive\statusline`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\archive\statusline`；移出发现目录，可恢复归档。
- **shell**（实验及归档）：`C:\Users\FGFGFH\.agents\skills\shell` → `D:\Codex\personal-agent-skills\skills\archive\shell`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\archive\shell`；移出发现目录，可恢复归档。
- **migrate-to-skills**（实验及归档）：`C:\Users\FGFGFH\.agents\skills\migrate-to-skills` → `D:\Codex\personal-agent-skills\skills\archive\migrate-to-skills`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\archive\migrate-to-skills`；移出发现目录，可恢复归档。
- **create-subagent**（实验及归档）：`C:\Users\FGFGFH\.agents\skills\create-subagent` → `D:\Codex\personal-agent-skills\skills\archive\create-subagent`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\archive\create-subagent`；移出发现目录，可恢复归档。
- **create-skill**（实验及归档）：`C:\Users\FGFGFH\.agents\skills\create-skill` → `D:\Codex\personal-agent-skills\skills\archive\create-skill`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\archive\create-skill`；移出发现目录，可恢复归档。
- **create-rule**（实验及归档）：`C:\Users\FGFGFH\.agents\skills\create-rule` → `D:\Codex\personal-agent-skills\skills\archive\create-rule`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\archive\create-rule`；移出发现目录，可恢复归档。
- **create-hook**（实验及归档）：`C:\Users\FGFGFH\.agents\skills\create-hook` → `D:\Codex\personal-agent-skills\skills\archive\create-hook`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\archive\create-hook`；移出发现目录，可恢复归档。
- **canvas**（实验及归档）：`C:\Users\FGFGFH\.agents\skills\canvas` → `D:\Codex\personal-agent-skills\skills\archive\canvas`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\archive\canvas`；移出发现目录，可恢复归档。
- **babysit**（产品开发专用）：`C:\Users\FGFGFH\.agents\skills\babysit` → `D:\Codex\personal-agent-skills\skills\product\babysit`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\product\babysit`；保留原路径 junction。
- **write-without-padding**（全局通用）：`D:\Codex\.codex\skills\write-without-padding` → `D:\Codex\personal-agent-skills\skills\global\write-without-padding`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\global\write-without-padding`；保留原路径 junction。
- **write-prd**（产品开发专用）：`D:\Codex\.codex\skills\write-prd` → `D:\Codex\personal-agent-skills\skills\product\write-prd`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\product\write-prd`；保留原路径 junction。
- **uav-gnss-research-advisor**（科研专用）：`D:\Codex\.codex\skills\uav-gnss-research-advisor` → `D:\Codex\personal-agent-skills\skills\research\uav-gnss-research-advisor`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\research\uav-gnss-research-advisor`；移出全局发现；科研项目提供入口。
- **scientific-visualization**（科研专用）：`D:\Codex\.codex\skills\scientific-visualization` → `D:\Codex\personal-agent-skills\skills\research\scientific-visualization`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\research\scientific-visualization`；移出全局发现；科研项目提供入口。
- **patent-disclosure-skill**（科研专用）：`D:\Codex\.codex\skills\patent-disclosure-skill` → `D:\Codex\personal-agent-skills\skills\research\patent-disclosure-skill`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\research\patent-disclosure-skill`；移出全局发现；科研项目提供入口。
- **matplotlib**（科研专用）：`D:\Codex\.codex\skills\matplotlib` → `D:\Codex\personal-agent-skills\skills\research\matplotlib`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\research\matplotlib`；移出全局发现；科研项目提供入口。
- **jupyter-notebook**（科研专用）：`D:\Codex\.codex\skills\jupyter-notebook` → `D:\Codex\personal-agent-skills\skills\research\jupyter-notebook`。
  备份：`D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\originals\research\jupyter-notebook`；移出全局发现；科研项目提供入口。
- 无有效技能入口：`D:\Codex\.codex\skills\hatch-pet` → `D:\Codex\personal-agent-skills\skills\archive\hatch-pet`；原件备份 `D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\incomplete-originals\hatch-pet`。
- 无有效技能入口：`D:\Codex\.codex\skills\hatch-pet.broken-20260914-122738` → `D:\Codex\personal-agent-skills\skills\archive\hatch-pet.broken-20260914-122738`；原件备份 `D:\Codex\personal-agent-skills\backups\bootstrap-20261208-124059\incomplete-originals\hatch-pet.broken-20260914-122738`。

### 配置及项目改动

- 用户配置 `D:/Codex/.codex/config.toml`：追加带边界注释的 [[skills.config]]，按 C: 别名和 D: 实路径共 10 个旧绝对路径选择器禁用 5 个科研全局入口；原配置项原样保留。
- 3 个全局/产品旧入口保留 junction；5 个初版科研兼容 junction 经运行时排查后移至 state/retired-compat-*/，未删除其目标。
- Jupyter 旧目录只含 scripts 子junction，无 SKILL.md，用于保留旧 helper 命令。
- 9 个既有科研项目新增 45 个 .agents/skills/<name> junction；未新增或修改项目配置及 AGENTS.md。

- `d:\专利2/.agents/skills/`：5 个科研技能入口。
- `d:\课题3/.agents/skills/`：5 个科研技能入口。
- `D:\01_学习科研\科研项目\专利/.agents/skills/`：5 个科研技能入口。
- `D:\01_学习科研\科研项目\GNSS实验与论文\ion投稿/.agents/skills/`：5 个科研技能入口。
- `D:\01_学习科研\科研项目\工程课题\干扰实验/.agents/skills/`：5 个科研技能入口。
- `D:\01_学习科研\科研项目\工程课题\SDR/.agents/skills/`：5 个科研技能入口。
- `D:\01_学习科研\科研项目\报告/.agents/skills/`：5 个科研技能入口。
- `D:\01_学习科研\科研项目\杂活\文献综述/.agents/skills/`：5 个科研技能入口。
- `D:\01_学习科研\学习教学\研究生课程\大规模 作业/.agents/skills/`：5 个科研技能入口。

### 冲突处置及遗留

- Cursor/Codex 路径混用、canvas 过宽和 create-skill 重复：归档 10 项，保留原件。
- 写作审查与领域写作保留必要事实/限定；专利固定摘要/引导冗余和自动安装覆盖脚本仍保留，详见盘点。
- 13 个缓存/源码/样例的格式问题未改；来源、许可及外部业务调用的未验证范围见 SKILL_INVENTORY.md。
- 发现并修正当前版本的实际路径去重问题：全局 disabled 与项目 junction 同目标时项目也 disabled；移出全局科研入口后，科研项目均 scope=repo / enabled=true。

### 验证

- 18/18 个人包正文与完整文件树哈希通过。
- 17/17 部署管理器隔离行为测试通过；专用恢复脚本另有 11/11 中断续跑及拒绝覆盖测试通过。
- Git 索引导出副本 18/18 完整树校验通过；.gitattributes 保留原字节和换行，避免跨设备校验漂移。
- 9 个科研项目各 20/20 启用，普通目录 15/15 启用，全部 0 解析错误。
- 写作技能实际调用：3 个案例、15 项核对通过。
- 499 个内置入口及已扫描 Codex 内置脚本哈希无变化。
- 恢复预演通过：20 原目录、48 junction、1 helper shim、原用户配置；未回滚已完成整理。

### 恢复命令

先预演：

```powershell
python scripts/restore_bootstrap.py --manifest 'D:/Codex/personal-agent-skills/state/bootstrap-20261208-124059.json'
```

确认当前目录与配置未发生后来修改后，加 `--apply` 执行。恢复脚本先校验完整树、配置哈希和链接目标，拒绝覆盖新内容；state/restored-*/restore-journal.json 逐步记录动作，重跑时复核已完成项，跨盘复制若不完整则停止并保留双方；保留统一目录副本及迁移后的 helper shim。跨设备新增部署使用 manage.py restore 和各自收据恢复。

### 版本与证据

本目录使用本地 Git；备份、运行收据、审计正文和敏感配置被 .gitignore 排除。注册清单、三份文档、现有个人技能及新写管理脚本纳入版本管理。无远端、无发布。
