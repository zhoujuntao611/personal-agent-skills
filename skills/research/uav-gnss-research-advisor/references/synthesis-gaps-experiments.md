# Literature Synthesis, Evidence-Based Gaps, and Experiment Design

本文件用于 5 篇及以上文献比较、技术路线综述、Research Gap 和实验设计。

## 1. 先矩阵、后叙述

使用 [../templates/literature-matrix.md](../templates/literature-matrix.md) 的字段。每个单元格必须来自核验元数据、论文正文或明确推断；缺失写 `NR`（Not Reported），未核验写 `UV`（Unverified），不适用写 `NA`。

不要把 `NR` 当作作者没有做；只能说“在已读取内容中未报告”。

## 2. 双轴分类

至少用两种轴同时综合：

- **检测层级轴**：signal -> measurement -> navigation solution -> sensor fusion -> trajectory -> network/cooperative。
- **方法机制轴**：SQM/power/DoA/Doppler/statistical test/Kalman residual/ML/DL/unsupervised/fusion/cooperative/mitigation。

可再按攻击难度、数据真实性、UAV 参与程度、监督方式和恢复能力分层。避免把所有深度学习论文作为一个同质类别。

## 3. 比较问题

每条路线回答：

- 它利用哪种攻击不可避免的物理/统计不一致？
- 对攻击者知识、同步能力、天线数和辅助传感器有什么假设？
- 对 abrupt 与 gradual/seamless attack 的敏感性如何？
- 是否能跨接收机、跨场景、跨动态、跨数据集？
- 输出是 detection、identification、localization、mitigation 还是 recovery？
- 主要成本是硬件、数据标签、计算、标定、通信还是检测延迟？
- 证据来自仿真、公开数据、实验室 RF、外场还是 UAV 飞行？

## 4. Gap 证据协议

每个 Research Gap 建立四部分证据链：

1. **Observed pattern**：矩阵中哪些论文表现出同一限制；
2. **Direct support**：哪些论文在 Discussion/Conclusion/Related Work 明确指出该问题；
3. **Counterevidence**：是否已有论文部分或完整解决；
4. **Boundary**：该结论只对哪些年份、数据库、venue、攻击类型和样本成立。

证据强度：

- **Supported gap**：多篇全文证据 + 检索矩阵 + 未发现强反例；
- **Corpus-observed gap**：当前样本中普遍存在，但缺少更广泛直接论述；
- **Provisional opportunity**：概念上合理，但检索覆盖或全文证据不足。必须继续查重。

禁止把以下内容直接写成 gap：

- “本次前十条结果没看到”；
- 单篇论文的 future work；
- 只更换网络结构；
- 没有证据支持的“首次”；
- 其他领域已有成熟解法但尚未用同一 UAV 数据集。

## 5. 常见候选 Gap 的核验问题

这些是待验证假设，不是预设结论：

- 单一指标依赖：是否已有多特征/多模态方法，且它们是否解决相同攻击模型？
- TEXBAT 依赖：统计样本中实际使用 TEXBAT 的比例及是否含动态/UAV 数据；寻找外场反例。
- 跨场景泛化不足：是否真正做了 receiver/environment/trajectory/attack-disjoint split？
- 标签需求：是否已有 unsupervised/self-supervised/domain adaptation/few-shot 方法？
- 渐进欺骗延迟：论文是否报告 delay；不同阈值下能否公平比较？
- Detection-only：是否已有 exclusion/mitigation/recovery 闭环，恢复是否维持导航完整性？
- 协同检测不足：网络延迟、信任模型、恶意节点和通信成本是否被处理？

## 6. 创新性查重结论

采用以下标签并给证据：

- **完全已有**：问题、输入、核心机制和验证边界基本相同；
- **高度相似**：核心机制相同，只在模型/平台/特征实现上小改；
- **部分相似**：共享一部分技术链，但攻击模型、融合机制、理论或实验边界有实质差异；
- **组合创新**：组件分别已有，组合解决了可证实的新耦合问题；需证明不是简单拼接；
- **可能存在明显 Research Gap**：在已报告检索范围内无强近邻，且有文献支持该需求。仍不得声称“全球首次”。

用“claim-to-nearest-work”方式比较：用户想法的每个 claim 对应最相似论文、相同点、不同点、剩余新颖性和必须补充的验证。

## 7. 从 Gap 到可发表研究问题

将 gap 改写为：

`在[攻击者能力/动态/设备/环境]下，现有[路线]因[可观察原因]导致[可量化问题]；拟利用[新信息/机制]在[约束]下改善[指标]，并通过[关键实验]验证。`

若无法写出可量化问题或关键反例实验，gap 还不够成熟。

## 8. 实验设计骨架

### 攻击矩阵

覆盖与 claim 匹配的组合：attack type、abrupt/gradual、power advantage、pull-off rate、satellite subset、time/position/velocity target、static/dynamic/UAV、single/multi-antenna。不要为了数量加入与方法无关场景。

### 数据与划分

- 至少区分训练、验证、测试 episode；优先按航迹/日期/设备/环境分组，而不是随机切滑窗。
- 若使用公开数据 + 自建数据，报告字段映射与 domain difference。
- 对深度模型检查 class balance、overlap leakage、normalization leakage 和 repeated-run variance。

### Baseline 层级

1. 简单物理/统计基线；
2. 与输入相同的传统 ML 或 filtering 基线；
3. 近年最相似 SOTA；
4. 模块消融与单传感器版本；
5. oracle/upper bound（若有意义）。

### 指标与统计

同时覆盖 detection 与 navigation impact：Pd/Recall、Pfa/FAR、ROC/AUC 或 PR-AUC、detection delay、position/velocity/time error、RMSE、availability、runtime、memory。重复实验给均值/方差或置信区间；需要时做配对统计检验并报告 effect size。

### 鲁棒性与泛化

根据 claim 选择：跨飞行、跨场景、跨接收机、跨采样率、跨攻击强度、unseen attack、传感器退化/失步、缺失模态、天气/遮挡、阵列失配、网络丢包。

### 实时性与闭环

报告硬件、batch/window、端到端 latency、update rate、计算与内存。若声称 mitigation/recovery，展示告警后隔离、状态重置、替代导航源和恢复时间，而不只展示分类准确率。

## 9. 领域状态总结

分别总结：

- **主流路线**：样本中数量与持续发表均有证据；
- **热门路线**：近年增长或多期刊出现，需注明检索证据；
- **成熟路线**：机制、baseline 和实验协议相对稳定；
- **未解决问题**：有重复全文证据与强反例检查；
- **潜在创新机会**：附风险、最近邻和最低验证实验。

不要用“热门”“成熟”替代数量或时间证据。

