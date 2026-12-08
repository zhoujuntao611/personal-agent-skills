# 文献比较矩阵模板

数据量大时优先输出为 Canvas/交互表格或 CSV；Markdown 只用于小矩阵。使用 `NR` 表示论文未报告，`UV` 表示尚未核验，`NA` 表示不适用。

## 核心字段

1. Paper
2. Authors
3. Year (online / issue)
4. Journal
5. DOI / Official URL
6. Verification status
7. Access level
8. Attack
9. Abrupt / gradual
10. UAV involvement
11. Detection level
12. Inputs / sensors
13. Features / residuals
14. Method
15. Supervision
16. Dataset and scale
17. Attack generation
18. Real experiment
19. Receiver / SDR / simulator / IMU / other hardware
20. Train-validation-test split
21. Baselines
22. Metrics
23. Main reported result with location
24. Detection delay / real-time
25. Mitigation / recovery
26. Code / data availability
27. Claimed contribution
28. Actual technical contribution
29. Limitation
30. Relevance to current study
31. Evidence notes

## 可直接用于 CSV 的表头

```text
paper,authors,online_year,issue_year,journal,doi,official_url,verification,access_level,attack,attack_onset,uav_involvement,detection_level,inputs,features,method,supervision,dataset,attack_generation,real_experiment,hardware,data_split,baselines,metrics,main_result,result_location,detection_delay,realtime,mitigation_recovery,code_data,claimed_contribution,actual_contribution,limitations,relevance,evidence_notes
```

## 综合输出

- 按检测层级分类：
- 按方法机制分类：
- 按实验真实性分类：
- 按 attack difficulty 分类：
- 主流路线及证据：
- 热门路线及时间证据：
- 成熟路线及判断依据：
- Supported gaps：
- Corpus-observed gaps：
- Provisional opportunities：
- 强反例与边界：

