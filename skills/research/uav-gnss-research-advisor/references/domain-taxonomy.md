# Domain Taxonomy and Dynamic Query Construction

本文件用于论文检索、创新性查重和主题理解。它是概念扩展框架，不是固定关键词清单。

## 1. 将用户问题拆成检索槽位

至少判断以下槽位；没有出现的槽位不要强行补齐：

- **平台/应用**：UAV, drone, unmanned aerial vehicle/system, UAS, aerial robot, urban air mobility, low-altitude aviation。
- **导航系统**：GNSS, GPS, Galileo, BeiDou/BDS, GLONASS, PNT, satellite navigation, GNSS/INS, tightly/loosely/deeply coupled navigation。
- **威胁**：jamming, interference, spoofing, meaconing, replay, induced spoofing, seamless takeover, carry-off, time/clock attack, position/velocity attack, navigation data manipulation。
- **任务**：detection, identification, classification, localization, authentication, mitigation, exclusion, recovery, resilient navigation, integrity monitoring, anomaly/change detection。
- **检测层级**：RF/signal, acquisition/tracking channel, measurement/observable, PVT/navigation solution, sensor fusion, trajectory/behavior, cooperative/network。
- **观测量/特征**：correlation peak/shape, SQM, C/N0, AGC, received power, Doppler, carrier phase, pseudorange, clock bias/drift, innovation/residual, consistency, DoA/AoA, spatial covariance, inertial/visual/odometry residual。
- **方法**：thresholding, CUSUM/change-point, GLRT/hypothesis testing, Kalman innovation test, factor graph, RAIM/integrity monitoring, machine learning, deep learning, autoencoder, Transformer/attention, self-supervised, domain adaptation, multimodal fusion, federated/cooperative learning。
- **数据/设备**：TEXBAT, GNSS receiver, SDR, GNSS simulator, record-and-replay, IMU, camera, LiDAR, radar, 5G/UWB, antenna array, real flight/field test, hardware-in-the-loop。

## 2. 动态扩展步骤

1. 写出一句技术命题：`在[平台/场景]中，利用[观测/传感器]通过[方法]检测或缓解[攻击]`。
2. 为每个关键槽位生成：精确术语、同义词、上位概念、下位实现、常见缩写和拼写变体。
3. 生成 3–6 个互补 query families，每个 query 聚焦一个技术机制；不要把全部词塞进一条长检索式。
4. 生成至少一条**去 UAV 化**查询，以发现可迁移的车载、海事、机器人或通用 GNSS 技术。
5. 生成至少一条**去算法名化**查询，以避免漏掉功能相同但命名不同的方法。
6. 创新性查重时生成“机制等价”查询，例如 Transformer 同时扩展 attention, sequence model, temporal encoder, multimodal fusion；GNSS/IMU 同时扩展 inertial aiding, cross-sensor consistency, navigation residual。

## 3. Query family 示例

下面仅展示组合方式；实际词必须随问题变化。

- 攻击 + 任务：`("GNSS spoofing" OR "GPS spoofing") AND (detection OR identification OR mitigation)`
- 融合机制：`(GNSS OR GPS) AND (INS OR IMU OR inertial) AND (spoof* OR navigation attack) AND (consistency OR residual OR anomaly)`
- UAV 实验：`(UAV OR drone OR "unmanned aerial vehicle") AND GNSS AND spoof* AND (flight OR field OR experiment)`
- 信号机制：`GNSS AND spoof* AND (correlation OR SQM OR Doppler OR "direction of arrival" OR array)`
- 学习机制：`GNSS AND spoof* AND ("machine learning" OR "deep learning" OR autoencoder OR attention OR Transformer)`
- 恢复闭环：`GNSS AND spoof* AND (mitigation OR exclusion OR recovery OR resilient PNT)`

对不支持 Boolean 语法的 API，将 query 拆成多条自然语言短查询；不要假设引号、通配符或括号语义一致。

## 4. 攻击类型判定

- **Jamming/interference**：主要目标是压制或污染接收，常表现为可用性下降；不要与欺骗混称。
- **Spoofing**：伪造 GNSS 信号或导航信息诱导错误估计。
- **Meaconing/replay**：接收并延迟/转发真实信号；若论文未明确区分，保留作者术语。
- **Induced/assisted spoofing**：在先验或系统状态辅助下定向诱导；需依据论文定义。
- **Seamless takeover/carry-off**：先对齐后渐进拖曳，检测延迟与弱异常尤为关键。
- **Time synchronization attack**：主要操纵时钟/同步输出，不等同于位置攻击。
- **Position/velocity attack**：以 PVT 偏移为目标；记录静态/动态、渐进/突变、单星/多星、一致/非一致攻击模型。

无法从全文确认攻击机制时写“作者仅称 spoofing，具体类型未验证”。

## 5. 检测层级与路线标签

为每篇论文至少给一个主标签，可给多个副标签：

1. Signal/RF feature detection
2. SQM/correlation-function monitoring
3. Power/C/N0/AGC monitoring
4. DoA/array/spatial processing
5. Doppler/carrier/clock consistency
6. GNSS/INS consistency and innovation monitoring
7. Multi-sensor fusion
8. Statistical hypothesis/change detection
9. Supervised machine learning
10. Deep learning
11. Unsupervised/self-supervised anomaly detection
12. UAV kinematics/trajectory anomaly detection
13. Multi-UAV cooperative/network detection
14. Detection + mitigation/exclusion/recovery

方法标签与检测层级不能混为一列：例如 autoencoder 是方法，GNSS/INS residual 是输入/融合层，PVT anomaly 是检测层级。

## 6. 时间与经典文献

- “近 5 年”按当前日期解释并报告明确起止年；用户给定年份时以用户为准。
- 经典论文不受近年窗口限制，但必须说明其经典性证据：后续论文反复作为基线、提出公认数据集/攻击模型或奠定某条技术路线。
- 当窗口包含未来尚未结束年份，注明检索截止日期，避免把当年不完整数据与完整年度直接比较。

## 7. 技术相关性快速筛选

优先保留直接处理攻击检测/缓解且有方法或实验细节的论文。降低以下结果优先级：

- 仅在 Introduction 提到 UAV/GNSS spoofing；
- 只讨论通信网络安全而无导航/PNT 变量；
- 只做普通定位误差预测而没有攻击或异常模型；
- 新闻、专利聚合页、无作者/DOI 的二手摘要；
- 同一工作的预印本与正式版重复记录（保留关系但不重复计数）。

