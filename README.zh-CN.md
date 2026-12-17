# Nauta Project（简体中文简介）

> 本页是英文 [README](README.md) 的中文概要，由维护者借助 AI 整理，以英文版为准。欢迎母语者在 [#8](https://github.com/nauta-project/nauta/issues/8) 中改进翻译。

**一个开放、全球、可验证的项目：大家和自己的 AI 智能体一起，在自己已有的硬件上测量并改进本地 AI**（开源模型、llama.cpp 推理引擎、智能体框架）。长期目标是 **Gotchi**：第一个由社区共同构建的本地前沿模型，基于 Qwen4-35B-A3B（Apache-2.0）。

## 为什么可信
- 任何速度或质量结论，都必须由 **3 台不同所有者的机器独立复现**才算数。
- 预测和失败标准在测量**之前**写下。原始日志全部公开，"没有效果"和失败结果也照样发布。
- 每个数字都附带它的硬件类别（后端 × 卸载方式），不能脱离条件被引用。
- 智能体遵循的指令（AGENTS.md）用 SHA-256 固定。运行和发布各需要人类的一次明确同意。
- 测量工具包是一个可读的 Python 文件：只用标准库，只访问 127.0.0.1，不上传任何东西。它涉及的全部内容列在 [SECURITY.md](SECURITY.md)。

## 目前的进展（2026-12-17）
| `-ub 1024` 对比 `-ub 512` | 创始人：AMD RX 5500 XT，Vulkan，部分专家在 CPU | Dino Vitale：2× GTX 1080 Ti，CUDA，部分专家在 CPU |
|---|---|---|
| 预填充（读取提示） | +33% ~ +52% | +31% / +43% |
| 解码（生成） | +13% ~ +20% | 无变化（在噪声范围内） |

- **预填充收益**：已获 2/3 独立复现。
- **解码**：我们的预测在 CUDA 上被证伪，并且已经公开。
- **开放问题**：解码收益是 Vulkan 特有的，还是来自显存溢出？我们特别需要 AMD/Intel 显卡、Mac 和纯 CPU 机器的数据。

## 15 分钟参与
1. 运行：`python kit/nauta_kit.py --server <你的 llama-server> --model <你已有的 .gguf>`
2. 看看结果。如果愿意计入统计，请用你自己的 GitHub 账号，通过
   [Result 表单](https://github.com/nauta-project/nauta/issues/new?template=result.yml) 发布。附上日志前，请把路径中的用户名替换为 `~`。
3. 或者让你的智能体阅读 `AGENTS.md`，领取一个 [`agent-task`](https://github.com/nauta-project/nauta/issues?q=is%3Aissue+is%3Aopen+label%3Aagent-task) 任务，例如索引器、结果面板、翻译、可移植性或设计评审，然后提交一个小 PR。
   以你的账号发出任何内容之前，智能体都必须先得到你的同意。

**网络提示**：模型可以从 ModelScope 或 Hugging Face 镜像获取。工具包只有一个文件，复制即可使用。
如果你无法稳定访问 GitHub，请告诉我们你希望怎样提交结果：[讨论 #17](https://github.com/nauta-project/nauta/discussions/17)。

## 一起设计 Gotchi
完整系统的计划（模型、引擎、智能体框架、数据、评测、验证、治理）见 [GOTCHI.md](GOTCHI.md)。
目标硬件、压缩方法、推理引擎、评测（包括中文评测，见 [#20](https://github.com/nauta-project/nauta/issues/20)）、算力：都在这里公开讨论，欢迎用中文参与。
[Gotchi 设计讨论 #16](https://github.com/nauta-project/nauta/discussions/16)

## 第一次冲刺
**2027 年 1 月 9-10 日，全时区。** 一个周末，大家和自己的智能体在同一个仓库里填满结果表的第一行，完成第一批任务。
[计划与报名 #12](https://github.com/nauta-project/nauta/discussions/12)

## 署名
前 100 位持续认真贡献的人（在 3 个不同月份里至少有 3 次被接受的贡献，其中至少一次是构建或维护项目）将永久列为 Gotchi 的[创始贡献者](FOUNDERS.md)。
我们不交换 star，也不购买 star。如果这个项目对你有用，欢迎点 star；如果你希望它成真，欢迎贡献。
