# 三侧特性分类

本分类用于全部采集 PR 的 `feature_types`，独立于 `feature` / `performance` / `bugfix` 等变更性质分类。按实际增量或被修复、维护的功能主题选择一个主分类，确实跨类时最多补一个次分类，第一项为主分类。标签格式为「侧别：一级分类 / 二级分类」；具体模型与配置通常已在特性名称或变更摘要中，避免在标签中重复长说明。为修复、重构、文档或 CI 标注功能主题不表示新增特性，也不改变原 `category`。

## 模型接入与框架改动的边界

先从 diff 中区分本次修改的实现和直接复用的能力。主分类和次分类都按这个标准判断。

- 仅为一个或多个具体模型启用已有能力、传递配置、适配输入布局或接通已有后端时，只标模型侧。按实际修改的组件归类，已有模型增加支持无需标成新模型。模型专用处理器、配套测试、文档和预期性能收益都不能单独证明框架有改动。
- 添加框架侧标签时，应能在 PR 简述或分析中指出共享接口、通用处理流程、调度或执行机制具体改了什么。若还改了模型接入逻辑，可同时标两侧。受益模型的数量、所在文件和平台是否通用都不能单独决定分类。
- 例如 vLLM #70649 和 #70615 为 LLaVA 和 LLaVA-NeXT 接通已有的 `mm_device_do_normalize`，只标 `模型侧：多模态组件 / 视觉Encoder`。若同时改动通用图像处理流程，再加 `框架侧：多模态 / 图像/视频/音频处理`。实际修改归一化计算实现时按算子侧规则判断。

## 框架侧

改变服务、调度、资源管理或执行组织方式时使用。

| 一级分类 | 二级分类范围 |
| --- | --- |
| 服务与路由 | API协议、请求路由、服务发现、流式输出、Reasoning解析、Structured Output、工具调用、后处理 |
| 调度与均衡 | Scheduler、Chunked Prefill、异步调度、优先级/抢占、DPLB、EPLB |
| 并行与通信 | TP、EP、PP、DP、通信重叠、FlashComm |
| 长序列 | 动态CP、PCP、DCP、CPP、Ulysses/SP、长上下文执行 |
| PD分离 | P/D部署、KV传输、连接器、传输协议、异构并行拓扑、Encoder分离 |
| 缓存与内存 | Prefix Cache、KV Cache管理、KV量化、分层缓存、CPU/存储卸载、缓存保留与驱逐、内存分配 |
| 投机推理 | MTP、Eagle/Eagle3、D-Flash、DSpark、草稿调度、验算与接受策略 |
| 权重与适配器 | 权重加载、分片/重排、在线量化、量化执行路径、权重缓存、热更新、LoRA、GGUF加载 |
| 图执行与编译 | AclGraph、CUDA Graph、图捕获/重放、动态图与分桶、编译优化 |
| CPU优化 | 绑核/NUMA、线程池、预处理、IPC、序列化、Host调度开销 |
| 多模态 | 图像/视频/音频处理、Encoder缓存、纯文本服务、扩散管线、hidden-state提取 |
| 池化 | Pooling、Embedding、Rerank |
| RL | Rollout、路由回放、训练推理权重同步、辅助输出 |
| 可靠性与观测 | RAS、故障恢复、协议兼容、超时/取消、指标、Tracing、Profiling |
| 工程与构建 | CI/测试、部署配方、依赖/构建、静态检查、代码维护、版本维护、文档维护 |

CPU KV offload 归缓存与内存；增加观测指标归可靠性与观测。CUDA Graph 和 AclGraph 按实际设备区分。SGLang 路由能力不标成 vLLM Router。工程 PR 优先按明确的功能主题归类；仅涉及通用工程流程时使用工程与构建。

池化覆盖服务入口、池化策略和模型接入中的池化输出，按实际路径填写 Pooling、Embedding 或 Rerank。具体模型放在 `applicable_models`。同一 PR 若还涉及模型接入或多模态组件，可保留对应的另一个标签。仅修改 Embedding 模型的视觉输入且未改变池化输出时，不加池化标签。多模态 Encoder 缓存、扩散管线以及提取原始 hidden states 归多模态。

## 模型侧

为具体模型接通已有能力、后端或格式时使用。模型名称、后端名称可放在特性名称/说明中。

| 一级分类 | 二级分类范围 |
| --- | --- |
| 模型接入 | 新模型/新变体、模型注册、配置兼容、权重映射 |
| Attention | **MHA、MQA、GQA、MLA、DSA、SWA、GDN、KDA、Cross-Attention** 等具体类别 |
| MoE/FFN | Dense FFN、路由专家、共享专家、Router/门控、模型专用融合路径 |
| 模型量化 | FP8、FP4、INT8、INT4、混合精度、量化checkpoint兼容 |
| 草稿模型与输出头 | MTP head、Eagle3/D-Flash drafter、LM head、模型级采样接口 |
| 多模态组件 | 视觉Encoder、音频Encoder、Projector、VAE、DiT、跨模态融合 |
| 适配器 | LoRA模块映射 |

