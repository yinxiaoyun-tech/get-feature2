# 上游推理特性日报 · 2026-12-02

统计时区为 `Asia/Shanghai`。GitHub 合入时间窗口为 `[2026-12-01T16:00:00Z, 2026-12-02T16:00:00Z)`（UTC）。

采用截至 2026-12-03 GitHub 标记为 Latest 的正式版 vLLM-Ascend `v0.30.0`（`c09d3e20b9c45c80b34ae3781440d90904a44023`），配套 vLLM `v0.30.0`（`ced6857afa0ea7b2e3f0846a62e1394e90f15607`）。版本依赖为 CANN 9.2.1、PyTorch 2.10.0 和 torch_npu 2.10.0.post7。用户实际硬件与部署设置未指定，本次结论为静态判断；已有官方部署证据注明具体范围。

[Ascend 正式版发布说明](<https://github.com/vllm-project/vllm-ascend/releases/tag/v0.30.0>)、[Ascend 运行时依赖](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/requirements.txt>)、[配套 vLLM 版本](<https://github.com/vllm-project/vllm/releases/tag/v0.30.0>)

- vLLM 83 个 PR 全部合入 main。SGLang 124 个 PR 包括 main 122 个、sglang-miles 2 个。两个仓库均按北京时间上下半天核对 GitHub 计数。
- 全部 207 个 PR 已覆盖。113 项使用 GitHub PR diff，93 项用官方 Git 历史对首父提交的差异补充，SGLang #54629 的合入提交与首父提交的树相同。捕获清单记录差异来源和合入 SHA。
- 统计口径计入新增运行模式、设备支持、前端与工程能力。仅改进现有路径的性能单列；仅更新 recipe、文档或测试归为维护。

| 仓库 | 查询状态 | 合入 | 差异可读 | 元数据缺失 | 特性 | 性能增强 | 修复 | 维护 | 重构 | 移除 | 待复核 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `vllm-project/vllm` | 完成 | 83 | 83 | 0 | 19 | 12 | 31 | 17 | 4 | 0 | 0 |
| `sgl-project/sglang` | 完成 | 124 | 124 | 0 | 21 | 24 | 41 | 30 | 8 | 0 | 0 |

## 适配优先项

- 已有正式版路径。DeepSeek-V4.1-Flash 在 Ascend 950DT 可按官方指南使用 Memcache DRAM KV Pool，采用 bulk 模式。SGLang HiCache L2 的内存布局与 DSpark 组合需独立验证。[SGLang #53204](https://github.com/sgl-project/sglang/pull/53204) · [Ascend 950DT 指南](https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/docs/source/tutorials/models/DeepSeek-V4.1-Flash.md#L1618)
- 可用配套 vLLM 的现有接口。Cohere `/v2/embed` 已在正式版 vLLM v0.30.0 注册；实际模态与输出格式取决于所部署的 Ascend embedding 模型。[SGLang #48033](https://github.com/sgl-project/sglang/pull/48033) · [配套 vLLM API](https://github.com/vllm-project/vllm/blob/v0.30.0/vllm/entrypoints/pooling/embed/api_router.py#L47)
- 优先验证新接口和 KV 接入。Responses `min_tokens` 适合随配套上游版本同步；CPU KV 保留租约和混合模型 lazy offload 细粒度命中需要核对 Ascend manager 和缓存布局。[vLLM #71191](https://github.com/vllm-project/vllm/pull/71191) · [vLLM #70151](https://github.com/vllm-project/vllm/pull/70151) · [vLLM #71032](https://github.com/vllm-project/vllm/pull/71032)
- 重点跟踪 NPU 跨框架特性。GLM-5.3-Flash 的量化 KPool 是索引缓存，不应与正式版已有的 C8 主 KV 混用证据；MoE 多 A2A 共享专家融合要对照 Ascend 自身通信与槽映射。[SGLang #53662](https://github.com/sgl-project/sglang/pull/53662) · [SGLang #49341](https://github.com/sgl-project/sglang/pull/49341)
- 性能改进单列。Qwen3.8-Flash-Next QSA prefill 在 Ascend 上按 TP 分摊 Indexer 和稀疏 attention，适合对照目标 QSA/TP 实现做基准。[SGLang #52834](https://github.com/sgl-project/sglang/pull/52834)

## 特性与 Ascend 评估

### CPU KV 保留租约 · [vllm-project/vllm#70151](https://github.com/vllm-project/vllm/pull/70151)

请求可以用 cpu.retain/cpu.release 提示 CPU tier 尽力延迟淘汰指定 KV。

**未发现支持 · 小范围适配 · 静态分析**。上游在 CPU primary 和 tiering manager 处理租约。Ascend Simple offload 拥有独立 worker 和缓存管理，需确认目标 manager 能否沿用。

- 依赖或阻塞。需要 ReqContext.kv_hints、租约到期与内存压力下的行为约定。
- 下一步。制造同一前缀的两次请求和内存挤压，测试续租、释放和逐出。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/70151>)、[Ascend Simple CPU offload](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/simple>)、[配套 vLLM CPU KV manager](<https://github.com/vllm-project/vllm/blob/v0.30.0/vllm/v1/kv_offload/cpu/manager.py>)

### XPU NIXL 的 UCX ze_ipc 传输 · [vllm-project/vllm#60025](https://github.com/vllm-project/vllm/pull/60025)

Intel XPU 的 P/D NIXL KV 传输可使用 UCX Level Zero IPC。

**未发现支持 · 目标基线不可用 · 静态分析**。该传输依赖 Intel Level Zero IPC。Ascend 正式版已有自己的 Mooncake 等 KV 传输路径。

- 依赖或阻塞。ze_ipc 及对应 UCX 构建针对 XPU。
- 下一步。在需要同类 P/D 时，用 Ascend Mooncake 验证同机到跨机的 KV 命中与回退。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/60025>)、[Ascend P/D 传输](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/distributed/kv_transfer/kv_p2p/mooncake/connector.py>)

### CPU encoder 缓存事件 · [vllm-project/vllm#70932](https://github.com/vllm-project/vllm/pull/70932)

ECCPUConnector 在 CPU encoder 缓存就绪和逐出时发布 ECStored/ECRemoved。

**未发现支持 · 小范围适配 · 静态分析**。Ascend 的 ECMemcacheConnector 是一条独立实现。可借用事件格式和完成时机，目标版本未发现对应的 CPU EC 事件。

- 依赖或阻塞。依赖上游 EC event stream #67030；异步保存失败不得先发布缓存命中。
- 下一步。验证一次成功写入、失败写入和 FIFO 逐出，观察三组事件。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/70932>)、[Ascend EC connector](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/distributed/ec_transfer/ec_memcache_connector.py>)

### Reflection Beam LoRA · [vllm-project/vllm#65764](https://github.com/vllm-project/vllm/pull/65764)

为 Reflection Beam 的 NVIDIA 和 ROCm 实现添加模型级 LoRA，调整绕过 adapter 的融合路径。

**未发现支持 · 较大改造 · 静态分析**。Ascend 有 Punica LoRA 后端；目标 v0.30.0 的支持矩阵未见该模型的部署条目，需先解决 Beam 基座接入。

- 依赖或阻塞。核对 qkv/门控投影的权重映射、融合路径和模型在目标 NPU 上的可运行性。
- 下一步。先跑 Beam 基准 BF16，再比较加载与卸载一个 adapter 前后的 logits。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/65764>)、[Ascend LoRA](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/lora>)、[目标模型矩阵](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/docs/source/user_guide/support_matrix/supported_models.md>)、[目标配套模型注册表](<https://github.com/vllm-project/vllm/blob/v0.30.0/vllm/model_executor/models/registry.py>)

### Responses API 最小生成长度 · [vllm-project/vllm#71191](https://github.com/vllm-project/vllm/pull/71191)

Python /v1/responses 将 min_tokens 传入采样参数。

**未发现支持 · 随上游版本接入 · 静态分析**。改动集中在 Responses protocol 和参数转换。目标配套 vLLM v0.30.0 的协议未声明 min_tokens，可以随配套 vLLM 同步。

- 依赖或阻塞。需要同步协议字段和采样转换，核对 tokenizer 和 stop 行为。
- 下一步。用易早停请求分别验证 min_tokens=0 与 min_tokens>0，覆盖 streaming。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/71191>)、[目标 Responses protocol](<https://github.com/vllm-project/vllm/blob/v0.30.0/vllm/entrypoints/openai/responses/protocol.py>)

### Rust 前端兼容 Messages API · [vllm-project/vllm#64998](https://github.com/vllm-project/vllm/pull/64998)

Rust 前端新增 /v1/messages 与 /v1/messages/count_tokens，支持流式和非流式。

**无法确认 · 随上游版本接入 · 静态分析**。共享 lowering 和渲染由 Rust frontend 实现。可随新版前端接入，Ascend worker 组合要验证。

- 依赖或阻塞。需确认 Rust 前端和目标 NPU Python worker 的协议兼容。
- 下一步。用同一目标模型跑 count_tokens、普通消息和流式工具调用。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/64998>)

### PaddleOCR-VL 语言及视觉 LoRA · [vllm-project/vllm#70955](https://github.com/vllm-project/vllm/pull/70955)

增加 SupportsLoRA，并连接语言层、SigLIP 视觉塔和 mlp_AR projector 的 PEFT adapter。

**未发现支持 · 目标基线不可用 · 静态分析**。vLLM-Ascend v0.30.0 模型文档已将 PaddleOCR-VL 标记为停止支持。上游新 LoRA 接口不足以恢复该模型及适配器的目标部署。

- 依赖或阻塞。需要选择仍支持基座模型的 Ascend 版本或维护独立适配，并提供目标 LoRA 测试。
- 下一步。在确有部署需求时，先选定维护中的基座路径，分别验证语言、视觉和 projector adapter。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/70955>)、[目标 PaddleOCR-VL 说明](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/docs/source/tutorials/models/PaddleOCR-VL.md>)

### LLaVA-NeXT 设备端归一化 · [vllm-project/vllm#70615](https://github.com/vllm-project/vllm/pull/70615)

LLaVA-NeXT 与视频变体传入 uint8 像素，以模型端执行 mm_device_do_normalize。

**无法确认 · 小范围适配 · 静态分析**。共享 torch 算术可以验证能否经 NPU runner。需分别检查图像和视频张量输入、设备转移与数据类型。

- 依赖或阻塞。依赖通用设备归一化 #50411 及所用 LLaVA 模型路径。
- 下一步。在目标 NPU 比较开关两种像素张量、对数概率和视频输出。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/70615>)、[Ascend runner](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/worker/model_runner_v1.py>)

### AutoRound MXFP8 IPC 预处理权重 · [vllm-project/vllm#71237](https://github.com/vllm-project/vllm/pull/71237)

INC MXFP8 scheme 将选中 kernel 的预处理权重能力接通 vLLM preload。

**未发现支持 · 较大改造 · 静态分析**。Ascend 的 MXFP8 量化路径有独立算子选择和权重布局。需要为真实选中的 NPU kernel 声明并验证预处理复用。

- 依赖或阻塞。需要对齐 IPC 安装、scale 布局、量化方案和进程间内存生命周期。
- 下一步。在有 MXFP8 支持的 NPU 上比较冷启动与预处理缓存重载的权重和 logits。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/71237>)、[目标量化实现](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/quantization>)

