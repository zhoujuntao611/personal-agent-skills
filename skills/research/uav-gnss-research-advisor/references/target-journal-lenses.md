# Target Journal Lenses

以下内容是构建检索和审稿检查的**起始假设**，不是永久事实。每次任务必须用当前官方 scope/instructions `[A]` 和近 3–5 年相关论文 `[B]` 重新验证；若样本不支持，覆盖本文件的先验。

## IEEE Transactions on Aerospace and Electronic Systems (TAES)

检索 lens：aerospace electronic systems、navigation/resilient PNT、sensor/data fusion、detection/estimation、avionics/UAV systems。

重点核验：

- 贡献是否是对 aerospace electronic system 有普适意义的建模、估计、检测、融合或系统方法，而不只是套用分类器；
- 是否清晰给出 system/attack model、assumptions、算法推导与复杂度；
- 实验是否覆盖强攻击、动态、鲁棒性、近期 baseline 和工程约束；
- UAV/aviation 场景是否进入系统模型与实验。

改稿方向候选：强化理论/系统问题、攻击者模型、估计/检测机制和 aerospace generality；补强渐进攻击、跨场景、真实/硬件动态实验、复杂度与实时性。

## IEEE Transactions on Intelligent Transportation Systems (TITS)

检索 lens：intelligent transportation system、connected/autonomous vehicles、UAV as a transport or traffic-system component、cooperative positioning、transport safety。

重点核验：

- 导航攻击是否影响交通系统的安全、运行、协同、调度或感知闭环；
- UAV 是否是 ITS 中的实质节点/交通工具/基础设施，而非只换平台背景；
- 是否有交通场景、系统级指标或网络/多主体效应；
- 近期相关论文是否接受同类航空/低空交通问题。

改稿方向候选：建立清晰 ITS use case 与系统后果；增加交通动态、协同定位、任务/安全指标。若联系只能靠 Introduction 包装，不建议。

## Chinese Journal of Aeronautics (CJA)

检索 lens：aeronautics、UAV flight/navigation/control、avionics、guidance/navigation、aerospace engineering experiment。

重点核验：

- 问题和贡献是否服务航空航天任务；
- 是否有可信 UAV dynamics、flight condition、avionics integration 或真实飞行/硬件验证；
- 方法是否与飞行控制/导航闭环、任务安全或工程约束关联；
- 近年样本对纯仿真和真实飞行的实际容忍度。

改稿方向候选：强化 aviation problem formulation、飞行平台和攻击实验细节、navigation/control impact、工程可实现性；真实飞行若是主要卖点必须说明攻击如何产生。

## IEEE Transactions on Instrumentation and Measurement (TIM)

检索 lens：measurement method/system、instrumentation、measurement uncertainty、calibration、signal acquisition、performance characterization、sensor fusion measurement。

重点核验：

- 核心贡献是否是可复现的 measurement/detection method 或 instrumentation system；
- measurand、measurement chain、uncertainty/error sources、calibration 和 traceable evaluation 是否清楚；
- Pd/Pfa、ROC、delay、repeatability、robustness、uncertainty、runtime 是否系统表征；
- 硬件/采集链和实验协议是否足够完整。

改稿方向候选：把重点从“新网络”转向“新测量/检测机制与性能表征”；补设备、标定、误差/不确定性、重复性、不同接收机/条件、实时实现。

## IEEE Sensors Journal

检索 lens：sensor signal/phenomenon、sensor system、multi-sensor fusion、sensor network、sensing reliability and security。

重点核验：

- 新意是否来自 sensing mechanism、sensor information、fusion 或 sensor-system design；
- 各传感器提供何种互补可观测性；同步、标定、噪声、缺失/失效模态是否处理；
- 是否有真实 sensor data、硬件或跨条件验证；
- 仅用通用公开特征训练分类器是否缺少 sensor contribution。

改稿方向候选：突出物理 sensing rationale、多传感器互补性、sensor-level ablation、校准/同步/噪声鲁棒性和嵌入式实现。

## IEEE Internet of Things Journal (IoTJ)

检索 lens：connected UAV/Internet of Drones、edge intelligence、cooperative sensing、networked detection、federated/distributed learning、IoT security architecture。

重点核验：

- 是否存在不可删去的 IoT architecture/network contribution；删去网络后论文是否仍完全成立；
- 设备、edge/cloud、通信、协同、trust/privacy 与导航检测如何耦合；
- 是否评估 latency、bandwidth、energy、packet loss、scalability、malicious nodes；
- 单机离线 GNSS/IMU 分类器通常是否缺少 IoT 核心贡献。

改稿方向候选：增加 networked threat/system model、edge/cooperative algorithm、通信与计算权衡、规模与失效实验。不要仅加“Internet of Drones”框图。

## 主动发现其他期刊

当六本目标期刊 scope 或实验风格不匹配时，按“核心贡献”搜索相邻高水平期刊：

- navigation/PNT/integrity；
- aerospace systems/avionics；
- signal processing/detection/estimation；
- vehicular/robotics/autonomous systems；
- measurement/sensors；
- security/networked cyber-physical systems。

候选可来自其他 IEEE Transactions、Elsevier、Springer、AIAA 或专业学会期刊。推荐前必须满足：当前官方 scope 支持 + 近 3–5 年至少有技术相邻论文 + 用户稿件的主要贡献无需改名换包装。不要依据记忆中的档次、影响因子或分区直接推荐。

