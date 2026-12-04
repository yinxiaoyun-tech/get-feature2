# 上游推理特性日报 · 2026-11-03

统计时区为 `Asia/Shanghai`。GitHub 合入时间窗口为 `[2026-11-02T16:00:00Z, 2026-11-03T16:00:00Z)`（UTC）。

以北京时间 2026-11-03 结束前 vLLM-Ascend 官方 main 第一父链的最后一个提交为基线：1bf75989c152c353ae0254b3e2aefa717d74f982（北京时间 22:07:42）。下一第一父链提交为 11 月 4 日 09:50:16，严格在截止后。该快照 .github/vllm-main-verified.commit 指向 vLLM 24420b7a341af37a9bc3186e6fc6062512e0aa58（UTC 10 月 30 日 11:16:02）。requirements 固定 PyTorch 2.10.0、torch_npu 2.10.0.post7、Transformers 5.19.0、triton-ascend 3.6.0.post2；910B 默认 Dockerfile 使用 CANN 9.2.1/Python3.12，并默认构建 vLLM v0.32.0，只有传入 VLLM_COMMIT 才采用指定提交。因此本报告的 CI SHA 基线与默认镜像构建并非同一保证。用户实际芯片、镜像及运行时未知；未进行目标 NPU 环境实测。

[当日 Ascend main 提交](<https://github.com/vllm-project/vllm-ascend/commit/1bf75989c152c353ae0254b3e2aefa717d74f982>)、[当日 Ascend：.github/vllm-main-verified.commit](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/.github/vllm-main-verified.commit>)、[当日 Ascend：requirements.txt](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/requirements.txt>)、[当日 Ascend：Dockerfile](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/Dockerfile>)、[下一 main 第一父链提交](<https://github.com/vllm-project/vllm-ascend/commit/ed357d1650d331bf674fc98b637c317e03304d2e>)

- 两社区合计 179 个 PR。vLLM：main 115 个，vllm-state-transition-verifier（#65291）与 rl/aux-output（#65289）各 1 个；SGLang：main 61 个，sglang-miles（#47926）1 个。按 PR 去重统计，不把专用分支能力视作 main 已发布。
- 北京时间上下半天独立重查：vLLM 57+60，SGLang 31+31，与整日清单逐项一致。179 项合入时间、分支、合入 SHA 与可读 diff 均已取得，diff header 数与 GitHub changed_files 一致。
- 已用 Git 祖先关系核对全部 117 个 vLLM PR，原合入提交均不在当日 CI 配套 vLLM 中；每项仍另行检查目标快照等价实现。可复核记录见 baseline.json。
- 特性按新增运行能力、硬件/配置组合、API 和工具分类；仅加速原路径的变化单列性能。HiCache 32p 测试、模型部署配方、CI 和依赖升级不算首次实现。
- SGLang #46921 的 950 NPU 数据仅是上游可行性证据，Kimi 精度示例还叠加 #47811；#40825 的 CPU 回归与重建检查不等于目标 NPU 实测。MiniMax-M3.1 当日指南依赖专用镜像，不能推导源码安装可用。
- SGLang #48054 回退的是尚未接通 serving pipeline 的 BRIA Fibo2 半成品；#48055 移除特定部署的内置 tactic seeding，均单列移除。vLLM #65289 的跨分支 diff 混有 main 同步内容，特性仅提取 indexer TopK。

| 仓库 | 查询状态 | 合入 | 差异可读 | 元数据缺失 | 特性 | 性能增强 | 修复 | 维护 | 重构 | 移除 | 待复核 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `vllm-project/vllm` | 完成 | 117 | 117 | 0 | 24 | 14 | 52 | 24 | 3 | 0 | 0 |
| `sgl-project/sglang` | 完成 | 62 | 62 | 0 | 7 | 10 | 15 | 20 | 8 | 2 | 0 |

## 适配优先项

- 优先同步设备无关的接口与观测：vLLM 流式 derender #63103、Rust stateless Responses #63902、render duration metric #60213；均尚未进入当日 CI 配套提交。
- 优先评估 NPU 路线：SGLang #40825 Kimi-K3 DCP/compact 通信，以及 #46921 950 ModelSlim MLA FP8 KVCache。Ascend 有相关 DCP/FP8 基础，但模型组合、量化 recipe 与生命周期仍需验证。
- 推测解码重点是 MRV2 suffix #60339、Mamba Triton ReplaySSM #65033 和 XPress estimator #65175。Ascend V1 suffix、KDA RecoverSSM 与这些新增 MRV2 能力不能互相替代证明。
- 缓存机会包括 Mooncake selective lease #63420、lookahead block hash #64096 与 UMBP standalone #61795；前两项适合接口适配，UMBP 仍需重做 HIP IPC 数据面。
- DeepSeek-V4.1 LoRA #57245 与 image metadata-only EPD #62802 值得跟踪；前者需对接 Ascend 自定义层，后者需核对 llm_grid 与 encoder cache 元数据。
- 专用分支单独跟进：#65291 无 trainer 权重更新工具依赖 CUDA/NCCL；#65289 稀疏 indexer 输出/回放需接入 NPU kernel hook，均不能视作 main 已提供。

## 特性与 Ascend 评估

### Token-in/token-out 流式 derender · [vllm-project/vllm#63103](https://github.com/vllm-project/vllm/pull/63103)

stream=true 可直接输出含 reasoning/tool_calls 的 chat delta，并支持 n>1。

**未发现支持 · 随上游版本接入 · 静态分析**。配套 vLLM 的协议及 serving 尚未包含此增量。主要在 Python 前端，升级后可复用 Ascend engine 输出。

- 依赖或阻塞。依赖 #63148 的解析前置；解析器、取消及隐藏 reasoning 规则需一致。
- 下一步。用同一 NPU 模型对比 coupled chat 与 derender 流的文本、工具调用和 logprobs。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/63103/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/7ff608a03c8682aac2e2ec393580afeda2af5d38/vllm/entrypoints/scale_out/token_in_token_out/protocol.py>)、[配套 vLLM：vllm/entrypoints/scale_out/token_in_token_out](<https://github.com/vllm-project/vllm/tree/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/entrypoints/scale_out/token_in_token_out>)、[配套 vLLM：vllm/renderers/online_derenderer.py](<https://github.com/vllm-project/vllm/blob/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/renderers/online_derenderer.py>)

### AMD MiniMax DSpark7 NVFP4 indexer CP · [vllm-project/vllm#64448](https://github.com/vllm-project/vllm/pull/64448)

TP4 indexer CP 可处理每请求八行的 DSpark7。

**未发现支持 · 目标基线不可用 · 静态分析**。依赖 gfx950 的 NVFP4 scorer、共享接收 buffer 和 AMD kernel。Ascend 的 MiniMax 专用部署不能证明该格式与并行组合等价。

- 依赖或阻塞。NVFP4 页格式及 AMD CP kernel 无 NPU 直接实现。
- 下一步。以 NPU 支持的量化模型验证 DSpark7，再评估八行拆分及全局 top-k 的等价实现。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/64448/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/eff37e8e242022766115aa9b2944a1b00d6beb31/vllm/models/minimax_m3/amd/indexer_msa.py>)、[当日 Ascend：docs/source/tutorials/models/MiniMax-M3.1-Flash.md](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/docs/source/tutorials/models/MiniMax-M3.1-Flash.md>)

### gfx942 MiniMax FP8 indexer cache · [vllm-project/vllm#62270](https://github.com/vllm-project/vllm/pull/62270)

gfx942 可启用 FP8 indexer KV，与 MTP draft 路径兼容。

**未发现支持 · 较大改造 · 静态分析**。上游增加的是 ROCm FP8 量化读写及 dtype 选择；Ascend 需要自身 indexer cache 格式、量化 scale 和 attention kernel 对接。

- 依赖或阻塞。gfx942 FP8 最大值、页布局与 NPU 量化算子不同。
- 下一步。对目标 MiniMax indexer 比较 BF16 与 NPU FP8 cache 的 top-k、精度和容量。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/62270/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/901f26dfcd7a73283c79f34787debceac9b1a688/vllm/models/minimax_m3/amd/mtp.py>)、[当日 Ascend：vllm_ascend/attention/indexer.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/attention/indexer.py>)、[当日 Ascend：docs/source/tutorials/models/MiniMax-M3.1-Flash.md](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/docs/source/tutorials/models/MiniMax-M3.1-Flash.md>)

### NVFP4 KV head 连续页的 NIXL TP 重分片 · [vllm-project/vllm#64475](https://github.com/vllm-project/vllm/pull/64475)

MiniMax-M3.1 P/D 可以在不同 TP 间传输按 head 连续的 NVFP4 KV 页。

**未发现支持 · 较大改造 · 静态分析**。配套 vLLM 未含 kv_head_major_slots 增量。Ascend 使用自己的 P/D connector 和 NPU 量化布局，需要重新定义每 head byte slice。