### 混合模型 lazy CPU KV 细粒度命中 · [vllm-project/vllm#71032](https://github.com/vllm-project/vllm/pull/71032)

Lazy SimpleCPUOffloadConnector 可复用 Mamba align 混合前缀末尾的细粒度 CPU cache block。

**部分支持 · 小范围适配 · 静态分析**。Ascend 提供 Mamba 前缀缓存和 Simple CPU offload 基础。需要核对目标 offload manager 与 MRV1/MRV2 的部分 hash 命中契约。

- 依赖或阻塞。核对 Qwen3.5 等混合模型的 attention block、recurrent state 与 prefix_match_unit。
- 下一步。复现边界跨 576 到 640 tokens 的前缀复用，验证命中计数和输出一致。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/71032>)、[Ascend Simple CPU offload](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/simple>)、[目标发布说明](<https://github.com/vllm-project/vllm-ascend/releases/tag/v0.30.0>)

### Rust Harmony parser 约束 gpt-oss 输出 · [vllm-project/vllm#71095](https://github.com/vllm-project/vllm/pull/71095)

Rust gpt-oss 经统一 parser 支持必选或指定工具约束，并把结构化输出组合进最终回答通道。

**无法确认 · 随上游版本接入 · 静态分析**。可随新版 Rust frontend 启用。该变更是前端解析和约束逻辑，目标组合还要验证模型和 xgrammar 后端。

- 依赖或阻塞。依赖配套 native Harmony renderer #71094，并注意 #71194 的约束校验。
- 下一步。使用带 reasoning 的 gpt-oss 请求验证 tool_choice required 与 JSON schema。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/71095>)

