# 2026-11-03 上游合入重评 · 最新 Ascend main 4a2aebd7（2026-12-04）

统计时区为 `Asia/Shanghai`。GitHub 合入时间窗口为 `[2026-11-02T16:00:00Z, 2026-11-03T16:00:00Z)`（UTC）。

本报告统计北京时间 2026-11-03 合入情况，但按用户要求改用检索时最新 vLLM-Ascend 官方 main，而非 11 月 3 日历史快照。最新基线固定为 4a2aebd752ca10e49a6758e3c6e7dbfcff442069（提交时间 UTC 2026-12-04 07:38:16 / 北京时间 15:38:16），检索核对时间 UTC 2026-12-04 07:40:29 / 北京时间 15:40:29。该快照 .github/vllm-main-verified.commit 指向 vLLM 65ada0c40e18d1100deee9c3deb351326a309e82（UTC 2026-11-24 16:31:45 / 北京时间 11 月 25 日 00:31:45）。requirements 固定 PyTorch 2.10.0、torch_npu 2.10.0.post7、Transformers 5.19.0、triton-ascend 3.6.0.post2，以及 memfabric/memcache 1.5.0.dev20261201。默认 910B Dockerfile 使用 CANN 9.3.0_20261203200000 / Python3.12，默认 vLLM tag 为 v0.34.0；只有显式传入 VLLM_COMMIT 才采用 CI SHA，因此默认镜像与本次 CI 配套源码并非同一保证。用户芯片、实际镜像及运行环境未知；本次为固定源码/文档/测试代码静态重评，未进行目标 NPU 实测。

