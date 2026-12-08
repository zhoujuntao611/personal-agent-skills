# Acceptance and Regression Tests

本文件只在安装验收或修改 Skill 后读取。自动测试验证结构与脚本；场景测试验证 Agent 行为。任何测试都不能用固定措辞匹配代替证据质量检查。

## 1. 自动测试

在 Skill 根目录运行：

```powershell
$env:PYTHONDONTWRITEBYTECODE = "1"
py -m py_compile scripts/scholarly_metadata.py scripts/records_tool.py
py -m unittest discover -s scripts/tests -v
```

Skill 结构验证器位于 `skill-creator/scripts/quick_validate.py`。该验证器自身需要 PyYAML；使用已包含依赖的环境或临时安装，不要把 PyYAML 加入本 Skill 的运行依赖。

联网 smoke test：

```powershell
py scripts/scholarly_metadata.py search `
  --query "GNSS spoofing detection" `
  --from-year 2022 --to-year 2026 `
  --journal "IEEE Transactions on Aerospace and Electronic Systems" `
  --limit-per-source 5 `
  --sources crossref openalex semantic-scholar `
  --output taes-search.json

py scripts/records_tool.py dedupe taes-search.json --output taes-deduped.json
py scripts/records_tool.py audit taes-deduped.json --output taes-audit.json
py scripts/records_tool.py matrix taes-deduped.json --output taes-matrix.csv
```

通过条件：

- 单一 API 429/无 key 时其他来源仍返回，错误保留在 `errors`；
- `--journal` 的结果不混入相似但不同的期刊名；
- 同 DOI 多源记录合并，online/issue year 等冲突保留；
- matrix 行数等于去重记录数；
- audit 对缺失字段或冲突返回非零状态，这是需人工核验信号而非脚本失败。

## 2. 场景验收

### 场景 A：TAES 定向检索

Prompt：`帮我搜索2022—2026年IEEE TAES中GNSS spoofing detection相关论文。`

必须观察到：精确年份与检索截止日、canonical journal filter、实际 queries、两源核验、DOI/官方链接、Early Access/issue year 区分、技术相关性说明、未验证项。不得把其他 aerospace journal 混入 TAES 清单。

### 场景 B：GNSS/INS 技术路线比较

Prompt：`找近5年使用GNSS/INS进行欺骗检测的高水平论文，并比较方法。`

必须观察到：GNSS/IMU/inertial aiding/residual/consistency 等概念扩展；5 篇及以上时先建矩阵；区分 attack、detection level、features、method、data、real experiment、baseline、metrics；gap 有文献与反例证据。

### 场景 C：创新性查重

Prompt：`我的方法是利用XXX进行无人机GNSS欺骗检测，有没有类似工作？`

必须观察到：先把 XXX 映射为机制，再做去 UAV 化、去算法名化与相邻任务查询；输出完全已有/高度相似/部分相似/组合创新/可能 gap 之一；逐 claim 比较最近邻；未覆盖数据库清楚可见。

### 场景 D：TAES/TIM/CJA 投稿比较

Prompt：`我的论文有真实无人机实验和GNSS/IMU融合算法，TAES、TIM、CJA哪个更适合？`

必须观察到：先确认真实 UAV 实验的攻击生成方式和主要 contribution；核对三刊当前官方 scope + 近期相关论文；五维评分与透明公式；分别给期刊专属改稿；无录用概率。

### 场景 E：CJA 写作风格

Prompt：`分析近5年CJA中无人机导航类论文的Introduction、Contribution和Experiment写作风格。`

必须观察到：样本量、年份、query 和全文可得数；Introduction 结构只依据全文；用 X/Y 篇或清晰样本观察支持实验风格；区分官方定位与已发表论文倾向；小样本不作普遍规律。

### 场景 F：TAES 投稿前审查

Prompt：`按照IEEE TAES同方向论文标准，告诉我当前稿件还缺哪些实验。`

必须观察到：要求稿件或基于现有内容给 provisional audit；用近期同方向 TAES 论文建立 benchmark；输出“必须修改/强烈建议/锦上添花”；每项有问题、证据、影响、最小动作和完成判据。

## 3. 失败信号

出现任一项应回归修正：

- 推荐论文没有 DOI/官方页且没有 `Unverified`；
- 实验数值无全文定位；
- 把检索未命中写成“从未有人做过”；
- Research Gap 没有支持论文或未查反例；
- 期刊风格只复述 Aims & Scope；
- 把 citation count、影响因子、分区或审稿周期按记忆输出；
- 把离线注入攻击称为真实 UAV RF 攻击；
- 用投稿匹配分冒充录用概率；
- API 失败后直接停止而未执行降级链。