### SigLIP 设备端归一化 · [vllm-project/vllm#70985](https://github.com/vllm-project/vllm/pull/70985)

把 SigLIP 与固定分辨率 SigLIP2 的图片归一化接入模型端，使用 uint8 输入。

**部分支持 · 小范围适配 · 静态分析**。目标正式版已经提供 SigLIP2 部署路线，该变化扩展的是预处理路径。要确认上游共享实现与 Ascend 支持的 SigLIP 变体吻合。

- 依赖或阻塞。依赖 #50411，核对有无目标模型覆盖和 NPU 图编译兼容。
- 下一步。用固定分辨率图像比较 CPU 与 NPU 归一化的 embedding 和相似度排序。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/70985>)、[目标发布说明](<https://github.com/vllm-project/vllm-ascend/releases/tag/v0.30.0>)

### 长前缀 prefill 压测 connector · [vllm-project/vllm#70109](https://github.com/vllm-project/vllm/pull/70109)

新增 PrefillBenchConnector，用合成已缓存前缀隔离 prefill 性能。

**无法确认 · 小范围适配 · 静态分析**。Connector 复用 vLLM 的 benchmark/缓存接口。在目标 P/D 中使用前，需要看到 NPU 预分配和 attention 后端能处理合成缓存。

- 依赖或阻塞。合成 KV 的填充、prefix block 规格、模型 attention 形式及 MRV 版本需核对。
- 下一步。用一个真实长前缀和一个模拟长前缀对比 prefill 的 token 计数和耗时区间。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/70109>)

### CLIP 设备端归一化 · [vllm-project/vllm#70974](https://github.com/vllm-project/vllm/pull/70974)

为 CLIP embedding pipeline 接通 uint8 像素和设备端归一化。

**无法确认 · 小范围适配 · 静态分析**。归一化逻辑可以复用共享运算，但目标基线上的 CLIP 模型与 NPU 执行路径需要核对。

- 依赖或阻塞。依赖通用预处理 #50411 及 CLIP 图像 encoder 支持。
- 下一步。比较相同图像两种归一化配置的 embedding，以及 host 到设备传输量。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/70974>)

### Intel XPU FP8 W8A8 batch invariance · [vllm-project/vllm#70488](https://github.com/vllm-project/vllm/pull/70488)

Intel XPU 首次对 block-wise FP8 W8A8 启用 batch-invariant 推理。

**部分支持 · 较大改造 · 静态分析**。Ascend v0.30.0 有 Qwen3.5 batch invariance 的对应说明。此 PR 使用 Intel/XPU 的 FP8 Triton 路径，目标 FP8 block 方案须独立验证。

