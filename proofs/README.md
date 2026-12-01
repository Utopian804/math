# Kernel checks for the automatic-balance argument

[HighIndex.lean](HighIndex.lean) checks the integer and finite-sum parts of the automatic-balance argument for binary arrays with pairwise coverage index L and N = 4L + 2 rows. It uses Lean's standard distribution. For a reproduction with elan installed, run the following from the repository root.

```sh
cd proofs
lean --version
lean HighIndex.lean
lean Pairing.lean
lean OrderedFlip.lean
```

The [toolchain file](lean-toolchain) pins Lean 4.8.0. The [verification record](lean-verification.txt) records the actual run, the hash of the UTF-8 source with LF newlines, and the hash of the Windows release archive used in that run. A successful invocation exits with code zero. It prints the axiom dependencies of the principal lemmas. These involve standard Lean axioms only. The file introduces no additional axioms or unproved declarations. [Lean 4.8.0 release](https://github.com/leanprover/lean4/releases/tag/v4.8.0)

## Scope of the checks

* The four cell counts imply the possible column weights and the stated column correlations, including the mixed case and both balanced cases.
* For an arbitrary finite integer matrix, `gram_mass_identity` shows that the total of its row Gram matrix equals the sum of squares of column sums. `gram_energy_identity` proves equality of the squared Frobenius norms of the two Gram matrices. Both proofs expand finite sums and exchange the order of summation.
* A sum of signs has the parity of its number of terms. Every even integer x satisfies x² ≥ −2x. The file sums this estimate over a finite off-diagonal list and derives the row-energy lower bound from its total.
* For N > 2 the quadratic form of the even-column block, with the extra constant column, has trivial integer kernel. The file verifies its decomposition into (N−2) times a sum of squares plus twice the square of a sum.
* `balance_from_gram_accounts` takes N ≥ 6, k=N+2, k=m+p, nonnegative column counts, the dimension inequality p+1 ≤ N, the off-diagonal parity and total, and the stated column energy. The kernel verifies that these imply p=0, where p counts unbalanced columns. No finite cutoff on N appears.
* The file also proves one sign identity in the skew Hadamard construction and the four-cell reconstruction for balanced pairs.

The paper supplies the remaining links. It identifies each list with the entries of the actual sign matrix, counts ordered column pairs in the two weight classes, and applies finite-dimensional linear algebra to turn independence of the even columns plus the constant column into p+1 ≤ N. The Lean file has separate proofs of the finite-sum identities and the arithmetic consequences, but does not yet connect them in a theorem quantified directly over every binary array. The reduction for k>N+2 by column restriction and the full skew Hadamard construction are also outside the scope of this file. The check does not establish priority or decide CAN(3,21,2).

The argument and the Lean source were examined within the Codex research session. External mathematical peer review remains separate.

[Pairing.lean](Pairing.lean) checks the arithmetic of the paired-block classification. A balanced column splits each block of an unbalanced column equally. A balanced pair has dot product congruent to its block length modulo four. Members of a group coinciding on the larger block have opposite signs at every position of the smaller block. The two cross-pair dot products force orthogonality on the larger block at odd index, and on the smaller block at even index. The file also checks that the prescribed mixed margins and the inner-product bound imply coverage. Its actual Lean output is in [pairing-verification.txt](pairing-verification.txt). The rank bound on the number of orthogonal columns and the assembly of the resulting Hadamard matrix remain in the written proof.

[OrderedFlip.lean](OrderedFlip.lean) checks the ordered changes of signs in the ordinary Hadamard construction. It defines the dot product on the first n rows, a change of sign at one row, and a search of these rows in their given order. From equal sums of two sign columns and old dot product −2, the kernel proves that a pivot-negative, column-positive row exists. It proves that the search returns the earliest such row, that changing it reduces sum two to zero, and that the dot product with the pivot becomes zero. Changing two columns at their respective first positions gives dot product −2 or +2, including when their positions coincide. A former zero dot product with an unchanged opposite-class sign column becomes ±2. See [ordered-flip-verification.txt](ordered-flip-verification.txt). The initialization from a Hadamard matrix, the cardinalities of its two column classes, and the final assembly of the array are established in the manuscript. This file starts from the sums and dot products after row deletion and normalization.
