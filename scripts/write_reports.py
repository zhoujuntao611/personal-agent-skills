"""Render the requested Markdown reports from observed audit and migration data."""
from __future__ import annotations
import collections, datetime, hashlib, json, pathlib, re, sys
ROOT=pathlib.Path(__file__).resolve().parents[1]
ZH={'global':'全局通用','research':'科研专用','product':'产品开发专用','archive':'实验及归档'}
def read(p):return json.loads((ROOT/p).read_text('utf8'))
def save(p,lines):
 text='\n'.join(lines).rstrip()+'\n'
 target=ROOT/p
 if p=='SKILL_INVENTORY.md' and (ROOT/'registry/customizations.json').exists():
  count=len(read('registry/managed-skills.json')['skills'])
  note=f'> 本文保留初次全机盘点快照；当前注册清单为 {count} 个技能。后续 Supervisor 定制与验证见 SUPERVISOR_REVIEW.md、registry/customizations.json 和 CHANGELOG.md。\n'
  text=text.replace('# Agent Skills 全机盘点与整理结果\n','# Agent Skills 全机盘点与整理结果\n\n'+note,1)
 marker='## 2026-12-08 · 初次全机审计与可恢复整理'
 if p=='CHANGELOG.md' and target.exists():
  old=target.read_text('utf8')
  if marker in old and marker in text:text=old.split(marker,1)[0]+marker+text.split(marker,1)[1]
 target.write_text(text,encoding='utf8')
def link(path,label=None):
 p=pathlib.Path(path);return f'[{label or p.name}](<{p.as_posix()}>)'
def compact(s):return re.sub(r'\s+',' ',str(s)).strip()

