# 上游特性雷达

这个仓库提供 Codex Skill `$upstream-feature-radar`，用于跟踪 vLLM、SGLang 等推理社区已合入的 PR，筛选新增能力，并评估它们在 vLLM-Ascend 中是否已有支持、能否随上游版本接入，或需要单独适配。

## 快速开始

在这个项目的 Codex 会话中输入下面的提示词。

```text
用 $upstream-feature-radar 分析昨天 vLLM 和 SGLang 的合入情况，
筛选新增特性，并评估它们在 vLLM-Ascend 中的适用性。
```

默认按北京时间统计昨天整日的合入记录，也可以指定日期区间和其他 GitHub 仓库。若要评估具体部署，请提供 vLLM-Ascend 与配套 vLLM 版本、Ascend 芯片型号及软件栈版本。环境未指定时，Skill 使用报告生成时 GitHub 标为 Latest 的 vLLM-Ascend 正式版和配套 vLLM 做静态评估。

采集脚本需要 Python 3.9 或更新版本，并能访问 GitHub。[完整使用说明](docs/upstream-feature-radar.md)包含命令行采集、历史补跑和重新生成日报的方法。

## 日报内容

日报根据代码差异区分新增特性、性能改进、修复及维护。每项特性评估包含目标基线、支持状态、接入判断、关键证据和建议验证动作。静态分析、已有测试证据和目标环境实测分别标注。

| 日期 | 日报 | 结构化分析 |
| --- | --- | --- |
| 2026-12-03 | [合入与 Ascend 适用性日报](reports/2026-12-03/report.md) | [analysis.json](reports/2026-12-03/analysis.json) |
| 2026-12-02 | [合入与 Ascend 适用性日报](reports/2026-12-02/report.md) | [analysis.json](reports/2026-12-02/analysis.json) |
| 2026-12-01 | [合入与 Ascend 适用性日报](reports/2026-12-01/report.md) | [analysis.json](reports/2026-12-01/analysis.json) |
| 2026-11-30 | [合入与 Ascend 适用性日报](reports/2026-11-30/report.md) | [analysis.json](reports/2026-11-30/analysis.json) |

## 仓库结构

- [Skill 入口](.agents/skills/upstream-feature-radar/SKILL.md)包含执行步骤，并指向 PR 分类、Ascend 评估及报告格式规则。
- [日报归档](reports/)按日期保存日报、分析、采集清单和代码差异。