[检索时最新 Ascend main 固定提交](<https://github.com/vllm-project/vllm-ascend/commit/4a2aebd752ca10e49a6758e3c6e7dbfcff442069>)、[最新 Ascend：.github/vllm-main-verified.commit](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/.github/vllm-main-verified.commit>)、[最新 Ascend：requirements.txt](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/requirements.txt>)、[最新 Ascend：Dockerfile](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/Dockerfile>)、[配套 vLLM 固定提交](<https://github.com/vllm-project/vllm/commit/65ada0c40e18d1100deee9c3deb351326a309e82>)

- 统计对象仍为 11 月 3 日合入的 179 个 PR：vLLM 117、SGLang 62；特性 PR 分别 24、7。全部原始分类与合入窗口保留，仅重做最新基线下的 31 项特性评估和适配分级。
- 本次复用原报告 capture.json 与 179 份可读 diff，未重新运行当日 GitHub 搜索。原采集的上下半天查询分别为 vLLM 57+60、SGLang 31+31；新 capture 的 diff_path 指向原归档，baseline.json 记录来源 capture 及所有 diff 的 SHA256。
- vLLM main 115 个 PR 的合入提交全部为最新 CI 配套提交祖先，其中包含 22 个特性 PR；#65291（vllm-state-transition-verifier）和 #65289（rl/aux-output）仍不在配套祖先链。SGLang main 61 个、sglang-miles 1 个（#47926）。
- 祖先包含仅证明版本纳入，不能证明后续未改动或 NPU 路径已接通；每项同时检查最新插件 override、设备 gate、模型代码或官方指南。SGLang 特性按语义寻找 NPU 等价能力，不当作 vLLM 的直接上游提交。
- 原历史报告保留在 [历史日报](../2026-11-03/report.md)。analysis.json 为每项保留 previous_baseline_assessment，可比较原支持状态、接入判断和分级。最新均指本报告检索时固定快照，不随远端 main 移动而改变。
- 专用分支、镜像、芯片及量化格式限制继续逐项列出；已有测试代码仅作静态证据，不提升为本次目标环境实测。
- 最新 main 的 #24002 修复 LoRA admission 对未调度 running 请求的 max_loras 计数，未新增 DeepSeek-V4.1 grouped wo_a/compressor 的 LoRA 接口；不据此下调 #57245 的适配难度。最终 main 增量核对记录在 baseline_delta.json。

| 仓库 | 查询状态 | 合入 | 差异可读 | 元数据缺失 | 特性 | 性能增强 | 修复 | 维护 | 重构 | 移除 | 待复核 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `vllm-project/vllm` | 完成 | 117 | 117 | 0 | 24 | 14 | 52 | 24 | 3 | 0 | 0 |
| `sgl-project/sglang` | 完成 | 62 | 62 | 0 | 7 | 10 | 15 | 20 | 8 | 2 | 0 |

## 适配优先项

- 版本变化：原配套为 10 月 30 日提交，本次推进至 11 月 25 日北京时间提交；22 个 vLLM main 特性 PR 已纳入，而两个辅助分支 PR 仍未进入配套。
- 前端同步缺口已消除：流式 derender #63103、Rust stateless Responses #63902、Gemma3 设备归一化 #64487、渲染耗时 metric #60213 现已有配套源码，分级由低难度调整为无需适配，仍需目标服务验证。
- 已有 NPU 能力扩面：MiniMax FP8 indexer #62270、Kimi-K3 DCP/DSpark 目标 #40825，以及 Step5 SwiGLUStep 激活语义 #65152 找到最新 NPU 等价路径；均保留模型、格式和芯片边界。
- 明确阻塞：水印 #62966 的 NPU rejection sampler 显式报不支持；AscendStore 的 lookahead hash #64096 显式返回 False。两项虽已纳入配套，也不能判为完整 NPU 支持。
- 仍需较大改造：MRV2 suffix #60339、XPress estimator #65175、Mamba ReplaySSM #65033、DeepSeek-V4.1 完整 custom-layer LoRA #57245、UMBP HIP IPC #61795 及 indexer TopK 回放 #65289。
- 无 trainer 工具 #65291 可利用新基线已注册的 HCCL/NPU IPC 引擎，改造评估降为中难度；MiniMax Rust 渲染 #47119 不再受“源码未合入”限制，但模板/tokenizer 对齐仍需适配。

## 相对原报告的分级变化

仅列出适配等级变化；未列出的项目仍按下文最新基线结论评估。

| 特性 PR | 特性 | 原分级 | 本次分级 |
| --- | --- | --- | --- |
| [vllm-project/vllm#63103](https://github.com/vllm-project/vllm/pull/63103) | Token-in/token-out 流式 derender | 低难度 | 无需适配 |
| [vllm-project/vllm#62270](https://github.com/vllm-project/vllm/pull/62270) | gfx942 MiniMax FP8 indexer cache | 高难度 | 无需适配 |
| [vllm-project/vllm#65291](https://github.com/vllm-project/vllm/pull/65291) | 无 trainer 权重更新和源码快照工具 | 高难度 | 中难度 |
| [vllm-project/vllm#64487](https://github.com/vllm-project/vllm/pull/64487) | Gemma3 设备端图像归一化 | 低难度 | 无需适配 |
| [vllm-project/vllm#65152](https://github.com/vllm-project/vllm/pull/65152) | TRTLLM MoE Step5 SwiGLU | 无法适配（原实现） | 无需适配 |
| [vllm-project/vllm#63902](https://github.com/vllm-project/vllm/pull/63902) | Rust stateless Responses API | 低难度 | 无需适配 |
| [vllm-project/vllm#60213](https://github.com/vllm-project/vllm/pull/60213) | 请求渲染耗时 histogram | 低难度 | 无需适配 |
| [sgl-project/sglang#40825](https://github.com/sgl-project/sglang/pull/40825) | Kimi-K3 NPU DCP 与 compact 通信 | 高难度 | 无需适配 |

## 特性与 Ascend 评估

### Token-in/token-out 流式 derender · [vllm-project/vllm#63103](https://github.com/vllm-project/vllm/pull/63103)

stream=true 可直接输出含 reasoning/tool_calls 的 chat delta，并支持 n>1。

**已支持 · 已有等价能力 · 静态分析**。PR 已进入配套 vLLM。Generate 协议、serving 与 OnlineDerenderer 已接通 stream=true 的 derender chat delta，复用同一解析状态机。相较原报告不再需要同步此项前端代码。

- 依赖或阻塞。仅指当前 Python token-in/token-out 入口；工具/推理解析、n>1、隐藏 reasoning 和取消行为仍须在目标服务验证。
- 下一步。以同一 NPU 模型比较 coupled chat 与 derender 的流式文本、tool_calls、logprobs 及中途断连。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/63103/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/7ff608a03c8682aac2e2ec393580afeda2af5d38/vllm/entrypoints/scale_out/token_in_token_out/protocol.py>)、[配套 vLLM：vllm/entrypoints/scale_out/token_in_token_out/protocol.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/entrypoints/scale_out/token_in_token_out/protocol.py>)、[配套 vLLM：vllm/entrypoints/scale_out/token_in_token_out/serving.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/entrypoints/scale_out/token_in_token_out/serving.py>)、[配套 vLLM：vllm/renderers/online_derenderer.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/renderers/online_derenderer.py>)

### AMD MiniMax DSpark7 NVFP4 indexer CP · [vllm-project/vllm#64448](https://github.com/vllm-project/vllm/pull/64448)

TP4 indexer CP 可处理每请求八行的 DSpark7。

**未发现支持 · 目标基线不可用 · 静态分析**。PR 已包含于配套版本，但其 DSpark7 indexer CP 是 gfx950/NVFP4/AMD kernel 组合。最新 Ascend 已有 MiniMax-M3.1 和 DSpark7，不能由此推导支持相同 NVFP4 TP4 CP 后端。

- 依赖或阻塞。原 AMD/NVFP4 实现不能在 NPU 执行；应使用官方 NPU W8A8/MXFP8 权重并另核对目标 CP 拓扑。
- 下一步。按目标 MiniMax 指南运行 DSpark7，再独立核对 indexer CP 的页归属与全局 top-k。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/64448/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/eff37e8e242022766115aa9b2944a1b00d6beb31/vllm/models/minimax_m3/amd/indexer_msa.py>)、[最新 Ascend：vllm_ascend/models/minimax_m3](<https://github.com/vllm-project/vllm-ascend/tree/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/minimax_m3>)、[最新 Ascend：docs/source/tutorials/models/MiniMax-M3.1-Flash.md](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/docs/source/tutorials/models/MiniMax-M3.1-Flash.md>)

### gfx942 MiniMax FP8 indexer cache · [vllm-project/vllm#62270](https://github.com/vllm-project/vllm/pull/62270)

gfx942 可启用 FP8 indexer KV，与 MTP draft 路径兼容。

**部分支持 · 已有等价能力 · 静态分析**。最新 MiniMax NPU 模型已把 FP8 dtype 传入 indexer cache，FP8 RoPE 输出和 sparse attention 受 FP8_ATTENTION gate 控制。已有同类 FP8 indexer 执行链，无须移植 gfx942 kernel；原报告的未发现支持已收窄为硬件受限的等价路径。

- 依赖或阻塞。仅限支持 FP8_ATTENTION 的目标芯片及适配权重；A2/A3 或 gfx942 的 FP8 格式与 MTP 组合不能一并继承。
- 下一步。在具备 FP8 attention 的 950 上比较 BF16/FP8 indexer top-k、KV 容量和 DSpark 输出。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/62270/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/901f26dfcd7a73283c79f34787debceac9b1a688/vllm/models/minimax_m3/amd/mtp.py>)、[最新 Ascend：vllm_ascend/models/minimax_m3/minimax_m3.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/minimax_m3/minimax_m3.py>)、[最新 Ascend：vllm_ascend/models/minimax_m3/msa_m3.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/minimax_m3/msa_m3.py>)、[最新 Ascend：vllm_ascend/device/hardware_profile.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/device/hardware_profile.py>)

### NVFP4 KV head 连续页的 NIXL TP 重分片 · [vllm-project/vllm#64475](https://github.com/vllm-project/vllm/pull/64475)

MiniMax-M3.1 P/D 可以在不同 TP 间传输按 head 连续的 NVFP4 KV 页。

**未发现支持 · 较大改造 · 静态分析**。配套 vLLM 已有 NIXL kv_head_major_slots 及 TP 重分片能力，但最新 MiniMax 指南仍明确原生 NVFP4 checkpoint 不能在 Ascend 加载。NPU Mooncake/缓存页契约与原 NIXL NVFP4 页不同。

- 依赖或阻塞。要取得同类异构 TP P/D 能力，仍需定义 NPU 量化页的 head 连续范围、字节切片与传输注册。
- 下一步。先用 NPU 支持的量化布局验证两个 TP 拓扑之间 KV 分片及 logits 一致性。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/64475/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/ca66f0906ffa7a9ffcbddcaa5f6ab919332a3bcb/vllm/distributed/kv_transfer/kv_connector/v1/nixl/base_worker.py>)、[配套 vLLM：vllm/v1/kv_cache_interface.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/v1/kv_cache_interface.py>)、[配套 vLLM：vllm/distributed/kv_transfer/kv_connector/v1/nixl/base_worker.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/distributed/kv_transfer/kv_connector/v1/nixl/base_worker.py>)、[最新 Ascend：vllm_ascend/distributed/kv_transfer/kv_p2p](<https://github.com/vllm-project/vllm-ascend/tree/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/distributed/kv_transfer/kv_p2p>)、[最新 Ascend：docs/source/tutorials/models/MiniMax-M3.1-Flash.md](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/docs/source/tutorials/models/MiniMax-M3.1-Flash.md>)

### 服务端强制 watermark 请求标志 · [vllm-project/vllm#62966](https://github.com/vllm-project/vllm/pull/62966)

服务端可覆盖客户端 watermarking=False。

**部分支持 · 较大改造 · 静态分析**。EngineCore 的 enforce 入场配置已进入配套 vLLM，但最新 NPU rejection_sample 显式拒绝 watermark 参数并抛出 NotImplementedError。配置字段存在不代表 NPU 水印执行已经接通。

- 依赖或阻塞。完整能力仍需 NPU 采样/拒绝采样水印链；greedy、trace replay 和上下文不足行为也要遵循上游限制。
- 下一步。先确认普通及推测采样两条路径，再用客户端 opt-out 请求验证实际输出水印与检测率。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/62966/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/4c45411134e204346c8b0c8d8aafeafb9d8e7aae/vllm/config/vllm.py>)、[配套 vLLM：vllm/config/watermarking.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/config/watermarking.py>)、[最新 Ascend：vllm_ascend/worker/v2/spec_decode/rejection_sampler_utils.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/worker/v2/spec_decode/rejection_sampler_utils.py>)、[最新 Ascend：vllm_ascend/triton_kernel_overrides.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/triton_kernel_overrides.py>)

### Mooncake Store selective lease · [vllm-project/vllm#63420](https://github.com/vllm-project/vllm/pull/63420)

查询时仅续租实际加载的 prefix key，避免无用状态长期保热。

**部分支持 · 小范围适配 · 静态分析**。配套 vLLM 的 mooncake_store/selective_lease.py 已保留该实现。最新插件主要注册自身 AscendStore/Mooncake 路径，未查到把 selective lease 的 load-set/续租逻辑直接对接到这些 NPU connector 的证据。

- 依赖或阻塞。需区分 MooncakeStoreConnector、AscendStoreConnector 与 P/D connector；确认 batch_probe_key API、SWA/SSM tail key 和 eviction 语义。
- 下一步。在实际部署的 NPU store 中核对 probe 集合、load 集合与续租集合，并压测容量受限时的命中率。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/63420/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/f1fd044b7000d40ced65b901224addcb07dc25d7/vllm/distributed/kv_transfer/kv_connector/v1/mooncake/store/data.py>)、[配套 vLLM：vllm/distributed/kv_transfer/kv_connector/v1/mooncake_store/selective_lease.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/distributed/kv_transfer/kv_connector/v1/mooncake_store/selective_lease.py>)、[配套 vLLM：vllm/distributed/kv_transfer/kv_connector/v1/mooncake_store/worker.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/distributed/kv_transfer/kv_connector/v1/mooncake_store/worker.py>)、[最新 Ascend：vllm_ascend/distributed/kv_transfer/__init__.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/distributed/kv_transfer/__init__.py>)

### MRV2 GPU suffix 推测解码 · [vllm-project/vllm#60339](https://github.com/vllm-project/vllm/pull/60339)

MRV2 在设备 corpus 中匹配当前及历史请求后缀，生成 draft token。

**部分支持 · 较大改造 · 静态分析**。GPU suffix PR 已进入配套 vLLM；最新 Ascend MRV2 使用显式 speculator qualname 映射，未登记内置 suffix speculator。通用 custom_method 扩展入口不能证明内置 suffix 已获 NPU 支持。

- 依赖或阻塞。需适配 NPU corpus matcher、req_states、历史更新及图捕获，再将 suffix 接入 MRV2 factory。
- 下一步。先验证受控重复后缀的 draft 匹配和接受序列，再覆盖跨请求 corpus、slot reuse 与图回放。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/60339/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/190df0b90007eead441d97d3abf6270f84f2c63e/vllm/config/speculative.py>)、[配套 vLLM：vllm/config/speculative.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/config/speculative.py>)、[最新 Ascend：vllm_ascend/worker/v2/spec_decode/__init__.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/worker/v2/spec_decode/__init__.py>)、[最新 Ascend：vllm_ascend/triton_kernel_overrides.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/triton_kernel_overrides.py>)

### UMBP node-local standalone server · [vllm-project/vllm#61795](https://github.com/vllm-project/vllm/pull/61795)

多个 engine/DP rank 共享 node-local DRAM pool 并隔离 model namespace。

**未发现支持 · 较大改造 · 静态分析**。UMBP standalone 已进入配套，但其 server 仍注册 HIP IPC GPU KV allocation。最新 Ascend 的原生 offload 与 KV Pool 不等于这一跨进程共享 server 协议。

- 依赖或阻塞。需替换 HIP IPC 数据面并处理共享 pool ownership、model fingerprint、阻塞 store、失联与关闭。
- 下一步。以两个 NPU engine 共享同一 pool，验证 namespace 隔离、跨 engine 命中及 server 故障恢复。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/61795/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/32d6ddea18b1a1773875f7305e392605a03cc2f3/vllm/distributed/kv_transfer/kv_connector/v1/umbp/data.py>)、[配套 vLLM：vllm/distributed/kv_transfer/kv_connector/v1/umbp/runtime/standalone.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/distributed/kv_transfer/kv_connector/v1/umbp/runtime/standalone.py>)、[最新 Ascend：vllm_ascend/distributed/kv_transfer/kv_pool](<https://github.com/vllm-project/vllm-ascend/tree/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/distributed/kv_transfer/kv_pool>)

### FlashMLA sparse BF16 KV 的 DCP · [vllm-project/vllm#61609](https://github.com/vllm-project/vllm/pull/61609)

允许 BF16 sparse KV 在 FlashMLA 下进行 DCP decode 及 LSE 合并。

**部分支持 · 已有等价能力 · 静态分析**。配套已包含 FlashMLA BF16 DCP 增量；Ascend 仍使用独立 SFA/DSA context-parallel 实现，已有同类 NPU 能力，不需要移植 CUDA FlashMLA。

- 依赖或阻塞。只覆盖已支持模型的 NPU 路径，BF16 KV、DCP/PCP 和图回放组合需逐一匹配；不代表原 GPU backend 可用。
- 下一步。在目标 DSA 模型比较 DCP1/2 的 logits、LSE 与每 rank KV。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/61609/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/bca1bc651624748313f9f9bfd3ef400e5f1061c0/vllm/v1/attention/backends/mla/flashmla_sparse.py>)、[最新 Ascend：vllm_ascend/attention/context_parallel/sfa_cp.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/attention/context_parallel/sfa_cp.py>)、[最新 Ascend：vllm_ascend/attention/context_parallel/dsa_cp.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/attention/context_parallel/dsa_cp.py>)、[配套 vLLM：vllm/v1/attention/backends/mla/flashmla_sparse.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/v1/attention/backends/mla/flashmla_sparse.py>)

### SM110 CuteDSL GDN prefill · [vllm-project/vllm#65050](https://github.com/vllm-project/vllm/pull/65050)

CUDA13/SM110 上开放 head_k_dim=128 的 CuteDSL GDN prefill。

**未发现支持 · 目标基线不可用 · 静态分析**。SM110/CUDA13 CuteDSL GDN prefill 已在配套代码中，但专用指令和 kernel 仍不能在 Ascend 执行。NPU GDN 使用自己的算子/分块方案。

- 依赖或阻塞。要获得同类加速应单独优化 NPU GDN，不能仅修改硬件 gate 复用该 kernel。
- 下一步。对照 NPU GDN 现有路径的 shape、精度及 prefill 延迟，评估本地融合。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/65050/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/4fe358738bd00a5d2b0363af00c03173de15d170/vllm/model_executor/layers/mamba/gdn/qwen_gdn_linear_attn.py>)、[配套 vLLM：vllm/model_executor/layers/mamba/gdn/qwen_gdn_linear_attn.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/layers/mamba/gdn/qwen_gdn_linear_attn.py>)、[最新 Ascend：vllm_ascend/attention/gdn.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/attention/gdn.py>)

### 无 trainer 权重更新和源码快照工具 · [vllm-project/vllm#65291](https://github.com/vllm-project/vllm/pull/65291)

可推送 HF checkpoint、验证更新结果并记录实验源码快照。

**部分支持 · 小范围适配 · 静态分析**。原 PR 仍仅在 vllm-state-transition-verifier 分支，未成为配套提交祖先。最新 Ascend 已注册 hccl、sparse_hccl、npu_ipc 和 trainer factory，可为无 trainer publisher 提供现成 NPU 更新通道；源码快照部分也可独立复用。

- 依赖或阻塞。还需将原 CUDA/NCCL publisher 的 device、backend、manifest 和事务调用接到 HCCL；不能把现成引擎当作该工具已可直接运行。
- 下一步。先用小 checkpoint 验证一次 HCCL publisher 更新、所有 rank 参数一致及更新前后输出。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/65291/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/d8171698b53598972710f4cf945984f2e02171c4/tools/state_transition_verifier/README.md>)、[最新 Ascend：vllm_ascend/distributed/weight_transfer/__init__.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/distributed/weight_transfer/__init__.py>)、[最新 Ascend：vllm_ascend/distributed/weight_transfer/hccl_engine.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/distributed/weight_transfer/hccl_engine.py>)

### KV connector lookahead block hash · [vllm-project/vllm#64096](https://github.com/vllm-project/vllm/pull/64096)

connector 可声明是否支持包含块后续 token 的 hash，服务推测 cache 复用。

**部分支持 · 小范围适配 · 静态分析**。配套 vLLM 的 connector capability 已支持 lookahead hash，最新 AscendStoreConnector 也实现该接口，但明确返回 False：其协调器仍使用 trailing EAGLE-block drop 与 prompt replay 边界。

- 依赖或阻塞。核心接口已接入，AscendStore 的实际 lookahead 功能仍关闭；需同时改 store/lookup mask 与协调器，不能只把返回值改成 True。
- 下一步。对相同块但不同 lookahead 的请求验证不误命中，并覆盖 EAGLE、MultiConnector 与尾块。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/64096/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/75be1384286d6f4c5ca3ad493bc9390159d93f5b/vllm/config/vllm.py>)、[配套 vLLM：vllm/distributed/kv_transfer/kv_connector/v1/base.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/distributed/kv_transfer/kv_connector/v1/base.py>)、[最新 Ascend：vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store/ascend_store_connector.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store/ascend_store_connector.py>)

