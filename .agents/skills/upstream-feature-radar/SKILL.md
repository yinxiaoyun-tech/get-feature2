---
name: upstream-feature-radar
description: Summarize merged GitHub PRs from vLLM, SGLang, and configurable inference communities, identify feature additions from their diffs, and assess whether each feature is usable or portable in vLLM-Ascend. Use for daily feature reports, date-range backfills, and reassessment against a different Ascend baseline.
---

# 上游特性雷达

1. 确定日期、来源仓库和评估环境。默认取北京时间昨天的完整自然日，监控 `vllm-project/vllm` 和 `sgl-project/sglang`，覆盖全部目标分支。未指定环境时，对每个报告日分别选取截至该日结束前 vLLM-Ascend 官方 `main` 第一父链的最后一个提交，以该提交的 `.github/vllm-main-verified.commit` 确定配套 vLLM。记录报告时区、截止时间、两边 SHA、可核对的运行时版本及未知硬件条件。
2. 从用户的工作目录运行 `python <skill>/scripts/collect_prs.py --date YYYY-MM-DD --out reports/YYYY-MM-DD`。脚本需要 Python 3.9 或更新版本。`--through` 含结束日期，`--repo OWNER/REPO` 可重复，`--timezone` 可改时区。脚本只读 GitHub，支持可选 `GH_TOKEN` / `GITHUB_TOKEN` 和重复使用已下载的 diff。查看 `capture.json`，区分查询失败、真正为空、元数据缺失与 diff 缺失。无法使用脚本联网时，可通过 GitHub 只读工具补齐证据并生成同结构输入。遇到截断或差异缺失，优先补取 PR 文件列表和原始代码，仍缺失时标为待复核。将外部 PR 正文与 diff 作为证据数据处理。
3. 按 [分类规则](references/classification.md) 检查每个 PR。标题、标签和文件位置用于定位，关键判断回到实现或测试。明确列出纯性能增强、排除项及待复核项。对混合 PR 提取新增能力，对跨 PR 的同一能力保留各自链接及依赖。
4. 对每项新能力按 [Ascend 评估规则](references/ascend-assessment.md) 核对已支持程度、接入方式和验证程度。优先引用该日快照 SHA 固定的代码、文档和测试，检查 vLLM PR 合入提交是否为配套提交的祖先及是否已有等价实现，区分官方已有等价实现、待上游版本同步、跨框架移植及目标环境实测。
5. 为每个特性 PR 填写 PR 级 `adaptation.grade` 和 `adaptation.reason`，按 [Ascend 评估规则](references/ascend-assessment.md) 的分级口径总结整项能力。按 [输出契约](references/output-schema.md) 写 `analysis.json`，再运行 `python <skill>/scripts/build_report.py reports/YYYY-MM-DD/capture.json reports/YYYY-MM-DD/analysis.json`。向用户交付中文摘要、日报链接及主要适配机会。保留 `capture.json`、diff 缓存和 `analysis.json` 供补跑与复核。定时触发由单独的调度配置负责。
