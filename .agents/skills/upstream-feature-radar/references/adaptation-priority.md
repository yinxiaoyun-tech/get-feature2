# 适配优先级评分

以当日报告的 vLLM-Ascend 基线评估每条 PR。先核对资格，再为候选评分。资格和分数写入 `prs[].adaptation_priority`，追踪进度仍由 `status` 管理。

## 候选资格

1. 追踪状态为「已覆盖」时，将 PR 标为 `excluded`。重算时清除其旧适配优先级分数和排名，保留评分证据与独立的性能提升评分。
2. 类别仅限新增特性 `feature` 和特性优化 `performance`。
3. 核对 diff 的主次分类和完整实现。涉及新增或修改算子、kernel 特化或分块调优，或在 Ascend 落地必须新增/修改算子时，整条 PR 排除。仅调用已有算子、透传参数或调整框架调度可参与。若算子改动未体现在既有分类中，用 `review.operator_change` 写明 `reason` 和 `evidence`。
4. `applicable_models` 中至少一项属于 DeepSeek、Qwen、GLM、Kimi、MiniMax、Step 系列，或为「通用」。按标准化系列名匹配，Step 系列的 StepFun 模型使用 `Step / 具体型号`。共享实现是否通用按实际路径判断，框架侧分类和上游测试模型都不能替代适用范围证据。仅有范围外型号且无未知范围时排除。未命中系列或通用，且范围含「待确认」时待复核。
5. 上游改动可在 NPU 路径执行或可跨设备运行时，目标基线已有等价能力与仅随配套 vLLM 升版即可取得完整能力均可判为「无需适配」。升版场景须确认无需修改 vLLM-Ascend 源码、单独补丁或补齐运行时依赖。「无法适配（原实现）」从排序中排除，Ascend 的独立等价路径记在技术评估里。适配难度待复核时暂缓评分。评分复查如发现原难度未覆盖完整落地成本，在 `review.difficulty` 保存复核后的 `grade`、`reason` 和 `evidence`。原修改的 NPU 兼容性有新证据时，先更新 `adaptation.grade`，再重算评分。
6. 性能收益以 `review.performance.grade` 为准，未填写复核时读取 `performance.grade`。有上游正收益的候选须完成 Ascend 适用性复核后才计分。评为「无直接收益」或「负收益」时标为 `excluded`。通过其他资格筛选且性能收益评为「待验证」或「收益混合」的 PR 继续待评估，优先级记为 `pending`，保留现有追踪状态。只有 Ascend 侧评为「高收益」「中收益」或「低收益」且符合前述条件的候选参与计分和排名。保留独立的性能提升评分。

## 分数与排名

三项均为 10 分制，总分也为 10 分制。总分按 `适配难度 × 0.60 + 性能收益 × 0.25 + 模型验证规模 × 0.15` 计算，最多保留两位小数。按加权总分降序排列，同分并列，后续名次跳过并列占用的名次。

| 评分项 | 权重 | 分值 | 证据要求 |
| --- | ---: | --- | --- |
| 适配难度 | 0.60 | 无需适配 10，低 7，中 4，高 1 | 有难度复核时使用 `review.difficulty.grade`。`adaptation.grade` 为「无法适配（原实现）」时直接按该结论排除。 |
| 性能收益 | 0.25 | 高 10，中 6，低 3 | 阈值沿用 [性能收益分级](performance-assessment.md)。按 Ascend 基线核对收益机制和对照。优先使用目标实测，能映射到目标相同瓶颈的有效上游对照可作为预估，注明指标、平台和适用条件。 |
| 模型验证规模 | 0.15 | 0～10 | 按下表为受影响路径的真实模型验证计分。 |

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

- `adaptation_priority_schema` 由脚本写入，版本为 4，包含范围、`excluded_statuses`、`excluded_performance_grades`、`pending_performance_grades`、`max_score`、`weights`、`small_model_validation_tiers`、其他分值与状态计数。
- 每条 `adaptation_priority` 含 `state` 和 `reason`。`eligible` 有 `difficulty_grade`、`performance_grade`、三项 10 分制原始 `points`、加权 `score` 和 `rank`。`pending` 和 `excluded` 无分数或排名。
- 在 `adaptation_priority.review` 写入评分证据。`small_model_validation` 字段含 `model`、`total_parameters_b`、`result` 和 `evidence`，旧版既有记录可直接重算。已有上游正收益的候选必须填 `performance`，其中 `grade`、`reason` 和 `evidence` 说明该收益对 Ascend 的可用性。其他候选如有额外性能证据也可填写。`evidence` 使用输出契约的 `label` 和 HTTPS `url` 格式。
- 填完证据后运行 `python <skill>/scripts/score_priorities.py reports/YYYY-MM-DD/analysis.json`。PR 转入或退出「已覆盖」时，重新运行脚本更新整份报告的资格、分数和排名。脚本同时写入 [性能提升评分](performance-assessment.md#性能提升评分)。两项评分分别排序，适配优先级的性能加分仍按目标 Ascend 基线可取得的增量登记。复跑保留已有 `review` 和性能证据。