- 依赖或阻塞。依赖确定性 FP8 GEMM 与固定归约顺序，需按芯片和模型核对。
- 下一步。用同一 prompt 组成不同大小和顺序的 batch，逐 token 比较 logits。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/70488>)、[目标发布说明](<https://github.com/vllm-project/vllm-ascend/releases/tag/v0.30.0>)

### 离线 pooling 多模态参数 · [vllm-project/vllm#69357](https://github.com/vllm-project/vllm/pull/69357)

离线 pooling/render 支持请求级 processor kwargs、media I/O kwargs 和 cache_salt。

**未发现支持 · 随上游版本接入 · 静态分析**。入口层和 renderer 增强。目标基线上应核对 pooling 模型支持和 Python 输入契约是否完整。

- 依赖或阻塞。依赖配套 vLLM 接口更新，需同时核对媒体处理与 prefix cache 键。
- 下一步。验证含图片的离线 embedding/scoring，请求修改 processor 参数和 cache_salt 时确保输出或命中按预期变化。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/69357>)、[配套 vLLM 源码](<https://github.com/vllm-project/vllm/tree/v0.30.0/vllm/entrypoints>)

### Mamba/KDA 公共块边界检查点 · [vllm-project/vllm#70838](https://github.com/vllm-project/vllm/pull/70838)

混合缓存保留最新公共边界的 decode recurrent state，续写可以从与 attention 对齐的边界命中。

**部分支持 · 小范围适配 · 静态分析**。Ascend 已有混合前缀缓存与 GDN/KDA 运行路径。目标 worker 需与新版 scheduler 的状态块释放/持有约定一致。

- 依赖或阻塞。依赖 #67053 一类前序 sparse retention 逻辑；新增状态块预算需核对。
- 下一步。从跨多个公共块的生成历史续写，验证重算量、state 数值与空间峰值。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/70838>)、[目标发布说明](<https://github.com/vllm-project/vllm-ascend/releases/tag/v0.30.0>)、[Ascend worker](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/worker/model_runner_v1.py>)

### Transformers 后端保留模型原生 causal 输出头 · [vllm-project/vllm#61276](https://github.com/vllm-project/vllm/pull/61276)

可运行带自定义投影、激活或归一化流程的原生 ForCausalLM 输出头，同时保留简单头的快速路径。

**未发现支持 · 随上游版本接入 · 静态分析**。这是通用模型后端变更；可跟随配套版本。目标 NPU 需验证复杂 head 的 dtype、算子与分布式 logit 聚合。

- 依赖或阻塞。依赖 Transformers 版本、目标模型的 head 实现和 NPU 算子覆盖。
- 下一步。选择一个自定义 head 与一个普通 head，将输出 logits 对比 Transformers reference。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/61276>)、[目标 Transformers 后端](<https://github.com/vllm-project/vllm/tree/v0.30.0/vllm/model_executor/models/transformers>)

### Rust 多模态 Generate 纯 KV 解码 · [vllm-project/vllm#71029](https://github.com/vllm-project/vllm/pull/71029)

把 Python #70011 的纯 KV 解码能力接入 Rust /inference/v1/generate，接受 metadata-only 多模态请求。

**部分支持 · 小范围适配 · 静态分析**。Ascend 具备 P/D 和 EC connector 基础。Rust 入口仍需组合新版 renderer、metadata-only 协议及目标 Mooncake 路径验证。

- 依赖或阻塞。依赖 #70011 和 #68274，关键是远端缓存完整性及缺块回退。
- 下一步。在 Ascend P/D 生产同一图像的 KV，用 Rust D 端复测完整命中和故意缺块的两种情形。
- 证据。[上游变更](<https://github.com/vllm-project/vllm/pull/71029>)、[Python 前置变更](<https://github.com/vllm-project/vllm/pull/70011>)、[Ascend EC connector](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/distributed/ec_transfer/ec_memcache_connector.py>)

### 混合缓存 prompt-only 检查点策略 · [sgl-project/sglang#46683](https://github.com/sgl-project/sglang/pull/46683)

允许混合前缀缓存只保存 prompt 检查点，跳过可复用 decode 检查点跟踪。

**部分支持 · 较大改造 · 静态分析**。目标具备混合缓存，发布说明未覆盖这个策略。要移植需同步定义 decode 时继续推进的 live states、可发布检查点及调度语义。

- 依赖或阻塞。SGLang 的 RadixCache/extra_buffer 和 vLLM 的 cache block 管理不同。
- 下一步。对同一模型验证 prompt-only 模式与默认模式输出一致，再检查 fork、续写时的命中变化。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/46683>)、[目标混合缓存能力](<https://github.com/vllm-project/vllm-ascend/releases/tag/v0.30.0>)

### DFly grammar 与自定义 logit processor · [sgl-project/sglang#54409](https://github.com/sgl-project/sglang/pull/54409)

DFly verify 接收 json_schema、regex、EBNF、structural tag 和需候选前缀的 logit processor。

**无法确认 · 较大改造 · 静态分析**。改动绑定 SGLang HostVerifyTree 和 DFly worker。需要在目标推测解码器实现逐候选的约束和状态提交。

- 依赖或阻塞。先确认目标基线是否承载 DFly 及 grammar mask 的完整支持。
- 下一步。对 grammar 导致提前截断的 case，对比普通解码和 DFly 的 token 序列。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/54409>)、[目标推测解码能力](<https://github.com/vllm-project/vllm-ascend/releases/tag/v0.30.0>)

### 扩散 rollout 顶层采样字段 · [sgl-project/sglang#54522](https://github.com/sgl-project/sglang/pull/54522)

在 sglang-miles 的 rollout route 接受 quality、guidance_scale_2 和 flow_shift，并拒绝未知顶层键。

**未发现支持 · 目标基线不可用 · 静态分析**。目标 vLLM-Ascend 的 LLM 服务与 SGLang Miles 扩散 rollout API 属不同管线。

- 依赖或阻塞。需要承载对应扩散训练、采样与 rollout 接口的产品。
- 下一步。对选定扩散框架分别验证 schema、未知字段和实际采样参数生效。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/54522>)

### NVIDIA HND KV 写入与 HiCache · [sgl-project/sglang#53186](https://github.com/sgl-project/sglang/pull/53186)

补齐 FP8 HND KV 写入并首次让 HiCache 接入 HND device pool。

**无法确认 · 较大改造 · 静态分析**。代码面向 NVIDIA writers 和 SGLang HiCache。Ascend 已有独立 KV 布局与 KV Pool，应按维度、scale、stride 和页面契约分别对照。

- 依赖或阻塞。当前 SGLang 实现依赖 CUDA 写入与 mover，目标不应直接共享底层页。
- 下一步。选择相同 head_dim 的模型，验证目标 KV 写入/重载和 layout 转换的正确性。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/53186>)、[Ascend KV Pool](<https://github.com/vllm-project/vllm-ascend/tree/v0.30.0/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store>)

### Ascend MoE 多 A2A 后端共享专家融合 · [sgl-project/sglang#49341](https://github.com/sgl-project/sglang/pull/49341)

统一 routed-only top-k，再按全局或每 rank 的共享专家槽附加共享列，覆盖多个 A2A 后端。

**部分支持 · 较大改造 · 静态分析**。v0.30.0 已有 AscendSharedExperts，并有 MC2、AllToAll、AllGather 等通信实现。SGLang 的共享槽路由契约与目标的共享专家执行方式需要单独对比。

- 依赖或阻塞。SGLang 排除了 ascend_fuseep，并对 per-rank 共享槽假设 S=1；Ascend EPLB 和 dispatch 设计要验证。
- 下一步。用含一个共享专家的同一模型验证 top-k、每 rank 槽和三类通信输出。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/49341>)、[目标共享专家实现](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/ops/fused_moe/shared_experts.py>)、[目标 MoE 通信实现](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/ops/fused_moe/moe_comm_method.py>)