### ModelOpt CSF 压缩 NVFP4 scales · [vllm-project/vllm#64312](https://github.com/vllm-project/vllm/pull/64312)

加载 csf 与 csf_32x2_v1 编码的 MoE scale streams。

**部分支持 · 较大改造 · 静态分析**。CSF/csf_32x2_v1 解码已进入配套 vLLM，解码工具不再缺失；但目标 NPU 仍没有原生 NVFP4 MoE checkpoint 消费链。已有 ModelOpt MXFP8 与此格式不等价。

- 依赖或阻塞。需将还原的 E4M3 scales 和 NVFP4 权重转换为实际 NPU 格式，接通 TP/EP sharding 与 MoE kernel。
- 下一步。离线对比 CSF scales，再检查转换后单层 NPU MoE 输出及完整模型精度。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/64312/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/608365b0f2a509678d9c1d1d61dcc6e101c5a009/vllm/model_executor/layers/quantization/modelopt.py>)、[配套 vLLM：vllm/model_executor/layers/quantization/utils/nvfp4_utils.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/layers/quantization/utils/nvfp4_utils.py>)、[最新 Ascend：vllm_ascend/quantization/configs/modelopt_mxfp8_config.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/quantization/configs/modelopt_mxfp8_config.py>)、[最新 Ascend：vllm_ascend/quantization](<https://github.com/vllm-project/vllm-ascend/tree/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/quantization>)

### Gemma3 设备端图像归一化 · [vllm-project/vllm#64487](https://github.com/vllm-project/vllm/pull/64487)

Gemma3 支持 mm_device_do_normalize 和 BCHW 图像输入。

**已支持 · 已有等价能力 · 静态分析**。配套 Gemma3 已声明 supports_mm_device_do_normalize，通用输入归一化已支持 BCHW；FusedMMInputNorm.forward_oot 仍回退原生 PyTorch，设备无关接入路径已在源码中。

- 依赖或阻塞。当前结论是源码接通；实际 NPU 图像 dtype、processor 参数、模型变体与图编译精度仍需验证。
- 下一步。对固定图片比较 CPU processor 与 NPU normalize 的 pixel_values、embedding 和 logits。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/64487/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/1eec157dcd1d08f993cf8ab6a1f14438e21213a4/vllm/model_executor/layers/fusion/mm_input_norm.py>)、[配套 vLLM：vllm/model_executor/models/gemma3_mm.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/models/gemma3_mm.py>)、[配套 vLLM：vllm/model_executor/layers/fusion/mm_input_norm.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/layers/fusion/mm_input_norm.py>)

