# 分析输入与日报

`capture.json` 由采集脚本生成。每个仓库包含 `listing_status` 和实际 PR 条目，列表失败也保留独立状态。每条 PR 带 source URL、正文、标签、合入时间、目标分支、SHA 及 diff 状态和相对路径；`available` 表示取得可读差异，若 GitHub 未返回文件总数则不能据此证明服务端字节级完整。

`analysis.json` 与 `capture.json` 搭配，每个采集到的 PR 有一条记录。下例中的值是格式示例。

```json
{
  "baseline": {
    "description": "vLLM-Ascend 版本和 SHA，配套 vLLM 版本和 SHA，已知芯片与运行时，未知项",
    "evidence": [{"label": "目标发布说明", "url": "https://github.com/vllm-project/vllm-ascend/releases"}]
  },
  "highlights": ["最值得关注的等价支持、接入机会和主要阻塞"],
  "prs": [
    {
      "repo": "vllm-project/vllm",
      "number": 1,
      "category": "feature",
      "reason": "实现或测试体现的能力变化",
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
