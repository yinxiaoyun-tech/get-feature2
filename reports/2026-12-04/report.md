# 上游推理特性日报 · 2026-12-04

统计时区为 `Asia/Shanghai`。GitHub 合入时间窗口为 `[2026-12-03T16:00:00Z, 2026-12-04T16:00:00Z)`（UTC）。

对比基线取 2026-12-04 结束前 vLLM-Ascend 官方 `main` 第一父链的最后一个提交：Ascend SHA `f816cc746c8dc68d022999ae3fa7ff51038c5f71`（提交时间 2026-12-04T23:28:26+08:00）。该快照的 `.github/vllm-main-verified.commit` 固定配套 vLLM `65ada0c40e18d1100deee9c3deb351326a309e82`（提交时间 2026-11-24T16:31:45Z）。镜像依赖 PyTorch 2.10.0、torch_npu 2.10.0.post7、triton-ascend 3.6.0.post2、Transformers 5.19.0，910B 默认 Dockerfile 的 CANN 基础镜像为 `9.3.0_20261203200000-910b-ubuntu22.04-py3.12`；实际部署镜像、芯片型号和用户硬件未知，结论来自对固定源码、文档与既有测试代码的静态核查。

[当日 vLLM-Ascend main 提交](<https://github.com/vllm-project/vllm-ascend/commit/f816cc746c8dc68d022999ae3fa7ff51038c5f71>)、[当日 CI 固定配套 vLLM](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/.github/vllm-main-verified.commit>)、[配套 vLLM 提交](<https://github.com/vllm-project/vllm/commit/65ada0c40e18d1100deee9c3deb351326a309e82>)、[当日 Ascend 依赖清单](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/requirements.txt>)、[当日 910B 默认 Dockerfile](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/Dockerfile>)、[vLLM-Ascend 官方版本策略](<https://docs.vllm.ai/projects/ascend/en/latest/community/versioning_policy.html>)

- 两仓库共合入 203 个 PR。vLLM 的 95 个 PR 均合入 main。SGLang 的 108 个 PR 中，101 个合入 main，3 个合入 amd_march，4 个合入 sglang-miles。
- 北京时间整日窗口与上下午分段各查询一次，两仓库计数一致（vLLM 41+54=95，SGLang 56+52=108），未发现搜索截断或不完整结果；203 项均取得可读 diff。
- 标题、正文、标签和合入时间取自 GitHub 搜索。main 分支的合并 SHA 取自官方 Git 历史，其余 7 个取自各 PR 页面的合入事件。归档中的 203 份公开 diff 均可读，PR 详情接口的 head SHA 和变更文件总数尚未取得。 汇总表的「元数据缺失」按未取得合并 SHA 的条目计数。
- 新增运行方式、模型兼容及工程能力计为特性；验证既有部署、文档、依赖与 CI 归为维护；仅加速既有路径的变更归为性能。
- 配套 vLLM 固定在 2026-11-24 的提交，早于当日所有 vLLM PR 的合入提交。上游同步后的接入方式逐项评估，已有的 Ascend 实现按所覆盖的模型、后端和执行路径判定。
- 性能证据与目标环境分开记录：上游同条件对照、诊断测试、历史数据或模拟负载按各自限制分级；本次未在用户的 vLLM-Ascend 环境执行任何基准。

| 仓库 | 查询状态 | 合入 | 差异可读 | 元数据缺失 | 特性 | 性能增强 | 修复 | 维护 | 重构 | 移除 | 待复核 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `vllm-project/vllm` | 完成 | 95 | 95 | 0 | 22 | 21 | 25 | 23 | 4 | 0 | 0 |
| `sgl-project/sglang` | 完成 | 108 | 108 | 0 | 21 | 20 | 25 | 31 | 11 | 0 | 0 |

## 适配优先项

- 可直接回落到 Ascend 的两条上游修复：HiSparse 常驻表改为按字段打包后消除 CANN `161002 reshape` 失败（950DT 上 HTTP 500→200，Ascend 直接复用 core 的 hisparse runtime，升版即得） [vLLM #71267](https://github.com/vllm-project/vllm/pull/71267)；Mooncake Store 保存长度未截断到真实 token 数，Ascend 的 `ascend_store/pool_scheduler.py` 存在同形缺陷，需自发补丁 [vLLM #68262](https://github.com/vllm-project/vllm/pull/68262)。
- 三个同步阻塞项需在升级配套 vLLM 前处理：kv_offload 把 `gpu_worker.py` 改名为 `worker.py` 并改 `compute_sub_block_ptrs` 签名，Ascend `kv_offload/native/cpu_npu.py` 会直接 ImportError [vLLM #70073](https://github.com/vllm-project/vllm/pull/70073)；Mamba 检查点规划移到调度器后，`patch_mamba_manager.py` 重写的方法签名只到 `prefill_end` 会 TypeError [vLLM #70994](https://github.com/vllm-project/vllm/pull/70994)；packed logprobs 按前插前下标计算行区间，Ascend recompute 调度器把合成 output 插到 `outputs[0:0]` 会错位 [vLLM #67506](https://github.com/vllm-project/vllm/pull/67506)。
- vLLM 将 Transformers 依赖上限从 <5.25.0 放宽到 <5.26.0，最低版本仍为 5.16.1，CI 锁定 5.25.1，Ascend 基线使用 5.19.0 [vLLM #71120](https://github.com/vllm-project/vllm/pull/71120)。在 2 张 Intel Arc Pro B65 上，SGLang 把 Gemma4 MoE 的 FP8 量化前移到权重加载，加载时间从 50.4–81.4 秒降到 15.7 秒，加载峰值宿主机内存由 19–29 GiB 降到 11 GiB。Ascend 的对应加载路径仍需评估 [SGLang #52960](https://github.com/sgl-project/sglang/pull/52960)。
- Ascend 基线已覆盖自身 HiSparse 运行路径 [vLLM #60358](https://github.com/vllm-project/vllm/pull/60358)。预分发量化和 DSpark 堆叠 WKV 投影在基线中有对应实现，工作流仍为待评估 [vLLM #61962](https://github.com/vllm-project/vllm/pull/61962) · [vLLM #71581](https://github.com/vllm-project/vllm/pull/71581)。AITER FA 的 host sync 优化可作为检查 Ascend CPU 长度镜像回退路径的线索 [vLLM #69378](https://github.com/vllm-project/vllm/pull/69378)。
- 量化 LoRA MoE 是当日最集中的缺口：SGLang 用 7 个连续 PR 补齐 NV 侧 MXFP8/MXFP4 专家 LoRA 与启动期 runner 选择，DeepSeek-V4/V4.1 路由专家 LoRA 则合入 sglang-miles 分支，Ascend 的 `lora/quant_moe.py` 只注册 W8A8、且 Fused MC2 明确不支持 LoRA [SGLang #51917](https://github.com/sgl-project/sglang/pull/51917) · [SGLang #51923](https://github.com/sgl-project/sglang/pull/51923) · [SGLang #51400](https://github.com/sgl-project/sglang/pull/51400)。
- 本日 35 个特性/性能条目判为「无法适配（原实现）」，集中在 ROCm gfx942/gfx950、Intel XPU、CUDA copy engine 与 NVIDIA 专有 kernel（FlyDSL、AITER、Marlin、CuteDSL 融合选择器）。这些 PR 正文的上游加速比不能作为 Ascend 可期收益，其中 MoE 分组 GEMM、LoRA 融进 GMM epilogue、SP 分片去噪等思路仍可另设计 NPU 方案 [vLLM #68033](https://github.com/vllm-project/vllm/pull/68033) · [SGLang #53801](https://github.com/sgl-project/sglang/pull/53801)。

## 特性与 Ascend 评估

### SDSA decode context parallelism · [vllm-project/vllm#71276](https://github.com/vllm-project/vllm/pull/71276)

BF16 K/V 下 SDSA 层把 K/V 与 indexer key 按 position 分片到各 DCP rank（每个 key 只存一份，不再每 rank 一份），decode 跨 rank 取精确全局 Top-K 再用 DCP combine 按 LSE 合并 partial 输出；prefill 把各 rank 的页 gather 成 TP 页布局后跑原 TP 路径。FP8/NVFP4 K/V 在 DCP 下启动即被拒绝，DCP 关闭时行为不变。

**未发现支持 · 目标基线不可用 · 静态分析**。在 当日 Ascend 基线快照 全仓 grep nemotron / sdsa 无任何命中，说明模型与 SDSA 后端都不在基线内；Ascend 的 DCP 实现只服务 MLA 与 SFA（A2/A3/950 均有支持表），文档明确 GQA/MQA 目标不支持 DCP，也没有 SDSA 这类共享 K/V 的稀疏 decode 的 NPU 算子，因此不是「已有等价能力」。

- 依赖或阻塞。缺 Nemotron Shortcut 模型接入，以及 SDSA 稀疏 decode attention 在 NPU 上的算子（FlashInfer trtllm-gen FMHA / CuteDSL 融合选择器 / NVFP4 indexer 均无等价实现）。
- 下一步。先确认 triton-ascend 能否跑通 vllm_ascend/attention/sfa_v1.py 的 top-k 稀疏 decode 路径，再评估复用 dcp_utils 的 position 分片与全局 Top-K 合并。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71276/files>)、[对照实现（mla_cp.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/context_parallel/mla_cp.py>)、[对照实现（dsa_v41_cp.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/context_parallel/dsa_v41_cp.py>)、[对照实现（dcp_utils.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/dcp_utils.py>)、[对照实现（sfa_v1.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/sfa_v1.py>)

### SDSA 索引器 workspace 尺寸上界 · [vllm-project/vllm#71276](https://github.com/vllm-project/vllm/pull/71276)

长 max_model_len 配默认 --max-num-seqs 与 MTP 时，两个原本按 max_num_seqs*(1+num_speculative_tokens)*max_model_len 定尺寸的索引器缓冲不再撑爆 KV 空间：融合选择器按 panel 逐批 gather 阈值样本，dense decode 选择器在 2 GiB 预算内按整请求分块打分，服务因此可以启动（每 GPU KV 约 6 倍）。

**未发现支持 · 目标基线不可用 · 静态分析**。分块逻辑写在 nemotron_shortcut 的 sdsa/backend.py 与 prefill.py 内，是模型私有实现；Ascend 侧既无该模型也无 SDSA 索引器，grep 不到对应 workspace 尺寸推导，无法判定 Ascend 的稀疏索引器是否存在同类无界分配问题（Ascend 走 indexer_kpool / sfa 自有路径）。

- 依赖或阻塞。需要先有 SDSA 模型才能验证；另外 Ascend 自有稀疏 indexer 的 workspace 上界需另做核查，不能假定本 PR 的结论成立。
- 下一步。在 Ascend 侧 grep vllm_ascend/attention/indexer.py 与 indexer_kpool.py 中按 max_num_seqs*max_model_len 定尺寸的缓冲，确认长上下文 + 大 max-num-seqs 下是否有同类启动失败。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71276/files>)、[对照实现（indexer.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/indexer.py>)、[对照实现（indexer_kpool.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/indexer_kpool.py>)

### ROCm MXFP4 MoE 路由专家捕获 · [vllm-project/vllm#70889](https://github.com/vllm-project/vllm/pull/70889)

在 ROCm 上对 gpt-oss 类 MXFP4 MoE 的三个 monolithic 后端（OAITriton、AITER_MXFP4_BF16、AITER_MXFP4_FP8）都能返回 choices[].routed_experts，供 RL 侧做路由回放；EP/DP 组合下也可用。

**部分支持 · 证据不足 · 已有测试证据**。AscendRoutedExperts 与 collect_local_routing_rows 已支持还原 DP/TP/SP 下的 token 行，Qwen3-30B-A3B 和 Qwen3.5-35B-A3B 的 BF16 路由捕获已有测试。Ascend 的 W4A16 MXFP4 路径与上游 ROCm monolithic 后端不同，现有测试没有验证同一量化与 EP 组合。

- 依赖或阻塞。gpt-oss（MXFP4）+ EP + capture 的组合在 NPU 上未验证：快照内 e2e 只覆盖 Qwen3 系列 bf16 MoE，且 capture 由 AuxOutput connector 承载、只在 V2 model runner 集成（V1 不再服务 R3）。
- 下一步。在支持该 MXFP4 路径的 Ascend 设备上用 gpt-oss-20b、EP 和 V2 runner 开启路由专家返回，核对结果维度、token 行和请求间一致性。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/70889/files>)、[对照实现（routed_experts_capture.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/ops/fused_moe/routed_experts_capture.py>)、[对照实现（fused_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/ops/fused_moe/fused_moe.py>)、[对照实现（w4a16_mxfp4.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/wna16/w4a16_mxfp4.py>)、[对照实现（test_moe_routing_replay.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/tests/e2e/pull_request/two_card/rlhf/consistency/test_moe_routing_replay.py>)

### 分层草稿 LM head（Gemma4/NemotronH MTP） · [vllm-project/vllm#67300](https://github.com/vllm-project/vllm/pull/67300)

草稿头只在 top-K 个词表簇（每簇 `vocab_size/num_centroids` 行）里打分，词表权重保持原始顺序，`get_top_tokens` 还能不分配全词表 logits；Gemma4 MTP 由此获得融合实现，NemotronH MTP 从「只有 dense 草稿头」变为可选用分层头。

**未发现支持 · 随上游版本接入 · 静态分析**。Ascend 快照里没有任何 `hierarchical_lm_head`/`HierarchicalLMHead`/`use_ordered_embeddings`/`masked_embedding` 命中，也没有 NPU 侧测试；不过承载路径已存在——`vllm_ascend/worker/v2/spec_decode/gemma4/speculator.py` 的 `AscendGemma4Speculator` 继承上游 `Gemma4Speculator`，草稿模型仍是上游 `gemma4_mtp`，所以配套 vLLM 升级后该头会被构造出来并在 NPU 上执行。前提是配套 vLLM（65ada0c4, 2026-11-24）尚不含此 PR 的 `hierarchical_lm_head.py`。

- 依赖或阻塞。配套 vLLM 版本未包含该实现；`torch.compile(fullgraph=True)` 在 Ascend 上是否真图化、`scatter_`/`finfo.min` 在全图模式下的支持度未验证；NemotronH 侧的 TP=1 与非量化词表约束会限制 Ascend 常见部署形态。
- 下一步。升级配套 vLLM 后，在 Atlas A2/A3 上用 `google/gemma-4-E4B-it` + 官方 assistant 起 7 draft token 的 MTP 服务，对比 `use_ordered_embeddings` 开/关的 TPOT 与接受长度，同时抓一次 `torch.compile` 是否发生 graph break/回退。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/67300/files>)、[对照实现（speculator.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/spec_decode/gemma4/speculator.py>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/spec_decode/__init__.py>)

### Inkling 2 Small 在 AMD Instinct 可服务 · [vllm-project/vllm#67685](https://github.com/vllm-project/vllm/pull/67685)

单节点 4×MI355X（TP4）或 8×MI300X（TP8）即可跑图文输入、1M 上下文的 MoE 模型，支持 7 个 draft token 的 DSpark、完整 decode CUDA graph、reasoning 与 tool-call parser，KV 可容纳 1.9M token。

**未发现支持 · 较大改造 · 静态分析**。Ascend 快照（vllm-ascend @ f816cc7）里 grep 不到 inkling 相关代码、模型注册或测试；上游 NVIDIA 实现（#67325）与本次 ROCm 实现都放在 `vllm/models/inkling2/{nvidia,amd}/` 的设备专用子包内，NPU 两个包都用不了，Ascend 也没有对应的 Triton/Ascend C 算子。

- 依赖或阻塞。缺模型接入（配置、processor、权重映射）与全部 NPU 算子：相对位置偏置分页 attention、MXFP8 grouped GEMM、short-conv/attn-res/vision；另需 MXFP8 checkpoint 的权重加载与量化元数据对接。
- 下一步。先确认业务是否需要 Inkling 2；若需要，按 Ascend 模型接入流程先补共享 config/权重映射，在 Atlas A2 上用最小文本路径（单层前向 + 小 checkpoint）验证 attention 与 MoE 两个算子，再谈整模型与 DSpark。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/67685/files>)

### InternVL 设备侧归一化 · [vllm-project/vllm#71335](https://github.com/vllm-project/vllm/pull/71335)

开启后 processor 只发 `uint8` tile，ViT 前在设备上做 `(x/255-mean)/std`，省掉 Host 侧 ToTensor+Normalize 与一份浮点像素的 H2D 传输；图像与视频、eager 与 encoder graph 捕获均覆盖，且默认开启。

**未发现支持 · 随上游版本接入 · 静态分析**。Ascend 已有该开关的通用基础设施：`FusedMMInputNorm`/`IdentityInputNorm`/`build_mm_input_norm` 被 `vllm_ascend/models/qwen3_5_vl.py`、`glm5next/model.py`、`gemma4_mm.py`、`kimi_k3` 使用，`validate` 与 `forward_oot` 回退链在 `tests/ut/patch/worker/test_patch_mm_input_norm.py` 有单测；但配套 vLLM（65ada0c4, 2026-11-24）的 `internvl.py` 里还没有 `supports_mm_device_do_normalize`，Ascend 也没有 InternVL 专用补丁。

- 依赖或阻塞。配套 vLLM 未包含 #71335；InternVL 在 Ascend 支持矩阵（`docs/source/user_guide/support_matrix/supported_models.md`）中没有条目，tutorial 标注 v0.30.0 起停止支持，意味着即使接上开关也没有现行回归保障。
- 下一步。把配套 vLLM 升到含 #71335 的提交后，在 Atlas A2 上用 `OpenGVLab/InternVL3-1B` 跑 `tests/models/multimodal/processing/test_internvl.py -k mm_device_do_normalize` 同构用例：对比开/关时的 `pixel_values_flat` 与 ViT 输入逐位结果，再补一次 TTFT 与 H2D 字节数对比。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71335/files>)、[对照实现（qwen3_5_vl.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/qwen3_5_vl.py>)、[对照实现（model.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/glm5next/model.py>)、[对照实现（gemma4_mm.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/gemma4_mm.py>)、[对照实现（test_qwen3_5_vl_preprocess.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/tests/ut/models/test_qwen3_5_vl_preprocess.py>)、[对照实现（test_patch_mm_input_norm.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/tests/ut/patch/worker/test_patch_mm_input_norm.py>)

### XPU 原生量化 MoE LoRA · [vllm-project/vllm#61310](https://github.com/vllm-project/vllm/pull/61310)

在 Intel XPU 上用 --enable-lora 服务 per-tensor FP8、128-block FP8、INT4 W4A16（以及更早已接入的 MXFP4）MoE 专家，保持原生融合专家后端，精度与 TPOT 都优于 Triton 回退路径

**部分支持 · 已有等价能力 · 静态分析**。Ascend 有自研的量化 MoE LoRA：vllm_ascend/lora/fused_moe.py 里的 AscendMoELoRAContext、moe_lora_apply_w13/w2 与 AllGather/AllToAll 两套 routing 恢复，配合 vllm_ascend/lora/quant_moe.py 的 register_quant_moe_lora_impl。但覆盖面不同：XPU 覆盖 FP8/block-FP8/INT4 W4A16/MXFP4，Ascend 只注册了 QuantType.W8A8（dynamic int8），且 Ascend 路径要求关闭 EPLB 与 additional_config.enable_fused_mc2（见 _assert_ascend_moe_lora_supported）。

- 依赖或阻塞。Ascend 侧缺少 FP8 / INT4 W4A16 等量化类型的 MoE LoRA 注册实现；EPLB 与 fused_mc2 与该路径互斥。
- 下一步。在 Ascend 上用一份 block-wise FP8 量化 MoE 模型 + 专家 LoRA 起服务，确认是报 unsupported 还是回退到非融合 experts，据此决定是否给 quant_moe.py 补 FP8 注册。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/61310/files>)、[对照实现（fused_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/fused_moe.py>)、[对照实现（quant_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/quant_moe.py>)、[对照实现（routed_experts.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/ops/fused_moe/routed_experts.py>)

### Rust 前端 gRPC KV 事件流 · [vllm-project/vllm#69539](https://github.com/vllm-project/vllm/pull/69539)

客户端在 Rust 前端同一个 gRPC 端口订阅某个 DP rank 的 KV cache 事件（BlockStored/BlockRemoved/AllBlocksCleared），字段与序号与 ZMQ 发布一致、丢批以序号空洞可见，不需要额外配置 KV 事件端点或端口；Control.GetKvEventSources 可发现该源

**未发现支持 · 随上游版本接入 · 静态分析**。在 Ascend 快照（vllm_ascend @ f816cc7）中 grep 不到 rust_frontend / VLLM_USE_RUST_FRONTEND / vllm-rs 相关代码，也没有该 gRPC 服务的验证；KV 事件的生产端 Ascend 侧是有的（vllm_ascend/distributed/kv_transfer/ 下 ascend_store、ucm、preempt_offload 等连接器发 BlockStored）。配套 vLLM 快照 65ada0c4（2026-11-24）早于本 PR，因此基线里也不存在该服务与 EngineZmqAddresses.kv_events 字段。

- 依赖或阻塞。需先跟到含本 PR 的 vLLM 版本，并提供可用的 vllm-rs 构建；此外该接口会把每个缓存块的 token id 暴露给能访问 gRPC 端口的人（PR 已在 docs/usage/security.md 写明），部署侧要按私网接口对待。
- 下一步。在 Ascend 环境用 --enable-prefix-caching（KV 事件）+ --grpc-port 起 Rust 前端，调用 SubscribeKvEvents 对比 ZMQ 订阅的序号流是否一致。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/69539/files>)

### HiSparse 稀疏 KV 卸载在 ROCm(gfx950) 可用 · [vllm-project/vllm#60358](https://github.com/vllm-project/vllm/pull/60358)

AMD MI355X 上可开启 HiSparse，把 DeepSeek-V3.2/GLM-5.x 稀疏 MLA 的冷 KV 行放到 host 池、设备只保留 hot buffer，并获得每个 TP rank 私有 host 池（物理 host 内存 = host_pool_gib × 本地 TP 数）以避免跨 rank 读到半镜像行。

**已支持 · 已有等价能力 · 静态分析**。Ascend 快照里 HiSparse 是自研一整套：`vllm_ascend/platform.py` 暴露 `get_hisparse_backend_cls()`，`vllm_ascend/hisparse/backend.py` 实现 `AscendHiSparseBackend`/`AscendSharedHostHiSparseBackend`（pin/unpin、DMA、swap_blocks_batch、resolver workspace），`vllm_ascend/attention/sfa_hisparse.py` 与 `attention/indexer.py` 的 `AscendHiSparseIndexerBackend` 负责 SFA/indexer 侧的 HiSparse 元数据与 C8 写入，PCP 场景另有 `vllm_ascend/hisparse/pcp.py`。差异点：Ascend 用 aclrtHostRegister/MemFabric 而不是 HIP 进程间事件，且 kernel 是 AscendC/Triton，不共享本 PR 的任何代码。

- 依赖或阻塞。本 PR 引入的「indexer 单独 KV cache group + 给 fused cache write 传 indexer 自己的 slot mapping」语义，与 Ascend `AscendHiSparseIndexerBackend` 的分组/slot mapping 归属是否一致未核对；另 Ascend HiSparse 与 AscendStore/Sparse KV offload 的组合限制（`platform.py` 里 `Sparse KV offload cannot be combined with HiSparse`）需一并考虑。
- 下一步。在 A3 上按 HiSparse 指南开启 `hisparse_config`，用 DeepSeek-V3.2 跑一次带前缀复用的请求，检查 indexer 组与主 KV 组的 slot mapping 是否如本 PR 那样分离。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/60358/files>)、[对照实现（backend.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/hisparse/backend.py>)、[对照实现（host_pool.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/hisparse/host_pool.py>)、[对照实现（platform.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/platform.py>)、[对照实现（sfa_hisparse.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/sfa_hisparse.py>)、[对照实现（indexer.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/indexer.py>)

### Mooncake Store 跨 PP 尺寸/层切分的 KV 复用 · [vllm-project/vllm#67532](https://github.com/vllm-project/vllm/pull/67532)

PP 尺寸或层切分不同的多个实例可以通过 `store_pp_size` 共享同一个 Mooncake Store：每个固定 layer range 一个对象，命中后跳过 prefill 重算（正文示例：80 层模型 PP=1/2/4 共享），reader 的贪心输出与 writer 一致。

**未发现支持 · 较大改造 · 静态分析**。在 Ascend 快照里查证 `vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store/{metadata.py,pool_worker.py,lookup_key.py,backend/*}`：key 仍带 `@pp_rank:{pp_rank}`（`KeyMetadata.to_string()`），没有 layer_range 概念；Ascend 的 `prefill_pp_size`/`prefill_pp_layer_partition` + `decode_adaptor_prefill_pp()` 只服务「一个确定的 prefill PP 尺寸」，并且是写侧按段复制对象，不是让不同 PP 尺寸共用同一层区间对象，因此跨 PP 尺寸复用未发现支持。

- 依赖或阻塞。改造范围未评估：KeyMetadata/前缀、lookup 前缀枚举（现按 `(tp,pcp,dcp,pp)` 枚举 rank namespace）、GVA/block_key 平面、以及与 HiSparse、Store TP、DCP 组合的退化规则；另外 Ascend 镜像内的 mooncake-transfer-engine-npu 0.3.14.post1 与上游 store API 的一致性未验证。
- 下一步。用 PP=2 prefill + PP=1 decode 的 AscendStore(mooncake 后端) 发同一前缀请求，确认当前是否零命中，以此判断改造收益面。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/67532/files>)、[对照实现（metadata.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store/metadata.py>)、[对照实现（pool_worker.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store/pool_worker.py>)、[对照实现（lookup_key.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store/lookup_key.py>)、[对照实现（mooncake_layerwise.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store/backend/mooncake_layerwise.py>)

### kwargs_refs 支持 Azure Blob 张量引用 · [vllm-project/vllm#70913](https://github.com/vllm-project/vllm/pull/70913)

企业可在 Azure 部署里把预处理好的多模态张量放 Azure Blob，用 `az://container/prefix` 经 `features.kwargs_refs` 传入 `/inference/v1/generate`，与 `s3://` 同时或择一启用；越界 URI、超限对象、摘要不符分别得到 422 且不泄露对象信息。

**未发现支持 · 随上游版本接入 · 静态分析**。在 Ascend 快照全仓检索 `mm_tensor_refs`、`tensor_transport`、`kwargs_refs`、`azure` 均无命中，说明 Ascend 插件既没有定制也没有阻断该通道；能力全部在 vLLM 前端，配套基线 `65ada0c4` 已有 S3 版 `vllm/multimodal/s3_transport.py`，本 PR 只是把公共逻辑上提并新增 azure 实现。

- 依赖或阻塞。镜像内没有 `azure-storage-blob`（Ascend Dockerfile 无 azure 依赖），缺 SDK 时按正文会在启动即报错而不是按请求失败；此外 Azure 出网/代理/证书需在容器内确认。
- 下一步。在 910B 镜像内 `pip install azure-storage-blob`，用 `--mm-tensor-refs-config '{"azure_allowed_uri_prefix": "az://<container>/<prefix>"}'` 起服务并发送一条 `az://` 引用的请求，校验返回 200 与摘要校验通过。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/70913/files>)

### Ergo（1.1T MoE / 55B 激活）模型接入 · [vllm-project/vllm#71117](https://github.com/vllm-project/vllm/pull/71117)

可直接服务 Ergo / Ergo-mxfp8 / Ergo-bf16：64 层 GQA（64 Q / 8 KV head）+ per-head QK-norm，每 4 层 1 层全局无位置编码、其余 512-token 滑窗 + interleaved RoPE，fp32 残差流 + sandwich norm + 门控残差，256 个非门控 ReLU² 专家（top-8、sigmoid 路由带 bias）+ shared expert，每专家输出先做自己的 RMSNorm 再加权，支持 EPLB 与 batch-sharded sampling（`compute_logits_local`）。

