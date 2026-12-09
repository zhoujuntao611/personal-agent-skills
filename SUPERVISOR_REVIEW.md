# Supervisor-Skills 评价与个人定制

评估日期：2026-12-08。用户确认评估 HKUSTDial/Supervisor-Skills，并由本次工作选择论文范文。上游只下载到忽略的审计证据目录，没有安装原包或运行其脚本。

2026-12-09 现行选文策略：默认主范文为 Gallon、Taylor–Gross、Kozhaya 三篇已核实获奖论文与 Hu–Leus（IEEE TSP 2017）；Bishop 暂作理论补充，Smith 与 Lee–Seo 暂作同题技术/实验对照。七篇均保留，后文的初次评估范围不等于七篇都属于当前主范文。

## 结论

它值得作为科研论证和写作的工作资源，尤其是证据约束、贡献组织和起草/润色/评审的分工。对当前方向，适合保留这些能力，取消固定模板和机械文风规则，增加导航/测量/估计问题的证据边界。

本次做成一个科研项目技能 `uav-gnss-paper-supervisor`。原有文献顾问、末次冗余审查、科研绘图各自保留；不再全量安装一套重叠写作技能。

## 读取的版本与范围

固定版本为 [`364d96236dab51eacbeb45bcfb56ebd7e3938d5c`](https://github.com/HKUSTDial/Supervisor-Skills/tree/364d96236dab51eacbeb45bcfb56ebd7e3938d5c)。本次版本的 `skills/` 下实际有10个核心入口，合计2,363行、107,195字节；README/贡献说明中的计数不作为实际安装数。入口与引用按需加载，总字节不等于常驻上下文。

读取全部核心入口作静态范围检查，重点细读引言起草、写稿、润色及投稿前检查的规则与相关引用。其他社区贡献目录不作为本次完整评估对象。

## 值得保留

- 有证据才写事实，区分作者材料、核验文献、已完成与计划结果；不捏造场景、参考文献、数值和比较。
- 让研究问题、机制、贡献与证据相互支撑，避免只堆模块或罗列实验工作量。
- 根据任务区分草拟正文、润色现有文本和评审；用户要正文时交付可用正文。
- 将大量条件性细节放到 references，具备按需读取思路。

这些是判断其有用的实质依据，仓库热度和作者资历没有用作质量分数。

## 需要调整的地方

### 固定结构可能反客为主

`intro-drafter/SKILL.md` 的第27、90、124、141行分别涉及六段正文、六段计划、挑战与模块一一映射及15–25篇参考文献。这些可作某类论文的起步模型，但不能替代实际题材、篇幅和模板。当前论文中可能存在多个贡献共享同一理论或实验的情况。

定制版按论证角色组织，不限制引言段数、贡献条数或引文数量；例如用户只要四段提纲时，直接完成四段。

### 词表和标点不应直接决定科学问题的严重性

`pre-submission-reviewer/references/forbidden-patterns.md` 第35行附近把正文连接用破折号提升为 MAJOR；第138行按同一禁词出现次数判 MAJOR，词表包括普通学术连接词。此类规则可以是局部编辑偏好，不能由此判断 AI 作者身份或论文科学质量。

定制版按具体语义、证据强度、可复现性及正式提交要求评审。与你已有 `write-without-padding` 的语义判断一致，避免两套润色流程反复改句。

### 无数值的优越性陈述仍需要实证

上游引言起草规则第155行附近在缺少具体性能数字时提供“优于基线”的无数值表达。它虽然避免捏造百分比，仍可能与“证据强度不超支”的规则冲突。

定制版明确：没有比较结果时，只描述提出的方法和拟检验问题，不补出任何方向性的性能结论。

### 科研通用框架缺少本方向的物理和统计边界

原包的核心范例来自 AI/数据系统等研究，能提供叙事骨架，但不会自动处理 RSS 传播参数、天线增益、先验、局部信息与全局唯一性、航迹预算、相关采样和替代源验证。

定制版补入这些领域检查，并保留 GNSS 欺骗检测和 GNSS/INS 的条件分支；不把当前 RSS 定位主线强行改写成检测、分类或完整性系统。

### 重叠技能不适合同时变成全局默认

`paper-polish` 与已有末次写作审查重叠，`deep-research` 与已有 UAV/GNSS 文献顾问重叠，`figure-designer` 与科研绘图部分重叠。新的定制技能负责论文论证和结构，需要时复用这些能力，不自动启动所有工作流。

## 学习的七篇论文

按用户补充要求，范文不限于 ION。七篇均核对正式记录与 Crossref；其中六篇本地全文共108页，精读与本任务有关的章节并检查选定页面，未宣称逐句精读全部全文。Automatica 案例核读作者稿缓存章节，直接下载失败，未复核正式版版式。细节见 [期刊案例](skills/research/uav-gnss-paper-supervisor/references/journal-writing-cases.md)、[原五篇案例](skills/research/uav-gnss-paper-supervisor/references/paper-writing-cases.md) 与 [书目信息](skills/research/uav-gnss-paper-supervisor/references/papers.json)。

- **Hu 与 Leus，IEEE TSP 2017**：与未知功率、PLE 直接相关。学习先区分参数已知/误差/未知条件，再组织白化、估计方法及多维比较；不移植静态锚点假设或原文性能。[机构记录](https://research.tudelft.nl/en/publications/robust-differential-received-signal-strength-based-localization/)
- **Bishop 等，Automatica 2010**：学习模型、指标、最优性定义、定理与适用范围的衔接。不是当前 RSS 未知参数模型的现成证明。[机构记录](https://researchportalplus.anu.edu.au/en/publications/optimality-analysis-of-sensor-target-localization-geometries/)

- **Smith 等，ITM 2024**：同题单 UAS 功率定位，学习模型、采集链与结果成立条件同时交代。它用 LoRa 替代源，不能挪用为真实 GNSS 干扰验证。[正式记录](https://www.ion.org/publications/abstract.cfm?articleID=19570)
- **Lee 与 Seo，ITM 2023**：同题 RSS 航迹规划，学习先比较噪声/几何条件，再由观察引出方法。其切换时间为手工选择，不写成已有自适应方案。[正式记录](https://www.ion.org/publications/abstract.cfm?articleID=18666)
- **Kozhaya 等，PLANS 2025**：学习 DRSS 观测、DOA/FOA 跟踪与终端定位的分层验证。属于 LEO 机会信号 PNT，不能视作地面 RSS 距离定位基线。[分轨奖记录](https://www.ion.org/newsletter/upload/ION-Summer2025.pdf#page=12)
- **Gallon 等，NAVIGATION 2022**：学习数据、独立性/平稳性检查与误差模型形成的顺序。[论文记录](https://www.ion.org/publications/abstract.cfm?articleID=102979) · [2022 Burka 奖](https://www.ion.org/awards/Burka-2022.cfm)
- **Taylor 与 Gross，NAVIGATION 2024**：学习统一模型贯穿符号、图、概率目标和矩阵运算，比较时区分实时/延迟和窗口条件。[论文记录](https://www.ion.org/publications/abstract.cfm?articleID=103097) · [2024 Burka 奖](https://www.ion.org/awards/2024-Burka.cfm)

两篇 ITM 与新增两篇期刊论文未核实获奖；PLANS 和两篇 NAVIGATION 的奖项经官方记录复核。这是定向写法学习，不是完整文献综述，也不用于推断任何期刊的统一审稿偏好。未复制范文句子、图片或全文进入技能。

## 与个人研究的结合

根据当前项目入口与稿件，优先处理单无人机 RSS 源定位、未知参数、采样几何、标定和理论/仿真/实测的对应关系。新技能只保存这些领域偏好和通用方法，不写入未发表命题、实验数值、作者名单、资助信息或本机绝对路径。

真实论文的版本、数据与当前结论每次仍从项目材料读取，不把本次观察变成不可变的人设。现有稿件和五篇收藏笔记均保持原样。

## 许可证与部署边界

上游采用 [CC BY-NC-SA 4.0](https://github.com/HKUSTDial/Supervisor-Skills/blob/364d96236dab51eacbeb45bcfb56ebd7e3938d5c/LICENSE)。改编保留署名、固定源版本、修改说明和相同许可；这包含非商业与相同方式共享的条件，并不是 MIT 式无限制商业使用。适用范围见 [ATTRIBUTION.md](skills/research/uav-gnss-paper-supervisor/ATTRIBUTION.md) 和 [LICENSE](skills/research/uav-gnss-paper-supervisor/LICENSE)。

原始上游包只作审计材料，未进入发现目录。定制版进入 research 分类，优先在当前 GNSS 论文项目验收；不全局启用，也不改变其他项目的现有技能组合。实际验证及部署收据登记在 `registry/customizations.json` 和本机 `evidence/supervisor-customization/`。

## 实际验证

- 原18个包的完整文件树哈希保持一致，当前19个注册包均通过结构与完整性检查；当前技能入口68行、6,532字节，支持文件按需读取。
- 最终 Codex 发现结果：普通目录15、当前 ION 项目21、报告项目20，均无解析错误；新技能仅在当前 ION 项目启用，scope 为 repo。
- 独立前向试用完成五个实际输出：仅评审两项过度结论、按给定数据写结果段、严格四段引言提纲、拒绝将求职邮件路由到科研流程、结合原文页码提出两条结构改法。未发现实质问题；这只是一次定向试用，不保证所有未来任务。
- 前向试用后补入两个期刊资源并更新阅读索引，论证与评审规则未改变；最终版本再做来源、链接、隐私、结构、哈希和发现检查。恢复命令预检通过，未撤销当前项目入口。

未向其他设备或 ChatGPT Work 实际安装；未重新执行所有插件的外部业务流程。另一台 Windows 可按 README 从私有仓库拉取并选择项目部署。
