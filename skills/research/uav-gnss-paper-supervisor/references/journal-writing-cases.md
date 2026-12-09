# 期刊写法案例：未知参数与定位几何

这两篇按研究关联和论证可学习性选入，不按期刊名替代内容判断，也不据此规定投稿目标。书目信息于2026-12-08用 Crossref 与作者机构记录交叉核验。按2026-12-09用户偏好，Hu–Leus 为主范文，Bishop 暂作理论补充；与 [三篇获奖主范文及同题对照](paper-writing-cases.md) 按任务选读，不要求全部加载或全部引用。

## Hu 与 Leus：先区分参数条件，再比较方法

Robust Differential Received Signal Strength-Based Localization，IEEE Transactions on Signal Processing，65(12)，3261–3276，2017。DOI `10.1109/TSP.2017.2684741`。[机构记录](https://research.tudelft.nl/en/publications/robust-differential-received-signal-strength-based-localization/) · [作者公开全文](https://arxiv.org/pdf/1807.03530v1)。

读取版本：2018年上传的 arXiv:1807.03530v1，PDF保留2017年期刊版式，共16页；上传年不是正式发表年。核读 pp.1–3、11–13，并渲染检查 p.11。

原文事实：pp.1–3 从 RSS 的未知发射功率进入 DRSS，说明作差引入相关性，并建立白化模型。p.11 的 Table I 并列误差、鲁棒性与复杂度，随后进入未知 PLE；pp.12–13 再处理联合估计与数值评价。它区分 PLE 已知、不准确和完全未知，并未只给一个总体排名。

学习判断与改法：当前论文可先标明传播参数的状态，再解释几何和标定比较。相关工作表只保留影响比较的条件；结果按变化因素组织，在同一预算下对齐模型假设、数据与指标。正文先讲作差或标定解决什么、又改变什么，再给公式。

迁移边界：原文的静态锚点、白化假设、计算成本及仿真表现不直接等于单 UAV 的时序 RSS。不能把作差写成独立样本，也不能把原文性能、未知参数可估性或已有方法不足移植为当前工作的事实。

## Bishop 等：理论补充，暂不作默认写作范文

Optimality analysis of sensor-target localization geometries，Automatica，46(3)，479–492，2010。DOI `10.1016/j.automatica.2009.12.003`。[机构记录](https://researchportalplus.anu.edu.au/en/publications/optimality-analysis-of-sensor-target-localization-geometries/) · [正式记录](https://doi.org/10.1016/j.automatica.2009.12.003)。

读取范围：作者稿标注2009-03-30，本次通过搜索缓存核读其 §1、§3–3.1、§4开头与§7；作者原 [PDF地址](https://www.csc.kth.se/~adrianb/docs/bishopGeometry2008.pdf#page=1) 直接获取返回404，未取得本地文件或复核版式。因此用章节定位，不把缓存页码当作期刊页码，不声称已逐页核对正式版。

保留以下理论组织观察供按需参考；在进一步核读正式全文前，不将其升级为默认写作主范文。

原文事实：先界定二维静态单目标及测量模型，§3–3.1 再定义 Fisher 信息行列式与几何最优性；§4讨论相应几何结果。§7明确无偏、有效估计等条件，讨论实际估计器及噪声设定改变时的适用范围。

学习判断与改法：理论段落可按“模型与未知量→优化指标及设计自由度→定理条件→结论→解释”组织。几何图要服务于推导中的角度或等价配置；实际数据用于检查当前估计器的行为。

迁移边界：距离、TOA、方位测量的结果不直接证明含未知功率和 PLE 的 RSS 结论；信息指标最优也不自动保证有限样本算法最好或位置全局唯一。模型变化后须重新推导。
