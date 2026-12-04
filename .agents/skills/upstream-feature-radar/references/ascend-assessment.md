# vLLM-Ascend 适用性评估

## 评估基线

优先使用用户提供的 SHA/tag、配套 vLLM 和芯片、CANN、PyTorch、torch_npu。缺少用户环境时，按报告时区计算下一个自然日的零点，取 vLLM-Ascend 官方仓库 `main` 第一父链上严格早于该时刻的最后一个提交。查询 GitHub 或已获取足够深度的官方 Git 历史，复核提交时间和第一父链。多日补跑逐日定位。

读取目标快照内的 `.github/vllm-main-verified.commit` 确定 CI 验证的配套 vLLM SHA，核对该快照的 requirements 和官方构建文件。缺少 CI 固定提交时，查找同一快照中有据可查的固定版本并注明来源。仍无法确定时记录为未知。报告区分默认构建镜像与用户实际环境，为源码、文档和测试使用固定 SHA 链接。参考 [官方版本策略](https://docs.vllm.ai/projects/ascend/en/latest/community/versioning_policy.html)。

## 两条分析路径

- **vLLM PR**：确认合入 commit 或等价 backport 在配套 vLLM 中是否存在，必要时检查 ancestry；查明目标插件是否替换模型、worker、attention、量化、通信或图执行路径。上层 Python/Rust 引入的接口也需要核对其启动路径和目标后端对接情况。
- **SGLang PR**：先寻找 Ascend 是否已有等价能力，再将核心语义映射到 vLLM/vLLM-Ascend 模块。SGLang NPU 代码可以证明算子或方案在其特定环境有依据；仍需验证调用协议、数据布局、存储生命周期、模型变体、芯片范围和许可等实际差异。Diffusion 需要单独确认 vLLM-Ascend 基线是否承载该管线。
- **设备实现**：追到调度、attention、算子注册、量化格式、图捕获和通信路径。CUDA/ROCm/XPU/MLU 专用实现若需对应 NPU 实现，指出具体缺口。发现同名能力时，核对用途、输入与硬件范围是否等价。

## 结论

支持状态使用「已支持」「部分支持」「未发现支持」「无法确认」。已支持和部分支持须有目标基线的直接证据；未发现支持要描述查证范围或具体限制。接入判断使用「已有等价能力」「随上游版本接入」「小范围适配」「较大改造」「目标基线不可用」「证据不足」。成本建议以实际改造点为依据。

验证程度使用「静态分析」「已有测试证据」「目标环境实测」。上游的 GPU CI 或 SGLang NPU 实测可作为可行性线索，不能标成目标环境实测。每项记录依赖、阻塞或未知项、关键证据和一个最小验证动作。
