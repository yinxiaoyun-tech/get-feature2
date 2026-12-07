# 上游推理特性日报 · 2026-12-02

统计时区为 `Asia/Shanghai`。GitHub 合入时间窗口为 `[2026-12-01T16:00:00Z, 2026-12-02T16:00:00Z)`（UTC）。

以北京时间 2026-12-02 结束前 vLLM-Ascend 官方 `main` 第一父链的最后一个提交为基线。Ascend SHA 为 `b55f6b05f3313d2c5c54ab01df2d7e11632ceee7`（北京时间 22:54:59），按该快照的 `.github/vllm-main-verified.commit` 固定 vLLM `c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15`。快照依赖 PyTorch 2.10.0、torch_npu 2.10.0.post7、Transformers 5.19.0，910B 默认 Dockerfile 的 CANN 镜像为 `9.3.0_20261128161700-910b-ubuntu22.04-py3.12`。模型指南的专用镜像在相关条目单独标明。用户硬件未知，结论来自固定源码、文档和现有测试代码的静态复核。

[当日 vLLM-Ascend main 提交](<https://github.com/vllm-project/vllm-ascend/commit/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)、[当日 CI 固定的配套 vLLM](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/.github/vllm-main-verified.commit>)、[配套 vLLM 提交](<https://github.com/vllm-project/vllm/commit/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15>)、[当日 Ascend 运行依赖](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/requirements.txt>)、[当日 910B 默认 Dockerfile](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/Dockerfile>)、[vLLM-Ascend 官方版本策略](<https://docs.vllm.ai/projects/ascend/en/latest/community/versioning_policy.html>)

- vLLM 83 个 PR 全部合入 main。SGLang 124 个 PR 包括 main 122 个、sglang-miles 2 个。两个仓库均按北京时间上下半天核对 GitHub 计数。
- 全部 207 个 PR 已覆盖。113 项使用 GitHub PR diff，93 项用官方 Git 历史对首父提交的差异补充，SGLang #54629 的合入提交与首父提交的树相同。捕获清单记录差异来源和合入 SHA。
- 统计口径计入新增运行模式、设备支持、前端与工程能力。仅改进现有路径的性能单列；仅更新 recipe、文档或测试归为维护。
- 配套提交祖先核对覆盖 31 个 vLLM 特性和性能增强 PR，其中 0 项原合入提交已进入当日配套 vLLM。等价实现依据各自的固定源码和部署条件评估。
- 复用归档的 GitHub 合入清单和 diff，并以本地官方 Git 历史重新核对 Ascend 日终第一父链和配套提交。采集脚本本次无法联网刷新。
- 性能证据和目标环境分开记录。上游同条件对照、诊断测试、历史数据或模拟负载按各自限制分级；本次未在用户的 vLLM-Ascend 环境执行基准。

| 仓库 | 查询状态 | 合入 | 差异可读 | 元数据缺失 | 特性 | 性能增强 | 修复 | 维护 | 重构 | 移除 | 待复核 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `vllm-project/vllm` | 完成 | 83 | 83 | 0 | 19 | 12 | 31 | 17 | 4 | 0 | 0 |
| `sgl-project/sglang` | 完成 | 124 | 124 | 0 | 21 | 24 | 41 | 30 | 8 | 0 | 0 |

## 适配优先项

- Step-5 的 reasoning 和 tool parser 已在当日配套 vLLM 注册，Ascend 指南给出启用它们的 950DT 启动参数。Cohere /v2/embed 也已在配套代码注册。 [SGLang #54036](https://github.com/sgl-project/sglang/pull/54036) · [SGLang #48033](https://github.com/sgl-project/sglang/pull/48033)
- GLM-5.3-Flash 的 KPool 已具备 INT8/FP8 索引缓存，FP8 Lightning Indexer KV 明确不支持 offload。 [SGLang #53662](https://github.com/sgl-project/sglang/pull/53662)
- DeepSeek-V4.1-Flash 可参考 950DT Memcache DRAM KV Pool 路径。AscendStore 与 PCP 已可组合，SGLang Mooncake 外链的分片契约仍需单独适配。 [SGLang #53204](https://github.com/sgl-project/sglang/pull/53204) · [SGLang #53588](https://github.com/sgl-project/sglang/pull/53588)
- Responses min_tokens、CPU KV 保留租约和混合模型的细粒度命中尚未进入当日配套。Rust 原生 Messages 路由仍处于占位状态。 [vLLM #71191](https://github.com/vllm-project/vllm/pull/71191) · [vLLM #70151](https://github.com/vllm-project/vllm/pull/70151) · [vLLM #71032](https://github.com/vllm-project/vllm/pull/71032) · [vLLM #64998](https://github.com/vllm-project/vllm/pull/64998)
- SGLang Qwen3.8-Flash-Next 的 QSA 预填充按 TP 分摊。8×Ascend A3、TP8、16K 冷输入的 TTFT 降 21%，未重叠通信时间增加约 249 ms。vLLM-Ascend 目标路径仍待适配和复测。 [SGLang #52834](https://github.com/sgl-project/sglang/pull/52834)

## 特性与 Ascend 评估

### CPU KV 保留租约 · [vllm-project/vllm#70151](https://github.com/vllm-project/vllm/pull/70151)

请求可以用 cpu.retain/cpu.release 提示 CPU tier 尽力延迟淘汰指定 KV。

**未发现支持 · 小范围适配 · 静态分析**。当日上游 CPU manager 没有此次引入的保留租约。Ascend 采用原生 OffloadingConnector 和自身 CPU/NPU 复制后端，接入时需确认实际选用的 manager 以及租约处理路径。

- 依赖或阻塞。需要 ReqContext.kv_hints、租约到期与内存压力下的行为约定。
- 下一步。制造同一前缀的两次请求和内存挤压，测试续租、释放和逐出。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/70151/files>)、[Ascend 原生 KV 连接器](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/native/offloading_connector.py>)、[配套 CPU KV 管理器](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/v1/kv_offload/cpu/manager.py>)、[上游变更](<https://github.com/vllm-project/vllm/pull/70151>)、[Ascend 原生 CPU/NPU KV 卸载](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/native>)

### XPU NIXL 的 UCX ze_ipc 传输 · [vllm-project/vllm#60025](https://github.com/vllm-project/vllm/pull/60025)

Intel XPU 的 P/D NIXL KV 传输可使用 UCX Level Zero IPC。

**未发现支持 · 目标基线不可用 · 静态分析**。该传输依赖 Intel Level Zero IPC。当日 Ascend main 已有自己的 Mooncake 等 KV 传输路径。

- 依赖或阻塞。ze_ipc 及对应 UCX 构建针对 XPU。
- 下一步。在需要同类 P/D 时，用 Ascend Mooncake 验证同机到跨机的 KV 命中与回退。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/60025/files>)、[上游变更](<https://github.com/vllm-project/vllm/pull/60025>)、[Ascend P/D 传输](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/distributed/kv_transfer/kv_p2p/mooncake/connector.py>)

### CPU encoder 缓存事件 · [vllm-project/vllm#70932](https://github.com/vllm-project/vllm/pull/70932)

ECCPUConnector 在 CPU encoder 缓存就绪和逐出时发布 ECStored/ECRemoved。

**部分支持 · 小范围适配 · 静态分析**。当日 Ascend 有 AscendECCPUConnector 和独立的 ECMemcacheConnector。固定配套未合入此次 CPU EC 事件，现有缓存实现只提供接入基础。

- 依赖或阻塞。依赖上游 EC event stream #67030；异步保存失败不得先发布缓存命中。
- 下一步。验证一次成功写入、失败写入和 FIFO 逐出，观察三组事件。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/70932/files>)、[Ascend CPU EC connector](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/distributed/ec_transfer/ec_connector/cpu/connector.py>)、[上游变更](<https://github.com/vllm-project/vllm/pull/70932>)、[Ascend EC connector](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/distributed/ec_transfer/ec_memcache_connector.py>)

### Reflection Beam LoRA · [vllm-project/vllm#65764](https://github.com/vllm-project/vllm/pull/65764)

为 Reflection Beam 的 NVIDIA 和 ROCm 实现添加模型级 LoRA，调整绕过 adapter 的融合路径。

**部分支持 · 小范围适配 · 静态分析**。当日配套 vLLM 已注册 BeamForCausalLM，Ascend 有 Punica LoRA 后端。目标支持矩阵缺少该模型的部署条目，仍需确认 Beam NPU 基座和 LoRA 权重映射。

- 依赖或阻塞。核对 qkv/门控投影的权重映射、融合路径和模型在目标 NPU 上的可运行性。
- 下一步。先跑 Beam 基准 BF16，再比较加载与卸载一个 adapter 前后的 logits。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/65764/files>)、[配套 Beam 模型注册](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/model_executor/models/registry.py>)、[Ascend LoRA](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/lora>)、[上游变更](<https://github.com/vllm-project/vllm/pull/65764>)、[目标模型矩阵](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/docs/source/user_guide/support_matrix/supported_models.md>)

### Responses API 最小生成长度 · [vllm-project/vllm#71191](https://github.com/vllm-project/vllm/pull/71191)

Python /v1/responses 将 min_tokens 传入采样参数。

**未发现支持 · 随上游版本接入 · 静态分析**。改动集中在 Responses protocol 和参数转换。目标配套 vLLM 固定提交的协议未声明 min_tokens，可以随配套 vLLM 同步。

- 依赖或阻塞。需要同步协议字段和采样转换，核对 tokenizer 和 stop 行为。
- 下一步。用易早停请求分别验证 min_tokens=0 与 min_tokens>0，覆盖 streaming。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/71191/files>)、[上游变更](<https://github.com/vllm-project/vllm/pull/71191>)、[目标 Responses protocol](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/entrypoints/openai/responses/protocol.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### Rust 前端兼容 Messages API · [vllm-project/vllm#64998](https://github.com/vllm-project/vllm/pull/64998)

Rust 前端新增 /v1/messages 与 /v1/messages/count_tokens，支持流式和非流式。

**未发现支持 · 随上游版本接入 · 静态分析**。当日配套 Rust 原生入口将 /v1/messages 和 /v1/messages/count_tokens 路由接到 not_supported。本次 PR 的原生 lowering 与渲染需同步上游，再接入目标 NPU worker。

- 依赖或阻塞。需确认 Rust 前端和目标 NPU Python worker 的协议兼容。
- 下一步。用同一目标模型跑 count_tokens、普通消息和流式工具调用。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/64998/files>)、[Rust 路由与占位处理](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/rust/src/server/src/routes.rs>)、[上游变更](<https://github.com/vllm-project/vllm/pull/64998>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### PaddleOCR-VL 语言及视觉 LoRA · [vllm-project/vllm#70955](https://github.com/vllm-project/vllm/pull/70955)

增加 SupportsLoRA，并连接语言层、SigLIP 视觉塔和 mlp_AR projector 的 PEFT adapter。

**未发现支持 · 目标基线不可用 · 静态分析**。当日 Ascend main 的 PaddleOCR-VL 指南仍标明从 v0.30.0 开始停止支持。配套上游也尚未纳入此次的语言和视觉 LoRA 接口。

- 依赖或阻塞。需要选择仍支持基座模型的 Ascend 版本或维护独立适配，并提供目标 LoRA 测试。
- 下一步。在确有部署需求时，先选定维护中的基座路径，分别验证语言、视觉和 projector adapter。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/70955/files>)、[当日 PaddleOCR-VL 指南](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/docs/source/tutorials/models/PaddleOCR-VL.md>)、[上游变更](<https://github.com/vllm-project/vllm/pull/70955>)

### LLaVA-NeXT 设备端归一化 · [vllm-project/vllm#70615](https://github.com/vllm-project/vllm/pull/70615)

LLaVA-NeXT 与视频变体传入 uint8 像素，以模型端执行 mm_device_do_normalize。

**无法确认 · 小范围适配 · 静态分析**。共享 torch 算术可以验证能否经 NPU runner。需分别检查图像和视频张量输入、设备转移与数据类型。

- 依赖或阻塞。依赖通用设备归一化 #50411 及所用 LLaVA 模型路径。
- 下一步。在目标 NPU 比较开关两种像素张量、对数概率和视频输出。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/70615/files>)、[上游变更](<https://github.com/vllm-project/vllm/pull/70615>)、[Ascend Model Runner V2](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/worker/v2/model_runner.py>)

### AutoRound MXFP8 IPC 预处理权重 · [vllm-project/vllm#71237](https://github.com/vllm-project/vllm/pull/71237)

INC MXFP8 scheme 将选中 kernel 的预处理权重能力接通 vLLM preload。

**未发现支持 · 较大改造 · 静态分析**。Ascend 的 MXFP8 量化路径有独立算子选择和权重布局。需要为真实选中的 NPU kernel 声明并验证预处理复用。

- 依赖或阻塞。需要对齐 IPC 安装、scale 布局、量化方案和进程间内存生命周期。
- 下一步。在有 MXFP8 支持的 NPU 上比较冷启动与预处理缓存重载的权重和 logits。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/71237/files>)、[上游变更](<https://github.com/vllm-project/vllm/pull/71237>)、[目标量化实现](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/quantization>)

### 混合模型 lazy CPU KV 细粒度命中 · [vllm-project/vllm#71032](https://github.com/vllm-project/vllm/pull/71032)

Lazy SimpleCPUOffloadConnector 可复用 Mamba align 混合前缀末尾的细粒度 CPU cache block。

**部分支持 · 小范围适配 · 静态分析**。当日 Ascend 有混合模型前缀缓存及原生 CPU/NPU KV offload。此次新增的混合缓存细粒度命中尚未纳入配套 vLLM，需核对实际 manager、混合模型状态块及 MRV2 的部分 hash 命中契约。

- 依赖或阻塞。核对 Qwen3.5 等混合模型的 attention block、recurrent state 与 prefix_match_unit。
- 下一步。复现边界跨 576 到 640 tokens 的前缀复用，验证命中计数和输出一致。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/71032/files>)、[Ascend 原生 KV 连接器](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/native/offloading_connector.py>)、[上游变更](<https://github.com/vllm-project/vllm/pull/71032>)、[Ascend 原生 CPU/NPU KV 卸载](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/native>)

### Rust Harmony parser 约束 gpt-oss 输出 · [vllm-project/vllm#71095](https://github.com/vllm-project/vllm/pull/71095)

Rust gpt-oss 经统一 parser 支持必选或指定工具约束，并把结构化输出组合进最终回答通道。

**无法确认 · 随上游版本接入 · 静态分析**。可随新版 Rust frontend 启用。该变更是前端解析和约束逻辑，目标组合还要验证模型和 xgrammar 后端。

- 依赖或阻塞。依赖配套 native Harmony renderer #71094，并注意 #71194 的约束校验。
- 下一步。使用带 reasoning 的 gpt-oss 请求验证 tool_choice required 与 JSON schema。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/71095/files>)、[上游变更](<https://github.com/vllm-project/vllm/pull/71095>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### SigLIP 设备端归一化 · [vllm-project/vllm#70985](https://github.com/vllm-project/vllm/pull/70985)

把 SigLIP 与固定分辨率 SigLIP2 的图片归一化接入模型端，使用 uint8 输入。

**部分支持 · 小范围适配 · 静态分析**。当日 Ascend 有 SigLIP2 部署指南。此次 PR 的 SigLIP 设备端归一化仍需同步配套 vLLM，并确认模型变体和预处理路径在 NPU 上重合。

- 依赖或阻塞。依赖 #50411，核对有无目标模型覆盖和 NPU 图编译兼容。
- 下一步。用固定分辨率图像比较 CPU 与 NPU 归一化的 embedding 和相似度排序。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/70985/files>)、[SigLIP2 部署指南](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/docs/source/tutorials/models/SigLIP2.md>)、[上游变更](<https://github.com/vllm-project/vllm/pull/70985>)

### 长前缀 prefill 压测 connector · [vllm-project/vllm#70109](https://github.com/vllm-project/vllm/pull/70109)

新增 PrefillBenchConnector，用合成已缓存前缀隔离 prefill 性能。

**无法确认 · 小范围适配 · 静态分析**。Connector 复用 vLLM 的 benchmark/缓存接口。在目标 P/D 中使用前，需要看到 NPU 预分配和 attention 后端能处理合成缓存。

- 依赖或阻塞。合成 KV 的填充、prefix block 规格、模型 attention 形式及 MRV 版本需核对。
- 下一步。用一个真实长前缀和一个模拟长前缀对比 prefill 的 token 计数和耗时区间。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/70109/files>)、[上游变更](<https://github.com/vllm-project/vllm/pull/70109>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### CLIP 设备端归一化 · [vllm-project/vllm#70974](https://github.com/vllm-project/vllm/pull/70974)

为 CLIP embedding pipeline 接通 uint8 像素和设备端归一化。

**无法确认 · 小范围适配 · 静态分析**。归一化逻辑可以复用共享运算，但目标基线上的 CLIP 模型与 NPU 执行路径需要核对。

- 依赖或阻塞。依赖通用预处理 #50411 及 CLIP 图像 encoder 支持。
- 下一步。比较相同图像两种归一化配置的 embedding，以及 host 到设备传输量。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/70974/files>)、[上游变更](<https://github.com/vllm-project/vllm/pull/70974>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### Intel XPU FP8 W8A8 batch invariance · [vllm-project/vllm#70488](https://github.com/vllm-project/vllm/pull/70488)

Intel XPU 首次对 block-wise FP8 W8A8 启用 batch-invariant 推理。

**部分支持 · 较大改造 · 静态分析**。当日 Ascend main 有 Qwen3.5 batch invariance 的对应说明。此 PR 使用 Intel/XPU 的 FP8 Triton 路径，目标 FP8 block 方案须独立验证。

- 依赖或阻塞。依赖确定性 FP8 GEMM 与固定归约顺序，需按芯片和模型核对。
- 下一步。用同一 prompt 组成不同大小和顺序的 batch，逐 token 比较 logits。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/70488/files>)、[上游变更](<https://github.com/vllm-project/vllm/pull/70488>)、[Ascend batch invariance](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/docs/source/user_guide/feature_guide/batch_invariance.md>)

### 离线 pooling 多模态参数 · [vllm-project/vllm#69357](https://github.com/vllm-project/vllm/pull/69357)

离线 pooling/render 支持请求级 processor kwargs、media I/O kwargs 和 cache_salt。

**未发现支持 · 随上游版本接入 · 静态分析**。入口层和 renderer 增强。目标基线上应核对 pooling 模型支持和 Python 输入契约是否完整。

- 依赖或阻塞。依赖配套 vLLM 接口更新，需同时核对媒体处理与 prefix cache 键。
- 下一步。验证含图片的离线 embedding/scoring，请求修改 processor 参数和 cache_salt 时确保输出或命中按预期变化。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/69357/files>)、[上游变更](<https://github.com/vllm-project/vllm/pull/69357>)、[配套 vLLM 源码](<https://github.com/vllm-project/vllm/tree/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/entrypoints>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### Mamba/KDA 公共块边界检查点 · [vllm-project/vllm#70838](https://github.com/vllm-project/vllm/pull/70838)

混合缓存保留最新公共边界的 decode recurrent state，续写可以从与 attention 对齐的边界命中。

**部分支持 · 小范围适配 · 静态分析**。Ascend 已有混合前缀缓存与 GDN/KDA 运行路径。目标 worker 需与新版 scheduler 的状态块释放/持有约定一致。

- 依赖或阻塞。依赖 #67053 一类前序 sparse retention 逻辑；新增状态块预算需核对。
- 下一步。从跨多个公共块的生成历史续写，验证重算量、state 数值与空间峰值。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/70838/files>)、[上游变更](<https://github.com/vllm-project/vllm/pull/70838>)、[Ascend MRV2 模型执行和状态](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/worker/v2/model_runner.py>)

### Transformers 后端保留模型原生 causal 输出头 · [vllm-project/vllm#61276](https://github.com/vllm-project/vllm/pull/61276)

可运行带自定义投影、激活或归一化流程的原生 ForCausalLM 输出头，同时保留简单头的快速路径。

**未发现支持 · 随上游版本接入 · 静态分析**。这是通用模型后端变更；可跟随配套版本。目标 NPU 需验证复杂 head 的 dtype、算子与分布式 logit 聚合。

- 依赖或阻塞。依赖 Transformers 版本、目标模型的 head 实现和 NPU 算子覆盖。
- 下一步。选择一个自定义 head 与一个普通 head，将输出 logits 对比 Transformers reference。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/61276/files>)、[上游变更](<https://github.com/vllm-project/vllm/pull/61276>)、[目标 Transformers 后端](<https://github.com/vllm-project/vllm/tree/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/model_executor/models/transformers>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### Rust 多模态 Generate 纯 KV 解码 · [vllm-project/vllm#71029](https://github.com/vllm-project/vllm/pull/71029)

把 Python #70011 的纯 KV 解码能力接入 Rust /inference/v1/generate，接受 metadata-only 多模态请求。

**部分支持 · 小范围适配 · 静态分析**。当日 Ascend 具备 P/D 与 EC connector 基础；固定的 Rust 前端尚未纳入此次 KV-only Generate。需与新版 renderer、metadata-only 协议和 Ascend 的 Mooncake 路径联调。

- 依赖或阻塞。依赖 #70011 和 #68274，关键是远端缓存完整性及缺块回退。
- 下一步。在 Ascend P/D 生产同一图像的 KV，用 Rust D 端复测完整命中和故意缺块的两种情形。
- 证据。[上游 PR diff](<https://github.com/vllm-project/vllm/pull/71029/files>)、[Ascend EC connector](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/distributed/ec_transfer/ec_memcache_connector.py>)、[Ascend Mooncake Hybrid](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/distributed/kv_transfer/kv_p2p/mooncake_hybrid_connector.py>)、[上游变更](<https://github.com/vllm-project/vllm/pull/71029>)、[Python 前置变更](<https://github.com/vllm-project/vllm/pull/70011>)

### 混合缓存 prompt-only 检查点策略 · [sgl-project/sglang#46683](https://github.com/sgl-project/sglang/pull/46683)

允许混合前缀缓存只保存 prompt 检查点，跳过可复用 decode 检查点跟踪。

**部分支持 · 较大改造 · 静态分析**。目标具备混合缓存，发布说明未覆盖这个策略。要移植需同步定义 decode 时继续推进的 live states、可发布检查点及调度语义。

- 依赖或阻塞。SGLang 的 RadixCache/extra_buffer 和 vLLM 的 cache block 管理不同。
- 下一步。对同一模型验证 prompt-only 模式与默认模式输出一致，再检查 fork、续写时的命中变化。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/46683/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/46683>)、[Ascend Model Runner V2](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/worker/v2/model_runner.py>)

### DFly grammar 与自定义 logit processor · [sgl-project/sglang#54409](https://github.com/sgl-project/sglang/pull/54409)

DFly verify 接收 json_schema、regex、EBNF、structural tag 和需候选前缀的 logit processor。

**无法确认 · 较大改造 · 静态分析**。当日 Ascend 文档有 950DT 专用镜像的 HY4-Flash DFly。SGLang 的 HostVerifyTree、自定义 logit processor 和逐候选 grammar mask 行为，在通用配套源码与专用镜像指南中均无法确认等价。

- 依赖或阻塞。需在实际专用镜像核对 DFly 验证器与 grammar/logit processor 能否联合提交候选状态。
- 下一步。对 grammar 导致提前截断的 case，对比普通解码和 DFly 的 token 序列。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/54409/files>)、[HY4 专用镜像 DFly 配置](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/docs/source/tutorials/models/HY4-Flash.md>)、[配套推测解码配置](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/config/speculative.py>)、[上游变更](<https://github.com/sgl-project/sglang/pull/54409>)

### 扩散 rollout 顶层采样字段 · [sgl-project/sglang#54522](https://github.com/sgl-project/sglang/pull/54522)

在 sglang-miles 的 rollout route 接受 quality、guidance_scale_2 和 flow_shift，并拒绝未知顶层键。

**未发现支持 · 目标基线不可用 · 静态分析**。目标 vLLM-Ascend 的 LLM 服务与 SGLang Miles 扩散 rollout API 属不同管线。

- 依赖或阻塞。需要承载对应扩散训练、采样与 rollout 接口的产品。
- 下一步。对选定扩散框架分别验证 schema、未知字段和实际采样参数生效。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/54522/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/54522>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### NVIDIA HND KV 写入与 HiCache · [sgl-project/sglang#53186](https://github.com/sgl-project/sglang/pull/53186)

补齐 FP8 HND KV 写入并首次让 HiCache 接入 HND device pool。

**无法确认 · 较大改造 · 静态分析**。代码面向 NVIDIA writers 和 SGLang HiCache。Ascend 已有独立 KV 布局与 KV Pool，应按维度、scale、stride 和页面契约分别对照。

- 依赖或阻塞。当前 SGLang 实现依赖 CUDA 写入与 mover，目标不应直接共享底层页。
- 下一步。选择相同 head_dim 的模型，验证目标 KV 写入/重载和 layout 转换的正确性。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/53186/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/53186>)、[Ascend KV Pool](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store>)

### Ascend MoE 多 A2A 后端共享专家融合 · [sgl-project/sglang#49341](https://github.com/sgl-project/sglang/pull/49341)

统一 routed-only top-k，再按全局或每 rank 的共享专家槽附加共享列，覆盖多个 A2A 后端。

**部分支持 · 较大改造 · 静态分析**。当日 Ascend main 已有 AscendSharedExperts，并有 MC2、AllToAll、AllGather 等通信实现。SGLang 的共享槽路由契约与目标的共享专家执行方式需要单独对比。

- 依赖或阻塞。SGLang 排除了 ascend_fuseep，并对 per-rank 共享槽假设 S=1；Ascend EPLB 和 dispatch 设计要验证。
- 下一步。用含一个共享专家的同一模型验证 top-k、每 rank 槽和三类通信输出。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/49341/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/49341>)、[目标共享专家实现](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/ops/fused_moe/shared_experts.py>)、[目标 MoE 通信实现](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/ops/fused_moe/moe_comm_method.py>)

### DeepSeek-V4.1 Ascend 主存前缀卸载 · [sgl-project/sglang#53204](https://github.com/sgl-project/sglang/pull/53204)

在 Ascend A5 支持 DeepSeek-V4.1 HiCache L2 DRAM，包括 C1/C2、indexer 页和不同宽度的 DSpark draft 页。

**已支持 · 已有等价能力 · 静态分析**。vLLM-Ascend 官方指南已给出 950DT 上 DeepSeek-V4.1-Flash 的 DRAM Memcache KV Pool，可实现同样的主存前缀复用目标。

- 依赖或阻塞。AscendStore 的 bulk pool 要求 use_layerwise=false。SGLang HiCache 的页格式与 DSpark 组合需要按目标实现单独验证。
- 下一步。按官方拓扑执行第一次冷请求和第二次共享前缀请求，确认 Memcache DRAM 命中与输出。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/53204/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/53204>)、[950DT Memcache 官方部署](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/docs/source/tutorials/models/DeepSeek-V4.1-Flash.md>)

### Intel XPU 图捕获上下文档位 · [sgl-project/sglang#47891](https://github.com/sgl-project/sglang/pull/47891)

XPU prefill/decode graph 按上下文长度限制分档并选择合适的 attention 计算路径。

**部分支持 · 较大改造 · 静态分析**。Ascend 已有自己的图管理，XPU backend 的上下文元数据和 SplitKV 路由不能直接套用。可以借鉴按上下文分档思路。

- 依赖或阻塞。需要针对 ACL Graph 的 page table、capture/replay、图池内存和回退接口。
- 下一步。按短、中、长上下文对比 ACL Graph capture/replay 的命中、显存和延迟。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/47891/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/47891>)、[目标图实现](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/worker/v2/utils.py>)

### Intel CPU Ministral/Devstral 模型组合 · [sgl-project/sglang#40822](https://github.com/sgl-project/sglang/pull/40822)

SGLang Intel CPU 路径加入 per-tensor FP8 重量化和 Pixtral vision padding，支持指定 Mistral checkpoints 与 TP 配置。

**无法确认 · 较大改造 · 静态分析**。CPU 的量化与 TP6 适配不等价于 NPU。可参考权重与视觉模块的条件，先核对目标支持矩阵和 NPU 量化。

- 依赖或阻塞。CPU 量化 backend 与 Ascend fused 视觉/量化后端有差异。
- 下一步。比较 BF16 对照和 NPU 量化权重，验证图文输入和多卡 padding。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/40822/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/40822>)、[目标模型矩阵](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/docs/source/user_guide/support_matrix/supported_models.md>)

### Intel XPU FP8 MoE · [sgl-project/sglang#43994](https://github.com/sgl-project/sglang/pull/43994)

对 Xe2 FP8 W8A16 grouped GEMM 接入 scalar/block FP8、MXFP8 与对应的 MoE dispatch。

**部分支持 · 较大改造 · 静态分析**。当日 Ascend main有 MXFP8 MoE 等能力，所需的 scale 布局、支持的量化组合和算子路径与 Xe2 不同。

- 依赖或阻塞。需先匹配芯片、checkpoint 格式和 NPU fused MoE 权重布局。
- 下一步。选代表性 block FP8 与 MXFP8 模型，分别校验专家输出、路由和精度。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/43994/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/43994>)、[Ascend 量化实现](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/quantization>)

