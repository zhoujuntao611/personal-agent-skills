# Search, Screening, and Authenticity Verification

本文件用于高质量论文检索、论文推荐和真实性核验。

## 1. 先定义检索边界

在开始前记录：

- 检索日期与时区；
- 主题、攻击类型、平台、方法和排除条件；
- 年份范围；
- 目标期刊及允许扩展的相邻期刊/会议；
- 实际使用的数据源与权限限制；
- 每个数据源实际执行的 query。

若任务不是系统综述，不要声称“穷尽”。使用“结构化检索”“定向检索”或“快速范围综述”等准确表述。

## 2. 分阶段检索

### Stage A：宽发现

使用 3–6 个 query families 覆盖攻击、观测量、融合和算法机制。至少使用两个互补索引/搜索源。搜索结果只作为候选，不直接形成结论。

### Stage B：期刊定向

用期刊官方站点/IEEE Xplore/ScienceDirect/SpringerLink/AIAA 官方库及精确期刊名检索。期刊名称必须使用 canonical title；必要时用 ISSN 或 source ID 消除同名。

### Stage C：引文与概念近邻

对核心论文做 backward/forward citation chasing，并检索其关键机制、数据集和攻击模型。创新查重必须包含“去平台化”和“去算法名化”查询。

### Stage D：补经典基线和实验论文

补充提出数据集、攻击模型、代表性检测机制或被近年论文反复采用的经典工作；优先含真实接收机、SDR、simulator、外场或 UAV 实验的论文。

## 3. 去重与版本关系

按以下顺序识别重复：

1. 规范化 DOI 完全一致；
2. 题名规范化高度一致且年份相差不超过 1 年；
3. 作者、题名和 venue 共同匹配。

不要直接删除版本关系。记录 `preprint -> accepted manuscript -> Early Access -> version of record`。正式版优先作为引用记录，预印本可作为合法全文来源，但实验版本差异必须核对。

## 4. 两源核验协议

每篇拟推荐论文建立 verification record：

- Source 1：出版社/期刊官方页、IEEE Xplore、ScienceDirect、SpringerLink、AIAA、DOI 注册落地页之一；
- Source 2：Crossref、OpenAlex、Semantic Scholar、Web of Science、Scopus、DBLP 或其他独立索引之一；
- 可选 Source 3：作者机构页、开放仓储或 PDF 正文。

逐字段核对：title、authors、journal、year、volume、issue、pages/article number、DOI、official URL。对作者列表截断、期刊名缩写、online/print year 差异做说明。

核验状态使用：

- **Verified-A**：官方页/正式 PDF 与至少一个外部元数据源一致；
- **Verified-B**：DOI 注册记录与至少一个外部元数据源一致，但官方页不可访问；
- **Partial**：核心字段一致，但卷期/页码/作者等字段仍有冲突或缺失；
- **Unverified**：只有单一摘要/搜索结果或 DOI 无法解析。不得将此类论文作为关键证据而不加醒目标记。

“两个搜索结果页面”不算两个可追溯信息源。

## 5. Early Access 与卷期处理

优先记录这些字段：

- `publication_status`: Early Access / Online First / Version of Record；
- `online_date`；
- `issue_year`, `volume`, `issue`, `pages_or_article_number`；
- `metadata_checked_at`。

若数据库使用 online year，而正式引用使用 issue year，明确写“online publication year X; assigned issue year Y”。时间筛选中说明采用哪一种年份。

## 6. 筛选与排序

先设硬排除条件，再做软排序。建议内部排序维度：

- 技术相关度；
- 证据与全文可得性；
- venue 与任务匹配度；
- 时效与经典性；
- 方法新颖度；
- 实验真实性：真实攻击/外场/UAV/硬件/跨场景；
- 可复现性：数据、代码、参数、平台描述；
- 对用户论文设计和投稿的借鉴价值。

不要用数据库 citation count 直接比较不同年份论文；计数必须注明来源和查询日期。

## 7. 全文证据提取

- 优先读取 Abstract、Introduction、Related Work、Methodology、Experiments、Results、Discussion、Conclusion。
- 实验数值记录“数值 + 指标定义 + 数据集/场景 + baseline + 定位（page/section/table/figure）”。
- 若 PDF 解析顺序异常，结合页面渲染核对表格、公式和图注；不要只依赖抽取文本。
- 作者未报告的内容写“Not reported”，不要从图形目测生成精确数值，除非明确标为近似读图值。

## 8. 搜索结果最低交付字段

每篇至少输出：

- title, authors, journal, year；
- DOI 或官方链接；
- verification status 与证据源；
- 与当前问题的技术关系；
- attack、detection level、method、data/experiment 类型；
- 为什么纳入；
- 未验证字段。

末尾附：检索式、检索源、检索日期、纳入/排除逻辑、受限来源与可能漏检。

## 9. 失败模式

- API 返回 0：先检查语法、年份、期刊精确名和速率限制；不能直接宣布无论文。
- DOI 解析成功但元数据不同：以 version of record 为主并保留冲突。
- 出版社页付费：元数据可用不等于全文已读；寻找合法作者稿/仓储，否则降级为 Abstract-only。
- 搜索引擎 snippet 含数值：除非能回到原文，不引用该数值。
- 期刊官网检索不稳定：用 source/ISSN 过滤 + 官方期刊目录交叉核验。

