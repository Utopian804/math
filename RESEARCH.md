# 研究选题与已有结果

截至 2026-12-02，论文选定了研究三开关问题时遇到的一个独立问题。要求每一对开关的四种设置都至少测试 λ 次，给定 N=4λ+2 次测试，并指定至少一个开关不平衡，最多能安排多少个开关？本项目证明对所有正整数 λ 都有上界 N+1，从任意 4λ+4 阶 Hadamard 阵删去两行一列，然后按固定次序每列改一个符号，便能取得精确值。这覆盖所有 1≤λ≤597 及更大范围的无穷多个参数。论文另刻画了能将所有普通列成对排列的最优设计。两开关的近极值问题有专业文献来源，列重量受限的一般问题见 Bulutoglu 等人 2021 年论文第 5.2 节。已有的通用能量估计可以配合秩限制导出上界；本稿给出直接证明、匹配构造及构造的结构限制。[英文稿](papers/balance-threshold.tex) · [原始问题所在页](https://www.ssca.org.in/media/1_19_1_2021_SA_Bulutoglu_D_Unbalanced_Revised_7sbIFrv.pdf#page=17)

调整选题的依据是两边的研究进展。三开关题已有可验证的局部排除，但无法把它们推广到全部候选解。两开关题已取得适用于所有指标的上界，并能证明无穷多个精确值，适合写成一篇专业短文。下文保留起始问题的资料和可继续使用的中间结果。

## 最初考察的三开关问题

每次给 21 个开关分别设 0 或 1，要求任意三个开关的八种联合状态都出现。公开文献和 12 月 1 日更新的构造表把最少次数限制在 18 或 19。19 次的上界可由 19 行 22 列的公开构造删一列得到。本项目已逐组复核。若找到 18 行的例子，下界与上界相等。反方向需要证明所有 18 行方案均不可能。[Hiess 与 Kampel](https://arxiv.org/html/2510.17596v1) · [固定版本的构造表](https://github.com/chrispbsmolen/ca-tools/blob/4f4425188feed0ca6ebdcfc53aa802a1a5859f99/table/ca_frame.csv)

Hiess 与 Kampel 在 17 行中结合列平衡性质、递归切片与分类，证明 17 到 20 个开关至少需要 18 行。18 行允许一列分成 8+10 或 9+9 两种情形，原先对 17 行的非存在证明不能直接推出 21 列结论。本项目同时尝试构造 18 行的例子和分类排除，优先寻找适用于一类阵列的定理。单一矩阵周围的搜索、格点计数的新表项都不足以单独满足本项目的论文目标。

## 根据

二阶二进制表的最大列数已有精确公式，接近最大值时的结构也有专门研究。使用这些结果时应核对行数及列数假设。[Choi、Kim 与 Oh](https://arxiv.org/abs/1111.0587)

历史构造将一张表的列成对重复，再用额外行区分同一对。我们研究反方向：如果 21 列的 18 行阵列存在，能保留多少对这样的列？详见 PROOF.md。另一条路线按某对列的一种状态出现的次数分类。严格程度和仍未覆盖的情形分别记录。正式写作以核查原创性、取得独立验证为前提。

## 订阅和发表

Epoch 的 68 道高难度 Erdős 题评测中，GPT-6.2 Astra 在每题最多 300 美元 API 用量和 72 小时的条件下解出 7 道。这种预算与个人订阅不能换算，成绩也不能用作本题的成功率。目前没有根据承诺升级后能解决此题。[OpenAI 系统卡，第 38–39 页](https://deploymentsafety.openai.com/gpt-6-2-astra-sol/gpt-6-2-astra-sol.pdf#page=40) · [Epoch 的评测方法](https://epoch.ai/benchmarks/frontiermath-erdos) · [Codex 额度说明](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan)

OpenAI 确实在 GitHub 公开过数学文稿、修订和形式化材料。这里按授权在私有仓库工作。将来论文可先公开为预印本，并在 GitHub 存放复现材料。arXiv 首次向相关类别投稿有背书要求，本身不进行期刊式同行评审，使用生成式 AI 应如实披露。[OpenAI 数学成果](https://openai.com/index/sharing-ai-progress-in-mathematics/) · [Ten Proofs](https://github.com/openai/ten-proofs) · [arXiv 投稿资格](https://info.arxiv.org/help/endorsement.html) · [arXiv 的性质](https://info.arxiv.org/about/index.html) · [AI 披露政策](https://info.arxiv.org/help/moderation/index.html)