### Intel XPU DiffusionGemma · [sgl-project/sglang#49782](https://github.com/sgl-project/sglang/pull/49782)

扩展 DiffusionGemma Renoise 至 XPU，加入 gelu_tanh MoE 激活及 XPU attention 路由。

**无法确认 · 较大改造 · 静态分析**。配套 vLLM 固定提交已有 DiffusionGemma 模型注册，但目标 Ascend 运行能力仍需核对，SGLang 的 Renoise/XPU 实现只能作参考。

- 依赖或阻塞。需验证 NPU block diffusion runner、mask 和 MoE 激活及 encoder/decoder attention。
- 下一步。在目标 NPU 对同一 seed 跑一组小序列，核对去噪步骤与生成结果。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/49782/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/49782>)、[配套模型注册](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/model_executor/models/registry.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### Step-5 reasoning 与 tool-call parser · [sgl-project/sglang#54036](https://github.com/sgl-project/sglang/pull/54036)

新增 Step-5-Preview 的 reasoning parser、工具 parser 映射和模板检测。

**已支持 · 已有等价能力 · 静态分析**。当日配套 vLLM 已注册 step5 reasoning 与 tool parser；当日 Ascend main 已有 950DT 的 Step-5 部署示例，显式启用两种解析器。

- 依赖或阻塞。逐项确认 checkpoint 的工具模板和流式分隔符；目标 CLI 参数和 SGLang 服务契约分别适用。
- 下一步。经目标端点验证文本/思考/工具调用三段输出，覆盖跨 chunk 的工具标记。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/54036/files>)、[step5 reasoning 注册](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/reasoning/__init__.py>)、[step5 工具解析注册](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/tool_parsers/__init__.py>)、[950DT Step-5 启动参数](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/docs/source/tutorials/models/Step-5-Preview.md>)、[上游变更](<https://github.com/sgl-project/sglang/pull/54036>)

### Hopper 上的 Inkling 2 MXFP8 KV · [sgl-project/sglang#53306](https://github.com/sgl-project/sglang/pull/53306)

支持 SM90 Inkling-2 的 MXFP8 cache，prefill 对缓存前缀反量化成 BF16。

**无法确认 · 较大改造 · 静态分析**。PR 依赖 Hopper/SM120 的 FlashAttention/Triton 组合。Ascend 既有 MXFP8 KV 算子能力需要映射到 Inkling 2 的真实缓存契约。

- 依赖或阻塞。需要目标支持 Inkling 2 attention、MXFP8 页、scale 和 prefill/decode。
- 下一步。验证同一动态 batch 的 BF16 和 MXFP8 cache 序列，比较有效容量与精度。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/53306/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/53306>)、[Ascend 当日源码树](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### MoE 路由结果按生成 token 返回 · [sgl-project/sglang#48255](https://github.com/sgl-project/sglang/pull/48255)

routed_experts_start_len=-1 自动跳过 prompt 路由，适用于多模态占位符展开后的生成区间。

**部分支持 · 小范围适配 · 静态分析**。Ascend 有 routed experts 实现可参考。要对齐服务协议、展开后的 prompt 长度与生成 token 的行对齐规则。

- 依赖或阻塞。跨 TP 和推测解码的返回时机，以及 tokenizer 与模型输入长度差异。
- 下一步。送入带多张图片的请求，比较每个生成 token 对应的专家路径。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/48255/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/48255>)、[目标 routed experts](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/ops/fused_moe/routed_experts.py>)