- 依赖或阻塞。依赖 NVFP4 head-major 页及 NIXL 传输注册；不能用已有 BF16 P/D 代替证明。
- 下一步。用两种 TP 比较逐 head 传输后的 KV 字节及生成输出。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/64475/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/ca66f0906ffa7a9ffcbddcaa5f6ab919332a3bcb/vllm/distributed/kv_transfer/kv_connector/v1/nixl/base_worker.py>)、[配套 vLLM：vllm/v1/kv_cache_interface.py](<https://github.com/vllm-project/vllm/blob/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/v1/kv_cache_interface.py>)、[当日 Ascend：vllm_ascend/distributed/kv_transfer/kv_p2p](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/distributed/kv_transfer/kv_p2p>)

### 服务端强制 watermark 请求标志 · [vllm-project/vllm#62966](https://github.com/vllm-project/vllm/pull/62966)

服务端可覆盖客户端 watermarking=False。

**未发现支持 · 小范围适配 · 静态分析**。入场配置逻辑较通用，但当日 Ascend 采样路径没有查到该请求标志的完整水印执行链。仅覆盖标志不保证 NPU 输出带水印。

- 依赖或阻塞。还需 NPU sampler 水印逻辑；greedy 和 trace replay 本身仍不加水印。
- 下一步。让客户端显式 opt-out，核对 engine 标志、实际采样及水印检测结果。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/62966/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/4c45411134e204346c8b0c8d8aafeafb9d8e7aae/vllm/config/vllm.py>)、[配套 vLLM：vllm/config/watermarking.py](<https://github.com/vllm-project/vllm/blob/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/config/watermarking.py>)、[当日 Ascend：vllm_ascend/worker/v2](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/worker/v2>)

### Mooncake Store selective lease · [vllm-project/vllm#63420](https://github.com/vllm-project/vllm/pull/63420)

查询时仅续租实际加载的 prefix key，避免无用状态长期保热。

**未发现支持 · 小范围适配 · 静态分析**。配套 vLLM 尚无此可选实现。Ascend 主要使用自身 KV pool/AscendStore/Mooncake 路径，需先确认部署选用上游 StoreConnector 还是插件 connector。

- 依赖或阻塞。Mooncake batch_probe_key API 及 lease/eviction 语义，SWA/SSM tail key 规则。
- 下一步。在容量受限的 store 中比较实际加载集合、续租集合和 prefix hit 率。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/63420/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/f1fd044b7000d40ced65b901224addcb07dc25d7/vllm/distributed/kv_transfer/kv_connector/v1/mooncake/store/data.py>)、[配套 vLLM：vllm/distributed/kv_transfer/kv_connector/v1/mooncake](<https://github.com/vllm-project/vllm/tree/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/distributed/kv_transfer/kv_connector/v1/mooncake>)、[当日 Ascend：vllm_ascend/distributed/kv_transfer/kv_pool](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/distributed/kv_transfer/kv_pool>)

### MRV2 GPU suffix 推测解码 · [vllm-project/vllm#60339](https://github.com/vllm-project/vllm/pull/60339)

MRV2 在设备 corpus 中匹配当前及历史请求后缀，生成 draft token。

**部分支持 · 较大改造 · 静态分析**。Ascend V1 已有 AscendSuffixDecodingProposer；V2 init_speculator 未注册 suffix。新增 GPU corpus 不能由 V1 CPU/Arctic 路径直接替代。

- 依赖或阻塞。NPU corpus matcher、请求历史更新顺序、图捕获和动态 draft 长度。
- 下一步。用重复内容请求对比 V1 suffix 与适配后 V2 的 draft、接受率及 logits。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/60339/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/190df0b90007eead441d97d3abf6270f84f2c63e/vllm/config/speculative.py>)、[当日 Ascend：vllm_ascend/worker/v1/spec_decode/suffix_proposer.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/worker/v1/spec_decode/suffix_proposer.py>)、[当日 Ascend：vllm_ascend/worker/v2/spec_decode/__init__.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/worker/v2/spec_decode/__init__.py>)

### UMBP node-local standalone server · [vllm-project/vllm#61795](https://github.com/vllm-project/vllm/pull/61795)

多个 engine/DP rank 共享 node-local DRAM pool 并隔离 model namespace。

**未发现支持 · 较大改造 · 静态分析**。新增 Unix socket 控制服务，但 KV 数据仍通过 HIP IPC 搬移；当日 Ascend KV pool 不等于该共享 server 协议。

- 依赖或阻塞。需 NPU IPC/RDMA 数据面、pool ownership、故障和关闭语义。
- 下一步。两个 NPU engine 共享一池，测试跨进程命中、配置隔离及 server 失联。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/61795/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/32d6ddea18b1a1773875f7305e392605a03cc2f3/vllm/distributed/kv_transfer/kv_connector/v1/umbp/data.py>)、[配套 vLLM：vllm/distributed/kv_transfer/kv_connector/v1/umbp](<https://github.com/vllm-project/vllm/tree/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/distributed/kv_transfer/kv_connector/v1/umbp>)、[当日 Ascend：vllm_ascend/distributed/kv_transfer/kv_pool](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/distributed/kv_transfer/kv_pool>)

### FlashMLA sparse BF16 KV 的 DCP · [vllm-project/vllm#61609](https://github.com/vllm-project/vllm/pull/61609)

允许 BF16 sparse KV 在 FlashMLA 下进行 DCP decode 及 LSE 合并。

**部分支持 · 已有等价能力 · 静态分析**。Ascend 已有稀疏 attention/context-parallel 路径，使用 NPU SFA/DSA kernel。该 PR 解除的是 CUDA FlashMLA 后端限制，不能直接改善 NPU。

- 依赖或阻塞。需按具体模型确认 BF16 KV 与 DCP/PCP 组合；CP prefill 约束仍存在。
- 下一步。在目标 DSA 模型比较 DCP1/2 的 logits、LSE 和每 rank KV。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/61609/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/bca1bc651624748313f9f9bfd3ef400e5f1061c0/vllm/v1/attention/backends/mla/flashmla_sparse.py>)、[当日 Ascend：vllm_ascend/attention/context_parallel/sfa_cp.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/attention/context_parallel/sfa_cp.py>)、[当日 Ascend：vllm_ascend/attention/context_parallel/dsa_cp.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/attention/context_parallel/dsa_cp.py>)

### SM110 CuteDSL GDN prefill · [vllm-project/vllm#65050](https://github.com/vllm-project/vllm/pull/65050)

CUDA13/SM110 上开放 head_k_dim=128 的 CuteDSL GDN prefill。

**未发现支持 · 目标基线不可用 · 静态分析**。SM110/CuteDSL kernel 与 NVIDIA 调度条件专用；Ascend 的 GDN 使用独立 NPU 算子。

- 依赖或阻塞。NPU 不执行 CUDA/CuteDSL kernel；需要遵循自身 GDN shape 范围。
- 下一步。以 NPU 现有 GDN 路径验证相同模型输入，单独评测适合 NPU 的融合。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/65050/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/4fe358738bd00a5d2b0363af00c03173de15d170/vllm/model_executor/layers/mamba/gdn/qwen_gdn_linear_attn.py>)、[当日 Ascend：vllm_ascend/ops](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/ops>)

### 无 trainer 权重更新和源码快照工具 · [vllm-project/vllm#65291](https://github.com/vllm-project/vllm/pull/65291)

可推送 HF checkpoint、验证更新结果并记录实验源码快照。

**未发现支持 · 较大改造 · 静态分析**。只合入 vllm-state-transition-verifier 分支。源码快照部分可复用；权重 publisher 依赖 CUDA staging 与 NCCL，需接入 NPU/HCCL 或已有更新 backend。

- 依赖或阻塞。专用分支尚非 main；训练与推理的 tensor manifest、名称及更新事务需对齐。
- 下一步。先检查源码快照功能，再用小模型验证一次 NPU 权重更新的 rank 完整性及输出变化。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/65291/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/d8171698b53598972710f4cf945984f2e02171c4/tools/state_transition_verifier/README.md>)、[当日 Ascend：vllm_ascend/worker/worker.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/worker/worker.py>)

### KV connector lookahead block hash · [vllm-project/vllm#64096](https://github.com/vllm-project/vllm/pull/64096)

connector 可声明是否支持包含块后续 token 的 hash，服务推测 cache 复用。

**未发现支持 · 小范围适配 · 静态分析**。配套 vLLM 尚无该 connector capability 接口。Ascend 插件 connector 需同步声明并核对缓存 key 两端一致。

- 依赖或阻塞。旧 cache key 不兼容、新旧 engine 混用、部分块与推测 token。
- 下一步。对相同块但不同 lookahead 的请求验证不误命中，并覆盖 MultiConnector。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/64096/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/75be1384286d6f4c5ca3ad493bc9390159d93f5b/vllm/config/vllm.py>)、[配套 vLLM：vllm/distributed/kv_transfer/kv_connector/v1/base.py](<https://github.com/vllm-project/vllm/blob/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/distributed/kv_transfer/kv_connector/v1/base.py>)、[当日 Ascend：vllm_ascend/distributed/kv_transfer](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/distributed/kv_transfer>)

### ModelOpt CSF 压缩 NVFP4 scales · [vllm-project/vllm#64312](https://github.com/vllm-project/vllm/pull/64312)

加载 csf 与 csf_32x2_v1 编码的 MoE scale streams。

**未发现支持 · 较大改造 · 静态分析**。loader 中的解码思路可复用，但目标 Ascend quantization 没有查到 CSF/NVFP4 专用消费链；现有 ModelOpt MXFP8 是不同格式。

- 依赖或阻塞。需先恢复 E4M3 scale，再决定 NPU 权重转换及对应 MoE kernel。
- 下一步。离线比较 CSF 解码后的 scale，再对转换后的同层 NPU 输出做精度检查。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/64312/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/608365b0f2a509678d9c1d1d61dcc6e101c5a009/vllm/model_executor/layers/quantization/modelopt.py>)、[当日 Ascend：vllm_ascend/quantization/configs/modelopt_mxfp8_config.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/quantization/configs/modelopt_mxfp8_config.py>)、[当日 Ascend：vllm_ascend/quantization](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/quantization>)

### Gemma3 设备端图像归一化 · [vllm-project/vllm#64487](https://github.com/vllm-project/vllm/pull/64487)

Gemma3 支持 mm_device_do_normalize 和 BCHW 图像输入。

**未发现支持 · 随上游版本接入 · 静态分析**。配套 Gemma3 未接通该字段。配套 FusedMMInputNorm.forward_oot 已可回退原生 PyTorch，升级后具备低成本 NPU 验证入口。

