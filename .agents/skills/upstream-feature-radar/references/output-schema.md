# 分析输入与日报

`capture.json` 由采集脚本生成。每个仓库包含 `listing_status` 和实际 PR 条目，列表失败也保留独立状态。每条 PR 带 source URL、正文、标签、合入时间、目标分支、SHA 及 diff 状态和相对路径；`available` 表示取得可读差异，若 GitHub 未返回文件总数则不能据此证明服务端字节级完整。

`analysis.json` 与 `capture.json` 搭配，每个采集到的 PR 有一条记录。下例中的值是格式示例。

```json
{
  "classification_version": 2,
  "performance_metrics_version": 1,
  "pr_applicability_schema": {
    "version": 2,
    "platform_values": ["通用", "NVIDIA-GPU", "AMD-GPU", "Huawei-NPU", "Google-TPU", "Intel-GPU", "CPU", "T-HEAD-PPU", "Cambricon-MLU", "MooreThreads-GPU", "待确认"]
  },
  "pr_status_schema": {
    "version": 4,
    "values": ["待评估", "评估中", "待适配", "适配中", "验证中", "待合入", "已合入", "已覆盖", "暂不追踪", "不适配", "暂缓追踪"],
    "model_families": ["DeepSeek", "Qwen", "GLM", "Kimi", "MiniMax"],
    "initial_rules": ["适配等级为「无需适配」或「无法适配（原实现）」默认暂不追踪", "涉及新增或修改算子、kernel 调优，或 Ascend 落地必须新增或修改算子时默认暂缓追踪", "非特性/性能默认暂不追踪", "纯模型侧且适用模型全部在关注系列之外时默认暂不追踪", "其他默认待评估，已有管理进度优先"]
  },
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
      "status": "待评估",
      "project_status_synced": "否",
      "status_reason": "属于关注范围，尚需核对目标基线覆盖和适配价值。",
      "status_updated_at": "2026-12-07T10:00:00+08:00",
      "owner": null,
      "adaptation_prs": [],
      "blockers": [],
      "status_history": [{
        "from": null,
        "to": "待评估",
        "at": "2026-12-07T10:00:00+08:00",
        "reason": "属于关注范围，尚需核对目标基线覆盖和适配价值。",
        "evidence": []
      }],
      "reason": "实现或测试体现的能力变化",
      "adaptation": {"grade": "中难度", "reason": "已有 NPU 路径，需对接元数据与量化 scale；具体模型组合待验证"},
      "feature_types": ["模型侧：模型接入 / 新模型/新变体"],
      "applicable_platforms": ["通用"],
      "applicable_models": ["Qwen / Qwen3"],
      "applicability_notes": {
        "platforms": "共享模型注册逻辑未绑定设备厂商，完整执行仍依赖已有后端。",
        "models": "仅表示本次模型接入范围，不表示同族全部checkpoint和配置已验证。"
      },
      "applicability_evidence": [{"label": "适用范围依据", "url": "https://github.com/vllm-project/vllm/pull/1/files"}],
      "performance": {
        "grade": "无直接收益",
        "summary": "新增模型支持，尚无速度对照。",
        "metrics": {
          "ttft": "未报告首 Token 延迟。",
          "tpot": "未报告每 Token 延迟。",
          "tps_per_device": "未报告每卡输出吞吐。",
          "memory": "未报告显存或宿主机内存对照。"
        },
        "assessment": "模型接入，尚无吞吐或延迟对照。",
        "ascend_assessment": "先接通目标模型，再测试 TTFT、TPOT 与吞吐。",
        "evidence": [{"label": "上游说明", "url": "https://github.com/vllm-project/vllm/pull/1"}]
      },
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

`category` 可用值见 [分类规则](classification.md)，三个评估字段可用值见 [评估规则](ascend-assessment.md)。`prs[].reason` 为必填的 PR 简述，用简短中文说明实际变更及关键范围，供特性表、特性优化表和看板「PR 明细」共用。`features` 仅用于 `feature` 类别。可选字段 `scope_notes` 为字符串列表，记录已知覆盖限制或需要跟踪的分支。输出由脚本校验覆盖和分类，默认写入同目录 `report.md`，显示基线、统计、特性评估、特性优化、排除项和待复核项。需从缺失数据中补齐的结论须记录实际来源。

日报可以额外记录 `baseline.report_timezone`、`cutoff_utc_exclusive`、`ascend_main_sha`、`ascend_main_commit_time`、`paired_vllm_sha` 和 `paired_vllm_commit_time`。企业或用户指定环境也可在基线说明中写明实际依赖。完成 Git 祖先关系核对后，可在相应的 vLLM 特性 PR 上记录布尔字段 `paired_vllm_contains_merge_commit`。等价实现的支持结论继续在特性评估中记录。

## 适配记录

`prs[].adaptation_record` 是非空字符串组成的列表，显示在看板 PR 详情末尾默认折叠的「适配记录」。普通条目按顺序显示在 `[计划]` 下，字段内直接写步骤。以下规则用于拟定计划。

- 「低难度」「中难度」「高难度」填写初步适配步骤。写清目标模块或入口、要接通或替换的逻辑、先决条件和首轮验收场景。暂缓追踪的可适配项可记录恢复工作后的起步步骤。
- 「无需适配」「无法适配（原实现）」默认暂不追踪，不参与适配优先级评分；如需保留验证说明，填写已有路径或所需配套版本、最小测试输入或配置，以及预期结果或对照指标。
- 其余 PR 省略字段或使用空列表。旧归档缺少此字段时，展开后为空。

使用原 PR 的差异和目标基线证据拟定计划。已有 `features[].next_step` 可复用为验证步骤，同时补齐 PR 级的接入条件和验收标准。

[刷新状态](refresh-status.md)时在原列表末尾追加 `[状态刷新] <带时区的时间> 待评估 → 已覆盖 · Ascend <短 SHA> · vLLM <短 SHA> · <验证程度与原因>`。该前缀专用于实际变更。即使没有计划，也要保留这条记录。看板按同一时间关联 `status_history` 中的复核证据。补跑或修改计划时保留所有已有变更。

## 每个 PR 的适用范围与追踪状态

新报告对**全部采集 PR**填写以下字段，包括修复、维护、重构、移除和待复核项，不能只覆盖特性及性能 PR。`category` 继续描述变更性质；这些字段补充功能主题、原实现适用范围与追踪决策。

| 字段 | 格式与口径 |
| --- | --- |
| `feature_types` | 1～2 项非空、去重的分类标签，格式及算子字段见 [三侧特性分类](feature-taxonomy.md)。工程维护使用相应功能主题或「框架侧：工程与构建 / CI/测试」等标签。 |
| `applicable_platforms` | 非空、去重字符串列表，可多选。按原 PR 实际修改的代码路径、设备门控和库依赖填写，不把 Ascend 移植建议当作原生适用平台。 |
| `applicable_models` | 非空、去重字符串列表。采用「系列 / 具体模型」两级路径，例如 `Qwen / Qwen3`、`Qwen / Qwen3-30B-A3B`。只确认系列时填 `Qwen` 等系列名。`通用`、`待确认` 为独立取值。 |
| `applicability_notes` | 对象，`platforms` 与 `models` 均为非空文本，记录架构、后端、dtype、shape、checkpoint、模式和排除条件。 |
| `applicability_evidence` | 非空证据列表，每项含 `label` 和 HTTPS `url`。优先引用合入 SHA 固定的 diff/源码；必要时补充 PR Files、测试及官方资料，原始证据保留在采集记录和 diff 缓存。 |
| `status` | 新状态契约 v4 取待评估、评估中、待适配、适配中、验证中、待合入、已合入、已覆盖、暂缓追踪、暂不追踪、不适配，按 [适配工作流](adaptation-workflow.md) 初始化并持续管理。 |
| `project_status_synced` | 字符串「是」或「否」。生成日报和同步闭环时依据本地组织快照填写，默认「否」，快照中有该 PR 的闭环或撤销记录时为「是」。 |

平台标签统一为**无空格的「厂商-硬件类型」**，保留品牌规范大小写，GPU、NPU、TPU、CPU、PPU、MLU 等硬件缩写全部大写：

| 取值 | 范围 |
| --- | --- |
| `通用` | 改动逻辑未绑定特定计算厂商；不表示所有平台已有等价实现或完整服务验证。 |
| `NVIDIA-GPU` | NVIDIA GPU。 |
| `AMD-GPU` | AMD GPU，包括 PR 涉及的 ROCm/HIP 路径。 |
| `Huawei-NPU` | 华为 Ascend NPU；Ascend 是产品品牌，平台标签使用厂商 Huawei。 |
| `Google-TPU` | Google TPU。 |
| `Intel-GPU` | Intel GPU，包括对应的 PyTorch XPU 后端；不能将所有含 XPU 名称的设备都推断为 Intel。 |
| `CPU` | CPU 执行路径；GPU/NPU 程序含 host 逻辑不自动增加 CPU 标签。 |
| `T-HEAD-PPU` | 阿里平头哥 PPU，SAIL 可保留在后端、工具链或适用范围说明中。 |
| `Cambricon-MLU` | 寒武纪 MLU。 |
| `MooreThreads-GPU` | 摩尔线程 GPU，标签内不留空格；MUSA 是其统一架构与编程平台，保留在实现说明中。 |
| `待确认` | 缺少足以确定平台的证据，在说明中记录缺口。 |

新增厂商或硬件类型时先确认官方名称，再同时扩展 `pr_applicability_schema.platform_values` 与脚本平台枚举；不把 CUDA、ROCm、SAIL、MUSA 直接当作厂商。算子 `operator_implementations.target` 仍可写实际工具链/后端与设备，不强制替换源码标识、URL 或库名称。

「通用」模型表示共享实现没有限定具体模型，不把测试或 benchmark 示例当作适用模型穷举。模型专用代码按上游命名记录系列及可确认的具体模型，统一系列大小写和同一模型的写法。系列级条目及版本范围在 `applicability_notes.models` 保留已知边界。共享算子按其实际通用性判断，不能因只用某个模型验证就限缩适用范围。CI、文档、构建等也按其针对的设备和模型记录；这些标签不改变维护类 `category`。

状态表示适配决策、进度及结果。新条目先根据算子改动、kernel 调优及 Ascend 落地所需算子改动判断是否暂缓追踪，其余按类别和模型范围初始化。完整状态定义、初始化规则、管理字段及迁移要求见 [适配工作流](adaptation-workflow.md)。v2 至 v4 每个 PR 另填 `status_reason`、`status_updated_at`、`owner`、`adaptation_prs`、`blockers`、`status_history`，实际填写真实管理动作时间。复跑保留已有管理进度。

顶层同时写入 `pr_applicability_schema.version: 2` 和 `pr_status_schema.version: 4`，记录平台枚举、模型范围定义及状态初始化规则。适用范围 v1 的旧归档继续接受原有平面模型标签。可沿用现有归档中的 `scope`、`general_platform`、`general_models`、`platform_naming`、`pure_model_side`、`model_scope` 等说明字段。

生成脚本在出现任一适用范围/状态字段或上述任一契约时，要求两份版本契约及全部 PR 元数据完整，校验平台枚举、分类、范围证据及对应版本状态。v2 和 v3 校验状态、管理字段、历史一致性及完成状态证据。v1 继续按旧三状态及其优先规则兼容归档。更早完全没有这些扩展的旧归档也继续兼容。新报告完整填写这些字段。`status` 默认保存于 `analysis.json`，现有 Markdown 表格及统计继续按 PR 分类生成。

## 适配优先级

新报告在 `analysis.json` 保存 `adaptation_priority_schema` 和每条 PR 的 `adaptation_priority`，字段、评分证据与运行方式见 [适配优先级评分](adaptation-priority.md)。旧归档可省略此扩展。

版本 6 的 `points` 保留三项 10 分制原始分值，`penalty` 按 PR 的 `performance.grade` 记录扣分值（无直接收益、负收益为 7，其余为 0）。`score` 保存加权后减去扣分的最终总分。`adaptation_priority_schema` 保存 `min_score`（−7）、`max_score`（10）、`weights` 和 `pr_performance_penalties`。

评估完成后运行评分脚本，同时生成 `performance_score_schema.version: 1` 及 `grade_scores` 映射。两个数值分别写入 `prs[].performance.score` 和 `prs[].adaptation_priority.score`，供看板排序。性能评分覆盖新增特性和特性优化 PR，待验证时写 `null`。适配优先级 v6 要求所有「待评估」条目均为 `eligible`，具有数值分数（含 0 和负数）及正整数排名。 [性能提升评分](performance-assessment.md#性能提升评分)

## 特性 PR 分级汇总

每个 `feature` 类 PR 必须包含 PR 级 `adaptation` 对象，字段为 `grade` 和非空 `reason`。`grade` 可用「低难度」「中难度」「高难度」「待复核」，以及不列入适配难度分级的「无需适配」「无法适配（原实现）」；后两者默认追踪状态为「暂不追踪」，不参与适配优先级评分。分级口径见 [Ascend 评估规则](ascend-assessment.md)。`reason` 简述完整能力的主要改造点、已有等价能力范围、镜像/芯片限制或证据缺口。非特性 PR 不参与此表；同一 PR 有多个特性时合并为一行并说明混合能力范围。

Markdown 默认以独立的「特性 PR 适配分级汇总」章节输出按等级排列的表格及 PR 数量。「PR 简述」列同时显示 PR 链接和 `prs[].reason`，「特性」列显示具体特性名称。`analysis.json` 保留 `prs[].features` 的完整字段与证据。可选布尔字段 `show_feature_details` 默认 `false`，设为 `true` 时在 Markdown 展开「特性与 Ascend 评估」，并将汇总表置于其末尾。

### 特性类型与性能评估扩展

新报告在顶层填写 `classification_version: 2` 和 `performance_metrics_version: 1`，全部 PR 填写 `feature_types` 及上述适用范围/状态元数据。每个新增特性及特性优化 PR 还须填写 `adaptation` 和 `performance`。算子侧条目均另填 `operator_implementations`。两张汇总表均展示「特性类型」「适配等级」「主要依据与边界」「性能提升评估」，算子语言/DSL 及平台附在对应算子侧分类后。历史归档无 `performance_metrics_version` 时沿用原有性能格式。

```json
{
  "feature_types": [
    "模型侧：草稿模型与输出头 / MTP head",
    "框架侧：投机推理 / MTP"
  ],
  "performance": {
    "grade": "中收益",
    "qualifier": "首 Token 延迟",
    "summary": "同条件 TTFT p50 下降 12%。每卡 TPS 持平，其余指标待测。",
    "metrics": {
      "ttft": [{
        "baseline": 100, "current": 88, "unit": "ms",
        "source": "上游实测",
        "scenario": "p50，Qwen3-8B，单卡 B200，并发 32，4K 输入/512 输出，同版本开关对照",
        "evidence": [{"label": "TTFT 对照", "url": "https://example.com/benchmark#ttft"}]
      }],
      "tpot": "未测量 TPOT。",
      "tps_per_device": [{
        "improvement_pct": 0,
        "source": "上游实测",
        "scenario": "每卡输出 tok/s，Qwen3-8B，单卡 B200，并发 32，4K 输入/512 输出，同版本开关对照",
        "evidence": [{"label": "吞吐对照", "url": "https://example.com/benchmark#throughput"}]
      }],
      "memory": "测量了单卡峰值，但只有改动后的值。"
    },
    "fallback": [{
      "result": "上游 B200 同负载下改动后单卡峰值显存为 24 GiB，基线值未提供。",
      "evidence": [{"label": "显存记录", "url": "https://example.com/benchmark#memory"}]
    }],
    "assessment": "上游同配置开关对照，收益主要体现在首 Token 延迟。",
    "ascend_assessment": "在目标环境复测四项指标，核对同一前置路径是否生效。",
    "evidence": [{"label": "上游基准测试", "url": "https://example.com/benchmark"}]
  }
}
```

- `feature_types` 为 1～2 项字符串列表，第一项为主分类，第二项为次分类。每项使用「框架侧：一级分类 / 二级分类」「模型侧：一级分类 / 二级分类」或「算子侧：一级分类 / 二级分类」，完整范围与判断边界见 [三侧特性分类](feature-taxonomy.md)。模型侧 Attention、算子侧 Attention计算的二级直接写具体 Attention 类别，例如 `DSA、KDA`；后端、阶段和数据格式另行说明。
- 具体模型名保留在特性名称/说明。具体模型仅转发已有 argmax、增加 LoRA 映射、接通 FlashInfer/AITER 等已有能力时只标模型侧。上例的双标签适用于同时修改模型 MTP head 和框架通用 MTP 执行流程的情况。只有本 PR 实际新增或修改计算实现才归算子侧。
- `operator_implementations` 仅用于算子侧 PR，必须为非空列表，每项含非空 `language`、`target`、`scope` 和非空 `evidence` 链接列表。分别表示实际修改的实现语言/DSL、目标平台、对应计算逻辑及代码依据。生成器将语言/平台附在对应算子侧分类后并保留代码链接，`scope` 留在结构化数据中；非算子侧不填写或填空列表，也不显示语言注释。不能从 Python 包装层推断底层语言；未改动的既有 kernel 不作为本 PR 新增语言证据。
- `performance.metrics` 包含且仅包含 `ttft`、`tpot`、`tps_per_device`、`memory` 四项。每项填写一组有证据的对照，或用非空文本写明未测、缺少可比对照或不适用的原因。
- 对照项保留 `source`（`上游实测` 或 `目标环境实测`）、非空 `scenario` 和非空 `evidence`。填 `baseline`、`current` 和 `unit` 时，生成器按指标计算改善率。TPS 对照填每卡每秒 Token 数，单位 `tok/s/卡`。只有来源直接给出百分比时填 `improvement_pct`，用数值 `12` 表示 +12% 改善，用 `-12` 表示 12% 退化。旧值须大于零，源数据须可比。
- `performance.fallback` 为可选列表。四项缺少可比百分比时，按可得证据填写带原始单位的绝对量、差值或计数。每项包含 `result` 和非空 `evidence`。也可用此字段保留已知的单侧测量或其他主要指标。
- 综合四项指标与补充量化后填写 `performance.grade` 和非空 `performance.summary`。`grade` 可用「高收益」「中收益」「低收益」「收益混合」「负收益」「待验证」「无直接收益」，阈值和证据要求见 [性能收益分级](performance-assessment.md)。`summary` 概括定档依据及主要代价，可选 `qualifier` 限定受益范围。
- 汇总表按四项指标、补充量化、分级结论的顺序展示及附上来源。`assessment`、`ascend_assessment` 和完整证据保留在 JSON。旧归档未填分级字段时兼容原长文本，同份启用四项评估的报告须为所有相关 PR 填写四项。
- `performance.assessment` 为非空文本，说明性能影响机制、吞吐/TTFT/TPOT/E2E/内存等受益指标及证据等级。数值保留模型、硬件、并发、输入范围、对照路径及旧版本/单次/模拟权重等限制。缺少对照时不计算提升率；准确率或功能测试通过不作为性能收益。退化与内存、启动、通信代价一并记录；跨 PR 的接入收益单独限定归属。
- `performance.ascend_assessment` 为非空文本，说明收益能否沿用及目标环境的最小验证，不替代原有适配结论。上游 SGLang NPU 实测也不能标成目标 vLLM-Ascend 环境实测。
- `performance.evidence` 为非空来源链接列表，格式与特性证据相同。优先使用归档 PR 正文中的 benchmark 及固定实现，未提供性能数据时引用实现并注明机制推断或无直接收益。指标采集、兼容性与新模型接入允许明确写「无直接加速」或「性能待测」。

算子侧字段示例（放在对应 PR 记录内）：

```json
{
  "feature_types": [
    "框架侧：长序列 / Ulysses/SP",
    "算子侧：数据搬运与缓存 / QKV打包"
  ],
  "operator_implementations": [{
    "language": "C++（CPU）",
    "target": "Intel CPU",
    "scope": "destination-major QKV打包，使用 ATen parallel_for 与 memcpy",
    "evidence": [{"label": "打包实现", "url": "https://github.com/sgl-project/sglang/pull/36153/files"}]
  }]
}
```

## 特性优化 PR 评估

新报告默认对 `category: performance` 的全部条目填写 `feature_types`、`adaptation`、`performance` 字段，算子侧另填 `operator_implementations`；字段与分级口径同上。`features` 仍仅属于 `feature` 类别，特性优化 PR 不因此变成新增特性。

扩展后的性能表每个 PR 一行，展示「特性优化 PR、PR 简述、特性类型、适配等级、主要依据与边界、性能提升评估」。「PR 简述」使用 `prs[].reason`。语言/DSL 附在算子侧分类后。性能评估与新增特性使用同一套四项量化、补充证据和综合分级口径，表尾汇总适配等级与收益等级。适配难度按本报告基线估算改造成本，尚未核对目标路径或配套提交包含性时注明范围。

同一报告的特性优化条目应全部评估，避免部分行缺少分类、适配或收益分级。未启用 `classification_version: 2` 的旧归档未填扩展字段时，使用「PR、分类、PR 简述」表格。新报告不能省略特性优化条目的评估。

## 更换基线的独立重评

指定最新代码或其他环境重评时，保留原报告，独立固定本次 Ascend/配套 vLLM SHA。可在 `analysis.json` 指定非空 `report_title`，以及 `baseline.assessment_mode`、`baseline.baseline_observed_at_utc`，明确统计日期与评估日期不同。复用采集证据时，`capture.json` 的 `diff_path` 可相对引用原归档，但须校验文件完整性并说明复用来源。

可选 `baseline_comparison` 为列表，覆盖全部特性 PR，每项包含 `repo`、`number`、`old_grade`、`new_grade`；`new_grade` 必须与当前 PR 的 `adaptation.grade` 一致。生成器只在「相对原报告的分级变化」表中列出等级变化项。逐 PR 可保留 `previous_baseline_assessment` 记录原支持状态、接入判断与分级，便于复核。无此字段时按普通日报生成。