### Kimi K3/K3.1 纯文本启动 · [sgl-project/sglang#52502](https://github.com/sgl-project/sglang/pull/52502)

SGLang 的 --language-model-only 跳过构建、加载和预编译 Kimi K3/K3.1 的视觉塔与 projector。

**部分支持 · 已有等价能力 · 静态分析**。当日 main 的 Kimi-K3 指南给出 --language-model-only，Kimi-K3.1-Pro 另有 A3 和 950DT 的 P/D 部署指南。K3.1 Pro 指南未列出与这项 SGLang PR 等价的纯文本启动组合。

- 依赖或阻塞。K3.1 Pro 的具体 checkpoint、容器与 P/D 两侧跳过视觉塔的行为仍需验证。
- 下一步。在受支持的 K3 与 K3.1 Pro checkpoint 上验证文本启动后加载的权重、显存和文本输出。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/52502/files>)、[Kimi K3 纯文本示例](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/docs/source/tutorials/models/Kimi-K3.md>)、[Kimi K3.1 Pro 部署说明](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/docs/source/tutorials/models/Kimi-K3.1-Pro.md>)、[Ascend Kimi K3 模型封装](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/models/kimi_k3/kimi_k3.py>)、[上游变更](<https://github.com/sgl-project/sglang/pull/52502>)

### Cohere Embed v2 API · [sgl-project/sglang#48033](https://github.com/sgl-project/sglang/pull/48033)

SGLang 增加 POST /v2/embed，覆盖文本/图片、截断、输出维数和 embedding 格式。

**已支持 · 已有等价能力 · 静态分析**。目标配套 vLLM 固定提交的已注册 /v2/embed。适用范围由实际 Ascend embedding 模型、输入模态和其输出类型支持决定。

- 依赖或阻塞。需要选择有对应文本或视觉 encoder 的目标模型。
- 下一步。用目标 embedding 模型分别测试文本、支持时的图片请求和需要的输出格式。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/48033/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/48033>)、[配套 vLLM 当日快照 endpoint](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/entrypoints/pooling/embed/api_router.py>)、[配套文档](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/docs/models/pooling_models/embed.md>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### 引擎进程启动时间字段 · [sgl-project/sglang#54235](https://github.com/sgl-project/sglang/pull/54235)

/v1/loads 增加 process_start_time，路由器识别服务重启后可重置前缀亲和性。

**无法确认 · 小范围适配 · 静态分析**。这是监控与路由协议，适用于 Ascend 的架构思想。目标 vLLM route schema 和多 worker 启动标识需要单独设计。

- 依赖或阻塞。单服务多个 worker/分片的 epoch 语义要统一。
- 下一步。重启一个路由节点后验证字段变化并使旧 prefix affinity 失效。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/54235/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/54235>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### Rust Generate 扁平 logprobs 和候选权重 · [sgl-project/sglang#54278](https://github.com/sgl-project/sglang/pull/54278)

SGLang Rust /generate 支持扁平 prompt/output top logprobs、base64 和输入候选权重。

**无法确认 · 较大改造 · 静态分析**。需求适用于目标，SGLang Rust/Python 的 API schema、logprobs 内部布局和 vLLM Rust 服务不同。

- 依赖或阻塞。需要目标前端与 NPU worker 对齐序列化规格及候选采样语义。
- 下一步。使用同一 prompt 比较稀疏和扁平返回的 shape、值和 base64 反解。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/54278/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/54278>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### Marlin FP8 MoE W8A16 内核接口 · [sgl-project/sglang#54510](https://github.com/sgl-project/sglang/pull/54510)

为 block-quantized FP8 expert 提供 W8A16 repack 和 Marlin kernel/runner 接口，供后续量化方法接入。

**未发现支持 · 目标基线不可用 · 静态分析**。Marlin 是 NVIDIA CUDA 实现。若需要等价 weight-only FP8，应单独实现或验证目标 Ascend 的 MoE 权重/scale 布局。

- 依赖或阻塞。上游这一提交提供 kernel/runner 组件，实际 checkpoint 的量化入口接入要另查。
- 下一步。先确认目标 NPU W8A16 算子，再用可控专家负载验证反量化和输出。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/54510/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/54510>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)

### GLM-5.3-Flash KPool 索引量化与 HiCache · [sgl-project/sglang#53662](https://github.com/sgl-project/sglang/pull/53662)

Ascend 的 INT8/FP8 KPool 索引缓存支持 extend/decode/MTP，并与 HiCache 或 packed RoPE0 KV 组合。

**部分支持 · 较大改造 · 静态分析**。当日 Ascend KPool 已有 INT8 与 FP8 索引缓存类型，FP8 和 INT8 的 scale 分别使用 FP32 与 FP16。目标源码明确限制 FP8 Lightning Indexer KV offload，SGLang 的量化索引加 HiCache 组合只能部分覆盖。