### DeepSeek-V4.1 metadata-only image EPD · [vllm-project/vllm#62802](https://github.com/vllm-project/vllm/pull/62802)

P/D 仅消费 image grid 和 encoder embedding 引用，减少重复图片预处理。

**部分支持 · 小范围适配 · 静态分析**。metadata-only processor 已在配套 vLLM；最新 Ascend DeepSeek-V4.1 wrapper 复用上游 processor，但自己的 _parse_and_validate_image_input 仍以 patches 为入口，embed_multimodal 未提供独立 image_embeds 分支。不能仅由上游 PR 已包含判为完整可用。

- 依赖或阻塞。需核对 EC 命中时是否绕过本地 embedding 计算，并补齐独立 embedding 引用、llm_grid、占位符及缺块回退契约。
- 下一步。对同一图片比较 raw image 与 metadata-only EPD，覆盖 EC 命中/缺失、token span 和 NPU 输出。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/62802/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/67791dd94d95c55060a351eebb46e29387891d5d/vllm/models/deepseek_v41/amd/vl_model.py>)、[配套 vLLM：vllm/models/deepseek_v41/common/mm_preprocess.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/models/deepseek_v41/common/mm_preprocess.py>)、[最新 Ascend：vllm_ascend/models/deepseek_v41/vl_model.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/deepseek_v41/vl_model.py>)、[最新 Ascend：vllm_ascend/ec_manager](<https://github.com/vllm-project/vllm-ascend/tree/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/ec_manager>)

### TRTLLM MoE Step5 SwiGLU · [vllm-project/vllm#65152](https://github.com/vllm-project/vllm/pull/65152)

TRTLLM BF16/NVFP4 backend 可消费 Step5 clamp 与激活参数。

**部分支持 · 已有等价能力 · 静态分析**。原 TRTLLM BF16/NVFP4 backend 仍不可在 NPU 运行，但最新 NPU fused MoE 显式分派 SWIGLUSTEP，AscendSwigluStepAndMul 有 Triton 与原生回退，并有 Step5 NPU 模型。就 Step5 激活语义已有等价实现。

- 依赖或阻塞。限目标支持的 Step5/量化组合；不包含 TRTLLM 或原始 NVFP4 checkpoint 的后端兼容。需匹配 clamp limit。
- 下一步。比较参考 SwiGLUStep 与 NPU fused MoE 的中间输出，覆盖默认和显式 clamp limit。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/65152/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/18538fef06e0f10010a800e11ec6a3283c8d5624/vllm/model_executor/layers/fused_moe/experts/trtllm_bf16_moe.py>)、[最新 Ascend：vllm_ascend/ops/fused_moe/moe_mlp.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/ops/fused_moe/moe_mlp.py>)、[最新 Ascend：vllm_ascend/ops/activation.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/ops/activation.py>)、[最新 Ascend：vllm_ascend/models/step5](<https://github.com/vllm-project/vllm-ascend/tree/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/step5>)、[最新 Ascend：tests/e2e/pull_request/two_card/test_activation.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/tests/e2e/pull_request/two_card/test_activation.py>)

### Rust stateless Responses API · [vllm-project/vllm#63902](https://github.com/vllm-project/vllm/pull/63902)

Rust frontend 提供 /v1/responses 流式与非流式输入输出。

**已支持 · 已有等价能力 · 静态分析**。配套 Rust routes 已接通 POST /v1/responses 及实现文件，当前 Dockerfile 也构建可选 Rust frontend。原报告需要同步的 stateless 流式/非流式能力已进入配套。

- 依赖或阻塞。需实际启用兼容 Rust frontend 并连接 NPU worker；本评估不额外承诺所有 stateful retrieve/cancel 行为。
- 下一步。用文本、工具和推理请求比较 Python/Rust NPU 服务的 Responses 事件及错误序列。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/63902/files>)、[配套 vLLM：rust/src/server/src/routes.rs](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/rust/src/server/src/routes.rs>)、[配套 vLLM：rust/src/server/src/routes/openai/responses.rs](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/rust/src/server/src/routes/openai/responses.rs>)、[最新 Ascend：Dockerfile](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/Dockerfile>)