### DeepSeek-V4.1 Ascend 主存前缀卸载 · [sgl-project/sglang#53204](https://github.com/sgl-project/sglang/pull/53204)

在 Ascend A5 支持 DeepSeek-V4.1 HiCache L2 DRAM，包括 C1/C2、indexer 页和不同宽度的 DSpark draft 页。

**已支持 · 已有等价能力 · 静态分析**。vLLM-Ascend 官方指南已给出 950DT 上 DeepSeek-V4.1-Flash 的 DRAM Memcache KV Pool，可实现同样的主存前缀复用目标。

- 依赖或阻塞。AscendStore 的 bulk pool 要求 use_layerwise=false。SGLang HiCache 的页格式与 DSpark 组合需要按目标实现单独验证。
- 下一步。按官方拓扑执行第一次冷请求和第二次共享前缀请求，确认 Memcache DRAM 命中与输出。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/53204>)、[950DT Memcache 官方部署](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/docs/source/tutorials/models/DeepSeek-V4.1-Flash.md#L1618>)

### Intel XPU 图捕获上下文档位 · [sgl-project/sglang#47891](https://github.com/sgl-project/sglang/pull/47891)

XPU prefill/decode graph 按上下文长度限制分档并选择合适的 attention 计算路径。

**部分支持 · 较大改造 · 静态分析**。Ascend 已有自己的图管理，XPU backend 的上下文元数据和 SplitKV 路由不能直接套用。可以借鉴按上下文分档思路。

- 依赖或阻塞。需要针对 ACL Graph 的 page table、capture/replay、图池内存和回退接口。
- 下一步。按短、中、长上下文对比 ACL Graph capture/replay 的命中、显存和延迟。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/47891>)、[目标图实现](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/worker/v2/utils.py>)

### Intel CPU Ministral/Devstral 模型组合 · [sgl-project/sglang#40822](https://github.com/sgl-project/sglang/pull/40822)

SGLang Intel CPU 路径加入 per-tensor FP8 重量化和 Pixtral vision padding，支持指定 Mistral checkpoints 与 TP 配置。

**无法确认 · 较大改造 · 静态分析**。CPU 的量化与 TP6 适配不等价于 NPU。可参考权重与视觉模块的条件，先核对目标支持矩阵和 NPU 量化。

- 依赖或阻塞。CPU 量化 backend 与 Ascend fused 视觉/量化后端有差异。
- 下一步。比较 BF16 对照和 NPU 量化权重，验证图文输入和多卡 padding。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/40822>)、[目标模型矩阵](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/docs/source/user_guide/support_matrix/supported_models.md>)

### Intel XPU FP8 MoE · [sgl-project/sglang#43994](https://github.com/sgl-project/sglang/pull/43994)

对 Xe2 FP8 W8A16 grouped GEMM 接入 scalar/block FP8、MXFP8 与对应的 MoE dispatch。

**部分支持 · 较大改造 · 静态分析**。Ascend 正式版有 MXFP8 MoE 等能力，所需的 scale 布局、支持的量化组合和算子路径与 Xe2 不同。

