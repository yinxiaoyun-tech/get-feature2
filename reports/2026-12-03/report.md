# 上游推理特性日报 · 2026-12-03

统计时区为 `Asia/Shanghai`。GitHub 合入时间窗口为 `[2026-12-02T16:00:00Z, 2026-12-03T16:00:00Z)`（UTC）。

以北京时间 2026-12-03 结束前 vLLM-Ascend 官方 `main` 第一父链的最后一个提交为基线。Ascend SHA 为 `e4580829dd97eaa587af00172a367cec52e00606`（北京时间 22:48:54），按该快照的 `.github/vllm-main-verified.commit` 固定 vLLM `65ada0c40e18d1100deee9c3deb351326a309e82`。快照依赖 PyTorch 2.10.0、torch_npu 2.10.0.post7、Transformers 5.19.0，910B 默认 Dockerfile 的 CANN 镜像为 `9.3.0_20261203200000-910b-ubuntu22.04-py3.12`。模型指南的专用镜像在相关条目单独标明。用户硬件未知，结论来自固定源码、文档和现有测试代码的静态复核。

[当日 vLLM-Ascend main 提交](<https://github.com/vllm-project/vllm-ascend/commit/e4580829dd97eaa587af00172a367cec52e00606>)、[当日 CI 固定的配套 vLLM](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/.github/vllm-main-verified.commit>)、[配套 vLLM 提交](<https://github.com/vllm-project/vllm/commit/65ada0c40e18d1100deee9c3deb351326a309e82>)、[当日 Ascend 运行依赖](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/requirements.txt>)、[当日 910B 默认 Dockerfile](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/Dockerfile>)、[vLLM-Ascend 官方版本策略](<https://docs.vllm.ai/projects/ascend/en/latest/community/versioning_policy.html>)

- vLLM 88 个 PR 均合入 main。SGLang 133 个 PR 包括 main 130 个，sglang-miles、glm53-agentx/consolidated 和 amd_march 各 1 个。
- 北京时间上下半天分别查询，vLLM 为 34、54 个，SGLang 为 65、68 个。221 项均核对合入时间、目标分支、SHA 并取得可读 diff。
- 新增运行方式、模型兼容及工程能力计为特性。验证既有部署、文档、依赖与 CI 归为维护，仅加速现有路径的变更归为性能。
- 配套提交祖先核对覆盖 36 个 vLLM 特性和性能增强 PR，其中 0 项原合入提交已进入当日配套 vLLM。等价实现依据各自的固定源码和部署条件评估。
- 复用归档的 GitHub 合入清单和 diff，并以本地官方 Git 历史重新核对 Ascend 日终第一父链和配套提交。采集脚本本次无法联网刷新。
- 性能证据和目标环境分开记录。上游同条件对照、诊断测试、历史数据或模拟负载按各自限制分级；本次未在用户的 vLLM-Ascend 环境执行基准。

| 仓库 | 查询状态 | 合入 | 差异可读 | 元数据缺失 | 特性 | 性能增强 | 修复 | 维护 | 重构 | 移除 | 待复核 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `vllm-project/vllm` | 完成 | 88 | 88 | 0 | 20 | 16 | 29 | 19 | 4 | 0 | 0 |
| `sgl-project/sglang` | 完成 | 133 | 133 | 0 | 20 | 36 | 48 | 21 | 8 | 0 | 0 |

## 适配优先项

- Ascend main 和当日配套 vLLM 已提供 Mooncake encoder 缓存路径，可跨实例复用多模态 embedding。 [SGLang #41567](https://github.com/sgl-project/sglang/pull/41567)
- 当日 Gemma4 可用 --language-model-only 跳过视觉和音频塔。Kimi K3.1 Pro 已有 A3、950DT 部署指南，新增的低延迟 CUDA 拓扑仍需 NPU 单独验证。 [SGLang #44851](https://github.com/sgl-project/sglang/pull/44851) · [vLLM #69998](https://github.com/vllm-project/vllm/pull/69998)
- 预量化 MXFP4 MoE 已有 Ascend 路径，在线 W4A4 一次转换、分片完成和重载仍需适配。 [SGLang #32602](https://github.com/sgl-project/sglang/pull/32602)
- Mooncake Mamba 检查点回退、其 opt-in 补丁，以及 KV tiering 和 CPU gauges 均尚未进入当日配套提交。 [vLLM #70941](https://github.com/vllm-project/vllm/pull/70941) · [vLLM #71513](https://github.com/vllm-project/vllm/pull/71513) · [vLLM #67535](https://github.com/vllm-project/vllm/pull/67535) · [vLLM #71179](https://github.com/vllm-project/vllm/pull/71179)
- SGLang Ascend prefill CP MoE AllGather 和 fused clipped SwiGLU 修复单列。 [SGLang #54650](https://github.com/sgl-project/sglang/pull/54650) · [SGLang #54942](https://github.com/sgl-project/sglang/pull/54942)

## 特性与 Ascend 评估

### Muse Spark online expert 与 MegaMoE 混合分派 · [vllm-project/vllm#71226](https://github.com/vllm-project/vllm/pull/71226)

同一部署配置中，在线量化的 experts 走 TRT-LLM MoE，其他符合条件的层仍可用 MegaMoE。

**未发现支持 · 较大改造 · 静态分析**。PR 的实际路径是 NVIDIA NVFP4 和 TRT-LLM。可参考按层判断 scale 能力的方式用于 Ascend CANN MegaMoE 与普通专家 kernel。

- 依赖或阻塞。需匹配 online dynamic scale 与目标 CANN dispatch 能力，谨防把 fallback 当成同一 megakernel。
- 下一步。混合加载两类 MoE 层，记录选用的 NPU kernel 并比较输出。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71226/files>)、[目标 fused MoE](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/ops/fused_moe/fused_moe.py>)

### ROCm MTP draft 本地 argmax · [vllm-project/vllm#67704](https://github.com/vllm-project/vllm/pull/67704)

在 AMD 的 GLM-5.2/DeepSeek-V3.2 drafter 实现 get_top_tokens，可启用 local argmax reduction。

**部分支持 · 小范围适配 · 静态分析**。Ascend 有 GLM/DeepSeek 推测解码路径。需要确认目标 drafter 的 output head 是否支持本地 argmax 及 TP 的全局 winner 归并。

- 依赖或阻塞。依赖并行词表、tie break 与共享 head 语义。
- 下一步。用多 TP rank 比较本地归并和完整 logits 的 argmax、接受率及延迟。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/67704/files>)、[Ascend Model Runner V2 推测解码](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/worker/v2/spec_decode>)

### Muse Spark PTPC FP8 可选 AITER experts · [vllm-project/vllm#67392](https://github.com/vllm-project/vllm/pull/67392)

让 Muse Spark 的 PTPC FP8 routed experts 接通 --moe-backend aiter。

**未发现支持 · 目标基线不可用 · 静态分析**。实际 kernel 路径依赖 AMD AITER。NPU 可参考 per-route 的分工并匹配自己已有的 FP8/混合精度 MoE。

- 依赖或阻塞。需要可运行的 Ascend Muse Spark checkpoint 和对应专家格式，AITER 不直接运行在 NPU 上。
- 下一步。在支持的 NPU 模型上对比现有 MoE dispatch 的吞吐与精度。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/67392/files>)、[目标 MoE 路由](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/ops/fused_moe/fused_moe.py>)

### Kimi K3.1 低延迟 TP8/DCP8/DCP16 解码 · [vllm-project/vllm#69998](https://github.com/vllm-project/vllm/pull/69998)

扩展 specialized decode 的并行策略、verify 快速路径及小 batch 范围。

**部分支持 · 较大改造 · 静态分析**。当日 main 的 Kimi K3.1 Pro 指南已包含 A3 与 950DT 的 P/D 部署，以及 950DT 的高吞吐方案，指南镜像依赖单独列出。vLLM PR 的 TP8/DCP8/DCP16 低延迟 CUDA 执行路径尚未进配套提交，NPU 等价拓扑仍需验证。

- 依赖或阻塞。对齐实际采用的镜像、DSA/KDA/MoE 算子、TP/DCP 布局和 decode 聚合。
- 下一步。在适配后的目标 K3.1 上测试 1～8 请求，对照 logits、接受率与 TPOT。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/69998/files>)、[当日 Kimi K3.1 Pro 指南](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/docs/source/tutorials/models/Kimi-K3.1-Pro.md>)

### Intel XPU block FP8 的 W8A8/W8A16 选择 · [vllm-project/vllm#67891](https://github.com/vllm-project/vllm/pull/67891)

Xe3p 选用原生 FP8 W8A8，其他 XPU 默认用 W8A16，补齐 block-scaled 权重专用路径。

**未发现支持 · 目标基线不可用 · 静态分析**。Xe3p 检测和 kernel 布局专用于 XPU。Ascend 已有自己的 SoC 和 FP8 算子选择，需遵循其硬件兼容矩阵。

- 依赖或阻塞。验证目标芯片 FP8 原生运算以及 weight-only fallback 的格式。
- 下一步。用同一 FP8 checkpoint 核对目标 SoC 实际选中的 kernel 和数值。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/67891/files>)、[目标量化路径](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/quantization>)

### Nomic BERT embedding 模型 LoRA · [vllm-project/vllm#68577](https://github.com/vllm-project/vllm/pull/68577)

为 NomicBertModel 添加 Transformers 原生 adapter 名称及 packed QKV/gate-up 映射。

**部分支持 · 随上游版本接入 · 静态分析**。配套 vLLM 目标版本已注册 NomicBertModel，Ascend 有独立 LoRA kernel。这个提交补充模型级 LoRA 支持，需升级并验证 pooling 与 packed 模块。

- 依赖或阻塞。NPU 目标模型可用性、adapter 权重映射与 embedding pooling 输出需确认。
- 下一步。加载一个 Nomic adapter，比较基础与 adapter 的 embedding 和与 Transformers 参考的相似度。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/68577/files>)、[配套模型注册表](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/models/registry.py>)、[Ascend LoRA](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/lora>)

### EmbeddingGemma2 设备端归一化 · [vllm-project/vllm#71389](https://github.com/vllm-project/vllm/pull/71389)

启用 EmbeddingGemma2 的 uint8 像素传输选项和设备侧归一化。

**无法确认 · 证据不足 · 静态分析**。当日配套 vLLM 已注册 EmbeddingGemma2。Ascend Gemma4 视觉实现可作算子参考，此 PR 的设备端归一化和 EmbeddingGemma2 在目标 NPU 上可部署仍无直接依据。

- 依赖或阻塞。先核实目标模型的完整推理路径，再验证归一化 dtype、图片和视频张量传递。
- 下一步。使用同一图像比较 CPU/NPU 归一化得到的 embedding。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71389/files>)、[配套 EmbeddingGemma2 注册](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/models/registry.py>)、[Ascend Gemma4 视觉封装](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/models/gemma4_mm.py>)

### ROCm Muse Spark 的 FP8/BF16 EPLB · [vllm-project/vllm#63729](https://github.com/vllm-project/vllm/pull/63729)

让 ROCm 上 Muse Spark 的 Triton FP8 和 BF16 专家参加 EPLB。

**部分支持 · 较大改造 · 静态分析**。Ascend 有 EPLB 实现，当前支持依芯片及量化格式而异。PR 只验证 Muse Spark ROCm 路径，目标还需模型适配和 NPU 专家迁移实现。

- 依赖或阻塞。核对 redundant experts、专家量化布局、weight staging/group 路由。
- 下一步。先跑 Ascend 模型基线，再验证 EP 下迁移前后 logits 与负载分布。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/63729/files>)、[Ascend EPLB 指南](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/docs/source/user_guide/feature_guide/expert_parallelism_load_balancer.md>)

### Mooncake 混合缓存的 Mamba 检查点回退 · [vllm-project/vllm#70941](https://github.com/vllm-project/vllm/pull/70941)

Mooncake P/D 在适用模式可让 D 在本地补算检查点尾段，使后续 D-local 请求复用对应前缀。

**部分支持 · 小范围适配 · 静态分析**。当日 Ascend 有 Mooncake Hybrid 和混合缓存基础。上游检查点回退及同日使其默认关闭的 #71513 均未进入配套提交；目标接口需同时验证严格和可选回退两种 P/D 路由。

- 依赖或阻塞。需要同一 Mamba 对齐块规则与可切换的 strict/conditional P/D 路由。
- 下一步。开启选项后让同一会话第二轮直达 D，比较命中和尾段重算；关闭时验证 strict P/D。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/70941/files>)、[Ascend Mooncake Hybrid](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/distributed/kv_transfer/kv_p2p/mooncake_hybrid_connector.py>)、[上游开关后续](<https://github.com/vllm-project/vllm/pull/71513>)

### CPU KV resident 与 retained gauges · [vllm-project/vllm#71179](https://github.com/vllm-project/vllm/pull/71179)

在 CPU KV 层新增驻留块与保留租约覆盖块的当前值。

**未发现支持 · 小范围适配 · 静态分析**。配套 CPU 层缺少新增的 resident/retained gauges。Ascend 原生 CPU/NPU KV connector 接入上游 offload，需按实际选用的 manager 同步统计定义和 eviction 触发点。

- 依赖或阻塞。retained 统计依赖 #70151 的租约语义，区分生效的 lease、活动 pin 与 resident。
- 下一步。分别压测未租约、保留及过期三个阶段，检查 gauge 和实际驻留块。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71179/files>)、[Ascend 原生 KV 连接器](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/native/offloading_connector.py>)、[配套 CPU KV 公共类型](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/v1/kv_offload/cpu/common.py>)、[Ascend 原生 CPU/NPU KV 卸载](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/native>)

### 路由专家记录的共享对象存储 · [vllm-project/vllm#57968](https://github.com/vllm-project/vllm/pull/57968)

RL 服务可将 routed-expert 记录按 KV span 写入共享对象存储，用 cache_salt 隔离并在响应返回引用。

**部分支持 · 较大改造 · 静态分析**。当日 Ascend 已对接配套 routed-expert 捕获 hook。此次新增的 cache_salt 隔离共享对象存储与 aux-output 读取协议，尚未纳入当日配套提交。

- 依赖或阻塞。需对齐 span、数据布局、租户 cache_salt、对象过期及请求取消语义。
- 下一步。用两个隔离的租户和相同 prompt 验证路由数据可取回、不会串租户。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/57968/files>)、[Ascend 路由专家捕获实现](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/ops/fused_moe/routed_experts_capture.py>)

### FlashInfer CAKE attention backend · [vllm-project/vllm#71023](https://github.com/vllm-project/vllm/pull/71023)

新增 --attention-backend CAKE，选择 FlashInfer Cake paged prefill/decode kernels。

**未发现支持 · 目标基线不可用 · 静态分析**。CAKE 是 FlashInfer 的 NVIDIA 路径，目标 Ascend 使用 CANN/NPU attention。配套 vLLM 固定提交的后端注册表也未包含 CAKE。

- 依赖或阻塞。相关 NVFP4 KV 模型依赖特定 FlashInfer 构建，NPU 无法直接加载该 backend。
- 下一步。若需求是低精度 KV 的 attention 性能，在目标模型用 Ascend 的现有内核跑同类基准。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71023/files>)、[配套版本后端表](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/v1/attention/backends/registry.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### AMD AITER W4A16 支持 MiniMax MXFP4 checkpoint · [vllm-project/vllm#69179](https://github.com/vllm-project/vllm/pull/69179)

扩展 AITER Triton backend 的 activation/routing 资格，使 gfx942 可加载目标 MiniMax MXFP4 checkpoint。

**部分支持 · 目标基线不可用 · 静态分析**。当日 Ascend main 已有 W4A16 MXFP4 方案与部分 MiniMax 模型覆盖。AMD Quark checkpoint 的格式和 AITER kernel 不能直接在 NPU 复用。

- 依赖或阻塞。需确认具体 MiniMax 版本、SwiGLU interleave、router 与 scale 布局。
- 下一步。按目标 NPU W4A16 方案对照同模型 BF16 校准输出。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/69179/files>)、[目标 MXFP4 W4A16 方法](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/quantization/methods/wna16/w4a16_mxfp4.py>)