### DeepSeek-V4.1 语言模型 LoRA · [vllm-project/vllm#57245](https://github.com/vllm-project/vllm/pull/57245)

LoRA 覆盖 grouped wo_a、compressor KV score 等语言层。

**部分支持 · 较大改造 · 静态分析**。上游 LoRA custom wrapper 已进入配套，最新 Ascend DeepSeek-V4.1 模型也声明 SupportsLoRA；但其 wo_a 仍是普通 ColumnParallelLinear，未查到与上游 grouped wo_a/compressor KV score 两个专用 LoRA wrapper 完整等价的映射。

- 依赖或阻塞。基础线性层 LoRA 不等于 PR 覆盖的全部自定义投影；还需接通 compressor/grouped 语义、packed 权重和 TP/EP/图执行。
- 下一步。从单个 grouped wo_a/compressor adapter 开始，比较 merged 参考、未 merged NPU 输出与 TP 切分。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/57245/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/a5d8174ea05f1092d4b20e926ed766a18490ac03/vllm/lora/layers/__init__.py>)、[配套 vLLM：vllm/lora/layers/custom_layer.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/lora/layers/custom_layer.py>)、[最新 Ascend：vllm_ascend/models/deepseek_v41/model.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/deepseek_v41/model.py>)、[最新 Ascend：vllm_ascend/models/deepseek_v41/compressor.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/deepseek_v41/compressor.py>)、[最新 Ascend：vllm_ascend/lora/utils.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/lora/utils.py>)、[最新 Ascend：vllm_ascend/core/recompute_scheduler.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/core/recompute_scheduler.py>)

### XPress 与 Acceptance Estimator · [vllm-project/vllm#65175](https://github.com/vllm-project/vllm/pull/65175)

XPress 返回 refine logits，使接受率估计器参与 draft 策略。

**未发现支持 · 较大改造 · 静态分析**。XPress+Estimator 已在配套上游实现，但最新 Ascend MRV2 factory 的内置映射仍没有 XPress qualname。已登记其他 drafter 或提供 custom_method 不构成该组合已支持的证据。

- 依赖或阻塞。需新增 NPU proposer/refine kernel、top-C 或全词表 logits 布局、估计器状态更新和图回放。
- 下一步。先核对 refined logits 行顺序，再比较估计接受率与真实接受率及动态策略。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/65175/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/44e70e086ad6ae6a0726d3d830c9c8eee5db884b/vllm/model_executor/models/qwen3_xpress.py>)、[配套 vLLM：vllm/model_executor/models/qwen3_xpress.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/models/qwen3_xpress.py>)、[最新 Ascend：vllm_ascend/worker/v2/spec_decode/__init__.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/worker/v2/spec_decode/__init__.py>)

### MRV2 Triton ReplaySSM · [vllm-project/vllm#65033](https://github.com/vllm-project/vllm/pull/65033)

Mamba ReplaySSM 设备端规划不再依赖 V1 CPU ring origin。

**部分支持 · 较大改造 · 静态分析**。配套已包含 Mamba Triton ReplaySSM 的 MRV2 planner；最新 NPU mamba_hybrid 也识别 replayssm 上下文，但这只说明部分状态生命周期接入，尚不足以确认 Mamba Triton kernel、planner、ring counter 和整条 MRV2 路径可用。

- 依赖或阻塞。GLM/KDA RecoverSSM 与 Mamba ReplaySSM 不是同一状态布局；需核对 NPU kernel override、slot reuse 和 checkpoint 提交。
- 下一步。在真正的 Mamba 模型比较开关前后 logprobs，并覆盖 prefix hit、拒绝、cache slot reuse 与图回放。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/65033/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/cf316179921e0470b4f4060899610d0da935aed7/vllm/config/vllm.py>)、[配套 vLLM：vllm/model_executor/layers/mamba/mamba_mixer2.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/layers/mamba/mamba_mixer2.py>)、[最新 Ascend：vllm_ascend/worker/v2/model_states/mamba_hybrid.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/worker/v2/model_states/mamba_hybrid.py>)、[最新 Ascend：vllm_ascend/triton_kernel_overrides.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/triton_kernel_overrides.py>)

### 辅助输出 indexer TopK 捕获与回放 · [vllm-project/vllm#65289](https://github.com/vllm-project/vllm/pull/65289)

返回 int32[tokens,sources,topk] 稀疏索引，并支持 SHM/Python/Rust 输出。

**未发现支持 · 较大改造 · 静态分析**。原 rl/aux-output 合入提交仍非当前配套祖先；配套 AuxOutput 与最新 Ascend indexer 中未查到 enable_return_indexer_topk 的完整捕获/输出/回放链。原分支 diff 的 main 同步内容仍不计入此特性。

- 依赖或阻塞。需 NPU indexer hook、DBO offset、int32 行布局、SHM 生命周期及 Python/Rust 输出和回放。
- 下一步。以 TP2 两个并发请求比对原始及回放索引、logits 与跨请求隔离。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/65289/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/562143ca7468ae161409db1a40b9505b8940fe68/vllm/config/aux_output.py>)、[配套 vLLM：vllm/config/aux_output.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/config/aux_output.py>)、[最新 Ascend：vllm_ascend/attention/indexer.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/attention/indexer.py>)、[最新 Ascend：vllm_ascend/models/deepseek_v41/indexer.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/deepseek_v41/indexer.py>)

### 在线 FP8/NVFP4 Fast Start 权重缓存 · [vllm-project/vllm#63672](https://github.com/vllm-project/vllm/pull/63672)

更多已预处理量化权重可以缓存后跳过重做处理直接重启。

**部分支持 · 较大改造 · 静态分析**。在线 FP8/CUTLASS NVFP4 Fast Start 已进入配套 vLLM，但最新 Ascend 量化路径仍使用自己的预处理和权重布局，未核实这些 GPU 缓存格式可被 NPU quant method 直接恢复。

- 依赖或阻塞。需定义 NPU 预处理持久化、派生 scales 恢复及芯片/算子/TP/EP 缓存键，防止错用跨环境 buffer。
- 下一步。对同一 NPU checkpoint 比较冷启与缓存重启的参数、scales、输出及启动时长。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/63672/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/44965a10974ee417f6f937eee207409462b2a0ab/vllm/model_executor/kernels/linear/scaled_mm/cutlass.py>)、[配套 vLLM：vllm/model_executor/layers/quantization/online/fp8.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/model_executor/layers/quantization/online/fp8.py>)、[最新 Ascend：vllm_ascend/quantization](<https://github.com/vllm-project/vllm-ascend/tree/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/quantization>)

### LFM2 ShortConv batch invariance · [vllm-project/vllm#62367](https://github.com/vllm-project/vllm/pull/62367)

LFM2 可启用 batch-invariant 推理，PLE ShortConv 仍拒绝。

**部分支持 · 小范围适配 · 静态分析**。配套 ShortConv backend 已声明 supports_batch_invariance=True，PLE 仍为 False；最新插件已有 LFM2-VL ShortConv 适配，但不能将该变体的可运行性或上游 GPU 测试扩展为全部 LFM2 NPU batch-invariant 保证。

- 依赖或阻塞。需确认 LFM2/LFM2-MoE 目标基座、NPU causal conv 数值顺序和其它层确定性。
- 下一步。以相同 prompt 覆盖不同 batch、排序和 prefix cache 命中，比较 greedy token 与 logits。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/62367/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/9226d6e59cd12ddd9a80b7d5ed37b16e186d29c6/vllm/v1/attention/backends/short_conv_attn.py>)、[配套 vLLM：vllm/v1/attention/backends/short_conv_attn.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/v1/attention/backends/short_conv_attn.py>)、[最新 Ascend：vllm_ascend/models/lfm2_vl.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/lfm2_vl.py>)、[最新 Ascend：vllm_ascend/batch_invariant.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/batch_invariant.py>)

