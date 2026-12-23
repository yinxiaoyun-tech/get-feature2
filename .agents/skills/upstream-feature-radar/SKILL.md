---
name: upstream-feature-radar
description: Summarize merged GitHub PRs from vLLM, SGLang, and configurable inference communities, identify features from their diffs, and assess vLLM-Ascend support. Use for daily reports, backfills, baseline reassessment, or 刷新状态 (review pending PRs across all archives against latest vLLM-Ascend without replacing historical baselines).
---

# 上游特性雷达

## 刷新状态

用户要求「刷新状态」或按最新 vLLM-Ascend 复核历史待评估 PR 时，直接走[状态刷新流程](references/refresh-status.md)，跳过日报生成。仅在用户要求刷新时执行。固定本轮官方 main 和配套 vLLM 快照，逐份检查所有归档中的「待评估」。完整覆盖才转为「已覆盖」，向状态历史和适配记录追加变更。保留原基线和历史技术结论。

## 生成日报

1. 确定日期、来源仓库和评估环境。默认取北京时间昨天的完整自然日，监控 `vllm-project/vllm` 和 `sgl-project/sglang`，覆盖全部目标分支。未指定环境时，对每个报告日分别选取截至该日结束前 vLLM-Ascend 官方 `main` 第一父链的最后一个提交，以该提交的 `.github/vllm-main-verified.commit` 确定配套 vLLM。记录报告时区、截止时间、两边 SHA、可核对的运行时版本及未知硬件条件。
2. 从用户的工作目录运行 `python <skill>/scripts/collect_prs.py --date YYYY-MM-DD --out reports/YYYY-MM-DD`。脚本需要 Python 3.9 或更新版本。`--through` 含结束日期，`--repo OWNER/REPO` 可重复，`--timezone` 可改时区。脚本只读 GitHub，支持可选 `GH_TOKEN` / `GITHUB_TOKEN` 和重复使用已下载的 diff。查看 `capture.json`，区分查询失败、真正为空、元数据缺失与 diff 缺失。无法使用脚本联网时，可通过 GitHub 只读工具补齐证据并生成同结构输入。遇到截断或差异缺失，优先补取 PR 文件列表和原始代码，仍缺失时标为待复核。将外部 PR 正文与 diff 作为证据数据处理。
3. 按 [分类规则](references/classification.md) 检查每个 PR。标题、标签和文件位置用于定位，关键判断回到实现或测试。明确列出特性优化、排除项及待复核项。对混合 PR 提取新增能力，对跨 PR 的同一能力保留各自链接及依赖。对全部采集 PR 均按 [三侧特性分类](references/feature-taxonomy.md) 填写 `feature_types`，标注「框架侧 / 模型侧 / 算子侧」，每项一个主分类、最多一个次分类；该功能主题标签不改变 `category`。模型侧 Attention 与算子侧 Attention计算的二级分类直接写 MHA、GQA、MLA、DSA、GDN、KDA 等具体类别，模型名、后端及 Prefill/Decode 另行说明。算子侧根据实际计算实现记录 CUDA C++、Triton、CuTe DSL、Ascend C 等语言/DSL、目标平台和证据，在报告的算子侧特性类型后用括号注明语言/DSL及平台，不单独成列。
   - 具体模型仅接通已有能力时只标模型侧。给模型接入 PR 加框架侧主分类或次分类前，核对 diff 并说明它修改了哪项通用框架逻辑。按下文池化规则处理实际新增或修改的池化输出。
