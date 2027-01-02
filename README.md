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

## 适配优先级评分

日报为默认追踪状态为「待评估」的 PR 计算适配优先级，用于看板排序和筛选。评分不改变追踪状态、状态历史和技术结论。

**计分范围**

- 当前为「待评估」的 PR 全部计分并排名，包括 0 分和负分；进入评估中、待适配、适配中、验证中或待合入后，默认范围仍属「待评估」的条目继续计分。
- 已覆盖、已合入、暂缓追踪、暂不追踪和不适配的条目不计分、不排名，保留原有评估和证据。
- 默认状态按追踪范围判断：适配等级为「无需适配」或「无法适配（原实现）」的暂不追踪，涉及算子实现改动的暂缓追踪，类别不是新增特性或特性优化的暂不追踪，纯模型侧且模型都在关注系列（DeepSeek、Qwen、GLM、Kimi、MiniMax）之外的暂不追踪，其余为「待评估」。

**评分项**

三项均为 10 分制，按权重加权后减去扣分，最多保留两位小数。总分 = 适配难度 × 0.60 + 性能收益 × 0.25 + 模型验证规模 × 0.15 − 扣分，范围 −7 至 10。

| 评分项 | 权重 | 分值 |
| --- | ---: | --- |
| 适配难度 | 0.60 | 低难度 7，中难度 4，高难度 1，待复核 0 |
| 性能收益 | 0.25 | 高收益 10，中收益 6，低收益 3，待验证、收益混合、无直接收益或负收益 0 |
| 模型验证规模 | 0.15 | 验证模型总参数量 ≤150B 为 10，>150B 且 ≤750B 为 7，>750B 且 ≤1T 为 3，>1T 或无可核实验证为 0 |

- 适配难度以当日 Ascend 基线下有依据的复核结论为准；原实现无法适配时保留该结论。
- 性能收益按 Ascend 侧复核等级计分；没有复核时计 0 分，上游自身的收益等级和性能提升评分单独保留。
- 模型验证规模按通过功能或性能验证、覆盖受影响路径的完整模型总参数量计档。测试代码、合成形状、验证计划或参数量不可核实均计 0 分。
- 适配等级为「无需适配」或「无法适配（原实现）」的 PR 默认「暂不追踪」，不参与适配优先级评分和排名。

**排名与重算**

按总分降序排列，同分并列，后续名次跳过并列占用的名次。追踪状态或评分证据变化时重算该日报，已有的复核记录保留。

示例：2026-12-13 日报中的 vLLM #68878，难度「中难度」4 分、性能 0 分、模型验证 0 分，加权 2.4 分；PR 性能为「无直接收益」，扣 7 分后为 −4.6 分，仍参与排名。

完整规则见[适配优先级评分](.agents/skills/upstream-feature-radar/references/adaptation-priority.md)。

## 日报内容

日报根据代码差异区分新增特性、性能改进、修复及维护。正文默认按 PR 汇总特性及适配分级，逐条评估、证据和建议验证动作保存在 `analysis.json`。

| 日期 | 日报 | 结构化分析 |
| --- | --- | --- |
| 2027-01-02 | [合入与 Ascend 适用性日报](reports/2027-01-02/report.md) | [analysis.json](reports/2027-01-02/analysis.json) |
| 2027-01-01 | [合入与 Ascend 适用性日报](reports/2027-01-01/report.md) | [analysis.json](reports/2027-01-01/analysis.json) |
| 2026-12-31 | [合入与 Ascend 适用性日报](reports/2026-12-31/report.md) | [analysis.json](reports/2026-12-31/analysis.json) |
| 2026-12-30 | [合入与 Ascend 适用性日报](reports/2026-12-30/report.md) | [analysis.json](reports/2026-12-30/analysis.json) |
| 2026-12-29 | [合入与 Ascend 适用性日报](reports/2026-12-29/report.md) | [analysis.json](reports/2026-12-29/analysis.json) |
| 2026-12-28 | [合入与 Ascend 适用性日报](reports/2026-12-28/report.md) | [analysis.json](reports/2026-12-28/analysis.json) |
| 2026-12-27 | [合入与 Ascend 适用性日报](reports/2026-12-27/report.md) | [analysis.json](reports/2026-12-27/analysis.json) |
| 2026-12-26 | [合入与 Ascend 适用性日报](reports/2026-12-26/report.md) | [analysis.json](reports/2026-12-26/analysis.json) |
| 2026-12-25 | [合入与 Ascend 适用性日报](reports/2026-12-25/report.md) | [analysis.json](reports/2026-12-25/analysis.json) |
| 2026-12-24 | [合入与 Ascend 适用性日报](reports/2026-12-24/report.md) | [analysis.json](reports/2026-12-24/analysis.json) |
| 2026-12-23 | [合入与 Ascend 适用性日报](reports/2026-12-23/report.md) | [analysis.json](reports/2026-12-23/analysis.json) |
| 2026-12-22 | [合入与 Ascend 适用性日报](reports/2026-12-22/report.md) | [analysis.json](reports/2026-12-22/analysis.json) |
| 2026-12-21 | [合入与 Ascend 适用性日报](reports/2026-12-21/report.md) | [analysis.json](reports/2026-12-21/analysis.json) |
| 2026-12-20 | [合入与 Ascend 适用性日报](reports/2026-12-20/report.md) | [analysis.json](reports/2026-12-20/analysis.json) |
| 2026-12-19 | [合入与 Ascend 适用性日报](reports/2026-12-19/report.md) | [analysis.json](reports/2026-12-19/analysis.json) |
| 2026-12-18 | [合入与 Ascend 适用性日报](reports/2026-12-18/report.md) | [analysis.json](reports/2026-12-18/analysis.json) |
| 2026-12-17 | [合入与 Ascend 适用性日报](reports/2026-12-17/report.md) | [analysis.json](reports/2026-12-17/analysis.json) |
| 2026-12-16 | [合入与 Ascend 适用性日报](reports/2026-12-16/report.md) | [analysis.json](reports/2026-12-16/analysis.json) |
| 2026-12-15 | [合入与 Ascend 适用性日报](reports/2026-12-15/report.md) | [analysis.json](reports/2026-12-15/analysis.json) |
| 2026-12-14 | [合入与 Ascend 适用性日报](reports/2026-12-14/report.md) | [analysis.json](reports/2026-12-14/analysis.json) |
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
- [适配请求发送](.agents/skills/adaptation-send/SKILL.md)与[适配结果接受](.agents/skills/adaptation-accept/SKILL.md)分别负责推送选定 PR 和接收回执、闭环状态。
- [追踪数据](tracking/)保存立项记录、闭环和实际适配记录两份快照，以及两个 Skill 共用的协议与批次状态机 `tracking/lib`。运行 `python .agents/skills/adaptation-accept/scripts/accept.py sync` 后刷新[本地看板](analysis-dashboard/README.md)，同时同步已发布的技术处理过程；组织 Project `Status` 原样作为看板追踪状态（包括「评估中」「验证中」「待合入」「待前置」「不在本项目修改」「待进一步分析」，兼容旧值「暂缓追踪」）；仅 `created` 回执、尚无实际适配记录的任务先显示「评估中」。实际适配记录快照覆盖全部已追踪 Issue，无有效正文时 `markdown` 为空但仍携带 Status。闭环状态区分「已闭环」「适配中」「未闭环」；未被撤销、尚未进入闭环快照的 `created`/`existing` 回执任务兜底显示「适配中」。
- [日报归档](reports/)按日期保存日报、分析、采集清单和代码差异。