- 依赖或阻塞。需先匹配芯片、checkpoint 格式和 NPU fused MoE 权重布局。
- 下一步。选代表性 block FP8 与 MXFP8 模型，分别校验专家输出、路由和精度。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/43994>)、[目标发布说明](<https://github.com/vllm-project/vllm-ascend/releases/tag/v0.30.0>)

### Intel XPU DiffusionGemma · [sgl-project/sglang#49782](https://github.com/sgl-project/sglang/pull/49782)

扩展 DiffusionGemma Renoise 至 XPU，加入 gelu_tanh MoE 激活及 XPU attention 路由。

**无法确认 · 较大改造 · 静态分析**。配套 vLLM v0.30.0 有 DiffusionGemma 模型注册，但目标 Ascend 运行能力仍需核对，SGLang 的 Renoise/XPU 实现只能作参考。

- 依赖或阻塞。需验证 NPU block diffusion runner、mask 和 MoE 激活及 encoder/decoder attention。
- 下一步。在目标 NPU 对同一 seed 跑一组小序列，核对去噪步骤与生成结果。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/49782>)、[配套模型注册](<https://github.com/vllm-project/vllm/blob/v0.30.0/vllm/model_executor/models/registry.py>)

### Step-5 reasoning 与 tool-call parser · [sgl-project/sglang#54036](https://github.com/sgl-project/sglang/pull/54036)

新增 Step-5-Preview 的 reasoning parser、工具 parser 映射和模板检测。

**未发现支持 · 小范围适配 · 静态分析**。目标配套 vLLM v0.30.0 的模型注册和 parser 列表未见该组合。解析语义可以移植，部署还需要模型本身可用。

- 依赖或阻塞。目标 NPU 模型接入与 parser 接入分别验证，并覆盖工具标记的流式边界。
- 下一步。先用参考 token 流校验文本、思考、工具调用分段，再测试 Step-5 实际推理。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/54036>)、[目标模型注册](<https://github.com/vllm-project/vllm/blob/v0.30.0/vllm/model_executor/models/registry.py>)、[配套 reasoning parser](<https://github.com/vllm-project/vllm/blob/v0.30.0/vllm/reasoning/__init__.py>)

### Hopper 上的 Inkling 2 MXFP8 KV · [sgl-project/sglang#53306](https://github.com/sgl-project/sglang/pull/53306)

支持 SM90 Inkling-2 的 MXFP8 cache，prefill 对缓存前缀反量化成 BF16。

**无法确认 · 较大改造 · 静态分析**。PR 依赖 Hopper/SM120 的 FlashAttention/Triton 组合。Ascend 既有 MXFP8 KV 算子能力需要映射到 Inkling 2 的真实缓存契约。

- 依赖或阻塞。需要目标支持 Inkling 2 attention、MXFP8 页、scale 和 prefill/decode。
- 下一步。验证同一动态 batch 的 BF16 和 MXFP8 cache 序列，比较有效容量与精度。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/53306>)、[目标 MXFP8 KV 发布说明](<https://github.com/vllm-project/vllm-ascend/releases/tag/v0.30.0>)

### MoE 路由结果按生成 token 返回 · [sgl-project/sglang#48255](https://github.com/sgl-project/sglang/pull/48255)

routed_experts_start_len=-1 自动跳过 prompt 路由，适用于多模态占位符展开后的生成区间。

**部分支持 · 小范围适配 · 静态分析**。Ascend 有 routed experts 实现可参考。要对齐服务协议、展开后的 prompt 长度与生成 token 的行对齐规则。

- 依赖或阻塞。跨 TP 和推测解码的返回时机，以及 tokenizer 与模型输入长度差异。
- 下一步。送入带多张图片的请求，比较每个生成 token 对应的专家路径。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/48255>)、[目标 routed experts](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/ops/fused_moe/routed_experts.py>)

### Kimi K3/K3.1 纯文本启动 · [sgl-project/sglang#52502](https://github.com/sgl-project/sglang/pull/52502)

SGLang 的 --language-model-only 跳过构建、加载和预编译 Kimi K3/K3.1 的视觉塔与 projector。

**部分支持 · 已有等价能力 · 静态分析**。Ascend v0.30.0 已有 Kimi-K3 的纯文本部署指南和 --language-model-only。该证据只覆盖指南所列 K3 模型和部署范围。

- 依赖或阻塞。目标 K3.1 以及不同芯片的启动行为须单独核对。
- 下一步。在指南的 K3 A2 组合确认视觉塔不加载，并比较显存和文本输出。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/52502>)、[目标 Kimi K3 指南](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/docs/source/tutorials/models/Kimi-K3.md#L694>)

### Cohere Embed v2 API · [sgl-project/sglang#48033](https://github.com/sgl-project/sglang/pull/48033)

SGLang 增加 POST /v2/embed，覆盖文本/图片、截断、输出维数和 embedding 格式。

**已支持 · 已有等价能力 · 静态分析**。目标配套 vLLM v0.30.0 已注册 /v2/embed。适用范围由实际 Ascend embedding 模型、输入模态和其输出类型支持决定。

- 依赖或阻塞。需要选择有对应文本或视觉 encoder 的目标模型。
- 下一步。用目标 embedding 模型分别测试文本、支持时的图片请求和需要的输出格式。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/48033>)、[配套 vLLM 正式版 endpoint](<https://github.com/vllm-project/vllm/blob/v0.30.0/vllm/entrypoints/pooling/embed/api_router.py#L47>)、[配套文档](<https://github.com/vllm-project/vllm/blob/v0.30.0/docs/models/pooling_models/embed.md>)

### 引擎进程启动时间字段 · [sgl-project/sglang#54235](https://github.com/sgl-project/sglang/pull/54235)

/v1/loads 增加 process_start_time，路由器识别服务重启后可重置前缀亲和性。

**无法确认 · 小范围适配 · 静态分析**。这是监控与路由协议，适用于 Ascend 的架构思想。目标 vLLM route schema 和多 worker 启动标识需要单独设计。

- 依赖或阻塞。单服务多个 worker/分片的 epoch 语义要统一。
- 下一步。重启一个路由节点后验证字段变化并使旧 prefix affinity 失效。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/54235>)

### Rust Generate 扁平 logprobs 和候选权重 · [sgl-project/sglang#54278](https://github.com/sgl-project/sglang/pull/54278)

SGLang Rust /generate 支持扁平 prompt/output top logprobs、base64 和输入候选权重。

**无法确认 · 较大改造 · 静态分析**。需求适用于目标，SGLang Rust/Python 的 API schema、logprobs 内部布局和 vLLM Rust 服务不同。

- 依赖或阻塞。需要目标前端与 NPU worker 对齐序列化规格及候选采样语义。
- 下一步。使用同一 prompt 比较稀疏和扁平返回的 shape、值和 base64 反解。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/54278>)

### Marlin FP8 MoE W8A16 内核接口 · [sgl-project/sglang#54510](https://github.com/sgl-project/sglang/pull/54510)

