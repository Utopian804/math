# 26 次或 34 次试验，最多能安排多少个因素？

**26 次最多安排 27 个因素，34 次最多安排 35 个。** 每个因素只有两种设置，两种各用一半次数，还要求任意两个因素的相关程度都尽可能低。举例来说，在 26 次试验里，每个因素的两种设置各用 13 次，任意两个因素恰好在 12 次或 14 次试验中取相同的设置。

2019 年，Morales、Bulutoglu 和 Arasu 已知这两种规模分别能放下 27、35 个因素。他们在论文结尾留下了能否再放一个的问题。本预印本排除了多出的那一列。[2019 年作者接受稿，第 29 页](https://onlinelibrary.wiley.com/doi/am-pdf/10.1002/jcd.21658#page=29)

**这一步靠的是证明。** 我们从一张假想的 28 列试验表出发，利用前人已经证明的行与行之间的关系，推出一个只含三个未知数的二次式。只要这样的表存在，这个式子就必须用有理数取到 11 或 14。把分母清掉，再看除以 3 的余数，会发现分子和分母一定都有公因数 3，与最简表示矛盾。这个理由同时排除了所有 28 列的排法。

34 行用到另一条理由。假设能放下 36 列，列的几种可能形态会强迫其中 20 列对同一个平方和各贡献 100。另一方面，这个平方和的总数只有 1800。这个矛盾说明，多出的一列也放不下。

把行数写成 $n=4q-2$。论文给出了两条算术判据。随着考察的范围扩大，满足其中至少一条的参数 $q$ 所占的比例趋于 9/16。在这些行数上最多有 $n+1$ 列。结合文中的另外两种论证和已有构造，在 270 行以内，2019 年论文留下的 31 个行数由此有了确切答案。对于 $n=2^m-2$ 且 $m\ge4$，最大列数一律是 $n+1$。完整猜想仍有未解决的情形，例如 38 行。

[英文论文 PDF](https://raw.githubusercontent.com/Utopian804/math/0d56ad36ab00b317b2ffc3babaa221e3f32ce198/papers/arithmetic-width/paper.pdf) · [LaTeX 原稿](paper.tex) · [26 行试验表](design-26.txt) · [34 行试验表](design-34.txt) · [核验程序](verify.py)

## Reproduction

The preprint is *An arithmetic obstruction to maximal two-level supersaturated designs*. The sign certificate has one experimental run per line and one factor per column. Each character is `+` or `-`.

Run `python verify.py` in this directory with Python 3.8 or later. It needs only the standard library. It reconstructs both certificates, checks all 351 and 595 pairs of columns, checks the congruences and counts used at 26 and 34 runs, tests the projection formula on a 10-run example, and prints the finite list of 31 run sizes. The proof for arbitrary dimensions is in the paper.

**研究说明。** 项目发起人提出研究目标并要求公开成果。Codex 推导证明、写作并做有限核验，另一名 Codex 助手独立复算并查找先例。目前公开的是预印本，尚未经同行评审。
