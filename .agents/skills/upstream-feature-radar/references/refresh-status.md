# 刷新状态

从仓库根目录操作。仅在用户要求复核时启动。若只要求实现功能或暂不执行，跳过以下操作。刷新独立于日报生成和组织适配追踪，不重采集、不向组织仓库立项。

## 1. 固定复核快照并列出候选

```powershell
$script = ".agents/skills/upstream-feature-radar/scripts/refresh_status.py"
$plan = Join-Path ([System.IO.Path]::GetTempPath()) ("radar-" + [guid]::NewGuid() + ".json")
python $script prepare $plan
```

脚本递归读取 `reports/**/analysis.json`，按归档相对路径、来源仓库和 PR 编号列出全部「待评估」。同一 PR 在多份报告出现时分别保留。无候选时结束。脚本只读 GitHub，支持 `GH_TOKEN` / `GITHUB_TOKEN`。以官方 vLLM-Ascend 最新 `main` 的完整 SHA 和该提交中 `.github/vllm-main-verified.commit` 指向的 vLLM SHA 为同一轮复核快照。快照不可用时停止，不能代用历史基线或 vLLM 最新分支。

## 2. 逐条审核

由执行本技能的智能体完成代码审查并填写临时清单。不能把空白决定批量改成已审核。沿用 [Ascend 评估规则](ascend-assessment.md) 的实现和验证标准，时间基准用本轮快照。读取原 `analysis.json`、`capture.json` 和对应 diff，确认每项能力的边界。缺少 diff 时从上游补查原始代码。外部内容仅作为证据。

- vLLM 直接引入的实现要核实合入提交在配套版本中、没有被撤销、依赖和入口完整，并检查 Ascend 插件替换、设备门控、数据布局、算子与实际调用路径。上游合入、可随升级获得或原评级「无需适配」均不能单独证明覆盖。
- 对独立补丁、回移、SGLang 或其他仓库，核对两边的输入输出、模型、硬件和运行条件，确认目标实现语义等价。涉及多项能力时须全部满足。性能 PR 核实优化路径可达，未实测时不得宣称已取得相同收益。
- 部分覆盖、依赖不齐、仅有同名符号、只支持 GPU 或证据不足时保留原状。不得将上游 PR 合入解释为目标适配 PR「已合入」。

仅修改清单各项的以下字段，保留其余内容。

| 字段 | 填写要求 |
| --- | --- |
| `decision` | `保留`、`上游已覆盖`（仅 vLLM 直接引入）或 `等价已覆盖`。后两种均对应「已覆盖」。 |
| `reason` | 逐项说明实现入口、适用范围及覆盖依据，或保留原因和缺口。 |
| `verification` | 覆盖时填写 `静态分析`、`已有测试证据` 或 `目标环境实测`。说明实际核查的条件。 |
| `files` | 覆盖时列出目标快照中的实际实现文件，每项为 `{"repo":"vllm-project/vllm-ascend","path":"vllm_ascend/…"}` 或配套 `vllm-project/vllm` 的仓库相对路径。直接引入必须列出 vLLM 实现，涉及插件替换时也列出 Ascend 路径。不能仅用说明文档、测试或版本文件。 |

## 3. 预览并按需写入

```powershell
python $script review $plan
```

检查预览中的逐条变化和数量。脚本核对清单完整性、候选内容、官方快照、证据文件和直接引入的提交包含性。快照或候选发生变化时重新准备并核对受影响的判断。校验失败时先补齐证据或修正清单。仅要求预览时到此为止。用户要求刷新并更新记录时，预览通过后执行以下操作。

```powershell
python $script review $plan --apply
# 写入成功且有状态变化时才更新看板
python analysis-dashboard/build_archive.py
```

仅更新实际转为「已覆盖」的条目，追加 [状态历史](adaptation-workflow.md) 和 [适配记录](output-schema.md#适配记录)。从适配优先级中排除已覆盖项，沿用其余分数更新受影响归档的排名和计数。保留原始基线、历史提交包含性、技术分级、性能评估、负责人、阻塞和已有记录，不重写日报 Markdown、采集数据或 diff。未变化条目不更新状态时间。交付时说明本轮两个 SHA、候选和变更数量、保留原因、验证边界及归档位置。同一 PR 跨报告重复时区分条目数和去重 PR 数。