- 依赖或阻塞。新增 BCHW layout、像素 uint8/浮点及图像 processor 参数需配套升级。
- 下一步。用固定图片比较 CPU processor 与 NPU normalize 的 pixel_values 和模型 logits。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/64487/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/1eec157dcd1d08f993cf8ab6a1f14438e21213a4/vllm/model_executor/layers/fusion/mm_input_norm.py>)、[配套 vLLM：vllm/model_executor/models/gemma3_mm.py](<https://github.com/vllm-project/vllm/blob/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/model_executor/models/gemma3_mm.py>)、[配套 vLLM：vllm/model_executor/layers/fusion/mm_input_norm.py](<https://github.com/vllm-project/vllm/blob/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/model_executor/layers/fusion/mm_input_norm.py>)

### DeepSeek-V4.1 metadata-only image EPD · [vllm-project/vllm#62802](https://github.com/vllm-project/vllm/pull/62802)

P/D 仅消费 image grid 和 encoder embedding 引用，减少重复图片预处理。

**部分支持 · 小范围适配 · 静态分析**。Ascend 已有 DeepSeek-V4.1 模型及 EC/EPD 管理模块；新 llm_grid 元数据和 embedding-ref 输入尚未进入配套 vLLM。

- 依赖或阻塞。需核对 Ascend 模型 override 的占位符、vision token 顺序及 EC connector metadata。
- 下一步。同图分别走 raw image 与 metadata-only EPD，比较 token span、embedding 和输出。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/62802/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/67791dd94d95c55060a351eebb46e29387891d5d/vllm/models/deepseek_v41/amd/vl_model.py>)、[当日 Ascend：vllm_ascend/models](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/models>)、[当日 Ascend：vllm_ascend/ec_manager](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/ec_manager>)、[配套 vLLM：vllm/models/deepseek_v41/common/mm_preprocess.py](<https://github.com/vllm-project/vllm/blob/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/models/deepseek_v41/common/mm_preprocess.py>)

### TRTLLM MoE Step5 SwiGLU · [vllm-project/vllm#65152](https://github.com/vllm-project/vllm/pull/65152)

TRTLLM BF16/NVFP4 backend 可消费 Step5 clamp 与激活参数。

**未发现支持 · 目标基线不可用 · 静态分析**。实现位于 FlashInfer/TRTLLM 专用专家 kernel。Ascend fused MoE 需核对自身激活公式，不能直接选用该 backend。

- 依赖或阻塞。Step5 权重格式、clamp 默认值及 NPU 融合激活支持。
- 下一步。对 Step5 SwiGLU 参考公式和目标 NPU MoE 中间输出做逐层比较。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/65152/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/18538fef06e0f10010a800e11ec6a3283c8d5624/vllm/model_executor/layers/fused_moe/experts/trtllm_bf16_moe.py>)、[当日 Ascend：vllm_ascend/ops/fused_moe](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/ops/fused_moe>)

### Rust stateless Responses API · [vllm-project/vllm#63902](https://github.com/vllm-project/vllm/pull/63902)

Rust frontend 提供 /v1/responses 流式与非流式输入输出。

**未发现支持 · 随上游版本接入 · 静态分析**。当日配套版本尚无此 endpoint 增量。主要由 Rust chat/text 状态机实现，需升级 Rust 构建并核对 NPU engine 通路。

- 依赖或阻塞。是 stateless API；不得推断支持持久 retrieve/cancel 或完整 stateful 服务。
- 下一步。对文本、工具、推理与错误用例比较 Python Responses 与 Rust NPU 服务的事件序列。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/63902/files>)、[配套 vLLM：vllm/config/model.py](<https://github.com/vllm-project/vllm/blob/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/config/model.py>)、[当日 Ascend：Dockerfile](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/Dockerfile>)

### DeepSeek-V4.1 语言模型 LoRA · [vllm-project/vllm#57245](https://github.com/vllm-project/vllm/pull/57245)

LoRA 覆盖 grouped wo_a、compressor KV score 等语言层。

**部分支持 · 较大改造 · 静态分析**。Ascend 有 LoRA kernel 及 DeepSeek-V4.1 独立模型/attention，实现新增 custom layer 时需对接插件替换后的模块。

- 依赖或阻塞。grouped projection、compressor 与 packed weight 映射，NPU graph/TP/EP 覆盖未知。
- 下一步。从一个 attention 层 adapter 开始，比较 merge 后参考输出及未 merge NPU 输出。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/57245/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/a5d8174ea05f1092d4b20e926ed766a18490ac03/vllm/lora/layers/__init__.py>)、[当日 Ascend：vllm_ascend/lora](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/lora>)、[当日 Ascend：vllm_ascend/attention/dsa_v41.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/attention/dsa_v41.py>)

### XPress 与 Acceptance Estimator · [vllm-project/vllm#65175](https://github.com/vllm-project/vllm/pull/65175)

XPress 返回 refine logits，使接受率估计器参与 draft 策略。

**未发现支持 · 较大改造 · 静态分析**。Ascend V2 的 speculator factory 未发现 XPress 分支；需接入 NPU proposer、refined logits 与估计器状态更新。

- 依赖或阻塞。Jacobi refine kernel、top-C/full-vocab logits 布局及图回放。
- 下一步。验证 draft/logit 行顺序，比较估计接受率与实际接受率。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/65175/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/44e70e086ad6ae6a0726d3d830c9c8eee5db884b/vllm/model_executor/models/qwen3_xpress.py>)、[当日 Ascend：vllm_ascend/worker/v2/spec_decode/__init__.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/worker/v2/spec_decode/__init__.py>)

### MRV2 Triton ReplaySSM · [vllm-project/vllm#65033](https://github.com/vllm-project/vllm/pull/65033)

Mamba ReplaySSM 设备端规划不再依赖 V1 CPU ring origin。

**部分支持 · 较大改造 · 静态分析**。Ascend 已有 KDA RecoverSSM/ReplaySSM，但这是不同模型与状态布局。不能用 GLM/KDA 支持证明上游 Mamba Triton MRV2 已可用。

- 依赖或阻塞。NPU Mamba state ring、slot counter、planner kernel 与 cache group 对齐。
- 下一步。在同一 Mamba 模型上比较启用前后 logprobs，并覆盖 prefix hit、拒绝及 slot reuse。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/65033/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/cf316179921e0470b4f4060899610d0da935aed7/vllm/config/vllm.py>)、[当日 Ascend：vllm_ascend/ops/triton/kda/recoverssm.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/ops/triton/kda/recoverssm.py>)、[当日 Ascend：vllm_ascend/worker/v2](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/worker/v2>)

### 辅助输出 indexer TopK 捕获与回放 · [vllm-project/vllm#65289](https://github.com/vllm-project/vllm/pull/65289)

返回 int32[tokens,sources,topk] 稀疏索引，并支持 SHM/Python/Rust 输出。

**未发现支持 · 较大改造 · 静态分析**。只合入 rl/aux-output；其 diff 同时包含分支追上 main 的变化，能力范围限于 indexer 捕获和回放。Ascend 自有 DSA/SFA kernel 未查到同等输出 hook。

- 依赖或阻塞。需在 NPU indexer 截取原始选择，接通 DBO offset、共享内存生命周期和回放入口。
- 下一步。以两请求、TP2 对比捕获及回放索引和 logits，检查跨请求隔离。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/65289/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/562143ca7468ae161409db1a40b9505b8940fe68/vllm/config/aux_output.py>)、[当日 Ascend：vllm_ascend/attention/indexer.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/attention/indexer.py>)、[当日 Ascend：vllm_ascend/attention/dsa_v41.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/attention/dsa_v41.py>)

### 在线 FP8/NVFP4 Fast Start 权重缓存 · [vllm-project/vllm#63672](https://github.com/vllm-project/vllm/pull/63672)

更多已预处理量化权重可以缓存后跳过重做处理直接重启。

**未发现支持 · 较大改造 · 静态分析**。新增 online FP8/CUTLASS NVFP4 路径不覆盖 Ascend ModelSlim/NPU 权重变换。需要给插件 quant method 建立预处理持久化契约。

