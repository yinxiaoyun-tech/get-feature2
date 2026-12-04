# 上游推理特性日报 · 2026-11-30

统计时区为 `Asia/Shanghai`。GitHub 合入时间窗口为 `[2026-11-29T16:00:00Z, 2026-11-30T16:00:00Z)`（UTC）。

以北京时间 2026-11-30 结束前 vLLM-Ascend 官方 `main` 第一父链的最后一个提交为基线。Ascend SHA 为 `78eb4cfc181842da7ffcfee9d6613712366c63bf`（北京时间 23:31:38），按该快照的 `.github/vllm-main-verified.commit` 固定 vLLM `c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15`。快照依赖 PyTorch 2.10.0、torch_npu 2.10.0.post7、Transformers 5.19.0，910B 默认 Dockerfile 的 CANN 镜像为 `9.3.0_20261128161700-910b-ubuntu22.04-py3.12`。模型指南的专用镜像在相关条目单独标明。用户硬件未知，结论来自固定源码、文档和现有测试代码的静态复核。

[当日 vLLM-Ascend main 提交](<https://github.com/vllm-project/vllm-ascend/commit/78eb4cfc181842da7ffcfee9d6613712366c63bf>)、[当日 CI 固定的配套 vLLM](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/.github/vllm-main-verified.commit>)、[配套 vLLM 提交](<https://github.com/vllm-project/vllm/commit/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15>)、[当日 Ascend 运行依赖](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/requirements.txt>)、[当日 910B 默认 Dockerfile](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/Dockerfile>)、[vLLM-Ascend 官方版本策略](<https://docs.vllm.ai/projects/ascend/en/latest/community/versioning_policy.html>)

- vLLM 的 48 个 PR 均合入 main。SGLang 的 100 个 PR 中，98 个合入 main，2 个合入 sglang-miles。
- 两库合入数量均与 GitHub 搜索返回值一致，并按北京时间上下半天核对；148 个 PR 均取得可读 diff。图执行基准、GPU 或 SGLang NPU 测试不能作为当日目标快照的实测。
- 统计口径包含可用的工程能力与设备扩面，纯性能改进单列。配置若实际打通新的运行、控制或观测能力，则按相应能力纳入。
- 配套提交祖先核对覆盖 14 个 vLLM 特性 PR，原合入提交均未进入当日 CI 配套 vLLM。每项仍按当日 Ascend 或配套 vLLM 中可核实的等价能力判定。

| 仓库 | 查询状态 | 合入 | 差异可读 | 元数据缺失 | 特性 | 性能增强 | 修复 | 维护 | 重构 | 移除 | 待复核 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `vllm-project/vllm` | 完成 | 48 | 48 | 0 | 14 | 6 | 12 | 11 | 4 | 1 | 0 |
| `sgl-project/sglang` | 完成 | 100 | 100 | 0 | 16 | 22 | 28 | 24 | 10 | 0 | 0 |

## 适配优先项

- 当日 Ascend 的 GLM-5.3-Flash 已有 RoPE0 C8 主 KV。需要按目标芯片与 checkpoint 选择量化配置。 [SGLang #52774](https://github.com/sgl-project/sglang/pull/52774)
- 当日 Ascend Qwen4Exp PLE 已有 NPU 主存 UVA 和 DP 共享表。SGLang 验证的是 Qwen3.8-Flash-Next，文件后端与模型组合需要单独核对。 [SGLang #41530](https://github.com/sgl-project/sglang/pull/41530)
- vLLM 客户端工具搜索和 DP 协调器超时适合随上游版本接入。多模态纯 KV 解码还需验证 Mooncake 命中、缺块和回退。 [vLLM #69211](https://github.com/vllm-project/vllm/pull/69211) · [vLLM #68635](https://github.com/vllm-project/vllm/pull/68635) · [vLLM #70011](https://github.com/vllm-project/vllm/pull/70011)
- NPU 性能项单列。DeepSeek-V4.1 mHC pre-mix 和 A3 MLA scatter 可按当日 Ascend 算子对照。 [SGLang #53057](https://github.com/sgl-project/sglang/pull/53057) · [SGLang #53530](https://github.com/sgl-project/sglang/pull/53530)

## 特性与 Ascend 评估

### Responses 客户端工具搜索 · [vllm-project/vllm#69211](https://github.com/vllm-project/vllm/pull/69211)

Python `/v1/responses` 支持由客户端执行 `tool_search`，渲染延迟加载工具并接收搜索调用及结果。

**未发现支持 · 随上游版本接入 · 静态分析**。实现集中在协议、渲染器和流式事件处理。配套 vLLM 固定提交的协议中没有 `tool_search`，从调用路径看没有新增 NPU 算子。

- 依赖或阻塞。上游前置协议和模型工具模板须对齐，Rust 前端不在该 PR 范围内。
- 下一步。使用目标模型执行一次含 `tool_search_call` 和 `tool_search_output` 的流式多轮请求。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/69211/files>)、[目标协议](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/entrypoints/openai/responses/protocol.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### CPU KV 驱逐指标 · [vllm-project/vllm#68178](https://github.com/vllm-project/vllm/pull/68178)

按缓存是否被使用报告 CPU chunk 的驻留时间、闲置时间与首次使用延迟。

**未发现支持 · 小范围适配 · 静态分析**。配套 CPU offload manager 未见 ever_used 驱逐分组指标。Ascend 当日的原生 CPU/NPU 路径接入上游 OffloadingConnector，实际指标要按部署使用的管理器核对。

- 依赖或阻塞。明确实际使用原生 OffloadingConnector、Mooncake 还是 AscendStore，再确定批量驱逐的度量范围。
- 下一步。对选定的 Ascend CPU offload connector 触发已用与未用块驱逐，并核对指标标签和数值。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/68178/files>)、[原生 OffloadingConnector](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/native/offloading_connector.py>)、[上游 CPU KV 管理器](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/v1/kv_offload/cpu/manager.py>)、[Ascend 原生 CPU/NPU KV 卸载](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/native>)

### DP 协调器启动超时控制 · [vllm-project/vllm#68635](https://github.com/vllm-project/vllm/pull/68635)

新增 `--data-parallel-coordinator-timeout`，可为启动较慢的 DP 部署设置协调器 socket 等待时间。

**未发现支持 · 随上游版本接入 · 静态分析**。CLI/配置最终传入协调器的 `poll()`，主要为控制面变更。当日目标快照的协调器缺少该字段。

- 依赖或阻塞。需要同步 arg parser、ParallelConfig 和协调器变更，在目标 NPU DP 部署中验证启动及超时。
- 下一步。设置短、长两个超时，模拟 rank 0 延迟就绪并验证预期行为。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/68635/files>)、[目标协调器](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/v1/engine/coordinator.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### 多模态 Python Generate 的纯 KV 解码 · [vllm-project/vllm#70011](https://github.com/vllm-project/vllm/pull/70011)

P 节点已生成远端 KV 时，D 节点可用仅含多模态元数据的请求启动解码，省去该请求的 EC 输入。

**未发现支持 · 小范围适配 · 静态分析**。Ascend 已有 EC connector 和 P/D 基础，目标上游 Generate 服务中未见该 metadata-only 路径。需同步协议、scheduler 保护和 connector 语义。

- 依赖或阻塞。上游覆盖 NIXL consumer，实际部署若使用 Mooncake，需验证远端 KV 命中、缺块和拒绝回退。
- 下一步。在 Ascend P/D 环境跑 metadata-only 生成，再做部分 KV 命中与缺块测试。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/70011/files>)、[目标 Python Generate](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/entrypoints/scale_out/token_in_token_out/serving.py>)、[目标 Ascend EC connector](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/distributed/ec_transfer/ec_memcache_connector.py>)

### W8A8 INT8 预处理权重缓存 · [vllm-project/vllm#70161](https://github.com/vllm-project/vllm/pull/70161)

特定 compressed-tensors W8A8 INT8 dense linear 可直接挂载已预处理的 IPC 权重，跳过重复转置和 scale 准备。

**未发现支持 · 较大改造 · 静态分析**。该 PR 对 CUTLASS/Triton 的通道对称动态 token 布局放开能力检查。Ascend W8A8 能力不自动提供同一权重缓存协议。

- 依赖或阻塞。需定义 NPU 预处理权重布局、scale 和跨进程共享/生命周期，并验证模型热启精度。
- 下一步。对一个 Ascend W8A8 dense 模型对比冷启动和 IPC 重载的权重及 logits。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/70161/files>)、[Ascend 量化实现](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/quantization>)

### Intel XPU 上 DSpark 分片采样 · [vllm-project/vllm#68598](https://github.com/vllm-project/vllm/pull/68598)

让 Intel XPU/XCCL 执行 DSpark 的 batch-sharded sequential sampling 和 token all-gather。

**无法确认 · 小范围适配 · 静态分析**。当日目标快照已有 DSpark，尚未确认其中有等价分片采样。上游 communicator 抽象可供 Ascend HCCL 路径复用。

- 依赖或阻塞。上游实现针对 XCCL；需要核对 Ascend worker 的 DSpark 采样、all-gather 和接受序列顺序。
- 下一步。用两张 NPU 比较分片与复制采样的 tokens 和接受率。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/68598/files>)、[Ascend 当日源码树](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)、[Ascend Model Runner V2 推测解码](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/worker/v2/spec_decode>)

### Intel XPU CPU KV 异步初始化 · [vllm-project/vllm#70522](https://github.com/vllm-project/vllm/pull/70522)

让 XPU 的 CPU KV offload tier 接受 `async_init`，在该路径跳过 CUDA 特有的 graph capture guard。

**无法确认 · 小范围适配 · 静态分析**。Ascend 当日原生 CPU/NPU offload 有自己的设备 copy 后端。XPU worker 异步初始化的思路可参考，NPU 流、事件和内存注册需要单独核对。

- 依赖或阻塞。XPU 验证无法证明 NPU 流、事件、内存注册及 ACL Graph 生命周期。
- 下一步。在现有 Ascend CPU tier 上验证 ring buffer 并发初始化、首次读写和图捕获顺序。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/70522/files>)、[Ascend CPU/NPU 复制后端](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/native/cpu_npu.py>)、[Ascend 原生 CPU/NPU KV 卸载](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/native>)