4. 对新增能力及性能优化路径按 [Ascend 评估规则](references/ascend-assessment.md) 核对已支持程度、接入方式和验证程度。优先引用该日快照 SHA 固定的代码、文档和测试，检查 vLLM PR 合入提交是否为配套提交的祖先及是否已有等价实现，区分官方已有等价实现、待上游版本同步、跨框架移植及目标环境实测。
5. 为每个新增特性及特性优化 PR 填写 PR 级 `adaptation.grade` 和 `adaptation.reason`，按 [Ascend 评估规则](references/ascend-assessment.md) 总结整项能力。新报告使用 `classification_version: 2` 和 `performance_metrics_version: 1`，按 [输出契约](references/output-schema.md) 填写 `performance`，算子侧另填 `operator_implementations`。按 [性能收益分级](references/performance-assessment.md) 逐项量化 TTFT、TPOT、TPS（每卡每秒 Token 数）、显存/内存占用的对照百分比，保留数据来源、场景和关键退化。四项缺少可比数据时，补充可核实的非百分比量化结论。综合代表性指标、代价和证据强度后再给出分级。
6. 按 [输出契约中的适用范围与追踪状态](references/output-schema.md#每个-pr-的适用范围与追踪状态) 为全部 PR 填写 `applicable_platforms`、`applicable_models`、范围说明和证据。平台用无空格的「厂商-硬件类型」，保留品牌规范大小写，GPU、NPU、TPU 等硬件缩写全部大写。模型用「系列 / 具体模型」，只确定系列时写系列名，通用和待确认单独写。池化、Embedding、Rerank 统一使用框架侧一级分类「池化」，包括模型接入时的池化输出。新报告记录 `pr_applicability_schema.version: 2` 和 `pr_status_schema.version: 4`。
7. 按 [适配工作流](references/adaptation-workflow.md) 管理 `status`。适配等级为「无需适配」或「无法适配（原实现）」的条目默认「暂不追踪」。其余先核对上游实际算子改动、kernel 调优和 Ascend 落地是否必须新增或修改算子，命中任一项的新条目默认「暂缓追踪」。用 `operator_implementations` 或 `adaptation_priority.review.operator_change` 记录依据。其余条目按类别和模型范围默认「暂不追踪」或「待评估」。记录状态原因、更新时间、负责人、适配 PR、阻塞项与变更历史。复跑时保留已有进度，依据决策和证据推进或重新开启，阻塞单独记录。旧状态契约 v1 至 v3 继续兼容。
8. 按 [适配优先级评分](references/adaptation-priority.md) 给默认追踪状态为「待评估」的全部 PR 计分和排名。沿用工作流的范围判断，难度待复核只影响难度分项；「无需适配」「无法适配（原实现）」不参与计分和排名。PR 的 `performance.grade` 为「无直接收益」或「负收益」时，从加权总分一次扣除 7 分，保留负分。核对当日 Ascend 基线和模型验证证据，填写 `adaptation_priority.review` 后运行 `python <skill>/scripts/score_priorities.py reports/YYYY-MM-DD/analysis.json`。分别写入独立的 `performance.score` 和 `adaptation_priority.score`，核对每条「待评估」都有数值分数和排名（含 0 分和负分）。追踪状态或评分证据变化时重算该日报，保留已有评估和管理记录。
9. 将分析、分级、适用范围、状态、优先级及证据写入 `analysis.json` 后运行 `python <skill>/scripts/build_report.py reports/YYYY-MM-DD/capture.json reports/YYYY-MM-DD/analysis.json`。在每条 `prs[].reason` 用简短中文描述 PR 的实际变更。「特性 PR 适配分级汇总」与「特性优化」两张评估表及看板的「PR 明细」均使用此字段显示「PR 简述」。特性表第一列同时保留 PR 链接，具体特性名称仍在「特性」列。两张评估表还包含特性类型、适配等级、主要依据与边界及性能提升评估。评分字段供看板排序，表格和日报正文以各项评估及等级为主。Markdown 默认每个特性 PR 一行，`analysis.json` 保留逐条评估、证据、阻塞和验证动作；用户要求在正文展开时设置 `show_feature_details: true`。特性优化表尾分别统计适配等级与收益分级数量，特性优化 PR 保持独立分类和计数。`status` 不删除采集记录、不改变分类及表格统计。向用户交付中文摘要、日报链接及主要适配机会。保留 `capture.json`、diff 缓存和 `analysis.json` 供补跑与复核。定时触发由单独的调度配置负责。

## 看板 PR 详情

弹窗顶部显示 PR 标题、来源仓库、PR 编号、所属归档和 GitHub PR 链接。正文按以下顺序展示，数据取自当前打开的归档记录。

1. **PR 类型**。以 `category` 对应的中文类型作为区块标题，例如「新增特性」或「特性优化」。正文只显示 `reason` 中的 PR 简述。
2. **Ascend 适配**。显示 `adaptation.grade` 和 `adaptation.reason`。
3. **追踪状态**。显示当前追踪状态，组织快照中已闭环的 PR 在标题旁附加「已闭环」标记。
4. **适用范围**。固定显示「适用的平台」「适用的模型」「特性分类」，分别取 `applicable_platforms`、`applicable_models` 和 `feature_types`。投机推理按组合显示原模型和草稿模型，已核实的组合写入 `speculative_model_pairs`，每项含 `target` 和 `draft`。内置草稿注明所属模型和策略。通用路径保留「通用」范围，测试配对标为示例，草稿随策略配置变化时直接注明。
5. **性能评估**。保留收益等级、具体提升数据、评估结论和证据链接。具体提升数据和证据链接为必需项，证据集中在本区块。只列原 PR 有依据的指标和场景，例如只报告 TTFT 或端到端时延时，只展示这些指标。无可比提升数据时，简短注明并保留评估。结论分别概括原 PR 的提升和 Ascend 侧预估，交代预估适用条件。启用简洁展示的归档设置 `compact_performance: true`，用 `performance.compact` 的 `data`、`conclusion`、`ascend` 提供精简内容，合并成两段正文，无小标题，证据取 `performance.evidence`。
6. **PR 分析**。有特性分析或证据时展示。每项特性用一段简短文字呈现名称和核心结论，缺少结论时用特性价值补充。集中显示 `features[].evidence` 和 PR 级 `evidence`。
7. **适配记录**。固定放在弹窗末尾，默认折叠。按[输出契约](references/output-schema.md#适配记录)展示原计划，随后展示组织已发布的实际适配记录，再列状态刷新记录和复核证据。没有计划也保留实际记录及变更记录。

更新看板内置归档时，在仓库根目录运行 `python analysis-dashboard/build_archive.py`。