### 请求渲染耗时 histogram · [vllm-project/vllm#60213](https://github.com/vllm-project/vllm/pull/60213)

按模型和 request_type 观察模板、tokenization 和多模态预处理耗时。

**已支持 · 已有等价能力 · 静态分析**。配套 OnlineRenderer/metrics 已包含 request_render_duration_seconds histogram 及 lazy 注册。该指标在 Python 渲染阶段观测，不依赖新增 NPU kernel；原报告的版本同步缺口已消除。

- 依赖或阻塞。统计的是渲染、tokenization 和多模态预处理，不是 NPU 执行时延；仍需确认实际服务使用此入口。
- 下一步。发 chat/completion 请求并检查 /metrics 的 model_name、request_type、count 和 sum。
- 证据。[上游合入差异](<https://github.com/vllm-project/vllm/pull/60213/files>)、[上游固定合入源码](<https://github.com/vllm-project/vllm/blob/43b8d05710700ed92996b3e604aeddfbf9884544/vllm/renderers/metrics.py>)、[配套 vLLM：vllm/renderers/metrics.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/renderers/metrics.py>)、[配套 vLLM：vllm/renderers/online_renderer.py](<https://github.com/vllm-project/vllm/blob/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/renderers/online_renderer.py>)

### DeepSeekRecipe 分步转换及会话前缀编码 · [sgl-project/sglang#47810](https://github.com/sgl-project/sglang/pull/47810)

调用方可先 convert 再切分会话，用 encode_conversation 保留 tools/schema/thinking 等配置。

**未发现支持 · 小范围适配 · 静态分析**。SGLang 分步 convert/encode_conversation 仍是不同前端 API；最新 vLLM renderer/tokenizer 的存在不能证明已有相同会话前缀语义。可在外围渲染层接入。

- 依赖或阻塞。需固定 deepseek-recipe 版本，保持 thinking_mode、tools/schema 与 effort_budget 在两步之间一致。
- 下一步。对多轮 tool/schema 会话比较完整编码与合法 prefix 编码的 token 前缀。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/47810/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/43878466720e97a5f3d026f7537038d6fafd4086/python/sglang/srt/parser/deepseek_recipe_renderer.py>)、[配套 vLLM：vllm/renderers](<https://github.com/vllm-project/vllm/tree/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/renderers>)、[配套 vLLM：vllm/tokenizers](<https://github.com/vllm-project/vllm/tree/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/tokenizers>)

### Paged Experts 自动驻留容量 · [sgl-project/sglang#47476](https://github.com/sgl-project/sglang/pull/47476)

根据静态显存预算先预留 KV，再自动选择可驻留专家 K。

**未发现支持 · 较大改造 · 静态分析**。检查最新 NPU MoE、worker 与配套 offload，未找到与 SGLang 单设备 Paged Experts 自动驻留 K 相同的完整实现。KV offload、EP/EPLB 和 host offload 不等价。

- 依赖或阻塞。仍需 expert 槽管理、按需 NPU 搬运/页入、量化布局与先 KV 后专家的预算联动。
- 下一步。在受限内存 MoE 上验证 K>=top-k、KV 容量承诺、页入次数和 OOM 行为。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/47476/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/8a0edcf799d06bdee8832356d382495e7fb50f22/python/sglang/srt/arg_groups/fields/exec_.py>)、[最新 Ascend：vllm_ascend/ops/fused_moe](<https://github.com/vllm-project/vllm-ascend/tree/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/ops/fused_moe>)、[最新 Ascend：vllm_ascend/models/host_offload.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/host_offload.py>)、[最新 Ascend：vllm_ascend/worker](<https://github.com/vllm-project/vllm-ascend/tree/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/worker>)

### Kimi-K3 NPU DCP 与 compact 通信 · [sgl-project/sglang#40825](https://github.com/sgl-project/sglang/pull/40825)

target MLA KV 按 page 分片，draft KV 保持复制，decode/verify 使用 compact AllToAll。

**部分支持 · 已有等价能力 · 静态分析**。最新 Kimi-K3 官方指南已给出 1M P/D：950DT Decode DCP8、A3 Decode DCP16，并配置七 token DSpark。NPU MLA CP 已处理 DCP-local KV/target verify 和片段归并，因此长上下文 DCP+推测目标已有可复用方案。

- 依赖或阻塞。限指南权重、镜像、MRV2、block/interleave 与 P/D 拓扑；不证明 SGLang 所有 DCP2/4/PP/draft 组合逐项等价，也不直接移植其 compact 通信 API。
- 下一步。按指南先跑 DCP1 与受支持 DCP 拓扑，覆盖长上下文、DSpark、空 query 和 P1到DN，比较输出与每 rank KV。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/40825/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/b8100b74bf4f6563f402c20a1e1af685cbd2246e/python/sglang/srt/arg_groups/model_hook.py>)、[最新 Ascend：docs/source/tutorials/models/Kimi-K3.md](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/docs/source/tutorials/models/Kimi-K3.md>)、[最新 Ascend：vllm_ascend/models/kimi_k3/kimi_k3.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/kimi_k3/kimi_k3.py>)、[最新 Ascend：vllm_ascend/attention/context_parallel/mla_cp.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/attention/context_parallel/mla_cp.py>)

### Kimi-K3 W4A16 CuTe DSL SiTU · [sgl-project/sglang#44148](https://github.com/sgl-project/sglang/pull/44148)

CuTe DSL NVFP4 MoE 支持 situ_beta 与 situ_linear_beta 激活。

**部分支持 · 目标基线不可用 · 静态分析**。最新 Kimi 与 NPU MoE 已有 SiTU beta/linear_beta 路径，可参考激活语义；但该 PR 指定的 CuTe DSL NVFP4 W4A16 backend 仍不能在 NPU 执行，不能把已有 SiTU 等同于完整量化后端。

- 依赖或阻塞。若仅需 SiTU 可验证现有 NPU 路径；若要求原 W4A16/NVFP4 组合，需独立量化和 kernel 方案。
- 下一步。按 NPU 支持的 Kimi checkpoint 比较 SiTU 参考公式与 fused MoE，再决定是否需要新的量化组合。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/44148/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/62f9f3f785f889822ab4e78d65de9997d0b58441/python/sglang/srt/layers/moe/moe_runner/flashinfer_cutedsl.py>)、[最新 Ascend：vllm_ascend/models/kimi_k3/kimi_k3.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/kimi_k3/kimi_k3.py>)、[最新 Ascend：vllm_ascend/ops/fused_moe/moe_mlp.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/ops/fused_moe/moe_mlp.py>)

### gfx950 deterministic 模式 AITER decode · [sgl-project/sglang#44489](https://github.com/sgl-project/sglang/pull/44489)

gfx950 非 MLA、无推测解码等受限组合可显式选择 AITER decode。