- 依赖或阻塞。缓存 key 应覆盖芯片、算子版本、TP/EP 和权重布局；禁止跨环境重用旧 buffer。
- 下一步。相同 NPU checkpoint 冷启/缓存重启比较参数、派生 scale、输出及启动时长。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/63672/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/44965a10974ee417f6f937eee207409462b2a0ab/vllm/model_executor/kernels/linear/scaled_mm/cutlass.py>)、[当日 Ascend：vllm_ascend/quantization](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/quantization>)、[配套 vLLM：vllm/model_executor/model_loader](<https://github.com/vllm-project/vllm/tree/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/model_executor/model_loader>)

### LFM2 ShortConv batch invariance · [vllm-project/vllm#62367](https://github.com/vllm-project/vllm/pull/62367)

LFM2 可启用 batch-invariant 推理，PLE ShortConv 仍拒绝。

**部分支持 · 小范围适配 · 静态分析**。Ascend 有 batch-invariant matmul/attention 支持，但尚未查到 ShortConv NPU backend 的对应声明与模型级验证。

- 依赖或阻塞。NPU causal conv 的窗口与归约顺序，模型注册以及非卷积层都需验证。
- 下一步。对同一 LFM2 prompt 在不同 batch、prefix cache 命中及重排下比较 greedy token/logits。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/62367/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/9226d6e59cd12ddd9a80b7d5ed37b16e186d29c6/vllm/v1/attention/backends/short_conv_attn.py>)、[当日 Ascend：vllm_ascend/batch_invariant.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/batch_invariant.py>)、[配套 vLLM：vllm/v1/attention/backends/short_conv_attn.py](<https://github.com/vllm-project/vllm/blob/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/v1/attention/backends/short_conv_attn.py>)

### 请求渲染耗时 histogram · [vllm-project/vllm#60213](https://github.com/vllm-project/vllm/pull/60213)

按模型和 request_type 观察模板、tokenization 和多模态预处理耗时。

**未发现支持 · 随上游版本接入 · 静态分析**。指标在设备无关的 Python OnlineRenderer 注册并观测；目标配套 vLLM 尚无此新增 metric，属于优先同步项。

- 依赖或阻塞。需同步 lazy 注册以避免启动清理 collector；不代表 GPU/NPU 执行时延。
- 下一步。发一条 chat 与 completion 请求，核对 /metrics 的 count、sum 与标签。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/60213/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/43b8d05710700ed92996b3e604aeddfbf9884544/vllm/renderers/metrics.py>)、[配套 vLLM：vllm/renderers/online_renderer.py](<https://github.com/vllm-project/vllm/blob/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/renderers/online_renderer.py>)

### DeepSeekRecipe 分步转换及会话前缀编码 · [sgl-project/sglang#47810](https://github.com/sgl-project/sglang/pull/47810)

调用方可先 convert 再切分会话，用 encode_conversation 保留 tools/schema/thinking 等配置。

**未发现支持 · 小范围适配 · 静态分析**。新增 SGLang Python API 可以借鉴用于 vLLM 外围渲染；配套 vLLM 的 tokenizer/rendering API 不等价。

- 依赖或阻塞。deepseek-recipe 版本、thinking_mode 与 effort_budget 必须在两步间一致。
- 下一步。对多轮 tool/schema 会话比较完整编码与合法 prefix 编码的 token 前缀。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/47810/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/43878466720e97a5f3d026f7537038d6fafd4086/python/sglang/srt/parser/deepseek_recipe_renderer.py>)、[配套 vLLM：vllm/renderers](<https://github.com/vllm-project/vllm/tree/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/renderers>)、[配套 vLLM：vllm/tokenizers](<https://github.com/vllm-project/vllm/tree/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/tokenizers>)

### Paged Experts 自动驻留容量 · [sgl-project/sglang#47476](https://github.com/sgl-project/sglang/pull/47476)

根据静态显存预算先预留 KV，再自动选择可驻留专家 K。

**未发现支持 · 较大改造 · 静态分析**。查证 Ascend fused MoE、worker 与配套 vLLM offload，未找到相同的单设备 expert paging 自动规划。CPU offload 或 EP 并非该能力。

- 依赖或阻塞。需 NPU pinned memory 搬运、动态 expert 槽、KV 预算及页入 kernel 的配合。
- 下一步。在容量受限 MoE 上检查 K>=top-k、KV 容量承诺、换入次数及 OOM 行为。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/47476/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/8a0edcf799d06bdee8832356d382495e7fb50f22/python/sglang/srt/arg_groups/fields/exec_.py>)、[当日 Ascend：vllm_ascend/ops/fused_moe](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/ops/fused_moe>)、[当日 Ascend：vllm_ascend/worker](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/worker>)

### Kimi-K3 NPU DCP 与 compact 通信 · [sgl-project/sglang#40825](https://github.com/sgl-project/sglang/pull/40825)

target MLA KV 按 page 分片，draft KV 保持复制，decode/verify 使用 compact AllToAll。

**部分支持 · 较大改造 · 静态分析**。Ascend 已有 Kimi-K3 模型、MLA DCP、LSE AllToAll combine 和独立 DSpark；但未证明 Kimi 混合 KDA/MLA、draft 复制及 P/D 布局与本 PR 全部等价。

- 依赖或阻塞。模型 runner metadata、page ownership、BF16/FP16 partial output、FP32 LSE、PP draft entry 配对。
- 下一步。在 Kimi-K3 上比较 DCP1/2/4，覆盖 DSpark、空 query、图回放及 P1到DN 传输。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/40825/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/b8100b74bf4f6563f402c20a1e1af685cbd2246e/python/sglang/srt/arg_groups/model_hook.py>)、[当日 Ascend：vllm_ascend/models/kimi_k3.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/models/kimi_k3.py>)、[当日 Ascend：vllm_ascend/attention/context_parallel/mla_cp.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/attention/context_parallel/mla_cp.py>)、[当日 Ascend：vllm_ascend/ops/triton/dcp/dcp_a2a.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/ops/triton/dcp/dcp_a2a.py>)

### Kimi-K3 W4A16 CuTe DSL SiTU · [sgl-project/sglang#44148](https://github.com/sgl-project/sglang/pull/44148)

CuTe DSL NVFP4 MoE 支持 situ_beta 与 situ_linear_beta 激活。

**部分支持 · 目标基线不可用 · 静态分析**。Ascend Kimi-K3 已有自己的模型及 MoE 激活路径；此项扩展专用于 NVIDIA CuTe DSL NVFP4 后端，不能移植其 kernel。

- 依赖或阻塞。需核对 SiTU 两个 beta 的公式及 NPU 支持的量化格式。
- 下一步。对同一输入比较 Kimi SiTU 参考公式与 NPU fused MoE 输出。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/44148/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/62f9f3f785f889822ab4e78d65de9997d0b58441/python/sglang/srt/layers/moe/moe_runner/flashinfer_cutedsl.py>)、[当日 Ascend：vllm_ascend/models/kimi_k3.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/models/kimi_k3.py>)、[当日 Ascend：vllm_ascend/ops/fused_moe](<https://github.com/vllm-project/vllm-ascend/tree/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/ops/fused_moe>)

### gfx950 deterministic 模式 AITER decode · [sgl-project/sglang#44489](https://github.com/sgl-project/sglang/pull/44489)

gfx950 非 MLA、无推测解码等受限组合可显式选择 AITER decode。

**部分支持 · 已有等价能力 · 静态分析**。Ascend 已有 batch-invariant 模式和专用确定性 attention，提供同类确定性目标。AITER decode 仍是 AMD 专用，不能直接用于 NPU。

- 依赖或阻塞。SGLang 不覆盖 MLA、spec decode、SWA/5D pool；NPU 要按自身矩阵核验。
- 下一步。使用固定 prompt，在不同 batch 与顺序下核对 NPU greedy token 及 logits。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/44489/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/cbfc0932e3be191e8bbb0873cac35c8ceb65313b/python/sglang/srt/arg_groups/overrides.py>)、[当日 Ascend：vllm_ascend/batch_invariant.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/batch_invariant.py>)、[当日 Ascend：vllm_ascend/attention/attention_v1.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/attention/attention_v1.py>)

### 950 NPU ModelSlim MLA 静态 FP8 KVCache · [sgl-project/sglang#46921](https://github.com/sgl-project/sglang/pull/46921)

DeepSeekV3/KimiK3 使用 Q_FP8_DYNAMIC_KV_FP8，接通 MLAProlog、FIA v2 与 FP8 cache。

**部分支持 · 小范围适配 · 静态分析**。当日 Ascend MLA 已有硬件 FP8_ATTENTION 检测、FAKQuant scale 和 FIA v2；但查证 ModelSlim 配置未发现同名 Q_FP8_DYNAMIC_KV_FP8 recipe。MXFP8 C8 是另一种格式。

- 依赖或阻塞。仅支持具备 FP8 attention 的 950 范围；checkpoint scale 命名、latent FP8/RoPE BF16、页 tile32 与图输出 dtype 需转换。
- 下一步。在同型号 950 上验证 scale 加载及 KV layout，比较 BF16/FP8 的精度和 FIA 耗时。SGLang Kimi 精度示例额外叠加 #47811。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/46921/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/99fd01047d67bb249641a8e50282a1a5218afc63/python/sglang/srt/hardware_backend/npu/attention/ascend_backend.py>)、[当日 Ascend：vllm_ascend/attention/mla_v1.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/attention/mla_v1.py>)、[当日 Ascend：vllm_ascend/quantization/methods/kv_cache/kv_c8.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/quantization/methods/kv_cache/kv_c8.py>)、[当日 Ascend：vllm_ascend/quantization/configs/modelslim_config.py](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/vllm_ascend/quantization/configs/modelslim_config.py>)

### Rust router MiniMax-M3/M3.1 渲染 · [sgl-project/sglang#47119](https://github.com/sgl-project/sglang/pull/47119)

通过 sglang-processor 识别模型及 checkpoint Jinja template，构建 MiniMax 请求。

**部分支持 · 小范围适配 · 静态分析**。目标 Ascend 有 MiniMax-M3.1 专用镜像指南，但该指南明确源代码安装支持尚未合入。Rust router/template adapter 是另一项前端能力。