### 多视频 EPD 的逐视频参数 · [vllm-project/vllm#70365](https://github.com/vllm-project/vllm/pull/70365)

EPD 分片传递原视频索引，模型处理器可在共享预处理层解析逐视频参数，覆盖 Qwen3-VL 与 HYV4 的参数语义。

**未发现支持 · 小范围适配 · 静态分析**。已有 proxy 切片被迁入处理层，并增加显式模型作用域、HYV4 timing 和一致的缓存键语义。目标 Ascend EC connector 仍需和新版处理器联调。

- 依赖或阻塞。需同步 EPD 前置拆分能力、受支持模型及位置元数据。
- 下一步。用两个视频设置不同 fps 或时间间隔，对比未切分与 EPD 切分的 hashes、张量和输出。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/70365/files>)、[Ascend EC connector](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/distributed/ec_transfer/ec_memcache_connector.py>)

### Ampere/Ada 上 Inkling 2 的 E4M3 KV · [vllm-project/vllm#70581](https://github.com/vllm-project/vllm/pull/70581)

扩展 Inkling 2 的 FP8 KV cache，覆盖 NVIDIA SM80、SM86、SM89。

**未发现支持 · 较大改造 · 静态分析**。新增编码、解码和 attention 读写位于 Inkling NVIDIA backend。目标配套 vLLM 中有 Inkling 条目，但没有发现同样的 Ascend Inkling 2 FP8 路径。

- 依赖或阻塞。需要模型在目标 NPU 的可用后端、适配缓存布局及 FP8 算子，且不同 SoC 的低精度支持有差异。
- 下一步。先验证目标芯片的 BF16 路径，再做 FP8 KV 写读和多轮解码对比。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/70581/files>)、[目标模型注册表](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/model_executor/models/registry.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### EC CPU connector 可选 MoRI-IO · [vllm-project/vllm#63674](https://github.com/vllm-project/vllm/pull/63674)

在 encoder-disaggregated Serving 中让 EC CPU connector 额外支持 AMD MoRI-IO 传输。

**未发现支持 · 目标基线不可用 · 静态分析**。传输抽象可作为接入参考，PR 的实际 transport 依赖 AMD MoRI-IO。现有 Ascend ECMemcacheConnector 提供独立的 EC 实现。

- 依赖或阻塞。目标基线缺少可用的 MoRI-IO 数据面；要实现同类能力需选择已有 Ascend 传输实现。
- 下一步。若有 encoder 缓存跨节点需求，先对 ECMemcacheConnector 做命中和失败回退验证。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/63674/files>)、[Ascend ECMemcacheConnector](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/distributed/ec_transfer/ec_memcache_connector.py>)

### dots.ocr 视觉编码器图执行 · [vllm-project/vllm#63074](https://github.com/vllm-project/vllm/pull/63074)

为 dots.ocr 视觉塔加入独立元数据准备及 encoder graph 接口。

**部分支持 · 小范围适配 · 静态分析**。当日快照 配套 vLLM 注册了 dots.ocr；Ascend 已实现 Encoder ACL Graph manager，目标 dots.ocr 模型未接入该接口。上游分离输入准备与 forward 的方式可复用。

- 依赖或阻塞。需要核对图捕获内的算子、budget、RoPE 和不同图片尺寸下的回退。
- 下一步。选择两种图像尺寸比较 eager 和 ACL Graph 的输出及重放稳定性。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/63074/files>)、[Ascend Encoder ACL Graph](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/worker/encoder_acl_graph.py>)、[目标 dots.ocr 源码](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/model_executor/models/dots_ocr.py>)

### INC FP8 预处理权重缓存 · [vllm-project/vllm#70179](https://github.com/vllm-project/vllm/pull/70179)

AutoRound INC block-FP8 linear 通过 scheme 将已预处理 IPC 权重的支持声明传递到外层。

**未发现支持 · 较大改造 · 静态分析**。这是 INC wrapper 能力扩展。上游依赖 `Fp8LinearMethod` 及其预处理布局，目标 NPU 上需先确认对应 INT/FP8 加载能力及 IPC 合同。

- 依赖或阻塞。模型的 INC checkpoint 格式、目标 NPU FP8 linear 权重布局和 IPC 复用均须匹配。
- 下一步。先验证代表性 AutoRound FP8 checkpoint 在目标芯片的常规启动，再验证 IPC 热重载。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/70179/files>)、[Ascend 量化实现](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/quantization>)

### Rust speed-bench 发送 token IDs · [vllm-project/vllm#70748](https://github.com/vllm-project/vllm/pull/70748)

Rust `vllm-bench` 的 `speed-bench` 可预编码文本并发送 token ID 请求。

**未发现支持 · 随上游版本接入 · 静态分析**。功能位于客户端工具。当日目标快照 speed-bench 实现未提供此参数路径；可独立升级 benchmark 客户端并测试对 Ascend 服务的接口兼容。