### Rust Messages 接入分离式推理传输参数 · [vllm-project/vllm#71279](https://github.com/vllm-project/vllm/pull/71279)

Rust /v1/messages 可向生成引擎转发 kv_transfer_params 和 ec_transfer_params。

**部分支持 · 随上游版本接入 · 静态分析**。Ascend 已有 P/D、ECMooncakeConnector 和 ECMemcacheConnector。固定的配套 Rust 路由中 Messages 仍为 not_supported，需同步 Messages 与本项传输字段后再与目标连接器联调。

- 依赖或阻塞。依赖 Rust /v1/messages #64998 及目标 connector 协议。
- 下一步。用分离式代理发送含 KV/EC 参数的 Messages 请求，检查流式响应和缓存命中。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71279/files>)、[配套 Rust 路由](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/rust/src/server/src/routes.rs>)、[Ascend Mooncake EC](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/distributed/ec_transfer/ec_connector/mooncake/store_backend.py>)、[Rust Messages 前置](<https://github.com/vllm-project/vllm/pull/64998>)、[Ascend EC connector](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/distributed/ec_transfer/ec_memcache_connector.py>)

### Nemotron Shortcut 批次分片采样 · [vllm-project/vllm#71333](https://github.com/vllm-project/vllm/pull/71333)

文本和视觉 wrapper 提供 compute_logits_local，从而支持按 TP rank 分片采样。

**无法确认 · 证据不足 · 静态分析**。当日配套 vLLM 已注册 Nemotron Shortcut 主模型和 MTP 草稿模型；该 PR 的批次分片采样尚未纳入配套提交，目标 NPU 上的模型与采样布局均缺少直接部署证据。

- 依赖或阻塞。先验证 NPU 上相同模型和草稿路径，再检查 logits 分片、采样和结果合并。
- 下一步。用相同 checkpoint 和 seed 比较 TP2 下分片/复制采样结果。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71333/files>)、[配套 Nemotron Shortcut 主模型与草稿注册](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/models/registry.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### KV tiering 同步查询指标 · [vllm-project/vllm#67535](https://github.com/vllm-project/vllm/pull/67535)

按 tier 输出阻塞查询总时长和查询 key 数，可求平均每 key 的同步查询耗时。

**未发现支持 · 小范围适配 · 静态分析**。日志和 Prometheus 流程可参考。Ascend 自身 KV Pool connector 需要按真实的同步查询边界统计。

- 依赖或阻塞。确认 scrape 使用的是上游 TieringOffloadingSpec 或目标 AscendStore，更新依赖旧 histogram 的面板。
- 下一步。触发已知 key 数的冷/热查询，核对 labels、累积时长及平均值。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/67535/files>)、[目标 KV Pool metrics](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store/metrics.py>)

### DiffusionGemma 设备端归一化 · [vllm-project/vllm#71535](https://github.com/vllm-project/vllm/pull/71535)

使 DiffusionGemma 模型可以通过 mm_device_do_normalize 在设备上归一化视觉输入。

**无法确认 · 小范围适配 · 静态分析**。共享 Gemma4 归一化方法可参考。还需验证目标 DiffusionGemma runner 和 NPU 视觉 patch 的组合。

- 依赖或阻塞。先确认 DiffusionGemma 的 NPU 运行范围，再检查图执行与像素 dtype。
- 下一步。用图像和视频样例分别比较 eager 与设备归一化输出。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71535/files>)、[目标 Gemma4 视觉 patch](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/models/gemma4_mm.py>)

### Alpamayo 2 Edge 文本推理 · [vllm-project/vllm#67585](https://github.com/vllm-project/vllm/pull/67585)

加入 Alpamayo2Edge 模型注册，加载 Cosmos3-Edge 衍生 checkpoint 提供图像相关文本输出。

**未发现支持 · 较大改造 · 静态分析**。配套 vLLM 固定提交的注册表未包含 Alpamayo2Edge。要使用需同步模型，并为 Cosmos3-Edge 视觉和文本运行路径验证 NPU。

- 依赖或阻塞。权重映射、视觉预处理、attention 和停止标记需要配套实现。
- 下一步。在升级后的目标环境，用参考图像对比视觉张量、greedy tokens 和停止边界。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/67585/files>)、[目标模型注册表](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/models/registry.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### Rust 前端导出 KVCR 存储层指标 · [vllm-project/vllm#71596](https://github.com/vllm-project/vllm/pull/71596)

将 KVCR secondary tier 的统计通过 Rust Prometheus 路径导出。

**未发现支持 · 随上游版本接入 · 静态分析**。前端指标注册可随新版 Rust 接入。目标 vLLM-Ascend 是否启用 KVCR tier 取决于所选 connector，AscendStore 指标应独立验证。

- 依赖或阻塞。依赖对应版本 KVCR 和 telemetry 开关，需要核对 labels 与采样时序。
- 下一步。若选用 KVCR，触发成功和部分失败的 peer cache 访问并核对 Prometheus。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71596/files>)、[配套 KVCR manager](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/v1/kv_offload/tiering/kvcr/manager.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### NIXL push 扩展混合缓存 PP 与同尺寸 DCP · [vllm-project/vllm#69369](https://github.com/vllm-project/vllm/pull/69369)

NIXL push 可在含 attention 的 Mamba/SSM 流水线 stage 传 KV；另外支持 P、D 两端 DCP 大小相同的配置。

**部分支持 · 较大改造 · 静态分析**。Ascend 有 Mooncake、PP 和部分 P/D+DCP 组合。新增的 NIXL push 阶段布局与 SSM 状态传输仍要映射到 Ascend connector。

- 依赖或阻塞。SSM-only stage 仍不支持，异构 DCP 大小仍走 pull；不能从这两个独立验证推断 PP、Mamba 和 DCP 的任意组合。
- 下一步。对混合模型先验证 TP×PP 的 state 恢复；再单独验证 DCP rank 对齐和跨 rank 的 KV 命中。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/69369/files>)、[Ascend 并行矩阵](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/docs/source/user_guide/feature_guide/context_parallel.md>)、[Ascend Mooncake Hybrid](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/distributed/kv_transfer/kv_p2p/mooncake_hybrid_connector.py>)

### 不建 KV cache 的单次 prefill 层栈接口 · [sgl-project/sglang#53168](https://github.com/sgl-project/sglang/pull/53168)

SGLang SRT 暴露 cache-free prefill，可复用 LLM 层栈为扩散文本 encoder 取得 hidden states。

**未发现支持 · 较大改造 · 静态分析**。目标 Ascend 使用 vLLM runner，层栈和 attention metadata 接口不同。可借鉴独立的 hidden-state 模式并验证模型支持范围。

- 依赖或阻塞。要保证只处理单次 prefill，不分配 paged KV，并确认原有模型层不依赖 decode 状态。
- 下一步。在目标 NPU 以一个可生成模型验证与普通 prefill 的最后层 hidden states 一致。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/53168/files>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### FLUX.3 支持 diffusers 格式 LoRA · [sgl-project/sglang#52162](https://github.com/sgl-project/sglang/pull/52162)

接受此前无法匹配的 diffusers/SimpleTuner 模块名称，并映射到原生 FLUX.3 model。

**未发现支持 · 目标基线不可用 · 静态分析**。当前评估基线是 vLLM-Ascend LLM 推理，需在实际承载 FLUX.3 的 Ascend 扩散服务中移植 adapter mapping。

- 依赖或阻塞。依赖目标 FLUX.3 pipeline 及 QKV/MLP adapter 的配套命名。
- 下一步。测试同一模型的 diffusers 与原生 LoRA，比较 adapter 加载计数和输出。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/52162/files>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### sglang-miles routed experts 的 zstd 响应 · [sgl-project/sglang#43947](https://github.com/sgl-project/sglang/pull/43947)

提供可选择的 zstd 路由数据编码，并压缩传输前的 host 缓存与数据形态。

**部分支持 · 较大改造 · 静态分析**。当日 Ascend 的 routed experts 捕获已接入配套接口，SGLang 的 zstd HTTP 响应编码仍需对齐客户端及 MoE aux-output 协议。

- 依赖或阻塞。需同时验证 MoE replay 客户端的解码、路由顺序与性能，不同编码默认行为不同。
- 下一步。还原同一请求的原始与 zstd 路由记录，比较专家集合、解码成本和输出体积。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/43947/files>)、[Ascend routed experts 捕获](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/ops/fused_moe/routed_experts_capture.py>)

### Gemma4 无视觉和音频塔的文本服务 · [sgl-project/sglang#44851](https://github.com/sgl-project/sglang/pull/44851)

Gemma4 支持 language-model-only，以纯文本启动时不分配媒体塔及其权重。

**已支持 · 已有等价能力 · 静态分析**。当日 Ascend 的 Gemma4 封装通过 _mark_tower_model 管理视觉与音频塔。配套 vLLM 的 --language-model-only 将多模态限额置零，相关塔由 StageMissingLayer 代替，可实现纯文本启动和省去塔权重初始化。

- 依赖或阻塞。在目标模型变体上复核 BOS/tokenizer 保持一致，以及媒体请求被正确拒绝。
- 下一步。比较纯文本和多模态模式的启动内存与同一文本 prompt 的输出。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/44851/files>)、[Ascend Gemma4 视觉与音频塔](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/models/gemma4_mm.py>)、[配套 vLLM 纯文本配置](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/config/multimodal.py>)、[配套 vLLM 跳过 tower 初始化](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/models/interfaces.py>)、[Ascend Gemma4 部署](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/docs/source/tutorials/models/Gemma4.md>)

### Intel CPU Ulysses SP 打包 QKV · [sgl-project/sglang#36153](https://github.com/sgl-project/sglang/pull/36153)

在 CPU 启用 Ulysses sequence parallel，提供 packed QKV 和可选 SHM all-to-all 快速路径。

**部分支持 · 较大改造 · 静态分析**。Ascend 已有 NPU 侧序列/上下文并行。不能直接使用 CPU kernel/SHM，需要映射 QKV 布局和 HCCL 通信。

- 依赖或阻塞。CPU group-aware SHM 与 Ascend rank/设备内存组织不同。
- 下一步。两张 NPU 上对比并行前后的注意力输出及张量 gather 形状。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/36153/files>)、[目标并行说明](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/docs/source/user_guide/feature_guide/context_parallel.md>)

### Ascend 在线 W4A4 MXFP4 MoE · [sgl-project/sglang#32602](https://github.com/sgl-project/sglang/pull/32602)

在载入高精度权重时将 FusedMoE experts 转成单层 scale 的 packed MXFP4，并在线量化 FP4 激活。

**部分支持 · 较大改造 · 静态分析**。当日 Ascend main 有预量化 MXFP4 W4A4 MoE 方法。目标部署不能用这条现有路径证明支持从高精度权重在线转换；需接入 loader、完成标记和 NPU 格式转换。

- 依赖或阻塞。核对 W13/W2 的分片加载、在线量化峰值显存、单层 scale 格式及离线权重跳过重转。
- 下一步。在同一芯片对比 BF16、离线 W4A4 和新在线 W4A4 的冷启、权重一致性和精度。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/32602/files>)、[Ascend W4A4 源码](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/quantization/methods/w4a4/w4a4_mxfp4.py>)、[已发布 W4A4 方案](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/docs/source/tutorials/models/DeepSeek-V4-Flash.md>)

### Ascend 多模态 embedding 跨实例缓存 · [sgl-project/sglang#41567](https://github.com/sgl-project/sglang/pull/41567)

让 SGLang Mooncake 全局 embedding cache 通过 NPU streams/events 执行搬运和同步。

**已支持 · 已有等价能力 · 静态分析**。当日 Ascend main 有 NPU 适配的 ECMooncakeConnector，固定配套 vLLM 包含对应 connector 基类，均可用 Mooncake 按媒体缓存键跨实例复用 encoder 输出。另有 ECMemcacheConnector 可提供同类能力。

- 依赖或阻塞。目标部署需验证配置、共享缓存地址、模型键隔离和 transfer engine 的设备/主存同步。两框架各自管理缓存协议。
- 下一步。以相同媒体请求两个 Ascend 实例，确认第二次命中 Mooncake embedding 缓存并保持输出一致。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/41567/files>)、[Ascend Mooncake 全局 embedding 缓存](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/distributed/ec_transfer/ec_connector/mooncake/store_backend.py>)、[配套 ECMooncakeConnector](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/distributed/ec_transfer/ec_connector/mooncake_ec_connector.py>)、[Ascend Mooncake 单测代码](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/tests/ut/distributed/ec_transfer/test_ec_mooncake_connector.py>)、[Ascend EC Memcache 命中规则](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/distributed/ec_transfer/ec_memcache_connector.py>)

### dense linear 在线 NVFP4 · [sgl-project/sglang#34302](https://github.com/sgl-project/sglang/pull/34302)

对 dense linear shard 在线转换 NVFP4，按 token 量化激活，通过逐行 alpha 的 FlashInfer backend 执行。

**未发现支持 · 目标基线不可用 · 静态分析**。NVFP4 的 epilogue 依赖 NVIDIA FlashInfer SM10X。Ascend 的 MXFP4 权重布局和 scale 语义不同，须使用独立量化策略。

- 依赖或阻塞。需要 NPU 对应 FP4 硬件和 per-token scaling 算子。
- 下一步。在支持的 NPU 验证对应的 MXFP4 dense checkpoint 和在线转换方案。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/34302/files>)、[目标 W4A4 方法](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/quantization/methods/w4a4/w4a4_mxfp4.py>)

### weight-cache daemon 协议版本握手 · [sgl-project/sglang#46470](https://github.com/sgl-project/sglang/pull/46470)

在 IPC 取权重前校验 engine 与 daemon 的协议版本，拒绝不匹配或无版本直接获取。

**无法确认 · 小范围适配 · 静态分析**。设备无关的版本握手可借鉴。实际要在 vLLM 自己的 preload daemon 与 loader 协议中实现。

- 依赖或阻塞。须确认现有协议版本、升级策略及错误是否触发预期的重启或回退。
- 下一步。测试同版本继续加载、不同版本前置拒绝以及 daemon 重启。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/46470/files>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### T-HEAD SAIL DeepGEMM GEMM/MoE 后端 · [sgl-project/sglang#47588](https://github.com/sgl-project/sglang/pull/47588)

接入 SAIL 的 DeepGEMM、DeepEP 和 fused JIT kernels，为 PPU 承载多精度 routed experts。

**未发现支持 · 目标基线不可用 · 静态分析**。目标是 SAIL 专用 PPU，不能直接用于 Ascend。可参考其后端注册方式与 precision routing。

- 依赖或阻塞。DeepGEMM for SAIL 的 grouped-GEMM API、权重布局及调优参数依赖 PPU。
- 下一步。有同样需求时先核对 Ascend grouped matmul、权重布局和 EP 组合。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/47588/files>)、[目标 MoE backend](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/ops/fused_moe/fused_moe.py>)

### 分片 KV 的 HiCache File L3 · [sgl-project/sglang#52462](https://github.com/sgl-project/sglang/pull/52462)

KV cache sharding 的 prefill ranks 可把自己的页写到共享 File L3，新 owner 可跨 rank 持久恢复。

**部分支持 · 较大改造 · 静态分析**。当日 Ascend main 已有 AscendStore KV Pool 与 HiSparse/PCP 的组合，现有分片测试针对 AscendStore 存储契约。SGLang 本次引入的共享单文件键、ownership 迁移及恢复语义需要单独适配。

