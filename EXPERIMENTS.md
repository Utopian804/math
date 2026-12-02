# 实验记录

## 普通 Hadamard 阵到精确最优表

为比较 2019 年的斜型条件，另取[公开的 356 阶普通矩阵](https://www.math74.com/Hadamard/00/Hadamard_0356.png)。下载后运行 `python src/check_shift_equivalence.py Hadamard_0356.png`（需要 Pillow）。程序逐项确认图中每个 2×2 色块颜色一致，再用原构造核对输入正交性。它从集合定义直接执行经典移位，将结果与符号算法逐列比较。两张 354×355 表逐位相同，176 个区组换了点。混合表全部列对满足指标 88。再补一个点后，62,835 对平衡列中，41,713 对的交集有 88 个点，21,122 对的交集有 89 个点。原始 PNG 的 SHA-256 为 `b2478a8f6748c6a24886e07a777d2abd095148ddd8960345af3b5a2612afb6da`。

在根目录运行 `python src/ordered_hadamard.py --order 28` 就能从 28 阶母阵得到 26×27 的最优表。程序先比较母阵所有行对，再在生成的二元表中逐对计算四种设置的次数。内置的简单构造支持部分阶数，其他普通 Hadamard 阵可用 `--input` 读入方形的 +1/−1 文本矩阵。

另用 Egan 等人公开的矩阵实际重放了 668、2392 两阶。原始 PNG 是一像素一个数、仅含两色的矩阵数据。下载到临时目录，安装 Pillow 后运行 `python src/ordered_hadamard.py --image Hadamard_2392.png`。两个输入的 SHA-256 如下，外部原始文件未随项目上传。[作者的矩阵库](https://www.math74.com/Hadamard/) · [核验记录](data/ordered_archive_checks.txt)

| 公开输入 | SHA-256 | 本地产生并核查的最优表 |
|---|---|---|
| [668 阶](https://www.math74.com/Hadamard/00/Hadamard_0668.png) | `6c4336d108c6ba4a553d5449855b419fae9ee5d4aad4882a98aa8a6d35fcf0a8` | λ=166，666 行、667 列 |
| [2392 阶](https://www.math74.com/Hadamard/02/Hadamard_2392.png) | `edf97aa1a1499500a47a706719396c13d5ed0d68b061c30521ffcffd3293be7e` | λ=597，2390 行、2391 列 |

**早期的独立构造。** `python src/even_index_six.py` 固定一个特殊列和 14 个平衡列，枚举与它们相容的 880 个候选，在 164,224 条兼容边中找到 12 个能一同加入的列。由此得到与普通 Hadamard 构造相独立的 26×27 证书。`data/even_index_eight_35.txt` 是另一份按二次特征母阵搜索得到的 34×35 证书。直接检查这些表，无须再执行搜索。另一个在保留所有原有列时已无法加列、却比真正上限少两列的无穷族，以及候选列在偶数指标下的限制，详见[正构造](research/even-constructions.md)和[偶数指标的证明](research/even-rigidity.md)。

## 其余构造、证书与论文排版

在项目根目录运行以下命令。前三项仅用 Python 3.10 及以上版本的标准库，复测使用 3.12。第一条读取保存的六份矩阵，直接统计每一对列的四种情况，并检查恰好有一列不平衡。第二条用代数构造生成新的阵列，参数是斜 Hadamard 矩阵的阶。一般定理由论文中的证明给出。

```sh
python src/check_balance_witnesses.py
python src/column_skew_family.py 32
python src/column_rank_profile.py 16
tectonic papers/balance-threshold.tex
```

六个证书的输出在 [data/balance_witness_check.txt](data/balance_witness_check.txt)。构造已测试阶数 4、8、16、32、64、128。32 阶给出 λ=15 的 62×63 表。第三条命令用精确分数运算核对两类 30×31 平衡表：秩都为 29，前者删去任意列秩均不变，后者有且仅有一列删去后秩下降。Lean 4.8.0 的命令和具体核验范围见 [proofs/README.md](proofs/README.md)。Tectonic 0.17.0 生成英文 PDF，第一次运行可能需要联网取得 TeX 排版文件。

运行 `python src/column_count_check.py` 还可完整计算 14×15 的一个固定配对族。它尝试全部 5,040 种匹配，根据行、列置换和列翻转去重，两种独立的计数方法都得到 5 种。这是该固定族中的数量。

低阶矩阵的发现过程和种子见[两列切分笔记](research/column-structure.md)。三阶问题另有[重复列与对称性实验](research/paired-and-symmetry.md)和[局部搜索](research/constructive-search.md)，其中每项结果都以所搜索的范围为限。

## 扩展公开的 18 行 20 列表

原数据由 Christopher Smolen 的 ca-tools 项目提供，基于 Chateauneuf–Kreher 构造，检验的两个文件为 18×20、19×22。表数据按 CC BY 4.0 使用，来源、方法及原作者列于[原始记录](https://github.com/chrispbsmolen/ca-tools/tree/4f4425188feed0ca6ebdcfc53aa802a1a5859f99/table/arrays)与[数据授权](https://github.com/chrispbsmolen/ca-tools/blob/main/LICENSE-DATA)。

Windows、Python 3.12、NumPy。项目根目录执行 `python src/seed_extension.py data`。实测输出见 data/seed_extension.txt。程序先独立遍历公开 18×20 的 1,140 组列和 19×21 的 1,330 组列，每组均出现 8 种状态。两份原始输入的 SHA-256 在输出中。

固定原表的 20、19、18、17 或 16 列，对应检查 1、20、190、1140、4845 个子表。新列与其反码等价，因此遍历首项为零的全部 131,072 个候选。对于每一对固定列，每个交集必须被新列分为非空的两边。递归添加多列时，另查含两列或三列新列的三列组。无一固定子表能补足 21 列。这是关于指定矩阵的穷举，其他矩阵仍有可能。

## 十二行七列的分类

执行 `python src/paired_cores.py data/paired_cores.json`，需要 igraph 1.0.0。只枚举平衡列，首行固定为 0（等价于逐列取反），允许行置换和列的带符号置换。递归添加列，要求所有已有三元组均被覆盖、已有列对交集大小在 2 至 4 之间，这是每个可扩展者的必要条件。图顶点分为行和文字两色，每个变量的两个文字相连，每行连到该变量对应的一个文字，因此图同构恰好代表允许的等价变换。按宽度 1 至 7 的等价类数依次为 1、2、3、8、8、9、2。两种七列核心可单独加入的第八个平衡列（取反算一种）分别只有 1、4 个。PROOF.md 提供不依赖这一程序的七对排除论证。