- 依赖或阻塞。客户端 tokenizer、BOS/截断策略和服务端 `/v1/completions` 的 token ID 输入需一致。
- 下一步。对同批数据分别发送文本和预编码 token IDs，比较收到的输入 token 数与结果。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/70748/files>)、[目标 benchmark](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/rust/src/bench/src/datasets/speed_bench.rs>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### Rust 前端共享内存多模态缓存 · [vllm-project/vllm#68476](https://github.com/vllm-project/vllm/pull/68476)

Rust 多模态前端可从共享内存复用 processor 结果，作为系列 PR 的第 2 步。

**无法确认 · 小范围适配 · 静态分析**。该 PR 只接通处理结果复用。能否用于 Ascend 取决于新版 Rust 前端、共享缓存协议与 NPU worker 组合。

- 依赖或阻塞。依赖 #67902 等前后续 PR，媒体解码跳过尚不在本改动范围。
- 下一步。在可工作的 Rust + Ascend 组合上验证 SHM 冷、热命中与并发释放。
- 证据。[上游实现与测试](<https://github.com/vllm-project/vllm/pull/68476/files>)、[前置 PR](<https://github.com/vllm-project/vllm/pull/67902>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### 单 GPU LLaDA-Image Turbo FP8 · [sgl-project/sglang#43654](https://github.com/sgl-project/sglang/pull/43654)

SGLang Diffusion 能加载预量化的 LLaDA-Image Turbo 128×128 block FP8 checkpoint。

**未发现支持 · 目标基线不可用 · 静态分析**。代码落在 SGLang Diffusion 的 DiT loader 和 pipeline。当日 vLLM-Ascend 快照评估的是 vLLM 推理服务，未见同一扩散管线。

- 依赖或阻塞。需要在实际承载 Diffusion 的框架单独确认管线、权重格式及 Ascend FP8 算子。
- 下一步。先确认扩散框架有 BF16 LLaDA-Image 参照，再验证 FP8 checkpoint。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/43654/files>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### Rust 服务接收 Qwen3-VL 视频 · [sgl-project/sglang#51156](https://github.com/sgl-project/sglang/pull/51156)

SGLang Rust 服务为 Qwen3-VL 的 `/generate` 和 chat 接入视频解码、抽帧和预处理。

**部分支持 · 较大改造 · 静态分析**。vLLM-Ascend 可参考 Qwen3-VL 的模型部署能力。SGLang Rust processor 和请求 schema 需映射到目标前端，不能复用同一运行入口。

- 依赖或阻塞。视频预处理需要保持与 Python 参考相同的抽帧、像素张量及提示词。
- 下一步。在目标 Rust 前端做等价视频请求，和 Python/NPU 同一模型比较元数据、张量和输出。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/51156/files>)、[Ascend Qwen3-VL 模型指南](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/docs/source/tutorials/models/Qwen3-VL-30B-A3B-Instruct.md>)

### Rust 多模态前端回退 Python processor · [sgl-project/sglang#51622](https://github.com/sgl-project/sglang/pull/51622)

SGLang Rust 前端在原生 processor 未覆盖模型时可调用现有 Python 多模态处理器。

**无法确认 · 较大改造 · 静态分析**。跨语言回退思路可借鉴，SGLang 实现依赖 Rust scheduler 进程与 Python processor 的绑定，需用 vLLM 前端的调度、数据结构及 worker 契约实现。

- 依赖或阻塞。需要确认目标 Rust 前端当前回退能力、线程生命周期和多模态 cache 一致性。
- 下一步。选择一个 Rust 没有原生 processor 的模型，核对回退结果及并发时延。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/51622/files>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### Mooncake L3 支持分拆 MLA 页 · [sgl-project/sglang#53472](https://github.com/sgl-project/sglang/pull/53472)

SGLang 在 DCP=1 下允许 Mooncake L3 注册、写入和恢复 layer-first split MLA 的各物理缓冲。

**部分支持 · 小范围适配 · 静态分析**。当日 Ascend main 已有 GLM-5.3-Flash Mooncake layerwise 与 packed SFA C8 transfer，可复用检查思路。SGLang 的 GLM-5.2 layer-first split 布局和现有 Ascend 组件未必等价。

- 依赖或阻塞。需要逐一比对 KV、RoPE、indexer 和 scale 的落盘/恢复契约，及 DCP、RoCE/SSD 限制。
- 下一步。做 GLM-5.2 的 Mooncake 冷写热读，比较各 component 并测试 DCP=1、缺页回退。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/53472/files>)、[Ascend 当日源码树](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)、[Ascend packed SFA C8 传输](<https://github.com/vllm-project/vllm-ascend/pull/18716>)

### NIXL 层级缓存吞吐指标 · [sgl-project/sglang#39550](https://github.com/sgl-project/sglang/pull/39550)

混合 PR 在修复 NIXL L3 I/O 的同时，新增预取及备份的页数和带宽统计。

**未发现支持 · 小范围适配 · 静态分析**。当日 AscendStore 有缓存池监控定义。此次新增的 NIXL 预取及备份速率由 SGLang 自身 L3 I/O 上报，固定的 Ascend 路径未发现相同的按操作页数与带宽统计。

- 依赖或阻塞。核对统计窗口、I/O 成功判定及字节单位；修复部分不计作特性。
- 下一步。针对使用中的 connector 发起可计量的 L3 预取和备份，验证监控值。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/39550/files>)、[AscendStore 指标](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store/metrics.py>)

### MLU fused 算子接入 · [sgl-project/sglang#49228](https://github.com/sgl-project/sglang/pull/49228)

SGLang MLU 后端提供融合激活、LayerNorm/RMSNorm 及部分 RoPE，并保留 native fallback。

**未发现支持 · 目标基线不可用 · 静态分析**。这是 Cambricon MLU 后端能力。Ascend 的同类算子使用其自身 CANN/torch_npu 调用，可按语义分别核对。

- 依赖或阻塞。MLU 后端和二进制算子对目标设备不可用。
- 下一步。若在 Ascend 上有同类优化需求，分别定位激活、norm、RoPE 的真实瓶颈。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/49228/files>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### Intel XPU 运行路径扩面 · [sgl-project/sglang#52622](https://github.com/sgl-project/sglang/pull/52622)

集中接入 Intel XPU 的 GDN tree verify、Mamba 缓存分页等运行路径，包含 GLM-4.7-Flash 测试与 XPU 启动设置。

**无法确认 · 目标基线不可用 · 静态分析**。这一组合是 Intel 平台适配。Ascend 发布记录中已有 GLM-4.7-Flash 等相关能力，具体验证和分页策略要按 NPU 后端单独评估。

- 依赖或阻塞。XPU 内核、oneCCL 和 Intel 分页默认值具有设备依赖。
- 下一步。按目标模型和硬件测试 NPU 上的 tree verify 和 prefix cache，单独确认组合行为。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/52622/files>)、[Ascend 当日源码树](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### MiniMax H3 视频与音频 rollout · [sgl-project/sglang#53972](https://github.com/sgl-project/sglang/pull/53972)

在 `sglang-miles` 分支接通共同 rollout controller，覆盖音频行和 `ref2va` 参考生成 rollout。

**未发现支持 · 目标基线不可用 · 静态分析**。目标 vLLM-当日 Ascend main的 MiniMax 文本/多模态推理和 H3 diffusion RL 训练控制是不同管线。

- 依赖或阻塞。需要带 MiniMax H3 扩散、训练采样轨迹与 audio/video rollout hook 的运行框架。
- 下一步。先在目标扩散/RL 框架验证 `ref2va` 的视频与音频轨迹，单独判断 NPU 后端。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/53972/files>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### SM120 DSA dense prefill · [sgl-project/sglang#51473](https://github.com/sgl-project/sglang/pull/51473)

让 NVIDIA SM120 上的合格 DSA prefill batch 可按阈值走 dense one-shot attention。

**无法确认 · 目标基线不可用 · 静态分析**。SM120 dispatch 与专用 NVIDIA attention 路径不能接入 Ascend。以阈值选择 dense/sparse 的策略可以在目标有两种等价 NPU 实现时重新评估。

- 依赖或阻塞。需要比较 Ascend SFA/MLA 路径和可用的 dense 入口，观察精度与切换阈值。
- 下一步。用相同长短序列在目标 NPU 测出 dense/sparse 交叉点并验证数值一致。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/51473/files>)、[Ascend SFA 后端](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/attention/sfa_v1.py>)