**部分支持 · 已有等价能力 · 静态分析**。最新 Ascend 仍有 batch-invariant 运算和 attention 支持，可实现同类确定性目标，不需要移植 gfx950 AITER decode。具体模型与低精度组合的确定性范围独立于 SGLang。

- 依赖或阻塞。AITER 本身不可用于 NPU；不能泛化 MLA、spec decode、SWA/5D pool 或任意量化组合。
- 下一步。在目标支持矩阵内比较不同 batch/顺序的 greedy token 与 logits。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/44489/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/cbfc0932e3be191e8bbb0873cac35c8ceb65313b/python/sglang/srt/arg_groups/overrides.py>)、[最新 Ascend：vllm_ascend/batch_invariant.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/batch_invariant.py>)、[最新 Ascend：vllm_ascend/attention/attention_v1.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/attention/attention_v1.py>)

### 950 NPU ModelSlim MLA 静态 FP8 KVCache · [sgl-project/sglang#46921](https://github.com/sgl-project/sglang/pull/46921)

DeepSeekV3/KimiK3 使用 Q_FP8_DYNAMIC_KV_FP8，接通 MLAProlog、FIA v2 与 FP8 cache。

**部分支持 · 小范围适配 · 静态分析**。最新 NPU MLA 继续具有 FP8_ATTENTION gate、FAKQuant scales、FIA v2 和 Kimi draft FP8 分支，但 ModelSlim 配置未查到同名 Q_FP8_DYNAMIC_KV_FP8 recipe。最新 MXFP8/HIF8 C8 也不能替代这一静态 FP8 recipe。

- 依赖或阻塞。限具备 FP8 attention 的 950；还需转换 scale 命名、latent FP8/RoPE BF16、tile32 与图输出 dtype。SGLang Kimi 精度示例叠加 #47811。
- 下一步。在同型号 950 上先验证 scales/页布局，再比较 BF16/FP8 精度、FIA 耗时与图回放。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/46921/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/99fd01047d67bb249641a8e50282a1a5218afc63/python/sglang/srt/hardware_backend/npu/attention/ascend_backend.py>)、[最新 Ascend：vllm_ascend/attention/mla_v1.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/attention/mla_v1.py>)、[最新 Ascend：vllm_ascend/quantization/methods/kv_cache/kv_c8.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/quantization/methods/kv_cache/kv_c8.py>)、[最新 Ascend：vllm_ascend/quantization/configs/modelslim_config.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/quantization/configs/modelslim_config.py>)

### Rust router MiniMax-M3/M3.1 渲染 · [sgl-project/sglang#47119](https://github.com/sgl-project/sglang/pull/47119)

通过 sglang-processor 识别模型及 checkpoint Jinja template，构建 MiniMax 请求。

**部分支持 · 小范围适配 · 静态分析**。最新 MiniMax-M3.1 指南已改为 main/v0.32.0rc 支持，插件也注册了 MiniMax 模型，原报告的“源码未合入”限制已消除。但 SGLang Rust processor 的 Jinja 渲染仍需映射到 vLLM 前端。

