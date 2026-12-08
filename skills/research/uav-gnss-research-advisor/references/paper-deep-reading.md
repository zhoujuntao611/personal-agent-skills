# Deep Reading and Technical Appraisal

本文件用于“深度分析这篇论文”、重点论文解读和稿件对标。不要只翻译 Abstract。

## 1. 访问层级先声明

分析开头写明：

- `Full text read`：已读取可定位的正文；
- `Partial full text`：只取得部分章节/作者稿/解析不完整版本；
- `Abstract and metadata only`：没有全文，禁止推断 Method/Experiments 的未披露细节。

同时记录版本（preprint/accepted/version of record）和访问日期。

## 2. 分章节阅读目标

- **Abstract**：作者定义的问题、方法、主要 claim；仅作导航。
- **Introduction**：问题边界、文献组织、existing gap、贡献声明、使用场景。
- **Related Work**：作者采用的分类法、最近 baseline、其对相邻工作的区分是否公平。
- **Methodology**：输入、状态/攻击假设、特征、模型、训练/估计、阈值、判决、输出、复杂度与实时约束。
- **Experiments**：数据生成、攻击注入、split、平台、baseline、调参公平性、指标、重复次数、统计方法。
- **Results**：原始结果、适用场景、失败场景、显著性、作者是否过度外推。
- **Discussion/Conclusion**：作者承认的限制、未来工作，以及结论是否由实验支持。

## 3. 研究问题与 Existing Gap

用一到两句可检验陈述描述研究问题，避免“提升安全性”式空话。Existing Gap 必须同时回答：

1. 哪类已有方法；
2. 在什么攻击/场景/资源条件下不足；
3. 该不足由作者引用、实验还是仅由作者声称支持；
4. 本文方法是否真正处理了该不足。

## 4. 区分两类创新

分别输出：

- **作者声称的创新**：忠实转述 Introduction/Contributions 中的 claim，附位置 `[B]`。
- **实际技术贡献判断**：基于方法、对比和实验判断是新检测变量、新模型、新融合机制、新理论、新系统、新数据/实验，还是已有方法的场景迁移；该判断标 `[E]` 并说明依据。

不要把“首次用于 UAV”“性能更好”“构建框架”自动当作实质创新。检查是否只是：

- 把成熟分类器替换为另一分类器；
- 在同一数据集上调参；
- 把 UAV 写进背景而数据仍是静态接收机；
- 多传感器仅做特征拼接，没有处理时序、标定、不确定性或失效模式；
- 新网络结构没有与容量相当的 baseline 比较。

## 5. 方法链路

优先用这条链解释：

`攻击与系统假设 -> 传感器/信号输入 -> 预处理与同步 -> 特征/残差 -> 模型或统计量 -> 阈值/判决 -> 告警/隔离/恢复输出`

需要时补充：

- 训练阶段与在线阶段的区别；
- 状态量、观测量和噪声假设；
- 窗口长度、采样率、延迟来源；
- supervised/unsupervised/self-supervised；
- feature-level/decision-level/state-level fusion；
- 是否能定位受攻击卫星、估计攻击参数或只给二分类告警。

公式解释应说明变量的物理意义和判决作用，而不是只复述符号。

## 6. 攻击与检测层级

分别记录：

- attack family：jamming/spoofing/meaconing/seamless takeover/time/position/velocity 等；
- onset：abrupt/gradual；
- control：single-channel/multi-channel/coherent；
- target：time/position/velocity/receiver tracking；
- dynamics：static/ground vehicle/UAV/unknown；
- detection level：signal、measurement、navigation solution、sensor fusion、trajectory、network/cooperative。

论文若混用 jamming 与 spoofing，指出定义问题。

## 7. 数据与实验审计

逐项提取：

- 数据来源、场景数、时长/样本量、采样率、特征维度；
- public/self-built；真实 RF attack、simulator、record-and-replay、软件注入或纯数值仿真；
- train/validation/test 如何划分；是否按时间、航迹、设备、环境或攻击 episode 分组；
- 是否可能因滑窗重叠、同一航迹随机切分、归一化使用全数据或攻击标签泄漏造成 leakage；
- receiver/SDR/simulator/IMU/camera/radar/5G/array/UAV 型号与关键配置；
- 是否真实飞行；攻击是否在飞行中通过 RF 产生，还是离线向日志注入；
- 重复次数、随机种子、置信区间或显著性检验。

“真实 UAV”至少区分：

1. 真实飞行 + 真实/回放 RF 攻击；
2. 真实飞行 clean 数据 + 离线攻击注入；
3. 硬件在环/系留/地面动态；
4. 仿真 UAV；
5. 仅背景提到 UAV。

## 8. Baseline 与公平性

记录 baseline 名称、类别、年代和来源，并判断：

- 是否包含简单但强的统计基线；
- 是否包含近年同任务方法；
- 输入特征、训练数据和调参预算是否一致；
- 是否只和明显较弱/过时方法比较；
- 消融是否拆开各传感器、特征、模块和损失项；
- 是否有跨设备、跨场景、跨攻击强度和 unseen attack 测试。

## 9. 指标与数值

可能指标包括 Pd/TPR、Pfa/FPR、Accuracy、Precision、Recall、F1、ROC/AUC、detection delay、time-to-alarm、position/velocity/time error、RMSE、availability、continuity、integrity risk、runtime、memory、FLOPs/parameter count。

每个主要数值必须绑定：

`数值 -> 指标定义 -> 数据/场景 -> 比较对象 -> page/section/table/figure`

类别不平衡时 Accuracy 不足以支撑结论；检查 FAR/Pfa 与 detection delay 的权衡。若作者只给曲线，描述趋势并标明“未报告精确数值”。

## 10. 优点、局限与启发

优点只写由方法或实验支持的内容。局限优先审查：

- 攻击模型简单或攻击者能力假设不现实；
- 缺少渐进式/无缝接管/多星一致攻击；
- 缺少真实 UAV、真实 RF 或外场实验；
- 单一数据集/接收机/地区/飞行轨迹；
- 标签需求、数据泄漏、domain shift、跨场景泛化；
- 只检测不隔离/缓解/恢复；
- 阈值敏感、检测延迟、实时性和资源开销；
- baseline 过旧、消融不完整、缺少统计显著性；
- 结论超出实验边界。

“对我的研究的启发”要转为可行动项：可复现组件、可改进变量、应补实验、可能新 gap、投稿时可借鉴的组织方式。不得把单篇论文局限直接宣布为领域 gap。