**未发现支持 · 较大改造 · 静态分析**。查证范围：`vllm_ascend/models/` 下无 ergo（现有 deepseek_v4/v41、glm5next、kimi_k3、minimax_m3、qwen4_exp、step5 等），`vllm_ascend/models/__init__.py` 注册表无 `ErgoForCausalLM`；且配套 vLLM 快照（65ada0c4，2026-11-24）里也 grep 不到 Ergo，说明上游实现尚未进入 Ascend 当前基线。可复用的部分：滑窗（`per_layer_sliding_window` 已在 minimax_m3/step5 使用）、sigmoid 路由 + EPLB（`vllm_ascend/distributed/eplb/`）、以及 `relu2` 激活名已在 Ascend mega-MoE 的激活透传表里出现（tests/ut/ops/test_moe_utils.py）。

- 依赖或阻塞。缺 Ergo 的 NPU 模型实现与注册；Ergo 依赖 `post_gemm2_hook` 在 GEMM2 之后插入每专家 RMSNorm，Ascend 自研 fused MoE 没有该钩子；fp32 残差流在 NPU 上与 bf16 混合精度的舍入点未验证；MXFP4/MXFP8 专家在 910B 上是否可用未知。
- 下一步。用 2 层 / 8 专家 / hidden 1024 的缩小 Ergo 配置，在 910B 上逐层对齐 attention 与 MoE 输出（对比 NVIDIA 参考或 fp32 CPU 参考），确认 per-expert RMSNorm 与 relu2_no_mul 的数值路径。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71117/files>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/__init__.py>)、[对照实现（moe_mlp.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/ops/fused_moe/moe_mlp.py>)

### Ergo 的 DSpark 投机解码 · [vllm-project/vllm#71117](https://github.com/vllm-project/vllm/pull/71117)

配 `Amazon-FMR/Ergo-dspark` 可 8 token/step 投机解码，支持概率草稿 + 块验证；草稿读取 target 的 fp32 embedding 并按模型 dtype 转换（`qwen3_dflash.embed_input_ids` 增加 `.to(self.mask_embedding.dtype)`）。

**部分支持 · 小范围适配 · 静态分析**。Ascend 已有 DSpark/DFlash 草稿基建：`vllm_ascend/models/qwen3_dspark.py`、`vllm_ascend/worker/v2/spec_decode/dspark/speculator.py`、`.../dflash/speculator.py`、`dflash2/speculator.py`，并有 `tests/ut/spec_decode/test_dspark_*` 覆盖；缺的是 Ergo 这一新 checkpoint 组合与 fp32 embedding 共享的具体接线。

- 依赖或阻塞。Ergo 主模型未接入，草稿无法端到端跑；target 把 fp32 embedding 交给草稿时的 dtype/布局转换在 NPU speculator 上未验证。
- 下一步。在现有 Ascend DSpark speculator 上加载 Ergo-dspark 与同结构缩小 target，验证 8 步草稿生成、块验证与接受率统计是否正常。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71117/files>)、[对照实现（speculator.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/spec_decode/dspark/speculator.py>)、[对照实现（qwen3_dspark.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/qwen3_dspark.py>)

### Ergo 前端 renderer/parser（双实现） · [vllm-project/vllm#71117](https://github.com/vllm-project/vllm/pull/71117)

自动按 `ErgoForCausalLM` 选 `tokenizer_mode=ergo`：SentencePiece 分词 + native chat encoder，reasoning 与 tool call（`<ctrl3>{...}<ctrl4>`）解析、xgrammar structural tag（`TokenTriggeredTagsFormat` + `TokenFormat` 控制 token），以及只在推理阶段允许特殊 id 的 strict thinking logits processor；Rust 前端同步实现 renderer/parser。

**未发现支持 · 随上游版本接入 · 静态分析**。前端完全设备无关，Ascend 复用同一套 OpenAI server / renderer / tokenizer 代码，理论上只需版本同步；但配套 vLLM 快照里没有 `vllm/models/ergo`、`vllm/renderers/ergo.py`、`vllm/tokenizers/ergo.py`、`vllm/parser/ergo.py`，所以当前基线拿不到。另一处 Ascend 需核对的是 strict thinking 属于 Model Runner V2 的 logits processor 注入（`ErgoForCausalLMConfig` 往 `logits_processors` 追加），NPU V2 runner 的该字段接线未见专门测试。

- 依赖或阻塞。需先对齐含本 PR 的 vLLM 版本；`skip_tokenizer_init` 或自定义 tokenizer_mode 下 strict thinking 不注入，NPU V2 runner 的 logits_processors 透传未验证。
- 下一步。同步 vLLM 版本后，在 Ascend 上以 `--tokenizer-mode ergo` 起服务，发一个带 tools 的请求，确认 structural tag 生效且 strict thinking 只放行 `<ctrl2>`。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71117/files>)

### QK-norm+RoPE 支持 NoPE 与 fp32 权重 · [vllm-project/vllm#71117](https://github.com/vllm-project/vllm/pull/71117)

`fused_qk_norm_rope` 的 `cos_sin_cache`/`position_ids` 变为可选：不传时只做 per-head RMSNorm（供 Ergo 的全局层），并允许 RMSNorm 权重是 fp32（与 bf16 qkv 不同 dtype），一次发射完成 Q/K 归一化（+可选中 RoPE）。

**部分支持 · 较大改造 · 静态分析**。Ascend 有同类能力但形态不同：`vllm_ascend/ops/triton/step5/fused_qknorm_rope.py` 是 head_dim 192 的固定 Triton 实现，签名强制要求 `cos/sin + positions`，且 Q/K/V 与 norm 权重同 dtype；`vllm_ascend/compilation/passes/qknorm_rope_fusion_pass.py` 是图融合 pass。要承接 Ergo 的 NoPE 层需泛化 head_dim、允许省略 positions、并支持 fp32 权重累加，属内核级改造。

- 依赖或阻塞。NPU 现有 `fused_qknorm_rope` 不接受 NoPE 与 fp32 权重，且只覆盖 192 head_dim；Ergo 是 128。
- 下一步。基于 `vllm_ascend/ops/triton/step5/fused_qknorm_rope.py` 加 `positions=None`（跳过 RoPE）与 fp32 权重分支，按 128 head_dim 对齐 fp32 参考实现后接入 Ergo attention。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71117/files>)、[对照实现（fused_qknorm_rope.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/ops/triton/step5/fused_qknorm_rope.py>)、[对照实现（qknorm_rope_fusion_pass.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/compilation/passes/qknorm_rope_fusion_pass.py>)

### per-expert RMSNorm 的 post-expert 融合 · [vllm-project/vllm#71117](https://github.com/vllm-project/vllm/pull/71117)

`fused_post_expert_finalize` 从 `vllm/models/muse_spark/common/ops/fused_finalize.py` 提升为通用 `fused_moe/post_expert_norm.py`，新增 2D per-expert 权重（每个本地专家 slot 一行 scale，随 EPLB 迁移）与 `round_routes`（每个 route 归一化后先舍入到输出 dtype 再加权）；同时在 DeepGEMM / Marlin / TRTLLM-Gen MXFP4 三条后端上加 `_uses_post_gemm2_hook`/`_run_post_gemm2_hook`，把未收尾的 GEMM2 行交给模型自定义收尾。

**未发现支持 · 较大改造 · 静态分析**。Ascend 快照里 grep 不到 `post_expert`/`fused_post_expert_finalize`（MuseSpark 的这条路本来也只在 NVIDIA/AMD 侧），Ascend fused MoE 走 `vllm_ascend/ops/fused_moe` 的 CANN 实现，模型侧无法在 GEMM2 之后插入自定义收尾。这是 Ergo 正确性的硬依赖：不挂上该钩子，`process_weights_after_loading` 会直接抛 NotImplementedError。

- 依赖或阻塞。Ascend fused MoE 需要暴露等价的 post-GEMM2（未 finalize 的专家行 + permute 索引）扩展点，否则每专家 RMSNorm 只能退化为先落盘再逐专家计算，显存与带宽代价高。
- 下一步。在 NPU fused MoE 的 gemm2 之后加一个可选的收尾回调（输入：per-route 行、topk_ids、permute 索引、top-k 权重），先用 Triton 写一个 per-expert RMSNorm + 加权求和的参考实现验证数值。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71117/files>)、[对照实现（moe_mlp.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/ops/fused_moe/moe_mlp.py>)、[对照实现（moe_mlp.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/ops/fused_moe/dataclass/moe_mlp.py>)

### RELU2 融合 FP8 量化与 MXFP8 激活仿真 · [vllm-project/vllm#71117](https://github.com/vllm-project/vllm/pull/71117)

`fused_silu_mul_fp8_quant_packed(relu2=True)` 对非门控 ReLU² 走「激活 + UE8M0 块量化」单核（scale 在 float 位上向上取整，保证 2 的幂精确）；`mxfp8_e4m3_quant_dequant` 一趟把激活舍入到 MXFP8 数值域但不写 scale，供 `qat_activation_key=kMxfp8Dynamic` 的专家后端在 GEMM 前后仿真训练时的激活量化；`apply_moe_activation` 的 RELU2_NO_MUL 在 CUDA 上改走 `torch.ops._C.relu_squared`。

**未发现支持 · 较大改造 · 静态分析**。Ascend 侧 grep `mxfp8_e4m3_quant_dequant`、`silu_mul_quant_packed`、`qat_activation` 均无命中；Ascend 量化走 `vllm_ascend/quantization/` 自有 methods（含 mxfp8/mxfp4 权重格式），没有激活量化仿真（QAT activation）这一概念。Ergo 依赖它才能让 Marlin/MXFP4 专家产生与参考一致的数值。

- 依赖或阻塞。NPU 侧缺激活量化仿真算子与 `qat_activation_key` 配置通路；`relu_squared` 自定义算子也只注册在 CUDA 扩展里（`current_platform.is_cuda_alike()` 分支）。
- 下一步。先用 `torch` 组合（relu→square→per-32 块 scale→舍入→反量化）在 NPU 上做数值参考，确认与上游 `mxfp8_e4m3_quant_dequant` 逐元素一致，再决定是否写成 Triton 核。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71117/files>)

### RL 辅助输出按样本释放 · [vllm-project/vllm#69771](https://github.com/vllm-project/vllm/pull/69771)

GRPO/RLOO 组内共用一个 cache_salt 时，训练器可以在组还没跑完时按样本释放路由专家对象：只有不再被任何未释放样本列出的对象被删除，共享 prompt 的对象（`num_shared_tokens` 以下）留到最后一个样本释放，最后一次性删除 salt 前缀；新增 `AuxObjectStore.remove(keys)` 支持按键删除（跳过不存在的 key），Mooncake 实现忽略删除错误码并由最后的前缀删除兜底。

**部分支持 · 随上游版本接入 · 静态分析**。查证范围：`vllm_ascend/` 全仓无 `AuxSampleReleaser`、无 `aux_output_connector` 的实现体，只有 `patch/worker/patch_model_runner.py` 与两个 UT 通过上游 `get_aux_output_connector` 使用该模块——也就是「引擎侧接线已复用上游、训练侧 API 由上游提供」，因此该 PR 本身随 vLLM 版本同步即可用；但对象内容来自 NPU MoE 的路由捕获，快照中 `vllm_ascend/ops/fused_moe/` 未见 routed-experts capturer 接线。

- 依赖或阻塞。NPU fused MoE 是否在 forward 中捕获每 token 的 top-k 专家（`--enable-return-routed-experts`）未验证；若未捕获，则对象存储里没有可释放的对象，releaser 无从发挥作用。
- 下一步。在 910B 上以 `--enable-return-routed-experts --aux-output-config` 起一个 MoE 模型，发一条请求后检查 `aux_objects` 是否非空，再跑 `tests/distributed/aux_output_connector/test_object_store.py` 的 releaser 用例。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/69771/files>)、[对照实现（patch_model_runner.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/patch/worker/patch_model_runner.py>)

### gRPC 无损 JSON 对象字段 · [vllm-project/vllm#71018](https://github.com/vllm-project/vllm/pull/71018)

gRPC 客户端可以把 kv_hints 的 payload、KV/EC 传输参数、chat_template_kwargs 以 JSON 文本上传，64bit block hash、`u64::MAX`、`1.0` 原样到达引擎；`FinishInfo` 同时用 JSON 文本回传 kv/ec transfer params，新客户端不再丢位。

**未发现支持 · 随上游版本接入 · 静态分析**。在 Ascend 基线 f816cc7 中确认：没有 `rust/` 目录，`vllm_ascend` 全量 grep `grpc/Grpc` 无命中，说明该能力完全属于 vLLM 的 Rust 前端，Ascend 仓没有等价实现也没有对应入口；同步上游 vLLM 后代码即存在，但 Ascend 的默认部署链路（Python API server）不会走到它。

- 依赖或阻塞。Ascend 没有 Rust/gRPC 前端可用；另外 vllm-ascend 依赖的配套 vLLM 快照（65ada0c4，2026-11-24）早于本 PR，当前基线里这两个 proto 字段还不存在。
- 下一步。升级到含本 PR 的 vLLM 后，用 gRPC 客户端发一个 `payload_json` 含 `u64::MAX` 与 `1.0` 的请求，断言引擎侧 kv_hints payload 与 FinishInfo 回传的 JSON 文本逐字节一致（对应上游新增的 `json_object_fields_keep_exact_numbers` 测试）。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71018/files>)

### LFM3-VL / LFM3-Omni 语言骨干 LoRA · [vllm-project/vllm#71736](https://github.com/vllm-project/vllm/pull/71736)

LFM3-VL 与 LFM3-Omni 可以给语言模型部分挂标准 LoRA 适配器，包含此前未被映射的 `short_conv.in_proj`/`short_conv.out_proj`，两种 checkpoint 前缀（`model.language_model.*`、`lfm.model.*`）都能加载；视觉塔与 projector 不受影响（`get_mm_mapping` 只把 language_model 标为可插适配器）。

**未发现支持 · 小范围适配 · 静态分析**。Ascend 基线里 `vllm_ascend/models/__init__.py` 只有 `Lfm2VlForConditionalGeneration` 一项 LFM 注册（`vllm_ascend/models/lfm2_vl.py` 为 LFM2-VL 实现了 NPU short_conv 补丁），没有 LFM3 系列条目；`vllm_ascend/lora/` 提供通用 LoRA 执行路径但没有针对 `short_conv` 的映射处理，因此该特性在 Ascend 上既无模型基础也无等价映射。

- 依赖或阻塞。LFM3-VL/Omni 未在 Ascend 注册、short_conv 的 NPU 补丁只覆盖 LFM2-VL；另外 Ascend 的 FSDP LoRA target 集合是否会覆盖 `short_conv.in_proj` 尚未核对。
- 下一步。在 Ascend 上用 BF16 起 LFM3-VL 单请求，确认 short_conv 走的是 `vllm_ascend/ops/causal_conv1d.py` 的 NPU 实现；再加载一个含 `short_conv.in_proj` 的 LoRA，检查 `packed_modules_mapping` 能否命中。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71736/files>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/__init__.py>)、[对照实现（lfm2_vl.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/lfm2_vl.py>)、[对照实现（causal_conv1d.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/ops/causal_conv1d.py>)、[对照实现（lora）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora>)

### ROCM_AITER_FA FP8-query prefill · [vllm-project/vllm#67145](https://github.com/vllm-project/vllm/pull/67145)

FP8 KV 缓存下 full-attention 层的 extend 与 pure prefill 用一次 FP8 query × FP8 KV 的 paged attention 完成，不再把前缀反量化成 BF16；同 KV-cache group 全部命中时额外省掉 chunked-context 元数据与约 2×32768×kv_heads×headdim 的 BF16 workspace。

**未发现支持 · 目标基线不可用 · 静态分析**。Ascend 基线 f816cc7 里 grep 不到 `use_prefill_query_quantization`，也没有 ROCM_AITER_FA 后端；最接近的能力在 MLA/SFA 侧——`hif8_c8.py` 把 latent KV 与 absorbed query 一起量化到 HIF8 并按 per-tensor scale 反量化，`sfa_v1.py` 的 `_hif8_quantize(query, q_scale_reciprocal)` 用于 SFA；GQA 全注意力的 prefill query 量化没有对应实现。

- 依赖或阻塞。`aiter.ops.triton.unified_attention`、`ops.scaled_fp8_quant` 等 ROCm 专用算子；Ascend 上是否存在 GQA prefill 的 query 量化算子（FIA 的 `query_quant_mode` 只覆盖 MLA/量化注意力）需确认。
- 下一步。在 910B 上用 C8/HIF8 KV + 60k 前缀 × 8k 新 token 的 chunked prefill 做基线测量，判断「前缀反量化」在 NPU 路径上是否同样是 prefill 的主要开销。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/67145/files>)、[对照实现（hif8_c8.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/kv_cache/hif8_c8.py>)、[对照实现（sfa_v1.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/sfa_v1.py>)、[对照实现（attention_v1.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/attention_v1.py>)

### LLaVA 视觉塔设备侧归一化 · [vllm-project/vllm#70649](https://github.com/vllm-project/vllm/pull/70649)

LLaVA-1.5 与 Pixtral-HF checkpoint 默认把 uint8 像素送到设备、在设备上完成 rescale+normalize，省掉处理器侧的 CPU 归一化与 float 像素上传；也可用 `mm_device_do_normalize=False` 回到旧行为。

**部分支持 · 随上游版本接入 · 静态分析**。`mm_device_do_normalize` 与 `build_mm_input_norm` 在配套 vLLM（65ada0c4）已存在，Ascend 也已在其它多模态模型上接入（`vllm_ascend/models/qwen3_5_vl.py`、`vllm_ascend/models/glm5next/model.py`、`vllm_ascend/models/gemma4_mm.py`），`FusedMMInputNorm` 还有 Ascend 侧单测（`tests/ut/patch/worker/test_patch_mm_input_norm.py` 含 `test_device_normalization_matches_processor_transform`）；但 `LlavaForConditionalGeneration` 的接入在配套 vLLM 的 `llava.py` 里还没有，Ascend 也没有 llava 专用补丁。

- 依赖或阻塞。Ascend 依赖的 vLLM 快照早于本 PR；`FusedMMInputNorm` 在 NPU 上没有 `forward_oot` 融合实现，Pixtral 的 `pcl` layout 在 NPU 是否可用未验证。
- 下一步。版本同步后跑 `llava-hf/llava-1.5-7b-hf` 与 `RedHatAI/pixtral-12b-FP8-dynamic`，对 `mm_device_do_normalize` true/false 比较 greedy 输出与 llava-bench PPL，并记录 host 预处理时间。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/70649/files>)、[对照实现（qwen3_5_vl.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/qwen3_5_vl.py>)、[对照实现（model.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/glm5next/model.py>)、[对照实现（gemma4_mm.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/gemma4_mm.py>)、[对照实现（test_patch_mm_input_norm.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/tests/ut/patch/worker/test_patch_mm_input_norm.py>)

### Rust 前端导出 vllm:hisparse_* 指标 · [vllm-project/vllm#71156](https://github.com/vllm-project/vllm/pull/71156)

用 Rust 前端时 `/metrics` 能拿到完整 HiSparse 遥测（3 counter + 2 gauge + 3 个 KV 驻留直方图），且 HiSparseConnector 作为 MultiConnector 子连接器时也会被聚合，不再像 `main` 那样整段丢弃。

**部分支持 · 随上游版本接入 · 静态分析**。Ascend 的 HiSparse 走 `vllm_ascend/hisparse/connector.py`（继承 core `HiSparseConnector`）加 `vllm_ascend/hisparse/pcp.py` 的 PCP 适配，统计对象就是 core 的 `HiSparseKVConnectorStats`；Python 前端已导出这些指标（`docs/source/user_guide/feature_guide/hisparse.md` 直接给 `curl .../metrics | grep '^vllm:hisparse_cache_misses_total'`）。缺的正是 Rust 前端这层家族注册与 `MultiConnector` 子项解码。

- 依赖或阻塞。Ascend 基线 f816cc7 没有 `rust/` 目录，也没有任何 `VLLM_USE_RUST_FRONTEND` 相关文档或测试，Rust 前端在 Ascend 上是否受支持无法确认；AscendStore 子连接器在 Rust 侧仍落在 `other` 里，只能部分解析。
- 下一步。在 A3 上按 hisparse.md 起 HiSparse + AscendStore 的 MultiConnector 服务，分别用 Python 与 Rust 前端抓 `/metrics`，逐行对比 `vllm:hisparse_*` 名称/标签/桶。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71156/files>)、[对照实现（connector.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/hisparse/connector.py>)、[对照实现（pcp.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/hisparse/pcp.py>)、[对照实现（hisparse.md）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/docs/source/user_guide/feature_guide/hisparse.md>)

### gRPC 请求的 repetition_detection · [vllm-project/vllm#71663](https://github.com/vllm-project/vllm/pull/71663)

网关用 gRPC 发 tokenized prompt 时可在 `decoding.repetition_detection` 指定 pattern 长度范围与重复次数，引擎命中后 `Generate`/`GenerateStream` 返回 `finish_reason=REPETITION` 并带上 stop detail（如 `repetition_detected`）。

**部分支持 · 随上游版本接入 · 静态分析**。重复检测本身在配套 vLLM 已存在且设备无关（`vllm/sampling_params.py` 的 `RepetitionDetectionParams` + `vllm/v1/core/sched/utils.py:check_stop`），Ascend 的 `vllm_ascend/core/recompute_scheduler.py:update_from_output` 直接调 `super()`，因此引擎侧判定可用；缺的是 Rust 前端把字段串到 worker 并回传 `REPETITION`——配套 vLLM 的 `rust/` 里还没有这个 proto 字段，Ascend 快照里也没有 gRPC 前端相关配置或测试。

- 依赖或阻塞。Ascend 默认只提供 Python OpenAI API server（无 `rust/` 目录、无 `VLLM_USE_RUST_FRONTEND` 文档），gRPC 字段需等 pin 的 vLLM 版本包含本 PR。
- 下一步。版本同步后用 `--remote-generation-url` 起一个 worker，发 `min_count=3、max_pattern_size=1` 的请求确认返回 `finish_reason: repetition`；同时在 NPU 上用 HTTP 路径验证 `repetition_detection` 参数被 `check_stop` 接受并提前停止。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71663/files>)、[对照实现（recompute_scheduler.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/core/recompute_scheduler.py>)

### Rust 前端 logprobs/prompt_logprobs · [vllm-project/vllm#71631](https://github.com/vllm-project/vllm/pull/71631)

网关以 vllm-rs 为前端、引擎在远端时，`/v1/completions`（含 chat）可以返回每个生成 token 的 logprob/rank/候选，以及整段 prompt 的逐 token logprobs，用于打分、排序、eval 和带 logprobs 的 `echo`，不再被前端以 unsupported 拒绝。

**部分支持 · 证据不足 · 已有测试证据**。目标基线的 V2 model runner 和 test_qwen3_prompt_logprobs 已覆盖 Python OpenAI 前端的 prompt logprobs。上游 PR 新增的是 Rust GrpcLlm 经 --remote-generation-url 的请求和响应处理，还放宽了客户端响应大小限制。配套 vLLM 固定提交早于该 PR，Ascend 的 Python 测试未覆盖这条网关路径。

- 依赖或阻塞。需先确认带该 PR 的 Rust 前端与配套 Ascend gRPC worker 可以部署，且协议字段、返回候选项和大响应路径兼容。
- 下一步。用包含该 PR 的 Rust 前端连接 gRPC Ascend worker，验证 logprobs、prompt_logprobs 两类请求的逐 token 结果和超过 4 MiB 的响应。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/71631/files>)、[对照实现（model_runner.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/model_runner.py>)、[对照实现（default.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/model_states/default.py>)、[对照实现（test_sampler.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/tests/e2e/pull_request/one_card/test_sampler.py>)

### KV 连接器进程 checkpoint 钩子 · [vllm-project/vllm#64371](https://github.com/vllm-project/vllm/pull/64371)

连接器可通过 checkpoint_prepare()/checkpoint_restore() 参与 /checkpoint/prepare 与 /checkpoint/restore 生命周期，默认空实现；supports_checkpoint(vllm_config) 为 False 时 /checkpoint/prepare 返回 400，--checkpoint-prepare-on-startup 在启动阶段即失败，避免半支持状态下被 checkpoint。

**未发现支持 · 目标基线不可用 · 静态分析**。Ascend 基线没有对应能力：vllm_ascend/worker/worker.py 的 checkpoint_prepare/checkpoint_restore 直接 raise NotImplementedError("GPUWorker.checkpoint_prepare is not validated on Ascend.")；而 vllm_ascend/distributed/kv_transfer/__init__.py 只覆盖 CPUOffloadingSpec/TieringOffloadingSpec、MultiConnector（AscendMultiConnector）、HiSparseConnector 与 Mooncake 系列，NIXL 不在其中，因此本 PR 的钩子在 NPU 部署里不会被任何连接器实现。

- 依赖或阻塞。NPU worker 缺 checkpoint_prepare/checkpoint_restore 实现；AscendMultiConnector 继承基类默认 supports_checkpoint=False，即使将来接通也会在 prepare 阶段被拒。
- 下一步。先在 vllm_ascend 的 worker 上实现 checkpoint_prepare/checkpoint_restore（含 device 通信子释放顺序），再评估 AscendMultiConnector/Mooncake 连接器是否需要同名钩子。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/64371/files>)、[对照实现（worker.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/worker.py>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/__init__.py>)

### NIXL P/D 独立 restore 与 checkpoint 复用 · [vllm-project/vllm#64371](https://github.com/vllm-project/vllm/pull/64371)

prefill 与 decode 实例可分别 checkpoint、分别 restore，并支持从同一份 checkpoint 恢复多个副本；restore 时 worker 侧重建 NIXL agent（继承首个 agent 的 backends 与 ucx_backend_params），调度器侧按网卡接口重新选 side-channel 地址并重启握手监听端口，同时对端因 engine_id 变更重新握手。

**未发现支持 · 目标基线不可用 · 静态分析**。能力的落地载体是 NIXL 连接器（base_scheduler.checkpoint_restore 用 psutil 重新解析 side_channel_host、base_worker 在 restore 时建 agent）以及 gpu_worker.checkpoint_restore(kv_engine_id) 的新入参；Ascend 侧既不用 NIXL/UCX，gpu_worker 的对应方法也未实现，NV 侧这张能力在 NPU 上没有等价物（Ascend 的 PD 用 Mooncake 连接器，走 aclrtMemcpyBatchAsync 与 Ascend 自己的 store 端口）。

- 依赖或阻塞。NIXL/UCX 在 Ascend 不可用；Mooncake 连接器的传输元数据与 side-channel 由 Ascend 自己的 store_url/端口分配逻辑管理，不能套用 NIXL 的接口重建语义。
- 下一步。确认 Ascend 的 PD 连接器在进程 checkpoint 场景下是否需要重建 store/端口（查 vllm_ascend/distributed/kv_transfer/sparse_kv_offload 的 store_url 解析与端口基数逻辑），据此决定是否要在 Ascend 侧新增同类钩子。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/64371/files>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/__init__.py>)、[对照实现（sparse_kv_offload_manager.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/sparse_kv_offload/sparse_kv_offload_manager.py>)

### MXFP4 SiTU MoE 的 FlyDSL 后端 · [vllm-project/vllm#65716](https://github.com/vllm-project/vllm/pull/65716)

gfx1250 上可让 Kimi-K3 的 MXFP4 SiTU MoE 走 AITER FlyDSL grouped GEMM：权重 gate/up 交错预 shuffle、BF16 激活内部量化到 a8w4/a4w4，`VLLM_ROCM_USE_AITER_MOE_SITUV2=auto` 在该卡上由 a4w4 改为 a8w4。

**未发现支持 · 目标基线不可用 · 静态分析**。vllm-ascend 快照里没有任何 FlyDSL/AITER MoE 后端注册（`vllm_ascend/quantization/methods/` 下是 w4a8、w4a4_laos/w4a4_flatquant、wna16 等 NPU 方案），`--moe-backend` 的新枚举值在 Ascend 上无消费方；查证范围为 `vllm_ascend/quantization/`、`vllm_ascend/ops/fused_moe/`、`vllm_ascend/ascend_config.py`。

- 依赖或阻塞。依赖 AMD AITER 包与 gfx1250 的 FlyDSL kernel，NPU 上不存在等价算子；Ascend 侧与之最接近的是 W4A4/W4A16 的 int4 量化 MoE。
- 下一步。在 Ascend 侧检索 moe_backend 的消费点（vllm_ascend 下 grep 该字段），确认新枚举值是否需要显式拒绝，避免用户误传后静默落到错误后端。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/65716/files>)、[对照实现（w4a4_laos_dynamic.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/w4a4/w4a4_laos_dynamic.py>)、[对照实现（w4a16_mxfp4.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/wna16/w4a16_mxfp4.py>)

