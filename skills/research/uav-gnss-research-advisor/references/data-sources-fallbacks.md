# Data Sources, API Access, and Graceful Degradation

接口和权限会变化。每次使用前优先查看官方文档；以下为 2026-08-24 的工作基线，若官方页面不同，以官方为准。

## 1. 发现与元数据源

### Publisher and journal platforms

IEEE Xplore、ScienceDirect、SpringerLink、AIAA、期刊官网和 DOI 落地页用于最终元数据与投稿要求核验 `[A]`。正式 PDF 用于全文证据 `[B]`。搜索引擎只负责导航，不作为唯一元数据源。

### Crossref REST API

- 官方文档：<https://www.crossref.org/documentation/retrieve-metadata/rest-api/>
- Base URL：`https://api.crossref.org/works`
- 普通公共访问无需 key；建议设置 `CROSSREF_MAILTO` 进入 polite pool。
- 适合 DOI、publisher-deposited title/authors/journal/volume/issue/pages 元数据和 citation lookup。
- 局限：字段由成员存入，可能缺失或滞后；高 score 不等于论文技术相关。

### OpenAlex API

- 官方文档：<https://developers.openalex.org/api-reference/introduction>
- Base URL：`https://api.openalex.org/works`
- 设置 `OPENALEX_API_KEY`；无 key 的试用/限额是否可用以当前官方规则为准，脚本会尝试并明确报告失败。
- 适合 works search、source/venue、citation links、OA location 和 cited-by metadata。
- 局限：聚合元数据可能合并版本或缺字段；citation count 必须注明来源/日期。

### Semantic Scholar Academic Graph API

- 官方文档：<https://api.semanticscholar.org/api-docs/>
- Base URL：`https://api.semanticscholar.org/graph/v1`
- 匿名访问可能受严格限流；可设置 `S2_API_KEY`，请求头为 `x-api-key`。
- 适合语义发现、abstract、citation count、external IDs 和开放 PDF 指针。
- 局限：venue/作者/版本信息需与官方或 Crossref 核验；搜索不支持通用 Boolean 语法。

### IEEE Xplore API

- 官方文档：<https://developer.ieee.org/>
- 需要注册并取得 API key；可设置 `IEEE_XPLORE_API_KEY` 供用户自有脚本或连接器使用。
- 无 key 时使用 IEEE Xplore 网站/官方期刊页手动检索与 Crossref/OpenAlex 交叉核验；本 Skill 的脚本不冒充 IEEE 官方元数据。

### Web of Science / Scopus

通常需要机构订阅或 API 许可。若用户能导出 BibTeX/CSV/RIS，使用导出文件做发现、引文和去重；不要绕过登录。数据库检索式、索引范围和导出日期要保留。

### Google Scholar

用于补充发现和 cited-by 导航。不要把 snippet 当全文证据，不依赖非官方批量抓取，不把 Google Scholar citation count 与其他数据库计数混用。

### DBLP

对计算机科学会议/期刊元数据有用，但 GNSS/aerospace 覆盖有限；只作补充。

## 2. 全文获取的合法顺序

1. 出版社/期刊开放全文；
2. DOI 页指向的 OA version；
3. 作者/机构仓储、accepted manuscript、arXiv 等合法版本；
4. 用户提供的 PDF 或机构访问导出；
5. 若仍不可得，降级为 Abstract/metadata-only。

预印本与正式版需建立版本关系并核对实验是否变化。不要绕过付费墙或使用来源不明的全文站点。

## 3. 数据源角色分工

- **Discovery**：OpenAlex、Semantic Scholar、Crossref、搜索引擎、专业数据库；
- **Identity/metadata verification**：publisher/official platform、DOI/Crossref；
- **Citation neighborhood**：OpenAlex、Semantic Scholar、Web of Science/Scopus；
- **Full-text evidence**：version of record 或明确版本的合法全文；
- **Journal rules**：期刊/出版社 author instructions；
- **Journal style**：近期正式发表论文全文。

一个来源可承担多种角色，但必须说明证据层级。

## 4. 降级链

### 某 API 限流或无 key

继续使用可用 API + web/官方平台，记录错误、时间和未覆盖范围。不要把 API 错误当作零结果。

### 付费墙

完成元数据核验和 Abstract-level screening；寻找合法 OA/作者稿；需要深读时请求用户提供 PDF。仍可输出候选清单，但 Method/Experiments 标 `UV/NR`。

### 期刊官网搜索不可用

用 exact journal title/ISSN/source ID 在索引中定向检索，再逐篇回到官方 DOI/期刊目录核验。

### 只有一个元数据源

标 `Unverified` 或 `Partial`，不作为 Research Gap、实验数值或投稿要求的唯一关键证据。继续给出待核验清单而不是停止全部工作。

### 完全离线

可基于用户提供的 PDF/BibTeX/CSV 做整理和深读；明确无法证明时效性、检索完整性和当前期刊要求。生成后续联网核验清单。

## 5. 脚本运行与环境变量

核心脚本仅依赖 Python 3.10+ 标准库：

```powershell
$env:CROSSREF_MAILTO = "name@example.org"      # 推荐但非必需
$env:OPENALEX_API_KEY = "..."                  # 按当前官方规则申请
$env:S2_API_KEY = "..."                        # 可选，改善限流
```

不得把 key 写进 Skill 文件、命令输出、日志或提交记录。`--output` 文件可能包含 abstracts 与 URL；分享前检查数据许可和敏感路径。

## 6. 记录可复现性

每次检索保存：UTC timestamp、script version、source、query、year range、journal filter、limit、errors 和 raw/normalized records。API 响应不是永久事实；引用量和 OA location 应记录查询日期。