- 依赖或阻塞。分别验证 INT8 和 FP8，保留索引 KV 与 RoPE0 主 KV 的独立配置。FP8 主存恢复需要补齐目标后端。
- 下一步。先在目标芯片校验 INT8/FP8 的 top-k 和 scale，再用选择的缓存池分别验证 offload 与恢复。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/53662/files>)、[GLM KPool 类型检查与 offload 限制](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/models/glm5next/attention.py>)、[索引缓存布局和 scale](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/models/glm5next/kv_cache.py>)、[上游变更](<https://github.com/sgl-project/sglang/pull/53662>)、[后续 RC 的 KeyPool FP8 线索](<https://github.com/vllm-project/vllm-ascend/issues/19888>)

### Mooncake 外链与 Prefill CP KV 分片组合 · [sgl-project/sglang#53588](https://github.com/sgl-project/sglang/pull/53588)

Prefill CP 的 page-interleaved DSA KV 只卸载和恢复本 rank 的页，支持 Mooncake external linker。

**部分支持 · 较大改造 · 静态分析**。当日 Ascend main 已有 HiSparse、AscendStore KV Pool 与 PCP 叠加路径，也有 Mooncake P/D 传输。SGLang external linker 的 shard placement 和协商接口需要单独映射。

- 依赖或阻塞。需区分 P→D Mooncake 传输与外部池，在目标硬件配置下验证页面归属、同步和失败恢复。
- 下一步。做 PCP=2 的两 rank 冷写/热读，核对只搬运所属页，并制造单 rank 缺页。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/53588/files>)、[AscendStore 实现](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store>)、[PCP 和 AscendStore KVPP 测试代码](<https://github.com/vllm-project/vllm-ascend/blob/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7/tests/ut/distributed/ascend_store/test_mooncake_pcp_kvpp.py>)、[上游变更](<https://github.com/sgl-project/sglang/pull/53588>)

### DP Prefill Coalescer 调度模式 · [sgl-project/sglang#51265](https://github.com/sgl-project/sglang/pull/51265)

新增可选 coalesce 模式，根据各 rank 预填充量和延迟上限协调 DP prefill。

**无法确认 · 较大改造 · 静态分析**。调度策略可以应用到 Ascend 的 DP Attention/MoE，但 SGLang waiting queue 和 all-gather 布点与目标 scheduler 结构不同。

- 依赖或阻塞。需适配调度同步、KV 压力退让、TTFT 限制，验证稀疏 rank 无死锁。
- 下一步。用不均匀请求轨迹对比默认与 coalesce 的 TTFT/TPOT，并覆盖空 rank。
- 证据。[上游 PR diff](<https://github.com/sgl-project/sglang/pull/51265/files>)、[上游变更](<https://github.com/sgl-project/sglang/pull/51265>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/b55f6b05f3313d2c5c54ab01df2d7e11632ceee7>)


### 特性 PR 适配分级汇总

以下按本报告指定的 Ascend 基线评估，每个特性 PR 一行。分级来自本节证据的静态分析，不代表目标环境实测；混合 PR 按接通完整能力所需的最高难度归级，单独可复用的部分在表中说明。

“无需适配”表示已有同类能力可复用，仍须核对模型、芯片、镜像和配置；“低难度”主要涉及上游版本同步、配置及设备无关接口；“中难度”涉及局部接口、元数据、权重格式或已有 NPU 路径的对接；“高难度”涉及算子、执行器、分布式通信、内存生命周期或缺失模型/管线的较大改造。“无法适配（原实现）”限于绑定其他设备后端的原实现，同类能力可另行设计 NPU 方案；缺少模型或管线不能单独作为无法适配的依据。“待复核”表示现有证据不足以判断难度。低难度项仍需升级或回移，不能视为报告日基线已支持。

分类采用“侧别：一级分类 / 二级分类”，第一项为主分类，最多补一个次分类。框架侧描述服务与执行组织，模型侧描述模型能力接入，算子侧描述实际计算实现。模型侧 Attention、算子侧 Attention计算的二级分类直接写 MHA/GQA/MLA/DSA/GDN/KDA 等具体类别；模型名、后端与 Prefill/Decode 阶段在特性名称或说明中补充。

算子语言/DSL 与目标平台在算子侧分类后用括号注明，依据本 PR 修改的 kernel 或 PyTorch 组合计算；仅接通已有后端的 PR 归框架侧或模型侧。FlashInfer/AITER/CANN 为库，CUDA Graph/AclGraph 为执行机制，均不作为语言。完整范围见技能的 [三侧特性分类](../../.agents/skills/upstream-feature-radar/references/feature-taxonomy.md)。

性能评估先分级，再简述依据。正向收益按所述场景主要指标的相对改善幅度分为：**高收益 ≥20%**、**中收益 5%～<20%**、**低收益 >0%～<5%**；吞吐、降时、内存/容量分别注明，档位不能跨指标直接比较。另列**收益混合**（同一主要指标随场景有升有降）、**负收益**（所测主要指标退化）、**待验证**（缺有效对照、仅历史或模拟数据）和**无直接收益**（主要是接入、兼容或观测能力）。场景受限项在说明中保留退化与代价。分级依据归档上游证据，不代表本报告vLLM-Ascend基线实测；完整数据保留在 analysis.json，来源见各项链接。

| 特性 PR | 特性 | 特性类型 | 适配等级 | 主要依据与边界 | 性能提升评估 |
| --- | --- | --- | --- | --- | --- |
| [sgl-project/sglang#53204](https://github.com/sgl-project/sglang/pull/53204) | DeepSeek-V4.1 Ascend 主存前缀卸载 | 框架侧：缓存与内存 / 分层缓存 | 无需适配 | 已有 950DT DeepSeek-V4.1 DRAM Memcache KV Pool；限指南组合且 use_layerwise=false，DSpark/页格式另验。 | **待验证**：SGLang Ascend A5 诊断单请求命中 L2 时去掉前缀重算，TTFT 约 15.5→0.36 s，须重复服务压测。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53204>) |
| [sgl-project/sglang#54036](https://github.com/sgl-project/sglang/pull/54036) | Step-5 reasoning 与 tool-call parser | 框架侧：服务与路由 / Reasoning解析；框架侧：服务与路由 / 工具调用 | 无需适配 | 当日配套已注册 Step5 reasoning/tool parser，950DT 指南已启用；仍需匹配 checkpoint 模板与流式分隔符。 | **无直接收益**：新增 reasoning 和工具解析映射，未改模型推理计算。 [合入实现](<https://github.com/sgl-project/sglang/commit/35982cb43733445959c968842e52af383f73e7c4>) |
| [sgl-project/sglang#48033](https://github.com/sgl-project/sglang/pull/48033) | Cohere Embed v2 API | 框架侧：多模态与池化 / Embedding；框架侧：服务与路由 / API协议 | 无需适配 | 配套 vLLM 已注册 /v2/embed；按实际 Ascend embedding 模型、输入模态与输出类型使用。 | **无直接收益**：提供 Cohere 兼容 embedding 接口，主体计算共享，近似速度对照未体现直接加速。 [合入实现](<https://github.com/sgl-project/sglang/commit/b08d6459b9c40834bb8ae3a17ea9417429405c01>) |
| [vllm-project/vllm#71191](https://github.com/vllm-project/vllm/pull/71191) | Responses API 最小生成长度 | 框架侧：服务与路由 / API协议 | 低难度 | 同步 Responses min_tokens 协议和采样转换，验证 tokenizer、stop 与最小长度行为。 | **无直接收益**：新增 Responses 参数接线，单元测试覆盖参数行为，未测端到端加速。 [合入实现](<https://github.com/vllm-project/vllm/commit/643e0456e5fc8defdad0625dc68852a6d58009fb>) |
| [vllm-project/vllm#64998](https://github.com/vllm-project/vllm/pull/64998) | Rust 前端兼容 Messages API | 框架侧：服务与路由 / API协议；框架侧：服务与路由 / 流式输出 | 低难度 | 同步 Rust Messages lowering/renderer 与 worker 协议；当日路由仍为 not_supported，不能直接启用。 | **无直接收益**：新增 Anthropic Messages 接口和 token 计数，暂无服务器吞吐与流式首片对照。 [合入实现](<https://github.com/vllm-project/vllm/commit/9a4e5c1b05c2e9047ab456a2daf13a4624ba4679>) |
| [vllm-project/vllm#71095](https://github.com/vllm-project/vllm/pull/71095) | Rust Harmony parser 约束 gpt-oss 输出 | 框架侧：服务与路由 / 工具调用；框架侧：服务与路由 / Structured Output | 低难度 | 同步 Rust Harmony renderer/parser 与约束逻辑，验证 NPU gpt-oss/xgrammar 组合及前置 #71094。 | **无直接收益**：增加 GPT-OSS 结构化工具约束与输出，现有 BFCL 结果用于质量验证。 [合入实现](<https://github.com/vllm-project/vllm/commit/92b74f8e8763fe6726e267a7ef25c53f14c7c4b5>) |
| [vllm-project/vllm#69357](https://github.com/vllm-project/vllm/pull/69357) | 离线 pooling 多模态参数 | 框架侧：多模态与池化 / Pooling；框架侧：多模态与池化 / 图像/视频/音频处理 | 低难度 | 同步离线 pooling 入口及 renderer，核对目标多模态模型、Python 输入与 prefix cache 键。 | **无直接收益**：新增离线 multimodal/Pooling 的请求级参数，未直接减少处理开销。 [合入实现](<https://github.com/vllm-project/vllm/commit/0584a933cc4cfd6b47319b70d7a2a4d327048d42>) |
| [vllm-project/vllm#61276](https://github.com/vllm-project/vllm/pull/61276) | Transformers 后端保留模型原生 causal 输出头 | 模型侧：草稿模型与输出头 / LM head；模型侧：模型接入 / 配置兼容 | 低难度 | 同步 Transformers backend 原生输出头逻辑，验证目标 head dtype、算子和分布式 logits 聚合。 | **无直接收益**：增加自定义 LM head 的执行兼容，已有简单头快路径保留，缺少可靠服务速度对照。 [合入实现](<https://github.com/vllm-project/vllm/commit/3cf23467c11313c61b462ec8bb64797cbf683fbe>) |
| [vllm-project/vllm#70151](https://github.com/vllm-project/vllm/pull/70151) | CPU KV 保留租约 | 框架侧：缓存与内存 / 缓存保留与驱逐 | 中难度 | 同步 ReqContext.kv_hints 与 CPU manager 租约，验证到期、内存压力及实际部署的 offload 路径。 | **待验证**：1000 个活跃租约的上游测试报告约 0.074 µs/调度步，尚无缓存命中率、延迟和内存的完整对照。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/70151>) |
| [vllm-project/vllm#70932](https://github.com/vllm-project/vllm/pull/70932) | CPU encoder 缓存事件 | 框架侧：PD分离 / Encoder分离；框架侧：可靠性与观测 / 指标 | 中难度 | 在真实 Ascend CPU EC 路径接入 event stream #67030，保证异步保存失败不先发布命中。 | **无直接收益**：CPU encoder 缓存新增存入/逐出事件，事件送达测试不衡量推理加速。 [合入实现](<https://github.com/vllm-project/vllm/commit/1da077fd14d47ca4e82d2329d22891b9c8a24ffc>) |
| [vllm-project/vllm#65764](https://github.com/vllm-project/vllm/pull/65764) | Reflection Beam LoRA | 模型侧：池化与适配器 / LoRA模块映射 | 中难度 | 已有 Beam 注册及 Punica，需先确认 NPU 基座，再对齐 qkv/门控投影 LoRA 映射和融合路径。 | **无直接收益**：新增 Reflection Beam 模型级 LoRA，已有小模型并行训练回放正确性证据，未测服务吞吐。 [合入实现](<https://github.com/vllm-project/vllm/commit/109f1c4a51376e52010be115bb3744d4037f448d>) |
| [vllm-project/vllm#70615](https://github.com/vllm-project/vllm/pull/70615) | LLaVA-NeXT 设备端归一化 | 模型侧：多模态组件 / 视觉Encoder | 中难度 | 已有共享归一化运算，需分别对接 LLaVA 图像/视频输入、NPU 设备转移和 dtype，依赖 #50411。 | **待验证**：H200 上 LLaVA-NeXT 的输出与 PPL 验证支持正确性，uint8 搬运/设备归一化的净收益未测。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/70615>) |
| [vllm-project/vllm#71032](https://github.com/vllm-project/vllm/pull/71032) | 混合模型 lazy CPU KV 细粒度命中 | 框架侧：缓存与内存 / CPU/存储卸载 | 中难度 | 同步混合缓存细粒度命中逻辑，核对实际 CPU/NPU manager、状态块与 MRV2 partial hash 契约。 | **待验证**：H100 样例验证细粒度混合缓存命中，实际 TTFT/吞吐与主存开销待测。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/71032>) |
| [vllm-project/vllm#70985](https://github.com/vllm-project/vllm/pull/70985) | SigLIP 设备端归一化 | 模型侧：多模态组件 / 视觉Encoder；模型侧：池化与适配器 / Embedding/Rerank输出 | 中难度 | 已有 SigLIP2 指南不等于全部 SigLIP 变体可用，需核对模型变体、NPU 预处理和图编译。 | **待验证**：SigLIP/SigLIP2 H200 有输出对照，设备归一化与传输收益缺少速度对照。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/70985>) |
| [vllm-project/vllm#70109](https://github.com/vllm-project/vllm/pull/70109) | 长前缀 prefill 压测 connector | 框架侧：PD分离 / 连接器；框架侧：可靠性与观测 / Profiling | 中难度 | 对接 benchmark connector 合成 KV、NPU 预分配、block 规格和 attention/MRV 组合。 | **待验证**：2×H200 的 HY4-Flash FP8 测的是旧版基准连接器，合入版需校验合成命中与普通 prefill 耗时差。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/70109>) |
| [vllm-project/vllm#70974](https://github.com/vllm-project/vllm/pull/70974) | CLIP 设备端归一化 | 模型侧：多模态组件 / 视觉Encoder；模型侧：池化与适配器 / Embedding/Rerank输出 | 中难度 | 同步 CLIP 归一化接入并核对 NPU 图像 encoder 与输入路径，依赖通用预处理 #50411。 | **待验证**：CLIP 设备端 uint8 归一化通过输出验证，缺少搬运、设备算子与总延迟对照。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/70974>) |
| [vllm-project/vllm#70838](https://github.com/vllm-project/vllm/pull/70838) | Mamba/KDA 公共块边界检查点 | 框架侧：缓存与内存 / Prefix Cache | 中难度 | 将新版 scheduler 稀疏保留约定接到 NPU 混合状态块，核对释放/持有及新增预算，依赖 #67053。 | **待验证**：对齐检查点可提高混合缓存命中，现有单步结果含初始化/JIT，需对照 TTFT、命中与额外 state 占用。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/70838>) |
| [vllm-project/vllm#71029](https://github.com/vllm-project/vllm/pull/71029) | Rust 多模态 Generate 纯 KV 解码 | 框架侧：PD分离 / KV传输；框架侧：多模态与池化 / 图像/视频/音频处理 | 中难度 | 同步 Rust KV-only Generate 及 #70011/#68274，联调 Mooncake 缓存完整性和缺块回退。 | **待验证**：Rust metadata-only decode 可减少媒体 payload，实际收益随 NIXL/其他 connector 和命中率，未给配对速度。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/71029>) |
| [sgl-project/sglang#48255](https://github.com/sgl-project/sglang/pull/48255) | MoE 路由结果按生成 token 返回 | 框架侧：RL / 路由回放；框架侧：服务与路由 / API协议 | 中难度 | 复用 routed-expert 基础，对齐服务 schema、展开后 prompt 长度、生成 token 行及 TP/推测返回顺序。 | **无直接收益**：新增生成区间路由返回选项，未测跳过 prompt 路由后的净吞吐。 [合入实现](<https://github.com/sgl-project/sglang/commit/e00bdab0868428c9570199e208b9dfec3439be8a>) |
| [sgl-project/sglang#52502](https://github.com/sgl-project/sglang/pull/52502) | Kimi K3/K3.1 纯文本启动 | 框架侧：多模态与池化 / 纯文本服务 | 中难度 | Kimi-K3 已有 language-model-only；完整 K3/K3.1 范围仍需核实 K3.1 Pro 镜像和 P/D 两侧跳过视觉塔。 | **待验证**：8×MI355X 的等价旧分支每卡减少 1.58 GB 权重，合入版的显存及服务速度尚需复测。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/52502>) |
| [sgl-project/sglang#54235](https://github.com/sgl-project/sglang/pull/54235) | 引擎进程启动时间字段 | 框架侧：服务与路由 / 请求路由；框架侧：可靠性与观测 / 故障恢复 | 中难度 | 为目标 route schema 设计多 worker/分片统一启动 epoch，并对齐监控与路由字段。 | **无直接收益**：新增进程重启识别字段；重新建立路由亲和性后的命中与延迟无对照。 [合入实现](<https://github.com/sgl-project/sglang/commit/3e0df54d9b1a6be2b78243ebde149bfefb872efd>) |
| [vllm-project/vllm#70955](https://github.com/vllm-project/vllm/pull/70955) | PaddleOCR-VL 语言及视觉 LoRA | 模型侧：池化与适配器 / LoRA模块映射 | 高难度 | 当日指南已停止支持 PaddleOCR-VL；需先恢复或维护基座支持，再同步语言/视觉 LoRA 并实测。 | **无直接收益**：新增 PaddleOCR-VL 的视觉、语言与 projector LoRA 映射，未见速度对照。 [合入实现](<https://github.com/vllm-project/vllm/commit/f1e14197016785b1a43c769c3b3987aa84da61c1>) |
| [vllm-project/vllm#71237](https://github.com/vllm-project/vllm/pull/71237) | AutoRound MXFP8 IPC 预处理权重 | 框架侧：权重与适配器 / 权重加载；模型侧：模型量化 / MXFP8 | 高难度 | 需为选中的 NPU MXFP8 kernel 建立预处理复用声明、scale 布局及 IPC 内存生命周期。 | **待验证**：INC MXFP8 可借 preload 复用预处理权重，尚无启动时间或内存峰值对照。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/71237>) |
| [vllm-project/vllm#70488](https://github.com/vllm-project/vllm/pull/70488) | Intel XPU FP8 W8A8 batch invariance | 框架侧：权重与适配器 / 量化执行路径 | 高难度 | 不能沿用 XPU FP8 Triton kernel，需独立证明 NPU FP8 GEMM 和归约顺序的 batch invariance。 | **无直接收益**：接通 XPU block-FP8 batch invariance，归档未宣称性能改善。 [合入实现](<https://github.com/vllm-project/vllm/commit/79e956612532bec2941deeee2fe637dbba1bda69>) |
| [sgl-project/sglang#46683](https://github.com/sgl-project/sglang/pull/46683) | 混合缓存 prompt-only 检查点策略 | 框架侧：缓存与内存 / Prefix Cache | 高难度 | 重建 prompt-only 检查点策略的 live state、可发布状态和调度语义，适配 vLLM block 管理。 | **待验证**：prompt-only 检查点换取更少状态管理，但归档对照方向依负载变化，需按实际续写和命中率重测。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/46683>) |
| [sgl-project/sglang#54409](https://github.com/sgl-project/sglang/pull/54409) | DFly grammar 与自定义 logit processor | 框架侧：投机推理 / 验算与接受策略；框架侧：服务与路由 / Structured Output | 高难度 | 需核实专用 HY4-Flash 镜像的 DFly 验证器，再对接 grammar mask、自定义 logit processor 与候选状态提交。 | **无直接收益**：DFly 新增结构化验算约束，暂无复杂 grammar 的吞吐或接受率对照。 [合入实现](<https://github.com/sgl-project/sglang/commit/98ef99e6ef13e5fcc859d93b8f5499fa18df6806>) |
| [sgl-project/sglang#54522](https://github.com/sgl-project/sglang/pull/54522) | 扩散 rollout 顶层采样字段 | 框架侧：RL / Rollout | 高难度 | 需在承载 Miles diffusion rollout 的目标扩散训练运行时接入采样字段，LLM 服务本身不承载该流程。 | **无直接收益**：新增 Miles 扩散 rollout 的采样字段与校验，计算由模型采样配置决定，暂无性能对照。 [合入实现](<https://github.com/sgl-project/sglang/commit/daae5dd6f267a28a74c60a8172d3723dd9f02bdc>) |
| [sgl-project/sglang#53186](https://github.com/sgl-project/sglang/pull/53186) | NVIDIA HND KV 写入与 HiCache | 框架侧：缓存与内存 / KV Cache管理；算子侧：数据搬运与缓存 / KV读写（CUDA C++ · NVIDIA CUDA；Triton · NVIDIA CUDA） [CUDA C++实现](<https://github.com/sgl-project/sglang/blob/e2eb414ab83a2dc5ced3fd41ba26a24c6e5161b7/python/sglang/kernels/jit/csrc/attention/fused_fp8_qkv_kv_cache.cuh>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/e2eb414ab83a2dc5ced3fd41ba26a24c6e5161b7/python/sglang/kernels/ops/kvcache/cache_move.py>) | 高难度 | NVIDIA writer/mover 不能直接复用，需映射 NPU KV 维度、stride、scale、页面及主存搬运契约。 | **低收益（交互速率）**：SM107 Muse Spark 的 AgentX 交互速率增 1.3%–2.4%；FP8 全注意力核局部降时 10%–36%，HiCache 传输基本持平。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53186>) |
| [sgl-project/sglang#49341](https://github.com/sgl-project/sglang/pull/49341) | Ascend MoE 多 A2A 后端共享专家融合 | 框架侧：并行与通信 / EP；算子侧：索引与路由 / 专家路由（PyTorch组合 · Huawei Ascend NPU） [PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/36710dea579bbde9dc9c3698abe76b7f35982bb8/python/sglang/srt/hardware_backend/npu/moe/topk.py>) | 高难度 | 需对齐共享专家槽、路由和 MC2/A2A dispatch，处理 S=1 假设、EPLB 及排除的 ascend_fuseep。 | **负收益（DeepEP trace）**：SGLang Ascend 八卡的 DeepSeek-V4-Flash trace 中，总 NPU kernel 时间 11.914→19.175 s，DeepEP 通知占主要增量。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/49341>) |
| [sgl-project/sglang#47891](https://github.com/sgl-project/sglang/pull/47891) | Intel XPU 图捕获上下文档位 | 框架侧：图执行与编译 / 图捕获/重放 | 高难度 | 将上下文分档策略接入 ACL Graph，重做 page table、图池、capture/replay 和回退接口。 | **高收益（短序列图）**：Intel XPU 上 Qwen2.5-0.5B、bs2 的 short graph 较 eager 快 1.55 倍，受图桶和上下文长度限制。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/47891>) |
| [sgl-project/sglang#40822](https://github.com/sgl-project/sglang/pull/40822) | Intel CPU Ministral/Devstral 模型组合 | 模型侧：模型量化 / FP8；模型侧：多模态组件 / 视觉Encoder | 高难度 | CPU 量化/TP6 不等于 NPU 组合；需补齐模型支持、权重映射、量化及视觉算子对接。 | **无直接收益**：新增 Intel CPU 的 Mistral/Pixtral 配置与 FP8 路径，缺少同配置速度对照。 [合入实现](<https://github.com/sgl-project/sglang/commit/e58a90d16a91c66572779571f583a075993cc459>) |
| [sgl-project/sglang#43994](https://github.com/sgl-project/sglang/pull/43994) | Intel XPU FP8 MoE | 框架侧：权重与适配器 / 量化执行路径；算子侧：量化与转换 / Quant/Dequant（Triton · Intel GPU（XPU）） [Triton实现](<https://github.com/sgl-project/sglang/blob/818c248111dd63d19d361aa58ac19dbab6839dd3/python/sglang/kernels/ops/quantization/fp8_utils.py>) | 高难度 | 需重对齐 Xe2 FP8 MoE 的 scale、checkpoint 和 NPU fused expert 布局，按实际芯片验证。 | **待验证**：Xe2 补齐 FP8/MXFP8 MoE 执行，尚无可用于归因的吞吐和延迟对照。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/43994>) |
| [sgl-project/sglang#49782](https://github.com/sgl-project/sglang/pull/49782) | Intel XPU DiffusionGemma | 模型侧：模型接入 / 配置兼容；模型侧：MoE/FFN / 模型专用融合路径 | 高难度 | 虽有模型注册，仍需核实 NPU block diffusion runner，适配 Renoise、mask、MoE 激活及双向 attention。 | **无直接收益**：补齐 DiffusionGemma 的 Arc Pro XPU 路径，归档主要验证运行与正确性。 [合入实现](<https://github.com/sgl-project/sglang/commit/8f61d13b5aa61d991401e934a6e31947f0550512>) |
| [sgl-project/sglang#53306](https://github.com/sgl-project/sglang/pull/53306) | Hopper 上的 Inkling 2 MXFP8 KV | 框架侧：缓存与内存 / KV量化；模型侧：模型量化 / MXFP8 | 高难度 | 需在 Inkling2 NPU attention 中实现 MXFP8 页、scale 和 prefill/decode 读写，不能继承 Hopper 验证。 | **高收益（KV 容量）**：H200 上 Inkling-2-Mini 的 MXFP8 KV 在同缓存预算下可多容纳约 65% token，速度收益待测。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53306>) |
| [sgl-project/sglang#54278](https://github.com/sgl-project/sglang/pull/54278) | Rust Generate 扁平 logprobs 和候选权重 | 框架侧：服务与路由 / API协议；框架侧：服务与路由 / 后处理 | 高难度 | 需跨 Rust/Python/NPU 对齐扁平 logprobs、候选权重、序列化与候选采样契约。 | **待验证**：扁平 logprobs 可减少嵌套序列化成本，归档无等 payload 的首片延迟和输出带宽对照。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/54278>) |
| [sgl-project/sglang#53662](https://github.com/sgl-project/sglang/pull/53662) | GLM-5.3-Flash KPool 索引量化与 HiCache | 框架侧：缓存与内存 / KV量化；模型侧：Attention / DSA | 高难度 | 已有 INT8/FP8 KPool，完整量化索引+HiCache 组合仍需补 FP8 Lightning Indexer offload 和恢复路径。 | **待验证**：INT8/FP8 索引缓存有降低带宽与增加容量的可能，归档未给同模型速度或容量对照。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53662>) |
| [sgl-project/sglang#53588](https://github.com/sgl-project/sglang/pull/53588) | Mooncake 外链与 Prefill CP KV 分片组合 | 框架侧：缓存与内存 / 分层缓存；框架侧：长序列 / PCP | 高难度 | 已有 PCP/KV Pool/P-D 基础，但 external linker 的 shard placement、协商、同步与失败恢复需重接。 | **待验证**：2×B300 的模拟权重测试验证按 rank 恢复页，无法推定真实 checkpoint E2E 加速。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53588>) |
| [sgl-project/sglang#51265](https://github.com/sgl-project/sglang/pull/51265) | DP Prefill Coalescer 调度模式 | 框架侧：调度与均衡 / Scheduler；框架侧：并行与通信 / DP | 高难度 | 需重接 DP 调度同步、waiting queue 与 collective 布点，验证 KV 退让、TTFT 和稀疏 rank 无死锁。 | **低收益**：双 MI355X 的 DeepSeek-V4.1-Flash C128 两种运行顺序中，coalesce 相对 legacy 吞吐增 2.2%–2.5%。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/51265>) |
| [vllm-project/vllm#60025](https://github.com/vllm-project/vllm/pull/60025) | XPU NIXL 的 UCX ze_ipc 传输 | 框架侧：PD分离 / 传输协议 | 无法适配（原实现） | 原 UCX ze_ipc 依赖 Intel Level Zero；NPU 同类传输应另接 Ascend 数据面。 | **待验证**：4×Intel B60 的 Level Zero IPC P/D TTFT 约 1,676 ms，单实例约 1,360 ms；不同拓扑，无法归因 IPC 路径。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/60025>) |
| [sgl-project/sglang#54510](https://github.com/sgl-project/sglang/pull/54510) | Marlin FP8 MoE W8A16 内核接口 | 框架侧：权重与适配器 / 量化执行路径；算子侧：量化与转换 / 权重打包（PyTorch组合 · NVIDIA CUDA） [PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/5c165be56fb75343179962ea340c565e724cd58f/python/sglang/srt/layers/quantization/marlin_utils_fp8.py>) | 无法适配（原实现） | 原 Marlin FP8 MoE kernel/runner 绑定 NVIDIA CUDA；等价 W8A16 需另做 NPU 权重和 scale 消费链。 | **待验证**：新增 block-FP8 W8A16 的 Marlin repack/执行接口，未给可用于分级的服务 A/B。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/54510>) |

共 **40 个特性 PR**：无需适配 **3** 个、低难度 **5** 个、中难度 **13** 个、高难度 **17** 个、无法适配（原实现） **2** 个、待复核 **0** 个。

## 性能增强

以下仍计为性能增强 PR，特性类型、算子语言与收益分级沿用上表口径。适配难度为相对本报告历史 Ascend 基线的静态改造成本估算；尚未逐项核对配套提交包含性及等价 NPU 路径，不表示报告日已支持或目标环境实测。表中保留算子/阶段与端到端收益的区别；同场景优化不可直接相加。

| 性能增强 PR | 变更摘要 | 特性类型 | 适配等级 | 主要依据与边界 | 性能提升评估 |
| --- | --- | --- | --- | --- | --- |
| [vllm-project/vllm#68918](https://github.com/vllm-project/vllm/pull/68918) | Zentorch 直接存 FP32 weight scale，减少 CPU dynamic qlinear 每次转换。 | 框架侧：权重与适配器 / 量化执行路径 | 中难度 | NPU 量化 scale 转换可以独立优化，原 ZenDNN 动态 qlinear 调用限定 CPU。 | **中收益（CPU 单算子）**：AMD Turin 上 Gemma4 INT8 的 Zentorch QKV 调用降 5.6%–6.9%，E2E 增 0.17% 在噪声内。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/68918>) |
| [vllm-project/vllm#66736](https://github.com/vllm-project/vllm/pull/66736) | 融合 Kimi-K3 路由、latent 和 shared gate_up 的三个 BF16 GEMM。 | 算子侧：GEMM / Dense GEMM（PyTorch组合 · AMD ROCm） [PyTorch组合实现](<https://github.com/vllm-project/vllm/blob/6a4ef681ee6b6c59395bafe4fe4fedcfbac8bee6/vllm/models/kimi_k3/amd/linear.py>)；模型侧：MoE/FFN / 模型专用融合路径 | 高难度 | 需要目标模型 latent/shared experts 和 BF16/FP32 累加路径，按 NPU 并行流重定融合阈值。 | **中收益**：AMD Kimi K3 中 C52、1K/1K 吞吐增 6.6%，M 超出启用范围时融合可能变慢。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/66736>) |
| [vllm-project/vllm#64089](https://github.com/vllm-project/vllm/pull/64089) | 为已有 gfx950 MXFP8 linear 增加 AITER Triton kernel 选择路径。 | 框架侧：权重与适配器 / 量化执行路径 | 无法适配（原实现） | AITER Triton 编译目标及 MXFP8 格式绑定 ROCm，需选择或实现 NPU 量化 GEMM。 | **收益混合**：MI350X 上 MiniMax-M3 的吞吐多为小幅改善，1K C1/C64 的 TTFT 有明显退化；不同 shape 需单验。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/64089>) |
| [vllm-project/vllm#70003](https://github.com/vllm-project/vllm/pull/70003) | 融合 Hopper GLM-5.3-Flash 的多个 decode stage，扩展已有 latency_specialized 路径。 | 模型侧：Attention / DSA、KDA；算子侧：数据搬运与缓存 / KV读写（CuTe DSL · NVIDIA CUDA） [CuTe DSL实现](<https://github.com/vllm-project/vllm/blob/ad1b88ff18cbc13eb86d7468cb77b5a48d3112ec/vllm/models/glm5next/nvidia/specialized_decode/kpool.py>) | 高难度 | Ascend 有 DSA、KDA、TP 和量化算子基础，需重建各 fused stage、切分策略与 AclGraph replay。 | **中收益**：GLM-5.3-Flash Hopper TP4 多段融合后，低并发输出吞吐约 422→472 tok/s（增约 12%）。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/70003>) |
| [vllm-project/vllm#64662](https://github.com/vllm-project/vllm/pull/64662) | 为 MI325X TP4 的现有 Triton FP8 MoE 补调优参数。 | 框架侧：权重与适配器 / 量化执行路径 | 中难度 | 已有 Ascend 量化 MoE 可参考，需针对 NPU block shape、TP 和专家数重新搜索 tile。 | **中收益（TP4）**：MI325X TP4 的 Qwen3.8-Flash-Next FP8 在 C64 吞吐增 8.7%，8×32K prefill 吞吐增 10.5%，限 Triton MoE。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/64662>) |
| [vllm-project/vllm#68860](https://github.com/vllm-project/vllm/pull/68860) | 不再为单纯的 block reservation 等待无关异步 store。 | 框架侧：缓存与内存 / CPU/存储卸载；框架侧：调度与均衡 / 异步调度 | 中难度 | 配套未包含。Ascend native offload 可参考，但必须对齐 zero、copy-on-write 和 MultiConnector 真实写块。 | **待验证**：GDN+MTP 异步加载的非写入预留块避免错误 fence，已有调度回归和小型正确性用例，缺少有效速度对照。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/68860>) |
| [vllm-project/vllm#66820](https://github.com/vllm-project/vllm/pull/66820) | 压缩 Qwen2-Audio 固定窗口的 padding，以 packed varlen 数据执行。 | 模型侧：多模态组件 / 音频Encoder；框架侧：多模态与池化 / 图像/视频/音频处理 | 高难度 | 需确认目标 Qwen2-Audio encoder 支持 packed varlen，并保留卷积后长度及 mask，可能涉及 NPU 后端。 | **高收益**：RTX 5090 的 Qwen2-Audio 在 C32/C128 的平均 TTFT 降约 40%–42%，吞吐增 35%–44%，WER 近似。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/66820>) |
| [vllm-project/vllm#67580](https://github.com/vllm-project/vllm/pull/67580) | 为 MI350P 的现有 fused MoE 路径补调优参数。 | 框架侧：权重与适配器 / 量化执行路径 | 中难度 | 偏向局部 tile 迁移理念，NPU 需另按专家拓扑、BF16 kernel 与 shape 调优。 | **中收益（算子微基准）**：MI350P BF16 MoE 单层 M32 约降 13.3%，含两端 BF16 专家的 Muse Spark 服务在波动内。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/67580>) |
| [vllm-project/vllm#69541](https://github.com/vllm-project/vllm/pull/69541) | ROCm AITER FA 的纯滑窗组跳过无用的 chunked-context 元数据。 | 模型侧：Attention / SWA；框架侧：CPU优化 / Host调度开销 | 中难度 | 可核对 Ascend SWA backend 是否同样构建无用 context metadata，再移植跳过条件。 | **低收益**：MI355X TP4/EP4 的全 SWA 混合模型在 ROCm 预览构建 C58 对照中吞吐均值增 4.24%，限跳过无用 metadata 的组。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/69541>) |
| [vllm-project/vllm#66621](https://github.com/vllm-project/vllm/pull/66621) | 调优 RTX 5090 上现有 Triton fused MoE FP8 shape。 | 框架侧：权重与适配器 / 量化执行路径 | 中难度 | NVIDIA FP8 MoE 配置仅供参考，需针对 Ascend 量化执行与 shape 调优。 | **中收益（算子微基准）**：RTX 5090 在 M=1536 时 FP8 MoE kernel 829→700 µs（降约 15.6%），E2E 变化在 ±1.1% 内。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/66621>) |
| [vllm-project/vllm#69936](https://github.com/vllm-project/vllm/pull/69936) | 调优 NVIDIA GB10 上现有 fused MoE FP8 shape。 | 框架侧：权重与适配器 / 量化执行路径 | 中难度 | GB10 参数不能直接复用；Ascend 可针对同 shape 的 FP8 路径另做配置搜索。 | **低收益**：GB10 的 MoE FP8 调优让 decode E2E 降约 1.3%–3.5%，2048-token prefill 降 5.1%。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/69936>) |
| [vllm-project/vllm#64621](https://github.com/vllm-project/vllm/pull/64621) | 短 GDN prefill 切换到已有 FlashInfer 普通 prefill 实现。 | 模型侧：Attention / GDN | 中难度 | Ascend GDN 已有相应执行路径，需确定其串行与 chunked 实现的 crossover，不能复用 FlashInfer 门限。 | **低收益**：Qwen3.5-397B-A17B TP4、64 会话的持续生成吞吐增 2.7%，局部短 prefill 的改善更大。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/64621>) |
| [sgl-project/sglang#53303](https://github.com/sgl-project/sglang/pull/53303) | 在 SM12x 将 Inkling2 MTP Markov bias GEMV 合并进现有 draft step。 | 算子侧：采样与归约 / Logits处理（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/5a6176f672412b4eef3f0b7d5cfef599e4293258/python/sglang/kernels/ops/speculative/dspark/markov_sample.py>)；模型侧：草稿模型与输出头 / MTP head | 高难度 | 需接入 Inkling 的 draft head 并为 NPU 实现 Markov bias GEMV 与采样融合。 | **高收益（草稿图回放）**：RTX 5090 真权重、1–13 行的七步 draft graph 中，greedy 局部降时约 15%–43%；14+ 行和 RTX PRO 6000 多数 shape 保留回退。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53303>) |
| [sgl-project/sglang#53489](https://github.com/sgl-project/sglang/pull/53489) | 把 ENCODER_ONLY 验证窗口合并到现有 TensorRT-LLM MHA GQA 分组。 | 框架侧：投机推理 / 验算与接受策略；模型侧：Attention / GQA | 高难度 | TRT-LLM 特有形状选择不可直接沿用，需在对应 NPU attention 验算中实现 Q-head 折叠和 mask。 | **高收益（算子微基准）**：GB300、bs32、约 135K KV、verify window 7 的 GQA 内核降时 63.7%–71%，无目标服务吞吐对照。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53489>) |
| [sgl-project/sglang#53736](https://github.com/sgl-project/sglang/pull/53736) | 现有 FlashInfer CuTeDSL MoE 跳过未使用的 blockscale swizzle 与重复 import。 | 框架侧：权重与适配器 / 权重加载；框架侧：CPU优化 / Host调度开销 | 中难度 | 可在 NPU 量化加载路径去除未消费的 scale 重排及重复 import，需核对 fused expert 实际读取的布局。 | **高收益（权重准备）**：B300 EP1 的 W4A16/W4A4 create_weights 降时约 57%–60%、少约 1.125 GiB HBM；稳态 GPU forward 改善小于 1%。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53736>) |
| [sgl-project/sglang#49080](https://github.com/sgl-project/sglang/pull/49080) | 扩展现有 NVENC 编码器以减少已有视频模型保存 MP4 的成本，保留 CPU 路径。 | 框架侧：多模态与池化 / 图像/视频/音频处理 | 无法适配（原实现） | NVENC 属 NVIDIA 编码器，Ascend 需用可用硬件编码/CPU 实现并接入扩散输出。 | **中收益**：SANA-WM 49 帧走 NVENC 时 E2E 2.894→2.422 s（降 16.3%）；CPU/NVENC 的码率及输出不同。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/49080>) |
| [sgl-project/sglang#53969](https://github.com/sgl-project/sglang/pull/53969) | logit scale 为 1 时省去恒等乘法。 | 框架侧：服务与路由 / 后处理 | 低难度 | 共享 logits 处理可在同步或回移后核对 Ascend sampler 是否走相同分支。 | **待验证**：模拟接受率的 profile 少一次约 2 µs 恒等 scale kernel，额外吞吐提升属于更大的外部优化组合。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53969>) |
| [sgl-project/sglang#53943](https://github.com/sgl-project/sglang/pull/53943) | 滑窗层跳过 TRT-LLM MHA decode 序列分割。 | 模型侧：Attention / SWA；框架侧：投机推理 / 验算与接受策略 | 高难度 | Ascend SWA 路径需核对分页与序列分割策略，跳过的 TRT-LLM 分割没有直接 NPU 等价。 | **待验证**：旧 8×B200 构建的 Muse Spark C64 trace 中 TPOT 中位数降 21%、总吞吐增 8.7%，合入基线待复测。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53943>) |
| [sgl-project/sglang#51618](https://github.com/sgl-project/sglang/pull/51618) | 已有确定性 BF16 GEMM 可选择 FlashInfer 的 batch-invariant 快速实现。 | 框架侧：权重与适配器 / 量化执行路径 | 无法适配（原实现） | FlashInfer batch-invariant BF16 GEMM 路径绑定 CUDA；NPU 需独立确定性算子。 | **中收益**：Blackwell OLMoE C32 的输出吞吐增 5.4%，prefill 基本持平，eager 训练仍承担额外 host 开销。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/51618>) |
| [sgl-project/sglang#51250](https://github.com/sgl-project/sglang/pull/51250) | 移除 Kimi-K3.1 AMD FP4 DSA prefill indexer 的 CPU 回读。 | 模型侧：Attention / DSA；框架侧：CPU优化 / Host调度开销 | 中难度 | Ascend DSA CP 已有独立 metadata，迁移时需保持 lengths 张量设备驻留与 draft 相关边界。 | **待验证**：旧 MI355X P/D 构建消除了 24 次阻塞回读，但合入版未复测，历史 128K 延迟收益约 13–70 ms。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/51250>) |
| [sgl-project/sglang#53301](https://github.com/sgl-project/sglang/pull/53301) | 为既有 SM120 Inkling2 MXFP8 speculative verify 增加 CUDA 快速 kernel。 | 算子侧：Attention计算 / GQA（CUDA C++ · NVIDIA CUDA） [CUDA C++实现](<https://github.com/sgl-project/sglang/blob/18e91d62d52eed0f721d9897622e682849c73aae/python/sglang/kernels/jit/csrc/inkling2/rel_verify_mxfp8_sm120.cuh>)；框架侧：投机推理 / 验算与接受策略 | 无法适配（原实现） | 原 SM12x CUDA kernel 依赖 NVIDIA 指令与数据布局，NPU 需重写相对位置验算。 | **待验证**：RTX 5090 的重基前服务吞吐在 ±0.4% 内；SM12x CUDA kernel 的 shape 收益需合入版复测。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53301>) |
| [sgl-project/sglang#45465](https://github.com/sgl-project/sglang/pull/45465) | 优化 HIP 上 DeepSeek-V4.1 SWA 状态重放与 decode 窗口更新。 | 框架侧：缓存与内存 / KV Cache管理；模型侧：Attention / SWA | 高难度 | Ascend 有 DSA V4.1 与 SWA 元数据，HIP radix replay/window kernel 需映射 NPU 状态布局与更新算子。 | **中收益（AgentX trace）**：双 MI355X 的 DeepSeek-V4.1-Flash C64 trace 上 TPOT P50 13.95→11.84 ms，总吞吐约增 10.9%。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/45465>) |
| [sgl-project/sglang#48505](https://github.com/sgl-project/sglang/pull/48505) | AMD DCP prefill 根据通信字节量选择已有路径。 | 框架侧：长序列 / DCP | 中难度 | 原理可复用，需按 HCCL 字节/拓扑校准已有 DSA CP 路径选择与阈值。 | **待验证**：MI355X GLM-5.2 DCP4 的 AgentX 结果使用模拟接受长度，实际 SGLang/Ascend 收益需分别复测。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/48505>) |
| [sgl-project/sglang#47309](https://github.com/sgl-project/sglang/pull/47309) | 以 row-split 和 AITER sparse MLA 优化 AMD DCP indexer/attention。 | 框架侧：长序列 / DCP；算子侧：索引与路由 / 索引生成（Triton · AMD ROCm） [Triton实现](<https://github.com/sgl-project/sglang/blob/653d7200061e06fc89c435fd9a90bb658e973be0/python/sglang/kernels/ops/attention/dsa/asm_sparse_mla_dcp.py>) | 高难度 | 目标已有 DSA CP；AMD ASM/AITER 的稀疏 MLA 须以 NPU 算子重建，行分片和 LSE 合并需重新验证。 | **高收益**：MI355X、GLM-5.2 TP4/EP4+DCP4、真实接受率下，131K prefill 12.87→7.85 s，收益来自 row split 与 ASM 联合路径。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/47309>) |
| [sgl-project/sglang#48042](https://github.com/sgl-project/sglang/pull/48042) | 优化 AMD MLA 全层缓存传输的操作配额。 | 框架侧：缓存与内存 / 分层缓存 | 中难度 | Ascend CPU–NPU offload 已有传输路径，工作组配额需转换为目标 DMA 切分与 stream 并行度。 | **待验证**：旧 ROCm 容器的 GLM-5.2 形状中，MI355X 全层 MLA 传输约 22→49 GB/s，归档为 best-of-3 微基准，需按当前镜像复测。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/48042>) |
| [sgl-project/sglang#54270](https://github.com/sgl-project/sglang/pull/54270) | 将 SWA page-free kernel 编译提前到 allocator 初始化。 | 框架侧：缓存与内存 / KV Cache管理；算子侧：数据搬运与缓存 / 分页搬运（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/74da66f54f0b70db07cd1e05e12bc71efa31d6cc/python/sglang/kernels/ops/memory/allocator.py>) | 中难度 | 可在目标 allocator 初始化按实际 dtype/stride 预热 NPU kernel，需核对 worker 与 AclGraph 生命周期。 | **待验证**：Triton page-free 冷编译提前到启动，首次回收的尖峰与新增启动时间尚无量化对照。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/54270>) |
| [sgl-project/sglang#52834](https://github.com/sgl-project/sglang/pull/52834) | Ascend Qwen3.8-Flash-Next 将 QSA prefill indexer 和稀疏 attention 的 query 行按 TP 分摊，减少重复工作。 | 框架侧：并行与通信 / TP；模型侧：Attention / QSA | 高难度 | 目标基线的 Qwen4Exp QSA 和 DSA CP 可参考，需核实 Qwen3.8 checkpoint/执行路径并实现按 TP 分片和合并的输入契约。 | **高收益**：SGLang 8×Ascend A3 上 Qwen3.8-Flash-Next TP8/16K 的 TTFT 5.727→4.526 s（降 21%）；不可重叠通信增约 249 ms。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/52834>) |
| [sgl-project/sglang#53389](https://github.com/sgl-project/sglang/pull/53389) | 降低 CPU grammar mask 构造开销。 | 框架侧：服务与路由 / Structured Output；框架侧：CPU优化 / Host调度开销 | 中难度 | 可在 vLLM structured outputs 适配 CPU grammar mask 遍历接口，需验证候选树与拒绝回滚。 | **高收益（CPU 微基准）**：上游 grammar mask 的 CPU 单调用耗时 25.15→4.30 ms（降约 83%），未覆盖服务 E2E。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53389>) |
| [sgl-project/sglang#51269](https://github.com/sgl-project/sglang/pull/51269) | 以 routed MXFP8 rows 优化 AMD DeepSeek-V4.1 DP MoE gather。 | 框架侧：并行与通信 / DP；算子侧：数据搬运与缓存 / Gather/Scatter（Triton · AMD ROCm） [Triton实现](<https://github.com/sgl-project/sglang/blob/578985b49023ec5e252f87f72138df816ab6d8d1/python/sglang/srt/models/deepseek_common/amd/routed_mxfp8_gather.py>) | 高难度 | 需将 routed rows 布局、scale 和 expert ID pack 映射 NPU all-gather/dispatch。 | **低收益**：双 MI355X 的 DeepSeek-V4.1-Flash 在 C128/C256 输出吞吐约增 2.0%–3.2%，同时启用 prefill 路径时有设备交换波动。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/51269>) |
| [sgl-project/sglang#52769](https://github.com/sgl-project/sglang/pull/52769) | 在 AMD 低压缩率 prefill indexer 复用 OPUS MXFP4 logits 快速路径。 | 模型侧：Attention / DSA；算子侧：数据搬运与缓存 / Gather/Scatter（PyTorch组合 · AMD ROCm） [PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/1473692910e5b013361afcc13342f16652284fc7/python/sglang/kernels/ops/attention/dsv4/fp4_indexer_hip.py>) | 高难度 | OPUS 核心计算需用目标 NPU indexer 重建，保留 MXFP4 scale 和压缩块布局。 | **低收益**：双 MI355X、DeepSeek-V4.1-Flash C256 的 agentic throughput 增 3.3%，16K prefill 的索引 logits 4.80→3.30 ms/层。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/52769>) |
| [sgl-project/sglang#53267](https://github.com/sgl-project/sglang/pull/53267) | gfx950 Kimi-K3 attention residual 按两行 tile 归约。 | 算子侧：采样与归约 / Reduce（Triton · AMD ROCm） [Triton实现](<https://github.com/sgl-project/sglang/blob/39013d21c8f8df70105bd09e952e322758fe9eef/python/sglang/kernels/ops/attention/attn_res_hip.py>) | 高难度 | Ascend 已有 residual reduce 路径，需针对 rank 内 bank 行数和片上容量实现二行 tile 与在线 softmax。 | **高收益（微基准）**：MI355X 的 Kimi K3.1 读取 microbenchmark 在 320–720 tokens 降时约 22%–23%，32 会话 E2E 在噪声内。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53267>) |
| [sgl-project/sglang#51469](https://github.com/sgl-project/sglang/pull/51469) | 调优 AMD Diffusion tile 并减少 FLUX.2 attention 输出搬运。 | 框架侧：权重与适配器 / 量化执行路径；框架侧：多模态与池化 / 扩散管线 | 高难度 | 需目标扩散管线、NPU GEMM 调优以及 attention 输出 buffer 契约，AITER tile 只能作对照。 | **中收益**：gfx1250 上 FLUX.2-dev 720p 的 E2E 比 #51155 再降 13.1%，包含 TDM tile 和消除 attention 拷贝。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/51469>) |
| [sgl-project/sglang#50910](https://github.com/sgl-project/sglang/pull/50910) | AMD FLUX.2 双 rank KV gather 以 IPC 替换部分通信。 | 框架侧：长序列 / Ulysses/SP；框架侧：CPU优化 / IPC | 无法适配（原实现） | ROCm IPC 与直接 peer copy 绑定 AMD，NPU 需实现同拓扑 HCCL/可用共享内存路径。 | **高收益（双 rank IPC）**：gfx1250 双 rank 的 FLUX.2 E2E 15.96→11.37 s，降 28.8%；需要 peer IPC 和同 socket 拓扑。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/50910>) |
| [sgl-project/sglang#50352](https://github.com/sgl-project/sglang/pull/50352) | 为 RTX PRO 6000 Server Edition 调优已有 block-FP8 GEMM。 | 框架侧：权重与适配器 / 量化执行路径 | 中难度 | 调优思路可复用，SM120 配置字典与 tile 参数需按 NPU GEMM 和量化布局重测。 | **待验证**：RTX PRO 6000 的 32×32 block-FP8 合成权重回放明显降时，缺少真实权重同配置对照。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/50352>) |
| [sgl-project/sglang#34394](https://github.com/sgl-project/sglang/pull/34394) | AMD DSA 合并 indexer wk 与 weights_proj 计算。 | 模型侧：Attention / DSA；模型侧：模型接入 / 权重映射 | 高难度 | 需在 NPU DSA 投影和 indexer cache ABI 中融合 wk 与权重投影，ROCm 的 scale/rounding 单独核对。 | **待验证**：MI355X TP4 的 GLM-5.2 单点 ITL 下降 4.2%–5.5%，对照同时包含 #40710；本 PR 局部增量约 5.4 µs/层。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/34394>) |
| [sgl-project/sglang#50244](https://github.com/sgl-project/sglang/pull/50244) | DFLASH top-k 验证通过通信稀疏 top-k 集合减少全量 logits 通信。 | 框架侧：投机推理 / D-Flash；算子侧：采样与归约 / Logits处理（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/6a7eb7f2b66b1c2f2b0082826de2f3020176acbd/python/sglang/kernels/ops/speculative/dflash_sparse_verify.py>) | 高难度 | 目标已有 DFlash2 speculator，需接通 shard TopK、HCCL 稀疏归并与 NPU 接受算子。 | **中收益**：4×GB300 的 Muse Spark NVFP4+DFlash2 在 C1 TPOT 2.82→2.66 ms（降 5.7%），吞吐 +4.6%，高并发增幅较小。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/50244>) |

共 **36 个性能增强 PR**。适配等级：无需适配 **0** 个、低难度 **1** 个、中难度 **15** 个、高难度 **15** 个、无法适配（原实现） **5** 个、待复核 **0** 个。

性能收益分级：高收益 **9** 个、中收益 **11** 个、低收益 **5** 个、收益混合 **1** 个、负收益 **0** 个、待验证 **10** 个、无直接收益 **0** 个。

## 排除与待复核

| PR | 分类 | 理由 |
| --- | --- | --- |
| [vllm-project/vllm#70868](https://github.com/vllm-project/vllm/pull/70868) | 维护 | 更新 AGENTS.md 和项目协作说明。 |
| [vllm-project/vllm#70869](https://github.com/vllm-project/vllm/pull/70869) | 维护 | 增加 CLAUDE.md 引用 stub 和对应检查。 |
| [vllm-project/vllm#71113](https://github.com/vllm-project/vllm/pull/71113) | 维护 | 添加 Ergo 部署 recipe YAML。 |
| [vllm-project/vllm#70884](https://github.com/vllm-project/vllm/pull/70884) | 维护 | 重写 PR 模板及相关仓库工作说明。 |
| [vllm-project/vllm#62861](https://github.com/vllm-project/vllm/pull/62861) | 维护 | 补充 sliding-window KV 跨 TP canonical round trip 测试。 |
| [vllm-project/vllm#69883](https://github.com/vllm-project/vllm/pull/69883) | 修复 | 修正已有 LHBNC 配置下 CPU offload 的非连续 head block stride 与错误输出。 |
| [vllm-project/vllm#71118](https://github.com/vllm-project/vllm/pull/71118) | 维护 | 切换 Ergo recipe 使用官方镜像。 |
| [vllm-project/vllm#62160](https://github.com/vllm-project/vllm/pull/62160) | 修复 | 修正 canonical KV 持久化对复制 GQA heads 的重复计数。 |
| [vllm-project/vllm#70982](https://github.com/vllm-project/vllm/pull/70982) | 维护 | 在 Intel Arc recipe 中排除不支持的 checkpoint。 |
| [vllm-project/vllm#70456](https://github.com/vllm-project/vllm/pull/70456) | 维护 | 调整 ROCm 调度测试的 BF16 reference 比较规则。 |
| [vllm-project/vllm#63916](https://github.com/vllm-project/vllm/pull/63916) | 修复 | 多媒体 URL 不可达后返回约定的 HTTP 422。 |
| [vllm-project/vllm#70981](https://github.com/vllm-project/vllm/pull/70981) | 维护 | 在 ROCm 镜像固定 amd-kernels 版本。 |
| [vllm-project/vllm#71138](https://github.com/vllm-project/vllm/pull/71138) | 维护 | 调整 ROCm CI 中 compile/passes 的测试清理频率。 |
| [vllm-project/vllm#70996](https://github.com/vllm-project/vllm/pull/70996) | 修复 | 允许平台按既有 row-parallel 规则在 all-reduce 后应用 bias，修复 LoRA 归约。 |
| [vllm-project/vllm#70972](https://github.com/vllm-project/vllm/pull/70972) | 维护 | 更新 context parallel 代码所有权及 reviewer。 |
| [vllm-project/vllm#70936](https://github.com/vllm-project/vllm/pull/70936) | 修复 | Simple CPU offload 命中时补齐共享前缀 junction 的 pin。 |
| [vllm-project/vllm#70991](https://github.com/vllm-project/vllm/pull/70991) | 维护 | 为 Intel CI 增加 PR 评论触发命令。 |
| [vllm-project/vllm#71201](https://github.com/vllm-project/vllm/pull/71201) | 修复 | GPU LoRA pin 失败时释放已经取得的 CPU pin。 |
| [vllm-project/vllm#65865](https://github.com/vllm-project/vllm/pull/65865) | 维护 | 更新 Zhenwu Kimi-K3.1-Pro recipe 参数。 |
| [vllm-project/vllm#71252](https://github.com/vllm-project/vllm/pull/71252) | 修复 | 缩短 Rust 共享内存名称，恢复 macOS 上已存在的 cache 模式。 |
| [vllm-project/vllm#71194](https://github.com/vllm-project/vllm/pull/71194) | 修复 | 在 parser 合成约束前校验用户原始 schema，修复 xgrammar 静默接受。 |
| [vllm-project/vllm#71094](https://github.com/vllm-project/vllm/pull/71094) | 修复 | 更换 Harmony token writer 并恢复 Rust 多轮工具 history 与 Python 的一致性。 |
| [vllm-project/vllm#71207](https://github.com/vllm-project/vllm/pull/71207) | 维护 | 在 Transformers v5 打开 Ultravox 音频比较测试。 |
| [vllm-project/vllm#65192](https://github.com/vllm-project/vllm/pull/65192) | 修复 | 在 FlashInfer IPC all-reduce 缺少 P2P 时返回清晰错误。 |
| [vllm-project/vllm#71019](https://github.com/vllm-project/vllm/pull/71019) | 修复 | 修复 DeepSeek V4 Rust renderer 对客户端文本中特殊拼写的编码。 |
| [vllm-project/vllm#71257](https://github.com/vllm-project/vllm/pull/71257) | 修复 | 修复 MiniCPM-V 4.7 视觉 merger 的设备不匹配。 |
| [vllm-project/vllm#71270](https://github.com/vllm-project/vllm/pull/71270) | 重构 | 将新增 token 的匹配策略移到 Tokenizer trait，现有调用点保持原模式。 |
| [vllm-project/vllm#71243](https://github.com/vllm-project/vllm/pull/71243) | 修复 | 把无法读取媒体的错误在产生处标为 Unprocessable，延续已有 422 合约。 |
| [vllm-project/vllm#71061](https://github.com/vllm-project/vllm/pull/71061) | 修复 | 对非法 top_k 和 stream_interval 及时返回 400。 |
| [vllm-project/vllm#71242](https://github.com/vllm-project/vllm/pull/71242) | 修复 | 将 Qwen4Exp QSA raw-key ring 容量对齐到 2 的幂。 |
| [vllm-project/vllm#71056](https://github.com/vllm-project/vllm/pull/71056) | 修复 | 修复 DeepSeek-V4.1 MoRIIO WRITE 拒绝无 Mamba 的循环缓存组。 |
| [vllm-project/vllm#70583](https://github.com/vllm-project/vllm/pull/70583) | 修复 | 对带特定 normalizer 的 SentencePiece 恢复 logprob token 前导空格。 |
| [vllm-project/vllm#69348](https://github.com/vllm-project/vllm/pull/69348) | 修复 | 按最大 PP stage 的内存占用计算 CPU offload 页，以消除各 stage 不一致。 |
| [vllm-project/vllm#59573](https://github.com/vllm-project/vllm/pull/59573) | 修复 | 文件暂存 open 失败时保护其他 writer 已持有的同名文件。 |
| [vllm-project/vllm#70759](https://github.com/vllm-project/vllm/pull/70759) | 重构 | 加入 commit_hits 接口作为后续系列基础，本提交不改变加载集合。 |
| [vllm-project/vllm#71088](https://github.com/vllm-project/vllm/pull/71088) | 修复 | Mistral Large 4 loader 校验跳过无关 KV cache 量化参数。 |
| [vllm-project/vllm#68753](https://github.com/vllm-project/vllm/pull/68753) | 维护 | 在 Intel XPU 打开四个既有测试。 |
| [vllm-project/vllm#71137](https://github.com/vllm-project/vllm/pull/71137) | 修复 | tracing availability 实际调用后端探测函数，提前给出启动错误。 |
| [vllm-project/vllm#70140](https://github.com/vllm-project/vllm/pull/70140) | 修复 | 按请求合并后的 processor kwargs 计算视觉 token 行。 |
| [vllm-project/vllm#66959](https://github.com/vllm-project/vllm/pull/66959) | 修复 | 共享滑窗缓存块不再被误判为写入而跳过卸载。 |
| [vllm-project/vllm#71022](https://github.com/vllm-project/vllm/pull/71022) | 重构 | 抽取 OpenAI 接口共享整数校验 helper。 |
| [vllm-project/vllm#71250](https://github.com/vllm-project/vllm/pull/71250) | 修复 | Molmo2 将图像/视频 patch 特征正确叠加到 token embedding。 |
| [vllm-project/vllm#51626](https://github.com/vllm-project/vllm/pull/51626) | 修复 | 修正公共 dtype 推断可能选择有损类型的问题。 |
| [vllm-project/vllm#71319](https://github.com/vllm-project/vllm/pull/71319) | 维护 | 把文档格式化提交加入 git blame 忽略表。 |
| [vllm-project/vllm#50677](https://github.com/vllm-project/vllm/pull/50677) | 修复 | 峰值输出吞吐按 token 而非 stream chunk 统计。 |
| [vllm-project/vllm#71072](https://github.com/vllm-project/vllm/pull/71072) | 修复 | 仅将影响形状的 EPLB 配置计入 autotune 缓存键，修复错误失效。 |
| [vllm-project/vllm#66993](https://github.com/vllm-project/vllm/pull/66993) | 修复 | DiffKV DCP 按 V 的输出维度分配临时张量。 |
| [vllm-project/vllm#67930](https://github.com/vllm-project/vllm/pull/67930) | 维护 | 在 ROCm recipe 生成命令中打开已有的 adaptive DSpark。 |
| [vllm-project/vllm#69078](https://github.com/vllm-project/vllm/pull/69078) | 修复 | 在 decode 前检查压缩图像文件大小，为既有媒体加载加入大小保护。 |
| [vllm-project/vllm#65510](https://github.com/vllm-project/vllm/pull/65510) | 重构 | 将既有 ReplaySSM tracker 插入 Mamba 页并简化管理，在现有路径中保留状态。 |
| [vllm-project/vllm#70345](https://github.com/vllm-project/vllm/pull/70345) | 修复 | Transformers backend 修复 converter 拆分量化权重的加载。 |
| [vllm-project/vllm#71302](https://github.com/vllm-project/vllm/pull/71302) | 修复 | Elastic EP 重建 Triton experts 时传入新版所需的 defer_finalize。 |
| [sgl-project/sglang#54423](https://github.com/sgl-project/sglang/pull/54423) | 维护 | 重新生成 DeepSeek V4 processor parity fixtures。 |
| [sgl-project/sglang#54468](https://github.com/sgl-project/sglang/pull/54468) | 维护 | 添加 Amazon Ergo 的 cookbook 和 CLI 部署 recipe。 |
| [sgl-project/sglang#54482](https://github.com/sgl-project/sglang/pull/54482) | 维护 | 修正 PD cache 测试对象生命周期并扩展 CPU CI 覆盖。 |
| [sgl-project/sglang#52938](https://github.com/sgl-project/sglang/pull/52938) | 重构 | 统一推测 verify worker 的 adjust/commit 及 tree/chain accept 生命周期。 |
| [sgl-project/sglang#54301](https://github.com/sgl-project/sglang/pull/54301) | 重构 | 重命名 P/D send_kv helper 并删除不再需要的 last_chunk 参数。 |
| [sgl-project/sglang#49854](https://github.com/sgl-project/sglang/pull/49854) | 重构 | 简化不超前执行时的 scheduler stream 放置。 |
| [sgl-project/sglang#50452](https://github.com/sgl-project/sglang/pull/50452) | 修复 | 统计时将已转换的 decode batch 报告为 decode。 |
| [sgl-project/sglang#54404](https://github.com/sgl-project/sglang/pull/54404) | 重构 | 统一采样 verify accept 和 launch state 字段名。 |
| [sgl-project/sglang#54523](https://github.com/sgl-project/sglang/pull/54523) | 重构 | 合并 decode transfer info 的 KV manager hook 并抽出发送 helper。 |
| [sgl-project/sglang#54483](https://github.com/sgl-project/sglang/pull/54483) | 维护 | 更新 AMD GLM-5.2/5.3 的 MXFP4 cookbook。 |
| [sgl-project/sglang#54266](https://github.com/sgl-project/sglang/pull/54266) | 维护 | 文档安装示例更新至 1.0.0。 |
| [sgl-project/sglang#54401](https://github.com/sgl-project/sglang/pull/54401) | 修复 | 在 Miles rollout 请求中补调用模型的 pre-queue hook。 |
| [sgl-project/sglang#53284](https://github.com/sgl-project/sglang/pull/53284) | 修复 | 修复 DeepGEMM MegaMoE 误走非标准 TopK 路由。 |
| [sgl-project/sglang#54349](https://github.com/sgl-project/sglang/pull/54349) | 维护 | 更新 SGLang NPU 模型教程与常见问题。 |
| [sgl-project/sglang#54541](https://github.com/sgl-project/sglang/pull/54541) | 维护 | 同步文档博客卡片。 |
| [sgl-project/sglang#51709](https://github.com/sgl-project/sglang/pull/51709) | 修复 | 防止 torch.compile 非预期克隆 GDN state/KV pools。 |
| [sgl-project/sglang#53029](https://github.com/sgl-project/sglang/pull/53029) | 修复 | 修复 sglang-cpu 安装的平台自动检测。 |
| [sgl-project/sglang#52712](https://github.com/sgl-project/sglang/pull/52712) | 修复 | Dynamo KV events 保留调用方 cache namespace。 |
| [sgl-project/sglang#54528](https://github.com/sgl-project/sglang/pull/54528) | 重构 | 在采样 pipeline 统一 verify facts 和 watermark 后阶段。 |
| [sgl-project/sglang#48620](https://github.com/sgl-project/sglang/pull/48620) | 修复 | 修复既有 AMD DeepSeek-V4.1 路径误用 CUDA FP8 header 和范围。 |
| [sgl-project/sglang#53545](https://github.com/sgl-project/sglang/pull/53545) | 修复 | GPU 容量不足时让 Qwen-Image 2.1 auto placement 正确流式加载 DiT。 |
| [sgl-project/sglang#53555](https://github.com/sgl-project/sglang/pull/53555) | 修复 | 为既有 FP8 quant 入口补 native fallback，避免 OOT backend 走到未定义函数。 |
| [sgl-project/sglang#54529](https://github.com/sgl-project/sglang/pull/54529) | 重构 | 用 VerifyRows 封装每次 verify 的行数据。 |
| [sgl-project/sglang#54557](https://github.com/sgl-project/sglang/pull/54557) | 维护 | 恢复堆叠 PR 的 Base 和 Extra 测试 workflow。 |
| [sgl-project/sglang#52124](https://github.com/sgl-project/sglang/pull/52124) | 修复 | Rust chat 正确保留 Gemma 4 必需的特殊 token。 |
| [sgl-project/sglang#51829](https://github.com/sgl-project/sglang/pull/51829) | 修复 | 调度前拒绝 Gemma 4 形状非法的视觉特征。 |
| [sgl-project/sglang#51717](https://github.com/sgl-project/sglang/pull/51717) | 修复 | Gemma 4 恢复视频抽帧对应的原始时间戳。 |
| [sgl-project/sglang#50194](https://github.com/sgl-project/sglang/pull/50194) | 修复 | 修复 SM100 split-K epilogue 集群同步；扩大内部 M bound 参数能力。 |
| [sgl-project/sglang#52024](https://github.com/sgl-project/sglang/pull/52024) | 修复 | 修复 ModelOpt checkpoint 未正确走 weight cache loader。 |
| [sgl-project/sglang#54271](https://github.com/sgl-project/sglang/pull/54271) | 维护 | 使用页面标签调整 cookbook 的导航与模板。 |
| [sgl-project/sglang#53648](https://github.com/sgl-project/sglang/pull/53648) | 维护 | 补齐 attention projection 测试配置 norm_type。 |
| [sgl-project/sglang#54360](https://github.com/sgl-project/sglang/pull/54360) | 修复 | AMD monokernel 保留 GDN verify 快照。 |
| [sgl-project/sglang#54527](https://github.com/sgl-project/sglang/pull/54527) | 修复 | 在 UMA 组合下为 Kimi K3.1 选择兼容的 flashmla_kv。 |
| [sgl-project/sglang#54462](https://github.com/sgl-project/sglang/pull/54462) | 修复 | MAGI startup 校验 checkpoint 与模型架构和 stage config 一致。 |
| [sgl-project/sglang#48428](https://github.com/sgl-project/sglang/pull/48428) | 修复 | 修复 ROCm 上大尺寸 deterministic mean 的 grid 上限。 |
| [sgl-project/sglang#44701](https://github.com/sgl-project/sglang/pull/44701) | 修复 | deterministic 推理禁用冲突的 mixed chunked prefill。 |
| [sgl-project/sglang#54564](https://github.com/sgl-project/sglang/pull/54564) | 修复 | 修复 sglang-cpu 安装时 simulator 平台选择。 |
| [sgl-project/sglang#54597](https://github.com/sgl-project/sglang/pull/54597) | 维护 | 让多模态 routed-expert 测试使用稳定的非推测算法。 |
| [sgl-project/sglang#51588](https://github.com/sgl-project/sglang/pull/51588) | 修复 | CUDA 图捕获时及时初始化 custom all-reduce communicator。 |
| [sgl-project/sglang#51429](https://github.com/sgl-project/sglang/pull/51429) | 维护 | 按模型为 megakernel CI 选择 GB300 或 B300。 |
| [sgl-project/sglang#49683](https://github.com/sgl-project/sglang/pull/49683) | 修复 | speculative 打开时拒绝既有不支持的 input_embeds 输入组合。 |
| [sgl-project/sglang#54599](https://github.com/sgl-project/sglang/pull/54599) | 维护 | 调整 deep-ep-v25 cu134 wheel 构建的 PyTorch 来源。 |
| [sgl-project/sglang#54558](https://github.com/sgl-project/sglang/pull/54558) | 维护 | 调整 CI 成员权限配置。 |
| [sgl-project/sglang#54390](https://github.com/sgl-project/sglang/pull/54390) | 修复 | Rust request log 剥离参数后清掉已空的 custom_params 字段。 |
| [sgl-project/sglang#50380](https://github.com/sgl-project/sglang/pull/50380) | 维护 | 切换 sglang-kernel 的 wheel 发布构建配置。 |
| [sgl-project/sglang#54611](https://github.com/sgl-project/sglang/pull/54611) | 维护 | 升级 sgl-kernel 包版本到 0.4.12。 |
| [sgl-project/sglang#54365](https://github.com/sgl-project/sglang/pull/54365) | 维护 | 对齐 Ascend 单测目录和测试约定。 |
| [sgl-project/sglang#54590](https://github.com/sgl-project/sglang/pull/54590) | 维护 | 清理无人使用的 NPU Base CPU coverage CI。 |
| [sgl-project/sglang#49680](https://github.com/sgl-project/sglang/pull/49680) | 修复 | Mistral EAGLE draft prefill 使用正确的多模态 embedding。 |
| [sgl-project/sglang#52076](https://github.com/sgl-project/sglang/pull/52076) | 修复 | 释放 weight cache daemon 的 NCCL communicator 后再服务。 |
| [sgl-project/sglang#51272](https://github.com/sgl-project/sglang/pull/51272) | 修复 | 避免长 GC 通知回调扫描整个堆。 |
| [sgl-project/sglang#54616](https://github.com/sgl-project/sglang/pull/54616) | 维护 | 调整 CI 权限冷却配置。 |
| [sgl-project/sglang#54603](https://github.com/sgl-project/sglang/pull/54603) | 维护 | 修复 pipeline-parallel HiCache 测试里的 Mooncake 启动步骤。 |
| [sgl-project/sglang#50985](https://github.com/sgl-project/sglang/pull/50985) | 维护 | 新增 DeepSeek-V4.1 的 Ascend 部署文档和 cookbook。 |
| [sgl-project/sglang#50382](https://github.com/sgl-project/sglang/pull/50382) | 维护 | 调整 sgl-deep-ep 的 cu134 wheel 构建。 |
| [sgl-project/sglang#54238](https://github.com/sgl-project/sglang/pull/54238) | 修复 | PP 发送前置 chunk 之前等待本 chunk forward 完成。 |
| [sgl-project/sglang#54598](https://github.com/sgl-project/sglang/pull/54598) | 维护 | 发布 sgl-fa3 cu134 wheel，更新构建所用 PyTorch。 |
| [sgl-project/sglang#54629](https://github.com/sgl-project/sglang/pull/54629) | 维护 | PR 声明更新 cookbook 生成索引，实际合入提交与首父提交的 Git 树一致。 |
| [sgl-project/sglang#54386](https://github.com/sgl-project/sglang/pull/54386) | 修复 | HiCache 在 cgroup 数据不可见时正确退化到 host 内存查询。 |
| [sgl-project/sglang#50383](https://github.com/sgl-project/sglang/pull/50383) | 维护 | 调整 sgl-flash-mla 的 cu134 wheel 发布配置。 |
| [sgl-project/sglang#54614](https://github.com/sgl-project/sglang/pull/54614) | 维护 | 给 CI 添加 weight cache daemon 重跑组。 |
| [sgl-project/sglang#50275](https://github.com/sgl-project/sglang/pull/50275) | 维护 | 升级 MUSA Docker/Python/PyTorch，并对齐相关依赖和兼容路径。 |
| [sgl-project/sglang#54356](https://github.com/sgl-project/sglang/pull/54356) | 维护 | 为 NPU GLM-5.3 PD/DCP 测试加 warmup 超时。 |
| [sgl-project/sglang#54619](https://github.com/sgl-project/sglang/pull/54619) | 维护 | 恢复 AMD GLM-5.2 的 MI355X MXFP4 Gluon recipe。 |
| [sgl-project/sglang#53035](https://github.com/sgl-project/sglang/pull/53035) | 修复 | S3 connector 正确翻页获取全部对象。 |
| [sgl-project/sglang#54612](https://github.com/sgl-project/sglang/pull/54612) | 修复 | AMD HiCache host pool 按可用 GTT 上限分配。 |
| [sgl-project/sglang#53995](https://github.com/sgl-project/sglang/pull/53995) | 修复 | 为跨 rank 一致的恢复前缀正确获取其 trailing-window 租约。 |
| [sgl-project/sglang#52758](https://github.com/sgl-project/sglang/pull/52758) | 修复 | 原子发布 Transformers 动态模块缓存，避免其他线程读半文件。 |
| [sgl-project/sglang#51720](https://github.com/sgl-project/sglang/pull/51720) | 修复 | PP/attention CP 统一 abort 与 error 的跨 rank 状态。 |
| [sgl-project/sglang#48875](https://github.com/sgl-project/sglang/pull/48875) | 修复 | 恢复带已缓存前缀的 AMD GLM-5.3-Flash Breakable Graph replay。 |
| [sgl-project/sglang#50950](https://github.com/sgl-project/sglang/pull/50950) | 修复 | 修复 AMD Gluon 的 Triton 3.9 API 兼容。 |
| [sgl-project/sglang#50949](https://github.com/sgl-project/sglang/pull/50949) | 修复 | 修复 AMD mxfp4 quant 在 Triton 3.9 的 scale column rank。 |
| [sgl-project/sglang#52749](https://github.com/sgl-project/sglang/pull/52749) | 修复 | 修复 ROCm KDA fused verify 的循环执行。 |
| [sgl-project/sglang#54453](https://github.com/sgl-project/sglang/pull/54453) | 维护 | 测试改为从下载的 shard 读取 Qwen parity 数据。 |
| [sgl-project/sglang#54439](https://github.com/sgl-project/sglang/pull/54439) | 修复 | 合并每 rank 的已有 FlashInfer autotune cache，避免缓存丢失。 |
| [sgl-project/sglang#54636](https://github.com/sgl-project/sglang/pull/54636) | 修复 | prefill 图重放时恢复 request IDs。 |
| [sgl-project/sglang#53996](https://github.com/sgl-project/sglang/pull/53996) | 修复 | 给 Rust toolchain 探测加等待上限，避免 rustup 阻塞启动。 |
| [sgl-project/sglang#54714](https://github.com/sgl-project/sglang/pull/54714) | 修复 | 修复采样 pipeline 重命名后 DFlash sparse verify 的调用。 |
| [sgl-project/sglang#50828](https://github.com/sgl-project/sglang/pull/50828) | 重构 | 重用 JIT 量化 helper，移除死代码并收拢 TensorMatcher 校验。 |
