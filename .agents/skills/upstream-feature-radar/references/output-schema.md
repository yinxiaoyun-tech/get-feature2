# 分析输入与日报

`capture.json` 由采集脚本生成。每个仓库包含 `listing_status` 和实际 PR 条目，列表失败也保留独立状态。每条 PR 带 source URL、正文、标签、合入时间、目标分支、SHA 及 diff 状态和相对路径；`available` 表示取得可读差异，若 GitHub 未返回文件总数则不能据此证明服务端字节级完整。

`analysis.json` 与 `capture.json` 搭配，每个采集到的 PR 有一条记录。下例中的值是格式示例。

```json
{
  "baseline": {
    "description": "报告日 vLLM-Ascend main SHA，配套 vLLM SHA，已知芯片与运行时，未知项",
    "evidence": [{"label": "Ascend 仓库", "url": "https://github.com/vllm-project/vllm-ascend"}]
  },
  "highlights": ["最值得关注的等价支持、接入机会和主要阻塞"],
  "prs": [
    {
      "repo": "vllm-project/vllm",
      "number": 1,
      "category": "feature",
      "reason": "实现或测试体现的能力变化",
      "adaptation": {"grade": "中难度", "reason": "已有 NPU 路径，需对接元数据与量化 scale；具体模型组合待验证"},
      "features": [{
        "name": "特性名称",
        "value": "用户能新增什么能力",
        "support": "未发现支持",
        "integration": "随上游版本接入",
        "verification": "静态分析",
        "assessment": "使用场景、版本范围、相关实现和判断",
        "blocker": "具体依赖或未知项",
        "next_step": "一个可以验证判断的动作",
        "evidence": [{"label": "关键实现", "url": "https://github.com/vllm-project/vllm/pull/1/files"}]
      }]
    }
  ]
}
```

`category` 可用值见 [分类规则](classification.md)，三个评估字段可用值见 [评估规则](ascend-assessment.md)。`features` 仅用于 `feature` 类别。可选字段 `scope_notes` 为字符串列表，记录已知覆盖限制或需要跟踪的分支。输出由脚本校验覆盖和分类，默认写入同目录 `report.md`，显示基线、统计、特性评估、性能增强、排除项和待复核项。需从缺失数据中补齐的结论须记录实际来源。

日报可以额外记录 `baseline.report_timezone`、`cutoff_utc_exclusive`、`ascend_main_sha`、`ascend_main_commit_time`、`paired_vllm_sha` 和 `paired_vllm_commit_time`。企业或用户指定环境也可在基线说明中写明实际依赖。完成 Git 祖先关系核对后，可在相应的 vLLM 特性 PR 上记录布尔字段 `paired_vllm_contains_merge_commit`。等价实现的支持结论继续在特性评估中记录。

## 特性 PR 分级汇总

每个 `feature` 类 PR 必须包含 PR 级 `adaptation` 对象，字段为 `grade` 和非空 `reason`。`grade` 可用「无需适配」「低难度」「中难度」「高难度」「无法适配（原实现）」「待复核」。分级口径见 [Ascend 评估规则](ascend-assessment.md)。`reason` 简述完整能力的主要改造点、已有等价能力范围、镜像/芯片限制或证据缺口。非特性 PR 不参与此表；同一 PR 有多个特性时合并为一行并说明混合能力范围。生成脚本在「特性与 Ascend 评估」末尾输出按等级排列的汇总表及 PR 数量，重新生成日报会保留这一部分。

## 更换基线的独立重评

指定最新代码或其他环境重评时，保留原报告，独立固定本次 Ascend/配套 vLLM SHA。可在 `analysis.json` 指定非空 `report_title`，以及 `baseline.assessment_mode`、`baseline.baseline_observed_at_utc`，明确统计日期与评估日期不同。复用采集证据时，`capture.json` 的 `diff_path` 可相对引用原归档，但须校验文件完整性并说明复用来源。

可选 `baseline_comparison` 为列表，覆盖全部特性 PR，每项包含 `repo`、`number`、`old_grade`、`new_grade`；`new_grade` 必须与当前 PR 的 `adaptation.grade` 一致。生成器只在「相对原报告的分级变化」表中列出等级变化项。逐 PR 可保留 `previous_baseline_assessment` 记录原支持状态、接入判断与分级，便于复核。无此字段时按普通日报生成。