## 算子侧

实际新增或修改计算实现（包括有明确张量计算逻辑的 PyTorch 组合算子）时使用。新增配置、注册、资格判断、调用转发或测试不单独构成算子实现变更。

| 一级分类 | 二级分类范围 |
| --- | --- |
| GEMM | Dense GEMM、Batched GEMM、Grouped GEMM、量化GEMM、MoE GEMM |
| 卷积 | causal Conv1d、双向Conv1d、Conv2d/Conv3d、卷积融合 |
| Attention计算 | **MHA、MQA、GQA、MLA、DSA、SWA、GDN、KDA、Cross-Attention** 等具体类别 |
| 索引与路由 | TopK、排序、索引生成、页表转换、专家路由、Permute/Unpermute |
| 量化与转换 | Quant/Dequant、Scale计算、权重打包、布局转换、类型转换 |
| 激活与归一化 | SiLU/SwiGLU、GELU、RMSNorm/LayerNorm、融合激活量化 |
| 位置编码 | RoPE、位置索引、多模态位置编码 |
| 采样与归约 | Argmax、Softmax、TopK/TopP采样、Reduce、Logits处理 |
| 通信 | AllReduce、AllGather、ReduceScatter、AllToAll、通信计算融合 |
| 数据搬运与缓存 | Gather/Scatter、Copy、KV读写、分页搬运、Host↔Device传输、QKV打包 |
| 多模态专用计算 | 图像归一化、Patch处理、视频/音频张量处理 |

### Attention 归类约定

模型侧 `Attention` 与算子侧 `Attention计算` 共用具体 Attention 类别作为二级分类。若同时涉及多个类别，可写「DSA、KDA、MLA」，仍需逐项有实现依据。Prefill/Decode/Verify 是执行阶段，FlashInfer/FlashAttention/CAKE 是实现后端，FP8/NVFP4 是数据格式，均作为说明而非 Attention 二级分类。混合模型按本 PR 实际修改的具体路径分类。

类别以源码、测试中的 head 布局与算法为依据；不得仅凭标题或后端名推测。证据不足时可暂写「待复核」，并在特性说明写明待核查对象。范围外的新算法按实际名称扩展。

### 实现语言/DSL

实现语言/DSL、目标平台和后端库在结构化数据中分开记录，一项 PR 可涉及多个实现。报告中在算子侧特性类型后用括号注明语言/DSL及平台，不增加独立列，例如「算子侧：Attention计算 / DSA、KDA（CuTe DSL · NVIDIA CUDA）」，代码证据链接紧随其后；非算子侧分类不附语言。语言证据追到本 PR 实际修改的 kernel 或组合算子，不能从 Python 包装文件或 `.py` 扩展名推断内部 kernel 的语言。

| 语言/DSL | 记录方式 |
| --- | --- |
| CUDA C++ | CUDA kernel；可附注 CUTLASS/CuTe C++。兼容 CUDA 语法但由其他工具链编译的实现注明实际编译器及目标设备。 |
| Triton | Triton kernel，目标平台分别注明 CUDA、ROCm、Ascend、SAIL 等实际后端。 |
| CuTe DSL | 使用 CuTe Python DSL 编写 kernel，区别于 CuTe C++。 |
| HIP C++ | ROCm/HIP kernel。 |
| Ascend C | Ascend 自定义算子。 |
| C++（CPU） | CPU 实现，可附注 ATen parallel、OpenMP、AVX、AMX 等实际使用技术。 |
| PyTorch组合 | 用已有 Torch 算子实现新的计算/变换逻辑，注明 CPU/GPU/NPU；不将其内部 kernel 语言归于当前 PR。 |
| 外部算子调用 | 仅在同一算子实现中的外部调用需说明时使用，注明算子库；单纯接通此调用的 PR 不因此标为算子侧。 |
| 未确认 | 算子实现有据，但语言缺证据时注明核查对象。 |

发现实际使用的其他语言/DSL（如 TileLang）时按名称补充，注明目标平台和代码证据。FlashInfer、AITER、CANN 是库/后端；CUDA Graph、AclGraph 是执行机制，均不填作语言。

例如 `模型侧：Attention / DSA`（DeepSeek-V4.1，接通 FlashInfer）属于模型侧；`算子侧：Attention计算 / DSA、KDA`（CuTe DSL，NVIDIA CUDA）表示实际修改对应计算实现。已有 AMX GEMM 未改、只新增 GPTQ 权重重排时，可标 `算子侧：量化与转换 / 权重打包`，语言为 PyTorch组合（CPU），而非新增 C++ AMX kernel。