- 依赖或阻塞。核对 page ownership、prefix key、rank 重启、并发写及原子可见性。
- 下一步。用 PCP=2 执行保存、清理/重启并改变 owner 后重载，比较命中和 logits。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/52462/files>)、[AscendStore 实现](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store>)、[PCP 与 AscendStore KVPP 测试代码](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/tests/ut/distributed/ascend_store/test_mooncake_pcp_kvpp.py>)、[目标 CP 说明](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/docs/source/user_guide/feature_guide/context_parallel.md>)

### Ling3/Bailing MoE 的原生 TP-only FP8 · [sgl-project/sglang#48390](https://github.com/sgl-project/sglang/pull/48390)

对 block FP8 routed/shared/NextN 权重进行 rank-local 重新量化并匹配原生 Ling3 MoE。

**部分支持 · 较大改造 · 静态分析**。配套 vLLM 有 Bailing MoE V3 注册，Ascend 有模型和量化层适配。具体 Ling3 checkpoint 的 clamp 与 TP 重新量化还需逐层核对。

- 依赖或阻塞。需验证 per-rank 尺度与 shared expert partial-K 算子，确保不支持的 topology 会报错。
- 下一步。用同一 checkpoint 对比 BF16 与 FP8，并跑 TP1/TP2 的路由和 logits。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/48390/files>)、[配套模型注册](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/models/registry.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### Intel AMX AutoRound W8A16 与 W4/W8/W16 混合 · [sgl-project/sglang#53351](https://github.com/sgl-project/sglang/pull/53351)

为 CPU AMX 识别并运行 W8A16、W4A16 及混合精度 checkpoint，支持按层动态激活量化。

**未发现支持 · 较大改造 · 静态分析**。AMX 使用自己的整数 kernel。Ascend 可支持若干量化格式，但须核对 AutoRound checkpoint loader 与逐层混合 dispatch。

- 依赖或阻塞。需要确认 dense 与视觉层的 scale、packed layout、bias 和不量化层保持原 dtype。
- 下一步。先在 NPU 校验各类线性层，再跑混合精度图文模型的准确度回归。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/53351/files>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### P/D route 协商后端和 wire version · [sgl-project/sglang#53825](https://github.com/sgl-project/sglang/pull/53825)

在 /route 带上 transfer backend 和协议版本，拒绝不兼容的混部署。当前所有后端仅声明 v0。

**部分支持 · 小范围适配 · 静态分析**。Ascend 有 Mooncake 控制面，可将协商思路移植到实际的连接建立流程。现有目标连接器使用不同的消息结构。

- 依赖或阻塞。定义版本区间、向后兼容和错误传播策略，当前上游 PR 尚未切换数据帧。
- 下一步。用两个 NPU worker 测同版本互通及版本/后端不一致时尽早拒绝。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/53825/files>)、[目标 Mooncake 控制面](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/vllm_ascend/distributed/kv_transfer/kv_p2p/mooncake/connector.py>)

### Nemotron Bolt E4B 的 BF16 GGUF DFlash drafter · [sgl-project/sglang#47279](https://github.com/sgl-project/sglang/pull/47279)

从 GGUF metadata 读取 DFlash 配置和张量，配合 Q4_K_M target 加载 BF16 draft。

**未发现支持 · 较大改造 · 静态分析**。目标主要阻塞是 Ascend 的 GGUF 模型/权重兼容和 DFlash draft 运行方式，而非仅文件格式转换。

- 依赖或阻塞。依赖 GGUF 配置映射、draft 与 target attention/滑窗语义，现范围排除了 packed drafter。
- 下一步。先在 NPU 验证 BF16 draft 和 GGUF target 各自加载，再检查生成一致性和接受率。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/47279/files>)、[目标模型注册表](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/models/registry.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### DeepSeek-V4.1 ratio-1/2 index top-k 支持 FlashInfer · [sgl-project/sglang#50651](https://github.com/sgl-project/sglang/pull/50651)

让 FlashInfer DSA top-k 选项覆盖 DeepSeek-V4.1 Flash 的低压缩率索引层。

**部分支持 · 目标基线不可用 · 静态分析**。目标 vLLM-Ascend 有 DeepSeek-V4.1 和自己实现的索引算子。FlashInfer 和相关 deterministic tie-break 需映射至 CANN/NPU kernel。

- 依赖或阻塞。区分 ratio-1/2 索引和目标平台的不同压缩、页表和 top-k 约定。
- 下一步。用低压缩率长上下文样本对比 NPU reference 和优化后的索引集合。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/50651/files>)、[Ascend DeepSeek-V4.1](<https://github.com/vllm-project/vllm-ascend/blob/e4580829dd97eaa587af00172a367cec52e00606/docs/source/tutorials/models/DeepSeek-V4.1-Flash.md>)

### Qwen-Image 2.1 TP 的参考图 VAE 缓存 · [sgl-project/sglang#54803](https://github.com/sgl-project/sglang/pull/54803)

已有单 rank 参考图 cache 扩展到多 rank，只有所有参与 rank 命中才跳过 VAE 编码。

**未发现支持 · 目标基线不可用 · 静态分析**。需要承载 Qwen-Image 的目标 Ascend 扩散框架。SGLang 方案可借鉴避免 rank 分歧导致 collective 不匹配。

- 依赖或阻塞。目标需要可用的 TP VAE 和一致的缓存键、rank 协商与回退。
- 下一步。在 TP2 上测试两个 rank 全命中、单边缺失和新 reference 三种情况。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/54803/files>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### HiDream-O1 图像 denoising 图重放 · [sgl-project/sglang#54909](https://github.com/sgl-project/sglang/pull/54909)

增加驻留单 rank DiT 的 breakable CUDA graph，按 prompt token 长度和图像 patch grid 精确匹配。

**未发现支持 · 目标基线不可用 · 静态分析**。目标 vLLM-Ascend LLM 基线未含此 diffusion pipeline。需在目标扩散框架单独实现 ACL 图与 live conditioning 输入。

- 依赖或阻塞。依赖 HiDream 的位置 grid、dense attention bias 与 shape 缓存。
- 下一步。先在目标扩散 NPU 验证单卡 eager，再比较候选图模式的结果和 fallback。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/54909/files>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### RL 权重更新接受预量化 MXFP8 experts · [sgl-project/sglang#51578](https://github.com/sgl-project/sglang/pull/51578)

新增在线量化实例接收已量化的 MXFP8 expert 权重与 scale 的路径，跳过第二次量化。

**部分支持 · 较大改造 · 静态分析**。Ascend 支持部分 MXFP8 MoE 权重格式。动态更新时需要把 NPU scale/weight 更新接到目标 loader 与 graph 的生命周期。

- 依赖或阻塞。权重和 scale 应同步更新，核对 shared experts、TP 切分及重载标记。
- 下一步。对同一 adapter/训练步分别加载 BF16 与预量化 MXFP8 更新，比较输出并验证连续两次更新。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/51578/files>)、[Ascend 当日源码树](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)

### SANA-WM 相机条件 Stage 1 图重放 · [sgl-project/sglang#54995](https://github.com/sgl-project/sglang/pull/54995)

首次让符合条件的 SANA-WM bidirectional Stage 1 请求走 breakable CUDA graph，并为每条请求构造实时 camera 条件。

**未发现支持 · 目标基线不可用 · 静态分析**。需要目标 SANA-WM 扩散运行时，Ascend LLM 的 ACL Graph 不能直接复用这一 CUDA pipeline。

- 依赖或阻塞。须保护 rays/Plücker embedding 与 request 的绑定，避免不同轨迹复用陈旧条件。
- 下一步。在相同 shape 的不同相机轨迹上比较 eager/graph 输出，再测非匹配形状回退。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/54995/files>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/e4580829dd97eaa587af00172a367cec52e00606>)


### 特性 PR 适配分级汇总

以下按本报告指定的 Ascend 基线评估，每个特性 PR 一行。分级来自本节证据的静态分析，不代表目标环境实测；混合 PR 按接通完整能力所需的最高难度归级，单独可复用的部分在表中说明。

“无需适配”表示已有同类能力可复用，仍须核对模型、芯片、镜像和配置；“低难度”主要涉及上游版本同步、配置及设备无关接口；“中难度”涉及局部接口、元数据、权重格式或已有 NPU 路径的对接；“高难度”涉及算子、执行器、分布式通信、内存生命周期或缺失模型/管线的较大改造。“无法适配（原实现）”限于绑定其他设备后端的原实现，同类能力可另行设计 NPU 方案；缺少模型或管线不能单独作为无法适配的依据。“待复核”表示现有证据不足以判断难度。低难度项仍需升级或回移，不能视为报告日基线已支持。

分类采用“侧别：一级分类 / 二级分类”，第一项为主分类，最多补一个次分类。框架侧描述服务与执行组织，模型侧描述模型能力接入，算子侧描述实际计算实现。模型侧 Attention、算子侧 Attention计算的二级分类直接写 MHA/GQA/MLA/DSA/GDN/KDA 等具体类别；模型名、后端与 Prefill/Decode 阶段在特性名称或说明中补充。

算子语言/DSL 与目标平台在算子侧分类后用括号注明，依据本 PR 修改的 kernel 或 PyTorch 组合计算；仅接通已有后端的 PR 归框架侧或模型侧。FlashInfer/AITER/CANN 为库，CUDA Graph/AclGraph 为执行机制，均不作为语言。完整范围见技能的 [三侧特性分类](../../.agents/skills/upstream-feature-radar/references/feature-taxonomy.md)。

性能评估先分级，再简述依据。正向收益按所述场景主要指标的相对改善幅度分为：**高收益 ≥20%**、**中收益 5%～<20%**、**低收益 >0%～<5%**；吞吐、降时、内存/容量分别注明，档位不能跨指标直接比较。另列**收益混合**（同一主要指标随场景有升有降）、**负收益**（所测主要指标退化）、**待验证**（缺有效对照、仅历史或模拟数据）和**无直接收益**（主要是接入、兼容或观测能力）。场景受限项在说明中保留退化与代价。分级依据归档上游证据，不代表本报告vLLM-Ascend基线实测；完整数据保留在 analysis.json，来源见各项链接。

