# 适配优先级评分

先按[适配工作流](adaptation-workflow.md#初始状态与持续更新)确定追踪范围，再用报告当日的 vLLM-Ascend 基线评估各分项。评分写入 `prs[].adaptation_priority`，不改变 `status`、状态历史或技术结论。

## 计分范围

- 默认追踪状态为「待评估」的 PR 全部计分并排名，包括难度待复核、模型范围待确认、仅涉及关注系列之外模型的框架改动，以及缺少正向性能收益的条目。类别、算子改动、模型范围由工作流统一判断，评分阶段不再独立筛选。适配等级为「无需适配」或「无法适配（原实现）」的 PR 默认「暂不追踪」，不参与计分和排名。
- 已有管理决定优先。当前为「待评估」的条目（含重新开启）一律计分。进入评估中、待适配、适配中、验证中或待合入后，默认属于待评估范围的条目继续计分。已覆盖、已合入、不适配、暂缓追踪和暂不追踪清除分数与排名，保留证据。
- 使用 `build_report.default_pr_status` 和归档的 `pr_status_schema` 判断默认范围。不要按历史首条状态猜测，也不要为了评分改写追踪状态。发现算子改动时按工作流记录实现或 `review.operator_change` 证据。

## 分数与排名

三项均为 10 分制。最终总分 = `适配难度 × 0.60 + 性能收益 × 0.25 + 模型验证规模 × 0.15 − 扣分`，最多保留两位小数。按最终总分降序排列，同分并列，后续名次跳过并列占用的名次。

**总分扣分规则**：读取 PR 原始性能等级 `prs[].performance.grade`。「无直接收益」或「负收益」在加权后一次扣 7 分，其余等级扣 0 分。扣分不乘权重，不按 0 分截断。仅 Ascend 复核为上述等级时不触发扣分。原始等级与复核等级同时命中也只扣一次。加权分为 4.2 的「无直接收益」PR 最终得 −2.8 分。

| 评分项 | 权重 | 分值 | 证据要求 |
| --- | ---: | --- | --- |
| 适配难度 | 0.60 | 低 7，中 4，高 1，待复核 0 | 优先使用有依据的 `review.difficulty.grade`。复核难度为「无需适配」或「无法适配（原实现）」时排除计分和排名。 |
| 性能收益 | 0.25 | 高 10，中 6，低 3，待验证、收益混合、无直接收益或负收益 0 | 按 [性能收益分级](performance-assessment.md) 核实目标增量。优先使用目标实测，能映射到相同瓶颈的有效上游对照可作为预估，注明指标、平台和适用条件。 |
| 模型验证规模 | 0.15 | 0～10 | 按下表为受影响路径的真实模型验证计分。 |

性能分项优先采用 `review.performance.grade`。上游为正收益但尚未复核 Ascend 适用性时，适配评分按「待验证」计 0 分，保留独立的上游等级和 `performance.score`。其他未复核项沿用原性能等级。零分表示该分项不加分，保留具体原因。总分为 0 或负数也必须排名。

### 模型验证规模

| 验证模型的总参数量 | 分值 |
| --- | ---: |
| ≤150B | 10 |
| >150B 且 ≤750B | 7 |
| >750B 且 ≤1T | 3 |
| >1T 或无可核实的验证 | 0 |

- 以通过功能或性能验证、且覆盖适用模型的受影响路径的最小模型配置计一次。模型专用 PR 须验证实际受影响的变体或等价路径。组合验证需要主模型和独立草稿模型时，计入两者总参数量，同一权重在多卡上的副本只计一次。
- 以完整模型的参数量计档，1T 等于 1000B。包括 MoE 的全部专家，以及验证配置所需的视觉、Engram、n-gram embedding 和 MTP 等组件。每 token 激活参数、模型名标称大小、量化后显存和单卡分片大小均不能直接用于计档。拆分的组件参数要核对覆盖范围，避免重复计入。参数量证据靠近档位边界时，以可核实的更精确数值为准。
- 记录模型名、总参数量、平台、配置和结果。功能验证可以来自上游或目标环境。测试代码、合成形状、启动命令、验证计划或未知参数量均计 0 分。

### 分档参考模型

截至 2026-12-09，按各系列最近两条公开版本线取代表型号。同一版本线的后续检查点合并记录。参数规模仅用于校准分档，对单条 PR 仍以实际验证的模型为准。

| 系列 | 近期两条版本线及公开参数量 |
| --- | --- |
| DeepSeek | V4.1-Flash 公开规格为 552B 主干和 196B Engram，合计约 748B。1017 属 V4.1 的后续更新。上一条 V4 版本线的 Flash 为 284B、Pro 为 1.6T。 [V4.1 模型卡](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash) · [1017 更新](https://api-docs.deepseek.com/updates/) · [V4 模型卡](https://huggingface.co/deepseek-ai/DeepSeek-V4-Flash) |
| Qwen | Qwen4-35B-A3B 完整权重约 57B，含约 20B n-gram embedding 和 2B MTP。Qwen3.8-27B 完整权重约 28B，Qwen3.8-Flash-Next 约 180B。 [Qwen4 模型卡](https://huggingface.co/Qwen/Qwen4-35B-A3B) · [Qwen3.8-27B](https://huggingface.co/Qwen/Qwen3.8-27B) · [Qwen3.8-Flash-Next](https://huggingface.co/Qwen/Qwen3.8-Flash-Next) |
| GLM | GLM-5.4 据 Bedrock 为约 750B 规模。上一条 GLM-5.3 版本线含约 753B 的标准版和 320B 的 Flash。 [GLM-5.4](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-zai-glm-5-4.html) · [GLM-5.3](https://huggingface.co/zai-org/GLM-5.3) · [GLM-5.3-Flash](https://huggingface.co/zai-org/GLM-5.3-Flash) |
| Kimi | K3.1 Pro 和 K3 均为约 2.8T。 [K3.1 Pro 模型卡](https://huggingface.co/moonshotai/Kimi-K3.1-Pro) · [K3 模型卡](https://huggingface.co/moonshotai/Kimi-K3) |
| MiniMax | M4 为 2.74T。上一代 M3 及其 M3.1-Flash 均约 428B。 [M4 发布说明](https://www.minimax.io/blog/m4) · [M3 模型卡](https://huggingface.co/MiniMaxAI/MiniMax-M3) · [M3.1-Flash 模型卡](https://huggingface.co/MiniMaxAI/MiniMax-M3.1-Flash) |

按完整权重计，Qwen4-35B-A3B 约 57B，落在 150B 以内。MiniMax-M3.1-Flash 约 428B，落在 150B～750B。DeepSeek-V4.1-Flash 的主干与 Engram 合计约 748B，模型仓库另标有约 763B 的权重规模。临近 750B 时，按该次测试所需组件核对，无法确定所属档位时计 0 分。Kimi K3.1 Pro 和 MiniMax M4 超过 1T，其实测仍可用作功能与性能证据。 [DeepSeek-V4.1-Flash 模型卡](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash)

## 数据与执行

- 脚本写入 `adaptation_priority_schema.version: 6`，记录默认追踪状态、模型范围、排除状态、权重、各档分值、扣分表 `pr_performance_penalties`、分数范围（−7 至 10）及计数。每条 `adaptation_priority` 含 `state` 和 `reason`。计分项以 `eligible` 保存难度、收益等级、三项 `points`、扣分 `penalty`、最终 `score` 和当日报告内的 `rank`。其余为 `excluded`，不写分数和排名。旧版 `pending` 仅用于兼容，重算后计数为 0。
- 在 `adaptation_priority.review` 记录证据。难度和性能复核分别用 `difficulty` 和 `performance`，包含 `grade`、`reason` 和 `evidence`。模型验证用 `small_model_validation`，包含 `model`、`total_parameters_b`、`result` 和 `evidence`。证据链接使用 `label` 和 HTTPS `url`。缺乏验证时省略对应复核，禁止编造证据。
- 运行 `python <skill>/scripts/score_priorities.py reports/YYYY-MM-DD/analysis.json`。追踪状态或评分证据变化时重算该日报，保留已有复核记录。独立的[性能提升评分](performance-assessment.md#性能提升评分)继续按上游等级换算。批量重算后运行 `python analysis-dashboard/build_archive.py` 更新看板。
