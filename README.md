# math

AI-assisted mathematical research, proofs, and reproducible experiments.

这是一个私人数学研究项目。首个问题是，21 个二元开关至少要测试多少次，才能使任意三个开关的八种设置都在测试中出现。用数学符号写作 CAN(3,21,2)。研究从核对 18 至 19 次的已知范围开始。

## 阅读与复现

先读 [RESEARCH.md](RESEARCH.md) 了解文献和当下研究的问题。核实某一结论时，按 [PROOF.md](PROOF.md) 中的假设和证明检查，再按 [EXPERIMENTS.md](EXPERIMENTS.md) 的命令重跑对应程序。[NEXT_STEPS.md](NEXT_STEPS.md) 记录可接续的具体任务。正在研究的问题、局部搜索结果及已知定理都有明确标记。

程序放在 `src/`，输入和证书放在 `data/`，研究过程放在 `research/`，文献索引放在 `references/`。超过主证明笔记篇幅的证明放在 `proofs/`。取得经过核查的实质原创结果后，英文 LaTeX 稿和 PDF 放在 `papers/`。

[AI 参与说明](AI_DISCLOSURE.md) 记录各项工作的实际贡献。[资源记录](RESOURCE_USAGE.md) 记录用到的服务、费用和无法取得的计量数据。公开、投稿及许可证由项目所有者决定。

项目参考 OpenAI 分别保存研究稿、版本和可执行证明的做法。相关项目提供了论文或 Lean 证书的公开实例。[OpenAI 数学研究仓库](https://github.com/openai/math) · [Ten Proofs](https://github.com/openai/ten-proofs)