### GDN 推测验证无损状态重放 · [sgl-project/sglang#42388](https://github.com/sgl-project/sglang/pull/42388)

新增可选的线性链 GDN verify 路径，用 tuple 重放代替为每个 draft token 保存完整状态。

**未发现支持 · 较大改造 · 静态分析**。该 PR 在 SGLang 显式 gate 排除了 NPU，NVIDIA 路径依赖 PTX 舍入。Ascend 要在 GDN runner、接受边界和 cache 池上自行实现并证明无损。

- 依赖或阻塞。需要复刻数值舍入、拒绝/接受边界、Mamba track 和图捕获。
- 下一步。从短 draft 的 NPU 参考实验起，逐元素比较完整快照和 tuple 重放的 states 与 tokens。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/42388/files>)、[Ascend 当日源码树](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### NPU PLE embedding 的 UVA 卸载 · [sgl-project/sglang#41530](https://github.com/sgl-project/sglang/pull/41530)

SGLang 可通过 CANN 将 pinned 或文件映射的主存表交给设备端 Triton gather，用于 PLE embedding 卸载。

**部分支持 · 小范围适配 · 静态分析**。当日 Ascend 的 Qwen4Exp PLE 已在 NPU 上接入主存 UVA、DP 共享表和条件式磁盘卸载。SGLang PR 验证的是 A3 上 Qwen3.8-Flash-Next 的对应路径，模型封装与文件/页管理需要分别确认。

- 依赖或阻塞。确认实际 checkpoint 使用哪套 PLE 路径，并核对 A3/CANN、页及文件生命周期。共享主存和磁盘卸载须按目标支持的组合单独测试。
- 下一步。使用目标 Qwen checkpoint 比较设备表、CPU UVA 和文件卸载时的 logits、NPU 显存与主存占用。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/41530/files>)、[Qwen4Exp PLE 内存管理](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/models/qwen4_exp/ple_embedding.py>)、[NPU PLE lookup](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/ops/triton/qwen4_exp/ple_lookup.py>)

### ERNIE 5.5 Flash Preview 服务组合 · [sgl-project/sglang#51236](https://github.com/sgl-project/sglang/pull/51236)

SGLang 接通 ERNIE 的 Python chat 模板、FP4 MegaMoE、以及 DSpark 的 FP8 draft 特征投影。

**未发现支持 · 较大改造 · 静态分析**。目标配套 vLLM 固定提交的registry 未见 ERNIE 5.5。模板可以先同步，路由专家和 draft 投影需分别适配。

