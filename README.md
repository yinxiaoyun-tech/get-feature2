# 上游特性雷达

这个仓库提供 Codex Skill `$upstream-feature-radar`，用于跟踪 vLLM、SGLang 等推理社区已合入的 PR，筛选新增能力，并评估它们在 vLLM-Ascend 中是否已有支持、能否随上游版本接入，或需要单独适配。

## 快速开始

在这个项目的 Codex 会话中输入下面的提示词。

```text
用 $upstream-feature-radar 分析昨天 vLLM 和 SGLang 的合入情况，
筛选新增特性，并评估它们在 vLLM-Ascend 中的适用性。
```

默认按北京时间统计昨天整日的合入记录，也可以指定日期区间和其他 GitHub 仓库。每份日报以对应日期结束前的最后一个 vLLM-Ascend `main` 提交为基线，并从该提交读取 CI 验证的配套 vLLM SHA。评估具体部署时，可以指定目标提交、配套 vLLM、芯片型号和软件栈。

采集脚本需要 Python 3.9 或更新版本，并能访问 GitHub。[完整使用说明](docs/upstream-feature-radar.md)包含命令行采集、历史补跑和重新生成日报的方法。

## 工作原理

Skill 由 `SKILL.md` 中的执行步骤、`references/` 中的判断规则和 `scripts/` 中的 Python 脚本组成。Codex 按步骤调用脚本、阅读代码并完成分析，整体流程如下：

1. **确定范围**：根据提示词确定统计日期、来源仓库和 Ascend 评估基线，未指定时使用默认配置。
2. **采集数据**：`collect_prs.py` 查询 GitHub 已合入的 PR，保存元数据到 `capture.json`，并缓存代码 diff。
3. **识别特性**：Codex 按分类规则阅读实现和测试，区分新增特性、特性优化、修复、维护及待复核项。
4. **评估适配**：对照当日 Ascend 和配套 vLLM 的源码，检查是否已有支持、需要哪些适配，以及证据和验证程度。
5. **生成日报**：Codex 将判断及证据写入 `analysis.json`，再由 `build_report.py` 校验数据并生成 `report.md`。

脚本负责数据采集、格式校验和报告生成，Codex 负责代码理解与适配判断；每日定时运行由独立调度配置触发。

## 日报内容

日报根据代码差异区分新增特性、性能改进、修复及维护。正文默认按 PR 汇总特性及适配分级，逐条评估、证据和建议验证动作保存在 `analysis.json`。

| 日期 | 日报 | 结构化分析 |
| --- | --- | --- |
| 2026-12-13 | [合入与 Ascend 适用性日报](reports/2026-12-13/report.md) | [analysis.json](reports/2026-12-13/analysis.json) |
| 2026-12-12 | [合入与 Ascend 适用性日报](reports/2026-12-12/report.md) | [analysis.json](reports/2026-12-12/analysis.json) |
| 2026-12-11 | [合入与 Ascend 适用性日报](reports/2026-12-11/report.md) | [analysis.json](reports/2026-12-11/analysis.json) |
| 2026-12-10 | [合入与 Ascend 适用性日报](reports/2026-12-10/report.md) | [analysis.json](reports/2026-12-10/analysis.json) |
| 2026-12-09 | [合入与 Ascend 适用性日报](reports/2026-12-09/report.md) | [analysis.json](reports/2026-12-09/analysis.json) |
| 2026-12-08 | [合入与 Ascend 适用性日报](reports/2026-12-08/report.md) | [analysis.json](reports/2026-12-08/analysis.json) |
| 2026-12-07 | [合入与 Ascend 适用性日报](reports/2026-12-07/report.md) | [analysis.json](reports/2026-12-07/analysis.json) |
| 2026-12-06 | [合入与 Ascend 适用性日报](reports/2026-12-06/report.md) | [analysis.json](reports/2026-12-06/analysis.json) |
| 2026-12-05 | [合入与 Ascend 适用性日报](reports/2026-12-05/report.md) | [analysis.json](reports/2026-12-05/analysis.json) |
| 2026-12-04 | [合入与 Ascend 适用性日报](reports/2026-12-04/report.md) | [analysis.json](reports/2026-12-04/analysis.json) |
| 2026-12-03 | [合入与 Ascend 适用性日报](reports/2026-12-03/report.md) | [analysis.json](reports/2026-12-03/analysis.json) |
| 2026-12-02 | [合入与 Ascend 适用性日报](reports/2026-12-02/report.md) | [analysis.json](reports/2026-12-02/analysis.json) |
| 2026-12-01 | [合入与 Ascend 适用性日报](reports/2026-12-01/report.md) | [analysis.json](reports/2026-12-01/analysis.json) |

## 仓库结构

- [Skill 入口](.agents/skills/upstream-feature-radar/SKILL.md)包含执行步骤，并指向 PR 分类、Ascend 评估及报告格式规则。
- [日报归档](reports/)按日期保存日报、分析、采集清单和代码差异。
