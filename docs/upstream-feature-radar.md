# 上游特性雷达使用说明

`$upstream-feature-radar` 跟踪 vLLM、SGLang 等推理社区已合入的 PR，找出新增能力，并判断这些能力在指定的 vLLM-Ascend 环境中是否可用、可以随上游版本接入，或需要单独适配。日报正文默认按 PR 汇总特性与适配分级，逐条评估的来源、判断依据、阻塞点和建议验证动作保存在 `analysis.json`。

## 调用方式

在当前项目的 Codex 会话中使用下面的提示词。

```text
用 $upstream-feature-radar 分析昨天 vLLM 和 SGLang 的合入情况，
筛选特性 PR，并评估这些特性在 vLLM-Ascend 中是否可用。
```

默认统计北京时间昨天的完整自然日，按 GitHub 的实际合入时间 `merged_at` 归属日期。采集范围包括 `vllm-project/vllm` 和 `sgl-project/sglang` 的所有目标分支。可以指定日期或日期区间，也可以提供其他 GitHub 仓库。

每份日报默认使用统计日结束前官方 vLLM-Ascend `main` 上的最后一个提交。配套 vLLM SHA 从同一个 Ascend 提交的 `.github/vllm-main-verified.commit` 读取。补跑历史日期时重建当日快照，日期区间按日评估。若报告用于具体部署，也可以指定目标 tag 或 commit、配套 vLLM 版本、Ascend 芯片、CANN、PyTorch 和 torch_npu。

## 刷新状态

```text
用 $upstream-feature-radar 刷新状态，复核所有报告中待评估的 PR。
```

刷新时统一使用官方 vLLM-Ascend 最新 `main` 和该提交指定的配套 vLLM。逐项核实原 PR 的完整能力是否已经能在 Ascend 路径上使用。完整覆盖的条目改为「已覆盖」，在看板「适配记录」中追加时间、状态变化、复核快照、原因和证据。部分覆盖或证据不足时保留「待评估」。

这项操作保留各日报的原基线、适配等级和技术评估。只想查看候选变化时，在请求中加上「仅预览，不写入」。日常生成日报不会自动触发刷新。详见[刷新流程](../.agents/skills/upstream-feature-radar/references/refresh-status.md)。

## 采集与分类

采集脚本把本地自然日转换为 UTC 时间窗口，分页查询已合入 PR，并补充目标分支、合入 SHA 和代码 diff。条目按仓库和 PR 编号去重。当搜索结果超限或 GitHub 标记结果不完整时，脚本拆分时间区间重新查询。

Codex 阅读实现和测试，依据实际能力变化进行分类。标题和标签用于定位改动。例如，新增推理路径、首次支持某设备或新增运行指标属于特性。修复原有行为归为修复，纯文档、测试、CI、依赖和配置默认值调整归为维护。只改进吞吐、时延或内存消耗的 PR 在日报中单列为特性优化。混合 PR 按它实际新增的能力纳入，证据不足的条目标为待复核。日报按 PR 统计，一个特性 PR 可包含多项能力。[完整分类规则](../.agents/skills/upstream-feature-radar/references/classification.md)

## Ascend 评估

对 vLLM PR，先用提交祖先关系核对当日配套 vLLM 是否包含该 PR，并检查 Ascend 是否已有等价补丁，再追踪模型、worker、attention、量化、通信或图执行路径。对 SGLang PR，在当日 Ascend 和配套 vLLM 源码中查找等价能力，再分析跨框架接入所需的接口、算子、数据布局和硬件条件。

| 日报字段 | 怎样使用 |
| --- | --- |
| 支持状态 | 在本次基线内区分已支持、部分支持、未发现支持和无法确认。阅读「未发现支持」时，结合证据链接和检查范围判断。 |
| 接入判断 | 判断是使用已有能力、随上游版本接入、进行小范围适配或较大改造，还是受基线或证据限制。 |
| 验证程度 | 区分静态分析、已有测试证据和目标环境实测。上游 GPU CI 或 SGLang NPU 结果可作为移植线索。 |

以 2026 年 12 月 4 日的日报为例，报告从当天的 Ascend `main` 快照确认 HiSparse 已有独立实现，并记录对应的后端、主机内存池和算子。代码证据链接固定到该日快照，便于复查。[日报示例](../reports/2026-12-04/report.md) · [Ascend 评估规则](../.agents/skills/upstream-feature-radar/references/ascend-assessment.md)

适配等级为「无需适配」或「无法适配（原实现）」的 PR 默认追踪状态为「暂不追踪」，不参与适配优先级评分。

## 本地文件与复查

每次运行将结果保存到对应的 `reports/YYYY-MM-DD/` 目录。

| 文件 | 用途 |
| --- | --- |
| `report.md` | 阅读采集范围、分类统计、适配优先项和逐项结论。 |
| `analysis.json` | 查看或复用分类、适配判断、证据和目标基线等结构化数据。 |
| `capture.json` | 核对合入时间、目标分支、SHA、查询状态及 diff 路径。 |
| `diffs/` | 复核 PR 的实际代码变化。对同一输出目录补跑时可复用已有缓存。 |

复查时先看日报的查询状态和差异数量。查询完成且合入数为零表示该统计窗口内未找到合入记录。遇到列表部分完成、查询失败或 diff 缺失时，从 `capture.json` 定位相应仓库和 PR，补跑采集或补充证据，再更新分析。更换 Ascend 评估基线时可以沿用原采集结果，重新评估并生成报告。

## 命令行采集与生成报告

以下命令在 PowerShell 的项目根目录运行。采集脚本需要 Python 3.9+ 和 GitHub 访问权限，支持通过环境变量 `GH_TOKEN` 或 `GITHUB_TOKEN` 使用 GitHub API。

```powershell
python .\.agents\skills\upstream-feature-radar\scripts\collect_prs.py --date 2026-12-04 --out .\reports\2026-12-04
```

`--through` 指定包含在内的结束日期，`--timezone` 指定统计时区。提供 `--repo OWNER/REPO` 会使用指定的仓库列表，可重复传入多个仓库。

采集完成后，由 Codex 按规则分析并写入 `analysis.json`。已有分析结果时，可以单独重新生成日报。生成脚本会校验采集清单与分析条目是否逐条对应，以及特性的评估字段是否齐全。

```powershell
python .\.agents\skills\upstream-feature-radar\scripts\build_report.py .\reports\2026-12-04\capture.json .\reports\2026-12-04\analysis.json
```

本地工作流的入口和结构化格式见 [SKILL.md](../.agents/skills/upstream-feature-radar/SKILL.md) 与[输出字段说明](../.agents/skills/upstream-feature-radar/references/output-schema.md)。每日自动运行由独立的调度配置触发。