- 依赖或阻塞。需对齐 checkpoint template、bool truthiness、tool/message dump、content-format 和 tokenizer；原始 NVFP4 权重仍不可直接加载 NPU。
- 下一步。固定同一 tokenizer/template 比较 SGLang Rust、Python 与 vLLM 渲染 token IDs。
- 证据。[上游合入差异](<https://github.com/sgl-project/sglang/pull/47119/files>)、[上游固定合入源码](<https://github.com/sgl-project/sglang/blob/4387a94cf218ba870474d7a2a40a632bc4975798/rust/sglang-processor/src/render/models/minimax_m3.rs>)、[最新 Ascend：docs/source/tutorials/models/MiniMax-M3.1-Flash.md](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/docs/source/tutorials/models/MiniMax-M3.1-Flash.md>)、[最新 Ascend：vllm_ascend/models/__init__.py](<https://github.com/vllm-project/vllm-ascend/blob/4a2aebd752ca10e49a6758e3c6e7dbfcff442069/vllm_ascend/models/__init__.py>)、[配套 vLLM：vllm/renderers](<https://github.com/vllm-project/vllm/tree/65ada0c40e18d1100deee9c3deb351326a309e82/vllm/renderers>)


### 特性 PR 适配分级汇总

以下按本报告指定的 Ascend 基线评估，每个特性 PR 一行。分级来自本节证据的静态分析，不代表目标环境实测；混合 PR 按接通完整能力所需的最高难度归级，单独可复用的部分在表中说明。

“无需适配”表示已有同类能力可复用，仍须核对模型、芯片、镜像和配置；“低难度”主要涉及上游版本同步、配置及设备无关接口；“中难度”涉及局部接口、元数据、权重格式或已有 NPU 路径的对接；“高难度”涉及算子、执行器、分布式通信、内存生命周期或缺失模型/管线的较大改造。“无法适配（原实现）”限于绑定其他设备后端的原实现，同类能力可另行设计 NPU 方案；缺少模型或管线不能单独作为无法适配的依据。“待复核”表示现有证据不足以判断难度。低难度项仍需升级或回移，不能视为报告日基线已支持。

| 特性 PR | 特性 | 适配等级 | 主要依据与边界 |
| --- | --- | --- | --- |
| [vllm-project/vllm#63103](https://github.com/vllm-project/vllm/pull/63103) | Token-in/token-out 流式 derender | 无需适配 | 配套已接通流式 derender；无需再同步该前端增量，仍需核对解析器、隐藏 reasoning、n>1 和取消行为。 |
| [vllm-project/vllm#62270](https://github.com/vllm-project/vllm/pull/62270) | gfx942 MiniMax FP8 indexer cache | 无需适配 | 最新 NPU MiniMax 已有 FP8 indexer/attention 路径；限支持 FP8_ATTENTION 的芯片和适配权重，不继承 gfx942 组合。 |
| [vllm-project/vllm#61609](https://github.com/vllm-project/vllm/pull/61609) | FlashMLA sparse BF16 KV 的 DCP | 无需适配 | 复用已有 NPU SFA/DSA context-parallel 能力；需按实际模型核对 BF16 KV 与 DCP/PCP，不移植 FlashMLA。 |
| [vllm-project/vllm#64487](https://github.com/vllm-project/vllm/pull/64487) | Gemma3 设备端图像归一化 | 无需适配 | 配套 Gemma3/BCHW 归一化和 forward_oot 原生回退已接通；目标模型、像素 dtype 及精度仍需验证。 |
| [vllm-project/vllm#65152](https://github.com/vllm-project/vllm/pull/65152) | TRTLLM MoE Step5 SwiGLU | 无需适配 | 最新 NPU MoE/Step5 已有 SWIGLUSTEP、clamp 和回退，可复用激活语义；不包含原 TRTLLM/NVFP4 后端。 |
| [vllm-project/vllm#63902](https://github.com/vllm-project/vllm/pull/63902) | Rust stateless Responses API | 无需适配 | 配套已提供 Rust stateless Responses 及构建入口；需启用兼容 Rust frontend 并联调 NPU worker。 |
| [vllm-project/vllm#60213](https://github.com/vllm-project/vllm/pull/60213) | 请求渲染耗时 histogram | 无需适配 | 配套已提供设备无关的 renderer histogram/lazy 注册；实际服务仍需核对入口、标签和计数。 |
| [sgl-project/sglang#40825](https://github.com/sgl-project/sglang/pull/40825) | Kimi-K3 NPU DCP 与 compact 通信 | 无需适配 | 最新指南已有 950DT DCP8/A3 DCP16 的长上下文 P/D+DSpark；限指南模型、镜像及拓扑，不泛化全部 SGLang 组合。 |
| [sgl-project/sglang#44489](https://github.com/sgl-project/sglang/pull/44489) | gfx950 deterministic 模式 AITER decode | 无需适配 | 确定性目标可复用 Ascend batch-invariant 路径；按实际模型/量化范围验证，不移植 AITER。 |
| [vllm-project/vllm#63420](https://github.com/vllm-project/vllm/pull/63420) | Mooncake Store selective lease | 中难度 | selective lease 已在配套，需另接 NPU AscendStore/Mooncake 的 probe、load-set、租约和 eviction 语义。 |
| [vllm-project/vllm#65291](https://github.com/vllm-project/vllm/pull/65291) | 无 trainer 权重更新和源码快照工具 | 中难度 | 原工具仍在专用分支，但最新 HCCL/NPU IPC/trainer 引擎可复用；需替换 CUDA/NCCL publisher 及对齐 manifest/事务。 |
| [vllm-project/vllm#64096](https://github.com/vllm-project/vllm/pull/64096) | KV connector lookahead block hash | 中难度 | 配套已有 capability 接口，但 AscendStore 明确返回 False；需协调器及 store/lookup mask 一起接通。 |
| [vllm-project/vllm#62802](https://github.com/vllm-project/vllm/pull/62802) | DeepSeek-V4.1 metadata-only image EPD | 中难度 | 上游 processor 已有 metadata-only，Ascend 自有 wrapper 仍以 patches 为入口；需联调 embedding 引用和 EC 命中/缺块。 |
| [vllm-project/vllm#62367](https://github.com/vllm-project/vllm/pull/62367) | LFM2 ShortConv batch invariance | 中难度 | 上游 ShortConv 确定性标记已纳入，需验证完整 LFM2 NPU 模型及卷积顺序；LFM2-VL 不能证明所有变体。 |
| [sgl-project/sglang#47810](https://github.com/sgl-project/sglang/pull/47810) | DeepSeekRecipe 分步转换及会话前缀编码 | 中难度 | 需在 vLLM 外围渲染中对接分步 API，保持 recipe 版本、thinking/tools/schema 和 effort_budget 一致。 |
| [sgl-project/sglang#46921](https://github.com/sgl-project/sglang/pull/46921) | 950 NPU ModelSlim MLA 静态 FP8 KVCache | 中难度 | 复用现有 MLA FP8/FAKQuant/FIA v2，仍需 recipe、scale、latent/RoPE dtype 和页布局对齐；限支持 FP8 的 950。 |
| [sgl-project/sglang#47119](https://github.com/sgl-project/sglang/pull/47119) | Rust router MiniMax-M3/M3.1 渲染 | 中难度 | MiniMax-M3.1 源码支持已合入，仍需 Rust/Jinja/tokenizer 对齐；原 NVFP4 checkpoint 不能直接加载。 |
| [vllm-project/vllm#64475](https://github.com/vllm-project/vllm/pull/64475) | NVFP4 KV head 连续页的 NIXL TP 重分片 | 高难度 | NIXL 重分片虽已进配套，仍需独立定义 NPU 量化页的 head 切片、布局和 P/D 注册；NVFP4 权重不能直接加载。 |
| [vllm-project/vllm#62966](https://github.com/vllm-project/vllm/pull/62966) | 服务端强制 watermark 请求标志 | 高难度 | enforce 配置已纳入，但 NPU rejection sampler 明确拒绝 watermark；完整采样水印链仍需改造。 |
| [vllm-project/vllm#60339](https://github.com/vllm-project/vllm/pull/60339) | MRV2 GPU suffix 推测解码 | 高难度 | 配套 GPU suffix 已存在，但最新 Ascend MRV2 未登记内置 suffix；需 corpus matcher、状态和图捕获适配。 |
| [vllm-project/vllm#61795](https://github.com/vllm-project/vllm/pull/61795) | UMBP node-local standalone server | 高难度 | UMBP standalone 仍依赖 HIP IPC；需重做 NPU 数据面、共享 pool ownership 和故障/关闭协议。 |
| [vllm-project/vllm#64312](https://github.com/vllm-project/vllm/pull/64312) | ModelOpt CSF 压缩 NVFP4 scales | 高难度 | CSF 解码已进配套，NVFP4 权重/scale 到 NPU MoE 的消费链仍需转换和 TP/EP 验证。 |
| [vllm-project/vllm#57245](https://github.com/vllm-project/vllm/pull/57245) | DeepSeek-V4.1 语言模型 LoRA | 高难度 | 已有 SupportsLoRA 和基础线性层，grouped wo_a/compressor 专用 wrapper 仍未证实等价，需模型与 kernel 适配。 |
| [vllm-project/vllm#65175](https://github.com/vllm-project/vllm/pull/65175) | XPress 与 Acceptance Estimator | 高难度 | 最新 Ascend MRV2 映射没有 XPress；需 refine kernel、logits 布局、Estimator 状态及图回放。 |
| [vllm-project/vllm#65033](https://github.com/vllm-project/vllm/pull/65033) | MRV2 Triton ReplaySSM | 高难度 | 已见部分 MRV2 replayssm 生命周期接入，不能证明 Mamba planner/kernel/ring 全链可用；KDA RecoverSSM 不等价。 |
| [vllm-project/vllm#65289](https://github.com/vllm-project/vllm/pull/65289) | 辅助输出 indexer TopK 捕获与回放 | 高难度 | rl/aux-output 合入提交仍非配套祖先；需 NPU indexer hook、DBO offset、SHM 输出与回放。 |
| [vllm-project/vllm#63672](https://github.com/vllm-project/vllm/pull/63672) | 在线 FP8/NVFP4 Fast Start 权重缓存 | 高难度 | GPU Fast Start 已纳入，但 NPU 量化预处理、派生 scale、跨进程恢复及环境缓存键仍需独立契约。 |
| [sgl-project/sglang#47476](https://github.com/sgl-project/sglang/pull/47476) | Paged Experts 自动驻留容量 | 高难度 | 仍无同等自动 resident-K expert paging；需槽管理、按需 NPU 搬运和 KV/专家预算联动。 |
| [vllm-project/vllm#64448](https://github.com/vllm-project/vllm/pull/64448) | AMD MiniMax DSpark7 NVFP4 indexer CP | 无法适配（原实现） | 原 gfx950/NVFP4 indexer CP 不能在 NPU 运行；已有 MiniMax DSpark7 不等于同一 TP4 CP 后端。 |
| [vllm-project/vllm#65050](https://github.com/vllm-project/vllm/pull/65050) | SM110 CuteDSL GDN prefill | 无法适配（原实现） | 原实现绑定 SM110/CUDA13/CuteDSL；NPU 应另用自己的 GDN 算子，不能仅修改硬件 gate。 |
| [sgl-project/sglang#44148](https://github.com/sgl-project/sglang/pull/44148) | Kimi-K3 W4A16 CuTe DSL SiTU | 无法适配（原实现） | 已有 NPU SiTU 不等于 CuTe DSL NVFP4 W4A16 backend；原后端不可运行，完整量化组合需另行设计。 |

共 **31 个特性 PR**：无需适配 **9** 个、低难度 **0** 个、中难度 **8** 个、高难度 **11** 个、无法适配（原实现） **3** 个、待复核 **0** 个。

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