| 特性 PR | 特性 | 特性类型 | 适配等级 | 主要依据与边界 | 性能提升评估 |
| --- | --- | --- | --- | --- | --- |
| [sgl-project/sglang#44851](https://github.com/sgl-project/sglang/pull/44851) | Gemma4 无视觉和音频塔的文本服务 | 模型侧：多模态组件 / 视觉Encoder、音频Encoder；框架侧：多模态与池化 / 纯文本服务 | 无需适配 | 已有 Gemma4 塔标记及 language-model-only/StageMissingLayer；按模型变体核对 tokenizer 并拒绝媒体请求。 | **中收益（内存/容量）**：XPU文本模式权重占用降约9.1%，KV容量增8.1%；未测推理速度。 [性能依据](<https://github.com/sgl-project/sglang/pull/44851>) |
| [sgl-project/sglang#41567](https://github.com/sgl-project/sglang/pull/41567) | Ascend 多模态 embedding 跨实例缓存 | 框架侧：多模态与池化 / Encoder缓存 | 无需适配 | 已有 ECMooncakeConnector 和 ECMemcacheConnector，可跨实例复用 encoder 输出；核对模型键、地址及设备同步。 | **中收益（场景受限）**：A3/A5全命中时串行TTFT降19.5%/3.4%，并发请求吞吐反降1.7%/6.6%。 [性能依据](<https://github.com/sgl-project/sglang/pull/41567>) |
| [vllm-project/vllm#68577](https://github.com/vllm-project/vllm/pull/68577) | Nomic BERT embedding 模型 LoRA | 模型侧：池化与适配器 / LoRA模块映射 | 低难度 | 同步 Nomic BERT 模型级 LoRA 标记与 packed 映射，复用现有注册和 NPU LoRA，验证 pooling 输出。 | **无直接收益**：接通Nomic BERT LoRA映射，主要是能力扩面，未证明吞吐提升。 [性能依据](<https://github.com/vllm-project/vllm/pull/68577>) |
| [vllm-project/vllm#71279](https://github.com/vllm-project/vllm/pull/71279) | Rust Messages 接入分离式推理传输参数 | 框架侧：PD分离 / KV传输；框架侧：服务与路由 / API协议 | 低难度 | 同步 Rust Messages #64998 及传输字段，验证与目标 P/D/EC connector 的协议兼容。 | **无直接收益**：接通Messages的P/D参数转发，未测真实连接器下的加速效果。 [性能依据](<https://github.com/vllm-project/vllm/pull/71279>) |
| [vllm-project/vllm#71596](https://github.com/vllm-project/vllm/pull/71596) | Rust 前端导出 KVCR 存储层指标 | 框架侧：可靠性与观测 / 指标 | 低难度 | 同步 Rust KVCR telemetry 注册、labels 和采样时序；仅在实际启用兼容 KVCR tier 时生效。 | **无直接收益**：新增Rust KVCR指标导出，用于观测，未直接优化缓存执行。 [性能依据](<https://github.com/vllm-project/vllm/pull/71596>) |
| [vllm-project/vllm#67704](https://github.com/vllm-project/vllm/pull/67704) | ROCm MTP draft 本地 argmax | 模型侧：草稿模型与输出头 / MTP head；框架侧：投机推理 / MTP | 中难度 | 复用 NPU GLM/DeepSeek drafter，对齐 TP 本地 argmax、tie-break 和全局 winner 归并。 | **待验证**：本地argmax可能减少草稿logits汇聚；只有正确性验证，尚无速度结果。 [性能依据](<https://github.com/vllm-project/vllm/pull/67704>) |
| [vllm-project/vllm#70941](https://github.com/vllm-project/vllm/pull/70941) | Mooncake 混合缓存的 Mamba 检查点回退 | 框架侧：缓存与内存 / Prefix Cache；框架侧：PD分离 / 连接器 | 中难度 | 同时适配检查点回退与默认关闭的 #71513，核对 Mamba 对齐块、strict/conditional P/D 路由。 | **待验证**：多轮请求可能复用Mamba前缀，但首轮需补算尾段，尚无服务性能对照。 [性能依据](<https://github.com/vllm-project/vllm/pull/70941>) |
| [vllm-project/vllm#71179](https://github.com/vllm-project/vllm/pull/71179) | CPU KV resident 与 retained gauges | 框架侧：可靠性与观测 / 指标 | 中难度 | 在实际 CPU/NPU offload manager 同步 gauges 和 eviction 触发，区分 lease、active pin 与 resident，依赖 #70151。 | **无直接收益**：新增CPU KV容量指标，缓存保留策略不变，可辅助后续调优。 [性能依据](<https://github.com/vllm-project/vllm/pull/71179>) |
| [vllm-project/vllm#67535](https://github.com/vllm-project/vllm/pull/67535) | KV tiering 同步查询指标 | 框架侧：可靠性与观测 / 指标 | 中难度 | 按实际 TieringOffloadingSpec/AscendStore 同步查询边界统计，补指标并核对旧面板语义。 | **无直接收益**：新增KV分层查询指标，帮助定位阻塞，未直接减少查询或采样开销。 [性能依据](<https://github.com/vllm-project/vllm/pull/67535>) |
| [vllm-project/vllm#71535](https://github.com/vllm-project/vllm/pull/71535) | DiffusionGemma 设备端归一化 | 模型侧：多模态组件 / 视觉Encoder | 中难度 | 复用 Gemma4 归一化基础，先确认 NPU DiffusionGemma runner，再对齐视觉 patch、图执行和 pixel dtype。 | **待验证**：设备端归一化可能节省传输与CPU开销，仅有输出一致性证据。 [性能依据](<https://github.com/vllm-project/vllm/pull/71535>) |
| [sgl-project/sglang#46470](https://github.com/sgl-project/sglang/pull/46470) | weight-cache daemon 协议版本握手 | 框架侧：权重与适配器 / 权重缓存；框架侧：可靠性与观测 / 协议兼容 | 中难度 | 在 vLLM preload daemon/loader 协议加入版本握手，定义升级、错误、重启和回退行为。 | **无直接收益**：新增权重缓存协议握手，改善兼容性，并增加一次启动期往返。 [性能依据](<https://github.com/sgl-project/sglang/pull/46470>) |
| [sgl-project/sglang#53825](https://github.com/sgl-project/sglang/pull/53825) | P/D route 协商后端和 wire version | 框架侧：PD分离 / 传输协议；框架侧：可靠性与观测 / 协议兼容 | 中难度 | 在 Mooncake 控制面定义 backend/wire version 协商、兼容区间和错误传播；本 PR 尚未切换数据帧。 | **无直接收益**：主要提前发现P/D协议不兼容，传输帧及推理计算未改变。 [性能依据](<https://github.com/sgl-project/sglang/pull/53825>) |
| [vllm-project/vllm#71226](https://github.com/vllm-project/vllm/pull/71226) | Muse Spark online expert 与 MegaMoE 混合分派 | 模型侧：MoE/FFN / 模型专用融合路径 | 高难度 | 需将 online scale 资格与 CANN MegaMoE/普通 kernel 分派对齐，不能直接沿用 NVFP4/TRTLLM。 | **无直接收益**：主要保证online experts兼容，回退与混合分派的净性能尚未测量。 [性能依据](<https://github.com/vllm-project/vllm/pull/71226/files>) |
| [vllm-project/vllm#69998](https://github.com/vllm-project/vllm/pull/69998) | Kimi K3.1 低延迟 TP8/DCP8/DCP16 解码 | 模型侧：Attention / DSA、KDA、MLA；算子侧：Attention计算 / DSA、KDA、MLA（CuTe DSL · NVIDIA CUDA） [CuTe DSL实现](<https://github.com/vllm-project/vllm/blob/223e2b0b239a717ac8caecfacbe49d106875a36f/vllm/models/kimi_k3/nvidia/specialized_decode/cutedsl/dsa/attn_sparse.py>) | 高难度 | 已有专用镜像模型部署，低延迟 TP8/DCP8/DCP16 仍需匹配 NPU DSA/KDA/MoE 与 decode 聚合拓扑。 | **中收益（部分配置）**：CUDA各自拓扑对照中，tok/s/GPU增0.7%–12.0%；不同并发与开关的收益不可叠加。 [性能依据](<https://github.com/vllm-project/vllm/pull/69998>) |
| [vllm-project/vllm#63729](https://github.com/vllm-project/vllm/pull/63729) | ROCm Muse Spark 的 FP8/BF16 EPLB | 框架侧：调度与均衡 / EPLB；模型侧：MoE/FFN / 路由专家 | 高难度 | 需先确认 Muse Spark NPU 基座，再对接 EPLB redundant expert、量化权重 staging 和专家迁移。 | **收益混合**：MI325X上EPLB吞吐变化为−4.5%～+3.8%，受输入长度、并发和专家调优影响。 [性能依据](<https://github.com/vllm-project/vllm/pull/63729>) |
| [vllm-project/vllm#57968](https://github.com/vllm-project/vllm/pull/57968) | 路由专家记录的共享对象存储 | 框架侧：RL / 路由回放 | 高难度 | 复用捕获 hook 后仍需对齐 aux-output 对象存储、span/布局、cache_salt 隔离、过期与取消生命周期。 | **待验证（配置相关）**：早期测试中 group scope 吞吐降 2%–5%，trajectory scope 降 57%，与前缀命中减少相关。独立写入开销小于 0.5%，合入版本尚待复测。 [性能依据](<https://github.com/vllm-project/vllm/pull/57968>) |
| [vllm-project/vllm#67585](https://github.com/vllm-project/vllm/pull/67585) | Alpamayo 2 Edge 文本推理 | 模型侧：模型接入 / 新模型/新变体 | 高难度 | 配套未注册 Alpamayo2Edge，需补模型、Cosmos3-Edge 视觉/文本、权重映射、attention 与停止标记。 | **无直接收益**：新增Alpamayo 2 Edge模型支持，尚无速度对照。 [性能依据](<https://github.com/vllm-project/vllm/pull/67585>) |
| [vllm-project/vllm#69369](https://github.com/vllm-project/vllm/pull/69369) | NIXL push 扩展混合缓存 PP 与同尺寸 DCP | 框架侧：PD分离 / 异构并行拓扑；框架侧：长序列 / DCP | 高难度 | 重接 NIXL push 的 PP stage 布局与 SSM 状态传输；SSM-only/异构 DCP 仍受限，不能泛化任意组合。 | **待验证**：新增NIXL push的PP/DCP部署组合，缺少吞吐和延迟对照。 [性能依据](<https://github.com/vllm-project/vllm/pull/69369>) |
| [sgl-project/sglang#53168](https://github.com/sgl-project/sglang/pull/53168) | 不建 KV cache 的单次 prefill 层栈接口 | 框架侧：多模态与池化 / hidden-state提取；算子侧：Attention计算 / GQA（PyTorch组合 · Torch CPU/CUDA（取决于输入设备；正确性含CPU测试）） [PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/373dbd50c1e1c5ff4f6d6ec314fff952a24b189e/python/sglang/srt/model_executor/prefill_only.py>) | 高难度 | 需新增适合 vLLM/NPU runner 的单次 prefill 层栈接口，保证无 paged KV 且模型层不依赖 decode 状态。 | **待验证**：新增层栈接口未单独测性能；后续调用方的forward降时不能计作本PR独立收益。 [性能依据](<https://github.com/sgl-project/sglang/pull/53168>) |
| [sgl-project/sglang#52162](https://github.com/sgl-project/sglang/pull/52162) | FLUX.3 支持 diffusers 格式 LoRA | 模型侧：池化与适配器 / LoRA模块映射 | 高难度 | 需先有 Ascend FLUX.3 Diffusion 管线，再移植 diffusers LoRA 的 QKV/MLP adapter 命名与加载。 | **无直接收益**：主要新增FLUX.3 LoRA格式兼容，没有推理加速证据。 [性能依据](<https://github.com/sgl-project/sglang/pull/52162>) |
| [sgl-project/sglang#43947](https://github.com/sgl-project/sglang/pull/43947) | sglang-miles routed experts 的 zstd 响应 | 框架侧：RL / 路由回放；框架侧：CPU优化 / 序列化 | 高难度 | 需对齐 routed-expert aux-output 和 zstd HTTP 客户端，覆盖路由顺序、响应编码默认值与 replay 性能。 | **待验证**：历史H200测试中，路由回放额外开销从7.7%降至1.8%；重基后未复测，对照也非同期。 [性能依据](<https://github.com/sgl-project/sglang/pull/43947>) |
| [sgl-project/sglang#36153](https://github.com/sgl-project/sglang/pull/36153) | Intel CPU Ulysses SP 打包 QKV | 框架侧：长序列 / Ulysses/SP；算子侧：数据搬运与缓存 / QKV打包（C++（CPU） · Intel CPU） [C++（CPU）实现](<https://github.com/sgl-project/sglang/blob/5cadfffa47cd4ce72fe6cfbe0bfd49f4752a112a/python/sglang/kernels/aot/csrc/cpu/ulysses_qkv.cpp>) | 高难度 | 不能复用 CPU kernel/SHM，需将 packed QKV、group-aware 通信映射到 NPU 内存与 HCCL。 | **待验证**：QKV打包和SHM通信可能减少CPU开销，尚无速度对照。 [性能依据](<https://github.com/sgl-project/sglang/pull/36153>) |
| [sgl-project/sglang#32602](https://github.com/sgl-project/sglang/pull/32602) | Ascend 在线 W4A4 MXFP4 MoE | 框架侧：权重与适配器 / 在线量化；模型侧：MoE/FFN / 路由专家 | 高难度 | 预量化 W4A4 已有基础，在线转换仍需 loader、W13/W2 分片完成标记、NPU 格式转换及峰值内存管理。 | **待验证**：历史加载峰值内存降65.8%；当前重基版本未复测，不能据此承诺推理加速。 [性能依据](<https://github.com/sgl-project/sglang/pull/32602>) |
| [sgl-project/sglang#52462](https://github.com/sgl-project/sglang/pull/52462) | 分片 KV 的 HiCache File L3 | 框架侧：缓存与内存 / 分层缓存；框架侧：缓存与内存 / Prefix Cache | 高难度 | 需重接共享单文件 key、page ownership、rank 迁移/重启、并发写和原子恢复语义。 | **待验证**：File L3命中可减少前缀重算，实际收益取决于存储读取与重算耗时。 [性能依据](<https://github.com/sgl-project/sglang/pull/52462>) |
| [sgl-project/sglang#48390](https://github.com/sgl-project/sglang/pull/48390) | Ling3/Bailing MoE 的原生 TP-only FP8 | 模型侧：MoE/FFN / 路由专家、共享专家；框架侧：权重与适配器 / 分片/重排 | 高难度 | 已有 Bailing MoE 基础，Ling3 checkpoint 仍需对齐 clamp、TP 重新量化、per-rank scale 与 shared-expert partial-K。 | **待验证**：已验证FP8并行组合的精度，重分片与专家执行的性能尚未对照。 [性能依据](<https://github.com/sgl-project/sglang/pull/48390>) |
| [sgl-project/sglang#53351](https://github.com/sgl-project/sglang/pull/53351) | Intel AMX AutoRound W8A16 与 W4/W8/W16 混合 | 框架侧：权重与适配器 / 分片/重排；算子侧：量化与转换 / Quant/Dequant、权重打包（PyTorch组合 · Intel CPU） [PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/b9e06f7015a1966429c5d9c55d1ed8999f14cf80/python/sglang/srt/hardware_backend/cpu/quantization/gptq_kernels.py>) | 高难度 | AMX kernel 不可直接复用，需对齐 AutoRound checkpoint、逐层混合 dispatch、packed scale/bias 与原 dtype。 | **待验证**：复用已有AMX GEMM，新增加载期转换与混合精度支持，未测吞吐改善。 [性能依据](<https://github.com/sgl-project/sglang/pull/53351>) |
| [sgl-project/sglang#47279](https://github.com/sgl-project/sglang/pull/47279) | Nemotron Bolt E4B 的 BF16 GGUF DFlash drafter | 模型侧：草稿模型与输出头 / D-Flash drafter；框架侧：权重与适配器 / GGUF加载 | 高难度 | 需补齐 NPU GGUF 配置/权重兼容和 DFlash draft 路径，核对 target/draft attention 与滑窗。 | **负收益**：H100、TP1、block=8时，C1/C4输出吞吐降32.1%/20.3%，GGUF验算成本较高。 [性能依据](<https://github.com/sgl-project/sglang/pull/47279>) |
| [sgl-project/sglang#54803](https://github.com/sgl-project/sglang/pull/54803) | Qwen-Image 2.1 TP 的参考图 VAE 缓存 | 框架侧：多模态与池化 / Encoder缓存；模型侧：多模态组件 / VAE | 高难度 | 需先具备 Ascend Qwen-Image TP VAE 管线，再实现一致缓存键、rank 协商及 reference-image 回退。 | **中收益（缓存命中）**：2×B300、TP2复用参考图时，E2E P50约降6%；单GPU变化在噪声内。 [性能依据](<https://github.com/sgl-project/sglang/pull/54803>) |
| [sgl-project/sglang#54909](https://github.com/sgl-project/sglang/pull/54909) | HiDream-O1 图像 denoising 图重放 | 框架侧：图执行与编译 / CUDA Graph；模型侧：多模态组件 / DiT | 高难度 | 需先补 HiDream-O1 Diffusion 管线，再实现 ACL Graph、live conditioning、position grid 与 shape 缓存。 | **低收益**：B200上1024²/2048²的HTTP P50降3.29%/0.75%；图内存增284 MiB、启动慢约2秒。 [性能依据](<https://github.com/sgl-project/sglang/pull/54909>) |
| [sgl-project/sglang#51578](https://github.com/sgl-project/sglang/pull/51578) | RL 权重更新接受预量化 MXFP8 experts | 框架侧：RL / 训练推理权重同步 | 高难度 | 将预量化 MXFP8 expert 更新接入 NPU loader/graph，保证 weight/scale 原子一致及 TP/shared-expert 切分。 | **待验证**：VR200上预量化权重更新耗时2.0秒，可省再量化；缺少有效速度对照。 [性能依据](<https://github.com/sgl-project/sglang/pull/51578>) |
| [sgl-project/sglang#54995](https://github.com/sgl-project/sglang/pull/54995) | SANA-WM 相机条件 Stage 1 图重放 | 框架侧：图执行与编译 / CUDA Graph；模型侧：多模态组件 / DiT | 高难度 | 需先有 SANA-WM 运行时，再对接相机条件图回放，保证 rays/Plücker embedding 不跨请求误复用。 | **低收益**：B200上Stage 1视频E2E P50降2.74%，代价是峰值显存增约2.54 GiB。 [性能依据](<https://github.com/sgl-project/sglang/pull/54995>) |
| [vllm-project/vllm#67392](https://github.com/vllm-project/vllm/pull/67392) | Muse Spark PTPC FP8 可选 AITER experts | 模型侧：MoE/FFN / 路由专家 | 无法适配（原实现） | 原 Muse Spark PTPC FP8 experts 绑定 AMD AITER；NPU 需另选兼容量化格式与专家 kernel。 | **中收益（场景受限）**：MI325X、TP4+EP4的吞吐约增3%–10%；1k/1k、C64反降2.1%。 [性能依据](<https://github.com/vllm-project/vllm/pull/67392>) |
| [vllm-project/vllm#67891](https://github.com/vllm-project/vllm/pull/67891) | Intel XPU block FP8 的 W8A8/W8A16 选择 | 框架侧：权重与适配器 / 量化执行路径 | 无法适配（原实现） | 原 W8A8/W8A16 选择绑定 Xe3p/XPU kernel；NPU 应依自身 FP8 硬件矩阵和 fallback 格式实现。 | **待验证**：按XPU能力选择FP8路径，可能改善计算效率，但未提供性能对照。 [性能依据](<https://github.com/vllm-project/vllm/pull/67891>) |
| [vllm-project/vllm#71023](https://github.com/vllm-project/vllm/pull/71023) | FlashInfer CAKE attention backend | 模型侧：Attention / GQA | 无法适配（原实现） | 原 CAKE backend 绑定 NVIDIA FlashInfer 及 NVFP4 KV 构建；NPU 需独立 attention 实现。 | **待验证**：GB200/1M上下文的模拟权重测试中，TPS/GPU增1%–7%；真实权重负载及NPU需重测。 [性能依据](<https://github.com/vllm-project/vllm/pull/71023>) |
| [vllm-project/vllm#69179](https://github.com/vllm-project/vllm/pull/69179) | AMD AITER W4A16 支持 MiniMax MXFP4 checkpoint | 模型侧：MoE/FFN / 路由专家 | 无法适配（原实现） | 原 Quark MXFP4/AITER 路径绑定 AMD；NPU MiniMax 需另核对模型版本、interleave、router 和 scale。 | **高收益（场景受限）**：MI325X短输入吞吐较EMULATION达3.4–3.6倍、较triton_unfused达1.7–1.8倍；对后者TTFT反增4%–33%。 [性能依据](<https://github.com/vllm-project/vllm/pull/69179>) |
| [sgl-project/sglang#34302](https://github.com/sgl-project/sglang/pull/34302) | dense linear 在线 NVFP4 | 框架侧：权重与适配器 / 在线量化；模型侧：MoE/FFN / Dense FFN | 无法适配（原实现） | 原 NVFP4 epilogue 绑定 NVIDIA FlashInfer SM10X；NPU MXFP4 布局与 scale 不等价，需另设量化方案。 | **高收益**：B300单卡、batch=1解码吞吐约增83%；依赖NVFP4专用kernel，NPU需重测。 [性能依据](<https://github.com/sgl-project/sglang/pull/34302>) |
| [sgl-project/sglang#47588](https://github.com/sgl-project/sglang/pull/47588) | T-HEAD SAIL DeepGEMM GEMM/MoE 后端 | 模型侧：MoE/FFN / 路由专家；算子侧：激活与归一化 / 融合激活量化（CUDA C++ · SAIL PPU（HGCC）；Triton · SAIL PPU） [CUDA C++实现](<https://github.com/sgl-project/sglang/blob/806ce2cfa9df57a47d6ac5f82efcbc449606e7df/python/sglang/kernels/jit/csrc/sail/silu_and_mul_post_quant_mxfp4.cuh>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/806ce2cfa9df57a47d6ac5f82efcbc449606e7df/python/sglang/kernels/ops/moe/ep_moe_kernels.py>) | 无法适配（原实现） | 原 DeepGEMM backend 绑定 T-HEAD SAIL PPU 的 grouped-GEMM、布局和调优接口，不能在 NPU 执行。 | **待验证**：融合激活/量化及专用GEMM有降开销潜力，尚无速度测试。 [性能依据](<https://github.com/sgl-project/sglang/pull/47588>) |
| [sgl-project/sglang#50651](https://github.com/sgl-project/sglang/pull/50651) | DeepSeek-V4.1 ratio-1/2 index top-k 支持 FlashInfer | 模型侧：Attention / DSA | 无法适配（原实现） | 原 top-k backend 依赖 FlashInfer；NPU 需另用 CANN 索引算子，并核对 ratio、tie-break、压缩与页表。 | **负收益（算子级）**：B300上FlashInfer top-k耗时为原路径的1.71–2.91倍，确定性模式更慢；默认路径基本不变。 [性能依据](<https://github.com/sgl-project/sglang/pull/50651>) |
| [vllm-project/vllm#71389](https://github.com/vllm-project/vllm/pull/71389) | EmbeddingGemma2 设备端归一化 | 模型侧：多模态组件 / 视觉Encoder | 待复核 | 模型已注册，但 NPU 完整 EmbeddingGemma2 执行及归一化路径缺直接依据，需先确认可部署性与 tensor/dtype 契约。 | **待验证**：uint8像素传输可能减少搬运与CPU负担，设备归一化的净收益尚未测量。 [性能依据](<https://github.com/vllm-project/vllm/pull/71389>) |
| [vllm-project/vllm#71333](https://github.com/vllm-project/vllm/pull/71333) | Nemotron Shortcut 批次分片采样 | 模型侧：草稿模型与输出头 / 模型级采样接口；框架侧：并行与通信 / TP | 待复核 | 模型和 MTP 注册不能证明 NPU 可部署；先核实 Nemotron Shortcut 主/草稿执行路径，再评估分片 logits 与归并。 | **待验证**：批次分片可减少重复logits/采样，实际收益受batch和归并开销影响，尚未测速度。 [性能依据](<https://github.com/vllm-project/vllm/pull/71333>) |

共 **40 个特性 PR**：无需适配 **2** 个、低难度 **3** 个、中难度 **7** 个、高难度 **19** 个、无法适配（原实现） **7** 个、待复核 **2** 个。

## 性能增强

以下仍计为性能增强 PR，特性类型、算子语言与收益分级沿用上表口径。适配难度为相对本报告历史 Ascend 基线的静态改造成本估算；尚未逐项核对配套提交包含性及等价 NPU 路径，不表示报告日已支持或目标环境实测。表中保留算子/阶段与端到端收益的区别；同场景优化不可直接相加。

| 性能增强 PR | 变更摘要 | 特性类型 | 适配等级 | 主要依据与边界 | 性能提升评估 |
| --- | --- | --- | --- | --- | --- |
| [vllm-project/vllm#60294](https://github.com/vllm-project/vllm/pull/60294) | gfx950 稀疏 indexer prefill 用 AITER MQA logits 降低开销。 | 模型侧：Attention / DSA | 无法适配（原实现） | 原prefill indexer依赖gfx950 AITER调优表与FlyDSL/Gluon；NPU不能直接采用该后端。 | **负收益（128K prefill）**：MI355X上GLM-5.3的128K、C1 TTFT增约1.9%（三组对照）；吞吐整体未见稳定改善。 [性能依据](<https://github.com/vllm-project/vllm/pull/60294>) |
| [vllm-project/vllm#60042](https://github.com/vllm-project/vllm/pull/60042) | ROCm 稀疏 indexer decode 复用 AITER paged MQA logits kernel。 | 模型侧：Attention / DSA | 无法适配（原实现） | 原indexer调度依赖AMD AITER paged_mqa_logits及Gluon/FlyDSL，NPU需独立稀疏indexer实现。 | **待验证（端到端）**：MI355X/MI325X完整服务收益处于噪声内；AITER算子降时10.8%–17.1%不等于E2E收益。 [性能依据](<https://github.com/vllm-project/vllm/pull/60042>) |
| [vllm-project/vllm#69020](https://github.com/vllm-project/vllm/pull/69020) | WNA16 linear 使用 Humming 快速路径，避免每次前向反量化。 | 框架侧：权重与适配器 / 量化执行路径 | 无法适配（原实现） | 原WNA16路径依赖GPU Humming kernel；NPU需另选packed-weight GEMM并验证batch invariance。 | **高收益（指定量化模式）**：H100、batch-invariant W4A16下，输出吞吐decode达3.35倍、mixed达2.44倍；各点单次，关闭该模式无变化。 [性能依据](<https://github.com/vllm-project/vllm/pull/69020>) |
| [vllm-project/vllm#53273](https://github.com/vllm-project/vllm/pull/53273) | Gemma4 将 attention 后的 residual add 合入 pre-FFN RMSNorm。 | 模型侧：MoE/FFN / 模型专用融合路径 | 低难度 | 可回移Gemma4残差连接改动，需确认NPU RMSNorm双输入契约及MTP残差链。 | **待验证（端到端）**：每层少一次add，trace约省0.32 ms/forward；ROCm服务吞吐、TTFT和TPOT仍在噪声内。 [性能依据](<https://github.com/vllm-project/vllm/pull/53273>) |
| [vllm-project/vllm#71155](https://github.com/vllm-project/vllm/pull/71155) | Laguna 的既有 DFlash SWA 层使用滑窗 KV allocation，减少占用。 | 模型侧：Attention / SWA；框架侧：投机推理 / D-Flash | 待复核 | 先确认Laguna主/草稿模型可在NPU运行，再对接DFlash滑窗KV manager与padding布局。 | **中收益（KV容量）**：B200上Laguna DFlash KV容量增6.2%，接受长度与输出一致；未测吞吐提升。 [性能依据](<https://github.com/vllm-project/vllm/pull/71155>) |
| [vllm-project/vllm#69521](https://github.com/vllm-project/vllm/pull/69521) | gfx115x 宽头分页 attention 改用 16-token tile。 | 算子侧：Attention计算 / GQA（Triton · AMD ROCm gfx115x） [Triton实现](<https://github.com/vllm-project/vllm/blob/618e6f0c6d30a4cde4a253907521e5d45ab0e194/vllm/v1/attention/ops/chunked_prefill_paged_decode.py>) | 高难度 | 需针对NPU重选tile与页表加载策略并迁移Triton kernel；gfx115x调优对其他GPU都可能退化。 | **中收益（长上下文Decode）**：gfx1151、32K输入时部分Qwen模型TPOT加速约1.05–1.11倍；仅改decode，其他架构不启用。 [性能依据](<https://github.com/vllm-project/vllm/pull/69521>) |
| [vllm-project/vllm#71317](https://github.com/vllm-project/vllm/pull/71317) | 以紧凑的描述符表示降低 NIXL encoder cache ACK 开销。 | 框架侧：CPU优化 / 序列化；框架侧：PD分离 / Encoder分离 | 中难度 | 需确认目标NPU EC连接器的CPU NIXL通路，生产者/消费者须同步descriptor wire格式并验证重注册。 | **高收益（EC受限负载）**：8×H100、64 GiB缓存/7消费者时吞吐达2.2–2.7倍，中位延迟下降；P99反而明显变差。 [性能依据](<https://github.com/vllm-project/vllm/pull/71317>) |
| [vllm-project/vllm#68845](https://github.com/vllm-project/vllm/pull/68845) | 合并 KV offload 已命中相邻来源范围，减少分段载入。 | 框架侧：缓存与内存 / CPU/存储卸载 | 低难度 | 设备无关的调度范围合并可回移，需保留跨tier优先级、稀疏间隙与token归属。 | **低收益（高命中E2E）**：H100、单tier高命中时generate延迟降1.8%；调度局部降33%–36%不能当作总收益。 [性能依据](<https://github.com/vllm-project/vllm/pull/68845>) |
| [vllm-project/vllm#70108](https://github.com/vllm-project/vllm/pull/70108) | 允许调节既有 HY V4 iHC 序列并行阈值。 | 框架侧：长序列 / SP（iHC） | 待复核 | 先确认Hy4的NPU模型及iHC/SP执行路径；仅同步阈值参数不能证明目标路径生效。 | **待验证**：iHC序列并行阈值可调，但PR仅提供精度结果，没有调参前后的速度对照。 [性能依据](<https://github.com/vllm-project/vllm/pull/70108>) |
| [vllm-project/vllm#70564](https://github.com/vllm-project/vllm/pull/70564) | FlashInfer CuTeDSL megakernel 使用 EP 的 CPU process group 初始化。 | 框架侧：并行与通信 / EP | 无法适配（原实现） | 原bootstrap服务于FlashInfer CuTe DSL+NVSHMEM，依赖NVIDIA通信内存；NPU应重评HCCL初始化成本。 | **低收益（KV容量）**：8×H200每卡释放526 MiB，KV token容量增约3.2%；不是decode计算加速。 [性能依据](<https://github.com/vllm-project/vllm/pull/70564>) |
| [vllm-project/vllm#66562](https://github.com/vllm-project/vllm/pull/66562) | 小 token 数的 SM100 MoE 放宽选择 Triton fallback 的阈值。 | 模型侧：MoE/FFN / 路由专家 | 中难度 | 需在NPU MoE dispatch上按专家shape和batch重新定界；SM100的Triton/CUTLASS阈值不可照搬。 | **中收益（小batch服务）**：B300、Gemma4-FP8的C16/C32输出吞吐增19%/14%；其他并发基本持平。 [性能依据](<https://github.com/vllm-project/vllm/pull/66562>) |
| [vllm-project/vllm#66792](https://github.com/vllm-project/vllm/pull/66792) | 用精确 Triton top-k/top-p 替代较慢实现，保留采样语义。 | 算子侧：采样与归约 / TopK/TopP采样（Triton · CUDA SM80+、ROCm gfx942/gfx950） [Triton实现](<https://github.com/vllm-project/vllm/blob/9792639fe1c5dd5f98f58e113913d82a7dc631a1/vllm/v1/sample/ops/topk_topp_triton.py>) | 高难度 | 需移植persistent/cooperative Triton采样、workspace与同步机制至NPU，现有实现只选择CUDA/ROCm设备。 | **高收益（采样算子级）**：数据中心NVIDIA GPU算子降时65%–70%，MI355X约43%；ROCm部分shape退化，未给出统一E2E提升。 [性能依据](<https://github.com/vllm-project/vllm/pull/66792>) |
| [vllm-project/vllm#70775](https://github.com/vllm-project/vllm/pull/70775) | UMBP block-outer 页按每块单一连续范围拷贝。 | 框架侧：缓存与内存 / CPU/存储卸载 | 中难度 | 需确认NPU存储后端的连续注册区与copy-engine等价路径，不能跨独立registration合并。 | **低收益（布局与合并组合）**：MI355X服务吞吐增1.2%–1.4%；对照同时改变KV布局，不能把全部收益单独归给范围合并。 [性能依据](<https://github.com/vllm-project/vllm/pull/70775>) |
| [vllm-project/vllm#70052](https://github.com/vllm-project/vllm/pull/70052) | decoder 本地命中后提前释放不再需要的 prefiller store。 | 框架侧：PD分离 / KV传输；框架侧：缓存与内存 / 缓存保留与驱逐 | 中难度 | 需核对NPU P2P会话、CPU pin和终止通知时序，避免重复fetch或释放仍被使用的store。 | **中收益（竞争缓存负载）**：GB10本地命中后释放prefiller pin，竞争请求中位延迟降9.5%；请求段吞吐未证明普遍改善。 [性能依据](<https://github.com/vllm-project/vllm/pull/70052>) |
| [vllm-project/vllm#71498](https://github.com/vllm-project/vllm/pull/71498) | NIXL 传输描述符一次构造为 Nx3 数组。 | 框架侧：CPU优化 / Host调度开销；框架侧：PD分离 / Encoder分离 | 中难度 | 需对接目标EC/NIXL注册API的Nx3数组与dtype/地址协议，并覆盖重启和首次媒体请求。 | **高收益（首次注册/重启）**：上游64 GiB注册负载中TTFT额外开销约降79%、瞬时host内存降57%；稳态吞吐路径不变。 [性能依据](<https://github.com/vllm-project/vllm/pull/71498>) |
| [vllm-project/vllm#69422](https://github.com/vllm-project/vllm/pull/69422) | Gemma4 最后一层 KV 计算只保留需要 logits 的行。 | 模型侧：MoE/FFN / 模型专用融合路径；框架侧：缓存与内存 / KV Cache管理 | 中难度 | 需对接NPU forward_kv_only和最后KV层切分，核对shared KV；LoRA/PP/量化KV等组合另受限制。 | **中收益（Prefill forward）**：RTX PRO 6000上4K/16K prefill forward降时约8.7%/18.1%；decode基本不变，非服务E2E对照。 [性能依据](<https://github.com/vllm-project/vllm/pull/69422>) |
| [sgl-project/sglang#50051](https://github.com/sgl-project/sglang/pull/50051) | 最后一个 decode 输出在 prefix-cache insert 完成前发送。 | 框架侧：服务与路由 / 流式输出；框架侧：缓存与内存 / Prefix Cache | 中难度 | 需映射vLLM输出交付与KV释放顺序，保留Mamba检查点、HiSparse和异常回收约束。 | **中收益（长上下文流式）**：GB300长上下文中，501K输入的全响应交互速率增13%；主要缩短末尾间隔，常规decode步耗时未改善。 [性能依据](<https://github.com/sgl-project/sglang/pull/50051>) |
| [sgl-project/sglang#54515](https://github.com/sgl-project/sglang/pull/54515) | 请求已持有 req_to_token 行时跳过重复 prefix rewrite。 | 框架侧：缓存与内存 / KV Cache管理；算子侧：数据搬运与缓存 / KV读写（Triton · SGLang设备端Triton路径（NPU未验证）） [Triton实现](<https://github.com/sgl-project/sglang/blob/1cc128b59b810b087646adb61402af748927200e/python/sglang/kernels/ops/memory/common.py>) | 中难度 | 需映射NPU req_to_token布局、in-place前缀生命周期与写入kernel空指针约定，覆盖chunk/session。 | **待验证**：跳过已持有前缀的重复读写与host切片，收益随前缀长度增长，但尚无benchmark数值。 [性能依据](<https://github.com/sgl-project/sglang/pull/54515>) |
| [sgl-project/sglang#52497](https://github.com/sgl-project/sglang/pull/52497) | 推测 verify 的 custom logit processor 可继续利用重叠调度。 | 框架侧：调度与均衡 / 异步调度；框架侧：投机推理 / 验算与接受策略 | 中难度 | 需把sampling barrier、已接受token历史和结果提交时序接入vLLM/NPU推测解码，保留grammar异常语义。 | **中收益（自定义logit处理）**：上游EAGLE验算中，所有请求带ThinkingBudget时吞吐增7%–18%；无processor路径基本持平。 [性能依据](<https://github.com/sgl-project/sglang/pull/52497>) |
| [sgl-project/sglang#54294](https://github.com/sgl-project/sglang/pull/54294) | 到达 decode transfer info 时提前排队既有最后一次 KV send。 | 框架侧：PD分离 / KV传输 | 中难度 | 需把Mooncake发送移到bootstrap就绪事件，处理锁、超时、abort与PP/DCP排除条件。 | **高收益（发送排队阶段）**：1P1D末次KV发送平均排队3.55→0.01 ms；TTFT变化仍在运行噪声内。 [性能依据](<https://github.com/sgl-project/sglang/pull/54294>) |
| [sgl-project/sglang#54415](https://github.com/sgl-project/sglang/pull/54415) | P/D 的小 H2D 拷贝避免争用 host-receive load-back copy engine。 | 框架侧：PD分离 / KV传输；框架侧：CPU优化 / Host调度开销 | 中难度 | 需用NPU支持的小整数上传机制避开大块load-back争用，验证host-receive/direct条件及流序。 | **待验证**：可避免小H2D上传排在大块KV回载之后；PR未给出可量化的性能对照。 [性能依据](<https://github.com/sgl-project/sglang/pull/54415>) |
| [sgl-project/sglang#53920](https://github.com/sgl-project/sglang/pull/53920) | constrained decoding 减少回滚副本和循环引用。 | 框架侧：服务与路由 / Structured Output；框架侧：CPU优化 / Host调度开销 | 低难度 | 设备无关的Python列表/DFS优化可回移，需对齐vLLM XGrammar回滚API、grammar mask及异常清理。 | **高收益（CPU局部微基准）**：CPython长历史三次回滚84.6→0.19 ms，树遍历约快3倍；使用no-op grammar，未测服务吞吐。 [性能依据](<https://github.com/sgl-project/sglang/pull/53920>) |
| [sgl-project/sglang#53970](https://github.com/sgl-project/sglang/pull/53970) | 已有 Kimi K3.1 verify lm_head 可通过 megakernel 合并 GEMM 启动。 | 模型侧：草稿模型与输出头 / LM head | 无法适配（原实现） | 原verify head依赖sgl-nvidia-mega的GB300 split-K实现，NPU需独立GEMM/归并与插件对接。 | **待验证**：模拟接受率且叠加外部megakernel及logit-scale改动；verify尾部35.6→约29.7 µs，不能归为本PR独立E2E收益。 [性能依据](<https://github.com/sgl-project/sglang/pull/53970>) |
| [sgl-project/sglang#47455](https://github.com/sgl-project/sglang/pull/47455) | HiSparse 删除重复的 DSA index-K 存储，提高现有 decode 容量。 | 框架侧：缓存与内存 / KV Cache管理；模型侧：Attention / DSA | 高难度 | 需将HiSparse层复用、index-K池分配和PP本地层映射接入NPU缓存管理；非直接同步配置。 | **待验证（容量与负载）**：Index-K预算估算降73.1%；吞吐对照同时把并发80增至136，不能作为等负载加速率。 [性能依据](<https://github.com/sgl-project/sglang/pull/47455>) |
| [sgl-project/sglang#52182](https://github.com/sgl-project/sglang/pull/52182) | 已有 H200 Muse Spark 路径增加 SM90 W4A16、融合 attention 和 prefill SP 快速实现。 | 模型侧：MoE/FFN / 模型专用融合路径；算子侧：Attention计算 / GQA（CUDA C++ · NVIDIA CUDA SM90；Triton · NVIDIA CUDA） [CUDA C++实现](<https://github.com/sgl-project/sglang/blob/90d13ce5d801b2625b979219d08453aa86a93eea/python/sglang/kernels/jit/csrc/muse_spark/extend_attention.cuh>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/90d13ce5d801b2625b979219d08453aa86a93eea/python/sglang/kernels/ops/moe/muse_spark_post_expert_finalize_triton.py>) | 无法适配（原实现） | 原Muse Spark路径绑定SM90 W4A16、PTX融合attention与GPU对称通信；NPU需重建算子和prefill SP。 | **高收益（Muse Spark整条路径）**：8×H200吞吐增78%–121%，包含MoE、Attention与SP的联合收益；各子项不能重复相加。 [性能依据](<https://github.com/sgl-project/sglang/pull/52182>) |
| [sgl-project/sglang#53372](https://github.com/sgl-project/sglang/pull/53372) | Inkling2 对 qkvr 权重按 source 分组，避免重复 prefill 计算。 | 算子侧：GEMM / Dense GEMM（PyTorch组合 · NVIDIA CUDA（SM120测量）） [PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/0037bf7a3f8291d3b45c448fde1bcb23ac8e04e9/python/sglang/srt/models/inkling_common/inkling2_attn.py>)；框架侧：权重与适配器 / 分片/重排 | 待复核 | 先确认Inkling2目标NPU执行路径，再核对三源投影、canonical权重导入导出与热更新映射。 | **中收益（SM120投影阶段）**：RTX 5090/PRO 6000上三段投影较四段快4.4%–20.7%；GB10结果混合，尚无完整服务A/B。 [性能依据](<https://github.com/sgl-project/sglang/pull/53372>) |
| [sgl-project/sglang#53022](https://github.com/sgl-project/sglang/pull/53022) | CPU Gemma4 融合现有 attention、FFN 和 MoE 路由计算。 | 算子侧：激活与归一化 / RMSNorm/LayerNorm（C++（CPU） · Intel CPU） [C++（CPU）实现](<https://github.com/sgl-project/sglang/blob/f2c9e772c888eaa5dcebd54949c6209076c006d9/python/sglang/kernels/aot/csrc/cpu/model/gemma4.cpp>)；模型侧：MoE/FFN / 模型专用融合路径 | 高难度 | 需把CPU QKV norm、FFN合并与MoE routing融合重新实现为NPU算子，并验证Gemma4残差/路由语义。 | **高收益（CPU算子级）**：Intel CPU微基准中融合算子快1.6–6.9倍；不是端到端服务收益，官方checkpoint精度尚未测量。 [性能依据](<https://github.com/sgl-project/sglang/pull/53022>) |
| [sgl-project/sglang#45237](https://github.com/sgl-project/sglang/pull/45237) | Cosmos3 音频 tokenizer 在装载时折叠 weight norm。 | 模型侧：多模态组件 / VAE；框架侧：权重与适配器 / 权重加载 | 高难度 | 需先确认Cosmos3音频管线，再在NPU加载阶段折叠weight norm并处理共享存储生命周期。 | **低收益（运行期内存）**：H200运行期驻留内存约少1.2–1.6 GiB（约3%–5%）；整轮峰值仅少16 MiB，速度无显著变化。 [性能依据](<https://github.com/sgl-project/sglang/pull/45237>) |
| [sgl-project/sglang#53117](https://github.com/sgl-project/sglang/pull/53117) | ROCm diffusion Ulysses 将 all-to-all 与 attention head 分组重叠。 | 框架侧：并行与通信 / 通信重叠；框架侧：长序列 / Ulysses/SP | 高难度 | 需映射扩散USP执行与HCCL分组all-to-all重叠，重做流同步、head划分和图捕获限制。 | **中收益（扩散多卡）**：MI355X的Wan 4-GPU配置每视频降时16.5%；需显式开启head-group流水，默认路径不变。 [性能依据](<https://github.com/sgl-project/sglang/pull/53117>) |
| [sgl-project/sglang#51526](https://github.com/sgl-project/sglang/pull/51526) | Humming MXFP4 对现有专家分块预处理，降低装载峰值显存。 | 框架侧：权重与适配器 / 权重加载；框架侧：缓存与内存 / 内存分配 | 中难度 | 分专家处理和及时释放源权重的思路可复用，需按NPU量化预处理及FC1/FC2生命周期重写接入。 | **高收益（加载内存）**：H20、TP4加载峰值降31.4%；单层预处理慢38.4%，未观察到稳定推理吞吐提升。 [性能依据](<https://github.com/sgl-project/sglang/pull/51526>) |
| [sgl-project/sglang#50024](https://github.com/sgl-project/sglang/pull/50024) | 将 Qwen3.8-Flash-Next 的 ROCm FP8 GDN input projection 打包。 | 模型侧：Attention / GDN；框架侧：权重与适配器 / 分片/重排 | 中难度 | 需对接Qwen变体的NPU GDN投影打包、scale就绪时序和图捕获前hook，不能直接沿用ROCm门控。 | **中收益（部分并发）**：MI355X上AgentX P50交互速率增3.1%–5.2%；总吞吐基本不变，收益依赖并发与monokernel设置。 [性能依据](<https://github.com/sgl-project/sglang/pull/50024>) |
| [sgl-project/sglang#51746](https://github.com/sgl-project/sglang/pull/51746) | gfx942 dense block-FP8 使用预重排的 CK GEMM。 | 模型侧：模型量化 / FP8；框架侧：权重与适配器 / 分片/重排 | 无法适配（原实现） | 原快路径依赖AMD AITER CK bpreshuffle GEMM；NPU需独立布局及kernel，presharded加载另受限制。 | **中收益（指定FP8路径）**：8×MI300X、C16–32吞吐增7%–11%、TTFT降16%–19%；预分片权重加载不走此加速路径。 [性能依据](<https://github.com/sgl-project/sglang/pull/51746>) |
| [sgl-project/sglang#52703](https://github.com/sgl-project/sglang/pull/52703) | 多模态已有缓存允许符合条件的不同媒体请求复用媒体之前的文本前缀。 | 框架侧：缓存与内存 / Prefix Cache；框架侧：多模态与池化 / 图像/视频/音频处理 | 中难度 | 需在vLLM缓存键中接入媒体位置/摘要证明和命名空间隔离，先限定Qwen2.5-VL本地缓存路径。 | **待验证**：不同图片可复用媒体前文本前缀；现有证据验证缓存匹配，未测修订实现的生成吞吐收益。 [性能依据](<https://github.com/sgl-project/sglang/pull/52703>) |
| [sgl-project/sglang#54285](https://github.com/sgl-project/sglang/pull/54285) | gfx1250 SPX 用快速 carv2 collectives 替换已有 all-reduce/all-gather 路径。 | 算子侧：通信 / AllReduce、AllGather（HIP C++ · AMD ROCm gfx1250 SPX） [HIP C++实现](<https://github.com/sgl-project/sglang/blob/9457a7f0f6d5feafd72880fc32f60bda71fd194a/python/sglang/kernels/jit/csrc/distributed/push_inbox.cuh>)；框架侧：并行与通信 / 通信重叠 | 无法适配（原实现） | 原inbox算法绑定AMD全局载入、HIP系统域原子和GPU对称缓冲；NPU应采用HCCL或专用通信设计。 | **待验证（端到端）**：MI455X SPX下整体验证仅与AITER持平，重复运行波动可达1.8%；不能按collective局部优化推定服务加速。 [性能依据](<https://github.com/sgl-project/sglang/pull/54285>) |
| [sgl-project/sglang#54463](https://github.com/sgl-project/sglang/pull/54463) | causal_conv1d 预取 upcoming 输入行，降低 prefill 等待。 | 算子侧：卷积 / causal Conv1d（Triton · CUDA SM107实测；ROCm未测） [Triton实现](<https://github.com/sgl-project/sglang/blob/ddc097ae7517d800169a6c8bef78d413720ae80a/python/sglang/kernels/ops/mamba/causal_conv1d_triton.py>) | 高难度 | 需重评NPU预取/寄存器压力和block-table策略，迁移Triton实现并覆盖KDA/GDN状态与dtype组合。 | **高收益（卷积算子级）**：SM107长序列卷积降时27%–62%；1–4 token短序列可慢9%–20%，旧版E2E TTFT仅降0.6%–1%。 [性能依据](<https://github.com/sgl-project/sglang/pull/54463>) |
| [sgl-project/sglang#54555](https://github.com/sgl-project/sglang/pull/54555) | rank 广播前省略 tokenized 纯文本请求中已无需要的文本。 | 框架侧：CPU优化 / 序列化 | 低难度 | 设备无关的请求裁剪可回移；需保留多模态、Encoder分离和PP转发依赖的原始文本。 | **高收益（请求接收阶段）**：PP2×CP8、约150K输入时接收69.9→42.1 ms；GPU受限负载的E2E吞吐未提升。 [性能依据](<https://github.com/sgl-project/sglang/pull/54555>) |
| [sgl-project/sglang#50338](https://github.com/sgl-project/sglang/pull/50338) | MiniMax-M3 非 decode 服务改用预编译的 MXFP8 CUTLASS dense GEMM。 | 框架侧：权重与适配器 / 量化执行路径；框架侧：图执行与编译 / 编译优化 | 无法适配（原实现） | 原默认选择发生在Blackwell FlashInfer CUTLASS/CuTe DSL之间，NPU不能执行两者；只能参考预编译与动态调度权衡。 | **中收益（非decode服务）**：B300上预填充速率增7.1%–8.0%，HiCache host-hit约增7.6%；decode服务保留原CuTe DSL路径。 [性能依据](<https://github.com/sgl-project/sglang/pull/50338>) |
| [sgl-project/sglang#52465](https://github.com/sgl-project/sglang/pull/52465) | HiCache staged write-back 合并连续页。 | 框架侧：缓存与内存 / 分层缓存；算子侧：数据搬运与缓存 / Copy（CUDA C++ · NVIDIA CUDA） [CUDA C++实现](<https://github.com/sgl-project/sglang/blob/ab8a0456293370df15f28b1c916d36c84e315117/python/sglang/kernels/jit/csrc/kvcacheio/staged_write_back.cuh>) | 中难度 | 需将连续页识别、staging预算和D2H流同步映射至NPU缓存I/O，不能仅替换CUDA拷贝API。 | **中收益（HiCache命中）**：H200、page=1多轮请求TTFT约降10%、吞吐增8%；非连续host页无合并收益。 [性能依据](<https://github.com/sgl-project/sglang/pull/52465>) |
| [sgl-project/sglang#51001](https://github.com/sgl-project/sglang/pull/51001) | gfx942 DeepSeek-V4.1 将 group32 FP8 线性权重提前展成 BF16，减少已有路径的计算开销。 | 模型侧：模型量化 / FP8；框架侧：权重与适配器 / 权重缓存 | 中难度 | 可借鉴加载期BF16展开，但须核对NPU FP8 scale范围、BF16 GEMM、权重热更新及新增常驻内存。 | **高收益（交互速率）**：8×MI300X、C32交互速率增41%、输出吞吐增18.8%；每卡权重多3.7 GB，KV容量降9%。 [性能依据](<https://github.com/sgl-project/sglang/pull/51001>) |
| [sgl-project/sglang#52713](https://github.com/sgl-project/sglang/pull/52713) | Hy-Nomas 在大 GPU 上保持组件驻留，减少 DiT 输入转换。 | 框架侧：缓存与内存 / CPU/存储卸载；模型侧：多模态组件 / DiT | 高难度 | 需先承载Hy-Nomas扩散管线，再按NPU可用内存决定组件驻留并对齐DiT输入布局。 | **中收益（大显存驻留）**：H200上Hy-Nomas E2E降11.4%–13.4%；仅空闲内存至少100 GB时启用驻留策略。 [性能依据](<https://github.com/sgl-project/sglang/pull/52713>) |
| [sgl-project/sglang#52404](https://github.com/sgl-project/sglang/pull/52404) | 对已有 multimodal Gemma4 breakable graph 实现打开默认 allowlist。 | 框架侧：图执行与编译 / CUDA Graph | 中难度 | allowlist本身简单，但需确认NPU Gemma4多模态图路径、bucket和AclGraph捕获约束后再启用。 | **收益混合**：H100/H200上E4B/26B多项TTFT降13%–41%；12B/31B部分输入反增8.7%–12.2%，图占1.5–2.4 GB。 [性能依据](<https://github.com/sgl-project/sglang/pull/52404>) |
| [sgl-project/sglang#54776](https://github.com/sgl-project/sglang/pull/54776) | 在 SM103 融合 FLUX.2 decoder convolution bias 和 residual。 | 模型侧：多模态组件 / VAE | 高难度 | 需先承载FLUX.2 VAE并提供NPU卷积epilogue，保留BF16舍入、residual及hooks/gradient回退。 | **低收益（SM103图像生成）**：B300上FLUX.2保存PNG的P50约降2%；融合bias/residual复用现有卷积epilogue。 [性能依据](<https://github.com/sgl-project/sglang/pull/54776>) |
| [sgl-project/sglang#54924](https://github.com/sgl-project/sglang/pull/54924) | Wan TI2V 复用跨帧不变的 modulation 切片。 | 模型侧：多模态组件 / DiT | 高难度 | 需对接Wan NPU管线及帧内一致性判断，保留非均匀调制、SP、offload和图执行回退。 | **低收益（视频E2E）**：B300上Wan视频E2E约降3.7%；复用帧内常量modulation，仅适用匹配的BF16 eager路径。 [性能依据](<https://github.com/sgl-project/sglang/pull/54924>) |
| [sgl-project/sglang#54895](https://github.com/sgl-project/sglang/pull/54895) | LongCat 单流块中保持文本和图像 token 合并以减少搬运。 | 模型侧：多模态组件 / DiT | 高难度 | 需先接通LongCat-Image管线，再迁移单流token布局与hooks，核对NPU attention输入契约。 | **低收益（图像E2E）**：B200上LongCat HTTP P50降0.484%，超过所测A/A噪声；收益较小且限驻留eager路径。 [性能依据](<https://github.com/sgl-project/sglang/pull/54895>) |
| [sgl-project/sglang#54919](https://github.com/sgl-project/sglang/pull/54919) | RMSNorm 直接读取 packed Q/K heads。 | 算子侧：激活与归一化 / RMSNorm/LayerNorm（Triton · NVIDIA CUDA BF16） [Triton实现](<https://github.com/sgl-project/sglang/blob/172a3ffb5f1085fc029c02b451fb78730f1a79c5/python/sglang/kernels/ops/diffusion/norm/rmsnorm_onepass_triton.py>) | 高难度 | 需迁移packed-head stride寻址和RMSNorm至NPU，验证连续输出、dtype与32位偏移边界。 | **低收益（图像E2E）**：B200、2048²的HTTP P50降1.191%；直接读取packed Q/K，减少额外连续化拷贝。 [性能依据](<https://github.com/sgl-project/sglang/pull/54919>) |
| [sgl-project/sglang#54945](https://github.com/sgl-project/sglang/pull/54945) | 跳过未标记 transformer 的重复 quality-fusion 扫描。 | 框架侧：CPU优化 / Host调度开销 | 高难度 | 需先有相应扩散quality-fusion管理层，映射动态模块挂载、cache失效及NPU图执行生命周期。 | **低收益（切换质量档）**：B300交替质量档负载中，较长样本合并降时约2.75%（PNG）/3.01%（HTTP）；非普遍模型算力收益。 [性能依据](<https://github.com/sgl-project/sglang/pull/54945>) |
| [sgl-project/sglang#54876](https://github.com/sgl-project/sglang/pull/54876) | 对齐 HiDream-O1 attention mask 行以使用更合适的 CUDA SDPA。 | 算子侧：索引与路由 / 掩码构造（PyTorch组合 · NVIDIA CUDA BF16） [PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/273c723be31433283383d631dd61b4fe7ce0c7bc/python/sglang/multimodal_gen/runtime/pipelines_core/stages/model_specific_stages/hidream_o1_image.py>)；模型侧：Attention / GQA | 高难度 | 需先承载HiDream管线，再核对NPU SDPA的mask stride/对齐要求；CUDA八元素对齐不直接照搬。 | **低收益（图像E2E）**：B200、2048²的HTTP P50降1.434%；收益来自减少SDPA对齐拷贝，非Attention算法加速率。 [性能依据](<https://github.com/sgl-project/sglang/pull/54876>) |
| [sgl-project/sglang#54947](https://github.com/sgl-project/sglang/pull/54947) | 通过原生 grouped SDPA 加速带 mask 的 HiDream attention。 | 模型侧：Attention / GQA | 高难度 | 需确认HiDream目标NPU SDPA支持原生GQA与显式mask，适配布局和首次bit-exact gate。 | **低收益（图像E2E）**：B200、2048²的HTTP P50降2.280%；使用原生GQA避免K/V扩头，限匹配的masked attention路径。 [性能依据](<https://github.com/sgl-project/sglang/pull/54947>) |
| [sgl-project/sglang#49827](https://github.com/sgl-project/sglang/pull/49827) | 为 MiniMax-H3 的 NVIDIA dense/SubBlock Sage 预备 QKV 交换。 | 模型侧：Attention / MHA、SubBlock Sparse；算子侧：数据搬运与缓存 / QKV打包（Triton · NVIDIA CUDA SM120） [Triton实现](<https://github.com/sgl-project/sglang/blob/354884d4d5a2164e9943c6b990b592538c5f4a0f/python/sglang/multimodal_gen/runtime/layers/attention/backends/subblock_sparse/cake_prepost_kernels.py>) | 无法适配（原实现） | 原prepared Sage/CAKE计算与量化格式绑定SM120、FlashInfer和NCCL；NPU需另设量化通信及attention方案。 | **低收益（Attention阶段）**：SM120的4/8 rank阶段耗时降4.7%/4.1%；完整H3请求尚无暖机后A/B速度对照。 [性能依据](<https://github.com/sgl-project/sglang/pull/49827>) |
| [sgl-project/sglang#54973](https://github.com/sgl-project/sglang/pull/54973) | 优化 SM103 Qwen 高质量 decoder upsample。 | 模型侧：多模态组件 / VAE | 高难度 | SM103 cuDNN通道padding策略不能直接用于NPU；需在NPU卷积后端重选布局与引擎并验证质量门控。 | **低收益（高质量VAE路径）**：B300上Qwen编辑E2E配对降时1.26%–2.57%；只适用指定高质量upsample形状。 [性能依据](<https://github.com/sgl-project/sglang/pull/54973>) |
| [sgl-project/sglang#54887](https://github.com/sgl-project/sglang/pull/54887) | SM100 上 HiDream-O1 高质量阶段使用 grouped attention。 | 算子侧：Attention计算 / GQA（PyTorch组合 · NVIDIA CUDA SM100） [PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/5a354909e653b44b49f00a98bb4201cae5b994a2/python/sglang/multimodal_gen/runtime/models/dits/hidream_o1_image.py>)；模型侧：多模态组件 / DiT | 高难度 | 需实现NPU分段causal/GQA调度，保留高质量sigma阈值、CFG条件和文本/图像mask语义。 | **中收益（PR独立对照）**：B200高质量HiDream HTTP中位延迟较合入父提交降8.25%；不把此前mask/norm优化重复计入。 [性能依据](<https://github.com/sgl-project/sglang/pull/54887>) |
| [sgl-project/sglang#55076](https://github.com/sgl-project/sglang/pull/55076) | 融合 SANA-WM 双向时间 K filtering。 | 算子侧：卷积 / 双向Conv1d（Triton · NVIDIA CUDA SM10x） [Triton实现](<https://github.com/sgl-project/sglang/blob/05a02ef3703c7460afa681dc27940adbc757ab65/python/sglang/kernels/kda_kernels/sana_wm_temporal_k.py>)；模型侧：多模态组件 / DiT | 高难度 | 需把SANA-WM时间K滤波迁移至NPU，保留双向卷积BF16舍入、strided QKV及因果/流式回退。 | **中收益（视频E2E）**：B200上SANA-WM Stage 1视频P50降9.708%；不是此前图重放PR的重复收益。 [性能依据](<https://github.com/sgl-project/sglang/pull/55076>) |

共 **52 个性能增强 PR**。适配等级：无需适配 **0** 个、低难度 **4** 个、中难度 **17** 个、高难度 **18** 个、无法适配（原实现） **10** 个、待复核 **3** 个。

性能收益分级：高收益 **12** 个、中收益 **16** 个、低收益 **13** 个、收益混合 **1** 个、负收益 **1** 个、待验证 **9** 个、无直接收益 **0** 个。

## 排除与待复核

| PR | 分类 | 理由 |
| --- | --- | --- |
| [vllm-project/vllm#69436](https://github.com/vllm-project/vllm/pull/69436) | 修复 | 修复 MiMo-V2.6 ViT sink 的 softmax 权重语义。 |
| [vllm-project/vllm#71330](https://github.com/vllm-project/vllm/pull/71330) | 维护 | 修改 DP load 测试的请求发送方式。 |
| [vllm-project/vllm#71323](https://github.com/vllm-project/vllm/pull/71323) | 修复 | Transformers 后端为缺少 layer_idx 的已有 encoder 还原 attention layer 映射。 |
| [vllm-project/vllm#61152](https://github.com/vllm-project/vllm/pull/61152) | 修复 | 草稿词表较窄时保留 target-only token 的概率与正确采样行为。 |
| [vllm-project/vllm#71343](https://github.com/vllm-project/vllm/pull/71343) | 修复 | 修复 MTP 下 (B,1) seq_lens 的 top-k decode row 范围。 |
| [vllm-project/vllm#68818](https://github.com/vllm-project/vllm/pull/68818) | 修复 | 修复 SM120 FlashInfer sparse MLA 的通用 dense prefill 选择，对 compact NoPE 仍保留原路径。 |
| [vllm-project/vllm#69317](https://github.com/vllm-project/vllm/pull/69317) | 修复 | 补注册已有 KVCR unserved_blocks metric，避免 telemetry 触发异常。 |
| [vllm-project/vllm#71130](https://github.com/vllm-project/vllm/pull/71130) | 维护 | 调整 CI 从仓库根目录运行测试。 |
| [vllm-project/vllm#71368](https://github.com/vllm-project/vllm/pull/71368) | 修复 | NIXL 将 Mamba 检查点回退改为 opt-in，避免严格 P/D 徒增 D 侧预填充。 |
| [vllm-project/vllm#71358](https://github.com/vllm-project/vllm/pull/71358) | 修复 | Transformers tracing 能遍历本次 trace root 之外的模块。 |
| [vllm-project/vllm#70347](https://github.com/vllm-project/vllm/pull/70347) | 修复 | Elastic EP 扩容不会丢失既有 stat logger 设置。 |
| [vllm-project/vllm#70930](https://github.com/vllm-project/vllm/pull/70930) | 修复 | 统计遇到未注册的 Prometheus metric 时告警并跳过。 |
| [vllm-project/vllm#71285](https://github.com/vllm-project/vllm/pull/71285) | 修复 | 恢复 Nemotron Shortcut BF16 默认 MoE backend 选择。 |
| [vllm-project/vllm#67084](https://github.com/vllm-project/vllm/pull/67084) | 修复 | warmup block ID 保持在各自 KV block pool 的范围。 |
| [vllm-project/vllm#71227](https://github.com/vllm-project/vllm/pull/71227) | 维护 | 调整 Intel XPU watermarked tool calling 测试并发配置。 |
| [vllm-project/vllm#69978](https://github.com/vllm-project/vllm/pull/69978) | 修复 | 并行启动 worker 前确定 NUMA 绑定。 |
| [vllm-project/vllm#71384](https://github.com/vllm-project/vllm/pull/71384) | 重构 | NCCL M2N 使用共享 loader plans 与统一 reload，保留原拓扑契约。 |
| [vllm-project/vllm#64878](https://github.com/vllm-project/vllm/pull/64878) | 修复 | 修复 MRV2 空闲 DP batch 的 MTP query lengths。 |
| [vllm-project/vllm#65690](https://github.com/vllm-project/vllm/pull/65690) | 修复 | MoRIIO READ 握手失败只影响对应请求，不终止解码引擎。 |
| [vllm-project/vllm#71451](https://github.com/vllm-project/vllm/pull/71451) | 维护 | 调整 Intel BMG 的 Qwen3-30B KV connector 测试项。 |
| [vllm-project/vllm#70978](https://github.com/vllm-project/vllm/pull/70978) | 维护 | 在 XPU 跳过 CUDA 专用 cumem 测试。 |
| [vllm-project/vllm#63985](https://github.com/vllm-project/vllm/pull/63985) | 修复 | FlexAttention 编译后保留原有 block mask。 |
| [vllm-project/vllm#70192](https://github.com/vllm-project/vllm/pull/70192) | 重构 | 以统一 on_step_end 回调返回既有 pending、events 和 stats。 |
| [vllm-project/vllm#71473](https://github.com/vllm-project/vllm/pull/71473) | 维护 | 修复新版 dummy context 的单元测试调用。 |
| [vllm-project/vllm#68681](https://github.com/vllm-project/vllm/pull/68681) | 维护 | 新增 Qwen3-235B AMD MXFP4 部署 recipe。 |
| [vllm-project/vllm#68680](https://github.com/vllm-project/vllm/pull/68680) | 维护 | 新增 Llama-3.3-70B AMD FP8 部署 recipe。 |
| [vllm-project/vllm#70114](https://github.com/vllm-project/vllm/pull/70114) | 维护 | 验证现有 ROCm Flash-Next UMBP 路径，修正文档和支持声明，原 PR 确认运行行为不变。 |
| [vllm-project/vllm#71357](https://github.com/vllm-project/vllm/pull/71357) | 维护 | 修复 ROCm 10.3 构建里的 hipccl 头文件路径。 |
| [vllm-project/vllm#71005](https://github.com/vllm-project/vllm/pull/71005) | 修复 | 容量相关调用点使用修正后的 UMA 空闲内存。 |
| [vllm-project/vllm#71039](https://github.com/vllm-project/vllm/pull/71039) | 修复 | Rust 前端正确匹配渲染后 tokenized prompt 的视频 marker。 |
| [vllm-project/vllm#71513](https://github.com/vllm-project/vllm/pull/71513) | 修复 | Mooncake 将同一个 checkpoint backoff 改为 opt-in，与 NIXL 对齐。 |
| [vllm-project/vllm#70828](https://github.com/vllm-project/vllm/pull/70828) | 维护 | 打开 Intel XPU 的 ViT 图测试覆盖。 |
| [vllm-project/vllm#71266](https://github.com/vllm-project/vllm/pull/71266) | 维护 | 非 CUDA 平台跳过 Inkling2 MNNVL all-reduce 测试。 |
| [vllm-project/vllm#70637](https://github.com/vllm-project/vllm/pull/70637) | 修复 | 拒绝 connector 不支持的 KV canonical_layout。 |
| [vllm-project/vllm#68038](https://github.com/vllm-project/vllm/pull/68038) | 重构 | 将既有 sharded RDT 迁到通用 load plan 与 direct reload，替换原 layer-wise 实现。 |
| [vllm-project/vllm#68682](https://github.com/vllm-project/vllm/pull/68682) | 维护 | 新增 Qwen3-30B Thinking AMD PTPC FP8 部署 recipe。 |
| [vllm-project/vllm#70858](https://github.com/vllm-project/vllm/pull/70858) | 维护 | 增加 dead-code 静态检查 pre-commit hook。 |
| [vllm-project/vllm#63353](https://github.com/vllm-project/vllm/pull/63353) | 修复 | MultiConnector 保留每个 child 的正确 engine ID。 |
| [vllm-project/vllm#71337](https://github.com/vllm-project/vllm/pull/71337) | 修复 | Rust 媒体 URL 请求带正确 User-Agent。 |
| [vllm-project/vllm#71533](https://github.com/vllm-project/vllm/pull/71533) | 重构 | 将 Rust parser 的 SpecialToken 类型重命名为 MarkerToken。 |
| [vllm-project/vllm#71481](https://github.com/vllm-project/vllm/pull/71481) | 修复 | 修复 Rust runtime shutdown 分离线程可能引发的崩溃。 |
| [vllm-project/vllm#68396](https://github.com/vllm-project/vllm/pull/68396) | 维护 | 让 PP 等价性测试使用确定性的 Inductor 配置。 |
| [vllm-project/vllm#71579](https://github.com/vllm-project/vllm/pull/71579) | 维护 | 修正新增 dead-code 检查报错及 allowlist。 |
| [vllm-project/vllm#71190](https://github.com/vllm-project/vllm/pull/71190) | 维护 | 增加 Inkling2 共享 loop KV 的启动告警与测试，执行路径不变。 |
| [vllm-project/vllm#68978](https://github.com/vllm-project/vllm/pull/68978) | 修复 | LoRA 包装后的 MoE expert 能按原 checkpoint 名称匹配权重。 |
| [vllm-project/vllm#71595](https://github.com/vllm-project/vllm/pull/71595) | 修复 | Rust Messages 恢复与 Python 对 top_k=-1 的约定。 |
| [vllm-project/vllm#71578](https://github.com/vllm-project/vllm/pull/71578) | 修复 | Rust Qwen Coder 工具解析用 token 身份匹配，修复普通正文被误判。 |
| [vllm-project/vllm#71597](https://github.com/vllm-project/vllm/pull/71597) | 修复 | Rust DeepSeek V3.2 continuation 正确保留同一 assistant turn 的 reasoning。 |
| [vllm-project/vllm#70957](https://github.com/vllm-project/vllm/pull/70957) | 维护 | 为 Rust frontend Docker 镜像补齐 JPEG/WebP 编解码依赖。 |
| [vllm-project/vllm#71570](https://github.com/vllm-project/vllm/pull/71570) | 修复 | 权重-only MXFP4 W4A16 不再误走会量化激活的 W4A4 kernel。 |
| [vllm-project/vllm#71076](https://github.com/vllm-project/vllm/pull/71076) | 修复 | 避免 EPLB 重复分配 profile buffers 并修复 torch_gloo 选型。 |
| [vllm-project/vllm#71601](https://github.com/vllm-project/vllm/pull/71601) | 维护 | 预留 MoE kernel 冷编译的 CI 等待时间。 |
| [sgl-project/sglang#53496](https://github.com/sgl-project/sglang/pull/53496) | 修复 | 恢复 Transformers v5 重新构建时丢失的 tokenizer normalizer。 |
| [sgl-project/sglang#54461](https://github.com/sgl-project/sglang/pull/54461) | 修复 | 修复 MAGI 无 guidance pipeline 的请求处理。 |
| [sgl-project/sglang#52942](https://github.com/sgl-project/sglang/pull/52942) | 修复 | pi0.5 提前校验 dtype 并对齐 core precision。 |
| [sgl-project/sglang#51894](https://github.com/sgl-project/sglang/pull/51894) | 修复 | 修复 AMD 全宽 DCP 的 communicator 生命周期，复用 TP group。 |
| [sgl-project/sglang#54800](https://github.com/sgl-project/sglang/pull/54800) | 重构 | 将 sampling barrier 在目标 worker 上绑定一次。 |
| [sgl-project/sglang#45558](https://github.com/sgl-project/sglang/pull/45558) | 修复 | 修复本地多模态媒体读取权限边界，按部署方配置限制读取范围。 |
| [sgl-project/sglang#50381](https://github.com/sgl-project/sglang/pull/50381) | 维护 | 调整 DeepGEMM 发布 wheel 的 CUDA/PyTorch 构建配置。 |
| [sgl-project/sglang#53127](https://github.com/sgl-project/sglang/pull/53127) | 修复 | Pixtral vision batch 中不同图像不再互相可见。 |
| [sgl-project/sglang#51776](https://github.com/sgl-project/sglang/pull/51776) | 修复 | encoder event loop 退出时等待阻塞中的传输结束。 |
| [sgl-project/sglang#47243](https://github.com/sgl-project/sglang/pull/47243) | 修复 | encoder 失败时返回正常错误，避免 scheduler 崩溃。 |
| [sgl-project/sglang#51977](https://github.com/sgl-project/sglang/pull/51977) | 修复 | 恢复 Kimi K3 DSpark verify 时所需的 megakernel views。 |
| [sgl-project/sglang#53599](https://github.com/sgl-project/sglang/pull/53599) | 修复 | 修复 wheel-only 环境 JIT 找不到 pip 提供的 CUDA toolkit。 |
| [sgl-project/sglang#54286](https://github.com/sgl-project/sglang/pull/54286) | 修复 | 为已有 CPU torch.compile MoE 配置保留图可见事实，避免 graph break。 |
| [sgl-project/sglang#54667](https://github.com/sgl-project/sglang/pull/54667) | 维护 | 将 Ascend NPU PR CI 拆为关键路径和额外覆盖。 |
| [sgl-project/sglang#54804](https://github.com/sgl-project/sglang/pull/54804) | 修复 | P/D 校验 aux rows 的长度，保留 hidden-state 特例。 |
| [sgl-project/sglang#54241](https://github.com/sgl-project/sglang/pull/54241) | 修复 | Gemma3n 批处理前对齐音频 embedding 长度。 |
| [sgl-project/sglang#54242](https://github.com/sgl-project/sglang/pull/54242) | 修复 | CPU fused add-norm 使用正确的 residual strides。 |
| [sgl-project/sglang#54839](https://github.com/sgl-project/sglang/pull/54839) | 维护 | CI 将 sgl-fa3 release wheel 的 build jobs 设为 8。 |
| [sgl-project/sglang#54835](https://github.com/sgl-project/sglang/pull/54835) | 维护 | wheel 发布测试切换到 Python 3.12 venv。 |
| [sgl-project/sglang#52974](https://github.com/sgl-project/sglang/pull/52974) | 修复 | GDN/Mamba 激活追踪按 conv state dtype 转换。 |
| [sgl-project/sglang#54224](https://github.com/sgl-project/sglang/pull/54224) | 修复 | MiMo-ASR 音频 prompt 保留既有 token ID。 |
| [sgl-project/sglang#54530](https://github.com/sgl-project/sglang/pull/54530) | 重构 | 不同模型的 layer boundary 共用 DP 返回选择。 |
| [sgl-project/sglang#54531](https://github.com/sgl-project/sglang/pull/54531) | 重构 | DeepSeek-V4 重用通用 DP boundary transport 并整理 MoE 累加。 |
| [sgl-project/sglang#54532](https://github.com/sgl-project/sglang/pull/54532) | 重构 | 共用 TBO shard 布局与异步 gather helper。 |
| [sgl-project/sglang#54540](https://github.com/sgl-project/sglang/pull/54540) | 修复 | DeepSeek-V4 TBO 元数据保留仍在使用的 prefill 行。 |
| [sgl-project/sglang#54868](https://github.com/sgl-project/sglang/pull/54868) | 维护 | CI 将 sgl-kernel x86 release wheel 的 build jobs 设为 8。 |
| [sgl-project/sglang#54873](https://github.com/sgl-project/sglang/pull/54873) | 维护 | sgl-fa3 release wheel 构建升级至 CPython 3.12。 |
| [sgl-project/sglang#27693](https://github.com/sgl-project/sglang/pull/27693) | 修复 | benchmark 报告保留各数据集参数和真实取值。 |
| [sgl-project/sglang#54014](https://github.com/sgl-project/sglang/pull/54014) | 修复 | Qwen3 Reranker 以 checkpoint 模板声明的 role 构造 prompt。 |
| [sgl-project/sglang#49856](https://github.com/sgl-project/sglang/pull/49856) | 重构 | 删除未使用的 HTTP server 代码。 |
| [sgl-project/sglang#54554](https://github.com/sgl-project/sglang/pull/54554) | 修复 | P/D prefill abort 后正确通知 decode。 |
| [sgl-project/sglang#54892](https://github.com/sgl-project/sglang/pull/54892) | 维护 | 为 Ascend 夜间 CI 增加快速通道。 |
| [sgl-project/sglang#54828](https://github.com/sgl-project/sglang/pull/54828) | 维护 | 更新多模态代码所有者及 CI 权限。 |
| [sgl-project/sglang#54893](https://github.com/sgl-project/sglang/pull/54893) | 维护 | 隔离 Mooncake HiCache 单测服务端口。 |
| [sgl-project/sglang#54822](https://github.com/sgl-project/sglang/pull/54822) | 修复 | 混合推测步骤在 grammar rows 采样前执行 barrier。 |
| [sgl-project/sglang#54508](https://github.com/sgl-project/sglang/pull/54508) | 重构 | 将 scheduler overlap 标识替换为调用处需要的具体现有状态。 |
| [sgl-project/sglang#54903](https://github.com/sgl-project/sglang/pull/54903) | 维护 | 为 Ascend CI jobs 显示 suite 名称。 |
| [sgl-project/sglang#37952](https://github.com/sgl-project/sglang/pull/37952) | 修复 | 修复 SM120 FA4 target verify 未按需要自动 split。 |
| [sgl-project/sglang#52072](https://github.com/sgl-project/sglang/pull/52072) | 修复 | 修复 MiniCPM5 XML tool call 和 Responses 工具保留。 |
| [sgl-project/sglang#54914](https://github.com/sgl-project/sglang/pull/54914) | 维护 | 修复测试对版本化 CUDA runtime 链接 flags 的判断。 |
| [sgl-project/sglang#54518](https://github.com/sgl-project/sglang/pull/54518) | 修复 | DeepSeek MXFP4 draft experts 在 SM90/SM120 选择合适的 Marlin backend。 |
| [sgl-project/sglang#54521](https://github.com/sgl-project/sglang/pull/54521) | 修复 | 修复 Kimi K3 AttnRes 分块间的 score partial 读写次序。 |
| [sgl-project/sglang#47414](https://github.com/sgl-project/sglang/pull/47414) | 修复 | ROCm gfx950 的 deterministic block-FP8 MoE 使用确定性的 Triton runner。 |
| [sgl-project/sglang#54650](https://github.com/sgl-project/sglang/pull/54650) | 修复 | Ascend MoE prefill CP AllGather 使用正确的已加载 batch。 |
| [sgl-project/sglang#50319](https://github.com/sgl-project/sglang/pull/50319) | 修复 | 拒绝不能混合使用的 ModelOpt shared expert precision。 |
| [sgl-project/sglang#53671](https://github.com/sgl-project/sglang/pull/53671) | 修复 | 修复 router 选 worker 期间负载变化引发的 Argmax panic。 |
| [sgl-project/sglang#54908](https://github.com/sgl-project/sglang/pull/54908) | 维护 | 调整 Docker 中 cryptography 版本约束以恢复依赖解析。 |
| [sgl-project/sglang#50987](https://github.com/sgl-project/sglang/pull/50987) | 修复 | 修复 MoE biased top-k 的 symbolic shape 兼容。 |
| [sgl-project/sglang#52116](https://github.com/sgl-project/sglang/pull/52116) | 修复 | 限制 Kimi K3 CuTe DSL TGV tactics 只在 CUDA 注册。 |
| [sgl-project/sglang#54940](https://github.com/sgl-project/sglang/pull/54940) | 修复 | 修复 Hopper FA3 extend 传入不兼容 max_seqlen_k 的运行错误。 |
| [sgl-project/sglang#53437](https://github.com/sgl-project/sglang/pull/53437) | 修复 | 拒绝 P/D 上的已知不支持 n>1，并正常处理 bootstrap 状态异常。 |
| [sgl-project/sglang#54967](https://github.com/sgl-project/sglang/pull/54967) | 维护 | 调整 Ascend Moonlight GSM8K 的测试准确率门限。 |
| [sgl-project/sglang#54732](https://github.com/sgl-project/sglang/pull/54732) | 修复 | AMD gfx1250 Diffusion TP reduction 修复旧 custom all-reduce 的错误结果。 |
| [sgl-project/sglang#54615](https://github.com/sgl-project/sglang/pull/54615) | 维护 | 刷新 Ascend 模型部署最佳实践文档。 |
| [sgl-project/sglang#52756](https://github.com/sgl-project/sglang/pull/52756) | 修复 | GGUF MoE 下投影按正确的 input axis 分片。 |
| [sgl-project/sglang#54987](https://github.com/sgl-project/sglang/pull/54987) | 维护 | 修复 Ascend extra-a CI 的推荐用例显示。 |
| [sgl-project/sglang#52839](https://github.com/sgl-project/sglang/pull/52839) | 修复 | Hy4-Flash 在 enable_thinking=false 时正确关闭默认 reasoning。 |
| [sgl-project/sglang#52081](https://github.com/sgl-project/sglang/pull/52081) | 修复 | 修复 Gemma4 tied lm_head 与 DFlash draft 的 selector 和输入缩放。 |
| [sgl-project/sglang#53598](https://github.com/sgl-project/sglang/pull/53598) | 修复 | 拒绝 custom_params 非标量对象等错误输入。 |
| [sgl-project/sglang#54942](https://github.com/sgl-project/sglang/pull/54942) | 修复 | 恢复适用 Ascend 模型的 fused clipped SwiGLU，保留 DeepSeek-V4.1 的不同计算约定。 |
| [sgl-project/sglang#55040](https://github.com/sgl-project/sglang/pull/55040) | 修复 | 跳过不兼容静态 2-CTA GEMM1 的 CuTeDSL swap-AB tactics。 |
| [sgl-project/sglang#53181](https://github.com/sgl-project/sglang/pull/53181) | 修复 | Nano Nemotron VL 视频帧经 CPU 解码后可正常交给 PIL。 |
| [sgl-project/sglang#53182](https://github.com/sgl-project/sglang/pull/53182) | 修复 | Nano Nemotron VL 视频尺寸与 checkpoint processor 对齐。 |
| [sgl-project/sglang#53183](https://github.com/sgl-project/sglang/pull/53183) | 修复 | Nano Nemotron VL 在对应文本占位符展开各自图像。 |
| [sgl-project/sglang#52799](https://github.com/sgl-project/sglang/pull/52799) | 修复 | 修复 Marlin router weight 应用位置及 top-k weight dtype。 |
| [sgl-project/sglang#52105](https://github.com/sgl-project/sglang/pull/52105) | 修复 | bundled draft 不覆盖用户已指定的 revision。 |
| [sgl-project/sglang#55048](https://github.com/sgl-project/sglang/pull/55048) | 维护 | 调高 Ascend Kimi-K3 GPQA 的测试 warmup timeout。 |
| [sgl-project/sglang#55059](https://github.com/sgl-project/sglang/pull/55059) | 维护 | 在 FA4 tree attention 测试 fixture 初始化 device capability。 |
| [sgl-project/sglang#48400](https://github.com/sgl-project/sglang/pull/48400) | 维护 | 更新 ROCm gfx950 Dockerfile 的 Triton 3.9 构建配置。 |
| [sgl-project/sglang#55065](https://github.com/sgl-project/sglang/pull/55065) | 维护 | 更新 GLM-5.3-Flash AgentX 和 InferenceX 部署说明。 |
| [sgl-project/sglang#51821](https://github.com/sgl-project/sglang/pull/51821) | 修复 | artifact cache miss 的 RGB 转换与原先无缓存路径对齐。 |
| [sgl-project/sglang#52125](https://github.com/sgl-project/sglang/pull/52125) | 修复 | Gemma 4 Rust streaming 在工具回复后正确恢复 reasoning。 |
| [sgl-project/sglang#54392](https://github.com/sgl-project/sglang/pull/54392) | 修复 | 修复 gfx1151 diffusion 默认选择不兼容的 AITER attention。 |
| [sgl-project/sglang#55075](https://github.com/sgl-project/sglang/pull/55075) | 维护 | 在 speculative HiCache storage 单测指定 Mooncake metrics 端口。 |
| [sgl-project/sglang#54331](https://github.com/sgl-project/sglang/pull/54331) | 重构 | 清理既有重构后留下的死代码。 |
| [sgl-project/sglang#54961](https://github.com/sgl-project/sglang/pull/54961) | 维护 | 将既有 AMD 分支改动重新应用到 upstream v1.0.0 基线。 |
| [sgl-project/sglang#53509](https://github.com/sgl-project/sglang/pull/53509) | 重构 | 统一 cache 树节点拆分策略和通用组件。 |