- 依赖或阻塞。依赖 ERNIE 权重/模型注册、Ascend MXFP4 MoE、FP8 draft 算子以及目标芯片支持。
- 下一步。先做模板和普通解码对比，再分别验证 FP4 MoE 和 DSpark 接受率。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/51236/files>)、[目标模型注册表](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/model_executor/models/registry.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### AMD MI35x 上的 Inkling-2-Small · [sgl-project/sglang#50187](https://github.com/sgl-project/sglang/pull/50187)

使 Inkling-2-Small 在 AMD gfx950 上运行，包含该模型 attention、MoE 与 DSpark 路径。

**未发现支持 · 较大改造 · 静态分析**。该 PR 对接 HIP 和 gfx950 专用路径。向 NPU 适配需要独立实现或组合对应的 kernel 与数据布局。

- 依赖或阻塞。须验证目标 NPU 对低精度 expert、attention 和 DSpark 采样的支持。
- 下一步。先实现 BF16 Small 的端到端路径，再核对量化权重和推测解码。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/50187/files>)、[目标模型注册表](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/model_executor/models/registry.py>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### AMD MI35x 上的 Inkling-2-Mini · [sgl-project/sglang#52751](https://github.com/sgl-project/sglang/pull/52751)

在 Small 的 ROCm 基础上接通 Mini 的循环 decoder、消息混合及 TP1/TP4。

**未发现支持 · 较大改造 · 静态分析**。除 Small 后端适配外，Mini 要实现 loop visit 对缓存和通信的契约。上游 HIP 实现依赖 AMD。

- 依赖或阻塞。需先具备 Small 的模型/后端支持，随后验证 Mini 的循环状态、attention cache 和 TP。
- 下一步。先完成 TP1 的循环和 cache 参考测试，再验证多卡吞吐及数值。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/52751/files>)、[上游 Small 前置 PR](<https://github.com/sgl-project/sglang/pull/50187>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)

### GLM-5.3-Flash RoPE0 C8 KV · [sgl-project/sglang#52774](https://github.com/sgl-project/sglang/pull/52774)

SGLang 为无 RoPE 的 528 字节 packed C8 KV 接通 Ascend A3 INT8 和 A5 FP8。

**已支持 · 已有等价能力 · 静态分析**。当日 Ascend 已有 GLM-5.3-Flash sparse SFA 的 RoPE0 C8 主 KV。目标后端识别 qk_rope_head_dim 为 0 并做 C8 分派，模型文档给出 C8 配置和 950 产品的 FP8 路径。

- 依赖或阻塞。按具体 checkpoint、SoC 和目标文档选择 INT8/FP8，SGLang 结果不能替代目标部署精度验证。
- 下一步。用目标芯片和正式镜像跑 C8/BF16 日常精度样本，再验证 P/D 或 MTP 场景。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/52774/files>)、[GLM-5.3-Flash 指南](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/docs/source/tutorials/models/GLM5.3-Flash.md>)、[SFA 后端](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/vllm_ascend/attention/sfa_v1.py>)、[目标模型指南](<https://github.com/vllm-project/vllm-ascend/blob/78eb4cfc181842da7ffcfee9d6613712366c63bf/docs/source/tutorials/models/GLM5.2.md>)

### MiniCPM5-15B-A2.5B 原生推理 · [sgl-project/sglang#52071](https://github.com/sgl-project/sglang/pull/52071)

SGLang 新增模型注册、gated QKV、MoE 路由和权重加载。

**未发现支持 · 较大改造 · 静态分析**。目标配套 vLLM 固定提交的模型注册表未见 MiniCPM5。一项当天的 vLLM tool parser 修复不能证明模型可在当日快照部署。

- 依赖或阻塞。先找到更高配套版本的原生模型支持，再确认 gated QKV、expert weight layout 和 Ascend fused MoE。
- 下一步。用 BF16 checkpoint 比较短 prompt prefill/decode，再验证 TP/EP。
- 证据。[上游实现与测试](<https://github.com/sgl-project/sglang/pull/52071/files>)、[目标模型注册表](<https://github.com/vllm-project/vllm/blob/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15/vllm/model_executor/models/registry.py>)、[vLLM 相关 parser 修复](<https://github.com/vllm-project/vllm/pull/69128>)、[当日 Ascend main 快照](<https://github.com/vllm-project/vllm-ascend/tree/78eb4cfc181842da7ffcfee9d6613712366c63bf>)


### 特性 PR 适配分级汇总

以下按本报告的历史 Ascend 基线评估，每个特性 PR 一行。分级来自本节证据的静态分析，不代表目标环境实测；混合 PR 按接通完整能力所需的最高难度归级，单独可复用的部分在表中说明。

“无需适配”表示已有同类能力可复用，仍须核对模型、芯片、镜像和配置；“低难度”主要涉及上游版本同步、配置及设备无关接口；“中难度”涉及局部接口、元数据、权重格式或已有 NPU 路径的对接；“高难度”涉及算子、执行器、分布式通信、内存生命周期或缺失模型/管线的较大改造。“无法适配（原实现）”限于绑定其他设备后端的原实现，同类能力可另行设计 NPU 方案；缺少模型或管线不能单独作为无法适配的依据。“待复核”表示现有证据不足以判断难度。低难度项仍需升级或回移，不能视为报告日基线已支持。

| 特性 PR | 特性 | 适配等级 | 主要依据与边界 |
| --- | --- | --- | --- |
| [sgl-project/sglang#52774](https://github.com/sgl-project/sglang/pull/52774) | GLM-5.3-Flash RoPE0 C8 KV | 无需适配 | 当日 Ascend 已有 GLM-5.3-Flash RoPE0 C8 主 KV；按 checkpoint/SoC 选择 INT8 或 FP8 并验证精度。 |
| [vllm-project/vllm#69211](https://github.com/vllm-project/vllm/pull/69211) | Responses 客户端工具搜索 | 低难度 | 同步 Responses 协议、renderer 与流式事件处理；需对齐工具模板，Rust 前端不在本 PR 范围。 |
| [vllm-project/vllm#68635](https://github.com/vllm-project/vllm/pull/68635) | DP 协调器启动超时控制 | 低难度 | 同步 CLI、ParallelConfig 与协调器 poll 超时；验证 NPU DP 启动和超时行为即可。 |
| [vllm-project/vllm#70748](https://github.com/vllm-project/vllm/pull/70748) | Rust speed-bench 发送 token IDs | 低难度 | 可独立升级 Rust benchmark 客户端，验证 tokenizer/BOS/截断和目标服务 token ID 输入兼容。 |
| [vllm-project/vllm#68178](https://github.com/vllm-project/vllm/pull/68178) | CPU KV 驱逐指标 | 中难度 | 同步 CPU offload 驱逐指标，并确认部署真正使用的 manager、批量驱逐范围及 ever_used 语义。 |
| [vllm-project/vllm#70011](https://github.com/vllm-project/vllm/pull/70011) | 多模态 Python Generate 的纯 KV 解码 | 中难度 | 接入 metadata-only Generate 协议与 scheduler 保护；验证 Mooncake 远端 KV 命中、缺块和回退。 |
| [vllm-project/vllm#68598](https://github.com/vllm-project/vllm/pull/68598) | Intel XPU 上 DSpark 分片采样 | 中难度 | 复用 DSpark 基础，改接 HCCL 并核对分片采样、all-gather 和接受序列顺序，不能继承 XCCL 验证。 |
| [vllm-project/vllm#70522](https://github.com/vllm-project/vllm/pull/70522) | Intel XPU CPU KV 异步初始化 | 中难度 | 目标已有 CPU/NPU offload，需独立核对 NPU 流、事件、内存注册和 ACL Graph 生命周期。 |
| [vllm-project/vllm#70365](https://github.com/vllm-project/vllm/pull/70365) | 多视频 EPD 的逐视频参数 | 中难度 | 同步逐视频参数、EPD 处理器与缓存键，核对 HYV4 timing、位置元数据和目标 EC connector。 |
| [vllm-project/vllm#63074](https://github.com/vllm-project/vllm/pull/63074) | dots.ocr 视觉编码器图执行 | 中难度 | 已有 dots.ocr 模型与 Encoder ACL Graph manager，需新增模型接口接入、动态图片尺寸及 RoPE 回退。 |
| [vllm-project/vllm#68476](https://github.com/vllm-project/vllm/pull/68476) | Rust 前端共享内存多模态缓存 | 中难度 | 需同步 Rust 前端及共享缓存协议，与 NPU worker 联调；仅复用处理结果，不包含媒体解码跳过。 |
| [sgl-project/sglang#53472](https://github.com/sgl-project/sglang/pull/53472) | Mooncake L3 支持分拆 MLA 页 | 中难度 | 已有 Mooncake layerwise/packed SFA C8 基础，需逐项对齐分拆 MLA 页、RoPE/indexer/scale 与恢复契约。 |
| [sgl-project/sglang#39550](https://github.com/sgl-project/sglang/pull/39550) | NIXL 层级缓存吞吐指标 | 中难度 | 对接目标缓存池的预取/备份成功页数、统计窗口和字节单位；SGLang NIXL I/O 指标不能直接代表 AscendStore。 |
| [sgl-project/sglang#41530](https://github.com/sgl-project/sglang/pull/41530) | NPU PLE embedding 的 UVA 卸载 | 中难度 | 已有 Qwen4Exp PLE UVA/DP 共享基础，仍需对齐 Qwen3.8 的模型封装、主存页及文件生命周期；限核实过的 A3/CANN 组合。 |
| [vllm-project/vllm#70161](https://github.com/vllm-project/vllm/pull/70161) | W8A8 INT8 预处理权重缓存 | 高难度 | 需建立 NPU W8A8 预处理权重/scale 的缓存协议及跨进程内存生命周期，不能复用 CUTLASS/Triton 布局。 |
| [vllm-project/vllm#70581](https://github.com/vllm-project/vllm/pull/70581) | Ampere/Ada 上 Inkling 2 的 E4M3 KV | 高难度 | 需先具备 NPU Inkling2 backend，再实现 E4M3 cache 编解码、attention 读写与匹配的页布局。 |
| [vllm-project/vllm#70179](https://github.com/vllm-project/vllm/pull/70179) | INC FP8 预处理权重缓存 | 高难度 | 需对齐 INC checkpoint、NPU FP8 linear 预处理布局和 IPC 复用，不能只放开 wrapper 资格检查。 |
| [sgl-project/sglang#43654](https://github.com/sgl-project/sglang/pull/43654) | 单 GPU LLaDA-Image Turbo FP8 | 高难度 | 缺少 LLaDA-Image Diffusion 管线，需先选定或建设 Ascend 扩散运行时，再适配 DiT loader 与 Turbo FP8。 |
| [sgl-project/sglang#51156](https://github.com/sgl-project/sglang/pull/51156) | Rust 服务接收 Qwen3-VL 视频 | 高难度 | 将 SGLang Rust 视频 processor/schema 映射到 vLLM 前端，并保持抽帧、像素和提示词一致。 |
| [sgl-project/sglang#51622](https://github.com/sgl-project/sglang/pull/51622) | Rust 多模态前端回退 Python processor | 高难度 | 需跨 Rust/Python 重建 processor 调用、worker 契约、线程生命周期及多模态缓存一致性。 |
| [sgl-project/sglang#53972](https://github.com/sgl-project/sglang/pull/53972) | MiniMax H3 视频与音频 rollout | 高难度 | H3 diffusion RL rollout 与 LLM 服务不同，需另有扩散训练运行时及 audio/video 采样轨迹 hook。 |
| [sgl-project/sglang#42388](https://github.com/sgl-project/sglang/pull/42388) | GDN 推测验证无损状态重放 | 高难度 | 上游显式排除 NPU；需在 NPU GDN runner 重做无损舍入、接受/拒绝边界、状态缓存及图捕获。 |
| [sgl-project/sglang#51236](https://github.com/sgl-project/sglang/pull/51236) | ERNIE 5.5 Flash Preview 服务组合 | 高难度 | 当日配套未注册 ERNIE 5.5；需新增模型、路由专家、MXFP4 MoE 与 FP8 draft 投影。 |
| [sgl-project/sglang#50187](https://github.com/sgl-project/sglang/pull/50187) | AMD MI35x 上的 Inkling-2-Small | 高难度 | 需为 Inkling-2-Small 补齐 NPU expert、attention、低精度布局及 DSpark 采样，不能直接使用 gfx950 kernel。 |
| [sgl-project/sglang#52751](https://github.com/sgl-project/sglang/pull/52751) | AMD MI35x 上的 Inkling-2-Mini | 高难度 | 依赖 Small 的 NPU 模型/后端支持，额外适配 loop visit、attention cache、循环状态和 TP 通信。 |
| [sgl-project/sglang#52071](https://github.com/sgl-project/sglang/pull/52071) | MiniCPM5-15B-A2.5B 原生推理 | 高难度 | 当日未注册 MiniCPM5，先补模型基座，再对接 gated QKV、expert 布局与 NPU MoE。 |
| [vllm-project/vllm#63674](https://github.com/vllm-project/vllm/pull/63674) | EC CPU connector 可选 MoRI-IO | 无法适配（原实现） | 原 EC transport 依赖 AMD MoRI-IO；同类能力应使用已有 Ascend EC/传输数据面另行接入。 |
| [sgl-project/sglang#49228](https://github.com/sgl-project/sglang/pull/49228) | MLU fused 算子接入 | 无法适配（原实现） | 原实现绑定 Cambricon MLU 二进制算子；同类融合语义应另行映射到 CANN/torch_npu。 |
| [sgl-project/sglang#52622](https://github.com/sgl-project/sglang/pull/52622) | Intel XPU 运行路径扩面 | 无法适配（原实现） | 原实现绑定 Intel XPU kernel、oneCCL 和分页后端；Ascend 同类能力须按自身实现核验。 |
| [sgl-project/sglang#51473](https://github.com/sgl-project/sglang/pull/51473) | SM120 DSA dense prefill | 无法适配（原实现） | 原 dispatch 和 dense prefill kernel 绑定 SM120/NVIDIA；NPU dense/sparse 阈值策略需另做验证。 |

共 **30 个特性 PR**：无需适配 **1** 个、低难度 **3** 个、中难度 **10** 个、高难度 **12** 个、无法适配（原实现） **4** 个、待复核 **0** 个。

## 性能增强

| PR | 分类 | 理由 |
| --- | --- | --- |
| [vllm-project/vllm#58449](https://github.com/vllm-project/vllm/pull/58449) | 性能增强 | QSA side cache 在 MRV2 多步 MTP 中复用并原地更新 draft metadata，省去重复构建。 |
| [vllm-project/vllm#65708](https://github.com/vllm-project/vllm/pull/65708) | 性能增强 | 让 CPU/XPU 等平台为现有 Triton kernel 选择 block size，改善运行和 JIT 时间。 |
| [vllm-project/vllm#70737](https://github.com/vllm-project/vllm/pull/70737) | 性能增强 | Rust fastokens 改用上游 encode_ordinary 实现；重点是提高现有文本 tokenization 吞吐。 |
| [vllm-project/vllm#70664](https://github.com/vllm-project/vllm/pull/70664) | 性能增强 | 已有 FlashInfer KDA prefill 增加内部 checkpoint 导出和 JIT warmup，针对 NVIDIA 快速路径。 |
| [vllm-project/vllm#69540](https://github.com/vllm-project/vllm/pull/69540) | 性能增强 | CPU KV LRU 改善堆维护，去掉 O(n) 重整引起的停顿。 |
| [vllm-project/vllm#69826](https://github.com/vllm-project/vllm/pull/69826) | 性能增强 | XPU MoE 预打包迁到加载后，更新依赖并接入 SYCL GDN 内部 checkpoint 快速路径。 |
| [sgl-project/sglang#53795](https://github.com/sgl-project/sglang/pull/53795) | 性能增强 | pi0.5 省略 action expert 未使用的 prefix 模型末层输出。 |
| [sgl-project/sglang#52177](https://github.com/sgl-project/sglang/pull/52177) | 性能增强 | AMD 合并 MiniMax-H3 VAE tile 拼接 kernel。 |
| [sgl-project/sglang#53917](https://github.com/sgl-project/sglang/pull/53917) | 性能增强 | NVIDIA 合并 UMT5 relative bias 查表与 mask。 |
| [sgl-project/sglang#41879](https://github.com/sgl-project/sglang/pull/41879) | 性能增强 | 为已有 AMD Qwen causal conv1d prefill 增加可选快速实现。 |
| [sgl-project/sglang#53156](https://github.com/sgl-project/sglang/pull/53156) | 性能增强 | 将 SM90 Hunyuan iHC post/pre/RMSNorm 合为一次执行。 |
| [sgl-project/sglang#53057](https://github.com/sgl-project/sglang/pull/53057) | 性能增强 | DeepSeek V4.1 在 A3/A5 使用 CANN V2 把既有 mHC pre-mix 与 pre 计算融合。 |
| [sgl-project/sglang#53508](https://github.com/sgl-project/sglang/pull/53508) | 性能增强 | 用 L2 dequant 缓存、分块对齐和核拆分优化已有 Intel CPU INT4/MXFP4 计算。 |
| [sgl-project/sglang#51690](https://github.com/sgl-project/sglang/pull/51690) | 性能增强 | 高速 graph dispatch 上减少无 tensor entry 时的 Python protocol 检查。 |
| [sgl-project/sglang#53854](https://github.com/sgl-project/sglang/pull/53854) | 性能增强 | Hy-Nomas 跨去噪步骤复用相机投影。 |
| [sgl-project/sglang#53530](https://github.com/sgl-project/sglang/pull/53530) | 性能增强 | 将 A3 的现有 MLA 高性能 scatter 写路由给 AscendC，保留 torch_npu 回退。 |
| [sgl-project/sglang#53695](https://github.com/sgl-project/sglang/pull/53695) | 性能增强 | 重复使用按 slot 保存的 logit_bias，避免每个 batch 重建。 |
| [sgl-project/sglang#53606](https://github.com/sgl-project/sglang/pull/53606) | 性能增强 | 复用已解码 PNG 参考图，降低扩散编辑请求预处理开销。 |
| [sgl-project/sglang#53576](https://github.com/sgl-project/sglang/pull/53576) | 性能增强 | MiniMax-H3 跨编辑提示词复用参考视觉特征。 |
| [sgl-project/sglang#53783](https://github.com/sgl-project/sglang/pull/53783) | 性能增强 | PixelUMM FP8 decoder 复用 gate/up 共有输入的预处理。 |
| [sgl-project/sglang#53621](https://github.com/sgl-project/sglang/pull/53621) | 性能增强 | SM120 长序列 self-attention 使用更宽 query tile。 |
| [sgl-project/sglang#52080](https://github.com/sgl-project/sglang/pull/52080) | 性能增强 | 在 SM90 特定 FA4 形状与缓存布局下避免复制 KV。 |
| [sgl-project/sglang#53636](https://github.com/sgl-project/sglang/pull/53636) | 性能增强 | SM120 FLUX.2 的参考图编码融合 GroupNorm 和 SiLU。 |
| [sgl-project/sglang#53935](https://github.com/sgl-project/sglang/pull/53935) | 性能增强 | 复用 Qwen-Image 2.1 编辑参考图的 VAE mode。 |
| [sgl-project/sglang#53939](https://github.com/sgl-project/sglang/pull/53939) | 性能增强 | 让既有 Hy-Nomas 多事件生成走 Breakable CUDA Graph 重放，消除该场景的 eager 开销。 |
| [sgl-project/sglang#53951](https://github.com/sgl-project/sglang/pull/53951) | 性能增强 | 并行解码 Qwen-Image 2.1 编辑参考图。 |
| [sgl-project/sglang#52779](https://github.com/sgl-project/sglang/pull/52779) | 性能增强 | 降低 Kimi 多图下采样的 GPU 峰值内存。 |
| [sgl-project/sglang#52347](https://github.com/sgl-project/sglang/pull/52347) | 性能增强 | 优化现有 SM12x diffusion attention 默认后端及回退。 |

## 排除与待复核

| PR | 分类 | 理由 |
| --- | --- | --- |
| [vllm-project/vllm#69793](https://github.com/vllm-project/vllm/pull/69793) | 修复 | 模型加载器拒绝非法的布尔 num_threads 输入。 |
| [vllm-project/vllm#70362](https://github.com/vllm-project/vllm/pull/70362) | 重构 | 清理此前已移除的 MiniMaxText01 模型残留代码。 |
| [vllm-project/vllm#70532](https://github.com/vllm-project/vllm/pull/70532) | 重构 | 简化 preload rank 放置和启动就绪检测。 |
| [vllm-project/vllm#70533](https://github.com/vllm-project/vllm/pull/70533) | 重构 | 简化编译缓存打包并集中处理文件原子写入。 |
| [vllm-project/vllm#70553](https://github.com/vllm-project/vllm/pull/70553) | 修复 | 修复 Kimi K3 CUDA AttnRes kernel 的共享内存竞争。 |
| [vllm-project/vllm#70710](https://github.com/vllm-project/vllm/pull/70710) | 修复 | 设备查询改用 current_platform，修复硬编码 torch.cuda 引起的可移植性问题。 |
| [vllm-project/vllm#69128](https://github.com/vllm-project/vllm/pull/69128) | 修复 | 修复 MiniCPM5 XML 工具调用解析及流式/非流式一致性。 |
| [vllm-project/vllm#65021](https://github.com/vllm-project/vllm/pull/65021) | 维护 | 更新 ROCm Qwen3.8-27B 已验证部署 recipe。 |
| [vllm-project/vllm#70598](https://github.com/vllm-project/vllm/pull/70598) | 维护 | 修订 Arc Pro B70 的部署 recipe 参数。 |
| [vllm-project/vllm#70738](https://github.com/vllm-project/vllm/pull/70738) | 维护 | 调整 Intel XPU Dockerfile Python 安装来源。 |
| [vllm-project/vllm#70075](https://github.com/vllm-project/vllm/pull/70075) | 维护 | 升级 FlashInfer/cuDNN 依赖，清理相应版本限制。 |
| [vllm-project/vllm#66200](https://github.com/vllm-project/vllm/pull/66200) | 修复 | 修复 Triton block FP8 GEMM 大张量的行偏移溢出。 |
| [vllm-project/vllm#70699](https://github.com/vllm-project/vllm/pull/70699) | 维护 | 标注 ExampleConnector 仅供测试并更新文档。 |
| [vllm-project/vllm#65894](https://github.com/vllm-project/vllm/pull/65894) | 维护 | 更新 PaddleOCR-VL 官方 recipe 的 Ascend 文档维护入口。 |
| [vllm-project/vllm#69939](https://github.com/vllm-project/vllm/pull/69939) | 修复 | 为既有 scoring 请求增加预处理输入边界检查。 |
| [vllm-project/vllm#70190](https://github.com/vllm-project/vllm/pull/70190) | 重构 | 移除无用 warmup 参数并拆分 MRV2 图初始化。 |
| [vllm-project/vllm#70814](https://github.com/vllm-project/vllm/pull/70814) | 维护 | 只修改 Beam 1.0 recipe YAML，列出外部镜像与提供的选项。 |
| [vllm-project/vllm#65783](https://github.com/vllm-project/vllm/pull/65783) | 修复 | 移除 SM12x 上无对应 cuDNN 执行引擎的 FP8 ViT 选项。 |
| [vllm-project/vllm#70610](https://github.com/vllm-project/vllm/pull/70610) | 修复 | 修复 GQA/MQA 在 DCP 不超过 PCP 时的并行配置校验。 |
| [vllm-project/vllm#66923](https://github.com/vllm-project/vllm/pull/66923) | 维护 | 补充多模态 UUID 的使用文档。 |
| [vllm-project/vllm#70822](https://github.com/vllm-project/vllm/pull/70822) | 维护 | 更新 reviewer 与 CODEOWNERS 的说明。 |
| [vllm-project/vllm#70825](https://github.com/vllm-project/vllm/pull/70825) | 维护 | 调整 CODEOWNERS 的审核路径。 |
| [vllm-project/vllm#56350](https://github.com/vllm-project/vllm/pull/56350) | 维护 | 扩展模型家族自动打标与回归检查。 |
| [vllm-project/vllm#70493](https://github.com/vllm-project/vllm/pull/70493) | 修复 | 对齐 Rust Responses 和 Python 对输出预算上限的校验。 |
| [vllm-project/vllm#70489](https://github.com/vllm-project/vllm/pull/70489) | 修复 | 修复 Rust Kimi K2 parser 截断含点工具名称的问题。 |
| [vllm-project/vllm#70800](https://github.com/vllm-project/vllm/pull/70800) | 移除 | 删除专用 Jina v5 模型和 jina_task override，将 checkpoint 使用方式收敛到基础模型与 LoRA。 |
| [vllm-project/vllm#67859](https://github.com/vllm-project/vllm/pull/67859) | 修复 | 修复大 KV block 的混合模型在 FlexAttention 中拒绝运行的问题。 |
| [vllm-project/vllm#70435](https://github.com/vllm-project/vllm/pull/70435) | 修复 | 修复 Triton MLA decode 的 fp32 LSE 精度。 |
| [sgl-project/sglang#49879](https://github.com/sgl-project/sglang/pull/49879) | 修复 | 修复 Z-Image Ulysses 序列分片、padding 和 attention 数值布局。 |
| [sgl-project/sglang#53898](https://github.com/sgl-project/sglang/pull/53898) | 修复 | 将 CPU 镜像的 PyTorch wheel 源限制到应使用的包。 |
| [sgl-project/sglang#52987](https://github.com/sgl-project/sglang/pull/52987) | 修复 | Rust 媒体加载器兑现既有服务端媒体策略。 |
| [sgl-project/sglang#53792](https://github.com/sgl-project/sglang/pull/53792) | 修复 | pi0.5 HTTP/WS 服务按 checkpoint 相机布局处理请求。 |
| [sgl-project/sglang#29949](https://github.com/sgl-project/sglang/pull/29949) | 修复 | 修正 Apple Silicon diffusion 的设备可用内存估计。 |
| [sgl-project/sglang#53251](https://github.com/sgl-project/sglang/pull/53251) | 修复 | 修复加载本地 diffusion checkpoint 时对完整模型 ID override 的识别。 |
| [sgl-project/sglang#53890](https://github.com/sgl-project/sglang/pull/53890) | 修复 | 将 Muse Spark 视觉编码与语言 sequence parallel 分离，修复状态干扰。 |
| [sgl-project/sglang#53669](https://github.com/sgl-project/sglang/pull/53669) | 维护 | 调整 Diffusion GPU kernel 测试范围并保留失败日志。 |
| [sgl-project/sglang#53663](https://github.com/sgl-project/sglang/pull/53663) | 维护 | 调整 CI 镜像对 deep_ep 依赖安装的检查方式。 |
| [sgl-project/sglang#53794](https://github.com/sgl-project/sglang/pull/53794) | 维护 | 暂时跳过缺少 runner 的 H20 CI 任务。 |
| [sgl-project/sglang#53800](https://github.com/sgl-project/sglang/pull/53800) | 修复 | 修复 NVIDIA DSA/DCP fused top-k 的同步次序。 |
| [sgl-project/sglang#53197](https://github.com/sgl-project/sglang/pull/53197) | 重构 | 将采样表访问改为按 slot 索引，移除旧 gather 复用。 |
| [sgl-project/sglang#53931](https://github.com/sgl-project/sglang/pull/53931) | 维护 | 调整 Z-Image padding 测试的运行时条件。 |
| [sgl-project/sglang#53009](https://github.com/sgl-project/sglang/pull/53009) | 维护 | 添加 Intel XPU CI 工作流启动检查。 |
| [sgl-project/sglang#53448](https://github.com/sgl-project/sglang/pull/53448) | 修复 | 将 malformed OpenAI response format 作为客户端错误返回。 |
| [sgl-project/sglang#53867](https://github.com/sgl-project/sglang/pull/53867) | 维护 | 固定 AMD monokernel 依赖版本。 |
| [sgl-project/sglang#53649](https://github.com/sgl-project/sglang/pull/53649) | 重构 | 将既有采样事实收拢到 SamplingFacts。 |
| [sgl-project/sglang#51216](https://github.com/sgl-project/sglang/pull/51216) | 修复 | 修复 Qwen4 fused verify 与 PP commit 的状态行对齐。 |
| [sgl-project/sglang#51125](https://github.com/sgl-project/sglang/pull/51125) | 修复 | 修复 video loader 提前退出时未关闭 decoder。 |
| [sgl-project/sglang#51139](https://github.com/sgl-project/sglang/pull/51139) | 修复 | 修复 gRPC encoder 错误被误报成功。 |
| [sgl-project/sglang#53655](https://github.com/sgl-project/sglang/pull/53655) | 重构 | 收拢采样阶段数据并删掉 VerifyRoute。 |
| [sgl-project/sglang#53964](https://github.com/sgl-project/sglang/pull/53964) | 维护 | 精简每提交的 CPU 单元测试集。 |
| [sgl-project/sglang#53657](https://github.com/sgl-project/sglang/pull/53657) | 重构 | 按写入者组织 SamplingBatchInfo 和启动状态。 |
| [sgl-project/sglang#42795](https://github.com/sgl-project/sglang/pull/42795) | 修复 | 修复 GLM-5.3 Flash LoRA 投影维度。 |
| [sgl-project/sglang#51428](https://github.com/sgl-project/sglang/pull/51428) | 维护 | 提高 fastokens 依赖最低版本以修复已有死锁。 |
| [sgl-project/sglang#50798](https://github.com/sgl-project/sglang/pull/50798) | 维护 | 补充 Intel Xeon 验证部署说明。 |
| [sgl-project/sglang#52122](https://github.com/sgl-project/sglang/pull/52122) | 修复 | 修复 Cosmos3 Nano 超显存时 auto 模式未走流式放置。 |
| [sgl-project/sglang#51964](https://github.com/sgl-project/sglang/pull/51964) | 维护 | 更新 FlashInfer 版本及兼容测试。 |
| [sgl-project/sglang#53664](https://github.com/sgl-project/sglang/pull/53664) | 重构 | 将 watermark stage 收敛到修改 logits，采样仍由已有管线负责。 |
| [sgl-project/sglang#52653](https://github.com/sgl-project/sglang/pull/52653) | 修复 | 在 SM100 默认 MHA kernel 形状不受支持时正确选择 FA4。 |
| [sgl-project/sglang#53682](https://github.com/sgl-project/sglang/pull/53682) | 重构 | 用显式 greedy SamplingBatchInfo 表达已有 DSpark 模拟路径。 |
| [sgl-project/sglang#53421](https://github.com/sgl-project/sglang/pull/53421) | 修复 | 修复 Kimi 在 megakernel 无法处理的 batch 上未回退至正常图重放。 |
| [sgl-project/sglang#53988](https://github.com/sgl-project/sglang/pull/53988) | 维护 | 更新 AgentX cookbook 部署参数版本。 |
| [sgl-project/sglang#50900](https://github.com/sgl-project/sglang/pull/50900) | 修复 | 修复 XPU 图捕获的共享 scratchpad 指针生命周期。 |
| [sgl-project/sglang#53861](https://github.com/sgl-project/sglang/pull/53861) | 维护 | 调整 Intel XPU CI 调度频率。 |
| [sgl-project/sglang#51958](https://github.com/sgl-project/sglang/pull/51958) | 维护 | 只对共享内存 NVIDIA 设备自动选择已有 buffer_only 模式及默认大小。 |
| [sgl-project/sglang#53680](https://github.com/sgl-project/sglang/pull/53680) | 重构 | 重组 watermark 状态的初始化和更新生命周期。 |
| [sgl-project/sglang#51369](https://github.com/sgl-project/sglang/pull/51369) | 重构 | 通过组合取代 Kimi AMD mixin。 |
| [sgl-project/sglang#54015](https://github.com/sgl-project/sglang/pull/54015) | 维护 | 优化 CPU 单元测试执行时间，运行功能不变。 |
| [sgl-project/sglang#52943](https://github.com/sgl-project/sglang/pull/52943) | 修复 | 避免将 LeRobot pi0.5 处理器状态识别成模型权重。 |
| [sgl-project/sglang#54018](https://github.com/sgl-project/sglang/pull/54018) | 修复 | 修复 ERNIE eager MegaMoE 请求容量的启动检查。 |
| [sgl-project/sglang#53960](https://github.com/sgl-project/sglang/pull/53960) | 维护 | 更新 NPU kernel 和 memfabric 的镜像依赖。 |
| [sgl-project/sglang#54019](https://github.com/sgl-project/sglang/pull/54019) | 维护 | 更新文档中的 NPU 验证镜像版本。 |
| [sgl-project/sglang#53276](https://github.com/sgl-project/sglang/pull/53276) | 维护 | 补充 CPU cookbook 启动命令。 |
| [sgl-project/sglang#47370](https://github.com/sgl-project/sglang/pull/47370) | 维护 | 补充 Intel Arc B 系列 cookbook 的支持列表。 |
| [sgl-project/sglang#53243](https://github.com/sgl-project/sglang/pull/53243) | 修复 | 将 HunyuanVideo 接收的请求尺寸对齐到合法 patch grid。 |
| [sgl-project/sglang#53477](https://github.com/sgl-project/sglang/pull/53477) | 修复 | 修复 layerwise offload 时 fusion 未正确使用有效权重。 |
| [sgl-project/sglang#48083](https://github.com/sgl-project/sglang/pull/48083) | 修复 | 修复 AMD deterministic inference 默认选择不可用后端。 |
| [sgl-project/sglang#54020](https://github.com/sgl-project/sglang/pull/54020) | 维护 | 恢复 NPU 测试 batch 并调整测试图捕获尺寸。 |
| [sgl-project/sglang#40480](https://github.com/sgl-project/sglang/pull/40480) | 修复 | 修复 KV offload 后访问已释放的 PLE 缓存，恢复已有 memory saver 路径。 |
| [sgl-project/sglang#52927](https://github.com/sgl-project/sglang/pull/52927) | 修复 | 保留已被捕获图引用的 verify buffer。 |
| [sgl-project/sglang#52920](https://github.com/sgl-project/sglang/pull/52920) | 重构 | 从 KvPoolView 提供既有 SWA key 布局，减少后端直接访问 pool。 |
| [sgl-project/sglang#54054](https://github.com/sgl-project/sglang/pull/54054) | 维护 | 刷新用固定 srt-slurm 启动的 AgentX cookbook。 |
| [sgl-project/sglang#52087](https://github.com/sgl-project/sglang/pull/52087) | 重构 | 为既有融合 all-reduce kernel 复用 push/pull 模板。 |
| [sgl-project/sglang#54027](https://github.com/sgl-project/sglang/pull/54027) | 修复 | 修复 Inkling2 ROCm decode 漏读滑动窗口末列。 |
| [sgl-project/sglang#47402](https://github.com/sgl-project/sglang/pull/47402) | 修复 | 修复 sglang-miles 已预分词多模态请求丢图。 |
| [sgl-project/sglang#53137](https://github.com/sgl-project/sglang/pull/53137) | 修复 | 修复 AMD draft capture 执行错误的 target hook。 |
| [sgl-project/sglang#54001](https://github.com/sgl-project/sglang/pull/54001) | 维护 | 文档说明独立 Iris 分支的功能和镜像。 |
| [sgl-project/sglang#54119](https://github.com/sgl-project/sglang/pull/54119) | 维护 | 增加 NPU L3 HiCache E2E 覆盖和 CI 拓扑输入。 |
| [sgl-project/sglang#54113](https://github.com/sgl-project/sglang/pull/54113) | 维护 | 同步文档首页博客卡片。 |
| [sgl-project/sglang#54118](https://github.com/sgl-project/sglang/pull/54118) | 维护 | 代理环境下跳过部分 Rust 媒体测试。 |
| [sgl-project/sglang#53929](https://github.com/sgl-project/sglang/pull/53929) | 修复 | 修复 Rust 服务拒绝已配置媒体策略而无法启动。 |