### 模块化 AiterW4A4Experts · [vllm-project/vllm#65716](https://github.com/vllm-project/vllm/pull/65716)

在 `aiter_triton_mxfp4_mxfp4` 上支持 DP+EP：MoRI 把打包的 MXFP4 激活连同 e8m0 scale 一起派发，`ep_sort_routing` 把全局 top-k 排到本地专家，`gate_valid` 让 GEMM2 跳过别的 rank 拥有的 gate 槽；GEMM1/激活/GEMM2 与单机路径共用 `_aiter_w4a4_gemms`。

**未发现支持 · 目标基线不可用 · 静态分析**。Ascend 的 EP 走自己的 MoE 通信方法（`vllm_ascend/ops/fused_moe/moe_comm_method.py`）与 int8/int4 权重布局，没有 MoRI EPv1 的派发协议，也没有 `ep_sort_routing`/`gate_valid` 这套 Triton 路由；该特性前提（AITER Triton W4A4 + MoRI）在 NPU 均不存在。

- 依赖或阻塞。MoRI EPv1 通信库与 aiter Triton W4A4 kernel 都绑定 ROCm；且该路径明确不支持 EPLB。
- 下一步。若 Ascend 要同类能力，先在 `moe_comm_method` 上确认 DP+EP 下“跨 rank gate 槽跳过”是否已有等价语义，再评估是否需要新算子。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/65716/files>)、[对照实现（moe_comm_method.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/ops/fused_moe/moe_comm_method.py>)

### MuseSpark1x MXFP4 与 MoRI（gfx1250） · [vllm-project/vllm#65716](https://github.com/vllm-project/vllm/pull/65716)

MuseSpark1x 的 Quark OCP W4A4 在 gfx1250 上可选 `aiter_triton_mxfp4_mxfp4`（每条 route 一行 top-1 one-hot，关闭 gate/up clamp 以匹配无截断 SiLU），BF16 层仍留 Triton；同时 MoRI EPv1 架构门禁放宽到 CDNA3+ 并给出 gfx1250 的 32/16 warps+64 blocks 启动配置，MoRIIO 新增 `fabric` 后端。

**未发现支持 · 目标基线不可用 · 静态分析**。Ascend 有 MuseSpark 相关模型接入路径，但没有 MoRI/MoRIIO 这套 RDMA/EP 通信栈，也没有 gfx1250 的 launch config 概念；PR 里该路径明确“不支持 EP”，与 Ascend 侧以 EP/EPLB 为主的部署形态也不匹配。

- 依赖或阻塞。MoRI EPv1 / MoRIIO 是 ROCm 侧通信库（依赖 RDMA 与 gfx1250 拓扑参数），NPU 上对应能力由 HCCL/`moe_comm_method` 提供，接口不可移植。
- 下一步。确认 Ascend 侧 MuseSpark 是否已在模型注册表登记；若未登记，先按 `vllm-ascend-model-adapter` 流程补模型接入，再谈量化后端。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/65716/files>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/__init__.py>)

### Gemma 4 slot decision 模型 · [vllm-project/vllm#69478](https://github.com/vllm-project/vllm/pull/69478)

可 `vllm serve baselabs/groundhog-1` / `baselabs/bison-1`，`/v1/systemone` 与 `/v1/decisions` 按训练掩码（全注意力层块双向、滑窗层因果）读 prompt，并支持前缀缓存与 fp32 LM head。

**未发现支持 · 较大改造 · 静态分析**。Ascend 快照登记的是 `Gemma4ForConditionalGeneration` → `vllm_ascend.models.gemma4_mm:AscendGemma4ForConditionalGeneration`，新架构 `Gemma4ForSlotDecision` 没有 Ascend 注册项，会退回上游实现而丢掉 Ascend 的 vision patch embedder、Gemma4 比例 RoPE、qk-norm+RoPE 融合等适配；`vllm_ascend/worker/v2/model_states/__init__.py` 虽会通过 `model.get_model_state_cls()` 采用上游 `Gemma4SlotDecisionModelState`，但其 `prepare_attn` 依赖后端支持 doc-range 分段。

- 依赖或阻塞。缺少 Ascend 侧 (1) 新架构注册与模型子类，(2) 支持块双向区间的注意力后端/元数据构造（Ascend 现有 `build_vision_bidirectional_swa_indices` 只服务多模态 vision span 的 DSA SWA，不是这条通用路径）。
- 下一步。先在 Ascend 上确认 `Gemma4ForSlotDecision` 加载时落到哪个实现（`grep -rn Gemma4` 于 `vllm_ascend/models/__init__.py`），再评估把 `doc_range_segments` 语义接到 FIA（`attention_v1.py`）的最小改动面。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/69478/files>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/__init__.py>)、[对照实现（gemma4_mm.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/gemma4_mm.py>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/model_states/__init__.py>)

### PrefixLM 块区间分段 · [vllm-project/vllm#69478](https://github.com/vllm-project/vllm/pull/69478)

一次 prefill 中把请求按 PrefixLM 块边界切成多行：块内行非因果、块间缺口行因果，从而让分页 KV 上的 FA4/FlashInfer 直接吃训练时的 block-bidirectional 掩码，且单 query 段可共享 dense launch。

**未发现支持 · 较大改造 · 静态分析**。该函数位于 `vllm/v1/attention/backends/utils.py`，由 FA4/FlashInfer 的 `build()` 调用；Ascend 的 `dsa_v1.py` 只从 `common_attn_metadata.mm_req_doc_ranges` 取多模态 vision span 生成 SWA 索引，并没有把 query 重排成分段行的机制，`attention_v1.py`/`mla_v1.py` 也无对应入口。

- 依赖或阻塞。需要 Ascend 注意力后端支持“按段重排 query_start_loc/seq_lens/block_table 子集并给每行单独的 causal 标志”，这是执行器级改造，不只是元数据字段透传。
- 下一步。以 `tests/v1/attention/test_doc_range_segments.py` 为对照，在 Ascend 上写一个最小用例：构造两段块的 128 token prefill，验证 FIA 输出与逐 token 因果+块双向的参考实现一致。
- 证据。[上游实现](<https://github.com/vllm-project/vllm/pull/69478/files>)、[对照实现（dsa_v1.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/dsa_v1.py>)、[对照实现（attention_v1.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/attention_v1.py>)

### Rust worker 接受外部 router encoder · [sgl-project/sglang#51754](https://github.com/sgl-project/sglang/pull/51754)

语言侧可以 --language-only 启动、完全不跑本地媒体管线；router 先按 {rid}_local_part_{i} 向选定 encoder 发 /encode，再在 tokenized /generate 里用 encoder_handoff{encoder_url, parts:[{modality,items}]} 指定，worker 只向该 encoder 注册 ZMQ 接收地址并接收 embedding。

**部分支持 · 小范围适配 · 静态分析**。核对范围：vllm_ascend 全量快照 + 配套 vLLM 快照。vLLM 侧有等价骨架：OpenAI/generate 协议都接受客户端传入的 ec_transfer_params（metadata-only 多模态 item 必须带），vllm_ascend 实现 EC 连接器（distributed/ec_transfer/ec_connector/{cpu,mooncake}、ec_memcache_connector.py）与 encoder-only 运行（worker/worker.py 用 vllm_config.is_mm_encoder_only 走 MMEncoderModelRunner）。差异：SGLang 这里是 router 用一个描述符点名某个 encoder 地址并要求语言 worker 向它注册接收端，且启动期校验 PP=1、单 DP、zmq_to_scheduler、--encoder-urls 白名单；vLLM-Ascend 没有 rust_server 入口，也没有「由请求指定 encoder 地址」的字段。

- 依赖或阻塞。vllm_ascend 无 Rust server 与 sglang-api-types 依赖；EC 连接器的接收地址由语言侧自身从 encode 请求推导，缺少 router 点名后注册的路径；NPU 上没有 metadata-only + language-only 组合的实测。
- 下一步。在 Ascend 上用 Qwen2.5-VL-3B 起 encoder-only 服务与带 EC mooncake 连接器的语言 worker，发一条 input_ids + metadata-only 图像 item + 客户端 ec_transfer_params 的请求，确认 embedding 能加载且输出为图中颜色。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/51754/files>)、[对照实现（connector.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/ec_transfer/ec_connector/cpu/connector.py>)、[对照实现（ec_memcache_connector.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/ec_transfer/ec_memcache_connector.py>)、[对照实现（worker.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/worker.py>)

### KVCR DRAM 驻留作为 KV 事件发布 · [sgl-project/sglang#52402](https://github.com/sgl-project/sglang/pull/52402)

开启 publish_inventory 后，每个 rank 把 KVCR DRAM 里实际持有的页以单页 BlockStored/BlockRemoved（ownership="kvcr"，与框架自身 GPU/host 页区分开）发布，并广告 cache_owner_id 与可被远端 state agent 订阅的事件源；Dynamo 的 KV router 因此只按真实驻留下发路由与 hint。

