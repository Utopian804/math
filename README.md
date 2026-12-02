# math

AI-assisted mathematical research, proofs, and reproducible experiments.

## 26 行和 34 行的最大列数

新预印本证明，在每列正负号一样多、每两列的相关程度都尽可能低的条件下，26 行最多放 27 列，34 行最多放 35 列。论文还给出了无穷多个行数的上界和精确值。该稿尚未经同行评审。[论文 PDF](https://raw.githubusercontent.com/Utopian804/math/0d56ad36ab00b317b2ffc3babaa221e3f32ce198/papers/arithmetic-width/paper.pdf) · [中文说明与核验材料](papers/arithmetic-width/README.md)

## 两个开关的覆盖问题

这份私稿研究如何安排一组二元开关，使任意两个开关的四种设置都至少测试 λ 次。若一共有 N=4λ+2 轮，且至少一个开关开与关的次数不同，我们证明开关数至多为 N+1，并给出一个直接达到上限的办法，适用于每个有 4λ+4 阶 Hadamard 矩阵的指标。这给出了从 1 到 597 每一个 λ 的精确答案，以及更大范围的无穷多个精确值。论文还说明哪些参数容许一种成对的最优安排，并证明在 254 轮的例子中至少有 10 的 108 次方种本质不同的最优安排。起初考察的三开关问题 CAN(3,21,2) 仍在 18 和 19 之间。

## 阅读与复现

[逐项原创性复核](research/independent-priority-audit.md)解释哪些结论已有、哪些定理值得送审。[2019 年文献核对](references/morales-2019.md)按 31 页作者接收稿给出定理编号、页码和两个公开猜想的进展。

先看[中文研究说明](papers/中文研究说明.md)、[英文论文 PDF](papers/balance-threshold.pdf)或 [LaTeX 源稿](papers/balance-threshold.tex)。[内部审查](research/higher-index-review.md)记录了对证明与原创性的核查。[研究背景](RESEARCH.md)、[证明索引](PROOF.md)、[复现方法](EXPERIMENTS.md)和[后续问题](NEXT_STEPS.md)供继续研究时使用。

在项目根目录运行 `python src/check_balance_witnesses.py` 可独立检查六个小例子的所有开关对。运行 `python src/ordered_hadamard.py --order 28` 可直接生成指标 6 的最优表；运行 `python src/column_skew_family.py 32` 可从公式生成并检查 62 轮、63 个开关的例子。两条命令只需 Python 3.10 或更新版本。部分推导还可以用 [Lean 4](proofs/README.md) 重跑。

[AI 参与说明](AI_DISCLOSURE.md) 记录各项工作的实际贡献。[资源记录](RESOURCE_USAGE.md) 记录用到的服务、费用和无法取得的计量数据。公开、投稿及许可证由项目所有者决定。

项目参考 OpenAI 分别保存研究稿、版本和可执行证明的做法。相关项目提供了论文或 Lean 证书的公开实例。[OpenAI 数学研究仓库](https://github.com/openai/math) · [Ten Proofs](https://github.com/openai/ten-proofs)
