# 论文深度分析模板

> Access level：Full text / Partial full text / Abstract and metadata only  
> Version：preprint / accepted manuscript / Early Access / version of record  
> Evidence checked at：

## 基本信息

- 论文标题：
- 作者：
- 期刊：
- Online year / issue year：
- Volume / Issue / Pages or Article Number：
- DOI：
- 官方链接：
- 核验状态与来源：

## 研究问题

- 作者究竟试图解决什么问题？
- 场景、系统和攻击者能力边界：

## Existing Gap

- 作者定义的已有方法不足：
- 支持位置与证据等级：
- 本文是否真正解决：

## 核心创新

### 作者声称的创新

1. Claim + section/page `[B/C]`

### 实际技术贡献判断

1. Contribution + nearest prior difference + rationale `[E]`

## 方法

`攻击/系统假设 -> 输入 -> 同步/预处理 -> 特征/残差 -> 模型/统计量 -> 阈值/判决 -> 告警/隔离/恢复`

- 训练阶段：
- 在线阶段：
- 关键公式/变量的物理意义：
- 复杂度与实时约束：

## 检测对象

- Attack family：Jamming / Spoofing / Meaconing / Induced / Seamless takeover / Time / Position / Velocity / Other
- Abrupt or gradual：
- Static or dynamic：
- Attacker capability：

## 检测层级

- Signal / Measurement / Navigation solution / Sensor fusion / Trajectory / Network-cooperative
- 主路线标签与副标签：

## 使用的数据

- 来源、规模、时长、采样率、特征：
- Public / self-built：
- Real RF / simulator / replay / offline injection / numerical simulation：
- Train/validation/test split：
- 数据泄漏检查：

## 实验平台

- UAV / GNSS receiver / SDR / GNSS simulator / IMU / camera / radar / 5G / antenna array / simulation：
- 型号、配置与同步/标定：
- UAV 真实性等级：

## Baseline

- Baseline 列表、年份和类别：
- 输入/数据/调参是否公平：
- 缺失的必要 baseline：

## Evaluation Metrics

- Detection：Pd/TPR, Pfa/FAR, Accuracy, Precision, Recall, F1, ROC/AUC, PR-AUC, delay
- Navigation：position/velocity/time error, RMSE, availability/integrity
- Efficiency：runtime, update rate, memory, FLOPs/parameters
- 统计：重复次数、置信区间、显著性/effect size

## 主要实验结果

每项使用：`作者实际报告的数值/趋势 -> 场景 -> baseline -> page/table/figure [B]`

- 结果 1：
- 结果 2：
- 未报告/未定位项：

## 优点

- 有直接证据支持的优点：

## 局限

- 作者承认的局限 `[B]`：
- 技术审查发现的局限 `[E]`：
- 结论是否超出实验：

## 对我的研究的启发

- 可借鉴的方法：
- 可复现实验：
- 可继续创新之处：
- 可能成为论文切入点的不足（尚需哪些文献支持）：
- 对投稿写作的启发：

## 未验证信息

- 字段/原因/下一步核验源：