**部分支持 · 小范围适配 · 静态分析**。核对范围：vllm_ascend 全量快照 + 配套 vLLM 快照（vllm/distributed/kv_events.py、v1/worker/*/kv_connector.py）。可复用的部分比预想多：上游 BlockStored/BlockRemoved 已有 ownership（注释即「secondary offloading tier identifier」）、medium（GPU/CPU/STORAGE）与 locality 字段，worker 也把 connector 的 get_kv_connector_kv_cache_events() 塞进 ModelRunnerOutput.kv_cache_events 上报，vllm_ascend 的 AscendStoreKVEvents 已在连接器层实现「每个块被所有写它的 rank 上报到齐后才发布」，preempt_offload manager 也按 kv_events_config.enable_kv_cache_events 开事件。真正的差距是语义与外围：这些事件由 put/get 完成触发，而不是「DRAM 当前持有页」的库存快照；SGLang 这里的 pending/take 钩子、按 attention shard 到齐的单页发布、Dynamo cache_owner_id 与 kvcr_inventory 能力广告、以及启动期对该拓扑组合的拒绝，在 vllm_ascend 都没有对应实现。

- 依赖或阻塞。把 inventory 语义加到 AscendStore/UCM 等价层需要先定义「页归属 + 库存快照」与现有 put/get 事件的边界，并新增 cache_owner_id/能力广告与启动期拓扑校验；外部 Dynamo 式 router 的联调与事件订阅在 NPU 上无实测。
- 下一步。在 Ascend 上用 AscendStore（mooncake 或 cpu 连接器）+ --kv-events-config 起单节点服务，订阅事件流，统计 BlockStored/BlockRemoved 是否覆盖 DRAM 实占页、能否表达页归属，再对照本 PR 的 ownership/inventory 语义列差异。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/52402/files>)、[对照实现（ascend_store_connector.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store/ascend_store_connector.py>)、[对照实现（manager.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/kv_pool/kv_offload/preempt_offload/manager.py>)

### Ming-Image-0.2 图层分解 · [sgl-project/sglang#54998](https://github.com/sgl-project/sglang/pull/54998)

同一 checkpoint 可做三种有序 RGBA 图层分解：通用设计（每层一句描述）、角色绑定（按前到后顺序给 body/garment 部件）、bbox 引导（用归一化 0-999 的 xyxy 框逐个指定目标，最后一层为背景）；num_layers 可走 HTTP 参数或 prompt 里的 into N layers / Number of layers: N，checkpoint 目录布局无需转换。

**未发现支持 · 目标基线不可用 · 静态分析**。核对范围：vllm_ascend 全量快照（grep diffusion|DiT|VAE|ming）。vLLM-Ascend 只有 DiffusionGemma 的文本块扩散 model_state（vllm_ascend/worker/v2/model_states/diffusion_gemma.py），没有任何图像生成/编辑管线、DiT 或 VAE 解码实现，也没有 Ming 的模型注册；SGLang 侧的实现依赖 magi2 MoE Triton GEMM（本 PR 明确限定 CUDA 构建）与 CUDA graph 分桶捕获，Ascend 缺少对等算子与执行器。

- 依赖或阻塞。整套 DiT/VAE 推理栈缺失；magi2 ranked 融合 kernel 只允许 CUDA 构建；component residency/text_encoder layerwise-offload 等显存策略按 CUDA 实现；官方只在 H200/B300 验证，无 NPU 数据。
- 下一步。若确需 NPU 落地，先在 SGLang multimodal_gen 的 npu platform（python/sglang/multimodal_gen/runtime/platforms/npu.py）上跑通 Ming-Image-0.1-Design 的单图 512 bucket，再评估 0.2 的 layer 分解与 Cfg 并行在 NPU 上的可行性。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/54998/files>)、[对照实现（diffusion_gemma.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/model_states/diffusion_gemma.py>)

### Nemotron-Diffusion-8B 双模式服务 · [sgl-project/sglang#48943](https://github.com/sgl-project/sglang/pull/48943)

同一个 checkpoint 既能按普通自回归方式服务（不带 --dllm-algorithm 即可），也能用 --dllm-algorithm NemotronFastDiffuser 走贪心块扩散：先因果编码上下文并产出下一个 token 作为种子，再在块内双向去噪、按置信度阈值（默认 0.9，可用 --dllm-algorithm-config 的 YAML 覆盖）一次提交多个位置，保留 CUDA graph 设置（上下文用 prefill 图、去噪用 decode 图）。

**未发现支持 · 较大改造 · 静态分析**。核对范围：vllm_ascend 全量快照 + 配套 vLLM 快照（65ada0c4）。上游 vLLM 已有对等实现（model_executor/models/nemotron_dllm.py 的 NemotronLabsDiffusionForBlockDiffusion、NemotronLabsDiffusionModelState、NemotronDiffusionOptions），但 vllm_ascend 里 grep Nemotron 无任何命中：模型未注册，且 Ascend 的 model_states 解析在 hasattr(model, "get_model_state_cls") 时优先返回模型自带类，Nemotron 会拿到上游 GPU 版 DefaultModelState（AR）或 NemotronLabsDiffusionModelState（扩散），后者用 vllm.v1.worker.gpu.attn_utils.build_attn_metadata 构造 metadata，与 Ascend 的 build_attn_metadata 不是同一套。Ascend 已有可复用基础：attention_v1.py 支持按 token 的 diffusion_causal 掩码，diffusion_gemma.py 展示了「用持久 mask + 阶段标记驱动该掩码」的写法。

- 依赖或阻塞。v2 runner 与 model_states 解析把扩散支持硬编码到 DiffusionGemmaForBlockDiffusion，且扩散路径有 is_950() 门限；缺少 Ascend 版 Nemotron ModelState（逐请求因果/双向阶段、canvas 长度、提交步）；SGLang 侧融合的贪心去噪步 kernel 在 vLLM 侧对应 Python 采样，NPU 上是否需 triton-ascend 版本待测。
- 下一步。以 AscendDiffusionGemmaModelState 为模板实现 AscendNemotronLabsDiffusionModelState 并把 runner 的 architecture 判断改为按 diffusion_config 存在与否分派，然后在 950DT 上用 --diffusion-config 各起一次 AR 与块扩散，比对同题输出与 TTFT。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/48943/files>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/model_states/__init__.py>)、[对照实现（diffusion_gemma.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/model_states/diffusion_gemma.py>)、[对照实现（model_runner.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/model_runner.py>)、[对照实现（attention_v1.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/attention_v1.py>)

### PD 延迟分配策略支持 NIXL · [sgl-project/sglang#54845](https://github.com/sgl-project/sglang/pull/54845)

NIXL 作为 KV 传输后端时也能开启 prefill_complete：decode 只有在 prefill 完成并释放房间后才分配 KV，prefill 侧在房间 Bootstrapping 期间到达的 send 会被暂存而不是丢弃，decode 的 BOOTSTRAP 注册由 bootstrap 线程正常消费。

**未发现支持 · 较大改造 · 静态分析**。Ascend 基线里既没有 --disaggregation-decode-allocation-policy 这一策略，也没有 NIXL 连接器：vllm_ascend/distributed/kv_transfer 注册的是 MooncakeConnectorV2/MooncakePull/MooncakePush/MooncakeHybrid/MooncakeLayerwise 与 AscendStore/UCM，配套 vLLM 快照（65ada0c4）也没有 prefill_complete 或延迟分配字段，因此协议要重新设计而非移植。

- 依赖或阻塞。NIXL 传输库在 Ascend 基线缺位；房间（bootstrap room）级延迟分配语义与 Ascend Mooncake 连接器现有的 request 级 KV 生命周期、且 MLA 下 decode attention TP ≥ prefill attention TP 的约束需要一起处理。
- 下一步。读 vllm_ascend/distributed/kv_transfer/kv_p2p/mooncake/connector.py 的 update_state_after_alloc 与 request_finished，确认 decode 侧是否会为尚未完成 prefill 的请求提前分配 block；再在 Ascend PD 上用慢 prefill 快 decode 的时序复现一次。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/54845/files>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/__init__.py>)、[对照实现（connector.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/kv_p2p/mooncake/connector.py>)

### DFlash2 Domino corrector 头 · [sgl-project/sglang#52165](https://github.com/sgl-project/sglang/pull/52165)

带 conditional_head="transformer" 的 DFlash 草稿 checkpoint 可直接以 --speculative-algorithm DFLASH 起服务：corrector 依据块内已选 token 与目标 context 窗口修正每个 slot 的候选分数，贪心请求取 argmax、采样请求按温度在候选池内抽取并把抽取概率交给 block verification（因此 --speculative-use-block-verification 生效），rollout 可进 draft CUDA graph，并支持 PD/DCP/attention DP。

**未发现支持 · 较大改造 · 静态分析**。Ascend 基线只有 DFlash2 的 selector 路线：AscendDFlash2Speculator 继承上游 DFlash2Speculator 并把 _selector_walk_kernel 换成 _selector_walk_kernel_ascend（候选 top-k + 逐 slot 走查 + gumbel 采样），没有 Domino GRU、更没有 transformer corrector；Ascend 基线快照 与配套 vLLM 快照里都搜不到 domino/corrector/conditional_head，corrector 的 context 窗口、CORRECTOR_RING 状态传输与候选池抽样在 Ascend 侧完全缺失。

- 依赖或阻塞。上游 vLLM（65ada0c4）本身没有该模型与权重映射，Ascend 需要先有 vLLM 侧实现；三个 rollout kernel 注册为 CUDA_ONLY，且需要 BF16 target embedding/lm_head 的 dense 权重（量化 head 会掉到 eager）。
- 下一步。在 910B 上用 PyTorch 参考路径（domino_corrector 里的 _history_attention/_context_attention/_draw）跑通单个 block 的 7 个 slot，测出与目标 verify 组合后的接受长度，再判断是否值得补 ACL graph 捕获与融合 kernel。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/52165/files>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/spec_decode/__init__.py>)、[对照实现（speculator.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/spec_decode/dflash2/speculator.py>)、[对照实现（speculator.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/spec_decode/dflash/speculator.py>)、[对照实现（aclgraph.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/spec_decode/dflash/aclgraph.py>)

### XPU FP8 MoE 加载即量化 · [sgl-project/sglang#52960](https://github.com/sgl-project/sglang/pull/52960)

非量化（BF16/FP16）checkpoint 直接开 --quantization fp8 时，MoE 专家不再需要一次性按 BF16 全量驻留：逐 shard 填充后立即按专家量化，峰值只需「已量化专家 + 当前一层的未量化 w13/w2」，因此 32GB 级 XPU 上能服务 Qwen3.6-35B-A3B 这类 MoE。

**未发现支持 · 小范围适配 · 静态分析**。vLLM-Ascend 快照里没有「加载中量化」路径：`vllm_ascend/quantization/methods/w4a8/w4a8.py`、`.../w8a8/w8a8fp8_dynamic.py` 都在 process_weights_after_loading 才做量化/打包（w4a8.py 的 meta 判断只是跳过未加载权重）。配套 vLLM 快照已有 online 量化框架，但 vllm_ascend 内搜不到 uses_meta_device / quantization.online 的引用，说明该机制尚未接到 Ascend 的 scheme 适配层。

- 依赖或阻塞。Ascend 侧缺 online 加载框架接入点（method_adapters 未覆盖流式装载）；另外 910B 基线镜像能否执行 FP8 权重计算（w8a8fp8_dynamic 适用型号）未在快照中确认。
- 下一步。先用一个 W8A8 MoE 模型验证：把 create_weights 改成 meta 权重 + 包裹 weight_loader，在单卡上对比加载峰值 HBM 与 process_weights_after_loading 方案。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/52960/files>)、[对照实现（w4a8.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/w4a8/w4a8.py>)、[对照实现（w8a8fp8_dynamic.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/w8a8/w8a8fp8_dynamic.py>)、[对照实现（method_adapters.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/method_adapters.py>)

### CPU Conv1d AMX 算子与 Conv1dLayer · [sgl-project/sglang#47017](https://github.com/sgl-project/sglang/pull/47017)

Intel CPU 上 Whisper 类模型的 conv1d 前处理从 torch 原生实现换成 im2col+AMX brgemm 的单算子实现，单形状提速 4.6–5.2×，且可透过 `forward_cpu_nhwc` 直接拿到 [N, L_out, OC] 布局省一次 transpose 拷贝。

**未发现支持 · 目标基线不可用 · 静态分析**。vLLM-Ascend 快照中没有任何 CPU conv1d 算子入口：`vllm_ascend/ops/causal_conv1d.py` 是 depthwise 因果卷积的 torch 参考/NPU 包装（`causal_conv1d_ref` 直接用 F.conv1d），`vllm_ascend/ops/triton_ple.py`、`models/qwen4_exp/ple.py` 里的 conv1d 是模型内部 F.conv1d。既没有 sgl-kernel CPU AOT 扩展，也没有 AMX 权重打包机制。

- 依赖或阻塞。该能力依赖 Intel CPU 的 sgl-kernel AOT 扩展（`torch.ops.sgl_kernel.conv1d_cpu`），Ascend 镜像里不存在该库；且 Ascend 场景下 conv1d 应由 CANN/torch_npu 承接。
- 下一步。确认 Ascend 侧是否需要 CPU 侧通用 conv1d（例如音频前端仍在 CPU 的 pipeline），若需要则评估 torch_npu/F.conv1d 走 ACL Conv2D 的性能，而不是移植该 AMX kernel。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/47017/files>)、[对照实现（causal_conv1d.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/ops/causal_conv1d.py>)、[对照实现（causal_conv1d.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/glm5next/ops/causal_conv1d.py>)

### ModernBERT 编码器 embedding 模型接入 · [sgl-project/sglang#11256](https://github.com/sgl-project/sglang/pull/11256)

可以在 SGLang 以 encoder-only 方式服务 answerdotai/ModernBERT-base，返回 LAST pooling + L2 normalize 的句向量；全局注意力层走标准 RadixAttention(ENCODER_ONLY)，交替的局部滑窗层在模型内部用 SDPA 带状 mask 处理，不需要后端新增 attention 类型。

**部分支持 · 已有等价能力 · 静态分析**。vLLM 在配套快照（65ada0c4）里已自带 vllm/model_executor/models/modernbert.py，含 EncoderOnlyAttention + per_layer_sliding_window + SupportsLoRA + SequencePooler，能力等价；Ascend 侧 vllm_ascend/worker/v2/model_states/encoder_only.py 的 AscendEncoderOnlyModelState 注释明确覆盖 BERT/BGE 类「非因果、无 KV cache」模型，只需喂 Ascend 自己的 attention metadata。缺口是没有 ModernBERT 的 Ascend 精度/用例，且 Ascend attention 里除 minimax_m3、step5 等少数模型外未见 per_layer_sliding_window 使用，滑窗层的 mask 落地方式未证。

- 依赖或阻塞。Ascend 侧没有 ModernBERT 的 e2e 或单测；EncoderOnlyAttention 的 per-layer sliding window 在 NPU attention backend 上是否按窗口裁剪未经验证。
- 下一步。在 Ascend 单卡上用 vLLM-Ascend 起 answerdotai/ModernBERT-base（--runner pooling），与 HF last_hidden_state 的 LAST-pool 归一化向量比对余弦相似度，并单独跑一条 8k 长文本确认局部滑窗层数值正确。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/11256/files>)、[对照实现（encoder_only.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/model_states/encoder_only.py>)、[对照实现（attention_v1.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/attention/attention_v1.py>)

### DeepSeek-V4/V4.1 路由专家 LoRA · [sgl-project/sglang#51400](https://github.com/sgl-project/sglang/pull/51400)

本 PR 合入 sglang-miles，依赖同分支的 #52916，面向 Miles 训练出的适配器。适配器可以只挂在 DeepSeek-V4/V4.1 的 routed experts（mlp.experts 的 FusedMoE）上：w1/w3/w2 映射成 gate_proj/up_proj/down_proj，hidden_dim 用 gate_up_proj_moe/down_proj_moe（moe_intermediate_size），marlin 显式指定时 gate/up 增量后仍按 swiglu_limit 截断，从而服务 Miles 训练出的 shared-outer 适配器。

**部分支持 · 小范围适配 · 静态分析**。Ascend 侧 vllm_ascend/lora/fused_moe.py 已把上游 MoE LoRA 包装接到 Ascend MoERunner，说明「路由专家可挂适配器」这一能力在 Ascend 存在且支持 EP AlltoAll；但 vllm_ascend/models/deepseek_v4/model.py 只继承了 SupportsLoRA 接口，未见针对 V4 路由专家的目标名/形状映射，且 lora.md 的「Fused MC2 与 LoRA 不兼容」直接卡住 V4 默认执行路径；SGLang 的 gate_up_proj_moe 命名在 vLLM 侧并不存在（vLLM 用 experts/per-expert PEFT 键），两侧目标名无法直接复用。

- 依赖或阻塞。V4 在 Ascend 默认的 MC2/W8A8 量化 MoE runner 与 LoRA 不兼容；V4 路由专家的 target 名到 vLLM/Ascend 的 per-expert 适配器键的映射未实现也未验证。
- 下一步。在 Ascend 单机用 AscendDeepseekV4ForCausalLM + --enable-lora 加载一个只含 experts.gate_up_proj/down_proj 的 per-expert 适配器（关掉 MC2 或确认 MoE runner 为未量化/W8A8_DYNAMIC），跑一次 prefill 并与基线 logits 对比确认增量只作用在路由专家上。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/51400/files>)、[对照实现（fused_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/fused_moe.py>)、[对照实现（lora_ops.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/lora_ops.py>)、[对照实现（model.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/deepseek_v4/model.py>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/models/__init__.py>)、[对照实现（lora.md）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/docs/source/user_guide/feature_guide/lora.md>)、[sglang-miles 分支的前置路由专家映射](<https://github.com/sgl-project/sglang/pull/52916>)

### LoRA MoE 行缩放 FP8 分组 GEMM · [sgl-project/sglang#51917](https://github.com/sgl-project/sglang/pull/51917)

让 LoRA MoE 的 base 专家 gate-up/down GEMM 以 E4M3 权重与激活加每行 fp32 缩放运行，可直接吃 per-channel FP8 checkpoint，专家权重显存减半并走 FP8 张量核。

**未发现支持 · 较大改造 · 静态分析**。查证 `vllm_ascend/lora/`：`quant_moe.py` 的 `_QUANT_MOE_LORA_IMPLS` 只注册 `QuantType.W8A8`，缩放以 `w1_scale`/`w2_scale` 传给 `npu_grouped_matmul`；`quantization/methods/w8a8/w8a8fp8_dynamic.py` 有 FP8 动态量化 Linear，但没有 per-channel FP8 的 MoE LoRA 分组矩阵乘。CuTe 的行缩放 SF 布局与 NPU GMM 的 scale 语义不对应。

- 依赖或阻塞。缺 NPU 侧 per-channel FP8 权重 + per-token 激活缩放的专家分组矩阵乘；还需确认目标芯片（910B/910C）是否有 E4M3 矩阵乘能力。
- 下一步。用 `torch_npu.npu_grouped_matmul` 搭 [E,N] 行缩放权重 + per-token 激活缩放的最小用例，对比 BF16 的误差与耗时。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/51917/files>)、[对照实现（quant_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/quant_moe.py>)、[对照实现（w8a8fp8_dynamic.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/w8a8/w8a8fp8_dynamic.py>)

### LoRA MoE 路由行 MXFP8/MXFP4 量化 · [sgl-project/sglang#51918](https://github.com/sgl-project/sglang/pull/51918)

为 LoRA MoE 提供按专家路由行（masked/contiguous 两种行域）的块缩放量化，可在同一次 kernel 内完成 LoRA-B 合并、激活与量化输出，base-only forward 时可省掉 LoRA 输入写回。

**未发现支持 · 较大改造 · 静态分析**。Ascend 的量化注入是在 GMM 之间调用 `DeviceOperator.npu_dynamic_quant`（仅 INT8，`use_mxfp_quant=False`），且只注册 `QuantType.W8A8`；`quantization/methods/w4a4/w4a4_mxfp4.py`、`w8a8/w8a8_mxfp8.py` 证明 MXFP4/MXFP8 只覆盖 Linear，没有路由行量化器，更没有与激活融合的版本。

- 依赖或阻塞。缺 NPU 侧 E2M1 打包与 E8M0 scale atom 布局的路由行量化算子，以及能与 `npu_swiglu` 融合的量化 epilogue。
- 下一步。在 910B 上确认 `torch_npu.npu_dynamic_mx_quant`（或等价 MX 量化算子）能否按 per-token 输出 MXFP8/MXFP4 与对应 scale atom 布局。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/51918/files>)、[对照实现（quant_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/quant_moe.py>)、[对照实现（w4a4_mxfp4.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/w4a4/w4a4_mxfp4.py>)

### SM100 block-scaled 分组 GEMM + LoRA · [sgl-project/sglang#51919](https://github.com/sgl-project/sglang/pull/51919)

让 MXFP8/MXFP4/NVFP4 的 LoRA MoE 专家计算走单个 block-scaled GEMM，LoRA 的 alpha/行缩放在 epilogue 内完成，并支持 masked/contiguous 两种行域与 CUDA graph 重放。

**未发现支持 · 较大改造 · 静态分析**。Ascend 侧 `quant_moe.py` 只注册 W8A8，`moe_lora_apply_w13/w2` 在 GMM 输出之后单独叠加 LoRA；`quantization/methods/w4a4/w4a4_mxfp4.py` 有 MXFP4 Linear 量化但无专家 GEMM 与 epilogue 融合，`ops/fused_moe/` 的 GMM 里也没有 block-scaled scale atom 入口。

- 依赖或阻塞。缺 MXFP4/MXFP8 专家分组矩阵乘的 scale atom 内存布局（E8M0 per-32、E4M3 per-16）与 GMM epilogue 内的 LoRA 累加支持。
- 下一步。核对 `torch_npu.npu_grouped_matmul` 的 `scale` 是否支持 per-32/16 block scale，并在 910B 上测 MXFP4 专家 GMM 的可行性与相对误差。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/51919/files>)、[对照实现（quant_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/quant_moe.py>)、[对照实现（fused_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/fused_moe.py>)、[对照实现（w4a4_mxfp4.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/w4a4/w4a4_mxfp4.py>)

### LoRA MoE FP8/block-scaled provider · [sgl-project/sglang#51921](https://github.com/sgl-project/sglang/pull/51921)

让 LoRA MoE 按 checkpoint 的量化粒度选 provider：per-channel/per-tensor FP8 走 CuTeDSL 行/张量缩放 kernel，MXFP8/MXFP4/NVFP4 走 block-scaled kernel，并支持 ModelOpt NVFP4 的逐 token 激活缩放与 4over6 误差配方。

**未发现支持 · 较大改造 · 静态分析**。Ascend `vllm_ascend/lora/quant_moe.py` 的 `_QUANT_MOE_LORA_IMPLS` 只有 W8A8；`quantization/methods/` 里 MXFP8/MXFP4 只覆盖 Linear（`w8a8/w8a8_mxfp8.py`、`w4a4/w4a4_mxfp4.py`），没有按 checkpoint 粒度选择 MoE LoRA 基 GEMM 的抽象。差异点在缩放语义：NPU 走 `npu_grouped_matmul` 的 scale 列表，没有 CuTe 的 SF atom 概念。

- 依赖或阻塞。缺 NPU 侧 block-scaled/per-channel 的专家 GMM，以及按量化粒度注册的 provider 表；ModelOpt NVFP4 的逐 token 配方无对应算子。
- 下一步。以 `_QUANT_MOE_LORA_IMPLS` 为扩展点，先补 `QuantType.W8A8MXFP`/`W4A4MXFP` 的 LoRA MoE 注册，并用真实 MXFP8 checkpoint 跑通一层 MoE。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/51921/files>)、[对照实现（quant_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/quant_moe.py>)、[对照实现（w8a8_mxfp8.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/w8a8/w8a8_mxfp8.py>)、[对照实现（w4a4_mxfp4.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/w4a4/w4a4_mxfp4.py>)

### Pi0.5 在线 W8A8 INT8 投影 · [sgl-project/sglang#53481](https://github.com/sgl-project/sglang/pull/53481)

不换 checkpoint、不做校准，把 Pi0.5 的 paligemma/vision/projector/action_expert 四组 BF16 投影在加载后在线量化为 INT8，让没有 FP8 的 Ampere GPU 也能跑量化推理并继续用 CUDA graph。

**未发现支持 · 目标基线不可用 · 静态分析**。Ascend 快照全库无 pi05/pi0/Pi0.5/paligemma 命中，`vllm_ascend/models` 也没有 OpenPI VLA 注册，所以不是换个算子的问题，而是目标基线缺整条 Pi0.5 管线。可复用的只有底层：`ops/cv_linear.py` 的 `CVLinearWrapper`（W8A8 dynamic/MXFP8 视觉线性，走 `npu_quant_matmul`）与 `quantization/methods/w8a8/w8a8_dynamic.py`。

- 依赖或阻塞。Pi0.5 多模态/动作专家管线在 vLLM-Ascend 未落地；`sgl_kernel.int8_scaled_mm` 无 NPU 版本。
- 下一步。先在 910B 上用 `npu_quant_matmul` 复现 Gemma 投影的 per-channel INT8 权重 + per-token 激活，测误差与加速比，作为后续接入 Pi0.5 的量化基座。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/53481/files>)、[对照实现（cv_linear.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/ops/cv_linear.py>)、[对照实现（w8a8_dynamic.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/w8a8/w8a8_dynamic.py>)

### 量化专家接入 LoRA MoE runner · [sgl-project/sglang#51922](https://github.com/sgl-project/sglang/pull/51922)

让 FP8/MXFP4/NVFP4 的 MoE checkpoint 在开 LoRA 时也能选到可服务的 `lora_*` runner：按 checkpoint 量化做准入校验、把 FP8/MXFP8 专家重排成 Marlin W8A16（BF16 激活）并保住有符号与极小 scale，并给 per-channel FP8 补 GB300 调优表。

**未发现支持 · 较大改造 · 静态分析**。Ascend 的准入点本应是 `vllm_ascend/lora/quant_moe.py` 的 `_QUANT_MOE_LORA_IMPLS`，但只注册了 W8A8；`fused_moe.py` 明确写「第一个实现支持 W8A8_DYNAMIC + AllGather TP / AlltoAll EP」，且 `quant_moe.py` 直接对 per-expert tensor list、fused scale-bias、antiquant offset 抛 NotImplementedError。W8A16/Marlin 在 NPU 没有对应重排需求。

- 依赖或阻塞。NPU 无 Marlin/W8A16 路径；FP8/MXFP4/NVFP4 专家在 LoRA MoE 侧尚未开通，且多量化格式的准入表本身也未建立。
- 下一步。在 Ascend 上分别用 W8A8_DYNAMIC 与一个 FP8 checkpoint 各跑一层 MoE LoRA，确认 `npu_grouped_matmul` 的 scale 形态能否覆盖 per-channel 权重，再据此定准入规则。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/51922/files>)、[对照实现（quant_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/quant_moe.py>)、[对照实现（fused_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/fused_moe.py>)

### 按 checkpoint 自动解析 LoRA MoE runner · [sgl-project/sglang#51923](https://github.com/sgl-project/sglang/pull/51923)

`--moe-runner-backend auto` 时启动即根据 checkpoint 量化家族、模型是否有路由专家、LoRA 适配器是否命中专家模块选出 `lora_*` runner，并对 dense 配置、缺 target 列表的适配器、packed NVFP4 模型保持 auto。

**部分支持 · 小范围适配 · 静态分析**。Ascend 的 `vllm_ascend/lora/quant_moe.py` 已有 `_get_quant_moe_lora_impl(quant_type)` 的运行时分发表（目前只注册 `QuantType.W8A8`），等价于「按量化类型选实现」，但缺启动期的适配器 target 探测与 runner 名解析；`fused_moe.py` 把量化 LoRA 注入固定为 W8A8 的 AllGather/AlltoAll。

- 依赖或阻塞。注册表只有单一 QuantType，自动选择目前没有可选项；另需确认启动期读取适配器 target 不与 vLLM 现有 LoRA 配置校验重复。
- 下一步。在 vllm-ascend 加一个启动期判定：checkpoint 量化属于已注册的量化类型且适配器 target 含 gate_up_proj/down_proj 时打日志并选中量化 LoRA 路径，用 CPU 单测覆盖。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/51923/files>)、[对照实现（quant_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/quant_moe.py>)、[对照实现（fused_moe.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/lora/fused_moe.py>)

### MLU decode/breakable prefill 图与 profiler · [sgl-project/sglang#54029](https://github.com/sgl-project/sglang/pull/54029)

在 Cambricon MLU 上可用 `--cuda-graph-config '{"decode":{"backend":"full","bs":[...]},"prefill":{"backend":"breakable","bs":[...]}}'` 捕获并重放 decode 全图与 prefill 分段图（段内计算入图、attention 段间 eager），并在 serving/offline-throughput/one-batch 入口用 `MLU` activity 采样、导出 per-shape 图捕获 trace 与显存快照，便于定位图内 kernel 与显存。

**部分支持 · 小范围适配 · 静态分析**。核对范围：vllm_ascend 全量快照 + 配套 vLLM 快照（`vllm/compilation/breakable_cudagraph.py` 等）。full decode graph：`vllm_ascend/compilation/acl_graph.py` 已是 ACLGraph 捕获/重放与 FULL 模式参数刷新入口；breakable prefill：`compilation/breakable_aclgraph.py` 继承上游 `BreakableCUDAGraphWrapper` 并补 Ascend 的 capture 标志与 workspace 生命周期，`worker/v2/aclgraph_utils.py` 的 `init_breakable_cg_runner` 负责建 wrapper，`platform.py`/`utils.py` 接受 `PIECEWISE`/`FULL_AND_PIECEWISE`；profiling：`profiler/torch_npu_profiler.py` 用 `torch_npu.profiler` 采 CPU/NPU activity、按 `torch_profiler_dir` 落 trace，并支持 `torch_profiler_with_memory`。差距在于 MLU 的「per-shape 图捕获 trace + `_dump_snapshot` 显存快照」在 Ascend 没有对应钩子，`--enable-profile-cuda-graph` 这类图捕获专用开关也未找到。

- 依赖或阻塞。Ascend 侧缺少图捕获阶段的 trace/显存快照导出钩子；MLU 的 `torch.mlu.MLUGraph`、`_MLUC` 私有构造在 NPU 不可用，只能复用「图后端 + profiler activity」这一分层，不能移植实现。
- 下一步。先核对 ACLGraph 捕获回调和 torch_npu allocator 快照接口，再在 910B 上分别验证整次图捕获、按 shape 捕获和图重放的 trace 与内存数据。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/54029/files>)、[对照实现（acl_graph.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/compilation/acl_graph.py>)、[对照实现（breakable_aclgraph.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/compilation/breakable_aclgraph.py>)、[对照实现（aclgraph_utils.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/aclgraph_utils.py>)、[对照实现（torch_npu_profiler.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/profiler/torch_npu_profiler.py>)

### 树外平台声明 no-op KV pool 能力位 · [sgl-project/sglang#53198](https://github.com/sgl-project/sglang/pull/53198)

out-of-tree 硬件插件只要在 `PlatformCapabilities` 里声明 `prefill_only_noop_kv_pool=True`（表示其 plain MHA KV pool 走 core 的 `_build_mha_kv_pool`），就能在 embedding 模式用 `--prefill-only-disable-kv-cache` 把 KV pool 换成 `NoOpMHATokenToKVPool`，无需再改 core 的校验器；未声明的平台仍在启动期被拒绝。

**未发现支持 · 较大改造 · 静态分析**。核对范围：vllm_ascend 全量快照、配套 vLLM 快照、SGLang 快照的 `mem_cache/kv_cache_configurator.py` 与 `platforms/interface.py`。Ascend 侧没有该 flag 的任何实现（vLLM/vLLM-Ascend 全库无 `prefill_only_disable_kv_cache` 命中，也无 no-op KV pool），`vllm_ascend` 里 `encoder_only.py` 说明 embedding/encoder-only 模型仍按正常 KV pool 起服务；SGLang 里 NPU 属 in-tree，被 `attention_backend == "ascend"` 分支明确拒绝，因此这条能力位即使存在也轮不到 NPU。

- 依赖或阻塞。缺 NPU 的 no-op MHA KV pool 类与 attention 读取路径（FA/Ascend attention 后端要能在没有 KV 的情况下跑 prefill），且 NPU 在 SGLang 里是 in-tree 平台、不适用这个 opt-in 通道。
- 下一步。在 SGLang NPU 上用 `--is-embedding --chunked-prefill-size=-1 --disable-radix-cache --prefill-only-disable-kv-cache` 起服务，记录被拒绝的分支与文案；同时在 vLLM-Ascend 侧确认 embedding 模型当前为 KV pool 预留了多少 HBM，作为改造收益的基线。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/53198/files>)、[对照实现（encoder_only.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/model_states/encoder_only.py>)

### 扩散 DiT 的 NVFP4 在线量化 · [sgl-project/sglang#55229](https://github.com/sgl-project/sglang/pull/55229)

没有 NVFP4 checkpoint 的 BF16/FP16 DiT 也能直接 W4A4 跑：Wan2.1-T2V-14B 单卡 B200 峰值显存 45.6→21.2 GiB、耗时 52.0→45.7 s，并可用 --quantization-ignored-layers 追加保 BF16 的层。

**未发现支持 · 目标基线不可用 · 静态分析**。vLLM-Ascend 快照里只有 LLM 侧的 4-bit scheme（W4A4_MXFP4 / W4A8-MXFP4 / W4A16_MXFP4，见 vllm_ascend/quantization/methods/w4a4/w4a4_mxfp4.py），device/hardware_profile.py 的 WeightFormat 也只列到 MXFP4，没有 NVFP4 这一格式；更关键的是 ascend 侧没有 diffusion/DiT 出图管线（只有 DiffusionGemma 这种 LLM 内 block-diffusion 的 model state），本 PR 的接入点（multimodal_gen/runtime/layers/quantization）在目标基线不存在。

- 依赖或阻塞。目标基线缺 diffusion 执行栈与 FP4 GEMM（Ascend 侧 MXFP4 走 npu_dynamic_mx_quant/GMM，格式与 NVFP4 的 E4M3 per-16 + FP32 per-tensor 不同），且 SGLang NPU 扩散只提供 mxfp4_npu 预量化/在线双级 MX 方案。
- 下一步。在 Ascend 基线快照 上确认 torch_npu 是否暴露 float4_e2m1fn_x2 的 matmul（参考 vllm_ascend/quantization/nz.py 的 FP4 打包约定）；若没有，则把需求落到 mxfp4_npu 路线并测 Wan2.1 的显存/PSNR。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/55229/files>)、[对照实现（w4a4_mxfp4.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/quantization/methods/w4a4/w4a4_mxfp4.py>)、[对照实现（hardware_profile.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/device/hardware_profile.py>)、[对照实现（__init__.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/worker/v2/model_states/__init__.py>)

### KV 分片 + Mooncake 分层缓存 · [sgl-project/sglang#46943](https://github.com/sgl-project/sglang/pull/46943)

开启 --enable-kv-cache-sharding 的 prefill 现在可以把每个 rank 自有的页写进共享 Mooncake，并在属主轮转或 prefill 重启后按 unified 键读回，避免重算超长前缀；同一批对象也能被未分片的 worker 读到。

**部分支持 · 证据不足 · 静态分析**。固定基线中的 AscendStore 可以通过 Mooncake 跨实例复用前缀，metadata.py 中的 @head_or_tp_rank 和 TPMismatchInfo.num_sub_keys 支持不同 TP 的子键映射。本 PR 的粒度是 HiCache 的 page_unified 布局，page_interleave 改变页的归属，由 cache_controller 按属主过滤 I/O，分片和未分片 worker 需命中同一对象键。现有 Ascend 证据只覆盖跨实例及不同 TP 的复用。

- 依赖或阻塞。尚未找到 AscendStore 支持分片 worker、普通 worker 与页属主变化后共用同一对象键的证据。兼容性还受 KV dtype、页大小和层/头边界影响。
- 下一步。核对 AscendStore 的读写键和页归属映射，验证分片写入后的普通 worker 读回，以及重启或属主变化后的读回，记录对象键和 storage 命中。
- 证据。[上游实现](<https://github.com/sgl-project/sglang/pull/46943/files>)、[对照实现（mooncake_backend.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store/backend/mooncake_backend.py>)、[对照实现（metadata.py）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/vllm_ascend/distributed/kv_transfer/kv_pool/ascend_store/metadata.py>)、[对照实现（kv_cache_pool_ascend_store.md）](<https://github.com/vllm-project/vllm-ascend/blob/f816cc746c8dc68d022999ae3fa7ff51038c5f71/docs/source/user_guide/feature_guide/kv_cache_pool_ascend_store.md>)


### 特性 PR 适配分级汇总

以下按本报告指定的 Ascend 基线评估，每个特性 PR 一行。分级来自本节证据的静态分析，不代表目标环境实测；混合 PR 按接通完整能力所需的最高难度归级，单独可复用的部分在表中说明。

“无需适配”表示已有同类能力可复用，仍须核对模型、芯片、镜像和配置；“低难度”主要涉及上游版本同步、配置及设备无关接口；“中难度”涉及局部接口、元数据、权重格式或已有 NPU 路径的对接；“高难度”涉及算子、执行器、分布式通信、内存生命周期或缺失模型/管线的较大改造。“无法适配（原实现）”限于绑定其他设备后端的原实现，同类能力可另行设计 NPU 方案；缺少模型或管线不能单独作为无法适配的依据。“待复核”表示现有证据不足以判断难度。低难度项仍需升级或回移，不能视为报告日基线已支持。

分类采用“侧别：一级分类 / 二级分类”，第一项为主分类，最多补一个次分类。框架侧描述服务与执行组织，模型侧描述模型能力接入，算子侧描述实际计算实现。模型侧 Attention、算子侧 Attention计算的二级分类直接写 MHA/GQA/MLA/DSA/GDN/KDA 等具体类别；模型名、后端与 Prefill/Decode 阶段在特性名称或说明中补充。

算子语言/DSL 与目标平台在算子侧分类后用括号注明，依据本 PR 修改的 kernel 或 PyTorch 组合计算；仅接通已有后端的 PR 归框架侧或模型侧。FlashInfer/AITER/CANN 为库，CUDA Graph/AclGraph 为执行机制，均不作为语言。完整范围见技能的 [三侧特性分类](../../.agents/skills/upstream-feature-radar/references/feature-taxonomy.md)。

性能评估先分级，再简述依据。正向收益按所述场景主要指标的相对改善幅度分为：**高收益 ≥20%**、**中收益 5%～<20%**、**低收益 >0%～<5%**；吞吐、降时、内存/容量分别注明，档位不能跨指标直接比较。另列**收益混合**（同一主要指标随场景有升有降）、**负收益**（所测主要指标退化）、**待验证**（缺有效对照、仅历史或模拟数据）和**无直接收益**（主要是接入、兼容或观测能力）。场景受限项在说明中保留退化与代价。分级依据归档上游证据，不代表本报告vLLM-Ascend基线实测；完整数据保留在 analysis.json，来源见各项链接。

| 特性 PR | 特性 | 特性类型 | 适配等级 | 主要依据与边界 | 性能提升评估 |
| --- | --- | --- | --- | --- | --- |
| [vllm-project/vllm#60358](https://github.com/vllm-project/vllm/pull/60358) | HiSparse 稀疏 KV 卸载在 ROCm(gfx950) 可用 | 框架侧：缓存与内存 / CPU/存储卸载；框架侧：缓存与内存 / 分层缓存 | 无需适配 | Ascend 的 HiSparse 是独立实现（AscendHiSparseBackend + 自有 host 池与 kernel），HIP/AITER 版本不可用也无需移植。 | **待验证**：属设备可用性扩展，正文只给功能与限制，没有吞吐/显存/KV 容量对照。 [性能依据](<https://github.com/vllm-project/vllm/pull/60358>) |
| [vllm-project/vllm#67300](https://github.com/vllm-project/vllm/pull/67300) | 分层草稿 LM head（Gemma4/NemotronH MTP） | 框架侧：投机推理 / MTP；模型侧：草稿模型与输出头 / MTP head | 低难度 | 上游代码与设备无关，主要工作是随 vLLM 版本同步后在图路径上验证一遍；Ascend 侧 Gemma4 草稿由 `AscendGemma4Speculator` 直接复用上游 `gemma4_mtp` 模型，因此 `masked_embedding` 会自动被实例化。 | **中收益（单卡）**：Gemma4 E4B（GB200、BF16、TP1、7 个 draft token）端到端 OTPS 在并发 32 时 +6.88%、并发 1 时 +0.52%，平均接受长度 3.3388→3.3468 基本不变。 [性能依据](<https://github.com/vllm-project/vllm/pull/67300>) |
| [vllm-project/vllm#71335](https://github.com/vllm-project/vllm/pull/71335) | InternVL 设备侧归一化 | 框架侧：多模态与池化 / 图像/视频/音频处理；框架侧：CPU优化 / 预处理 | 低难度 | 复用上游 FusedMMInputNorm 与能力门控，NPU 侧只需接原生实现，融合收益可另补 triton-ascend 归一化核。 | **待验证**：PR 只做正确性验证：ViT 输入与 CPU 归一化结果逐位一致（bf16、H200，Triton 与原生路径 0.0000% 元素差异），图像/视频在 eager 与 encoder CUDA graph 下贪心输出与 logprob 一致；没有吞吐或延迟数字。 [性能依据](<https://github.com/vllm-project/vllm/pull/71335>) |
| [vllm-project/vllm#69539](https://github.com/vllm-project/vllm/pull/69539) | Rust 前端 gRPC KV 事件流 | 框架侧：服务与路由 / API协议；框架侧：缓存与内存 / Prefix Cache | 低难度 | 改动是设备无关的 host 侧接口（Rust 前端服务 + 引擎握手字段 + publisher 额外 bind），随上游版本同步即可；Ascend 需要额外构建/部署 vllm-rs 并确认 --grpc-port 在 NPU 部署形态下可用，但不需要改 NPU kernel 或执行路径。 | **无直接收益**：只新增一条事件导出通道，不改调度与计算，正文无吞吐/延迟数据。 [性能依据](<https://github.com/vllm-project/vllm/pull/69539>) |
| [vllm-project/vllm#70913](https://github.com/vllm-project/vllm/pull/70913) | kwargs_refs 支持 Azure Blob 张量引用 | 框架侧：服务与路由 / API协议；框架侧：多模态与池化 / 图像/视频/音频处理 | 低难度 | 能力本体在 vLLM 前端，Ascend 插件不参与，随 vLLM 版本同步即生效；唯一额外动作是镜像内补装 `azure-storage-blob`（Ascend 现有 Dockerfile 未包含任何 azure 依赖）并把 `AZURE_STORAGE_*` 透传进容器。无芯片/CANN 相关限制。 | **无直接收益**：只新增一条取数通道与错误分类，不改变引擎吞吐；机制上通过把 Range 请求限定为 nbytes+1 字节避免 Azure SDK 为小对象预取 32 MiB 默认窗口，属挂载开销的规避而非吞吐提升。 [性能依据](<https://github.com/vllm-project/vllm/pull/70913>) |
| [vllm-project/vllm#69771](https://github.com/vllm-project/vllm/pull/69771) | RL 辅助输出按样本释放 | 框架侧：RL / 辅助输出 | 低难度 | 能力本身在训练侧、设备无关，Ascend 把 vLLM 同步到含该提交的版本即可获得 `AuxSampleReleaser` 与 `remove(keys)`。 | **中收益（场景受限）**：组内共享 salt 时逐样本释放吞吐比 0.97，避免 per-sample salt 的损失，4 样本组最多降到 0.907。 [性能依据](<https://github.com/vllm-project/vllm/pull/69771>) |
| [vllm-project/vllm#71018](https://github.com/vllm-project/vllm/pull/71018) | gRPC 无损 JSON 对象字段 | 框架侧：服务与路由 / API协议；框架侧：PD分离 / KV传输 | 低难度 | 纯协议层、与设备无关的改动，随上游 vLLM 版本同步即可获得，不需要任何 NPU 侧代码。 | **无直接收益**：只改编码精度与字段编码方式，不改变计算与通信量，吞吐/延迟无预期变化。 [性能依据](<https://github.com/vllm-project/vllm/pull/71018>) |
| [vllm-project/vllm#70649](https://github.com/vllm-project/vllm/pull/70649) | LLaVA 视觉塔设备侧归一化 | 框架侧：多模态与池化 / 图像/视频/音频处理；模型侧：多模态组件 / 视觉Encoder | 低难度 | 模型侧只多了一个 `input_norm` 模块与一个能力标记，设备无关；Ascend 只需把 pin 的 vLLM 升到含本 PR 的版本，NPU 上自动落到 `FusedMMInputNorm.forward_native`，无需新增 NPU 代码。 | **待验证**：处理器侧跳过 rescale/normalize、把 uint8 原始像素上传后在设备上算 (x*scale+bias)，预处理从 CPU 移到设备、H2D 像素体积按 dtype 缩小（uint8 对 float32 约 1/4）；本 PR 只验证了精度一致，没有吞吐数据。 [性能依据](<https://github.com/vllm-project/vllm/pull/70649>) |
| [vllm-project/vllm#71156](https://github.com/vllm-project/vllm/pull/71156) | Rust 前端导出 vllm:hisparse_* 指标 | 框架侧：可靠性与观测 / 指标；框架侧：缓存与内存 / 分层缓存 | 低难度 | 纯 Rust 侧指标注册与 serde 解码，与设备无关。 | **无直接收益**：不改执行路径，只把 HiSparse 的主机侧命中/未命中、H2D 字节、host 缓存占用、待处理页传输与三项驻留直方图暴露到 Rust 前端 `/metrics`。 [性能依据](<https://github.com/vllm-project/vllm/pull/71156>) |
| [vllm-project/vllm#71663](https://github.com/vllm-project/vllm/pull/71663) | gRPC 请求的 repetition_detection | 框架侧：服务与路由 / API协议 | 低难度 | 字段解析与 finish_reason 映射都在 Rust 前端，设备无关；引擎侧的检测是上游 `check_stop`，Ascend 的自定义调度器（`RecomputeScheduler`/`DyntraLB`）通过 `super().update_from_output()` 继承，无需 NPU 代码。 | **无直接收益**：只新增一个可选停止条件与对应 finish_reason 透传，不改变调度或算子路径。 [性能依据](<https://github.com/vllm-project/vllm/pull/71663>) |
| [sgl-project/sglang#11256](https://github.com/sgl-project/sglang/pull/11256) | ModernBERT 编码器 embedding 模型接入 | 模型侧：模型接入 / 新模型/新变体；框架侧：多模态与池化 / Embedding | 低难度 | 配套 vLLM 已有 modernbert 与 EncoderOnlyAttention，Ascend 也有 encoder_only model state，随版本同步即可。 | **无直接收益**：新增一个 encoder-only embedding 模型的可服务性，不改变既有模型吞吐；PR 只报与 HF 参考的 cosine similarity（1e-5 内）与 batch 1/2 的精度结论。 [性能依据](<https://github.com/sgl-project/sglang/pull/11256>) |
| [sgl-project/sglang#51923](https://github.com/sgl-project/sglang/pull/51923) | 按 checkpoint 自动解析 LoRA MoE runner | 框架侧：权重与适配器 / 量化执行路径；框架侧：权重与适配器 / LoRA | 低难度 | 启动期选择是纯主机侧判定（量化方案 → provider 家族 → runner 名），Ascend 已有 `_QUANT_MOE_LORA_IMPLS` 按 `QuantType` 运行时分发的等价扩展点，补一层启动期选择即可；当前只注册 W8A8，可选项少，接入成本低。 | **无直接收益**：只改启动期的 runner 默认值解析，不改变任何前向计算量；价值是开 LoRA 的量化 MoE 不必手工指定 `--moe-runner-backend`。 [性能依据](<https://github.com/sgl-project/sglang/pull/51923>) |
| [vllm-project/vllm#67532](https://github.com/vllm-project/vllm/pull/67532) | Mooncake Store 跨 PP 尺寸/层切分的 KV 复用 | 框架侧：缓存与内存 / 分层缓存；框架侧：并行与通信 / PP | 中难度 | AscendStore 仍按 PP rank 建 key，现有 prefill_pp_size 只能对齐单一 PP 尺寸；要等价需改 KeyMetadata、对象切分、lookup 枚举与 GVA 平面。 | **无直接收益**：价值在连通性而非提速：Llama-3.1-70B 跨 PP 载入 32K prefill 1.691 s，同 PP 对照 1.715 s，无缓存重算 4.385 s。 [性能依据](<https://github.com/vllm-project/vllm/pull/67532>) |
| [vllm-project/vllm#71736](https://github.com/vllm-project/vllm/pull/71736) | LFM3-VL / LFM3-Omni 语言骨干 LoRA | 框架侧：权重与适配器 / LoRA；模型侧：池化与适配器 / LoRA模块映射 | 中难度 | LoRA 映射与 `get_mm_mapping` 是设备无关的上游代码，同步版本即得，工作量很小。 | **无直接收益**：只增加 LoRA 适配器加载/映射能力，不改变推理算子与数据流，吞吐与延迟无预期变化。 [性能依据](<https://github.com/vllm-project/vllm/pull/71736>) |
| [sgl-project/sglang#51754](https://github.com/sgl-project/sglang/pull/51754) | Rust worker 接受外部 router encoder | 框架侧：PD分离 / Encoder分离；框架侧：服务与路由 / API协议 | 中难度 | vLLM 已有 ec_transfer_params 通道，Ascend 已实现 EC 连接器与 encoder-only 运行，缺 router 指定地址与只注册接收端这层语义。 | **无直接收益**：把媒体预处理与 ViT 前移到一个可被 router 复用的 encoder 副本，属部署拓扑与接入能力变化，正文无吞吐数据。 [性能依据](<https://github.com/sgl-project/sglang/pull/51754>) |
| [sgl-project/sglang#52402](https://github.com/sgl-project/sglang/pull/52402) | KVCR DRAM 驻留作为 KV 事件发布 | 框架侧：缓存与内存 / 分层缓存；框架侧：服务与路由 / 请求路由 | 中难度 | AscendStore 已能把 KV 事件带 ownership/medium/locality 上报，缺的是 DRAM 当前持页的库存语义与启动期拓扑校验。 | **待验证**：用 KVCR 真实持页替换「peer 页均可取」假设，收益体现在远端 hint 命中率与省下的 prefill token，无吞吐对照。 [性能依据](<https://github.com/sgl-project/sglang/pull/52402>) |
| [sgl-project/sglang#52960](https://github.com/sgl-project/sglang/pull/52960) | XPU FP8 MoE 加载即量化 | 框架侧：权重与适配器 / 在线量化 | 中难度 | 机制只是「量化时机前移」，不需要新 kernel，但要复刻到 Ascend 必须把 W8A8/W4A8 方案接到 vLLM 的 online 加载框架（meta 权重 + weight_loader 包装 + 本地专家量化时机），并叠加 Ascend 特有的 NZ/转置打包与 EP 非本地专家跳过。 | **高收益（加载/启动）**：gemma-4-26B-A4B-it 在 2×Arc Pro B65 上权重加载 50.4–81.4s 降到 15.7s、加载峰值宿主内存 19–29GiB 降到 11GiB，Qwen3.6-35B-A3B TP=2 由加载 OOM 变为 17.14GB/卡可服务。 [性能依据](<https://github.com/sgl-project/sglang/pull/52960>) |
| [sgl-project/sglang#51400](https://github.com/sgl-project/sglang/pull/51400) | DeepSeek-V4/V4.1 路由专家 LoRA | 框架侧：权重与适配器 / LoRA；模型侧：模型接入 / 权重映射 | 中难度 | Ascend 已有 MoE LoRA 通路，但 lora.md 明确 Fused MC2、EPLB 与多数量化不支持 LoRA，而 V4 默认走 MC2/W8A8，需切非 MC2 runner 并核对 per-expert 适配器。 | **无直接收益**：提供能力本身，正文只给训练-推理一致性（logprob 差 0.056~0.057），无吞吐/时延对照。 [性能依据](<https://github.com/sgl-project/sglang/pull/51400>) |
| [sgl-project/sglang#51922](https://github.com/sgl-project/sglang/pull/51922) | 量化专家接入 LoRA MoE runner | 框架侧：权重与适配器 / 量化执行路径；框架侧：权重与适配器 / 分片/重排 | 中难度 | 路由准入与 checkpoint 格式校验是主机侧逻辑，可参照实现；但 W8A16 重排与 GB300 调优表在 NPU 无对应用途，Ascend 要做的是把同样的准入校验挂到 `lora/quant_moe.py` 的注册表上，并按 `npu_grouped_matmul` 的 scale 列表做格式检查。 | **中收益（场景受限）**：为 E=256,N=640 的 per-channel FP8 专家补一份 Triton 调优表后，GB300 上 TP4 单请求 decode 由 183.8 tok/s 升到 200.0 tok/s（+8.8%），说明原默认配置不适合该形状。 [性能依据](<https://github.com/sgl-project/sglang/pull/51922>) |
| [sgl-project/sglang#54029](https://github.com/sgl-project/sglang/pull/54029) | MLU decode/breakable prefill 图与 profiler | 框架侧：图执行与编译 / 图捕获/重放；框架侧：可靠性与观测 / Profiling | 中难度 | Ascend 已有 ACLGraph 全图解码、分段 prefill 与基础 NPU profiler；缺口只是整次/按形状 trace 与 allocator 快照导出。 | **高收益（MLU 实测）**：MLU 上 Qwen3-8B BF16 输出吞吐升 1.15×–5.96×、TPOT 明显下降，代价是部分 DP 负载 TTFT 变差、显存约 +0.5%–1.0%。 [性能依据](<https://github.com/sgl-project/sglang/pull/54029>) |
| [vllm-project/vllm#67685](https://github.com/vllm-project/vllm/pull/67685) | Inkling 2 Small 在 AMD Instinct 可服务 | 模型侧：模型接入 / 新模型/新变体；算子侧：Attention计算 / GQA（Triton · AMD ROCm；Triton · AMD ROCm） [Triton实现](<https://github.com/vllm-project/vllm/blob/663027d9d9715854f20a68d87f4ce0faee104091/vllm/models/inkling2/amd/ops/attention.py>)、[Triton实现](<https://github.com/vllm-project/vllm/blob/663027d9d9715854f20a68d87f4ce0faee104091/vllm/models/inkling2/amd/attention.py>)、[Triton实现](<https://github.com/vllm-project/vllm/blob/663027d9d9715854f20a68d87f4ce0faee104091/vllm/models/inkling2/amd/ops/moe.py>)、[Triton实现](<https://github.com/vllm-project/vllm/blob/663027d9d9715854f20a68d87f4ce0faee104091/vllm/models/inkling2/amd/ops/triton_bmm.py>)、[Triton实现](<https://github.com/vllm-project/vllm/blob/663027d9d9715854f20a68d87f4ce0faee104091/vllm/models/inkling2/amd/ops/mxfp8.py>) | 高难度 | Ascend 快照里没有任何 `inkling` 代码、注册或测试，也没有等价模型。 | **无直接收益**：这是设备可用性接入，不是优化：4×MI355X（TP4）上解码步时 10.3 ms@1K、10.7 ms@100K（无投机），13.7/14.2 ms（DSpark 7 draft），GSM8K 94.8%（有 DSpark）/95.2%（无），NIAH 550 例全过。 [性能依据](<https://github.com/vllm-project/vllm/pull/67685>) |
| [vllm-project/vllm#71117](https://github.com/vllm-project/vllm/pull/71117) | Ergo（1.1T MoE / 55B 激活）模型接入；Ergo 的 DSpark 投机解码；Ergo 前端 renderer/parser（双实现）；QK-norm+RoPE 支持 NoPE 与 fp32 权重；per-expert RMSNorm 的 post-expert 融合；RELU2 融合 FP8 量化与 MXFP8 激活仿真 | 模型侧：模型接入 / 新模型/新变体；算子侧：激活与归一化 / RMSNorm/LayerNorm（CUDA C++ · NVIDIA CUDA；Triton · NVIDIA CUDA；Triton · NVIDIA CUDA；Triton · NVIDIA CUDA；Triton · NVIDIA CUDA） [CUDA C++实现](<https://github.com/vllm-project/vllm/blob/d6ee23fd2e8e9994ce05127c154f23822e8c1b50/csrc/fused_qknorm_rope_kernel.cu>)、[CUDA C++实现](<https://github.com/vllm-project/vllm/blob/d6ee23fd2e8e9994ce05127c154f23822e8c1b50/csrc/ops.h>)、[CUDA C++实现](<https://github.com/vllm-project/vllm/blob/d6ee23fd2e8e9994ce05127c154f23822e8c1b50/csrc/torch_bindings.cpp>)、[Triton实现](<https://github.com/vllm-project/vllm/blob/d6ee23fd2e8e9994ce05127c154f23822e8c1b50/vllm/models/ergo/nvidia/ops/norm.py>)、[Triton实现](<https://github.com/vllm-project/vllm/blob/d6ee23fd2e8e9994ce05127c154f23822e8c1b50/vllm/models/ergo/nvidia/ops/moe.py>)、[Triton实现](<https://github.com/vllm-project/vllm/blob/d6ee23fd2e8e9994ce05127c154f23822e8c1b50/vllm/model_executor/layers/fused_moe/post_expert_norm.py>)、[Triton实现](<https://github.com/vllm-project/vllm/blob/d6ee23fd2e8e9994ce05127c154f23822e8c1b50/vllm/model_executor/layers/quantization/utils/fp8_utils.py>)、[Triton实现](<https://github.com/vllm-project/vllm/blob/d6ee23fd2e8e9994ce05127c154f23822e8c1b50/vllm/model_executor/layers/quantization/utils/mxfp8_utils.py>) | 高难度 | 需在 vllm_ascend 新写 Ergo 端口与 NPU 核，且 Ascend 自研 MoE 没有 per-expert 输出的 post-GEMM2 钩子；910B 上还需确认 MXFP4/MXFP8 专家执行路径。 | **无直接收益**：新增模型接入，正文未给吞吐/延迟实测。 [性能依据](<https://github.com/vllm-project/vllm/pull/71117>) |
| [vllm-project/vllm#69478](https://github.com/vllm-project/vllm/pull/69478) | Gemma 4 slot decision 模型；PrefixLM 块区间分段 | 模型侧：模型接入 / 新模型/新变体；框架侧：调度与均衡 / Scheduler | 高难度 | Ascend 已有 Gemma4 适配，但 PrefixLM 块双向掩码要求后端支持分段与非因果，现有 FA/FIA 无此机制，需改执行器与掩码。 | **高收益**：把 Gemma 4 全注意力层从“全部层走 Triton unified attention”改为分页 KV 上的 varlen 段（H200 用 FA4、B200 用 FlashInfer trtllm-gen）后。 [性能依据](<https://github.com/vllm-project/vllm/pull/69478>) |
| [sgl-project/sglang#48943](https://github.com/sgl-project/sglang/pull/48943) | Nemotron-Diffusion-8B 双模式服务 | 模型侧：模型接入 / 新模型/新变体；算子侧：采样与归约 / Logits处理（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/486ba57cee9415abfa6ee7c8e595741195050d6b/python/sglang/kernels/ops/sampling/nemotron_diffusion_step_triton.py>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/486ba57cee9415abfa6ee7c8e595741195050d6b/python/sglang/kernels/ops/sampling/__init__.py>) | 高难度 | Ascend 只有 DiffusionGemma 一条块扩散链路且按 architecture 硬编码，需另写 Ascend ModelState，去噪步 kernel 要用 triton-ascend 重写。 | **收益混合**：GB200 上 8 条 GSM8K 短问题：并发 1 吞吐 311.6 vs AR 227.0 tok/s、并发 4 为 670.3 vs 520.3，但首 token 延迟更高。 [性能依据](<https://github.com/sgl-project/sglang/pull/48943>) |
| [sgl-project/sglang#54845](https://github.com/sgl-project/sglang/pull/54845) | PD 延迟分配策略支持 NIXL | 框架侧：PD分离 / KV传输 | 高难度 | vLLM/vLLM-Ascend 没有 prefill_complete 这类「decode 等 prefill 完成再分配 KV」的策略，也没有 NIXL 连接器。 | **无直接收益**：只是把既有延迟分配策略从 Mooncake 扩到 NIXL（PP=1），文档明确该策略不是通用吞吐提升。 [性能依据](<https://github.com/sgl-project/sglang/pull/54845>) |
| [sgl-project/sglang#52165](https://github.com/sgl-project/sglang/pull/52165) | DFlash2 Domino corrector 头 | 框架侧：投机推理 / D-Flash；算子侧：Attention计算 / MHA（Triton · NVIDIA CUDA；PyTorch组合 · CPU） [Triton实现](<https://github.com/sgl-project/sglang/blob/2e73dbc56947c04b68de6c6389b871e7e89541b9/python/sglang/kernels/ops/speculative/domino_corrector.py>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/2e73dbc56947c04b68de6c6389b871e7e89541b9/python/sglang/kernels/ops/speculative/__init__.py>)、[PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/2e73dbc56947c04b68de6c6389b871e7e89541b9/python/sglang/srt/speculative/domino_corrector.py>) | 高难度 | 先要在 vLLM/vLLM-Ascend 里补出 Domino corrector 的模型、权重映射与候选池采样，再把三个 CUDA_ONLY Triton kernel 改成 triton-ascend/Ascend C 或退回 torch_npu 组合算子，并把 rollout 纳入 ACL graph 捕获。 | **收益混合**：词表打分改扁平行后 batch 32 每块 GEMM 1280→66 µs、batch 64 2261→112 µs，端到端吞吐未给。 [性能依据](<https://github.com/sgl-project/sglang/pull/52165>) |
| [sgl-project/sglang#51918](https://github.com/sgl-project/sglang/pull/51918) | LoRA MoE 路由行 MXFP8/MXFP4 量化 | 算子侧：量化与转换 / Quant/Dequant（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/02cffc43c4450afb72517849d6753e6714e31478/python/sglang/kernels/ops/lora/moe/quant_blockscaled.py>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/02cffc43c4450afb72517849d6753e6714e31478/python/sglang/kernels/ops/lora/moe/fp8_quant.py>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/02cffc43c4450afb72517849d6753e6714e31478/python/sglang/kernels/ops/lora/moe/fused_act.py>)；算子侧：激活与归一化 / 融合激活量化（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/02cffc43c4450afb72517849d6753e6714e31478/python/sglang/kernels/ops/lora/moe/quant_blockscaled.py>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/02cffc43c4450afb72517849d6753e6714e31478/python/sglang/kernels/ops/lora/moe/fp8_quant.py>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/02cffc43c4450afb72517849d6753e6714e31478/python/sglang/kernels/ops/lora/moe/fused_act.py>) | 高难度 | 量化与打包是元素级 Triton，triton-ascend 理论可承载，但 E2M1 打包、E8M0 scale atom 与 NVFP4 4over6 误差配方需按 NPU 重写。 | **待验证**：把 LoRA-B、激活与下游 block-scaled 量化合并到一次 kernel 遍历，理论上可省一次激活写回和一次独立量化 launch，base-only forward 时还能省掉 LoRA 输入写回，但 PR 未给出任何时延或吞吐对照。 [性能依据](<https://github.com/sgl-project/sglang/pull/51918>) |
| [sgl-project/sglang#51921](https://github.com/sgl-project/sglang/pull/51921) | LoRA MoE FP8/block-scaled provider | 框架侧：权重与适配器 / 量化执行路径；模型侧：模型量化 / 量化checkpoint兼容 | 高难度 | provider 与 quant_info 是主机侧纯 Python，逻辑可参照，但下游必须有 NPU 的 block-scaled 专家 GEMM 与 per-token NVFP4 scale 生成。 | **低收益（场景受限）**：contiguous 构建把 token-scale 行检查编译掉后，B300 上 Beam 形状 per-token NVFP4 层的 2048 token prefill 从 565.7 µs 降到 556.7 µs（约 1.6%，decode 64 token 不变、输出逐位一致）。 [性能依据](<https://github.com/sgl-project/sglang/pull/51921>) |
| [sgl-project/sglang#53481](https://github.com/sgl-project/sglang/pull/53481) | Pi0.5 在线 W8A8 INT8 投影 | 模型侧：模型量化 / INT8；框架侧：权重与适配器 / 在线量化 | 高难度 | 先要在 vLLM-Ascend 补齐 Pi0.5 VLA 管线本身——Ascend 快照里搜不到 pi05/paligemma/action_expert 任何代码，只有 DiffusionGemma 一类扩散模型。 | **中收益（场景受限）**：RTX A6000、batch 1、3 相机、10 步去噪下 p50 由 106.1/107.7/107.8 ms 降到 89.6/89.9/89.8 ms（−15.5%～−16%），其中 prefix encoding 48→36 ms、action denoising 56→52 ms。 [性能依据](<https://github.com/sgl-project/sglang/pull/53481>) |
| [sgl-project/sglang#53198](https://github.com/sgl-project/sglang/pull/53198) | 树外平台声明 no-op KV pool 能力位 | 框架侧：缓存与内存 / KV Cache管理；框架侧：多模态与池化 / Embedding | 高难度 | 该 flag 是 SGLang 独有，且 NPU 走 in-tree 的 ascend 分支被直接拒绝，能力位对 Ascend 无行为变化；要支持须先实现 no-op KV pool 与 attention 读取路径。 | **无直接收益**：让 embedding 模式不必构造 MHA KV pool；Speed Tests 为 N/A，10k 分类评测与旧打补丁版本完全一致。 [性能依据](<https://github.com/sgl-project/sglang/pull/53198>) |
| [vllm-project/vllm#71276](https://github.com/vllm-project/vllm/pull/71276) | SDSA decode context parallelism；SDSA 索引器 workspace 尺寸上界 | 框架侧：长序列 / DCP；模型侧：Attention / DSA | 无法适配（原实现） | 基线无 Nemotron/SDSA 模型与后端，Ascend 的 DCP 只服务 MLA 与 SFA，不覆盖 GQA/MQA 与共享 K/V 的稀疏 decode，需先补模型与稀疏 attention 算子。 | **高收益**：单节点 TP+MTP 下 KV 容量约 3.7×、agentic 并发 14→28，每 GPU 输出吞吐 +42%（NVIDIA 实测）。 [性能依据](<https://github.com/vllm-project/vllm/pull/71276>) |
| [vllm-project/vllm#61310](https://github.com/vllm-project/vllm/pull/61310) | XPU 原生量化 MoE LoRA | 框架侧：权重与适配器 / LoRA；框架侧：权重与适配器 / 量化执行路径 | 无法适配（原实现） | XpuFusedMoe 及其 LoRA hooks 是 XPU 专用后端（依赖 vllm-xpu-kernels 的 SYCL/oneDNN kernel），NPU 不能执行。 | **高收益**：Arc Pro B70 上 Qwen3.6-35B-A3B TP2 + 专家 LoRA：并发 8 时 TPOT 63.31→32.86ms（block FP8）、69.98→29.17ms（per-tensor FP8），降 48–58%，输出吞吐 1.9–2.6×。 [性能依据](<https://github.com/vllm-project/vllm/pull/61310>) |
| [vllm-project/vllm#67145](https://github.com/vllm-project/vllm/pull/67145) | ROCM_AITER_FA FP8-query prefill | 框架侧：缓存与内存 / KV量化；模型侧：Attention / GQA | 无法适配（原实现） | 实现绑定 AITER Triton unified_attention 与 gfx950 FP8 语义，NPU 无法执行；Ascend 只有 HIF8 C8 的 latent KV 量化，GQA prefill 的 query 量化未见。 | **中收益**：单层 full-attention 在 32k+8k/100k+8k/200k+16k 由 3.20/8.99/38.08 降至 2.10/5.93/23.42 ms，服务 TTFT p50 1740→1651 ms。 [性能依据](<https://github.com/vllm-project/vllm/pull/67145>) |
| [vllm-project/vllm#64371](https://github.com/vllm-project/vllm/pull/64371) | KV 连接器进程 checkpoint 钩子；NIXL P/D 独立 restore 与 checkpoint 复用 | 框架侧：PD分离 / 连接器；框架侧：可靠性与观测 / 故障恢复 | 无法适配（原实现） | 特性建立在 GPUWorker 的进程 checkpoint 之上，而 Ascend 基线在 vllm_ascend/worker/worker.py 里把 checkpoint_prepare/checkpoint_restore 直接实现为 NotImplementedError（注释写明未在 Ascend 验证）。 | **无直接收益**：只新增 checkpoint/restore 生命周期与恢复后的重新握手，不改变稳态吞吐、显存或 KV 容量。 [性能依据](<https://github.com/vllm-project/vllm/pull/64371>) |
| [vllm-project/vllm#65716](https://github.com/vllm-project/vllm/pull/65716) | MXFP4 SiTU MoE 的 FlyDSL 后端；模块化 AiterW4A4Experts；MuseSpark1x MXFP4 与 MoRI（gfx1250） | 模型侧：模型量化 / FP4；框架侧：并行与通信 / EP | 无法适配（原实现） | 实现全部落在 AITER/FlyDSL grouped GEMM、ROCm block32 GEMM 与 MoRI EPv1 上，依赖 gfx1250 指令集与 AITER 包；NPU 既无这些 kernel 也无对应 IPC/集合通信后端，同类 MXFP4/W4A4 MoE 只能在 Ascend 侧用现有量化算子重做，不能搬这套代码。 | **待验证**：机制上减少了 MoE GEMM 的激活带宽（BF16 激活在 AITER 内部降到 a8w4/a4w4）与一次权重读取的 shuffle 开销，但 PR 正文未给出吞吐/延迟实测，收益幅度取决于 MXFP4 MoE 段在 step 时间中的占比。 [性能依据](<https://github.com/vllm-project/vllm/pull/65716>) |
| [sgl-project/sglang#54998](https://github.com/sgl-project/sglang/pull/54998) | Ming-Image-0.2 图层分解 | 模型侧：模型接入 / 新模型/新变体 | 无法适配（原实现） | 基线无图像扩散/DiT 运行时，Ming 依赖的 joint DiT、Bailing encoder、四通道 VAE 与 magi2 GEMM 均缺失。 | **无直接收益**：把 0.2 checkpoint 路由到既有 Ming 图像管线，属模型接入扩充，正文未给吞吐/延迟对照。 [性能依据](<https://github.com/sgl-project/sglang/pull/54998>) |
| [sgl-project/sglang#47017](https://github.com/sgl-project/sglang/pull/47017) | CPU Conv1d AMX 算子与 Conv1dLayer | 算子侧：卷积 / 双向Conv1d（C++（CPU） · CPU） [C++（CPU）实现](<https://github.com/sgl-project/sglang/blob/4be0ebb9185128a53564396de70eb989a5b7e6e4/python/sglang/kernels/aot/csrc/cpu/conv1d.cpp>)、[C++（CPU）实现](<https://github.com/sgl-project/sglang/blob/4be0ebb9185128a53564396de70eb989a5b7e6e4/python/sglang/kernels/aot/csrc/cpu/torch_extension_cpu.cpp>)；框架侧：权重与适配器 / 分片/重排 | 无法适配（原实现） | kernel 依赖 x86 AMX brgemm、cpublas 与 sgl-kernel 的 CPU AOT 扩展，NPU 无法执行。 | **高收益（场景受限）**：Intel CPU 上单算子 (3000,768,2304) 11.632→2.247 ms（5.18×）、(3000,768,240) 3.675→0.798 ms（4.61×）。 [性能依据](<https://github.com/sgl-project/sglang/pull/47017>) |
| [sgl-project/sglang#51917](https://github.com/sgl-project/sglang/pull/51917) | LoRA MoE 行缩放 FP8 分组 GEMM | 算子侧：GEMM / 量化GEMM（CuTe DSL · NVIDIA CUDA） [CuTe DSL实现](<https://github.com/sgl-project/sglang/blob/6b808f60510a8de75fb895b45535a95a3ddb410a/python/sglang/kernels/ops/lora/moe/cutedsl/kernel_sm90_fp8.py>)、[CuTe DSL实现](<https://github.com/sgl-project/sglang/blob/6b808f60510a8de75fb895b45535a95a3ddb410a/python/sglang/kernels/ops/lora/moe/cutedsl/kernel_sm100_fp8.py>)、[CuTe DSL实现](<https://github.com/sgl-project/sglang/blob/6b808f60510a8de75fb895b45535a95a3ddb410a/python/sglang/kernels/ops/lora/moe/cutedsl/api.py>) | 无法适配（原实现） | CuTe DSL kernel 直接用 SM90/SM100 的 TMA/TMEM 与 wgmma/tcgen05 指令，不能在 NPU 执行。 | **待验证**：为 per-channel FP8 的 LoRA MoE 打开 FP8 分组 GEMM 通路（权重/激活 E4M3 + 行级 fp32 缩放），可减半专家权重字节并使用 FP8 矩阵乘，但 PR 只报了 CPU 侧 API 测试，无吞吐或延迟对照。 [性能依据](<https://github.com/sgl-project/sglang/pull/51917>) |
| [sgl-project/sglang#51919](https://github.com/sgl-project/sglang/pull/51919) | SM100 block-scaled 分组 GEMM + LoRA | 算子侧：GEMM / 量化GEMM（CuTe DSL · NVIDIA CUDA） [CuTe DSL实现](<https://github.com/sgl-project/sglang/blob/b278b025c747e0dfe1cd08701160f949469c02bb/python/sglang/kernels/ops/lora/moe/cutedsl/kernel_sm100_blockscaled.py>)、[CuTe DSL实现](<https://github.com/sgl-project/sglang/blob/b278b025c747e0dfe1cd08701160f949469c02bb/python/sglang/kernels/ops/lora/moe/cutedsl/api.py>) | 无法适配（原实现） | SM100 block-scaled MMA 是 tcgen05 专有指令，NPU 无法执行；要在 Ascend 拿到同一能力得另行设计 MXFP4/MXFP8 专家分组矩阵乘并把 LoRA delta 融进 GMM epilogue，属另立方案而非移植。 | **待验证**：为 MXFP8/MXFP4/NVFP4 专家权重提供带 LoRA epilogue 的单 kernel 分组 GEMM，省掉「先写回 base 输出再加 LoRA delta」，但 PR 只说明 B300 上功能测试通过，没有时延数字。 [性能依据](<https://github.com/sgl-project/sglang/pull/51919>) |
| [sgl-project/sglang#55229](https://github.com/sgl-project/sglang/pull/55229) | 扩散 DiT 的 NVFP4 在线量化 | 模型侧：模型量化 / FP4；框架侧：权重与适配器 / 在线量化 | 无法适配（原实现） | 原实现绑定 FlashInfer 的 FP4 GEMM 与 Blackwell FP4 指令，且挂在 SGLang 的 diffusion（multimodal_gen）执行栈上。 | **收益混合**：单卡 B200 上 Wan2.1-T2V-14B（480x832、81 帧、20 步）52.0 s / 45.6 GiB → 45.7 s / 21.2 GiB。 [性能依据](<https://github.com/sgl-project/sglang/pull/55229>) |
| [vllm-project/vllm#70889](https://github.com/vllm-project/vllm/pull/70889) | ROCm MXFP4 MoE 路由专家捕获 | 框架侧：RL / 路由回放；模型侧：MoE/FFN / 路由专家 | 待复核 | Ascend 已有路由专家捕获，现有回归覆盖 Qwen BF16 MoE。该 PR 的 gpt-oss MXFP4、EP 与捕获组合在 Ascend W4A16 MXFP4 路径上尚未验证，需确认逐 token 路由结果后再判定覆盖。 | **无直接收益**：只是把既有 --enable-return-routed-experts 从 ROCm monolithic MXFP4 专家上的启动报错变成可用，PR 未给吞吐/延迟数据。 [性能依据](<https://github.com/vllm-project/vllm/pull/70889>) |
| [vllm-project/vllm#71631](https://github.com/vllm-project/vllm/pull/71631) | Rust 前端 logprobs/prompt_logprobs | 框架侧：服务与路由 / API协议 | 待复核 | 引擎侧已有 Python 前端验证过的 prompt logprobs。原 PR 的 Rust gRPC 远程前端需要同步上游代码，Ascend worker 的协议和部署兼容性尚未确认。 | **无直接收益**：只解除 Rust 前端的字段拒绝、补齐 proto 编解码并放宽响应大小上限，不改变引擎的采样、计算或显存占用。 [性能依据](<https://github.com/vllm-project/vllm/pull/71631>) |
| [sgl-project/sglang#46943](https://github.com/sgl-project/sglang/pull/46943) | KV 分片 + Mooncake 分层缓存 | 框架侧：缓存与内存 / 分层缓存；框架侧：缓存与内存 / KV Cache管理 | 待复核 | AscendStore 已有 Mooncake 跨实例缓存及 TP 子键映射。分片与未分片 worker 的同键共享及属主变化后的读回尚未确认，需验证后再判断改造范围。 | **待验证**：机制上把「prefill 重启后整段前缀重算」换成从共享 Mooncake 直接取回（e2e 断言 cached_tokens_details.storage 等于整段可缓存前缀、device/host 命中为 0），但 PR 正文没有吞吐/延迟/TTFT 实测。 [性能依据](<https://github.com/sgl-project/sglang/pull/46943>) |

共 **43 个特性 PR**：无需适配 **1** 个、低难度 **11** 个、中难度 **8** 个、高难度 **10** 个、无法适配（原实现） **10** 个、待复核 **3** 个。

## 性能增强

以下仍计为性能增强 PR，特性类型、算子语言与收益分级沿用上表口径。适配难度为相对本报告历史 Ascend 基线的静态改造成本估算；尚未逐项核对配套提交包含性及等价 NPU 路径，不表示报告日已支持或目标环境实测。表中保留算子/阶段与端到端收益的区别；同场景优化不可直接相加。

| 性能增强 PR | 变更摘要 | 特性类型 | 适配等级 | 主要依据与边界 | 性能提升评估 |
| --- | --- | --- | --- | --- | --- |
| [vllm-project/vllm#68033](https://github.com/vllm-project/vllm/pull/68033) | 在 `--monokernel` + gfx942（304 CU 的 MI300X/MI325X）TP4/TP8 下新增 `vllm/models/deepseek_v41/amd/largestep/` 一组 FlyDSL kernel，把 43–256。 | 算子侧：GEMM / 分组 GEMM（MoE decode 两段：gate-up+SwiGLU、down）（FlyDSL · AMD ROCm） [FlyDSL实现](<https://github.com/vllm-project/vllm/blob/4224a633d08685e5bb1b58b68551917a3702d2a0/vllm/models/deepseek_v41/amd/largestep/moe_ug.py>)、[FlyDSL实现](<https://github.com/vllm-project/vllm/blob/4224a633d08685e5bb1b58b68551917a3702d2a0/vllm/models/deepseek_v41/amd/largestep/moe_down.py>)、[FlyDSL实现](<https://github.com/vllm-project/vllm/blob/4224a633d08685e5bb1b58b68551917a3702d2a0/vllm/models/deepseek_v41/amd/largestep/moe_xq.py>)；算子侧：索引与路由 / pick 按专家分组排序表（FlyDSL · AMD ROCm） [FlyDSL实现](<https://github.com/vllm-project/vllm/blob/4224a633d08685e5bb1b58b68551917a3702d2a0/vllm/models/deepseek_v41/amd/largestep/moe_ug.py>)、[FlyDSL实现](<https://github.com/vllm-project/vllm/blob/4224a633d08685e5bb1b58b68551917a3702d2a0/vllm/models/deepseek_v41/amd/largestep/moe_down.py>)、[FlyDSL实现](<https://github.com/vllm-project/vllm/blob/4224a633d08685e5bb1b58b68551917a3702d2a0/vllm/models/deepseek_v41/amd/largestep/moe_xq.py>) | 无法适配（原实现） | kernel 依赖 AMD FlyDSL/AITER 的 MFMA fp8 指令与 gfx942 的 FP4→FNUZ 步骤，并直接读 mono decode 层生成的 gfx942 MXFP4 分块权重副本，NPU 上没有对应指令与权重布局。 | **收益混合（算子级）**：收益混合：AgentX c32 上 output tok/s +2.1%、ITL p50 -8.0%，但 TTFT p90 +5.3% 变差。 [性能依据](<https://github.com/vllm-project/vllm/pull/68033>) |
| [vllm-project/vllm#71321](https://github.com/vllm-project/vllm/pull/71321) | `runai_safetensors_weights_iterator` 在非分布式流式（`is_distributed=False`）但 TP=1 时也把 streamer 的目标设备设成 `cuda:<current_device>`。 | 框架侧：权重与适配器 / 权重加载（runai streamer 直传设备） | 中难度 | 改动本身只是设备串选择，但收益前提是 runai-model-streamer 能以 `npu:0` 为目标设备流式写入（PR 只验证过 `cuda:N`），需要先在 Ascend 上确认该库的 `stream_files(device=...)` 是否接受 npu 设备、并把 `is_cuda_alike` 门控换成平台无关判断。 | **高收益（加载/启动）**：高收益但仅限权重加载阶段：单卡 TP=1、`--load-format runai_streamer`（或 sharded）、runai-model-streamer 0.18.0 时，Qwen3-32B（61 GiB）的 `load_weights` 由 7.92 s 降到 1.51 s。 [性能依据](<https://github.com/vllm-project/vllm/pull/71321>) |
| [vllm-project/vllm#70540](https://github.com/vllm-project/vllm/pull/70540) | gfx950 上把 per-token-head KV cache 量化写入的并行度从 4 个 wave 收到 1 个，其它平台保持 num_warps=4。 | 算子侧：数据搬运与缓存 / KV读写（Triton · AMD ROCm） [Triton实现](<https://github.com/vllm-project/vllm/blob/519fc262862902424034211333e52566555b26c8/vllm/v1/attention/ops/triton_reshape_and_cache_flash.py>)、[Triton实现](<https://github.com/vllm-project/vllm/blob/519fc262862902424034211333e52566555b26c8/vllm/v1/attention/ops/int4_per_token_head.py>) | 无法适配（原实现） | 该参数依赖 AMD wave 宽度且 Ascend 的 KV 写入走 DeviceOperator.reshape_and_cache，代码不可复用，仅「按 dtype×head_size 扫并行度」的方法可借鉴。 | **收益混合（算子级）**：写 kernel 在 16,384 token、8 KV head 时 2.7–3.9×，但端到端 prefill -0.3%~-2.1%、decode 在正负 0.7% 内波动。 [性能依据](<https://github.com/vllm-project/vllm/pull/70540>) |
| [vllm-project/vllm#71149](https://github.com/vllm-project/vllm/pull/71149) | 把 rocm_aiter_mla_sparse.py 里 indexer K 量化缓存 gather kernel 的特化边界收窄：两支 kernel 都只对 num_tokens/num_batches 做 do_not_specialize，gfx950。 | 算子侧：数据搬运与缓存 / Gather/Scatter（Triton · AMD ROCm） [Triton实现](<https://github.com/vllm-project/vllm/blob/8d23ff10df2347e1bee7aa75fb00a8a018cefae4/vllm/v1/attention/ops/rocm_aiter_mla_sparse.py>) | 无需适配 | Ascend 无该 ROCm gather kernel，但 indexer_quant_cache_int8 已按同口径只对 num_tokens 关闭特化，属已有等价能力。 | **待验证（ROCm）**：把 gfx950 gather kernel 的 block table 宽度与 indexer 缓存块数恢复成编译期常量，省掉每个 program 的运行时参数读取与边界比较，同时保留 num_tokens/num_batches 不特化以维持 warmup 后一次编译。 [性能依据](<https://github.com/vllm-project/vllm/pull/71149>) |
| [vllm-project/vllm#71677](https://github.com/vllm-project/vllm/pull/71677) | 给 `vllm/models/deepseek_v41/amd/mono_decode.py` 的 `MERGE_WIDTHS` 增加 TP4 条目（target 7/14 行、draft 6/12 行），使 MI355X 上 TP4 副本的 DSv4.1。 | 框架侧：图执行与编译 / 编译优化 | 无法适配（原实现） | 合并启动依赖 `vllm/models/deepseek_v41/amd/mono/` 里为 CDNA4 调优的 persistent kernel 构建器（`DSV41MonoLayer.merges()` 按 CDNA4 前端取宽度），NPU 无法编译执行。 | **低收益（算子级）**：8×MI355X、单 TP4 副本、DSpark k=6 解码：1 个请求每步 −79~−87 µs（约 −1.8%），2 个请求每步 −85~−90 µs（约 −1.6%），合入后与两次启动的重放逐位一致（4 个 rank、7/14 target 行与 6/12 draft 行）。 [性能依据](<https://github.com/vllm-project/vllm/pull/71677>) |
| [vllm-project/vllm#69090](https://github.com/vllm-project/vllm/pull/69090) | 在 `vllm/v1/attention/ops/rocm_aiter_mla_sparse.py` 里让 gfx942（MI300X/MI325X）的 DeepSeek-V4/V4.1 稀疏 MLA decode 在 head 数为 32 的倍数时改走原先。 | 算子侧：Attention计算 / MLA（Triton · AMD ROCm） [Triton实现](<https://github.com/vllm-project/vllm/blob/a5969db85cff9df8542d3b898415e547757259e7/vllm/v1/attention/ops/rocm_aiter_mla_sparse.py>) | 无法适配（原实现） | 改动在 ROCm/aiter 的 Triton 稀疏 MLA 实现里（`_ON_GFX942` 常量、CDNA 专用 tiling 与 `waves_per_eu`），NPU 不能执行。 | **中收益（场景受限）**：DeepSeek-V4.1-Flash FP4、TP2、4×MI325X：总吞吐 c=1 +4.2%、c=4 +5.6%、c=8 +7.2%、c=16 +10.9%、c=32/64 +13.1%，同步把 TPOT 压低 4.4%~8.5%，TTFT 基本不变，AgentX trace +8.3%。 [性能依据](<https://github.com/vllm-project/vllm/pull/69090>) |
| [vllm-project/vllm#69142](https://github.com/vllm-project/vllm/pull/69142) | 改 `csrc/rocm/skinny_gemms*.cu` 的表与指令选择：新增 `on_gfx950()` 运行时判定。 | 算子侧：GEMM / Dense GEMM（HIP C++ · AMD ROCm） [HIP C++实现](<https://github.com/vllm-project/vllm/blob/90db80ed04f7c5a78cbcb0294be9233404b1689a/csrc/rocm/skinny_gemms.cuh>)、[HIP C++实现](<https://github.com/vllm-project/vllm/blob/90db80ed04f7c5a78cbcb0294be9233404b1689a/csrc/rocm/skinny_gemms_wvsplitk.cu>) | 无法适配（原实现） | 改动是 ROCm HIP C++ kernel 与 CDNA 指令（`v_dot2_f32_bf16`/`v_dot2c_f32_f16`、MFMA、LDS 与 YTILE 布局），NPU 无法编译执行。 | **收益混合（ROCm）**：分片形状（`M % tile != 0`）延迟降 2%~22%（MI300X fp16 N=2..5 最多 −22%，MI350X −2%~−10%），无实测回退。 [性能依据](<https://github.com/vllm-project/vllm/pull/69142>) |
| [vllm-project/vllm#70919](https://github.com/vllm-project/vllm/pull/70919) | 新增 PPBroadcast 抽象（NcclBroadcast/CopyEngineBroadcast），把 last stage 每步的 sampled tokens+counts 与 draft tokens 广播从专用 NCCL 通信组搬到 CUDA。 | 框架侧：并行与通信 / PP；框架侧：并行与通信 / 通信重叠 | 无法适配（原实现） | 依赖 CUDA copy engine 的 peer copy、stream memory op（wait_flag/write_flag/write_remote_flag）与 IPC/FABRIC 句柄共享，Ascend 上没有对应通道。 | **低收益（B300 prefill）**：B300 PP4 上 prefill-heavy 吞吐 +2.5%、mean TTFT -2.5%（DeepSeek-R1 NVFP4 / V3.2 FP8）。 [性能依据](<https://github.com/vllm-project/vllm/pull/70919>) |
| [vllm-project/vllm#71525](https://github.com/vllm-project/vllm/pull/71525) | ROCm 上 DeepSeek-V4.1 DSpark draft 的最后一次 mHC post-mix 从 mhc_post_torch。 | 模型侧：草稿模型与输出头 / Eagle3/D-Flash drafter | 无法适配（原实现） | AITER mhc_post 是 ROCm 专用算子，NPU 无法执行。 | **待验证**：MI355X 上 DSv4.1 draft 尾部每 decode step 9 个 kernel、63.7us，post-mix 由 6 次 launch 换 1 次 AITER mhc_post 后 5.7us。 [性能依据](<https://github.com/vllm-project/vllm/pull/71525>) |
| [vllm-project/vllm#71560](https://github.com/vllm-project/vllm/pull/71560) | 把 ROCm 上 DeepSeek-V4.1 的 SWA decode metadata 构建从每组 8 次 launch 改成任意 batch 1～2 次 launch：新增每行 ragged 计数 counts 缓冲与新 kernel。 | 算子侧：索引与路由 / 索引生成（Triton · AMD ROCm） [Triton实现](<https://github.com/vllm-project/vllm/blob/45c4f24f97755c8c1f256497d7ee7021f167d45e/vllm/models/deepseek_v41/amd/ops/swa_decode_meta.py>)；模型侧：Attention / SWA | 高难度 | kernel 本身是普通 Triton（triton-ascend 有编译可能），但它绑定 ROCm 专用的 DeepseekV41ROCMAiterSparseSWAMetadataBuilder、gfx950 门控与其 metadata/buffer 布局。 | **待验证**：MI355X 上每组 SWA metadata 由 8 次 launch 的 15.3-18.9us 降至 4.0-8.1us，并支持 draft metadata 原地刷新。 [性能依据](<https://github.com/vllm-project/vllm/pull/71560>) |
| [vllm-project/vllm#69378](https://github.com/vllm-project/vllm/pull/69378) | `AiterFlashAttentionMetadataBuilder.build()` 删掉 `gpu_sync_allowed()` 包裹的 `common_attn_metadata.seq_lens.cpu()` 阻塞式 device→host 拷贝。 | 框架侧：CPU优化 / Host调度开销 | 无需适配 | Ascend 的 indexer_kpool.py 和 dsa_v1.py 已优先使用 CPU 侧序列长度，两种 CPU 镜像均缺失时仍回落到 seq_lens.cpu()。原 PR 的 AITER 后端无需移植，长 prefill 场景是否走 Ascend 的 D2H 回退需通过目标环境 profile 确认。 | **中收益（ROCm 长 prefill）**：MI355X 的 Muse Spark 在长 prefill threshold=1024 时，4/8 卡输出吞吐提升 6.3%/9.0%，平均 TTFT 降 12.5%/18.3%。带 DSpark 的 8 卡配置吞吐升 1.7%，其他模型的少量负向变化在同版本测量波动内。 [性能依据](<https://github.com/vllm-project/vllm/pull/69378>) |
| [vllm-project/vllm#53918](https://github.com/vllm-project/vllm/pull/53918) | 扩展 AITER 的 QK-Norm+RoPE+KV-cache 融合 pass：RoPE 白名单加入 head_dim 512，支持 Gemma4 无权重 V-norm，pass 改为按形状注册。 | 框架侧：图执行与编译 / 编译优化 | 无法适配（原实现） | 融合算子落在 AITER HIP kernel，不可移植；Ascend 已有同构的 QKVNormRopeFusionPattern 与自带 V-norm 的 Triton 核，但 q/k 融合硬门控 head_size==128，Gemma4 的 512 层走不到。 | **低收益（ROCm 短输入吞吐）**：Gemma4-31B FP8 同条件对照下 ISL1024/OSL256、并发 1–64 输出吞吐升 1.0%–2.7%。 [性能依据](<https://github.com/vllm-project/vllm/pull/53918>) |
| [vllm-project/vllm#66484](https://github.com/vllm-project/vllm/pull/66484) | 在 gpt-oss 的 `triton_kernels` MXFP4 MoE 路径上新增 `_constrain_gfx942_tiles`：gfx942 没有 FP4 指令、内核内要把 MXFP4 上转，默认 tile 偏慢，于是按 GEMM 行数。 | 框架侧：权重与适配器 / 量化执行路径；模型侧：MoE/FFN / 模型专用融合路径 | 无法适配（原实现） | tile 常量是 MI325X（304 CU）上对 `triton_kernels` MXFP4 matmul 的实测扫描结果，绑定 CDNA3「无 FP4 指令 + 内核内上转」这一前提与 opt-flags 注入点。 | **高收益（算子级）**：gpt-oss-20b（MI325X，TP1）batch-1 decode 2.6x（TPOT 9.6→3.6 ms）、c16 +40~50%、c64 +21~29%、c128 +14~20%。 [性能依据](<https://github.com/vllm-project/vllm/pull/66484>) |
| [vllm-project/vllm#66485](https://github.com/vllm-project/vllm/pull/66485) | 为 ROCm CDNA3 打开 64 段 split-KV softmax：`TritonAttentionMetadataBuilder.__init__` 新增 `elif current_platform.is_rocm()` 分支。 | 框架侧：长序列 / 长上下文执行 | 无法适配（原实现） | 该收益只存在于上游 CUDA/ROCm Triton paged-attention 的「分段 softmax 暂存」设计里（段数与暂存行数强耦合，`test_triton_softmax_scratch_matches_the_kernel_stride` 就在校验这一点）。 | **高收益（场景受限）**：Qwen3-8B bf16 KV、batch-1 decode 的 TPOT：8K -14%（5.49→4.74 ms）、32K -36%（9.05→5.77 ms）、100K -54%（18.57→8.57 ms）；batch 4（32K）基本持平，说明阈值边界不回归。 [性能依据](<https://github.com/vllm-project/vllm/pull/66485>) |
| [vllm-project/vllm#67506](https://github.com/vllm-project/vllm/pull/67506) | sample logprobs 改为每个客户端一次批量打包（LogprobsLists.gather_requests 与 packed_logprobs），替代每个 output 三个小数组。 | 框架侧：CPU优化 / 序列化；框架侧：服务与路由 / 后处理 | 中难度 | 传输层改动与设备无关，但 Ascend recompute 调度器把合成 output 前插到 outputs[0:0]，与按前插前下标计算的行区间冲突，会整体错位，须同步改成先插入再打包。 | **中收益（场景受限）**：768 并发下前端每步解码 5.46→1.27 ms、引擎编码约 1.7×，生成吞吐约 +14%。 [性能依据](<https://github.com/vllm-project/vllm/pull/67506>) |
| [vllm-project/vllm#61962](https://github.com/vllm-project/vllm/pull/61962) | ROCm MoRI 在 prepare() 里把激活预量化成 MXFP8，dispatch 只传 1+1/32 字节每元素而非 BF16 的 2 字节。 | 框架侧：并行与通信 / EP；框架侧：权重与适配器 / 量化执行路径 | 无需适配 | MoRI/AITER 实现绑定 gfx950 不可移植；Ascend 已有等价路径，dispatch 前用 npu_dynamic_mx_quant 量化到 FP8+e8m0，无需改代码。 | **中收益（ROCm 多卡 EP）**：8×MI355X 上 DeepSeek-V4.1-Flash 的 DEP8/4/2 输出吞吐 +18.6%/11.8%/8.6%，TPOT -14.6%/10.7%/7.9%。 [性能依据](<https://github.com/vllm-project/vllm/pull/61962>) |
| [vllm-project/vllm#69435](https://github.com/vllm-project/vllm/pull/69435) | 为 absorbed MLA 的 kv_b_proj Q/V LoRA 新增分组 GEMM，只计算各 adapter 的 token，替代全 slot 计算后掩码。 | 算子侧：GEMM / Batched GEMM（Triton · NVIDIA CUDA；PyTorch组合 · CPU） [Triton实现](<https://github.com/vllm-project/vllm/blob/43cb1e9c614a6a2e68f30c17845e943115f12b17/vllm/lora/ops/triton_ops/lora_grouped_linear_op.py>)、[PyTorch组合实现](<https://github.com/vllm-project/vllm/blob/43cb1e9c614a6a2e68f30c17845e943115f12b17/vllm/lora/ops/torch_ops/lora_ops.py>)；框架侧：权重与适配器 / LoRA | 中难度 | Ascend 的 PunicaWrapperNPU 未实现该接口会 NotImplementedError，且 MLA 把 kv_b_proj 吸收成 W_UK_T/W_UV，挂点不同；需先补接口再接回退。 | **中收益**：单 token/8 slot 下 Q 投影 70.29→6.08 µs；GLM-5.3-Flash 4×H20 输出吞吐 502.93→537.13 tok/s、TPOT 20.63→18.79 ms。 [性能依据](<https://github.com/vllm-project/vllm/pull/69435>) |
| [vllm-project/vllm#69380](https://github.com/vllm-project/vllm/pull/69380) | 把 ROCm `ROCM_AITER_FA` extend-chunk 的 token→row 表从 `[chunks, requests, tokens]` 广播相等比较再 `sum`/`cumsum`。 | 框架侧：CPU优化 / Host调度开销 | 无需适配 | Ascend 不复用 rocm_aiter_fa，同类 token 到 request 映射已在 flashmla.py 用 torch.searchsorted 完成。 | **中收益（场景受限）**：host 侧建表 0.30→0.14 ms（1 个请求、60k 缓存 token）与 34→0.32 ms（16 个请求、120k）。 [性能依据](<https://github.com/vllm-project/vllm/pull/69380>) |
| [vllm-project/vllm#71734](https://github.com/vllm-project/vllm/pull/71734) | Cohere /v2/embed 不再先把 pooling 输出转成 Python float 列表再 struct.pack：build_typed_embeddings 改为直接接收 Sequence[PoolingRequestOutput]。 | 框架侧：服务与路由 / 后处理；框架侧：CPU优化 / 序列化 | 低难度 | 纯前端协议层改动，复用 vLLM 自带的 encode_pooling_output_base64 / encode_pooling_output_float，Ascend 无需额外改动。 | **低收益**：64 条文本的 ["base64"] 请求响应构造 p50 由 1.874 降到 0.892 ms，端到端 HTTP p50 由 53.057 降到 51.648 ms；float+base64 混合格式的配对中位数节省 3.543 ms，但 95% bootstrap 区间跨 0。 [性能依据](<https://github.com/vllm-project/vllm/pull/71734>) |
| [vllm-project/vllm#62886](https://github.com/vllm-project/vllm/pull/62886) | 给 ZenCPUExpertsInt8 增加 process_weights_after_loading：调用 zentorch 新增的 zentorch_preprocess_weights 把 [E,N,K] int8 专家权重按专家重新分配存储。 | 框架侧：权重与适配器 / 量化执行路径；模型侧：模型量化 / INT8 | 无法适配（原实现） | 实现依赖 zentorch 的 zentorch_preprocess_weights 与 ZenDNN 的原地重排约定（N*4 字节补偿行），是 AMD Zen CPU 专属库加 is_zen_cpu() 门控，NPU 无对应 backend；且 NPU 侧不存在“缺补偿行就复制每个专家”的回退路径，没有要移植的收益点。 | **高收益**：40 层、256 专家的 Qwen3.6-35B-A3B W8A8 在单路 32 核上峰值 RSS 由 90.7 GiB 降到 70.9 GiB，gsm8k exact_match 保持 0.95±0.05。 [性能依据](<https://github.com/vllm-project/vllm/pull/62886>) |
| [vllm-project/vllm#71581](https://github.com/vllm-project/vllm/pull/71581) | ROCm DSpark 改为一次 context_wkv_proj GEMM 出全部草稿层 KV，并只做 KV 的 RoPE+量化写回，去掉逐层完整 GEMM 与 dummy query。 | 模型侧：草稿模型与输出头 / D-Flash drafter；模型侧：Attention / MLA | 无需适配 | Ascend 基线已有等价实现：dspark.py 用一次 GEMM 出全部草稿层 KV 且只写 KV，仅写入核与本 PR 不同。 | **高收益（ROCm context-KV 阶段）**：8×MI355X 草稿图 context-KV 阶段 176.1→104.3 µs（-40.8%），整段草稿图 -5.3%，端到端在噪声内。 [性能依据](<https://github.com/vllm-project/vllm/pull/71581>) |
| [sgl-project/sglang#50961](https://github.com/sgl-project/sglang/pull/50961) | 四个 Cosmos3 模型（Sim-Auto、Transfer-Auto、Sim-Bimanual、Sim-Transfer）的管线级提速：输入 stage 先发起相机加载并返回、latent stage 边等边 VAE 编码。 | 框架侧：多模态与池化 / 扩散管线；算子侧：激活与归一化 / SiLU/SwiGLU（CUDA C++ · NVIDIA CUDA） [CUDA C++实现](<https://github.com/sgl-project/sglang/blob/ea5d801e7baed3828c067109f4ff8bd3511a40d3/python/sglang/kernels/jit/csrc/elementwise/wan_norm_silu_post.cuh>) | 高难度 | 可搬的只有编排逻辑（clip 加载与 VAE 编码重叠、锚帧按 latent 帧数编码、chunk 复用、in-place K/V 历史、schedule 复用）。 | **高收益**：H200 上 Sim-Auto 约 +70%（4 卡 Ulysses4 约 +140%）、Sim-Bimanual +30%、Sim-Transfer +20%，默认 quality 下不再位等价。 [性能依据](<https://github.com/sgl-project/sglang/pull/50961>) |
| [sgl-project/sglang#54812](https://github.com/sgl-project/sglang/pull/54812) | 把 PD DCP relayout 的 pack 窗口切分从 scheduler 下沉到真正持有 pack buffer 的 Mooncake/NIXL transfer worker：common/utils.py 新增 dcp_pack_windows。 | 框架侧：PD分离 / KV传输；框架侧：长序列 / DCP | 无需适配 | 目标基线没有该瓶颈：Mooncake connector 用 _get_decode_only_dcp_metadata 把 P 侧序列按 DCP shard 直接映射成 pull 列表，NPU 侧无 pack 上限。 | **中收益**：B300 1P1D、DeepSeek-Coder-V2-Lite DCP2 下 TTFT 中位 -14.0%、均值 -10.2%，E2E 均值 -7.5%。 [性能依据](<https://github.com/sgl-project/sglang/pull/54812>) |
| [sgl-project/sglang#53500](https://github.com/sgl-project/sglang/pull/53500) | ROCm 把首个客户端多请求 prefill 触发的 extend-attention Triton JIT 编译提前到启动预热，补发一对 bs=2 的 /generate 后二进制不再按 bs 分支。 | 框架侧：图执行与编译 / 编译优化 | 无需适配 | Ascend 不执行这颗 kernel，但已有等价预热：AscendTritonJitKernel 与 jit_warmup_registry 在启动窗口按 warmup keys 预编译。 | **高收益（加载/启动）**：MI355X + gpt-oss-120b 冷启动 TTFT 中位 1268→314 ms（约 -75%），热缓存对照 312 ms。 [性能依据](<https://github.com/sgl-project/sglang/pull/53500>) |
| [sgl-project/sglang#54955](https://github.com/sgl-project/sglang/pull/54955) | `model_executor/model_runner.py::maybe_warmup_bf16_gemms` 在 `SGLANG_WARMUP_BF16_GEMM_MAX_M` 未设置时，给 Kimi K3.1 的默认 bf16 GEMM sweep。 | 框架侧：图执行与编译 / 编译优化 | 无需适配 | Ascend 的启动 warmup 走 kernel_warmup.py 的 JitWarmupRegistry 且已排除非 CUDA 设备，无对应 sweep。 | **待验证（ROCm）**：让 ROCm 上未显式设置 `SGLANG_WARMUP_BF16_GEMM_MAX_M` 的 Kimi K3.1 启动跳过默认 bf16 GEMM 形状 sweep。 [性能依据](<https://github.com/sgl-project/sglang/pull/54955>) |
| [sgl-project/sglang#55092](https://github.com/sgl-project/sglang/pull/55092) | Pi0.5（OpenPI VLA）的 Action Expert 在 BF16 CUDA 下改用 PyTorch 原生 masked GQA。 | 模型侧：Attention / GQA；框架侧：多模态与池化 / 扩散管线 | 无法适配（原实现） | GQA 探测绑定 CUDA SDPA 的 `SDPAParams`/`can_use_*_attention`，且整条链路依赖 multimodal_gen 的 VLA 执行器、VLADensePrefixCache 与 Action CUDA Graph。 | **高收益（场景受限）**：Pi0.5 十步去噪在 H200 BS1 端到端 62.56→45.35ms（1.38×）、去噪段 1.62×，BS8 端到端 1.19×；RTX PRO 6000 BS1 1.21×、BS8 1.08×，H200 BS16/32 约 1.15×。 [性能依据](<https://github.com/sgl-project/sglang/pull/55092>) |
| [sgl-project/sglang#51924](https://github.com/sgl-project/sglang/pull/51924) | 给量化 LoRA 的 Marlin/CUTEDSL 执行补调优数据：`lora/dense/configs/sm100.plans.json` 新增 prefill rank≤16、token≤2048 以及 K≥7168、N∈[2048,2304]。 | 框架侧：权重与适配器 / LoRA；框架侧：权重与适配器 / 量化执行路径 | 无法适配（原实现） | 表项是为 Marlin kernel（`sgl_kernel` 的 `moe_wna16_marlin_gemm`）和 CUTEDSL 基础 GEMM 的 CUDA tile 参数、SM 数、warp 数与 shared-memory 时序调出来的，NPU 上没有对应 kernel 也没有 occupancy 语义可选。 | **收益混合（场景受限）**：B300 上 512 本地专家的 block-128 FP8 共享布局解码改用 Marlin plan 后，4 组层对比里 3 组快 1.13%–2.37%，rank8/256 decode tokens 一组慢 1.78%（正文记为可接受例外），prefill 选择未变。 [性能依据](<https://github.com/sgl-project/sglang/pull/51924>) |
| [sgl-project/sglang#51994](https://github.com/sgl-project/sglang/pull/51994) | 在 `MarlinPairProvider` 构造时缓存 `torch.cuda.get_device_capability` 并据此设 `down_gemm_first = capability[0] >= 10`，给。 | 框架侧：权重与适配器 / LoRA；框架侧：图执行与编译 / 图捕获/重放 | 无法适配（原实现） | 改的是 CUDA 双流入队顺序，收益来源是 Marlin block 为抢 shared memory 提前拿到发射时机，NPU 的 stream/event 调度与 Ascend MoE LoRA（在 GMM 边界注入 delta）机制不同，无法照搬这套先后关系。 | **中收益（场景受限）**：per-channel FP8 解码 64 tokens 的单层时延在 B300 无 adapter 上 491.5→424.3 µs、GB300 带 adapter 上 491.9→420.1 µs，即 −13.7%/−14.6%。 [性能依据](<https://github.com/sgl-project/sglang/pull/51994>) |
| [sgl-project/sglang#51596](https://github.com/sgl-project/sglang/pull/51596) | 把 MiniMax-M3.1 decode 中路由专家的 per-token NVFP4 输入量化从 TRTLLM-Gen MoE 调用内部提到主 stream，改为 `quantize_nvfp4_per_token_input()` 返回带。 | 模型侧：MoE/FFN / 模型专用融合路径；框架侧：图执行与编译 / CUDA Graph | 无法适配（原实现） | 原实现绑定 flashinfer TRTLLM-Gen MoE 与 `nvfp4_quantize(backend="cute-dsl")`，并要求 Blackwell(SM100) 与 FP4 硬件。 | **待验证**：decode 每层把路由输入的 per-token FP4 量化移出 alt stream 关键路径与 router GEMM 并行，量化调用与输入未变故输出不变；PR 未给单独加速比，只在合并测量中确认 GSM8K 95.22% 与 1.7k–40k token 贪心 token 完全一致。 [性能依据](<https://github.com/sgl-project/sglang/pull/51596>) |
| [sgl-project/sglang#55096](https://github.com/sgl-project/sglang/pull/55096) | 在 diffusion 归一化 Triton kernel 里新增 `apply_rms_weight_bf16`（`FROM_RSTD` 分支），让 SANA-WM 已经算好的 FP32 倒数 RMS 与逐通道权重在同一个 kernel。 | 算子侧：激活与归一化 / RMSNorm/LayerNorm（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/998d205e66e774e5523e99588475d9e517dd6241/python/sglang/kernels/ops/diffusion/norm/rmsnorm_cast_before_weight_bitexact.py>)；模型侧：多模态组件 / DiT | 无法适配（原实现） | 新算子由 `_CUDA` 能力门禁与 `is_cuda()`/`torch.version.hip is None` 硬门控，且目标基线（vLLM-Ascend）没有 SGLang `multimodal_gen` 扩散运行时作为宿主。 | **低收益**：B200 上 SANA-WM 端到端 p50 19.007→18.325 s（-3.6%），串行吞吐 0.0526→0.0546 req/s。 [性能依据](<https://github.com/sgl-project/sglang/pull/55096>) |
| [sgl-project/sglang#55112](https://github.com/sgl-project/sglang/pull/55112) | 新增 Triton kernel `sana_wm_spatial_glu` 并在 `_ConvLayer._depthwise_glu` 接线：把 SANA-WM 每个去噪步里 20 个带 bias 的 3×3 NCHW depthwise 卷积连同其后的。 | 算子侧：卷积 / 卷积融合（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/32598c9e4895c57b1633f1906297c607c24f20af/python/sglang/kernels/kda_kernels/sana_wm_spatial_glu.py>)；算子侧：激活与归一化 / SiLU/SwiGLU（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/32598c9e4895c57b1633f1906297c607c24f20af/python/sglang/kernels/kda_kernels/sana_wm_spatial_glu.py>) | 无法适配（原实现） | 原 kernel 按 CUDA/SM100 的 cuDNN depthwise 舍入语义编写并硬门控 SM100，目标基线既无该扩散管线也无该能力位，同类 depthwise+GLU 融合需按 Ascend Conv2D 语义另写。 | **低收益**：B200 单卡同工况下 SANA-WM 端到端中位 18.9974→18.1399 s、denoise 中位 18.2129→17.3434 s、吞吐 0.0526→0.0551 req/s，峰值显存 18.31→18.00 GiB。 [性能依据](<https://github.com/sgl-project/sglang/pull/55112>) |
| [sgl-project/sglang#55097](https://github.com/sgl-project/sglang/pull/55097) | 把 `flux2_gated_resnorm` CUDA JIT kernel 模板化到 `kHidden=2048` 并新增 `try_anima_gated_resnorm`，使 Anima 每个 block 在 self-attention 与。 | 算子侧：激活与归一化 / RMSNorm/LayerNorm（CUDA C++ · NVIDIA CUDA） [CUDA C++实现](<https://github.com/sgl-project/sglang/blob/6daf23e634ff1e78aa32e6aeb872602e7ea4c671/python/sglang/kernels/jit/csrc/diffusion/flux2_gated_resnorm.cuh>)；模型侧：多模态组件 / DiT | 无法适配（原实现） | 原实现是 SM103 专属的 CUDA JIT 模板 kernel，目标基线没有 Anima 管线也没有 CUDA JIT 通道，gated-residual+LayerNorm+调制 的融合需按 Ascend 方案另实现。 | **中收益**：B300 上 Anima PNG p50 2544→2383 ms、HTTP p50 2531→2370 ms，串行吞吐 0.390→0.415 req/s。 [性能依据](<https://github.com/sgl-project/sglang/pull/55097>) |
| [sgl-project/sglang#55106](https://github.com/sgl-project/sglang/pull/55106) | 为 FLUX.2 VAE 解码器中 65536 token 的单头全上下文注意力新增 Triton 行内 softmax kernel 与分块 GEMM 路径（768 行 query tile、复用 192 MiB 行列工作区），在。 | 算子侧：Attention计算 / MHA（Triton · NVIDIA CUDA；PyTorch组合 · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/88c5c23f47461630dfb69326bde0ddc1e438a9c0/python/sglang/kernels/ops/diffusion/attention/flux2_vae.py>)、[PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/88c5c23f47461630dfb69326bde0ddc1e438a9c0/python/sglang/kernels/ops/diffusion/attention/flux2_vae.py>)；算子侧：采样与归约 / Softmax（Triton · NVIDIA CUDA；PyTorch组合 · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/88c5c23f47461630dfb69326bde0ddc1e438a9c0/python/sglang/kernels/ops/diffusion/attention/flux2_vae.py>)、[PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/88c5c23f47461630dfb69326bde0ddc1e438a9c0/python/sglang/kernels/ops/diffusion/attention/flux2_vae.py>) | 无法适配（原实现） | SM103 专属 dispatch 加 `torch.cuda` 流/捕获检查与 BF16 CUDA 布局假设，目标基线没有 FLUX.2 VAE 解码器，分块全上下文注意力需改用 Ascend 的注意力算子另设计。 | **低收益**：B300、2048×2048/4 步的 FLUX.2-klein 上，HTTP p50 742→708 ms、PNG p50 790→754 ms、吞吐 1.223→1.278 req/s。 [性能依据](<https://github.com/sgl-project/sglang/pull/55106>) |
| [sgl-project/sglang#53521](https://github.com/sgl-project/sglang/pull/53521) | 把权重类型 id 编进 Marlin MoE 的 JIT 模块 key，并用 if constexpr 只实例化当前权重类型，kernel 集合与 SASS 不变。 | 框架侧：图执行与编译 / 编译优化；框架侧：权重与适配器 / 量化执行路径 | 无法适配（原实现） | Marlin 模板为纯 CUDA C++，Ascend 无该实现也不存在「一个 JIT 模块装全部权重类型」的开销；仅构建策略可参考。 | **高收益（加载/启动）**：冷启动构建 242.7 s → 44.8/65.0/76.3 s，Inkling-2-Mini 单卡 ready-to-roll 662.6→510.0 s（-23%），稳态吞吐不变。 [性能依据](<https://github.com/sgl-project/sglang/pull/53521>) |
| [sgl-project/sglang#52236](https://github.com/sgl-project/sglang/pull/52236) | 在 DeepEP 缓冲构建（集合式）时新增 resolve_topology：对 8 卡 TP 组先 all_gather_object 主机身份与本地 CUDA 能力，确认全部落在同一台 B200(SM10.0) 主机且未开 TBO 后，把。 | 框架侧：并行与通信 / EP | 无法适配（原实现） | SM 数参数用于 DeepEP NVLink kernel，Ascend 快照未发现 DeepEP 后端（仅 deepep_* 名称字符串用于序列并行判定），dispatch/combine 走自有实现。 | **中收益**：8×B200 GLM-5.3 稳态吞吐 1,627.82→1,943.61 tok/s/GPU（+19.40%），TTFT p90 -27.41%。 [性能依据](<https://github.com/sgl-project/sglang/pull/52236>) |
| [sgl-project/sglang#44417](https://github.com/sgl-project/sglang/pull/44417) | 为 GLM-5.3-Flash 的 DSA k-pool indexer 在 gfx950 上做加载期权重堆栈、三路投影合并与写尾融合，并把 CUDA 的元数据融合与 replay copy 开到 HIP。 | 算子侧：Attention计算 / DSA（Triton · AMD ROCm；CUDA C++ · AMD ROCm；PyTorch组合 · AMD ROCm） [Triton实现](<https://github.com/sgl-project/sglang/blob/0a5c2c25a50e821e37a163a50e835006c84fdd08/python/sglang/srt/layers/attention/dsa/kpool_fp8_index.py>)、[CUDA C++实现](<https://github.com/sgl-project/sglang/blob/0a5c2c25a50e821e37a163a50e835006c84fdd08/python/sglang/kernels/jit/csrc/dsa/kpool_topk_transform.cuh>)、[PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/0a5c2c25a50e821e37a163a50e835006c84fdd08/python/sglang/srt/layers/attention/dsa/dsa_indexer_kpool.py>)、[PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/0a5c2c25a50e821e37a163a50e835006c84fdd08/python/sglang/srt/models/deepseek_common/deepseek_weight_loader.py>)；算子侧：索引与路由 / TopK（Triton · AMD ROCm；CUDA C++ · AMD ROCm；PyTorch组合 · AMD ROCm） [Triton实现](<https://github.com/sgl-project/sglang/blob/0a5c2c25a50e821e37a163a50e835006c84fdd08/python/sglang/srt/layers/attention/dsa/kpool_fp8_index.py>)、[CUDA C++实现](<https://github.com/sgl-project/sglang/blob/0a5c2c25a50e821e37a163a50e835006c84fdd08/python/sglang/kernels/jit/csrc/dsa/kpool_topk_transform.cuh>)、[PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/0a5c2c25a50e821e37a163a50e835006c84fdd08/python/sglang/srt/layers/attention/dsa/dsa_indexer_kpool.py>)、[PyTorch组合实现](<https://github.com/sgl-project/sglang/blob/0a5c2c25a50e821e37a163a50e835006c84fdd08/python/sglang/srt/models/deepseek_common/deepseek_weight_loader.py>) | 无法适配（原实现） | 实现为 ROCm JIT 的 .cuh/Triton 与 gfx950 门控，NPU 无法执行；Ascend 走 CANN key_pool 与自有 metadata builder，仅「单权重 wk+weights_proj」思路可借鉴。 | **中收益**：MI355X TP4 下并发 1 decode step 11.15→10.54 ms（-5.5%）、TPOT 2.12→1.97 ms（-7.1%），Agentic P90 +9.3%。 [性能依据](<https://github.com/sgl-project/sglang/pull/44417>) |
| [sgl-project/sglang#49036](https://github.com/sgl-project/sglang/pull/49036) | 让 gfx950 的 bf16 KDA state pool 走快路径：packed decode 按本地 head 数出 bf16 launch 表，chunked prefill 从 bf16 池读入 fp32 再 RNE 存回。 | 算子侧：Attention计算 / KDA（CUDA C++ · AMD ROCm；Triton · AMD ROCm） [CUDA C++实现](<https://github.com/sgl-project/sglang/blob/91247fa6f798798e84e59cdb0c3ecbdd9295e91f/python/sglang/kernels/kda_kernels/csrc/attention/kda_prefill_gfx950.cu>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/91247fa6f798798e84e59cdb0c3ecbdd9295e91f/python/sglang/kernels/ops/attention/fla/kda_packed_decode_rowstream.py>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/91247fa6f798798e84e59cdb0c3ecbdd9295e91f/python/sglang/kernels/ops/attention/fla/fused_recurrent.py>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/91247fa6f798798e84e59cdb0c3ecbdd9295e91f/python/sglang/srt/layers/attention/linear/kernels/kda_triton.py>)；框架侧：缓存与内存 / KV Cache管理 | 中难度 | ROCm 实现不可搬，但 bf16 递归状态池这一配置维度 Ascend 已接 mamba_ssm_cache_dtype，缺的是 fla_npu KDA 对 bf16 状态的确认与实测。 | **中收益**：MI355X 上 KDA 状态更新每层最多 -52.6%、MTP verify -54.0%，端到端 ITL -1.0%~-4.9%，state 池槽位 841→1,630。 [性能依据](<https://github.com/sgl-project/sglang/pull/49036>) |
| [sgl-project/sglang#51126](https://github.com/sgl-project/sglang/pull/51126) | 新增 gfx950 的 FlyDSL kernel kda_verify_gfx950，把 causal conv 与 safe-gate delta rule 合成一次 launch 并顺带写 ReplaySSM 的 rawv/rawk/g/beta。 | 算子侧：Attention计算 / KDA（FlyDSL · AMD ROCm；Triton · AMD ROCm） [FlyDSL实现](<https://github.com/sgl-project/sglang/blob/55b5b6ed2671b60f28134aba09f121e8e02d66a9/python/sglang/kernels/ops/attention/linear/kda_verify_gfx950_flydsl/kernel.py>)、[FlyDSL实现](<https://github.com/sgl-project/sglang/blob/55b5b6ed2671b60f28134aba09f121e8e02d66a9/python/sglang/kernels/ops/attention/linear/kda_verify_gfx950_flydsl/__init__.py>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/55b5b6ed2671b60f28134aba09f121e8e02d66a9/python/sglang/kernels/ops/attention/linear/fused_kda_conv_recurrent_verify.py>) | 无法适配（原实现） | 实现依赖 AITER 的 FlyDSL 工具链与 gfx950 的 wave/DPP 级编程（8 lane 共享状态列、三次 DPP add 把状态留在寄存器），NPU 上无对应 DSL 与指令。 | **中收益（e2e 部分为旧基线对照）**：MI355X TP4、16 heads、6 draft tokens 的 KDA verify 每层 kernel：B6 8.5→7.2 µs、B16 13.6→9.6 µs、B64 38.2→27.8 µs（B≤4 与 HIP 基本持平），对应每层省 1.3~10.4 µs×34 层。 [性能依据](<https://github.com/sgl-project/sglang/pull/51126>) |
| [sgl-project/sglang#51636](https://github.com/sgl-project/sglang/pull/51636) | 把 decode/verify 步的 Engram 查表结果提前到首层之前，并把各层 value 投影放到 engram_kv_stream 旁路流上。 | 框架侧：并行与通信 / 通信重叠；框架侧：图执行与编译 / CUDA Graph | 高难度 | 重叠部分 Ascend 已有对应物（multistream_dsv4_dsa_overlap、prepare_engram 钩子、engram NPU 查表），但 DSA Wo-A 核与 row_bucket 图策略需另写。 | **低收益**：4×B200、TP4/EP4、8K 输入/1K 输出下输出吞吐 C1 +2.93%、C128 +3.14%（含输入 token 口径 +2.87%～+3.23%），8,340 token 的 C1 请求 TTFT 286.3–290.3 ms（基线 290.0–291.6 ms）。 [性能依据](<https://github.com/sgl-project/sglang/pull/51636>) |
| [sgl-project/sglang#53801](https://github.com/sgl-project/sglang/pull/53801) | pi0.5 分组动作去噪改走 ragged 路径：新增 vla/pi05_ragged.py 里的 VLARaggedPrefixCache（按固定行距打包每个请求的真实前缀 K/V，动作 K/V 紧跟自身前缀写入）与。 | 框架侧：多模态与池化 / 扩散管线；框架侧：图执行与编译 / 图捕获/重放 | 无法适配（原实现） | 原实现绑定 torch.nn.attention.varlen（CUDA flash-attn 变长核）与 torch.cuda.CUDAGraph，而 vLLM-Ascend 基线没有 pi0.5/VLA 扩散服务栈（在 vllm_ascend/ 下检索 diffusion、VLA、paligemma、pi0 均无命中），无法直接搬用。 | **高收益**：RTX 5090 闭环 4 机器人（3 相机、10 步、180 ms 周期）中位响应延迟 211 ms→135–151 ms、吞吐 19.2→22.0 req/s，3 机器人 117–122 ms→75–83 ms。 [性能依据](<https://github.com/sgl-project/sglang/pull/53801>) |
| [sgl-project/sglang#54696](https://github.com/sgl-project/sglang/pull/54696) | decode 分组 kernel 增加 V_TOKENS_LAST：V 按 [BLOCK_DV, BLOCK_N] 与 K 同向寻址，kv_indices 每 tile 只加载一次，仅 batch=1 的 SM90+ 启用。 | 算子侧：Attention计算 / GQA（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/5e64d2e18f2d5db8162d90c38eeb32ad6726f0a7/python/sglang/kernels/ops/attention/decode_attention.py>)；算子侧：数据搬运与缓存 / KV读写（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/5e64d2e18f2d5db8162d90c38eeb32ad6726f0a7/python/sglang/kernels/ops/attention/decode_attention.py>) | 无法适配（原实现） | 依赖 NVIDIA SM 寄存器预算与异步拷贝，是纯 CUDA Triton 调度技巧；Ascend 走 CANN 融合算子，无对应内核可施加。 | **中收益**：B200 单请求 120K/2K 吞吐 64.71→68.32（+5.6%），kernel 级长上下文 +14%~+21%，8K 内与 batch>1 基本持平。 [性能依据](<https://github.com/sgl-project/sglang/pull/54696>) |

共 **41 个性能增强 PR**。适配等级：无需适配 **8** 个、低难度 **1** 个、中难度 **4** 个、高难度 **3** 个、无法适配（原实现） **25** 个、待复核 **0** 个。

性能收益分级：高收益 **10** 个、中收益 **14** 个、低收益 **8** 个、收益混合 **4** 个、负收益 **0** 个、待验证 **5** 个、无直接收益 **0** 个。

## 排除与待复核

| PR | 分类 | 理由 |
| --- | --- | --- |
| [vllm-project/vllm#71496](https://github.com/vllm-project/vllm/pull/71496) | 维护 | 把 15 个受限 `torch.cuda` API 的检查从 `tools/pre_commit/check_forbidden_strings.py` 的自研正则迁到 Ruff `TID251`。 |
| [vllm-project/vllm#71442](https://github.com/vllm-project/vllm/pull/71442) | 修复 | 修复 ModernBertDecoder 在 PP 中间 stage 上的三处崩溃：`tests/models/utils.py` 的 `dummy_hf_overrides` 在申请的层数多于 checkpoint 的 `layer_types`。 |
| [vllm-project/vllm#69390](https://github.com/vllm-project/vllm/pull/69390) | 修复 | 把 `fbgemm_fp8`、modelopt 的逐通道静态 FP8（`FP8_PER_CHANNEL_PER_TOKEN` / `MIXED_PRECISION`，即 `KFp8StaticChannel.key`）与 `fp8_per_channel`。 |
| [vllm-project/vllm#71538](https://github.com/vllm-project/vllm/pull/71538) | 维护 | 把 `tests/utils.py:wait_for_gpu_memory_to_clear` 里的 HIP 内存查询子进程拆成只依赖 torch 的 `tests/hip_memory.py`。 |
| [vllm-project/vllm#71267](https://github.com/vllm-project/vllm/pull/71267) | 修复 | 把 HiSparse 常驻表更新的 host 侧打包从「按页一行（`pages` 行 × `2+num_groups` 列）」改成「按字段一行（`2+num_groups` 行 × `pages` 列）」，使。 |
| [vllm-project/vllm#61584](https://github.com/vllm-project/vllm/pull/61584) | 修复 | `determine_available_memory` 在 `profile_run` 之后。 |
| [vllm-project/vllm#70961](https://github.com/vllm-project/vllm/pull/70961) | 修复 | 修正 SWA 与投机解码共存的 KV cache 页大小协商：Attention.get_kv_cache_config 不再让 draft 层继承 target 的 skip_page_size_padded（仅非 draft 层取用），并在。 |
| [vllm-project/vllm#71608](https://github.com/vllm-project/vllm/pull/71608) | 修复 | 在 VideoMediaIO.load_base64 的 video/jpeg 分支先收集逐帧解码结果，并在 np.stack 合并前按各帧 nbytes 之和计入 MediaDecodedBudget，使超预算的帧序列在分配合并数组前就被。 |
| [vllm-project/vllm#71423](https://github.com/vllm-project/vllm/pull/71423) | 修复 | FlashInfer CuteDSL SM90 MoE 专家层初始化时，用 num_experts 按 ep_size 均分（余数补给低 rank）由 ep_rank 推导 local_expert_offset，替换原来硬编码的 0，修复 Elastic。 |
| [vllm-project/vllm#71628](https://github.com/vllm-project/vllm/pull/71628) | 维护 | 只在 tests/v1/simple_kv_offload/test_worker.py 的两处 raw 缓冲区写入后各插入一次 torch.accelerator.synchronize()，让默认流上的写入先落地、再执行 worker。 |
| [vllm-project/vllm#68083](https://github.com/vllm-project/vllm/pull/68083) | 修复 | Qwen3OmniMoeAudioEncoder.prepare_encoder_metadata 在 --mm-encoder-attn-backend=FLASHINFER 时改用 MMEncoderAttention 的。 |
| [vllm-project/vllm#71640](https://github.com/vllm-project/vllm/pull/71640) | 维护 | 只给 test_inkling2_sharded_sampling_outputs_match 加 current_platform.is_rocm() 的 skip，并把。 |
| [vllm-project/vllm#70801](https://github.com/vllm-project/vllm/pull/70801) | 重构 | 把 XPU_MLA_SPARSE 后端从自建的 XPUMLASparseMetadata 与手写 build()/forward_mqa 迁到 SparseMLACommonMetadata、SparseMLACommonMetadataBuilder。 |
| [vllm-project/vllm#71212](https://github.com/vllm-project/vllm/pull/71212) | 重构 | MLAAttention 新增构造期参数 writes_shared_kv_cache 与属性 writes_kv_cache，把「绑定目标层 KV 存储」和「跳过 KV 写入」两件事解耦：HY-V4 DFly 草案层改为构造时解析目标 MLA。 |
| [vllm-project/vllm#71664](https://github.com/vllm-project/vllm/pull/71664) | 维护 | 新增 .buildkite/scripts/hardware_ci/check-rocm-kernel-recorder.sh。 |
| [vllm-project/vllm#71120](https://github.com/vllm-project/vllm/pull/71120) | 维护 | 把 Transformers 依赖区间抬到 >=5.16.1,<5.26.0 并在 CI 锁 5.25.1，同时在 ROCm 测试侧加 use_kernels=False 规避 5.25 起默认开启的 HF kernels。 |
| [vllm-project/vllm#70906](https://github.com/vllm-project/vllm/pull/70906) | 修复 | PP microbatch cap 的积压估算改为把 waiting 请求的 num_computed_tokens 计为已完成，使 KV connector 已加载的块不再被当成 prefill 积压。 |
| [vllm-project/vllm#71625](https://github.com/vllm-project/vllm/pull/71625) | 维护 | 把 CMakeLists.txt 里每个可选 CUDA kernel 重复的「CUDA 版本 if/else + cuda_archs_loose_intersection + set_gencode_flags_for_srcs + 状态打印」样板抽成。 |
| [vllm-project/vllm#71683](https://github.com/vllm-project/vllm/pull/71683) | 维护 | 只改 `.github/CODEOWNERS` 里 ROCm/AMD 相关路径（`/vllm/**/*rocm*`、`/csrc/rocm`、`/vllm/models/*/amd`、quark/aiter 等）的负责人列表，并在。 |
| [vllm-project/vllm#68262](https://github.com/vllm-project/vllm/pull/68262) | 修复 | 修 `MooncakeStoreScheduler.build_connector_meta` 新建请求分支的 `token_len`：把。 |
| [vllm-project/vllm#71737](https://github.com/vllm-project/vllm/pull/71737) | 维护 | 只新增 recipes/models/Qwen/Qwen4-35B-A3B.yaml 一份部署配方：NVFP4 KV cache + fp8 indexer、MTP 3 draft、qwen4 tool/reasoning parser、AMD 的。 |
| [vllm-project/vllm#62530](https://github.com/vllm-project/vllm/pull/62530) | 维护 | ROCm 10.1 基线镜像升到 torch 2.14.0 / torchvision 0.29.2、tilelang 0.1.15。 |
| [vllm-project/vllm#70788](https://github.com/vllm-project/vllm/pull/70788) | 修复 | 把 FlexKVConnectorV1 的转发补齐到当前 connector API：构造时把 kv_cache_config 交给 FlexKVConnectorV1Impl，并转发 kv_cache_access。 |
| [vllm-project/vllm#71741](https://github.com/vllm-project/vllm/pull/71741) | 维护 | 只在 `recipes/models/Qwen/Qwen4-35B-A3B.yaml` 里把 FP8 变体的 `supported_hardware` 加上 `m890`，并新增 M890 专用的 `hardware_overrides`。 |
| [vllm-project/vllm#71316](https://github.com/vllm-project/vllm/pull/71316) | 修复 | 修复 `vllm/models/nemotron_shortcut/nvidia/gdp.py` 中 `_spec_branch` 在 MTP verify 窗口不齐（ragged，budget 被截断或某些请求无 draft）时的 GPU→CPU 同步。 |
| [vllm-project/vllm#66013](https://github.com/vllm-project/vllm/pull/66013) | 修复 | 修两个「某个 PP stage 没有 MoE 层时 EPLB 启动挂死」：一是 `instanttensor_weights_iterator` 的集合式加载判定从「本 rank 的专家集合非空」改为按配置的 `ep_filter_enabled`。 |
| [vllm-project/vllm#68189](https://github.com/vllm-project/vllm/pull/68189) | 修复 | 修复 DeepSeek-V4.1 在 gfx942 上用 `--quantization-config '{"linear":"fp8_per_channel"}'` 在线改量化时加载/前向崩溃。 |
| [vllm-project/vllm#70949](https://github.com/vllm-project/vllm/pull/70949) | 修复 | 修复 `ECCPUConnector` 在 `Scheduler.reset_encoder_cache()` 后仍继续提供旧权重算出的 CPU 区编码：新增 `ECCPUConnector.reset()` 转发到调度侧 delegate。 |
| [vllm-project/vllm#71508](https://github.com/vllm-project/vllm/pull/71508) | 维护 | 从 `.buildkite/intel_jobs/test-intel.yaml` 的 spec-decode 作业命令里删掉 `--ignore=tests/v1/spec_decode/test_speculators_correctness.py`。 |
| [vllm-project/vllm#71566](https://github.com/vllm-project/vllm/pull/71566) | 维护 | 在 `InlineAuxOutputSchedulerConnector.cap_external_hit` 拒绝「越过 `routed_experts_prompt_start` 且缺路由专家行」的外部 KV 命中时补一条。 |
| [vllm-project/vllm#57153](https://github.com/vllm-project/vllm/pull/57153) | 维护 | 纯文档修正：把 `/pause`、`/resume`、`/is_paused`、`/update_weights`、`/init_weight_transfer_engine`、`/get_world_size` 等 RL/运维路由从。 |
| [vllm-project/vllm#71796](https://github.com/vllm-project/vllm/pull/71796) | 维护 | 在 `recipes/models/moonshotai/Kimi-K3.1-Pro.yaml` 里新增 `b200_agentx` 部署配方。 |
| [vllm-project/vllm#71527](https://github.com/vllm-project/vllm/pull/71527) | 修复 | 修 `--remote-generation-url`（`GrpcLlm`）下 prompt cache 计数错误：`inference.proto` 的 `PromptInfo` 新增。 |
| [vllm-project/vllm#71613](https://github.com/vllm-project/vllm/pull/71613) | 维护 | 在 AMD 的 Buildkite 脚本 `.buildkite/scripts/hardware_ci/run-amd-test.sh` 里，preflight 之后后台启动 `ModelRegistry.fill_model_info_cache()`。 |
| [vllm-project/vllm#71792](https://github.com/vllm-project/vllm/pull/71792) | 维护 | 只改 CI 配置：把 `.buildkite/test_areas/models_basic.yaml` 里 MI300/MI355 两个 Inkling 2 job 的 `working_dir` 从 `/vllm-workspace/tests`。 |
| [vllm-project/vllm#71653](https://github.com/vllm-project/vllm/pull/71653) | 修复 | 修 Rust 前端 gRPC 丢失「显式 0 惩罚」的问题：`inference.proto` 的 `DecodingParameters.presence_penalty`/`frequency_penalty` 改为 `optional float`。 |
| [vllm-project/vllm#71491](https://github.com/vllm-project/vllm/pull/71491) | 维护 | 测试小修：把 `tests/distributed/test_comm_ops.py` 里 `single_pp_stage_test_worker` 硬编码的 `torch.device(f"cuda:{rank}")` 换成。 |
| [vllm-project/vllm#71832](https://github.com/vllm-project/vllm/pull/71832) | 维护 | 只往 `recipes/models/moonshotai/Kimi-K3.1-Pro.yaml` 追加 `mi355x_agentx_pd` 预设：MI355X + `moriio` P/D 连接器 + `vllm-router==0.1.17`，覆盖。 |
| [vllm-project/vllm#70577](https://github.com/vllm-project/vllm/pull/70577) | 修复 | 把 `vllm/model_executor/models/transformers/legacy.py` 里硬编码的 `is_roberta = "roberta" in model_type` + `pad_token_id` 偏移，改成扫描模型自身的。 |
| [vllm-project/vllm#71777](https://github.com/vllm-project/vllm/pull/71777) | 维护 | 只改 `rust/AGENTS.md`（128→149 行）：把「模型相关行为留在该模型自己的 renderer/parser/processor，共享 crate 只加注册行」从 Parsers 段提升到 crate ownership，新增。 |
| [vllm-project/vllm#71798](https://github.com/vllm-project/vllm/pull/71798) | 修复 | Rust `Qwen3CoderToolParser`（MiMo、Step-5 复用它）在构造时检查 tokenizer 是否具备 builder 声明的全部 marker token，具备则用 `with_token_markers(true)` 让。 |
| [vllm-project/vllm#71519](https://github.com/vllm-project/vllm/pull/71519) | 修复 | 把 Rust `vllm-text` 的 HF 模型文件解析从「有缓存快照就整目录当本地模型（缺的文件一律视为不存在）」改成按文件解析：快照里有的文件直接用、`.no_exist/<commit>/<file>` 视为该 commit 缺失、其余按仓库。 |
| [vllm-project/vllm#71132](https://github.com/vllm-project/vllm/pull/71132) | 维护 | 把 arm64 CUDA 镜像（GH200/DGX Spark 的 `:docker: Build arm64 image` 用）从独立 `image_build_arm64.sh` 并入 `image_build.sh` + 新增 bake target。 |
| [vllm-project/vllm#71868](https://github.com/vllm-project/vllm/pull/71868) | 维护 | requirements/cuda.txt 把 flashinfer-python 由 0.7.6 提到 0.7.6.post1，该补丁版（flashinfer-ai/flashinfer#10333）让 H100 SXM 继续用已安装的通用 SM90。 |
| [vllm-project/vllm#70015](https://github.com/vllm-project/vllm/pull/70015) | 修复 | 用 typing_extensions.TypeAliasType 定义具名别名 ResponseInputList，并让 ResponsesRequest.input 改成 str &#124; ResponseInputList，避免在 CPython。 |
| [vllm-project/vllm#71799](https://github.com/vllm-project/vllm/pull/71799) | 修复 | DelimitedReasoningParser::wrap_visible_format 改为按 token 拼推理块。 |
| [vllm-project/vllm#70073](https://github.com/vllm-project/vllm/pull/70073) | 重构 | 把 CPU KV 卸载 worker 的平台相关部分抽成 CopyEngine + DeviceRuntime 两套接口：新增 cpu/engines/{base,factory,torch}.py 与。 |
| [vllm-project/vllm#71439](https://github.com/vllm-project/vllm/pull/71439) | 重构 | 删除 RoutedExperts 上已无用的 lora_base_layer_prefix：get_expert_mapping（含 SubstitutedRoutedExperts 版本）直接产出普通 checkpoint 名，load_weights。 |
| [vllm-project/vllm#71764](https://github.com/vllm-project/vllm/pull/71764) | 维护 | 只改测试 `tests/v1/attention/test_deepseek_v4_swa_visible.py`：把 `from vllm.platforms.rocm import on_gfx950` 从用例函数体挪到新增的。 |
| [vllm-project/vllm#70994](https://github.com/vllm-project/vllm/pull/70994) | 修复 | 把 Mamba/线性注意力的 `req_to_blocks[i]` 语义收紧为“每个槽只属于 `(i*B,(i+1)*B]`”，并把 prefill 中间检查点改成调度器规划。 |
| [vllm-project/vllm#71854](https://github.com/vllm-project/vllm/pull/71854) | 修复 | 把 `vllm/v1/attention/backends/rocm_aiter_fa.py` 的 `get_cdna_version` 改成在 `__init__` 内惰性导入，避免 `whisper_causal` 在非 ROCm 平台连带导入。 |
| [vllm-project/vllm#70427](https://github.com/vllm-project/vllm/pull/70427) | 修复 | 修 `_reshape_cache_int4_kernel` 的 INT4 per-token-head KV 写入：先把手头 (token, head) 行的 min/max 扩到包含 0。 |
| [sgl-project/sglang#49773](https://github.com/sgl-project/sglang/pull/49773) | 维护 | 纯文档与 help 文本改动：`hicache_best_practices.mdx` 新增 Host Buffer Mode（`buffer_only`）小节。 |
| [sgl-project/sglang#54925](https://github.com/sgl-project/sglang/pull/54925) | 维护 | 只改文档：在 docs/docs/get-started/install.mdx 新增「Prerequisites」一节（CUDA 13 Toolkit 含 nvcc、C/C++ 编译器、与解释器匹配的 Python.h，并区分驱动/运行时/工具链），把。 |
| [sgl-project/sglang#54060](https://github.com/sgl-project/sglang/pull/54060) | 修复 | weight_cache 的缓存兼容指纹漏掉了 MoE runner 配置：在 protocol.py 的 CacheConfig 新增 moe_runner_backend 字段（默认空串），daemon.py 的 load() 与。 |
| [sgl-project/sglang#54426](https://github.com/sgl-project/sglang/pull/54426) | 修复 | 修掉此前 trailing-media 命名空间把可复用 KV 一起作废的问题：Req.bind_multimodal_cache_namespace 不再按 page_size/page 内起点/投机算法等条件给整条请求打全量 media 命名，而是由。 |
| [sgl-project/sglang#54561](https://github.com/sgl-project/sglang/pull/54561) | 重构 | 新增一个当期无人覆写的扩展点：KVCache.reset_request_rows(rows)。 |
| [sgl-project/sglang#55050](https://github.com/sgl-project/sglang/pull/55050) | 重构 | 把「绑定当前模型的 per-model 值」收敛到一个入口：ModelRunner.model_context() 读 self.model 并在退出（含异常）时还原，base_runner.model_context 与。 |
| [sgl-project/sglang#55051](https://github.com/sgl-project/sglang/pull/55051) | 重构 | 把线性注意力内核选择从「三处分散决定 + runner 上打戳」改为一次性纯函数解析：新增 configs/model_execution.py。 |
| [sgl-project/sglang#55052](https://github.com/sgl-project/sglang/pull/55052) | 重构 | 把 target 与 draft 各自不同的 MoE runner / all-to-all 后端 / FP4 allgather / speculative workspace / 构造期 draft 选择收敛成新的 MoeBackends。 |
| [sgl-project/sglang#55053](https://github.com/sgl-project/sglang/pull/55053) | 修复 | 修复 draft 的 MoE 后端「按一套构建、按另一套执行」：STANDALONE draft 原来用 target 的 runner 与 a2a 构建、却用 --speculative-moe-runner-backend/--speculative。 |
| [sgl-project/sglang#55054](https://github.com/sgl-project/sglang/pull/55054) | 重构 | 收尾同一 stack：删掉 speculative_moe_backend_context() / speculative_moe_a2a_backend_context() 这套手工 swap、draft_model_build_scope。 |
| [sgl-project/sglang#55093](https://github.com/sgl-project/sglang/pull/55093) | 维护 | 纯文档：新增 docs/docs/developer_guide/per_model_execution.mdx。 |
| [sgl-project/sglang#51710](https://github.com/sgl-project/sglang/pull/51710) | 维护 | 把 CI 里只给人看的数字改成同时输出机器可读指标：perf_bench_kit.check_perf 对每个 Metric 打一条 dump_metric（带 label 与 unit）、few_shot_gsm8k.run_eval 增加。 |
| [sgl-project/sglang#55125](https://github.com/sgl-project/sglang/pull/55125) | 维护 | 纯文档搬位：把 HunyuanImage-3 的 batch_condition_images 与 apply_output_geometry 两个请求字段从共享的 dynamic_batching.mdx 移到模型配方。 |
| [sgl-project/sglang#54814](https://github.com/sgl-project/sglang/pull/54814) | 重构 | 把「prefill_complete 下停靠请求的最后一次 KV 发送先挂起、等 decode 侧 transfer info 到齐再入队」的实现从 mooncake/conn.py 的 MooncakeKVManager 原样上移到。 |
| [sgl-project/sglang#49339](https://github.com/sgl-project/sglang/pull/49339) | 修复 | 修掉 ROCm 上开了 PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True 时服务器直接退出的问题：custom_all_reduce.py 的 HIP 分支改为在临时关闭 expandable segments。 |
| [sgl-project/sglang#55100](https://github.com/sgl-project/sglang/pull/55100) | 修复 | 修掉 EPD（独立 vision encoder）下 prefill 重建多模态输入时丢失图像几何信息的两处缺陷：qwen_vl.py 的 get_mm_data 现在按出现顺序给每个图像 item 挂上自己的 image_grid_thw。 |
| [sgl-project/sglang#51043](https://github.com/sgl-project/sglang/pull/51043) | 修复 | 本地 HF 缓存为空时用 HTTP range 只读 index.json 与 safetensors header 探测路由专家 dtype，修掉 DeepSeek-V4 把 FP8 checkpoint 误判成 MXFP4 导致的权重尺寸不匹配。 |
| [sgl-project/sglang#51047](https://github.com/sgl-project/sglang/pull/51047) | 修复 | FusedMoE 权重加载在 TP 切分前先按 _expert_storage_rank 取出本 rank 的连续专家切片，修掉 --ep-size>1 时 bf16 gpt-oss 权重加载失败。 |
| [sgl-project/sglang#54651](https://github.com/sgl-project/sglang/pull/54651) | 维护 | 以「SGLang 1.0 上跑不通」为准修 15 个文档页的命令/示例：删掉已移除的 `--tool-call-parser qwen3`/`llama4` 用法、`--quantization marlin`。 |
| [sgl-project/sglang#54652](https://github.com/sgl-project/sglang/pull/54652) | 维护 | 按 argparse `choices` 重新生成 `server_arguments.mdx` 31 行的 Options 单元格。 |
| [sgl-project/sglang#55117](https://github.com/sgl-project/sglang/pull/55117) | 维护 | 从 `test/registered/unit/mem_cache/test_storage_inventory.py` 删掉两处。 |
| [sgl-project/sglang#55162](https://github.com/sgl-project/sglang/pull/55162) | 维护 | 续 #54651/#54652 再修四处与代码不一致的说明：`production_metrics.mdx` 的样本 `_count` 合计改为 49 次请求（其中 24 路 streaming） |
| [sgl-project/sglang#55163](https://github.com/sgl-project/sglang/pull/55163) | 修复 | 把 `sglang/srt/utils/async_probe.py::maybe_detect_inf` 的断言从 `~torch.any(torch.isinf(x))` 收窄为 `~torch.any(torch.isposinf(x))`。 |
| [sgl-project/sglang#54834](https://github.com/sgl-project/sglang/pull/54834) | 重构 | 把非投机的 overlap decode 步从 `delay_sample_func` 闭包改成「先过 sampling barrier、再就地采样」：`Scheduler.init_tp_model_worker` 对所有 overlap target。 |
| [sgl-project/sglang#54954](https://github.com/sgl-project/sglang/pull/54954) | 修复 | 在三个 T-HEAD SAIL 探测点最前面加 `torch.version.hip is None` 短路，使 HIP 构建在调用 `torch.cuda.get_device_name()` 之前就返回 False。 |
| [sgl-project/sglang#54849](https://github.com/sgl-project/sglang/pull/54849) | 重构 | 删掉延迟采样这一并行机制：移除 GenerationBatchResult.delay_sample_func / future_indices、TpModelWorker._delays_sample。 |
| [sgl-project/sglang#53355](https://github.com/sgl-project/sglang/pull/53355) | 修复 | sgl-router 新增 sgl-router/src/server/routes/chat/pd_metadata.rs 的 PrefillMetadata：非流式 PD /generate 在 return_routed_experts=true。 |
| [sgl-project/sglang#54576](https://github.com/sgl-project/sglang/pull/54576) | 修复 | 修复 prefill_complete 下房间释放判定在各 rank 不一致的问题：PrefillBootstrapQueue.add 把 deferred bootstrap 的请求（除 fake-bootstrap 预热）一律放进。 |
| [sgl-project/sglang#54786](https://github.com/sgl-project/sglang/pull/54786) | 修复 | 流式 LoRA 只在第一个冒号早于方括号时才判定为适配器张量，避免把专家 slab 名当成 LoRA 暂存导致专家权重不更新、每 bucket 约 2 GiB 被钉住并 OOM。 |
| [sgl-project/sglang#55141](https://github.com/sgl-project/sglang/pull/55141) | 维护 | 把 python/pyproject_other.toml 的 monokernels_hip 额外依赖 sgl-amd-mono 从 48b650ef 升到 b444319c，仅供 AMD gfx950 的 --enable-amd-monokernel。 |
| [sgl-project/sglang#54927](https://github.com/sgl-project/sglang/pull/54927) | 维护 | XPU 依赖 sglang-kernel-xpu 由 0.6.0 升到 0.7.0（其中 MRoPEKernel 的算术改为 FP32 at::opmath_type，与 FP32 参考逐位一致），并相应把。 |
| [sgl-project/sglang#53984](https://github.com/sgl-project/sglang/pull/53984) | 修复 | 把 multimodal_gen 的 `MpsPlatform.get_current_memory_usage()` 从硬编码 `return 0.0` 改为返回 `float(torch.mps.driver_allocated_memory())`，使。 |
| [sgl-project/sglang#55152](https://github.com/sgl-project/sglang/pull/55152) | 维护 | 恢复被 #48983 删除的 runtime Docker 镜像发布链路：新增 `.github/workflows/release-docker-runtime.yml`，在 `docker/Dockerfile` 与。 |
| [sgl-project/sglang#55109](https://github.com/sgl-project/sglang/pull/55109) | 维护 | 在 `test/registered/unit/models/test_inkling2_attention_kernels.py` 的 anchored 窗口 fixture 中补一行。 |
| [sgl-project/sglang#55185](https://github.com/sgl-project/sglang/pull/55185) | 维护 | 为 Qwen4-35B-A3B（GDN+QSA 混合 MoE，35B 总参/约 3B 激活）新增 Day-0 cookbook：新增 `docs/cookbook/autoregressive/Qwen/Qwen4-35B-A3B.mdx` 与。 |
| [sgl-project/sglang#53315](https://github.com/sgl-project/sglang/pull/53315) | 修复 | 修 `unified_radix_cache.checkpoint_into_tree`：混合（SWA+MAMBA 同时启用）请求结束时。 |
| [sgl-project/sglang#55073](https://github.com/sgl-project/sglang/pull/55073) | 维护 | 只改 test/registered/npu/accuracy/test_npu_mla_fia_low_heads.py：新增 ref_q_rope = q_rope.float() * (q_descale*k_scale)，用补偿后 BF16。 |
| [sgl-project/sglang#52980](https://github.com/sgl-project/sglang/pull/52980) | 维护 | 只改 test/registered/npu/accuracy/deepseek_v4_pro/test_npu_deepseek_v4_pro_0813_w4a8_1p1d_32p_gpqa.py：prefill 的 --mem-fraction。 |
| [sgl-project/sglang#55211](https://github.com/sgl-project/sglang/pull/55211) | 维护 | 修补 #55185 引入的 main 红灯：docs/scripts/export_commands.mjs 把 m890/810e 加入 UNDETECTED_HARDWARE 并重新生成 python/sglang/cli/_commands/ 两个。 |
| [sgl-project/sglang#50710](https://github.com/sgl-project/sglang/pull/50710) | 修复 | 在 python/sglang/srt/eplb/expert_location_updater.py 新增 _p2p_tensor_view：按 element_size（1/2/4/8）把待迁移张量转成 uint8/fp16/int32/int64。 |
| [sgl-project/sglang#52916](https://github.com/sgl-project/sglang/pull/52916) | 修复 | 路由专家改用 gate_up_proj_moe/down_proj_moe 独立目标名，只对纯路由 FusedMoE 生效，修掉共享专家与 dense MLP 适配器误包住路由 MoE。 |
| [sgl-project/sglang#53026](https://github.com/sgl-project/sglang/pull/53026) | 维护 | 只改 docker/Dockerfile 与 docker/Dockerfile.cu134：guardrail 依赖里 nltk 3.9.1 升到 3.10.4（修掉多个已知漏洞，含一个 critical），并在 editable install 这一步给。 |
| [sgl-project/sglang#51920](https://github.com/sgl-project/sglang/pull/51920) | 重构 | 把 BF16/FP8/Marlin FP4 provider 里重复的行准备逻辑抽到 `pair_row_domain.py`、`masked_row_domain.py`、`contiguous_row_domain.py`，把。 |
| [sgl-project/sglang#55216](https://github.com/sgl-project/sglang/pull/55216) | 修复 | `MooncakeStore.warmup` 写完 warmup key 后额外用 `batch_probe_key([warmup_key])` 探一次，返回不是 `[1]` 就告警提示升级 master 并把 `self.use_probe_key` 置。 |
| [sgl-project/sglang#55221](https://github.com/sgl-project/sglang/pull/55221) | 维护 | 把 XPU e2e 测试 `test_moe_wna16.py::test_compressed_tensors_w8a8_fp8_moe_channel_fallback` 里的 `Fp8MoEMethod(...)` 构造移进。 |
| [sgl-project/sglang#53428](https://github.com/sgl-project/sglang/pull/53428) | 修复 | V4.1 的 decoder SWA bounded replay 与 LoRA 互斥：请求 LoRA 时自动关闭 replay，显式同时开启则直接拒绝，避免 adapter 行数与 token 数不一致。 |
| [sgl-project/sglang#54440](https://github.com/sgl-project/sglang/pull/54440) | 维护 | 给 `scripts/ci/utils/runner_utilization_report.py` 加 `QuotaReserve`：每次 `run_gh_command`（含重试）前经过 `before_request`，在第 1 次及每 50 次请求时用。 |
| [sgl-project/sglang#55247](https://github.com/sgl-project/sglang/pull/55247) | 维护 | 在 `.github/CI_PERMISSIONS.json` 中新增 `chunxiaozheng` 条目。 |
| [sgl-project/sglang#55188](https://github.com/sgl-project/sglang/pull/55188) | 维护 | cookbook 里把 Qwen4-35B-A3B 的 Zhenwu PPU FP8 配方标为已在 M890 验证（TP1、FA3、NEXTN 3/1/4 命令不变，`verified: false`→`true`），并在 `qwen4.jsx` 给 FP8。 |
| [sgl-project/sglang#55119](https://github.com/sgl-project/sglang/pull/55119) | 维护 | 在注意力单测夹具 `test/kits/attention_unittest/attention_methods/dsv4_attention.py` 里给 `MockDSV4ModelRunner` 补一个返回 `nullcontext()` 的。 |
| [sgl-project/sglang#55206](https://github.com/sgl-project/sglang/pull/55206) | 维护 | 把 Qwen4-35B-A3B cookbook 里失效的 `<PR_NUMBER>` 占位符换成 `git fetch origin refs/pull/55182/head` 加 `git checkout --detach FETCH_HEAD`。 |
| [sgl-project/sglang#55172](https://github.com/sgl-project/sglang/pull/55172) | 修复 | sgl-router 的 `PrefillMetadata` 增加 `openai` 布局（token 计数在 `usage`、专家张量在 `sglext`），使 buffered PD 的 `/v1/completions` 与。 |
| [sgl-project/sglang#49963](https://github.com/sgl-project/sglang/pull/49963) | 修复 | 修 ROCm 上老 Python/老 Torch 的兼容性：`multimodal_gen/.../quantization/mxfp8_online.py` 把 `torch.nn.functional` 的。 |
| [sgl-project/sglang#51843](https://github.com/sgl-project/sglang/pull/51843) | 修复 | 修 `--enable-attn-tp-input-scattered` + TP>1 时 prefill 图重放喂入未规约 embedding 的正确性问题：`runtime_context.py` 的 `ForwardFlags` 增加。 |
| [sgl-project/sglang#52346](https://github.com/sgl-project/sglang/pull/52346) | 修复 | 修 diffusion TP 的 peer-partial 融合在「报有 peer 访问但写不到对端」的拓扑上双 rank 永久互等：`TpPeerPartials.init()` 在原。 |
| [sgl-project/sglang#54994](https://github.com/sgl-project/sglang/pull/54994) | 修复 | 让 Ming-Image 的采样与官方实现对齐：删掉 `ming_image_pipeline.py` 里强制的 `scheduler.register_to_config(use_dynamic_shifting=True)` 与 `prepare_mu`。 |
| [sgl-project/sglang#49863](https://github.com/sgl-project/sglang/pull/49863) | 重构 | 重构 Scheduler 的 PD 组件依赖与 PD 角色来源：`PrefillBootstrapQueue`、`DecodePreallocQueue`、`DecodeTransferQueue` 在 `__init__` 里显式接收。 |
| [sgl-project/sglang#55245](https://github.com/sgl-project/sglang/pull/55245) | 修复 | sgl-router 的 PD 预填元信息合并从布尔 openai 标记改成三套 JSON 指针布局，新增 OPENAI_META_INFO（counts/routes 都指向 /choices/0/meta_info），使 chat 请求带。 |
| [sgl-project/sglang#55085](https://github.com/sgl-project/sglang/pull/55085) | 维护 | 把 docker/rocm.Dockerfile 中 6 个 ROCm 构建阶段的 AITER_COMMIT_DEFAULT 从 581579ab 提升到 09497204（AITER 2026-11-21 提交），覆盖 gfx942 与 gfx950 镜像。 |
| [sgl-project/sglang#55283](https://github.com/sgl-project/sglang/pull/55283) | 维护 | 新增 cli_source 过滤器锚点并把 python/sglang/cli/_commands/（由 Cookbook 生成的 152 个 JSON）从 main_package、multimodal_gen、diffusion 的变更检测中排除。 |
| [sgl-project/sglang#55302](https://github.com/sgl-project/sglang/pull/55302) | 维护 | 在 .agents/skills/cookbook-add-model/SKILL.md 增加 Day-0 步骤：模型 PR 尚未进 main 时，先把模型加进 test/registered/unit/cli/test_serve_backends.py。 |
| [sgl-project/sglang#54332](https://github.com/sgl-project/sglang/pull/54332) | 维护 | 只改测试与注释：把 test_fused_all_reduce_push::_check 的容差从 rtol=8e-3 放宽到 1.6e-2（bf16 2 ULP，atol=1e-5 不变），并删除 mhc_post.cuh 中关于。 |
| [sgl-project/sglang#55310](https://github.com/sgl-project/sglang/pull/55310) | 维护 | 用 _NoMoeRunnerBackend（__getattr__ 对任意 is_* 名字返回 lambda: False）替换测试里的 SimpleNamespace 假后端，修掉 #51922 给 Fp8MoEMethod.__init__ 加。 |
| [sgl-project/sglang#55336](https://github.com/sgl-project/sglang/pull/55336) | 维护 | 只改 docs/src/snippets/agentx/*.jsx：同步 InferenceX main（e2bd14ea），删掉 GLM-5.2 H200 的 Dynamo+SGLang 三条部署（11 个点，因显存上限导致 12–15% 请求被拒），把。 |
| [sgl-project/sglang#54385](https://github.com/sgl-project/sglang/pull/54385) | 修复 | 修复会话追加图片后 prefix cache 命中率崩塌的问题：原来 mm 请求的 radix 根按「请求内全部图片身份」分区（#47120）。 |
| [sgl-project/sglang#55126](https://github.com/sgl-project/sglang/pull/55126) | 维护 | CI 口径修正：nightly 工作流给 diffusion 基准注入 SGLANG_BENCHMARK_REF=<checkout ref>，run_comparison 把它写进结果 JSON，generate_diffusion_dashboard。 |
| [sgl-project/sglang#54254](https://github.com/sgl-project/sglang/pull/54254) | 重构 | 把散在 entrypoints/utils.py（stored-deflate 编码、压缩级别策略、Pillow 回退）与 runtime/utils/png_encoder.py（并行分条 deflate）的三条 PNG 路径合并到。 |