- 依赖或阻塞。模板、bool truthiness、tool/message dump、content-format 自动判断需与 vLLM tokenizer 一致。
- 下一步。固定同一 tokenizer/template 比较 SGLang Rust、Python 与 vLLM 渲染 token IDs。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/47119/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/4387a94cf218ba870474d7a2a40a632bc4975798/rust/sglang-processor/src/render/models/minimax_m3.rs>)、[当日 Ascend：docs/source/tutorials/models/MiniMax-M3.1-Flash.md](<https://github.com/vllm-project/vllm-ascend/blob/1bf75989c152c353ae0254b3e2aefa717d74f982/docs/source/tutorials/models/MiniMax-M3.1-Flash.md>)、[配套 vLLM：vllm/renderers](<https://github.com/vllm-project/vllm/tree/24420b7a341af37a9bc3186e6fc6062512e0aa58/vllm/renderers>)


### 特性 PR 适配分级汇总

以下按本报告的历史 Ascend 基线评估，每个特性 PR 一行。分级来自本节证据的静态分析，不代表目标环境实测；混合 PR 按接通完整能力所需的最高难度归级，单独可复用的部分在表中说明。

“无需适配”表示已有同类能力可复用，仍须核对模型、芯片、镜像和配置；“低难度”主要涉及上游版本同步、配置及设备无关接口；“中难度”涉及局部接口、元数据、权重格式或已有 NPU 路径的对接；“高难度”涉及算子、执行器、分布式通信、内存生命周期或缺失模型/管线的较大改造。“无法适配（原实现）”限于绑定其他设备后端的原实现，同类能力可另行设计 NPU 方案；缺少模型或管线不能单独作为无法适配的依据。“待复核”表示现有证据不足以判断难度。低难度项仍需升级或回移，不能视为报告日基线已支持。

| 特性 PR | 特性 | 适配等级 | 主要依据与边界 |
| --- | --- | --- | --- |
| [vllm-project/vllm#61609](https://github.com/vllm-project/vllm/pull/61609) | FlashMLA sparse BF16 KV 的 DCP | 无需适配 | 复用 Ascend SFA/DSA context-parallel 能力；仅指已有 NPU 路径，具体模型的 BF16 KV、DCP/PCP 组合仍需核验。 |
| [sgl-project/sglang#44489](https://github.com/sgl-project/sglang/pull/44489) | gfx950 deterministic 模式 AITER decode | 无需适配 | 确定性目标可复用 Ascend batch-invariant attention；不移植 AITER，覆盖范围按 NPU 模型和配置验证。 |
| [vllm-project/vllm#63103](https://github.com/vllm-project/vllm/pull/63103) | Token-in/token-out 流式 derender | 低难度 | 同步 Python 前端与解析前置 #63148，主要验证工具、推理、取消及流式输出一致性。 |
| [vllm-project/vllm#64487](https://github.com/vllm-project/vllm/pull/64487) | Gemma3 设备端图像归一化 | 低难度 | 同步 Gemma3/BCHW 输入接入，可利用已有 forward_oot 原生 PyTorch 回退；需验证像素及 logits 精度。 |
| [vllm-project/vllm#63902](https://github.com/vllm-project/vllm/pull/63902) | Rust stateless Responses API | 低难度 | 同步 Rust 前端和构建，验证 NPU engine 事件通路；不包含完整 stateful Responses 服务。 |
| [vllm-project/vllm#60213](https://github.com/vllm-project/vllm/pull/60213) | 请求渲染耗时 histogram | 低难度 | 同步设备无关 OnlineRenderer 指标及 lazy 注册，核对 /metrics 标签与计数。 |
| [vllm-project/vllm#63420](https://github.com/vllm-project/vllm/pull/63420) | Mooncake Store selective lease | 中难度 | 对接 batch_probe_key、实际 load 集合与租约语义；先确认采用上游 StoreConnector 还是 Ascend 自有 connector。 |
| [vllm-project/vllm#64096](https://github.com/vllm-project/vllm/pull/64096) | KV connector lookahead block hash | 中难度 | 插件 connector 需同步 capability 接口及两端 hash 规则，验证旧缓存、部分块与 MultiConnector。 |
| [vllm-project/vllm#62802](https://github.com/vllm-project/vllm/pull/62802) | DeepSeek-V4.1 metadata-only image EPD | 中难度 | 对接 llm_grid、embedding 引用、模型占位符与 EC 元数据，复用已有模型及 EPD 基础。 |
| [vllm-project/vllm#62367](https://github.com/vllm-project/vllm/pull/62367) | LFM2 ShortConv batch invariance | 中难度 | 在已有确定性基础上核对 ShortConv 后端声明、卷积窗口及模型级行为；若 NPU 卷积不满足确定性，则需重新评估成本。 |
| [sgl-project/sglang#47810](https://github.com/sgl-project/sglang/pull/47810) | DeepSeekRecipe 分步转换及会话前缀编码 | 中难度 | 将分步渲染接口映射到 vLLM，保持 tools、schema、thinking_mode 与 effort_budget 一致。 |
| [sgl-project/sglang#46921](https://github.com/sgl-project/sglang/pull/46921) | 950 NPU ModelSlim MLA 静态 FP8 KVCache | 中难度 | 复用已有 FP8 MLA/FIA v2，补齐 recipe、scale、latent/RoPE 混合 dtype 与 tile 布局；限支持 FP8 attention 的 950 硬件。 |
| [sgl-project/sglang#47119](https://github.com/sgl-project/sglang/pull/47119) | Rust router MiniMax-M3/M3.1 渲染 | 中难度 | 对齐 Rust/Python 模板与 tokenizer 语义；前端适配不解除 MiniMax 当日源码安装及专用镜像限制。 |
| [vllm-project/vllm#62270](https://github.com/vllm-project/vllm/pull/62270) | gfx942 MiniMax FP8 indexer cache | 高难度 | 需要匹配 NPU indexer 量化、scale、cache 布局及 attention kernel，不能直接复用 ROCm 实现。 |
| [vllm-project/vllm#64475](https://github.com/vllm-project/vllm/pull/64475) | NVFP4 KV head 连续页的 NIXL TP 重分片 | 高难度 | 需重新设计 NPU 页格式、按 head 的字节切分及 P/D 传输注册，已有 BF16 P/D 不足以覆盖。 |
| [vllm-project/vllm#62966](https://github.com/vllm-project/vllm/pull/62966) | 服务端强制 watermark 请求标志 | 高难度 | 请求标志覆盖本身改动小，但完整能力还缺少已核实的 NPU sampler 水印链路；本行按端到端生效评估。 |
| [vllm-project/vllm#60339](https://github.com/vllm-project/vllm/pull/60339) | MRV2 GPU suffix 推测解码 | 高难度 | Ascend 仅核实 V1 suffix；需补 V2 corpus matcher、历史更新、动态 draft 与图捕获。 |
| [vllm-project/vllm#61795](https://github.com/vllm-project/vllm/pull/61795) | UMBP node-local standalone server | 高难度 | 控制服务之外还需替换 HIP IPC 数据面，并对接跨进程 pool ownership、故障与关闭协议。 |
| [vllm-project/vllm#65291](https://github.com/vllm-project/vllm/pull/65291) | 无 trainer 权重更新和源码快照工具 | 高难度 | 源码快照可单独复用，完整权重更新仍需替换 CUDA/NCCL、对齐 manifest 和事务；仅合入专用分支。 |
| [vllm-project/vllm#64312](https://github.com/vllm-project/vllm/pull/64312) | ModelOpt CSF 压缩 NVFP4 scales | 高难度 | 解码后仍需 NPU 权重格式转换与 MoE 消费链，现有 ModelOpt MXFP8 不能直接覆盖。 |
| [vllm-project/vllm#57245](https://github.com/vllm-project/vllm/pull/57245) | DeepSeek-V4.1 语言模型 LoRA | 高难度 | 对接 Ascend 自定义 grouped projection、compressor、LoRA kernel 与图执行，并覆盖 TP/EP。 |
| [vllm-project/vllm#65175](https://github.com/vllm-project/vllm/pull/65175) | XPress 与 Acceptance Estimator | 高难度 | 需新增 NPU speculator 接入、Jacobi refine、logits 布局和估计器状态更新。 |
| [vllm-project/vllm#65033](https://github.com/vllm-project/vllm/pull/65033) | MRV2 Triton ReplaySSM | 高难度 | 需适配 Mamba ring state、planner 与 cache group；已有 KDA RecoverSSM 不等价。 |
| [vllm-project/vllm#65289](https://github.com/vllm-project/vllm/pull/65289) | 辅助输出 indexer TopK 捕获与回放 | 高难度 | 需增加 NPU indexer hook、DBO offset、共享内存和回放链路；仅合入 rl/aux-output。 |
| [vllm-project/vllm#63672](https://github.com/vllm-project/vllm/pull/63672) | 在线 FP8/NVFP4 Fast Start 权重缓存 | 高难度 | 为 NPU quant method 建立预处理持久化与恢复契约，缓存须匹配芯片、算子、TP/EP 和布局。 |
| [sgl-project/sglang#47476](https://github.com/sgl-project/sglang/pull/47476) | Paged Experts 自动驻留容量 | 高难度 | 需补齐动态 expert paging、NPU 搬运与槽管理，再与 KV 预算联动；现有 CPU offload/EP 不等价。 |
| [sgl-project/sglang#40825](https://github.com/sgl-project/sglang/pull/40825) | Kimi-K3 NPU DCP 与 compact 通信 | 高难度 | 跨框架对齐混合 MLA/KDA、target 分片、draft 复制、LSE 归并、图回放及 P/D 生命周期。 |
| [vllm-project/vllm#64448](https://github.com/vllm-project/vllm/pull/64448) | AMD MiniMax DSpark7 NVFP4 indexer CP | 无法适配（原实现） | 原路径绑定 gfx950 NVFP4 scorer 与 AMD CP kernel；同类能力需另做 NPU 量化、索引和通信方案。 |
| [vllm-project/vllm#65050](https://github.com/vllm-project/vllm/pull/65050) | SM110 CuteDSL GDN prefill | 无法适配（原实现） | SM110/CUDA13/CuteDSL 专用 kernel 不能在 NPU 执行；NPU 应采用自身 GDN 路径。 |
| [vllm-project/vllm#65152](https://github.com/vllm-project/vllm/pull/65152) | TRTLLM MoE Step5 SwiGLU | 无法适配（原实现） | FlashInfer/TRTLLM BF16/NVFP4 backend 不可用于 NPU；另行对接 NPU MoE 激活与 clamp 公式。 |
| [sgl-project/sglang#44148](https://github.com/sgl-project/sglang/pull/44148) | Kimi-K3 W4A16 CuTe DSL SiTU | 无法适配（原实现） | 原 CuTe DSL NVFP4 backend 不可用于 NPU；可参考 SiTU 参数语义验证 Ascend 既有 Kimi 激活路径。 |

共 **31 个特性 PR**：无需适配 **2** 个、低难度 **4** 个、中难度 **7** 个、高难度 **14** 个、无法适配（原实现） **4** 个、待复核 **0** 个。

## 性能增强

| PR | 分类 | 理由 |
| --- | --- | --- |
| [vllm-project/vllm#60102](https://github.com/vllm-project/vllm/pull/60102) | 性能增强 | gfx942 大批次稀疏 MLA prefill 选择 AITER pa_prefill_sparse，替换已有正确路径。 |
| [vllm-project/vllm#64815](https://github.com/vllm-project/vllm/pull/64815) | 性能增强 | torch._scaled_mm MXFP8 kernel 接收既有量化激活以保留 DeepSeek-V4.1 融合。 |
| [vllm-project/vllm#61680](https://github.com/vllm-project/vllm/pull/61680) | 性能增强 | 把 HiSparse host KV backing region 拆为多个 shm 文件并行预触页，减少启动成本。 |
| [vllm-project/vllm#61641](https://github.com/vllm-project/vllm/pull/61641) | 性能增强 | FP8 量化 kernel 使用双值 cvt 转换，保持既有量化范围和接口。 |
| [vllm-project/vllm#62632](https://github.com/vllm-project/vllm/pull/62632) | 性能增强 | 大 eager step 单独复制并补零 Q，减少 DeepSeek-V4.1 mega-attention 的融合负担。 |
| [vllm-project/vllm#65178](https://github.com/vllm-project/vllm/pull/65178) | 性能增强 | DCP top-k 直接读取 rank-major gather，消除重排副本。 |
| [vllm-project/vllm#64417](https://github.com/vllm-project/vllm/pull/64417) | 性能增强 | FlashInfer dense GEMM 的 eager 路径绕过 custom-op dispatch，减少 CPU 调度开销。 |
| [vllm-project/vllm#61435](https://github.com/vllm-project/vllm/pull/61435) | 性能增强 | Kimi-K3 MI355X specialized decode 使用 FlyDSL K1/K2 与 MLA 融合 kernel，加速既有模型路径。 |
| [vllm-project/vllm#63076](https://github.com/vllm-project/vllm/pull/63076) | 性能增强 | MoE 退化分组路由在图捕获时选择 Triton sigmoid+bias top-k，加速既有路由。 |
| [vllm-project/vllm#56996](https://github.com/vllm-project/vllm/pull/56996) | 性能增强 | Triton attention metadata 从实际 KV spec 读取 head geometry，避免重复模型级推导。 |
| [vllm-project/vllm#64442](https://github.com/vllm-project/vllm/pull/64442) | 性能增强 | NVIDIA DSpark 以 inverse CDF 融合 Markov sampling loop，加速既有采样方式。 |
| [vllm-project/vllm#58868](https://github.com/vllm-project/vllm/pull/58868) | 性能增强 | 集成 GPU 权重复制前预触 mmap 页面，减少 H2D 期间的缺页开销。 |
| [vllm-project/vllm#65030](https://github.com/vllm-project/vllm/pull/65030) | 性能增强 | DeepSeek-V4/V4.1 Vision 将同次调用的图片 packed 执行，减少 ViT/aligner 调用。 |
| [vllm-project/vllm#57474](https://github.com/vllm-project/vllm/pull/57474) | 性能增强 | 异步 lookup 按完成的 request group 立即发布，降低被慢请求阻塞的等待。 |
| [sgl-project/sglang#46325](https://github.com/sgl-project/sglang/pull/46325) | 性能增强 | AMD deterministic all-reduce 大输入改用固定求和次序的两阶段实现，维持确定性契约。 |
| [sgl-project/sglang#47949](https://github.com/sgl-project/sglang/pull/47949) | 性能增强 | DeepSeek-V4.1 小 batch mHC post-combine-norm 将行拆至 CTA cluster，优化已有 decode。 |
| [sgl-project/sglang#47731](https://github.com/sgl-project/sglang/pull/47731) | 性能增强 | 轻量模块延迟 HF patch、模型配置及 scheduler 导入，降低 import 开销。 |
| [sgl-project/sglang#47976](https://github.com/sgl-project/sglang/pull/47976) | 性能增强 | DeepGEMM Mega MoE 按 locality domain 布置权重，减少跨域读取。 |
| [sgl-project/sglang#47292](https://github.com/sgl-project/sglang/pull/47292) | 性能增强 | SM120 SANA-Video 融合 depthwise conv 与 GLU，保持既有模型和舍入契约。 |
| [sgl-project/sglang#47993](https://github.com/sgl-project/sglang/pull/47993) | 性能增强 | Qwen3 MRoPE decode 复用 table QK-norm/RoPE kernel，优化已有 MRoPE 模型。 |
| [sgl-project/sglang#46327](https://github.com/sgl-project/sglang/pull/46327) | 性能增强 | gfx115x unquantized linear/lm_head 权重增加行 padding，减少 cache aliasing。 |
| [sgl-project/sglang#48087](https://github.com/sgl-project/sglang/pull/48087) | 性能增强 | 分离 Req 类型并延迟 tokenizer/detokenizer 导入，降低轻量入口开销。 |
| [sgl-project/sglang#47064](https://github.com/sgl-project/sglang/pull/47064) | 性能增强 | gfx950 Kimi-K3 TP8 小 batch KDA recurrent 使用较窄 tile，提高现有 kernel 利用率。 |
| [sgl-project/sglang#47641](https://github.com/sgl-project/sglang/pull/47641) | 性能增强 | CUDA MoE router 使用每 token 一 warp 加速现有 sigmoid/sqrtsoftplus/softmax 路由。 |

## 排除与待复核

| PR | 分类 | 理由 |
| --- | --- | --- |
| [vllm-project/vllm#65083](https://github.com/vllm-project/vllm/pull/65083) | 修复 | CustomDataset 读取 JSONL 时显式保留 prompt 字符串，避免把 00123 等误转成数字。 |
| [vllm-project/vllm#64734](https://github.com/vllm-project/vllm/pull/64734) | 维护 | MI355 DeepSeek-V3.2 GSM8K CI 将启动等待从 1200 秒调为 1800 秒。 |
| [vllm-project/vllm#64759](https://github.com/vllm-project/vllm/pull/64759) | 修复 | 更新 FlashKDA/FlashMLA 固定提交以修复既有 Kimi-K3 路径的 NaN。 |
| [vllm-project/vllm#64984](https://github.com/vllm-project/vllm/pull/64984) | 修复 | Qwen3-VL encoder 图回放分别填充 FlashInfer cu_seqlens 两半，恢复偏移对齐。 |
| [vllm-project/vllm#65184](https://github.com/vllm-project/vllm/pull/65184) | 维护 | AMD MoRI EPv2 kernel 测试复用生产可用性门禁，未增加运行后端。 |
| [vllm-project/vllm#62560](https://github.com/vllm-project/vllm/pull/62560) | 修复 | MRV2 图捕获后预热最大采样 buffer，修复负载增大时持续增长的内存保留。 |
| [vllm-project/vllm#63302](https://github.com/vllm-project/vllm/pull/63302) | 修复 | abort_requests 验证 JSON 与 request_ids 类型，恢复参数错误的正确返回。 |
| [vllm-project/vllm#64819](https://github.com/vllm-project/vllm/pull/64819) | 修复 | P2P peer 注册失败时发送断连并记录 registration fault，避免重连误用旧 session。 |
| [vllm-project/vllm#64589](https://github.com/vllm-project/vllm/pull/64589) | 维护 | 新增 DeepSeek-V4.1-Flash MI325X AgentX 配方，未新增模型实现。 |
| [vllm-project/vllm#62716](https://github.com/vllm-project/vllm/pull/62716) | 维护 | 用统一 variant 列表生成 ROCm paged attention 编译实例，优化构建组织。 |
| [vllm-project/vllm#65118](https://github.com/vllm-project/vllm/pull/65118) | 修复 | MistralTokenizer 在 Responses/legacy parser 中保留 skip_special_tokens 的既有语义。 |
| [vllm-project/vllm#64300](https://github.com/vllm-project/vllm/pull/64300) | 修复 | 结束请求的 P2P load 不再向 failed ID 集合追加不可回收条目。 |
| [vllm-project/vllm#63988](https://github.com/vllm-project/vllm/pull/63988) | 修复 | cache reset 前结算尚未被 fetch 的 P2P store，清理未绑定 store 并 drain session。 |
| [vllm-project/vllm#64444](https://github.com/vllm-project/vllm/pull/64444) | 修复 | 成功 store 发布到异步 lookup 状态并覆盖过期 probe，防止刚存入的 key 被判 miss。 |
| [vllm-project/vllm#65162](https://github.com/vllm-project/vllm/pull/65162) | 维护 | triton_kernels 依赖改为下载固定 revision 的源码包，缩小构建下载量。 |
| [vllm-project/vllm#64692](https://github.com/vllm-project/vllm/pull/64692) | 修复 | 重复 post-load 时原位回填权重派生 tensor，避免重载改变图捕获指针。 |
| [vllm-project/vllm#64472](https://github.com/vllm-project/vllm/pull/64472) | 修复 | 统一多 worker 的 KV zeroing 决策，恢复混合精度 UniformTypeKVCacheSpecs 的清零。 |
| [vllm-project/vllm#60479](https://github.com/vllm-project/vllm/pull/60479) | 修复 | GPTQ 在已启用 batch-invariant 模式时改走确定性解量化矩阵乘，修复既有契约。 |
| [vllm-project/vllm#65201](https://github.com/vllm-project/vllm/pull/65201) | 修复 | HiSparse 避开会崩溃的 MNNVL FlashInfer all-reduce，使用安全 fallback。 |
| [vllm-project/vllm#64833](https://github.com/vllm-project/vllm/pull/64833) | 修复 | Step5 AMD sparse attention 显式拒绝 CDNA3 以前硬件，防止选择不支持的 kernel。 |
| [vllm-project/vllm#63426](https://github.com/vllm-project/vllm/pull/63426) | 维护 | AMD CI 加载 native fault trap 输出本机栈，属于测试诊断基础设施。 |
| [vllm-project/vllm#59999](https://github.com/vllm-project/vllm/pull/59999) | 修复 | FlashInfer 只声明可寻址的 KV layout，避免选择其不能处理的 LHBNC。 |
| [vllm-project/vllm#64657](https://github.com/vllm-project/vllm/pull/64657) | 维护 | 增加 TP2 MORI UMBP restore 集成测试及 CI，验证既有能力。 |
| [vllm-project/vllm#64839](https://github.com/vllm-project/vllm/pull/64839) | 维护 | ROCm CI build.sh 新增可信 prebuild 流程，作用于构建流水线。 |
| [vllm-project/vllm#62623](https://github.com/vllm-project/vllm/pull/62623) | 维护 | XPU 跳过不适用的 attention fusion splitting_ops 测试。 |
| [vllm-project/vllm#64806](https://github.com/vllm-project/vllm/pull/64806) | 修复 | SM100 decode indexer 按 Q 行分块约束 logits scratch，修复大批次 OOM。 |
| [vllm-project/vllm#64174](https://github.com/vllm-project/vllm/pull/64174) | 维护 | 四个 Nightly 步骤及 AMD 镜像启用自动测试分片。 |
| [vllm-project/vllm#64272](https://github.com/vllm-project/vllm/pull/64272) | 维护 | 十三个 CI job 启用自动测试分片。 |
| [vllm-project/vllm#64788](https://github.com/vllm-project/vllm/pull/64788) | 维护 | Spec Decode AL DSpark 与 UMBP CI 启用自动分片。 |
| [vllm-project/vllm#65211](https://github.com/vllm-project/vllm/pull/65211) | 维护 | 六个 CI job 启用自动测试分片。 |
| [vllm-project/vllm#65060](https://github.com/vllm-project/vllm/pull/65060) | 修复 | MultiConnector 按子 connector 角色判断 KV producer/consumer，修复外层角色误判。 |
| [vllm-project/vllm#63123](https://github.com/vllm-project/vllm/pull/63123) | 修复 | FlashInfer all-reduce 限制每行字节数为 16 的倍数，避免向量读写断言。 |
| [vllm-project/vllm#65041](https://github.com/vllm-project/vllm/pull/65041) | 修复 | MRV2 自适应验证按 decode graph eligibility 判断 P/D prompt tail，恢复 FULL 图选择。 |
| [vllm-project/vllm#65225](https://github.com/vllm-project/vllm/pull/65225) | 修复 | extensible KV segment 按内存 granule 补齐而非截断 block 数，并补全 UMBP 注册约束。 |
| [vllm-project/vllm#65199](https://github.com/vllm-project/vllm/pull/65199) | 维护 | 支持模型文档登记外部 Nemotron-3-Diarization 插件，未新增仓库内实现。 |
| [vllm-project/vllm#65238](https://github.com/vllm-project/vllm/pull/65238) | 维护 | CI 增加 batch-invariance 自动标签规则。 |
| [vllm-project/vllm#64651](https://github.com/vllm-project/vllm/pull/64651) | 维护 | Intel CI 接入 EPD 正确性测试，未新增 EPD 运行支持。 |
| [vllm-project/vllm#65051](https://github.com/vllm-project/vllm/pull/65051) | 修复 | 无活跃 LoRA 时跳过 MoE LoRA shrink/expand，避免零维 grid launch。 |
| [vllm-project/vllm#61755](https://github.com/vllm-project/vllm/pull/61755) | 修复 | silu_and_mul_nvfp4_quant 写满 K padding，避免后续 kernel 读到未初始化值。 |
| [vllm-project/vllm#65292](https://github.com/vllm-project/vllm/pull/65292) | 维护 | 文档链接专用分支的 weight-update verifier，不计为再次实现该工具。 |
| [vllm-project/vllm#64728](https://github.com/vllm-project/vllm/pull/64728) | 修复 | offline beam search 在每个 prompt 达到 context limit 时停止并返回 length。 |
| [vllm-project/vllm#65093](https://github.com/vllm-project/vllm/pull/65093) | 修复 | MistralTokenizer 的 scoring 截断改用编码及解码复查，避开缺失 offset_mapping。 |
| [vllm-project/vllm#64626](https://github.com/vllm-project/vllm/pull/64626) | 修复 | Rust benchmark 不将只有 role/空 content 的流块计作输出 token，修复时延统计。 |
| [vllm-project/vllm#65036](https://github.com/vllm-project/vllm/pull/65036) | 修复 | 首个流式 usage 返回 prompt cache split，修复首尾 usage 信息不一致。 |
| [vllm-project/vllm#57519](https://github.com/vllm-project/vllm/pull/57519) | 修复 | benchmark 将 SSE 中的 server error 事件计为失败，避免误报成功。 |
| [vllm-project/vllm#65245](https://github.com/vllm-project/vllm/pull/65245) | 修复 | chat benchmark backend 禁止客户端再次套用 chat template，避免双重渲染。 |
| [vllm-project/vllm#60177](https://github.com/vllm-project/vllm/pull/60177) | 修复 | Rust benchmark SSE parser 跨 chunk 和 comment 保留 payload，恢复事件解析。 |
| [vllm-project/vllm#65091](https://github.com/vllm-project/vllm/pull/65091) | 修复 | breakable CUDA graph 开关存入 compilation config 并传给 worker，避免环境变量传播不一致。 |
| [vllm-project/vllm#64396](https://github.com/vllm-project/vllm/pull/64396) | 维护 | Intel CI 扩展 batch-invariance 测试范围与超时。 |
| [vllm-project/vllm#65226](https://github.com/vllm-project/vllm/pull/65226) | 修复 | MiniMax-M3 encoder 图 cu_seqlens padding 重复最后有效 offset，消除无效序列工作。 |
| [vllm-project/vllm#63204](https://github.com/vllm-project/vllm/pull/63204) | 重构 | AiterExperts 子类各自组织 AITER 参数，抽出 activation 映射，保持已有能力。 |
| [vllm-project/vllm#65127](https://github.com/vllm-project/vllm/pull/65127) | 修复 | 模型 seed 限制在 0 至 2^32-1，启动前拒绝非法值。 |
| [vllm-project/vllm#65153](https://github.com/vllm-project/vllm/pull/65153) | 修复 | Step5 CSA tail ring 按所需行数约束 KV kernel block size，修复空间不足。 |
| [vllm-project/vllm#63641](https://github.com/vllm-project/vllm/pull/63641) | 维护 | compile ranges 测试使用当前平台 device 并调整 Intel CI 测试列表。 |
| [vllm-project/vllm#65097](https://github.com/vllm-project/vllm/pull/65097) | 维护 | Intel 量化测试增加内存并排除超时 shutdown 用例。 |
| [vllm-project/vllm#64974](https://github.com/vllm-project/vllm/pull/64974) | 重构 | DeepSeek-V4/V4.1 合并重复 cache helper 并直接使用已有配置字段。 |
| [vllm-project/vllm#56102](https://github.com/vllm-project/vllm/pull/56102) | 修复 | SM110 禁用不适用的 cooperative top-k 路径，避免错误 dispatch。 |
| [vllm-project/vllm#64558](https://github.com/vllm-project/vllm/pull/64558) | 修复 | store_threshold 每个请求对同一 key 只计数一次，重试不重复累计热度。 |
| [vllm-project/vllm#64993](https://github.com/vllm-project/vllm/pull/64993) | 维护 | 更新 partial-tail scheduler 的过期测试预期，不改变生产行为。 |
| [vllm-project/vllm#64330](https://github.com/vllm-project/vllm/pull/64330) | 修复 | MoRIIO WRITE 使用短时 native wait 分片，避免单次阻塞到整段超时。 |
| [vllm-project/vllm#64299](https://github.com/vllm-project/vllm/pull/64299) | 修复 | P2P 断连后仍结算已缓冲的 TransferDone/AbortAck，避免遗漏终态。 |
| [vllm-project/vllm#65296](https://github.com/vllm-project/vllm/pull/65296) | 修复 | DeepSeek-V4 AMD preshuffle scale 使用普通派生 tensor 并原位更新，避免重复注册参数。 |
| [vllm-project/vllm#65281](https://github.com/vllm-project/vllm/pull/65281) | 修复 | direct reload 按 relocated weight 当前 storage 重建 checkpoint layout。 |
| [vllm-project/vllm#65174](https://github.com/vllm-project/vllm/pull/65174) | 修复 | KimiVLConfig 显式保存 pad_token_id，恢复配置字段。 |
| [vllm-project/vllm#65047](https://github.com/vllm-project/vllm/pull/65047) | 维护 | 更新 triton-xpu shim 至 3.9.0，属于依赖及发布脚本维护。 |
| [vllm-project/vllm#64797](https://github.com/vllm-project/vllm/pull/64797) | 维护 | recipe 工具移除过期 CPU TP/DP NUMA 绑定 workaround，使用现有自动绑定。 |
| [vllm-project/vllm#62470](https://github.com/vllm-project/vllm/pull/62470) | 修复 | embedding LoRA delta 乘以基座 embed_scale，与 PEFT 数值契约一致。 |
| [vllm-project/vllm#61162](https://github.com/vllm-project/vllm/pull/61162) | 修复 | MRV2 LoRA batch 禁用 logits-only KV-sharing fast prefill，保持 metadata 索引正确。 |
| [vllm-project/vllm#62097](https://github.com/vllm-project/vllm/pull/62097) | 修复 | LLaVA-NeXT-Video LoRA tower 映射计入 CLIP CLS 行，修复帧内 token 偏移。 |
| [vllm-project/vllm#62275](https://github.com/vllm-project/vllm/pull/62275) | 修复 | SM110 禁用仅面向 SM100 的 CUTLASS FP4 MoE kernel。 |
| [vllm-project/vllm#65271](https://github.com/vllm-project/vllm/pull/65271) | 修复 | prefix hit 落入多模态 item 内时等待完整 item 可调度，避免拆分 encoder 输入。 |
| [vllm-project/vllm#65279](https://github.com/vllm-project/vllm/pull/65279) | 修复 | SWA offload store retry 保留内部 null-page 占位，维持 CPU chunk 逻辑偏移。 |
| [vllm-project/vllm#61194](https://github.com/vllm-project/vllm/pull/61194) | 修复 | watermark sampler 跳过开头不完整的 context，避免无效上下文水印。 |
| [vllm-project/vllm#63614](https://github.com/vllm-project/vllm/pull/63614) | 修复 | Hadacore 修复奇数行 partial chunk 的 wait_group 与计数，恢复异步拷贝同步。 |
| [vllm-project/vllm#63434](https://github.com/vllm-project/vllm/pull/63434) | 修复 | chat derender 缺少 engine prompt IDs 时使用调用方完整 prompt_token_ids。 |
| [vllm-project/vllm#65389](https://github.com/vllm-project/vllm/pull/65389) | 修复 | render 序列化保留已解析的默认 max_tokens，避免反序列化当作未指定。 |
| [vllm-project/vllm#65185](https://github.com/vllm-project/vllm/pull/65185) | 维护 | 修正 CUDA top-k 模板默认参数声明位置，清除编译告警。 |
| [vllm-project/vllm#64686](https://github.com/vllm-project/vllm/pull/64686) | 修复 | 请求结束同时清理 P2P source 和 decoder 两种角色，避免遗漏其中一端。 |
| [vllm-project/vllm#56076](https://github.com/vllm-project/vllm/pull/56076) | 重构 | CPU offload 抽出 device pointer 计算并引入 FS worker ABC，未接通新的存储后端。 |
| [sgl-project/sglang#47926](https://github.com/sgl-project/sglang/pull/47926) | 修复 | Qwen3 fused decode 未返回 V 时不再访问 v.dtype。 |
| [sgl-project/sglang#47951](https://github.com/sgl-project/sglang/pull/47951) | 维护 | Qwen3.8 MI355X cookbook 增加已存在 monokernel 的低并发命令。 |
| [sgl-project/sglang#45443](https://github.com/sgl-project/sglang/pull/45443) | 修复 | 无可见 GPU 时 is_hip 不触发设备探测，修复 import 阶段异常。 |
| [sgl-project/sglang#44197](https://github.com/sgl-project/sglang/pull/44197) | 修复 | ROCm Mamba2 正确导入已有 causal conv1d Triton fallback。 |
| [sgl-project/sglang#43903](https://github.com/sgl-project/sglang/pull/43903) | 重构 | launched prefill 统一保存在 RequestList，整理请求 ownership 移交。 |
| [sgl-project/sglang#47504](https://github.com/sgl-project/sglang/pull/47504) | 维护 | AMD nightly 清理中断容器并控制 runner 磁盘占用。 |
| [sgl-project/sglang#47894](https://github.com/sgl-project/sglang/pull/47894) | 维护 | sgl-deep-gemm 升级到 0.2.5.post3 并调整 CI，不单独计新能力。 |
| [sgl-project/sglang#47989](https://github.com/sgl-project/sglang/pull/47989) | 维护 | 放宽慢 CPU CI 的 bs1 性能阈值。 |
| [sgl-project/sglang#47994](https://github.com/sgl-project/sglang/pull/47994) | 修复 | 回退 moe_finalize_fuse_shared JIT 改写以恢复已有 fused MoE 路径。 |
| [sgl-project/sglang#43904](https://github.com/sgl-project/sglang/pull/43904) | 重构 | 请求 ownership 检查集中到 step launch，统一 running/prefill 列表。 |
| [sgl-project/sglang#43905](https://github.com/sgl-project/sglang/pull/43905) | 修复 | abort 能访问 held/retracted decode 请求，idle 判断按实时列表执行。 |
| [sgl-project/sglang#47997](https://github.com/sgl-project/sglang/pull/47997) | 维护 | 更新文档首页 LMSYS 博客卡片。 |
| [sgl-project/sglang#44398](https://github.com/sgl-project/sglang/pull/44398) | 维护 | 32p Kimi-K3 GPQA 验证既有 L2 HiCache 并增加 host 命中率断言，未新增缓存实现。 |
| [sgl-project/sglang#47900](https://github.com/sgl-project/sglang/pull/47900) | 维护 | cookbook 导航按模型发布方重排。 |
| [sgl-project/sglang#45785](https://github.com/sgl-project/sglang/pull/45785) | 修复 | scheduler idle 时仍发布 KV metrics，修复监控停止更新。 |
| [sgl-project/sglang#47954](https://github.com/sgl-project/sglang/pull/47954) | 重构 | advertised listener host 抽为可覆写 classmethod，默认地址规则不变。 |
| [sgl-project/sglang#48032](https://github.com/sgl-project/sglang/pull/48032) | 维护 | MI355X disagg nightly 调度改为 UTC04:00。 |
| [sgl-project/sglang#43906](https://github.com/sgl-project/sglang/pull/43906) | 修复 | 从 batch.chunked_req 判定中间 chunk，修复 request counter 与重叠 step 不一致。 |
| [sgl-project/sglang#47990](https://github.com/sgl-project/sglang/pull/47990) | 重构 | 改为 canonical module 导入并删除 re-export shim，调整内部导入组织。 |
| [sgl-project/sglang#47261](https://github.com/sgl-project/sglang/pull/47261) | 修复 | DCP 布局禁止不支持 slot localization 的 fused RoPE KV writer。 |
| [sgl-project/sglang#48051](https://github.com/sgl-project/sglang/pull/48051) | 维护 | Qwen B300 recipe 对齐既有默认 TRT-LLM MHA backend。 |
| [sgl-project/sglang#47929](https://github.com/sgl-project/sglang/pull/47929) | 维护 | AgentX cookbook 对齐 InferenceX 固定提交并回退配方，不新增生产实现。 |
| [sgl-project/sglang#48054](https://github.com/sgl-project/sglang/pull/48054) | 移除 | 删除未接入 serving pipeline 的 BRIA Fibo2 transformer/encoder 半成品，不能算可用新模型。 |
| [sgl-project/sglang#48055](https://github.com/sgl-project/sglang/pull/48055) | 移除 | 删除特定 Kimi-K3/FlashInfer 部署的内置 tactic seeding，继续使用通用 autotune cache。 |
| [sgl-project/sglang#47992](https://github.com/sgl-project/sglang/pull/47992) | 维护 | lint 禁止从仅 re-export 的模块导入，并整理相关 import。 |
| [sgl-project/sglang#48070](https://github.com/sgl-project/sglang/pull/48070) | 维护 | 补充 MiniMax-M3.1 GB300 MonoKernel/DEP16 已有部署测量点。 |
| [sgl-project/sglang#43907](https://github.com/sgl-project/sglang/pull/43907) | 重构 | request list 共用接口并委派 abort，整理已有队列生命周期。 |
| [sgl-project/sglang#46947](https://github.com/sgl-project/sglang/pull/46947) | 修复 | ROCm Flux3 exact-quality VAE 临时固定卷积确定性选项，恢复 exact 契约。 |
| [sgl-project/sglang#47587](https://github.com/sgl-project/sglang/pull/47587) | 维护 | diffusion cookbook 更新实测默认部署参数及显存配方。 |
| [sgl-project/sglang#47957](https://github.com/sgl-project/sglang/pull/47957) | 维护 | Mixtral AWQ MMLU CI 阈值调为 0.62，以容纳实测波动。 |
| [sgl-project/sglang#48092](https://github.com/sgl-project/sglang/pull/48092) | 维护 | 测试改从 canonical model_override_base 导入 ResolvedView。 |
| [sgl-project/sglang#47971](https://github.com/sgl-project/sglang/pull/47971) | 维护 | ROCm 跳过不会被该平台选用的 CUDA diffusion group-attend 测试。 |
| [sgl-project/sglang#45129](https://github.com/sgl-project/sglang/pull/45129) | 修复 | Anthropic protocol 接受 thinking.display=updates，恢复 SDK 兼容；未实现显示频率控制。 |
| [sgl-project/sglang#47962](https://github.com/sgl-project/sglang/pull/47962) | 维护 | 刷新 LTX-2 cached prompt KV 的 runtime VRAM 测试基线。 |
| [sgl-project/sglang#47969](https://github.com/sgl-project/sglang/pull/47969) | 维护 | 调整 AMD PR CI 依赖并将 FlyDSL 测试移入 nightly。 |
| [sgl-project/sglang#43908](https://github.com/sgl-project/sglang/pull/43908) | 重构 | 带 wrapper 的请求也通过统一 RequestList 管理及 abort。 |
| [sgl-project/sglang#43909](https://github.com/sgl-project/sglang/pull/43909) | 修复 | weight version events 覆盖所有实时请求列表，修复部分队列漏记事件。 |
| [sgl-project/sglang#45248](https://github.com/sgl-project/sglang/pull/45248) | 重构 | recurrent_kda 从 FlashInfer canonical namespace 导入，执行能力不变。 |
| [sgl-project/sglang#48121](https://github.com/sgl-project/sglang/pull/48121) | 维护 | Mooncake 测试 metadata server 绑定 loopback，并补充鉴权部署说明。 |
| [sgl-project/sglang#47053](https://github.com/sgl-project/sglang/pull/47053) | 维护 | Kimi-K3 cookbook 表格从 Markdown 转为 JSX。 |
| [sgl-project/sglang#47186](https://github.com/sgl-project/sglang/pull/47186) | 修复 | Anima RoPE 显式保留两个 FP32 product 舍入，避免被融合改变结果。 |
| [sgl-project/sglang#45466](https://github.com/sgl-project/sglang/pull/45466) | 修复 | grammar 轮询超时不再缓存为 invalid，避免排队超时永久污染合法语法。 |
| [sgl-project/sglang#47283](https://github.com/sgl-project/sglang/pull/47283) | 修复 | DeepSeek-V4 Q-LoRA 量化遵循 AITER 开关及 E8M0 条件，修复错误 dispatch。 |
| [sgl-project/sglang#48041](https://github.com/sgl-project/sglang/pull/48041) | 修复 | prefill hash layer 在访问 topk_config 前跳过，避免不存在属性及错误路由。 |
| [sgl-project/sglang#47928](https://github.com/sgl-project/sglang/pull/47928) | 重构 | HiCache host pool 根据 buffer info 组装，统一已有内存池接口。 |