为 block-quantized FP8 expert 提供 W8A16 repack 和 Marlin kernel/runner 接口，供后续量化方法接入。

**未发现支持 · 目标基线不可用 · 静态分析**。Marlin 是 NVIDIA CUDA 实现。若需要等价 weight-only FP8，应单独实现或验证目标 Ascend 的 MoE 权重/scale 布局。

- 依赖或阻塞。上游这一提交提供 kernel/runner 组件，实际 checkpoint 的量化入口接入要另查。
- 下一步。先确认目标 NPU W8A16 算子，再用可控专家负载验证反量化和输出。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/54510>)

### GLM-5.3-Flash KPool 索引量化与 HiCache · [sgl-project/sglang#53662](https://github.com/sgl-project/sglang/pull/53662)

Ascend 的 INT8/FP8 KPool 索引缓存支持 extend/decode/MTP，并与 HiCache 或 packed RoPE0 KV 组合。

**部分支持 · 较大改造 · 静态分析**。v0.30.0 发布版已有 GLM-5.3-Flash KPool、RoPE0 C8 主 KV 和部分缓存池功能。FP8 Lightning Indexer 的 CANN KeyPool 增强另见 v0.32.0rc1，不能把主 KV C8 当成此 PR 的索引缓存规格。

- 依赖或阻塞。检查 INT8 FP16 descale、普通 FP8 FP32 descale、CANN binding 和 host/cache pool 传输契约。
- 下一步。先比较 BF16 与量化索引在目标芯片的 top-k 和生成精度，再验证 host 恢复及 MTP。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/53662>)、[正式版 KPool 源码](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/vllm_ascend/attention/indexer_kpool.py>)、[正式版模型指南](<https://github.com/vllm-project/vllm-ascend/blob/v0.30.0/docs/source/tutorials/models/GLM5.2.md>)、[后续 RC 的 KeyPool FP8 线索](<https://github.com/vllm-project/vllm-ascend/issues/19888>)

### Mooncake 外链与 Prefill CP KV 分片组合 · [sgl-project/sglang#53588](https://github.com/sgl-project/sglang/pull/53588)

Prefill CP 的 page-interleaved DSA KV 只卸载和恢复本 rank 的页，支持 Mooncake external linker。

**部分支持 · 较大改造 · 静态分析**。Ascend 已有 PCP 和 Mooncake/KV Pool 基础。SGLang external linker 是独立组件，其 shard placement 与 linker 的协商需映射到目标。

- 依赖或阻塞。需区分 P→D Mooncake 传输与外部池，在目标硬件配置下验证页面归属、同步和失败恢复。
- 下一步。做 PCP=2 的两 rank 冷写/热读，核对只搬运所属页，并制造单 rank 缺页。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/53588>)、[目标发布说明](<https://github.com/vllm-project/vllm-ascend/releases/tag/v0.30.0>)、[Ascend KV Pool](<https://github.com/vllm-project/vllm-ascend/tree/v0.30.0/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store>)

### DP Prefill Coalescer 调度模式 · [sgl-project/sglang#51265](https://github.com/sgl-project/sglang/pull/51265)

新增可选 coalesce 模式，根据各 rank 预填充量和延迟上限协调 DP prefill。

**无法确认 · 较大改造 · 静态分析**。调度策略可以应用到 Ascend 的 DP Attention/MoE，但 SGLang waiting queue 和 all-gather 布点与目标 scheduler 结构不同。

- 依赖或阻塞。需适配调度同步、KV 压力退让、TTFT 限制，验证稀疏 rank 无死锁。
- 下一步。用不均匀请求轨迹对比默认与 coalesce 的 TTFT/TPOT，并覆盖空 rank。
- 证据。[上游变更](<https://github.com/sgl-project/sglang/pull/51265>)


## 性能增强

| PR | 分类 | 理由 |
| --- | --- | --- |
| [vllm-project/vllm#68918](https://github.com/vllm-project/vllm/pull/68918) | 性能增强 | Zentorch 直接存 FP32 weight scale，减少 CPU dynamic qlinear 每次转换。 |
| [vllm-project/vllm#66736](https://github.com/vllm-project/vllm/pull/66736) | 性能增强 | 融合 Kimi-K3 路由、latent 和 shared gate_up 的三个 BF16 GEMM。 |
| [vllm-project/vllm#64089](https://github.com/vllm-project/vllm/pull/64089) | 性能增强 | 为已有 gfx950 MXFP8 linear 增加 AITER Triton kernel 选择路径。 |
| [vllm-project/vllm#70003](https://github.com/vllm-project/vllm/pull/70003) | 性能增强 | 融合 Hopper GLM-5.3-Flash 的多个 decode stage，扩展已有 latency_specialized 路径。 |
| [vllm-project/vllm#64662](https://github.com/vllm-project/vllm/pull/64662) | 性能增强 | 为 MI325X TP4 的现有 Triton FP8 MoE 补调优参数。 |
| [vllm-project/vllm#68860](https://github.com/vllm-project/vllm/pull/68860) | 性能增强 | 不再为单纯的 block reservation 等待无关异步 store。 |
| [vllm-project/vllm#66820](https://github.com/vllm-project/vllm/pull/66820) | 性能增强 | 压缩 Qwen2-Audio 固定窗口的 padding，以 packed varlen 数据执行。 |
| [vllm-project/vllm#67580](https://github.com/vllm-project/vllm/pull/67580) | 性能增强 | 为 MI350P 的现有 fused MoE 路径补调优参数。 |
| [vllm-project/vllm#69541](https://github.com/vllm-project/vllm/pull/69541) | 性能增强 | ROCm AITER FA 的纯滑窗组跳过无用的 chunked-context 元数据。 |
| [vllm-project/vllm#66621](https://github.com/vllm-project/vllm/pull/66621) | 性能增强 | 调优 RTX 5090 上现有 Triton fused MoE FP8 shape。 |
| [vllm-project/vllm#69936](https://github.com/vllm-project/vllm/pull/69936) | 性能增强 | 调优 NVIDIA GB10 上现有 fused MoE FP8 shape。 |
| [vllm-project/vllm#64621](https://github.com/vllm-project/vllm/pull/64621) | 性能增强 | 短 GDN prefill 切换到已有 FlashInfer 普通 prefill 实现。 |
| [sgl-project/sglang#53303](https://github.com/sgl-project/sglang/pull/53303) | 性能增强 | 在 SM12x 将 Inkling2 MTP Markov bias GEMV 合并进现有 draft step。 |
| [sgl-project/sglang#53489](https://github.com/sgl-project/sglang/pull/53489) | 性能增强 | 把 ENCODER_ONLY 验证窗口合并到现有 TensorRT-LLM MHA GQA 分组。 |
| [sgl-project/sglang#53736](https://github.com/sgl-project/sglang/pull/53736) | 性能增强 | 现有 FlashInfer CuTeDSL MoE 跳过未使用的 blockscale swizzle 与重复 import。 |
| [sgl-project/sglang#49080](https://github.com/sgl-project/sglang/pull/49080) | 性能增强 | 扩展现有 NVENC 编码器以减少已有视频模型保存 MP4 的成本，保留 CPU 路径。 |
| [sgl-project/sglang#53969](https://github.com/sgl-project/sglang/pull/53969) | 性能增强 | logit scale 为 1 时省去恒等乘法。 |
| [sgl-project/sglang#53943](https://github.com/sgl-project/sglang/pull/53943) | 性能增强 | 滑窗层跳过 TRT-LLM MHA decode 序列分割。 |
| [sgl-project/sglang#51618](https://github.com/sgl-project/sglang/pull/51618) | 性能增强 | 已有确定性 BF16 GEMM 可选择 FlashInfer 的 batch-invariant 快速实现。 |
| [sgl-project/sglang#51250](https://github.com/sgl-project/sglang/pull/51250) | 性能增强 | 移除 Kimi-K3.1 AMD FP4 DSA prefill indexer 的 CPU 回读。 |
| [sgl-project/sglang#53301](https://github.com/sgl-project/sglang/pull/53301) | 性能增强 | 为既有 SM120 Inkling2 MXFP8 speculative verify 增加 CUDA 快速 kernel。 |
| [sgl-project/sglang#45465](https://github.com/sgl-project/sglang/pull/45465) | 性能增强 | 优化 HIP 上 DeepSeek-V4.1 SWA 状态重放与 decode 窗口更新。 |
| [sgl-project/sglang#48505](https://github.com/sgl-project/sglang/pull/48505) | 性能增强 | AMD DCP prefill 根据通信字节量选择已有路径。 |
| [sgl-project/sglang#47309](https://github.com/sgl-project/sglang/pull/47309) | 性能增强 | 以 row-split 和 AITER sparse MLA 优化 AMD DCP indexer/attention。 |
| [sgl-project/sglang#48042](https://github.com/sgl-project/sglang/pull/48042) | 性能增强 | 优化 AMD MLA 全层缓存传输的操作配额。 |
| [sgl-project/sglang#54270](https://github.com/sgl-project/sglang/pull/54270) | 性能增强 | 将 SWA page-free kernel 编译提前到 allocator 初始化。 |
| [sgl-project/sglang#52834](https://github.com/sgl-project/sglang/pull/52834) | 性能增强 | Ascend Qwen3.8-Flash-Next 将 QSA prefill indexer 和稀疏 attention 的 query 行按 TP 分摊，减少重复工作。 |
| [sgl-project/sglang#53389](https://github.com/sgl-project/sglang/pull/53389) | 性能增强 | 降低 CPU grammar mask 构造开销。 |
| [sgl-project/sglang#51269](https://github.com/sgl-project/sglang/pull/51269) | 性能增强 | 以 routed MXFP8 rows 优化 AMD DeepSeek-V4.1 DP MoE gather。 |
| [sgl-project/sglang#52769](https://github.com/sgl-project/sglang/pull/52769) | 性能增强 | 在 AMD 低压缩率 prefill indexer 复用 OPUS MXFP4 logits 快速路径。 |
| [sgl-project/sglang#53267](https://github.com/sgl-project/sglang/pull/53267) | 性能增强 | gfx950 Kimi-K3 attention residual 按两行 tile 归约。 |
| [sgl-project/sglang#51469](https://github.com/sgl-project/sglang/pull/51469) | 性能增强 | 调优 AMD Diffusion tile 并减少 FLUX.2 attention 输出搬运。 |
| [sgl-project/sglang#50910](https://github.com/sgl-project/sglang/pull/50910) | 性能增强 | AMD FLUX.2 双 rank KV gather 以 IPC 替换部分通信。 |
| [sgl-project/sglang#50352](https://github.com/sgl-project/sglang/pull/50352) | 性能增强 | 为 RTX PRO 6000 Server Edition 调优已有 block-FP8 GEMM。 |
| [sgl-project/sglang#34394](https://github.com/sgl-project/sglang/pull/34394) | 性能增强 | AMD DSA 合并 indexer wk 与 weights_proj 计算。 |
| [sgl-project/sglang#50244](https://github.com/sgl-project/sglang/pull/50244) | 性能增强 | DFLASH top-k 验证通过通信稀疏 top-k 集合减少全量 logits 通信。 |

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