def main():
 inv=read('registry/inventory.json');migration=read('registry/migration.json');managed=migration['skills'];runtime=read('registry/runtime-verification.json')['projects'];env=read('registry/environment-verification.json')
 before=read('evidence/runtime-before.json')['skills_response']['result']['data'];after=read('evidence/runtime-all-projects.json')['skills_response']['result']['data']
 def tokens(s):
  from build_inventory import context_tokens
  return sum(context_tokens(x['name']+' '+x['description']) for x in s['skills'] if x['enabled'])
 budget={'before_enabled':sum(s['enabled'] for s in before[0]['skills']),'after_global_enabled':runtime[0]['enabled'],'after_research_enabled':runtime[1]['enabled'],'catalog_before_tokens_estimate':tokens(before[0]),'catalog_after_global_tokens_estimate':tokens(after[0]),'catalog_after_research_tokens_estimate':tokens(after[1]),'all_skill_md_bytes':sum(r['bytes'] for r in inv['skills']),'body_load_note':'All bodies are on-demand, not simultaneously resident. Token values are transparent CJK+chars/4 estimates, not tokenizer counts.'}
 (ROOT/'registry/context-summary.json').write_text(json.dumps(budget,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 origins={}
 for r in inv['skills']:
  p=r['provenance'];key=json.dumps(p,sort_keys=True,ensure_ascii=False);origins.setdefault(key,{'provenance':p,'skill_ids':[]})['skill_ids'].append(r['id'])
 (ROOT/'registry/third-party-sources.json').write_text(json.dumps({'note':'Observed local evidence. not-declared is unresolved, not a license grant. Local author/repository links do not prove installed revision.','sources':list(origins.values())},ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 lines=['# Agent Skills 全机盘点与整理结果','','检查日期：2026-12-08（Asia/Shanghai）。审计读取技能及脚本源码，不执行被审计安装器。三份交付文档及注册清单位于本版本目录。','','## 范围与计数','','- 扫描 C:、D: 的可访问文件，包含隐藏目录和忽略文件，排除 Git 对象目录；保留拒绝访问记录。共读取 **2,462 个 SKILL.md、2,109 种不同正文**，读取失败 0。','- 不能访问的系统保护目录等产生 122 条扫描诊断；这些路径的内容不在覆盖保证内。压缩包、未挂载磁盘和远程云技能不作为已安装文件推断。','- 2,462 是文件数：包含缓存、版本副本、软件内置资源、源码与测试样例，并非安装数。当前独立 Codex 运行时整理前发现 30 个启用技能；整理后普通目录 15 个、9 个科研目录各 20 个。','- 57 个 Codex 插件缓存技能、6 个系统技能及其他应用内置资源保留原样。当前聊天由宿主注入的远端插件目录与独立 CLI 的插件配置不同，不能用 CLI 数量代表所有聊天可用工具。','- 18 个现有个人技能纳入可部署版本管理，另归档 2 个没有 SKILL.md 的 hatch-pet 遗留目录；C:/Users/FGFGFH/.dsh/skills 中 5 项科研技能仅登记，不改变其他 Agent 的加载配置。',f'- `C:/Users/FGFGFH/.codex` 是指向 `D:/Codex/.codex` 的 junction，按同一安装处理。Supervisor-Skills 经用户确认尚未下载，本次不处理。','','## 分类与实际修改','']
 for cat in ZH:
  group=[s for s in managed if s['category']==cat];lines += [f'### {ZH[cat]}（个人技能 {len(group)} 项）','']
  for s in sorted(group,key=lambda s:s['name']):
   status='原路径保留兼容 junction，全局可发现' if cat in ('global','product') else '全局入口移出，仅从科研项目发现' if cat=='research' else '原路径移出，完整归档，不自动部署'
   if s['name']=='jupyter-notebook':status+='；旧路径保留无 SKILL.md 的 helper 兼容目录'
   lines += [f'- **{s["name"]}**：{status}。',f'  原路径：`{s["original_path"]}`；新路径：{link(ROOT/s["relative_path"],s["relative_path"])}。']
  lines.append('')
 lines += ['','全机各文件的管理分类（含缓存与源码）：'+ '；'.join(f'{ZH[c]} {n}' for c,n in inv['summary']['categories'].items())+'。个人 18 项经人工复核；其他资源按宿主及用途登记，archive 表示本管理仓库不部署，并不表示已停用其所属软件。','','## 重复功能检查','','353 个超出首份的文件属于正文完全相同的副本。`registry/inventory.json` 的 duplicate_bodies 按 SHA-256 列出全部分组，same_names 列出同名组；同名不代表正文相同，也不代表同时启用。','','- `create-skill` 与系统 `skill-creator` 重叠，且前者使用 Cursor 路径：前者归档，系统技能保持原样。','- `matplotlib` 与 `scientific-visualization` 均涉及绘图；后者负责科研图形设计、误差与导出，前者按 API 定制需要加载，不应为每幅图同时加载两份入口。','- `.dsh/skills` 的 patent-drafting、patent-prior-art-search、patent-topic-selection 与专利交底技能功能重叠，但属另一 Agent 运行时；本次不把它们再装入 Codex。','- Jupyter 及内置文档/PDF/演示/表格技能在软件运行时目录和缓存中存在副本，保留宿主管理，不移动缓存以“去重”。','','## 指令冲突检查','','- 旧 `update-cli-config`、`statusline` 把 Codex CLI 指向 `~/.cursor/cli-config.json`；`create-rule`、`create-subagent` 等也沿用 Cursor 配置模型。10 个旧技能全部从全局发现目录移出，可恢复，避免修改错软件。','- `canvas` 的描述强制接管大量分析、图表和审计，而正文又豁免用户指定的文件交付，并依赖 macOS/Cursor 路径与 SDK。本次归档，不再作为全局通用规则。','- 专利技能的固定摘要、重复交互引导与简洁写作可能冲突：`prompts/disclosure/correction_handler.md:25`、`prompts/disclosure/invention/disclosure_builder.md:174`。原文未修改；这是保留的源级问题，不虚构已修复。','- 优先顺序：用户指定范围/模板→领域事实、证据和必要格式→末次冗余审查。不得靠删去科学条件、因果否定或阴性结果来“润色”。','','## 触发范围检查','','- `write-without-padding` 保持全局可用，适用写作任务而非无关动作；明确保留事实、证据强度及必要限定。','- `matplotlib/SKILL.md:21` 的任何图表触发比描述宽；通过科研范围限制减轻全局影响，原正文保持不变。','- Figma 的 Swift/iOS、3D、Mermaid 等词触发较宽，可能吸引非 Figma 请求。插件未修改；只记录该边界。','- 5 个科研技能在 9 个已存在科研项目中启用，45 个项目入口；普通求职目录不再发现它们。科研目录清单及 scope 证据见下一节。','','## 写作冗余与过度润色检查','','`write-without-padding` 不采用禁词表或固定删减比例，保留数字、单位、事实状态、否定关系、引文和用户模板。现有领域写作技能与它可以协作；未新增另一套通用润色技能，也未重写自建技能。实际调用测试完成三条请求、15 项核对，覆盖横断面/因果限制/120名成年人、指定标题、仅评审不改稿。证据在 `evidence/writing-invocation.json`。','','## 上下文消耗检查','',f'独立 CLI 可用目录由 30 项降至普通目录 15 项、科研项目 20 项。描述目录粗估由 {budget["catalog_before_tokens_estimate"]} tokens 降为普通目录 {budget["catalog_after_global_tokens_estimate"]}、科研项目 {budget["catalog_after_research_tokens_estimate"]}。这是按 CJK 字符 + 其他字符/4 的估算，不是 tokenizer 实测。',f'全盘正文共 {budget["all_skill_md_bytes"]:,} bytes；正文按需加载，这个总量不等于每轮常驻上下文。缓存技能没有运行时发现证据，不能计入本轮上下文。', '']
 for s in sorted((r for r in inv['skills'] if r['scope'] in ('codex-user','agent-user','system','codex-plugin-cache')),key=lambda r:r['bytes'],reverse=True)[:5]:lines.append(f'- {s["name"]}：入口 {s["bytes"]:,} bytes，{s["lines"]} 行（正文并非常驻）。')
 lines += ['','## 第三方脚本风险检查','','已静态读取 2,791 个代码文件，记录 1,039 条启发式线索。扫描匹配需结合调用链复核，不等于 1,039 个漏洞。未执行审计对象安装器，也未安装包。','','- **高优先级，未改源**：专利 `tools/oa/book_to_skill_setup.py:63` 从远程 README 提取安装参数，`:106` 使用未固定版本的 npx 自动安装，`:139` 的 clone 回退会 `shutil.rmtree(dest)` 后重建同名目录。`ensure-skill --no-install` 仍可能联网，不适合作为离线验证。','- 该脚本存在通用 `shell=True` 分支，但检查到的 npx 路径传 argv；本次没有证据证明该路径发生 shell 注入。','- 专利 CadQuery/bootstrap 等脚本也会安装依赖或重建环境；未执行。范围限制不构成沙盒，源脚本风险仍存在，未来使用前应先检查具体动作和目标。','- XML/DOM 的 remove 与文件系统删除不同；网络字符串、示例命令、测试代码中的风险函数不能自动判为恶意。原始线索保存在 `registry/script-audit.json`，人工复核证据在 `evidence/skills-plugin-audit.json`。','','## 来源与许可证检查','','57 个 Codex 插件缓存技能按其本地 manifest：MIT 5、Proprietary 34、未声明 18（Figma）。未声明不代表没有许可，也不授予再分发权。插件仅登记元数据、路径和哈希，没有纳入个人技能部署包。','','个人技能中，专利保留 MIT 许可证，Jupyter 保留 Apache-2.0；其余缺少可验证的包级许可/来源记录，标记 `not-declared` / `license-required`，没有根据 Matplotlib 等依赖库的许可证推断技能许可。专利 README 有作者链接，但未恢复出安装时的准确仓库 revision。原路径与许可证文件证据均保留。','','版本目录已按用户要求接入本人私有 GitHub 仓库，未公开发布。跨设备部署现有私用副本，公开分享前仍须核对授权和第三方 notices。完整 provenance 与 manifest/license 文件哈希见 `registry/third-party-sources.json`。','','## 发现、选择与调用验证','','- `manage.py verify`：18/18 必需 frontmatter、正文及完整文件树哈希通过；未覆盖自建内容。','- 部署管理器：17 项隔离行为测试通过，包括同名不覆盖、双全局根防重复、科研项目范围、路径/junction 逃逸、重复部署及可恢复操作。','- 内置完整性：499 个系统/插件/其他宿主入口哈希无变化；本次纳入扫描的 Codex 系统及插件脚本哈希无变化。','- 初始迁移恢复预演：可恢复 20 个原目录及原用户配置，处理 48 个已核验 junction 和 1 个 helper shim；未实际回滚当前整理结果。恢复脚本新增逐步原子 journal，11 项隔离测试验证中断续跑、未知改动拒绝及不完整复制保留双方。','- 文本技能：实际加载并完成 3 个写作请求，15 项核对通过。其他技能的选择元数据与依赖做静态验证；没有向第三方应用发送内容，也没有执行所有技能的业务流程。','','### 实际 Codex 运行时发现','']
 for r in runtime:lines.append(f'- `{r["cwd"]}`：{r["enabled"]}/{r["skills"]} 启用，解析错误 {len(r["errors"])}；科研技能 '+('5 项、均 scope=repo。' if r['research'] else '0 项。'))
 lines += ['','### 运行时兼容性修正','','当前版本把指向同一实际目录的全局/项目 junction 合并，导致项目科研技能也被全局 disabled 状态覆盖。已将 5 个全局科研 junction 移出发现目录，项目入口恢复为 scope=repo。Jupyter 原路径仅保留 scripts 子链接，不含 SKILL.md，因此既保留 helper 路径，又不重新进入全局技能目录。全局配置的按旧路径禁用规则继续保留，防止旧入口再次被导入。没有新增项目配置或 AGENTS.md。','','### 依赖检查边界','','检测到命令：'+ '、'.join(k for k,v in env['command_paths'].items() if v)+'；当前 PATH 未检测到：'+ '、'.join(k for k,v in env['command_paths'].items() if not v)+'。仅证明命令路径存在/未发现，不证明环境和服务可用，也不据此安装软件。`python3` 可能是 Windows 启动别名。插件内置运行时可能另供工具，不应将 PATH 未发现直接判为插件不可用。当前 Anaconda Python 的包元数据中未检测到 python-pptx、pypdf、pdfplumber、cadquery、pyzotero；科研常用 numpy/scipy/matplotlib/Jupyter 等已记录版本。此检查不导入包，也不代表其他虚拟环境缺少它们，详见 registry/environment-verification.json。','','## 尚未解决的问题','','1. 保留的专利自动安装/覆盖风险及固定冗余输出规则，未修改第三方/自建技能正文。','2. 13 个 frontmatter 格式问题位于缓存、源码或测试样例，其中 deer-flow 项目 smoke-test 也有无效 YAML；未改他人的源文件或系统插件。当前已启用 Codex 技能解析错误为 0。','3. 多个个人及第三方来源/revision/许可证缺少可验证记录；未补造来源。','4. 跨设备项目部署 Jupyter 时，原正文仍假设旧全局 helper 路径；本机兼容 shim 已验证可达，新设备应按实际部署路径调用 helper，脚本不会静默改写正文。','5. 本次证明实际发现状态、目录完整性、管理器安全行为与写作调用；连接服务的完整业务调用仍未逐项执行。','6. 全机扫描不覆盖拒绝访问区域、压缩包、未挂载盘和未落地云技能；本聊天旧技能目录需重启客户端刷新。','','## Frontmatter 异常明细','']
 for r in inv['skills']:
  if r['frontmatter_error']:lines.append(f'- `{r["path"]}`：{r["frontmatter_error"]}。')
 lines += ['','## 全量技能注册附录','','下面每条保留名称、完整描述（作为选择条件）、发现路径/迁移路径、分类、来源/许可和依赖摘要。精确触发语句及行号、全部脚本路径、imports、工具元数据、许可证文件哈希和重复组位于 `registry/inventory.json`；完整读取证据在本机忽略的 `evidence/skill-bodies.json`。非 Codex 运行时的启用状态未经验证，目录存在不代表启用。','']
 for r in sorted(inv['skills'],key=lambda x:(x['category'],x['scope'],x['name'],x['path'])):
  p=r['provenance'];dep=r['dependencies'];sources=', '.join(p['source_urls']) or (', '.join(p['git']['urls']) if p.get('git') else '准确上游未恢复；本地路径为实证')
  deps=', '.join(dep['commands']+dep['tools']+dep['linked_skills']) or '未声明命令/工具（仍见脚本 imports 与元数据）'
  lines += [f'### {r["name"]} · {r["id"]}', '',f'- 分类：{ZH[r["category"]]}；发现类型：`{r["scope"]}`；状态：`{r.get("current_status","unverified")}`。',f'- 名称/描述与触发：{compact(r["description"]) or "缺失，见格式异常"}',f'- 原发现路径：`{r["path"]}`。']
  if r.get('current_canonical_path'):lines.append(f'- 迁移后入口：{link(r["current_canonical_path"],"SKILL.md")}。')
  lines += [f'- 来源：{sources}；许可证：`{p["license"]}`。',f'- 依赖线索：{deps}；脚本 {len(r["script_paths"])} 个；触发语句 {len(r["triggers"])} 条。',f'- 入口：{r["bytes"]} bytes / {r["lines"]} 行；SHA-256 `{r["sha256"]}`。','']
 save('SKILL_INVENTORY.md',lines)
 c=['# CHANGELOG','','## 2026-12-08 · 初次全机审计与可恢复整理','','### 已实际完成','','- 全盘读取 2,462 个 SKILL.md、2,109 种正文，静态读取 2,791 个代码文件；登记完整元数据、触发语句、来源、依赖、许可及哈希。','- 建立 D:/Codex/personal-agent-skills 本地版本管理目录与跨设备管理脚本。未下载或安装新技能，未修改技能正文、系统插件或其他应用配置。',f'- 调整前备份：`{migration["backup_root"]}`。原件以完整目录保留；用户配置完整备份未进入 Git。','- 18 个个人技能迁入四类目录：1 全局、5 科研、2 产品、10 实验归档。另归档 2 个无 SKILL.md 的 hatch-pet 遗留目录。','- write-without-padding 原文与完整目录哈希保持一致，全局可用。Supervisor-Skills 经用户确认尚未下载，本次跳过。','','### 原路径 → 新路径','']
 for r in migration['skills']:
  c += [f'- **{r["name"]}**（{ZH[r["category"]]}）：`{r["original_path"]}` → `{r["canonical_path"]}`。',f'  备份：`{r["backup_path"]}`；'+ ('保留原路径 junction。' if r['compatibility_link'] else '移出全局发现；科研项目提供入口。' if r['category']=='research' else '移出发现目录，可恢复归档。')]
 for r in migration['incomplete_archives']:c.append(f'- 无有效技能入口：`{r["original_path"]}` → `{r["canonical_path"]}`；原件备份 `{r["backup_path"]}`。')
 c += ['','### 配置及项目改动','','- 用户配置 `D:/Codex/.codex/config.toml`：追加带边界注释的 [[skills.config]]，按 C: 别名和 D: 实路径共 10 个旧绝对路径选择器禁用 5 个科研全局入口；原配置项原样保留。','- 3 个全局/产品旧入口保留 junction；5 个初版科研兼容 junction 经运行时排查后移至 state/retired-compat-*/，未删除其目标。','- Jupyter 旧目录只含 scripts 子junction，无 SKILL.md，用于保留旧 helper 命令。','- 9 个既有科研项目新增 45 个 .agents/skills/<name> junction；未新增或修改项目配置及 AGENTS.md。','']
 for r in runtime[1:]:c.append(f'- `{r["cwd"]}/.agents/skills/`：5 个科研技能入口。')
 c += ['','### 冲突处置及遗留','','- Cursor/Codex 路径混用、canvas 过宽和 create-skill 重复：归档 10 项，保留原件。','- 写作审查与领域写作保留必要事实/限定；专利固定摘要/引导冗余和自动安装覆盖脚本仍保留，详见盘点。','- 13 个缓存/源码/样例的格式问题未改；来源、许可及外部业务调用的未验证范围见 SKILL_INVENTORY.md。','- 发现并修正当前版本的实际路径去重问题：全局 disabled 与项目 junction 同目标时项目也 disabled；移出全局科研入口后，科研项目均 scope=repo / enabled=true。','','### 验证','','- 18/18 个人包正文与完整文件树哈希通过。','- 17/17 部署管理器隔离行为测试通过；专用恢复脚本另有 11/11 中断续跑及拒绝覆盖测试通过。','- Git 索引导出副本 18/18 完整树校验通过；.gitattributes 保留原字节和换行，避免跨设备校验漂移。','- 9 个科研项目各 20/20 启用，普通目录 15/15 启用，全部 0 解析错误。','- 写作技能实际调用：3 个案例、15 项核对通过。','- 499 个内置入口及已扫描 Codex 内置脚本哈希无变化。','- 恢复预演通过：20 原目录、48 junction、1 helper shim、原用户配置；未回滚已完成整理。','','### 恢复命令','','先预演：','','```powershell',f'python scripts/restore_bootstrap.py --manifest {repr((ROOT/"state"/("bootstrap-"+migration["started_at"]+".json")).as_posix())}','```','','确认当前目录与配置未发生后来修改后，加 `--apply` 执行。恢复脚本先校验完整树、配置哈希和链接目标，拒绝覆盖新内容；state/restored-*/restore-journal.json 逐步记录动作，重跑时复核已完成项，跨盘复制若不完整则停止并保留双方；保留统一目录副本及迁移后的 helper shim。跨设备新增部署使用 manage.py restore 和各自收据恢复。','','### 版本与证据','','初次整理时本目录使用本地 Git；备份、运行收据、审计正文和敏感配置被 .gitignore 排除。注册清单、三份文档、现有个人技能及新写管理脚本纳入版本管理。无远端、无发布。']
 save('CHANGELOG.md',c)
 print(json.dumps({'inventory_lines':len(lines),'changelog_lines':len(c),'context':budget},ensure_ascii=False))

if __name__=='__main__':
 sys.stdout.reconfigure(encoding='utf8');main()
