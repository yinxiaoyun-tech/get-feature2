# 上游推理特性日报 · 2026-12-01

统计时区为 `Asia/Shanghai`。GitHub 合入时间窗口为 `[2026-11-30T16:00:00Z, 2026-12-01T16:00:00Z)`（UTC）。

以北京时间 2026-12-01 结束前 vLLM-Ascend 官方 `main` 第一父链的最后一个提交为基线。Ascend SHA 为 `8409f73f83748fa5500a237ccc990d6ca0b42314`（北京时间 23:08:19），按该快照的 `.github/vllm-main-verified.commit` 固定 vLLM `c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15`。快照依赖 PyTorch 2.10.0、torch_npu 2.10.0.post7、Transformers 5.19.0，910B 默认 Dockerfile 的 CANN 镜像为 `9.3.0_20261128161700-910b-ubuntu22.04-py3.12`。模型指南的专用镜像在相关条目单独标明。用户硬件未知，结论来自固定源码、文档和现有测试代码的静态复核。

[当日 vLLM-Ascend main 提交](<https://github.com/vllm-project/vllm-ascend/commit/8409f73f83748fa5500a237ccc990d6ca0b42314>)、[当日 CI 固定的配套 vLLM](<https://github.com/vllm-project/vllm-ascend/blob/8409f73f83748fa5500a237ccc990d6ca0b42314/.github/vllm-main-verified.commit>)、[配套 vLLM 提交](<https://github.com/vllm-project/vllm/commit/c410543d9ffff03f5f6c4a8c0ae1d3ad082c4a15>)、[当日 Ascend 运行依赖](<https://github.com/vllm-project/vllm-ascend/blob/8409f73f83748fa5500a237ccc990d6ca0b42314/requirements.txt>)、[当日 910B 默认 Dockerfile](<https://github.com/vllm-project/vllm-ascend/blob/8409f73f83748fa5500a237ccc990d6ca0b42314/Dockerfile>)、[vLLM-Ascend 官方版本策略](<https://docs.vllm.ai/projects/ascend/en/latest/community/versioning_policy.html>)

- vLLM 70 个 PR 全部合入 main。SGLang 的 99 个 PR 分别合入 main（94）、release/v1.0.0（2）、amd_march（2）与 sglang-miles（1）。两库按北京时间上、下半天核对了 GitHub 搜索数量。
- 全部 169 项均有代码差异。98 项使用 GitHub PR diff，其余 71 项使用官方合入提交与首父提交的差异。分支与合入 SHA 来自官方 Git 或 GitHub PR 的合入事件。
- 两个 SGLang release/v1.0.0 PR 将此前 main 已有的 Rust 多模态特性带到发布分支，计入该分支的特性接入，编号为 #53997、#53998。
- 配套提交祖先核对覆盖 22 个 vLLM 特性和特性优化 PR，其中 0 项原合入提交已进入当日配套 vLLM。等价实现依据各自的固定源码和部署条件评估。
- 复用归档的 GitHub 合入清单和 diff，并以本地官方 Git 历史重新核对 Ascend 日终第一父链和配套提交。采集脚本本次无法联网刷新。
- 性能证据和目标环境分开记录。上游同条件对照、诊断测试、历史数据或模拟负载按各自限制分级；本次未在用户的 vLLM-Ascend 环境执行基准。

| 仓库 | 查询状态 | 合入 | 差异可读 | 元数据缺失 | 特性 | 特性优化 | 修复 | 维护 | 重构 | 移除 | 待复核 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `vllm-project/vllm` | 完成 | 70 | 70 | 0 | 15 | 7 | 31 | 11 | 6 | 0 | 0 |
| `sgl-project/sglang` | 完成 | 99 | 99 | 0 | 16 | 18 | 32 | 21 | 12 | 0 | 0 |

## 适配优先项

- SGLang 的 Step-5-Preview region DSA 原内核仅支持 CUDA。Ascend main 已有原生 region DSA，并给出 950DT W8A8-MXFP8 部署配置。 [SGLang #54038](https://github.com/sgl-project/sglang/pull/54038)
- SGLang 的 HY4-Flash DFly 原路径要求 CUDA。Ascend 可按 950DT 专用镜像指南验证独立实现，当日通用配套 vLLM 尚无 HY4-Flash 注册。 [SGLang #51938](https://github.com/sgl-project/sglang/pull/51938) · [SGLang #52689](https://github.com/sgl-project/sglang/pull/52689)
- Ascend 已有 Qwen4Exp PLE DP 共享主存。此次新增的 preload daemon 跨热启保留仍需适配。MoE 独立 LoRA rank 可在同步上游后验证 NPU 专家槽和 TP/EP。 [vLLM #70786](https://github.com/vllm-project/vllm/pull/70786) · [vLLM #70286](https://github.com/vllm-project/vllm/pull/70286)
- Rust metadata-only 仍需新版前端与 Ascend EC 联调。SGLang 的 P/D 延迟分配和 KVCR 补齐同伴缓存还涉及各自的控制面和数据布局。 [vLLM #68274](https://github.com/vllm-project/vllm/pull/68274) · [SGLang #53880](https://github.com/sgl-project/sglang/pull/53880) · [SGLang #51381](https://github.com/sgl-project/sglang/pull/51381)
- 异步 P/D 的 worker 提前轮询在上游 GB200 上减少排队。合入默认轮询间隔和 Ascend connector 仍待验证。 [vLLM #69701](https://github.com/vllm-project/vllm/pull/69701)

## 特性 PR 适配分级汇总

以下按本报告指定的 Ascend 基线评估，每个特性 PR 一行。分级依据归档中的静态分析，不代表目标环境实测；混合 PR 按接通完整能力所需的最高难度归级，单独可复用的部分在表中说明。

“无需适配”要求原修改可在 NPU 路径执行或可跨设备运行，已具备等价能力或仅升配套 vLLM 即可获得；“低难度”主要涉及小范围源码、补丁、配置接线或独立依赖变更；“中难度”涉及局部接口、元数据、权重格式或已有 NPU 路径的对接；“高难度”涉及算子、执行器、分布式通信、内存生命周期或缺失模型/管线的较大改造。“无法适配（原实现）”表示上游原修改无法在目标 NPU 执行，Ascend 的独立等价能力另记；缺少模型或管线不能单独作为无法适配的依据。“待复核”表示现有证据不足以判断难度。需升版的条目按报告日实际基线记录覆盖状态。

分类采用“侧别：一级分类 / 二级分类”，第一项为主分类，最多补一个次分类。框架侧描述服务与执行组织，模型侧描述模型能力接入，算子侧描述实际计算实现。模型侧 Attention、算子侧 Attention计算的二级分类直接写 MHA/GQA/MLA/DSA/GDN/KDA 等具体类别；模型名、后端与 Prefill/Decode 阶段在特性名称或说明中补充。

算子语言/DSL 与目标平台在算子侧分类后用括号注明，依据本 PR 修改的 kernel 或 PyTorch 组合计算；仅接通已有后端的 PR 归框架侧或模型侧。FlashInfer/AITER/CANN 为库，CUDA Graph/AclGraph 为执行机制，均不作为语言。完整范围见技能的 [三侧特性分类](../../.agents/skills/upstream-feature-radar/references/feature-taxonomy.md)。

性能评估先分级，再简述依据。正向收益按所述场景主要指标的相对改善幅度分为：**高收益 ≥20%**、**中收益 5%～<20%**、**低收益 >0%～<5%**；吞吐、降时、内存/容量分别注明，档位不能跨指标直接比较。另列**收益混合**（同一主要指标随场景有升有降）、**负收益**（所测主要指标退化）、**待验证**（缺有效对照、仅历史或模拟数据）和**无直接收益**（主要是接入、兼容或观测能力）。场景受限项在说明中保留退化与代价。分级依据归档上游证据，不代表本报告vLLM-Ascend基线实测；完整数据保留在 analysis.json，来源见各项链接。

| PR 简述 | 特性 | 特性类型 | 适配等级 | 主要依据与边界 | 性能提升评估 |
| --- | --- | --- | --- | --- | --- |
| [vllm-project/vllm#70224](https://github.com/vllm-project/vllm/pull/70224)<br>新增 GrpcLlm，可让 vllm-rs serve 将 token 级生成请求转发到独立 gRPC worker。 | Rust gRPC 远程生成后端 | 框架侧：服务与路由 / 请求路由 | 无需适配 | 升级到含本 PR 的 vLLM，并使用同版本自带的 Rust 前端与兼容的 NPU worker 即可启用 GrpcLlm。核对 generation RPC、模型别名和 max-model-len。 | **无直接收益**：新增独立 gRPC worker 入口，多一跳的延迟和吞吐尚未对照。 [合入实现](<https://github.com/vllm-project/vllm/commit/2b2cecbcd0887bd350084d68fdc883764714c798>) |
| [vllm-project/vllm#69934](https://github.com/vllm-project/vllm/pull/69934)<br>后端在模型提供 get_image/video/audio_embeddings 时使用扁平输入，并兼容原特征入口。 | Transformers 多模态扁平 embedding getter | 框架侧：多模态 / 图像/视频/音频处理 | 无需适配 | 仅升级配套 vLLM 即可在使用上游 Transformers backend 的模型上启用扁平 getter，无需修改 Ascend 源码。复核 Transformers 5.19.0 的 getter 输出契约及插件另行替换的模型。 | **无直接收益**：新增扁平媒体输入接口及兼容回退，归档无推理速度对照。 [合入实现](<https://github.com/vllm-project/vllm/commit/867d79083317f73c716a925db80392f2e6b37996>) |
| [vllm-project/vllm#70674](https://github.com/vllm-project/vllm/pull/70674)<br>在 gRPC FinishInfo 表示每段生成 token 所使用的权重版本，覆盖跨更新或中止的输出。 | Rust gRPC 输出权重版本区间 | 框架侧：RL / 辅助输出；框架侧：权重与适配器 / 热更新 | 无需适配 | 如果部署已能从 NPU engine 取得权重版本标签，升级配套 vLLM 和同版本 Rust 前端即可透传版本区间。验证动态更新及中止请求的区间。 | **无直接收益**：新增跨版本 token 元数据，供训练侧归因，缺少序列化开销对照。 [合入实现](<https://github.com/vllm-project/vllm/commit/e8cd1fc5d121f8f54835ffff84cc810a6eca6adb>) |
| [vllm-project/vllm#70662](https://github.com/vllm-project/vllm/pull/70662)<br>生成流的客户端可指定 token 输出间隔，同时遵从服务端下限。 | Rust gRPC 请求级 stream_interval | 框架侧：服务与路由 / 流式输出 | 无需适配 | 请求字段、校验和流组包均由升级后的 vLLM Rust 前端提供，无需修改 Ascend 源码。验证旧客户端默认行为和服务端 stream_interval 下限。 | **待验证**：自定义流间隔能改变消息数量与到达时间，未测带宽、首片和输出平滑度。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/70662>) |
| [vllm-project/vllm#70361](https://github.com/vllm-project/vllm/pull/70361)<br>Rust 服务新增 /health_generate，支持集群各 engine 的实际生成能力探测和 503 状态。 | Rust 生成就绪探针 | 框架侧：可靠性与观测 / 故障恢复 | 无需适配 | 升级包含本 PR 的 vLLM，并部署同版本 Rust 前端与 worker，便可使用上游 readiness RPC。验证 sleep、engine died、worker timeout 和探针开销。 | **无直接收益**：新增生成就绪探测与 503 行为，未直接加速请求。 [合入实现](<https://github.com/vllm-project/vllm/commit/811325430da023b4b18761a04c99ad9f9353db7f>) |
| [vllm-project/vllm#70342](https://github.com/vllm-project/vllm/pull/70342)<br>增加 compute_logits_local，允许 Inkling 2 用分片采样代替每 rank 处理完整 batch。 | Inkling 2 的 TP batch-sharded sampling | 模型侧：草稿模型与输出头 / 模型级采样接口；框架侧：并行与通信 / TP | 中难度 | 在 Inkling2 NPU 基座可运行的前提下，对齐本地 logits、采样器和 HCCL 结果归并。 | **中收益**：四 H200、C128 的 TPOT 降约 4.8%、吞吐增约 5%；低并发持平，四 B200 部分结果有噪声。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/70342>) |
| [vllm-project/vllm#70286](https://github.com/vllm-project/vllm/pull/70286)<br>新增 --max-expert-lora-rank，专家 adapter 槽位可小于 dense/attention 的 rank。 | MoE 专家使用独立 LoRA rank | 框架侧：权重与适配器 / LoRA | 中难度 | 复用 Punica/fused MoE LoRA，补配置、NPU buffer/rank 限制、TP/EP slicing 和 checkpoint 校验。 | **待验证**：专家槽可独立降 rank，有减少 adapter 内存的潜力，归档无显存与速度 A/B。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/70286>) |
| [vllm-project/vllm#68274](https://github.com/vllm-project/vllm/pull/68274)<br>Rust render 可仅回传 mm_metadata，Rust generate 通过 EC transfer 取得 embedding 并执行生成。 | Rust 多模态 render/generate 的 metadata-only 模式 | 框架侧：PD分离 / Encoder分离；框架侧：多模态 / 图像/视频/音频处理 | 中难度 | 同步 Rust metadata-only 协议及 #65018 前置，与目标 EC connector、keep_on_cpu 和缺块回退联调。 | **待验证**：仅传媒体元数据可省 embedding payload 搬运，实际收益取决于 EC 命中和传输，归档无有效 A/B。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/68274>) |
| [vllm-project/vllm#55742](https://github.com/vllm-project/vllm/pull/55742)<br>现有 RDNA W4A16 profiler scope 增加 group size 和对称/非对称标签。 | ROCm W4A16 profiler 增加量化属性 | 框架侧：可靠性与观测 / Profiling | 中难度 | 将量化 profiler 属性映射到 NPU W4 kernel scope，核对精度模式和命名，不直接复用 RDNA 日志。 | **无直接收益**：仅给既有 RDNA W4A16 scope 增加标签，无 kernel 或调度加速。 [合入实现](<https://github.com/vllm-project/vllm/commit/16316f6846bb0435aa5d0cbae702aaa3aacfa774>) |
| [vllm-project/vllm#68467](https://github.com/vllm-project/vllm/pull/68467)<br>允许仅 MoE experts 量化的 gpt_oss_mxfp4 组合进入 breakable CUDA Graph 的启用判定，保留 BF16 projection 的动态分块选择。 | MXFP4 gpt-oss 的 batch-invariant 可中断图 | 框架侧：图执行与编译 / CUDA Graph；模型侧：模型量化 / FP4 | 高难度 | CUDA breakable graph 和动态 tile 不能直接沿用；需匹配 NPU gpt-oss 量化、确定性 matmul 与 ACL Graph。 | **高收益（低并发）**：H100/H200 的 GPT-OSS 低并发 decode 吞吐约增 35%，decode32 增 7.4%–10%，prefill32 在噪声内。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/68467>) |
| [vllm-project/vllm#67380](https://github.com/vllm-project/vllm/pull/67380)<br>增加可选 Ulysses token/head 转换，减少 Muse Spark 长 prefill 的重复张量通信。 | ROCm Muse Spark Ulysses TEP prefill | 框架侧：长序列 / Ulysses/SP；算子侧：量化与转换 / Quant/Dequant（Triton · AMD ROCm） [Triton实现](<https://github.com/vllm-project/vllm/blob/16fef5a2524a3c5fe644db0e301d0c64b5723c64/vllm/models/muse_spark/amd/ops/fp8_a2a.py>) | 高难度 | 需先确认 Muse Spark NPU 模型，再重做 attention/MoE 投影布局与 HCCL Ulysses all-to-all。 | **待验证**：MI355X 的 Muse Spark 8K/16K 对照中 TTFT 分别降 17.5%/18.5%，单 rank KV 由 124.1 降至 112.1 GiB；测试使用模拟接受率。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/67380>) |
| [vllm-project/vllm#70786](https://github.com/vllm-project/vllm/pull/70786)<br>CUDA preload 和 IPC weight cache 可复用每节点每 TP shard 的 PLE pinned 主存表。 | preload 保留 Qwen4Exp PLE 的 DP 共享主存 | 框架侧：权重与适配器 / 权重缓存；框架侧：缓存与内存 / CPU/存储卸载 | 高难度 | Ascend 已有进程内 PLE UVA/共享表，但跨热重启 preload 仍需对齐 memfd、NPU host 注册和 FD 回收。 | **待验证**：2×GB200 验证热启复用 pinned PLE 表，缺少等条件启动时间对照。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/70786>) |
| [vllm-project/vllm#68150](https://github.com/vllm-project/vllm/pull/68150)<br>新增 int4_per_group_32，可将 BF16、block-FP8 或 MXFP4 专家权重量化到适合 gfx942 W4A16 的布局。 | ROCm MoE 在线量化到 group-32 INT4 | 框架侧：权重与适配器 / 在线量化；算子侧：量化与转换 / Quant/Dequant（PyTorch组合 · AMD ROCm） [PyTorch组合实现](<https://github.com/vllm-project/vllm/blob/28c91b69e64ba2628b744b264948426e0756d95f/vllm/model_executor/layers/quantization/online/int4.py>) | 高难度 | 需实现 group-32 INT4 NPU 权重布局、BF16 scale、在线重新量化和 fused experts，并验证峰值内存。 | **待验证**：4×MI325X 可运行此前放不下的 Mistral Large 4，FP8 对照用 TP8 且 GPQA 低约 3 个百分点，无法隔离速度收益。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/68150>) |
| [sgl-project/sglang#52689](https://github.com/sgl-project/sglang/pull/52689)<br>让 DFly 支持 SGLANG_SIMULATE_ACC_LEN，用受控接受长度测试推测解码。 | DFly 固定接受长度压测 | 框架侧：投机推理 / 草稿调度 | 高难度 | 需先核实专用镜像 DFly 接受/提交接口，再加入固定接受长度模拟；不能从部署指南推断该压测开关已存在。 | **无直接收益**：固定接受长度用于性能实验，模拟接受率的吞吐不能代表真实服务收益。 [合入实现](<https://github.com/sgl-project/sglang/commit/47db53265deb10e5981a8e934183cf2769a82dac>) |
| [sgl-project/sglang#53997](https://github.com/sgl-project/sglang/pull/53997)<br>将 #51156 的 Qwen3-VL 视频生成与 chat 支持回合入 SGLang release/v1.0.0。 | Qwen3-VL 视频 Rust 服务回合入 | 框架侧：多模态 / 图像/视频/音频处理 | 高难度 | 发布分支回合入仍需把 Rust 视频 processor 映射到 vLLM，保持抽帧、媒体 schema 和像素结果一致。 | **无直接收益**：SGLang release/v1.0.0 接通 Rust 视频生成，归档有正确性回归，尚无处理时延或吞吐对照。 [合入实现](<https://github.com/sgl-project/sglang/commit/65f313ed00b177938d55e2e8c6db9f0beb396b60>) |
| [sgl-project/sglang#53998](https://github.com/sgl-project/sglang/pull/53998)<br>将 #51622 接入 SGLang release/v1.0.0，使 Rust 前端在缺少原生多模态 pipeline 时调用 Python processor。 | Rust Python 多模态处理器回退回合入 | 框架侧：多模态 / 图像/视频/音频处理 | 高难度 | 发布分支回合入的跨语言 fallback 需重接目标 processor、线程及缓存生命周期，依赖视频前端适配。 | **待验证**：SGLang release/v1.0.0 新增 Python processor 回退，跨语言调用与线程池的净开销暂无同负载对照。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53998>) |
| [sgl-project/sglang#53535](https://github.com/sgl-project/sglang/pull/53535)<br>SGLang Diffusion 接入 Motubrain2 推理，允许同步图像、机器人状态与文本条件的 rollout。 | Motubrain 2.0 机器人扩散策略 | 模型侧：模型接入 / 新模型/新变体 | 高难度 | 需先建设或选用支持 Motubrain2 的 Ascend 扩散策略运行时，再适配动作管线与算子。 | **无直接收益**：新增具身推理管线，归档没有吞吐或延迟对照。 [合入实现](<https://github.com/sgl-project/sglang/commit/c922c68a8fd90cd541e275632064ebb126bac9d8>) |
| [sgl-project/sglang#53880](https://github.com/sgl-project/sglang/pull/53880)<br>延迟到 prefill 完成才分配的模式支持多个 DCP decode endpoint，分发就绪和失败消息。 | P/D prefill_complete 分配策略支持 decode DCP | 框架侧：PD分离 / 异构并行拓扑；框架侧：长序列 / DCP | 高难度 | 延迟分配的多端点协议需映射到 Mooncake 控制面，验证 fan-in、失败传播及 prefill TP 限制。 | **待验证**：延迟分配扩展至多个 DCP decode 端点，吞吐取决于 fan-out 和失败回收时序，未提供 A/B。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53880>) |
| [sgl-project/sglang#51381](https://github.com/sgl-project/sglang/pull/51381)<br>新增 KVCR 可选 storage backend，可依请求提示从另一 worker 的私有 DRAM 池读取 KV 页。 | HiCache KVCR L3 与同伴 DRAM 复用 | 框架侧：缓存与内存 / 分层缓存；框架侧：PD分离 / 连接器 | 高难度 | 需独立 KVCR connector 对接 request hint、私有池、peer 定位和多 rank 页面生命周期。 | **负收益（共享副本回载）**：DeepSeek-V2-Lite TP2 中，共享副本使同伴 16K 后缀恢复从 132–168 ms 增至 236–257 ms，换取更小 DRAM 副本数。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/51381>) |
| [sgl-project/sglang#53469](https://github.com/sgl-project/sglang/pull/53469)<br>可直接识别 LightX2V 的 Qwen-Image FP8 权重格式、scale、调制层命名，并保持 TP 切分。 | Qwen-Image LightX2V rowwise FP8 checkpoint | 模型侧：模型量化 / 量化checkpoint兼容 | 高难度 | 需先有 Ascend Qwen-Image Diffusion 管线，再对接 LightX2V rowwise scale、checkpoint loader 和 FP8 linear。 | **待验证**：H200 1024² 的数据比较 merged FP8 与 BF16 动态 LoRA 两种部署，权重格式和 LoRA 执行同时变化，独立收益待测。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53469>) |
| [sgl-project/sglang#50250](https://github.com/sgl-project/sglang/pull/50250)<br>当 PyNccl 不可用时为 all_gatherv 和 reduce_scatterv 提供后端回退，覆盖变长和空 shard。 | 变长集合通信的 torch.distributed 回退 | 框架侧：并行与通信 / TP | 高难度 | 需在 HCCL 上重建变长 collective 契约，必要时补 padding/all-to-all，并处理预分配及 ACL Graph。 | **无直接收益**：变长 collective 的回退扩展可用部署，尚无吞吐或通信延迟对照。 [合入实现](<https://github.com/sgl-project/sglang/commit/4e0fd05240a6c9f18e464425c53d4db8e80776d4>) |
| [sgl-project/sglang#48842](https://github.com/sgl-project/sglang/pull/48842)<br>在 FA3 draft attention 使用 paged ring，并通过 NIXL 迁移 DRAFT_RING、REQUEST_ROW 与 window floor。 | DFLASH draft KV ring 接入 FA3 与 NIXL P/D | 框架侧：投机推理 / D-Flash；框架侧：PD分离 / KV传输 | 高难度 | 将 DFlash draft KV ring 接入 NPU attention 和 Mooncake，核对滑窗、TP、checksum 及恢复顺序。 | **待验证**：8×H200 的高命中、模拟接受长度测试里，C8/C32 输出吞吐为 +0.52%/−0.48%；paged ring 的真实接受率收益待测。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/48842>) |
| [sgl-project/sglang#54044](https://github.com/sgl-project/sglang/pull/54044)<br>Inkling-2-Small/Mini 在 MI350X/MI355X 使用统一 attention 路径及固定 GEMM 策略，支持确定性模式。 | AMD MI35x Inkling 2 确定性推理 | 模型侧：Attention / SWA；算子侧：Attention计算 / SWA（Triton · AMD ROCm） [Triton实现](<https://github.com/sgl-project/sglang/blob/be59d5659e8fbdea5bca75b4235db90dd409cf30/python/sglang/kernels/ops/attention/extend_attention.py>) | 高难度 | 需要 Inkling2 NPU 基座，并独立实现 attention 统一归约、LSE 后处理、路由及确定性 expert matmul。 | **无直接收益**：新增 MI350X/MI355X 确定性执行组合，缺少速度对照。 [合入实现](<https://github.com/sgl-project/sglang/commit/be59d5659e8fbdea5bca75b4235db90dd409cf30>) |
| [sgl-project/sglang#53990](https://github.com/sgl-project/sglang/pull/53990)<br>SenseNova dense 图像预测首次接入现有 Breakable CUDA Graph runner，覆盖单图 BF16 的 denoising 预测。 | SenseNova dense 图像预测图执行 | 框架侧：图执行与编译 / CUDA Graph | 高难度 | 缺少 SenseNova Diffusion 管线，需新增目标模型、独立 CFG prefix KV 与 ACL Graph/live KV 访问。 | **中收益**：单 RTX PRO 6000、1024² BF16 图生成图重放比 eager 降约 11%，首请求仍有捕获代价。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53990>) |
| [vllm-project/vllm#70551](https://github.com/vllm-project/vllm/pull/70551)<br>在 ROCm warmup/图初始化后输出去重的 AITER 未调优 GEMM 形状摘要。 | ROCm AITER 未调优 GEMM 形状摘要 | 框架侧：可靠性与观测 / Profiling | 无法适配（原实现） | 原摘要以 AITER 调优提示和 GPU worker 日志为输入；NPU 诊断需另接自身算子日志。 | **无直接收益**：仅提供未调优 AITER shape 的定位信息，未改变 GEMM 算法。 [合入实现](<https://github.com/vllm-project/vllm/commit/0f39e9446c870c31d8c7685fc482188535ea80fd>) |
| [vllm-project/vllm#70836](https://github.com/vllm-project/vllm/pull/70836)<br>已有 CPU expert kernel 可承载 DeepSeekV3 路由类型，使指定 MiMo-V2.x checkpoint 能启动。 | CPU MXFP4 MoE 启用 DeepSeekV3 路由 | 模型侧：MoE/FFN / 路由专家 | 无法适配（原实现） | 原资格判定作用于 CPU MXFP4 MoE kernel；NPU 应另核对 checkpoint、sigmoid/correction-bias 路由与专家格式。 | **无直接收益**：CPU 新增 MiMo-V2.x 可用路径；Xeon 端单配置吞吐没有同配置对照。 [合入实现](<https://github.com/vllm-project/vllm/commit/ef85c05f93155ca3f50faae447fb42b3f1e3145a>) |
| [sgl-project/sglang#51938](https://github.com/sgl-project/sglang/pull/51938)<br>接入 checkpoint 内的 DFly draft，复用 target KV 与 IndexPool，实现同一 forward 的 draft/verify。 | Hunyuan-4-Flash DFly 推测解码 | 框架侧：投机推理 / DFly；算子侧：索引与路由 / TopK（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/1bb43116146648fe251e90d8acf50bf423438340/python/sglang/srt/speculative/dfly_utils.py>) | 无法适配（原实现） | 上游 SGLang DFly 的配置检查明确要求 CUDA，执行路径使用 CUDA stream 与图捕获。Ascend 可在 950DT 专用 hy4-flash-a5 镜像验证独立的 HY4-Flash DFly，范围限指南中的模型、权重与 MRV2。 | **待验证**：GSM8K 对照支持 DFly 功能正确性，归档未提供作为档位依据的真实权重速度对照。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/51938>) |
| [sgl-project/sglang#48653](https://github.com/sgl-project/sglang/pull/48653)<br>接入 MLU reducer、设备 UUID 映射及跨进程张量权重更新。 | Cambricon MLU 同机 tensor IPC 权重更新 | 框架侧：RL / 训练推理权重同步；框架侧：CPU优化 / IPC | 无法适配（原实现） | 原权重更新依赖 torch_mlu reducer、IPC handle/UUID；NPU 需另接 torch_npu IPC 及自身更新协议。 | **无直接收益**：新增 MLU 权重热更 IPC 支持，未报告更新停顿或推理速度对照。 [合入实现](<https://github.com/sgl-project/sglang/commit/50ac4a8f3c4208e31404c6e3279a26ff07133df6>) |
| [sgl-project/sglang#46834](https://github.com/sgl-project/sglang/pull/46834)<br>把 FA3 适配到 MUSA 的 GQA、MLA、滑窗、encoder/cross attention 与推测/并行路径。 | MUSA 完整 FA3 attention backend | 模型侧：Attention / GQA、MLA、SWA、Cross-Attention；框架侧：长序列 / 动态CP | 无法适配（原实现） | 原 FA3 backend 绑定 MUSA attention 算子；Ascend 的 metadata、DCP/PCP 和 CANN 路径需独立验证。 | **无直接收益**：MUSA FA3 扩展模型和部署组合，现有验证覆盖正确性，缺少速度对照。 [合入实现](<https://github.com/sgl-project/sglang/commit/724e23c951cf0f2280c8e0df48baee8f8c9c0212>) |
| [sgl-project/sglang#53116](https://github.com/sgl-project/sglang/pull/53116)<br>在单节点 TP/EP/DP 配置使用 V2 按 rank 管理 tactics，只重调缺失或有争议的 profile。 | FlashInfer 多 rank autotune 管理存储 | 框架侧：图执行与编译 / 编译优化；框架侧：并行与通信 / TP | 无法适配（原实现） | 原调优存储服务于 FlashInfer GPU kernel；NPU 需独立 autotune 数据源、硬件版本键和失效策略。 | **高收益（重调次数）**：多 rank FlashInfer 场景把差异 profile 的重调次数从数千次降至少量或零，稳态吞吐基本持平。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53116>) |
| [sgl-project/sglang#54038](https://github.com/sgl-project/sglang/pull/54038)<br>新增基于 8-token 区域压缩和 top-k 的 DSA indexer 与稀疏 GQA 实现，为模型接入提供内核。 | Step-5-Preview region DSA 内核 | 算子侧：Attention计算 / DSA、GQA（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/16fd44e393e2254c05b107238a9ab06bba5e85bc/python/sglang/kernels/ops/attention/step5_dsa_indexer.py>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/16fd44e393e2254c05b107238a9ab06bba5e85bc/python/sglang/kernels/ops/attention/step5_dsa_sparse_attention.py>)；算子侧：索引与路由 / TopK（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/16fd44e393e2254c05b107238a9ab06bba5e85bc/python/sglang/kernels/ops/attention/step5_dsa_indexer.py>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/16fd44e393e2254c05b107238a9ab06bba5e85bc/python/sglang/kernels/ops/attention/step5_dsa_sparse_attention.py>) | 无法适配（原实现） | 上游 region DSA indexer 与稀疏 attention 内核注册要求 CUDA SM，不能在 NPU 执行。Ascend 已有原生 Step-5 region DSA，使用 950DT 指南的 W8A8-MXFP8 checkpoint、页布局和拓扑单独验证。 | **待验证**：新增 Step-5 区域压缩和稀疏计算，归档有功能测试，未见对应的服务速度对照。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/54038>) |

共 **31 个特性 PR**：无需适配 **5** 个、低难度 **0** 个、中难度 **4** 个、高难度 **15** 个、无法适配（原实现） **7** 个、待复核 **0** 个。

## 特性优化

以下仍计为特性优化 PR，特性类型、算子语言与收益分级沿用上表口径。适配难度为相对本报告历史 Ascend 基线的静态改造成本估算；尚未逐项核对配套提交包含性及等价 NPU 路径，不表示报告日已支持或目标环境实测。表中保留算子/阶段与端到端收益的区别；同场景优化不可直接相加。

| 特性优化 PR | PR 简述 | 特性类型 | 适配等级 | 主要依据与边界 | 性能提升评估 |
| --- | --- | --- | --- | --- | --- |
| [vllm-project/vllm#69701](https://github.com/vllm-project/vllm/pull/69701) | 在 worker 等待 RPC 时提前轮询现有 connector 完成结果，缩短异步 P/D 排队。 | 框架侧：PD分离 / 连接器；框架侧：调度与均衡 / 异步调度 | 中难度 | 配套提交未包含；需核对 Ascend worker/connector 通知时序，再移入独立轮询点。 | **待验证**：GB200 NIXL pull 上旧 0.2 ms 轮询配置使 Qwen3-32B 排队降约 42%–43%，合入默认 0.4 ms 未测。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/69701>) |
| [vllm-project/vllm#69678](https://github.com/vllm-project/vllm/pull/69678) | FireRedASR2 按 batch 最大音频长度 padding，减少固定 30 秒补零。 | 模型侧：多模态组件 / 音频Encoder；框架侧：多模态 / 图像/视频/音频处理 | 中难度 | 需要先确认 FireRedASR2 的 Ascend 可执行覆盖，再验证动态声学长度、载荷 shape 和输出。 | **高收益**：RTX 4090D、AISHELL-1 C16 吞吐增 29.3%，20 QPS 下 P99 降 44.1%，CER 基本持平。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/69678>) |
| [vllm-project/vllm#69504](https://github.com/vllm-project/vllm/pull/69504) | 合并既有 Humming MoE 专家的每层 host 开销。 | 框架侧：CPU优化 / Host调度开销；框架侧：权重与适配器 / 量化执行路径 | 中难度 | 配套提交未包含该优化；可将缓存 layout/配置、减少 view 的方法应用于 Ascend MoE，Humming 调用不可直接同步。 | **中收益**：A100 上 Qwen3-30B-A3B W4A16 的 Humming eager host 开销 483→409 µs/层，TPOT 和输出吞吐改善约 5%–6%；CUDA Graph 减少收益。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/69504>) |
| [vllm-project/vllm#70750](https://github.com/vllm-project/vllm/pull/70750) | 用 CuTe DSL 融合 Qwen4Exp 小 M HC up projection 与 gate mix。 | 算子侧：GEMM / Dense GEMM（CuTe DSL · NVIDIA CUDA） [CuTe DSL实现](<https://github.com/vllm-project/vllm/blob/55298a8a22e668e34839c4137c4b18b4fd75d4e6/vllm/models/qwen4_exp/nvidia/ops/cute_dsl/hc_up_gate_mix_small_m.py>) | 无法适配（原实现） | CuTe DSL 路径编排 NVIDIA MMA/PDL。Ascend 已有 Qwen4Exp 支持，仍需另做小 M 融合。 | **中收益**：B300 C1 的低延迟 TPOT 降约 9%–10%；C16/C64 基本持平，H200 仅报告局部链路。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/70750>) |
| [vllm-project/vllm#66041](https://github.com/vllm-project/vllm/pull/66041) | ShardQ 在 SP 中保持序列分片，减少既有 DSA 路径通信。 | 框架侧：长序列 / Ulysses/SP；模型侧：Attention / DSA | 高难度 | 配套提交未包含该变更；需修改 Ascend DSA metadata、SP 输入输出和 HCCL 通信布局。 | **中收益**：8×H20、GLM-5.3-Flash 的 ShardQ 服务对照中 TTFT 降 8.2%–10.6%，受限于 SP 模型、通信和上下文。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/66041>) |
| [vllm-project/vllm#69125](https://github.com/vllm-project/vllm/pull/69125) | 在已有 Hopper 原生稀疏 FA3 上接入 ShardQ prefill 快速路径。 | 框架侧：长序列 / Ulysses/SP；模型侧：Attention / DSA、MLA | 高难度 | 配套提交未包含该改动，Hopper FA3 无法复用；需将 ShardQ 的分片 Q 和注意力输出通信接入 Ascend MLA/DSA。 | **中收益（4K、C16）**：8×H200、GLM-5.3 TP4×PP2 的 4K、C16 输出吞吐增 14.8%，C1 的 4K–32K TTFT 降 9%–21%。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/69125>) |
| [vllm-project/vllm#69184](https://github.com/vllm-project/vllm/pull/69184) | 针对 Blackwell 调整 Qwen3-30B FP8 的 batch-invariant MoE 配置。 | 框架侧：权重与适配器 / 量化执行路径 | 中难度 | 调优方法可复用，原 SM10x tile 参数不能照搬至 Ascend fused MoE。 | **高收益**：GB300 TP1 的 Qwen3-30B-A3B FP8 在 batch-invariant 下 decode 吞吐增 34%–35%，prefill 增约 38.8%。 [上游 PR 数据与验证](<https://github.com/vllm-project/vllm/pull/69184>) |
| [sgl-project/sglang#54024](https://github.com/sgl-project/sglang/pull/54024) | 在请求和 slot 不变的 decode batch 中重用采样行。 | 框架侧：调度与均衡 / Scheduler；框架侧：CPU优化 / Host调度开销 | 中难度 | 可在 vLLM 的 persistent batch 复用采样数据，需处理 slot 重排、penalty 更新与 graph 生命周期。 | **高收益（CPU 开销）**：稳定 decode batch 的 CPU gather 构造开销约 31–82→3–6 µs，重叠调度下 TPOT 仅减少约 0.005 ms。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/54024>) |
| [sgl-project/sglang#54025](https://github.com/sgl-project/sglang/pull/54025) | 把 logit_bias gather 和 apply 各合并为一次 Triton launch。 | 算子侧：采样与归约 / Logits处理（Triton · NVIDIA CUDA、AMD ROCm） [Triton实现](<https://github.com/sgl-project/sglang/blob/886b79f1b960431721923b9341abb22858c0c3f8/python/sglang/kernels/ops/sampling/logit_bias.py>) | 高难度 | 需为 NPU 实现稀疏 bias gather/apply 或等价算子，同时验证 graph 和采样顺序。 | **低收益**：上游 bias 请求 C1 TPOT 3.323→3.310 ms，C16 3.939→3.924 ms；局部 GPU gather 更快，apply-only 对照有噪声。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/54025>) |
| [sgl-project/sglang#53949](https://github.com/sgl-project/sglang/pull/53949) | 扩散 MAGI 复用 fused routing 与 grouped expert GEMM 加速已有 MoE。 | 算子侧：GEMM / MoE GEMM（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/435ab537cde015d50e6d9963341a2027df45c1b1/python/sglang/kernels/ops/diffusion/gemm/magi2_moe_triton.py>)；算子侧：索引与路由 / 专家路由（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/435ab537cde015d50e6d9963341a2027df45c1b1/python/sglang/kernels/ops/diffusion/gemm/magi2_moe_triton.py>) | 高难度 | 需先接入 MAGI-2 扩散管线，并将按 head 分组的路由和 expert GEMM 对接 NPU。 | **中收益（lossless）**：4×H200 MAGI-2 540p 默认 lossless 视频 E2E 约降 11%，exact 模式接近原路径。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53949>) |
| [sgl-project/sglang#52946](https://github.com/sgl-project/sglang/pull/52946) | 将现有 TENT RDMA 默认注册策略收敛到最近的内存层级。 | 框架侧：PD分离 / 传输协议 | 中难度 | NUMA/NIC 拓扑策略可用于 Mooncake/MoRIIO，需对齐 pin、注册配额与 Ascend 网络拓扑。 | **高收益（RDMA 微基准）**：8×H20、4×400G CX7 的近端注册使 smart 分配的最低单 NIC 吞吐 26.0→48.8 GB/s，实际请求 TTFT/E2E 基本持平。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/52946>) |
| [sgl-project/sglang#33891](https://github.com/sgl-project/sglang/pull/33891) | 用 JIT kernel 优化 DSA indexer layer-first 缓存装载。 | 框架侧：缓存与内存 / 分层缓存 | 高难度 | 需在 AscendStore/CPU offload 中实现 page 布局匹配的 NPU DMA 路径。 | **待验证**：MI355X、GLM-5.2 形状的 1.35 GB indexer 回载约 24.7–24.8 ms，与 AOT 持平，CUDA 加速幅度需核实。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/33891>) |
| [sgl-project/sglang#54059](https://github.com/sgl-project/sglang/pull/54059) | sglang-miles 媒体布局扫描和摘要减少 Torch 调用与线程切换。 | 框架侧：CPU优化 / 预处理；框架侧：多模态 / 图像/视频/音频处理 | 中难度 | 减少 GIL 抢占和小 Torch 操作可借鉴，需映射 vLLM 多模态 processor 的 span/digest 数据及缓存键。 | **待验证**：32 个 worker 的 media 预处理吞吐增 14.1%；双 B200 的 GLM-5.3 E2E 使用早期实现，合入版须复测。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/54059>) |
| [sgl-project/sglang#49708](https://github.com/sgl-project/sglang/pull/49708) | 对大型压缩 PNG 的既有写图路径按行组并行编码。 | 框架侧：多模态 / 图像/视频/音频处理；框架侧：CPU优化 / 线程池 | 高难度 | CPU 行组编码方案可复用，需先确认承载扩散服务和 PNG 保存协议的目标进程，再接入并行写图。 | **高收益（压缩 PNG）**：MiniMax-H3-Image 2048² 压缩 PNG level 5/9 的 E2E 分别降 30.3%/43.4%，文件大约多 3%–8%，默认无压缩模式持平。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/49708>) |
| [sgl-project/sglang#52692](https://github.com/sgl-project/sglang/pull/52692) | 融合 Hunyuan-4-Flash IndexPool target-verify 缓存更新。 | 算子侧：数据搬运与缓存 / KV读写（Triton · NVIDIA CUDA） [Triton实现](<https://github.com/sgl-project/sglang/blob/110bc20ebc60947cd963dde7af171c6273ae83e9/python/sglang/kernels/ops/attention/dsa/hy4_flash_indexpool.py>)；框架侧：投机推理 / 验算与接受策略 | 高难度 | 专用 HY4 镜像已提供 DFly 线索，通用目标仍需配套模型注册、IndexPool ABI 与 NPU 融合。 | **待验证**：Hunyuan-4-Flash 的融合将每层约 82→23 µs，但服务 410→440 tok/s 来自模拟接受长度，需真实 draft 复测。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/52692>) |
| [sgl-project/sglang#53976](https://github.com/sgl-project/sglang/pull/53976) | 打包 Hy-Nomas 两 rank Ulysses 下的 video QKV 投影。 | 框架侧：长序列 / Ulysses/SP | 高难度 | 需在目标扩散管线重组 Ulysses 头分片、QKV 投影和 HCCL 通信。 | **中收益**：双 RTX PRO 6000、BF16 Hy-Nomas 49 帧平均 HTTP 延迟降 5.9%；两卡各增约 0.7 GiB 峰值显存。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/53976>) |
| [sgl-project/sglang#51155](https://github.com/sgl-project/sglang/pull/51155) | 为 gfx1250 的现有 BF16/FP16 linear 接入可回退的 AITER TDM 快速 kernel。 | 框架侧：权重与适配器 / 量化执行路径 | 无法适配（原实现） | AITER TDM kernel 和 gfx1250 门控绑定 AMD，NPU 需选择等价 BF16/FP16 GEMM。 | **低收益**：gfx1250 上 FLUX.2-dev 720p E2E 降 1.4%；TDM tile 的后续调优收益归 #51469。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/51155>) |
| [sgl-project/sglang#54116](https://github.com/sgl-project/sglang/pull/54116) | 融合打包 SM120 Qwen-Image NVFP4 residual norm 输出。 | 算子侧：激活与归一化 / 融合激活量化（CUDA C++ · NVIDIA CUDA） [CUDA C++实现](<https://github.com/sgl-project/sglang/blob/64ae1e07e397e538576623cb2b1af5c68e775737/python/sglang/kernels/kda_kernels/csrc/diffusion/norm_scale_shift.cuh>)；模型侧：模型量化 / FP4 | 无法适配（原实现） | SM120 NVFP4 专用 fusion 依赖 NVIDIA 布局与打包规则，NPU 需按可用 FP4 格式和扩散 pipeline 另做实现。 | **低收益**：RTX PRO 6000 上 Qwen-Image-2512 NVFP4 1328² 平均 HTTP 降约 0.7%，首启变慢约 1.25 s。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/54116>) |
| [sgl-project/sglang#54158](https://github.com/sgl-project/sglang/pull/54158) | 已持久化的图片 URL 响应减少内部重复返回文件内容。 | 框架侧：服务与路由 / 后处理；框架侧：多模态 / 图像/视频/音频处理 | 中难度 | 跳过重复读图是设备无关改动，需接入目标扩散服务的文件持久化和 URL 响应契约。 | **低收益**：FLUX.2 Klein 2048² URL 交付 E2E 降 0.59%–1.08%，略高于 0.36% A/A 漂移；base64 和尺寸元数据仍需字节。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/54158>) |
| [sgl-project/sglang#54099](https://github.com/sgl-project/sglang/pull/54099) | Hy-Nomas 在已有离线 VAE decode 过程中提前编码已完成帧。 | 模型侧：多模态组件 / VAE；框架侧：多模态 / 图像/视频/音频处理 | 高难度 | 需具备目标 Hy-Nomas/VAE 路径，并安全调度窗口产出的帧、编码和最终响应。 | **低收益**：单 RTX PRO 6000、1280×704、49 帧 Hy-Nomas 平均 E2E 降约 0.8%，首请求时间 19.59→21.21 s。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/54099>) |
| [sgl-project/sglang#54028](https://github.com/sgl-project/sglang/pull/54028) | FLUX.2 TP 的行归约与独立投影重叠运行。 | 框架侧：并行与通信 / 通信重叠 | 高难度 | 依赖扩散模型 TP 投影语义和通信 stream，NPU 需重做 HCCL 调用时序与同步。 | **低收益**：双 RTX PRO 6000 上 FLUX.2 Klein 1024² 平均 HTTP 降约 1.2%，首请求从 2.89 s 增至 4.59 s。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/54028>) |
| [sgl-project/sglang#51489](https://github.com/sgl-project/sglang/pull/51489) | AMD DSA 复用已转置的 w_vc，减少现有 MLA 聚合成本。 | 算子侧：Attention计算 / MLA（Triton · AMD ROCm） [Triton实现](<https://github.com/sgl-project/sglang/blob/c1c924cc9f21d402bc58b634e208f950f2a4d6e8/python/sglang/kernels/ops/attention/dsa/mla_v_absorb.py>) | 高难度 | NPU MLA 后端需引入兼容转置权重的聚合与 stride 选择，ROCm kernel 无法直接复用。 | **中收益**：8×MI355X 上 Kimi K3.1 Pro 的 v-absorb 每步 227.5→118.4 µs，E2E 输出速率仅约增 0.8%。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/51489>) |
| [sgl-project/sglang#48579](https://github.com/sgl-project/sglang/pull/48579) | 按确定的 union 分支校验 input_embeds，减少重复匹配。 | 框架侧：服务与路由 / API协议；框架侧：CPU优化 / 预处理 | 中难度 | FastAPI/Pydantic 的 shape 判别可复用，需接入 vLLM embeddings 请求模型并保持异常定位。 | **高收益（二维请求）**：4,950×2,048 的二维 input_embeds 在 C1 时 TTFT 9.09→2.82 s，C8 的 scheduler 峰值内存反增约 23%。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/48579>) |
| [sgl-project/sglang#48072](https://github.com/sgl-project/sglang/pull/48072) | NVIDIA TP-MoE 忽略 gather 的 padding rows，减少无效计算。 | 算子侧：索引与路由 / 专家路由（CUDA C++ · NVIDIA CUDA；Triton · NVIDIA CUDA） [CUDA C++实现](<https://github.com/sgl-project/sglang/blob/4f705e351be792885ae82ac7689d2ef67d04aa10/python/sglang/kernels/jit/csrc/moe/route_warp.cuh>)、[Triton实现](<https://github.com/sgl-project/sglang/blob/4f705e351be792885ae82ac7689d2ef67d04aa10/python/sglang/kernels/ops/moe/fill_padded_rows.py>)；框架侧：并行与通信 / TP | 高难度 | Ascend fused MoE 需联合修改 DP padding、路由 Zero Row 和专家对齐，CUDA kernel 需重写。 | **中收益（低并发）**：GLM-5.3-Flash、8×H20/B300 单请求 decode 步降时约 11%–15%，C≥8 近乎持平，B300 默认未融合路由路径不受益。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/48072>) |
| [sgl-project/sglang#51966](https://github.com/sgl-project/sglang/pull/51966) | 以惰性 PyNccl、共享 DiT 拷贝等方式缩短多 GPU 启动。 | 框架侧：CPU优化 / Host调度开销；框架侧：并行与通信 / 通信重叠 | 高难度 | 惰性建组和模型共享加载可映射到 HCCL 与 runner 生命周期，须先确认目标扩散服务和可靠性。 | **中收益（启动）**：2×B200 的 MiniMax-H3 FL2VA 从启动到健康缩短约 9%–13%，稳态请求耗时基本持平。 [上游 PR 数据与验证](<https://github.com/sgl-project/sglang/pull/51966>) |

共 **25 个特性优化 PR**。适配等级：无需适配 **0** 个、低难度 **0** 个、中难度 **9** 个、高难度 **13** 个、无法适配（原实现） **3** 个、待复核 **0** 个。

性能收益分级：高收益 **6** 个、中收益 **9** 个、低收益 **6** 个、收益混合 **0** 个、负收益 **0** 个、待验证 **4** 个、无直接收益 **0** 个。

## 排除与待复核

| PR | 分类 | 理由 |
| --- | --- | --- |
| [vllm-project/vllm#70198](https://github.com/vllm-project/vllm/pull/70198) | 维护 | 调整 Rubin Kimi MLA TokenSpeed 测试比较的缓存容量。 |
| [vllm-project/vllm#68988](https://github.com/vllm-project/vllm/pull/68988) | 修复 | Rust 批量 completion 复用 Python 端已有 prompt 数上限。 |
| [vllm-project/vllm#70792](https://github.com/vllm-project/vllm/pull/70792) | 修复 | CUDA 已在父进程初始化时，强制子进程使用安全的 spawn 启动。 |
| [vllm-project/vllm#70226](https://github.com/vllm-project/vllm/pull/70226) | 重构 | 将 LlmInfo fingerprint 改为可选，给后续远程 gRPC 后端保留接口。 |
| [vllm-project/vllm#70228](https://github.com/vllm-project/vllm/pull/70228) | 重构 | 独立构造 Rust ServerConfig，供远程生成后端复用。 |
| [vllm-project/vllm#70859](https://github.com/vllm-project/vllm/pull/70859) | 修复 | 修正 RDNA4 Octave 在 GCC host compiler 下的编译。 |
| [vllm-project/vllm#70646](https://github.com/vllm-project/vllm/pull/70646) | 修复 | 修复 MistralTokenizer 无法消费已有 image_pil chat 输入。 |
| [vllm-project/vllm#67515](https://github.com/vllm-project/vllm/pull/67515) | 修复 | 隔离 Mistral EAGLE draft config，避免草稿配置改到 target。 |
| [vllm-project/vllm#70397](https://github.com/vllm-project/vllm/pull/70397) | 修复 | 在多模态 tensor batching 中保留 dtype promotion。 |
| [vllm-project/vllm#61336](https://github.com/vllm-project/vllm/pull/61336) | 修复 | 修正非整倍 expert 数导致的 CUTLASS MXFP4 量化越界读。 |
| [vllm-project/vllm#64676](https://github.com/vllm-project/vllm/pull/64676) | 修复 | 拒绝导致 MORI 无法逐出的 DRAM watermark 配置。 |
| [vllm-project/vllm#70521](https://github.com/vllm-project/vllm/pull/70521) | 修复 | 修复 Qwen3-VL 等模型视频占位符与 Transformers 的替换规则。 |
| [vllm-project/vllm#70867](https://github.com/vllm-project/vllm/pull/70867) | 修复 | 修复 Rubin DeepSeek-V4.1 specialized decode GEMM 使用硬件不匹配的 MMA K 维度。 |
| [vllm-project/vllm#62891](https://github.com/vllm-project/vllm/pull/62891) | 维护 | 为 tests 启用 MyPy，修正静态类型问题。 |
| [vllm-project/vllm#70888](https://github.com/vllm-project/vllm/pull/70888) | 修复 | 为 Cohere EAGLE 草稿选择应使用的 RMSNorm。 |
| [vllm-project/vllm#70925](https://github.com/vllm-project/vllm/pull/70925) | 维护 | 修复 SimpleCPUOffloadWorker 文档字符串缩进告警。 |
| [vllm-project/vllm#70784](https://github.com/vllm-project/vllm/pull/70784) | 修复 | 初始化 Qwen3.5 视频剪枝状态，恢复对应请求运行。 |
| [vllm-project/vllm#70512](https://github.com/vllm-project/vllm/pull/70512) | 修复 | 对 Chat/Responses 的已有整数 logprobs 参数做输入校验。 |
| [vllm-project/vllm#70797](https://github.com/vllm-project/vllm/pull/70797) | 修复 | 修复 Rust strict tool grammar 中指向参数 property tree 的本地引用。 |
| [vllm-project/vllm#70796](https://github.com/vllm-project/vllm/pull/70796) | 重构 | GLM-5 与 DeepSeek 复用特殊 token prompt writer。 |
| [vllm-project/vllm#70798](https://github.com/vllm-project/vllm/pull/70798) | 修复 | Rust 合并 chat template 参数的顺序与 Python 保持一致。 |
| [vllm-project/vllm#70934](https://github.com/vllm-project/vllm/pull/70934) | 维护 | 为 MoRIIO DCP write 测试 stub 新增内部调用。 |
| [vllm-project/vllm#70634](https://github.com/vllm-project/vllm/pull/70634) | 修复 | 在 LoRA target 过滤前应用模块别名，避免合法 adapter 被跳过。 |
| [vllm-project/vllm#64847](https://github.com/vllm-project/vllm/pull/64847) | 维护 | 补充 Intel XPU DCP 和缓存操作覆盖。 |
| [vllm-project/vllm#70756](https://github.com/vllm-project/vllm/pull/70756) | 维护 | 恢复 Intel CI 中的两项 derender 测试。 |
| [vllm-project/vllm#70534](https://github.com/vllm-project/vllm/pull/70534) | 重构 | 删除内部 peer_cache loader 形式并保留直接的 seed+load 权重路径。 |
| [vllm-project/vllm#64493](https://github.com/vllm-project/vllm/pull/64493) | 修复 | DeepSeek V3.2 tokenizer 恢复对生成控制参数的处理。 |
| [vllm-project/vllm#70963](https://github.com/vllm-project/vllm/pull/70963) | 维护 | 修复 Ulysses ROCm 测试的 MyPy 类型检查。 |
| [vllm-project/vllm#68320](https://github.com/vllm-project/vllm/pull/68320) | 重构 | 将 Triton 启动检查抽为 worker 子类可覆盖的方法。 |
| [vllm-project/vllm#61735](https://github.com/vllm-project/vllm/pull/61735) | 修复 | 补上 lightning attention prefill 的 decay。 |
| [vllm-project/vllm#70837](https://github.com/vllm-project/vllm/pull/70837) | 修复 | 为 profiler worker 名补 PCP rank，避免多路覆盖。 |
| [vllm-project/vllm#70332](https://github.com/vllm-project/vllm/pull/70332) | 修复 | 拒绝 Rust 尚无法履行的已有环境变量设置，防止静默失效。 |
| [vllm-project/vllm#68578](https://github.com/vllm-project/vllm/pull/68578) | 修复 | 修复单 rank unpacked 权重发送缺少 trainer 同步。 |
| [vllm-project/vllm#68632](https://github.com/vllm-project/vllm/pull/68632) | 修复 | 补上 DeepSeek-V3.2 MTP 权重加载的量化 checkpoint mapper。 |
| [vllm-project/vllm#70069](https://github.com/vllm-project/vllm/pull/70069) | 修复 | 恢复 POWER VSX 的 FP16 dispatch，并保持 INT8 MoE 限制。 |
| [vllm-project/vllm#70474](https://github.com/vllm-project/vllm/pull/70474) | 修复 | XPU LoRA batch invariance 选择已有 Triton 后端以修复结果随 batch 变化。 |
| [vllm-project/vllm#70459](https://github.com/vllm-project/vllm/pull/70459) | 修复 | 修复 Mooncake EC 控制连接无界以及失联 peer 未清理的问题。 |
| [vllm-project/vllm#70912](https://github.com/vllm-project/vllm/pull/70912) | 维护 | 补充 Azure Blob Storage LoRA 示例和 az:// profiler URI 测试。 |
| [vllm-project/vllm#70295](https://github.com/vllm-project/vllm/pull/70295) | 重构 | 把 FP8/MXFP8 权重转换挪到专家实现类，给后续可插拔后端打基础。 |
| [vllm-project/vllm#67616](https://github.com/vllm-project/vllm/pull/67616) | 修复 | 让 Rust tokenizer 接受已加载的 LoRA ID，恢复与生成接口一致性。 |
| [vllm-project/vllm#70990](https://github.com/vllm-project/vllm/pull/70990) | 维护 | 新增 MiniCPM5-15B-A2.5B 部署 recipe。 |
| [vllm-project/vllm#67686](https://github.com/vllm-project/vllm/pull/67686) | 修复 | 修复装饰 compile 支持前已构造的实例失去 callable 路径。 |
| [vllm-project/vllm#70922](https://github.com/vllm-project/vllm/pull/70922) | 维护 | 将 MyPy 校验切换为 mirrors-mypy hook。 |
| [vllm-project/vllm#70200](https://github.com/vllm-project/vllm/pull/70200) | 修复 | 修复 Inkling 2 SM100 attention mbarrier phase 顺序。 |
| [vllm-project/vllm#70791](https://github.com/vllm-project/vllm/pull/70791) | 修复 | 修复已有 MoE LoRA kernel 的 batch-invariant 行为。 |
| [vllm-project/vllm#70363](https://github.com/vllm-project/vllm/pull/70363) | 维护 | KV event 测试保留端口至 publisher bind，减少测试竞争。 |
| [vllm-project/vllm#61799](https://github.com/vllm-project/vllm/pull/61799) | 修复 | LLaVA LoRA tower 映射正确包括 CLIP CLS 行。 |
| [vllm-project/vllm#70549](https://github.com/vllm-project/vllm/pull/70549) | 修复 | 修复 ROCm GLM KPool tail 索引越界及 warmup 后 triton 重编译。 |
| [sgl-project/sglang#54131](https://github.com/sgl-project/sglang/pull/54131) | 维护 | 从分类模型文档清理不合适的引用。 |
| [sgl-project/sglang#54065](https://github.com/sgl-project/sglang/pull/54065) | 重构 | 将 Req 请求数据结构移至 scheduler 的独立模块。 |
| [sgl-project/sglang#50697](https://github.com/sgl-project/sglang/pull/50697) | 修复 | MLU 默认关闭不适用的 custom all-reduce。 |
| [sgl-project/sglang#54233](https://github.com/sgl-project/sglang/pull/54233) | 维护 | 隔离 MLU custom all-reduce default 测试的平台条件。 |
| [sgl-project/sglang#49777](https://github.com/sgl-project/sglang/pull/49777) | 重构 | 重组 scheduler 接收请求时已有的 abort guard。 |
| [sgl-project/sglang#54228](https://github.com/sgl-project/sglang/pull/54228) | 重构 | 移动多模态 pad shift 校验 helper，更新采样说明和 debug 展示。 |
| [sgl-project/sglang#53994](https://github.com/sgl-project/sglang/pull/53994) | 维护 | 为 Hy-Nomas FP8 VAE 传输同步增加测试。 |
| [sgl-project/sglang#54172](https://github.com/sgl-project/sglang/pull/54172) | 维护 | 更新 CI 权限名单。 |
| [sgl-project/sglang#53565](https://github.com/sgl-project/sglang/pull/53565) | 维护 | 安装文档说明从源码安装所需 Rust 工具链。 |
| [sgl-project/sglang#51820](https://github.com/sgl-project/sglang/pull/51820) | 修复 | 推测 verify 的每一行传递对应历史给自定义 logit processor。 |
| [sgl-project/sglang#54045](https://github.com/sgl-project/sglang/pull/54045) | 维护 | 将部分 GPU E2E 用例移至夜间并精简继承套件。 |
| [sgl-project/sglang#54237](https://github.com/sgl-project/sglang/pull/54237) | 维护 | 更新仓库 CI 操作说明和检查规则。 |
| [sgl-project/sglang#53548](https://github.com/sgl-project/sglang/pull/53548) | 修复 | 修复 Qwen3.6-27B 推理内容的模板边界。 |
| [sgl-project/sglang#50277](https://github.com/sgl-project/sglang/pull/50277) | 修复 | 在 MiniCPM-V 内层模型设置现有 loader 属性。 |
| [sgl-project/sglang#54243](https://github.com/sgl-project/sglang/pull/54243) | 维护 | 扩散 CI 改用通用的既有测试 token 配置。 |
| [sgl-project/sglang#40555](https://github.com/sgl-project/sglang/pull/40555) | 修复 | bench_warm_cache 按 completion_tokens 计流式输出。 |
| [sgl-project/sglang#51431](https://github.com/sgl-project/sglang/pull/51431) | 修复 | 恢复 HF3FS 部分 L3 命中中 file results 和 batch indices 的对应。 |
| [sgl-project/sglang#52428](https://github.com/sgl-project/sglang/pull/52428) | 修复 | 普通 decode 和推测 verify 统一修复 NaN 采样阶段。 |
| [sgl-project/sglang#53924](https://github.com/sgl-project/sglang/pull/53924) | 修复 | 补齐扩散日志中 opt-in 请求应含的复现字段。 |
| [sgl-project/sglang#53556](https://github.com/sgl-project/sglang/pull/53556) | 修复 | AMD 分支修复 RDNA FP8 fallback 的实际行拷贝和 padding。 |
| [sgl-project/sglang#54134](https://github.com/sgl-project/sglang/pull/54134) | 修复 | AMD 分支修复 GLM-4.7-Flash fused 层到 checkpoint 量化排除列表的映射。 |
| [sgl-project/sglang#54267](https://github.com/sgl-project/sglang/pull/54267) | 维护 | 同步文档博客卡片。 |
| [sgl-project/sglang#52840](https://github.com/sgl-project/sglang/pull/52840) | 重构 | 统一 DFlash 与 DSpark 的 ChainAccept 表达。 |
| [sgl-project/sglang#47189](https://github.com/sgl-project/sglang/pull/47189) | 修复 | 修复 CPU AutoRound 忽略 packed_modules_mapping 导致精度配置错误。 |
| [sgl-project/sglang#52853](https://github.com/sgl-project/sglang/pull/52853) | 重构 | 简化 speculative provider 的 local keys 后续交换。 |
| [sgl-project/sglang#53723](https://github.com/sgl-project/sglang/pull/53723) | 维护 | 刷新 Ascend Wan 的 BF16 UMT5 测试基线。 |
| [sgl-project/sglang#54193](https://github.com/sgl-project/sglang/pull/54193) | 修复 | 模拟器离线空闲间隔的 host 时间只记一次。 |
| [sgl-project/sglang#44466](https://github.com/sgl-project/sglang/pull/44466) | 修复 | 保留 shared-KV verify split partials 的 FP32 精度。 |
| [sgl-project/sglang#54264](https://github.com/sgl-project/sglang/pull/54264) | 修复 | 释放失败的 prealloc 请求时清除 deferred-abort 记录。 |
| [sgl-project/sglang#54265](https://github.com/sgl-project/sglang/pull/54265) | 修复 | encoder 拒绝没有有效 leaf 的多模态输入。 |
| [sgl-project/sglang#54274](https://github.com/sgl-project/sglang/pull/54274) | 维护 | 修正 Ascend DSpark 测试传参。 |
| [sgl-project/sglang#54297](https://github.com/sgl-project/sglang/pull/54297) | 维护 | 更新 Motubrain 2.0 文档和部署命令选择界面。 |
| [sgl-project/sglang#54225](https://github.com/sgl-project/sglang/pull/54225) | 维护 | 对齐 AMD GLM-5.3 FP8 cookbook。 |
| [sgl-project/sglang#51402](https://github.com/sgl-project/sglang/pull/51402) | 重构 | 将 FlashInfer 可用性整理为平台 capability。 |
| [sgl-project/sglang#53520](https://github.com/sgl-project/sglang/pull/53520) | 修复 | 绕开 MI355X AITER 非 2 幂 head dim 的错误 tail-split，恢复既有 MiniMax-H3 路径。 |
| [sgl-project/sglang#54316](https://github.com/sgl-project/sglang/pull/54316) | 修复 | DFly verify 从正确采样事实对象读取 all-greedy。 |
| [sgl-project/sglang#54315](https://github.com/sgl-project/sglang/pull/54315) | 修复 | 修复 MUSA FA3 forward 参数契约与 chunked-prefix 调度标志来源。 |
| [sgl-project/sglang#50731](https://github.com/sgl-project/sglang/pull/50731) | 修复 | KV resume 后还原既有 request padding。 |
| [sgl-project/sglang#47412](https://github.com/sgl-project/sglang/pull/47412) | 修复 | 为已启用确定性的 ROCm block-FP8 请求选择正确的 Triton 后端。 |
| [sgl-project/sglang#51452](https://github.com/sgl-project/sglang/pull/51452) | 修复 | 修复现有 FLUX.2 LoRA 对 diffusion_model 前缀的加载。 |
| [sgl-project/sglang#52633](https://github.com/sgl-project/sglang/pull/52633) | 修复 | 修复 prefill-only rerank benchmark 的 tokenizer import。 |
| [sgl-project/sglang#54318](https://github.com/sgl-project/sglang/pull/54318) | 维护 | 限制小 KV pool 的 HiCache GSM8K 测试输出预算。 |
| [sgl-project/sglang#46822](https://github.com/sgl-project/sglang/pull/46822) | 修复 | AMD DSA 跳过没有工作的 eager rank 上的 indexer。 |
| [sgl-project/sglang#54302](https://github.com/sgl-project/sglang/pull/54302) | 修复 | 按 encoder dtype 解释 EPD RDMA buffer，恢复正确 output。 |
| [sgl-project/sglang#54151](https://github.com/sgl-project/sglang/pull/54151) | 维护 | 更新 AMD Docker 构建的 Triton 与 uTLX 依赖。 |
| [sgl-project/sglang#53681](https://github.com/sgl-project/sglang/pull/53681) | 修复 | 对齐 DeepSeek-V4 PP 与 Mooncake 的 KV 区域，同时修复 fused activation 性能退化。 |
| [sgl-project/sglang#52984](https://github.com/sgl-project/sglang/pull/52984) | 修复 | 计入不同请求字段中的已编码媒体，修复已有资源统计。 |
| [sgl-project/sglang#52933](https://github.com/sgl-project/sglang/pull/52933) | 重构 | 树状推测 verify 集中由 VerifyStep.run 处理。 |
| [sgl-project/sglang#52937](https://github.com/sgl-project/sglang/pull/52937) | 重构 | DFlash verify 集中由 VerifyStep.run 处理。 |
| [sgl-project/sglang#54393](https://github.com/sgl-project/sglang/pull/54393) | 维护 | 修复 Ascend 多节点 E2E 配置输出和 router pod 布局。 |
| [sgl-project/sglang#54170](https://github.com/sgl-project/sglang/pull/54170) | 维护 | KV events 测试改用 plain socket 探测端口。 |
| [sgl-project/sglang#54165](https://github.com/sgl-project/sglang/pull/54165) | 维护 | GitHub API 配额耗尽时跳过 CI health check。 |
| [sgl-project/sglang#54050](https://github.com/sgl-project/sglang/pull/54050) | 重构 | DeepSeek recipe 协议转换委托给 native 实现。 |
| [sgl-project/sglang#53527](https://github.com/sgl-project/sglang/pull/53527) | 重构 | 将 33 个 TorchNPU 算子迁到统一 registry，含 MLA 路由调整和部分兼容修复。 |
| [sgl-project/sglang#54345](https://github.com/sgl-project/sglang/pull/54345) | 维护 | 调整 AMD GLM-5.2 DCP4 HiCache 的 GSM8K 测试预算。 |
| [sgl-project/sglang#54396](https://github.com/sgl-project/sglang/pull/54396) | 维护 | 调整代理 runner 的 VLM 测试媒体输入。 |
| [sgl-project/sglang#48034](https://github.com/sgl-project/sglang/pull/48034) | 修复 | Gemma4 工具调用 parser 正确识别 null 和指数数字。 |
| [sgl-project/sglang#46810](https://github.com/sgl-project/sglang/pull/46810) | 修复 | 修复工具语法编译时悬空的 JSON Schema $defs 引用。 |
| [sgl-project/sglang#54032](https://github.com/sgl-project/sglang/pull/54032) | 重构 | 去重工具 schema 解析和扩散权重响应的共用代码。 |
| [sgl-project/sglang#49114](https://github.com/sgl-project/sglang/pull/49114) | 修复 | 将 input_embeds 转为模型 dtype，恢复混合输入的正确执行。 |
| [sgl-project/sglang#54167](https://github.com/sgl-project/sglang/pull/54167) | 维护 | 用 run-ci 授权控制 AMD MORI PR 测试。 |
| [sgl-project/sglang#44859](https://github.com/sgl-project/sglang/pull/44859) | 修复 | Scheduler.flush_cache 同步清理多模态 embedding cache。 |
| [sgl-project/sglang#52650](https://github.com/sgl-project/sglang/pull/52650) | 修复 | Responses 的 function_call_output 正确保留图片。 |
| [sgl-project/sglang#33726](https://github.com/sgl-project/sglang/pull/33726) | 修复 | Qwen3-VL 在图重放时保留既有 DeepStack 输入。 |
| [sgl-project/sglang#53506](https://github.com/sgl-project/sglang/pull/53506) | 重构 | 统一双 rank TP epilogue kernel 的 partial sum 装载。 |
