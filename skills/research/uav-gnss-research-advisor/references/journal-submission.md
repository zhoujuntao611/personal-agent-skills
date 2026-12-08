# Journal Style Analysis and Submission Decisions

本文件用于期刊风格分析、期刊比较、投稿推荐、定向改稿和投稿前风险审查。

## 1. 两条证据线必须同时存在

### Official line

联网核对当前 Aims & Scope、article types、author instructions、page/word limits、模板、data/code policy、费用和投稿入口。所有当前要求用 `[A]`，附官方链接与访问日期。若官方页面未说明，不从第三方博客补全。

### Published-paper line

选取最近 3–5 年与用户主题最接近的已发表论文，分析实际内容和写法。优先 5–10 篇全文可得论文；不足 5 篇时扩大到相邻的 navigation integrity、interference detection、multi-sensor fusion、UAV positioning/security，但标明距离。样本小于 5 篇时只报告“观察倾向”。

不要用 Aims & Scope 代替论文样本，也不要用一篇论文代表整个期刊。

## 2. 样本构建

记录：canonical journal name、年份、query、命中数、纳入数、全文可得数和抽样规则。样本应同时覆盖：

- 与用户方法最接近的论文；
- 与用户应用最接近的论文；
- 至少一篇近期高质量实验论文；
- 若研究含 ML/DL，至少一篇相同期刊中的学习型方法；
- 若研究含 UAV，区分真实 UAV 论文与 background-only 论文。

避免只选符合预期的论文；主动找不支持当前期刊判断的反例。

## 3. 期刊风格编码

### Journal Positioning

用论文证据判断理论创新、算法创新、measurement、sensor system、aerospace/transport/IoT application、真实实验的相对权重。不要把 publisher 的营销描述当作审稿偏好。

### Introduction Style

逐篇编码：

- 背景与应用痛点用了多少段；
- Related Work 是独立章节还是 Introduction 内按路线组织；
- gap 是否在综述后逐条收束；
- contributions 的位置、数量和粒度；
- 是否在 Introduction 末给 paper organization。

只能在全文样本上分析段落结构。

### Contribution Style

把贡献分为理论、算法、系统、测量方法、数据/实验和工程应用。检查论文是否使用“first”、是否给出理论保证、是否把真实平台视为核心贡献。

### Methodology Style

编码公式密度、assumptions、proof、system model、架构图、流程图、伪代码、复杂度、可观测性/稳定性/误差分析。公式数量只描述样本，不机械设门槛。

### Experiment Style

编码 simulation、public dataset、hardware、field/UAV flight、baseline 数量、ablation、robustness、cross-domain/generalization、real-time、statistics。报告“X/Y 篇出现”，不要只说“通常”。

### Figure/Table Style

记录系统图、流程图、实验平台照片、轨迹、ROC/PR、误差时序、箱线图、ablation 和 baseline 表的出现及功能；关注图是否承担可复现信息，而非模仿配色。

### Discussion & Conclusion

判断 Discussion 是否独立、是否解释 failure/limitation、Conclusion 是否重复数值、是否提出可操作 future work。不要编造篇幅比例；可从样本页数/段落数给观察值。

## 4. 投稿匹配评分

分别打分 0–10，并给证据：

- **Technical Scope Fit**：核心问题是否在期刊实质范围内；
- **Innovation Fit**：贡献类型和技术深度是否接近期刊样本；
- **Experiment Fit**：平台、baseline、鲁棒性和真实性是否达到样本水平；
- **Writing Style Fit**：稿件叙事、理论/系统/测量表达是否适配；
- **Application Fit**：应用对期刊读者是否内生，而非后贴背景。

默认 `Overall Recommendation = 2 × 五项得分之和`，范围 0–100。若改变权重，先说明公式。分数是透明的相对匹配度，不是录用概率。

推荐等级：

- 85–100：强烈推荐；
- 70–84：推荐；
- 55–69：可以尝试或补关键实验后考虑；
- 40–54：匹配度一般；
- 0–39：不建议。

阈值是决策辅助；若存在 scope mismatch 或核心 claim 无证据，可覆盖数值等级并说明。

## 5. 比较期刊时的决策顺序

1. 先排除 scope 需要靠包装才能成立的期刊；
2. 再比较论文的主要贡献究竟是 aerospace system、transport system、measurement、sensor/fusion、IoT/network 还是通用算法；
3. 比较当前实验与近年同方向论文的证据强度；
4. 列出每个期刊必须改的 claim、Introduction、Method、Experiment；
5. 给出首选、补实验后的备选和不建议项；
6. 主动搜索其他 IEEE Transactions、Elsevier、Springer、AIAA 等相邻期刊，但只有在 scope 与近期论文双重支持时推荐。

不得只依据影响因子或分区推荐。影响因子、分区和审稿周期若非官方/用户可访问数据库当前记录，一律标明来源、年份和“未验证”。

## 6. 期刊专属改稿动作

从 [target-journal-lenses.md](target-journal-lenses.md) 读取相应 lens；它们是待验证的起始假设。每个改稿方案至少覆盖：

- 强化和弱化的中心 claim；
- Introduction 的受众、gap 和 contribution 重写；
- Method 中需增加的理论/测量/系统信息；
- 最低新增实验、baseline、ablation、robustness、generalization、real-time；
- UAV/transport/measurement/sensor/IoT 关联需要何种实质证据；
- 现有数据无法支持的表述应删除或降级。

## 7. 投稿前风险审查

逐项检查并给证据：

1. Scope mismatch；
2. 创新点不足或仅场景迁移；
3. 与近年论文重复；
4. baseline 过旧；
5. baseline 数量/类别不足；
6. 缺 SOTA；
7. 缺消融；
8. 缺真实/硬件/外场实验；
9. 单一数据集/设备/场景；
10. 缺复杂度；
11. 缺实时性；
12. 泛化不足；
13. 缺统计显著性或重复实验；
14. 图表未匹配该刊样本的信息表达；
15. Introduction 逻辑不匹配；
16. contributions 宽泛或不可验证；
17. 结论超出实验；
18. 仅把现有算法用于 UAV；
19. 攻击模型弱于 claim；
20. 数据泄漏、调参或 baseline 公平性风险。

分级：

- **投稿前必须修改**：可能导致 scope reject、核心 claim 无效或实验不支撑结论；
- **强烈建议修改**：明显弱于同刊近年相关论文；
- **锦上添花**：提高可读性、复现性或竞争力，但不改变核心有效性。

每条风险给“问题 -> 证据 -> 影响 -> 最小修复动作”。

## 8. 稿件信息不足时

不要臆测未提供的实验。先基于已有摘要/计划给 provisional score，并把影响决策最大的缺失信息列成短清单，例如：真实 UAV 定义、攻击生成方式、test split、baseline、detection delay、runtime。继续完成不依赖这些信息的期刊范围核验。

