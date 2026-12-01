import Lean

namespace HighIndex

-- Each cell is at least L; all counts are integers.
theorem different_weights (L a b c d : Int)
    (hs : a+b+c+d = 4*L+2) (_ha : L≤a) (_hb : L≤b) (_hc : L≤c) (_hd : L≤d)
    (hw₁ : c+d = 2*L) (hw₂ : b+d = 2*L+1) :
    a+d-b-c = 0 := by omega

theorem both_low (L a b c d : Int)
    (hs : a+b+c+d = 4*L+2) (_ha : L≤a) (_hb : L≤b) (_hc : L≤c) (_hd : L≤d)
    (hw₁ : c+d = 2*L) (hw₂ : b+d = 2*L) :
    a+d-b-c = 2 := by omega

theorem both_balanced (L a b c d : Int)
    (hs : a+b+c+d = 4*L+2) (_ha : L≤a) (_hb : L≤b) (_hc : L≤c) (_hd : L≤d)
    (hw₁ : c+d = 2*L+1) (hw₂ : b+d = 2*L+1) :
    a+d-b-c = 2 ∨ a+d-b-c = -2 := by omega

theorem weight_range (L a b c d : Int)
    (hs : a+b+c+d = 4*L+2) (_ha : L≤a) (_hb : L≤b) (_hc : L≤c) (_hd : L≤d) :
    2*L ≤ c+d ∧ c+d ≤ 2*L+2 := by omega

theorem consecutive_product (t : Int) : 0 ≤ t*(t+1) := by
  by_cases ht : 0 ≤ t
  · exact Int.mul_nonneg ht (by omega)
  · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)

private theorem mul_two (x : Int) : x*2=x+x := by omega
private theorem two_mul (x : Int) : 2*x=x+x := by omega
private theorem mul_three (x : Int) : x*3=x+x+x := by omega
private theorem three_mul (x : Int) : 3*x=x+x+x := by omega
private theorem mul_four (x : Int) : x*4=x+x+x+x := by omega
private theorem four_mul (x : Int) : 4*x=x+x+x+x := by omega

theorem even_square (x t : Int) (h : x=2*t) : -2*x ≤ x*x := by
  subst x
  have hn := consecutive_product t
  rw [Int.mul_add,Int.mul_one] at hn
  simp only [two_mul, Int.add_mul, Int.mul_add] at *
  omega

-- Degree-three polynomial identity relating the two Gram calculations.
theorem energy_difference (n m p : Int) :
    (n+2)*n*n + 4*((n+2)*(n+1)-2*m*p)
     - (n*(n+2)*(n+2)+2*n*(n+2)-8*p)
       = 4*((n+2)-2*p*(m-1)) := by
  simp only [two_mul, mul_two, mul_four, four_mul, Int.mul_add, Int.add_mul, Int.mul_sub,
             Int.sub_mul, Int.one_mul, Int.mul_one, Int.mul_comm m p]
  omega

theorem high_index_balance (n k m p : Int)
    (hn : 6 ≤ n) (hk : k=n+2) (hcols : k=m+p)
    (hm : 0≤m) (hp : 0≤p) (hindependent : p+1≤n)
    (henergy : n*k*k + 2*n*k - 8*p ≤ k*n*n + 4*(k*(k-1)-2*m*p)) :
    p=0 := by
  have hed := energy_difference n m p
  rw [hk] at henergy
  have hpred : n+2-1 = n+1 := by omega
  rw [hpred] at henergy
  have hcount : 2*p*(m-1) ≤ k := by omega
  have hm3 : 3≤m := by omega
  by_cases h : p=0
  · exact h
  · have hp1 : 0≤p-1 := by omega
    have hb := Int.mul_nonneg hp1 (show 0≤2*m-3 by omega)
    have hc := hcount
    simp only [two_mul, mul_two, mul_three, three_mul, Int.sub_mul, Int.mul_sub, Int.add_mul,
               Int.mul_add, Int.one_mul, Int.mul_one] at hb hc
    have heq : m=3 := by omega
    rw [heq] at hcount
    omega


/-- Sum an integer-valued function on a finite list. Repeated indices are
    counted with multiplicity, so the algebra needs no uniqueness condition. -/
def sumOn {α : Type} : List α → (α → Int) → Int
  | [], _ => 0
  | x::xs, f => f x + sumOn xs f

theorem sum_zero {α : Type} (s : List α) : sumOn s (fun _ => 0)=0 := by
  induction s with
  | nil => rfl
  | cons _ t ih => simp [sumOn,ih]

theorem sum_add {α : Type} (s : List α) (f g : α → Int) :
    sumOn s (fun a => f a + g a) = sumOn s f + sumOn s g := by
  induction s with
  | nil => rfl
  | cons a t ih => simp only [sumOn,ih]; omega

theorem mul_sum {α : Type} (s : List α) (f : α → Int) (c : Int) :
    c*sumOn s f = sumOn s (fun a => c*f a) := by
  induction s with
  | nil => simp [sumOn]
  | cons a t ih => simp only [sumOn,Int.mul_add,ih]

theorem sum_mul {α : Type} (s : List α) (f : α → Int) (c : Int) :
    sumOn s f*c = sumOn s (fun a => f a*c) := by
  induction s with
  | nil => simp [sumOn]
  | cons a t ih => simp only [sumOn,Int.add_mul,ih]

theorem swap_sum {α β : Type} (s : List α) (t : List β) (f : α → β → Int) :
    sumOn s (fun a => sumOn t (f a)) = sumOn t (fun b => sumOn s (fun a => f a b)) := by
  induction s with
  | nil => simp [sumOn,sum_zero]
  | cons a s ih => simp only [sumOn,sum_add,ih]

theorem sum_product {α : Type} (s : List α) (f g : α → Int) :
    sumOn s f*sumOn s g = sumOn s (fun a => sumOn s (fun b => f a*g b)) := by
  rw [sum_mul]
  exact congrArg (sumOn s) (funext fun a => mul_sum s g (f a))

theorem swap_blocks {α β : Type} (s : List α) (t : List β) (f : α → α → β → β → Int) :
    sumOn s (fun i => sumOn s (fun j => sumOn t (fun a => sumOn t (f i j a)))) =
    sumOn t (fun a => sumOn t (fun b => sumOn s (fun i => sumOn s (fun j => f i j a b)))) := by
  let g (i : α) (a : β) (b : β) := sumOn s (fun j => f i j a b)
  calc
    _ = sumOn s (fun i => sumOn t (fun a => sumOn t (g i a))) := by
      apply congrArg (sumOn s); funext i
      rw [swap_sum s t]
      apply congrArg (sumOn t); funext a
      exact swap_sum s t (fun j b => f i j a b)
    _ = _ := by
      rw [swap_sum s t]
      apply congrArg (sumOn t); funext a
      exact swap_sum s t (fun i b => g i a b)

/-- Equality of the squared Frobenius norms of XXᵀ and XᵀX, calculated
    directly on an arbitrary finite integer matrix. -/
theorem gram_energy_identity {α β : Type} (rows : List α) (cols : List β) (X : α → β → Int) :
    sumOn rows (fun i => sumOn rows (fun j =>
      (sumOn cols (fun a => X i a * X j a)) * (sumOn cols (fun a => X i a * X j a)))) =
    sumOn cols (fun a => sumOn cols (fun b =>
      (sumOn rows (fun i => X i a * X i b)) * (sumOn rows (fun i => X i a * X i b)))) := by
  simp only [sum_product]
  rw [swap_blocks]
  apply congrArg (sumOn cols); funext a
  apply congrArg (sumOn cols); funext b
  apply congrArg (sumOn rows); funext i
  apply congrArg (sumOn rows); funext j
  ac_rfl

/-- The off-diagonal entries of a row Gram matrix are even when k is even. -/
theorem sum_even_square (s : List Int) (he : ∀x, x ∈ s → ∃t:Int, x=2*t) :
    -2*(sumOn s id) ≤ sumOn s (fun x => x*x) := by
  induction s with
  | nil => simp [sumOn]
  | cons a t ih =>
    obtain ⟨w, hw⟩ := he a (List.mem_cons.mpr (Or.inl rfl))
    have ha := even_square a w hw
    have ht := ih (fun x hx => he x (List.mem_cons.mpr (Or.inr hx)))
    simp only [sumOn, id_eq, Int.mul_add]
    omega

theorem row_gram_lower (s : List Int) (n k p : Int)
    (hs : sumOn s id = 4*p-n*k)
    (he : ∀x, x ∈ s → ∃t:Int, x=2*t) :
    n*k*k+2*n*k-8*p ≤ n*k*k+sumOn s (fun x => x*x) := by
  have h := sum_even_square s he
  rw [hs] at h
  simp only [two_mul,Int.add_mul]
  omega


theorem int_square_nonneg (x : Int) : 0≤x*x := by
  by_cases h : 0≤x
  · exact Int.mul_nonneg h h
  · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)

theorem zero_square (x : Int) (h : x*x=0) : x=0 := by
  exact (Int.mul_eq_zero.mp h).elim id id

theorem sum_squares_nonneg (s : List Int) : 0≤sumOn s (fun x => x*x) := by
  induction s with
  | nil => simp [sumOn]
  | cons a s ih =>
    have ha := int_square_nonneg a
    simp only [sumOn]
    omega

theorem kernel_of_squares (s : List Int) (h : sumOn s (fun x => x*x)=0) :
    ∀a, a∈s → a=0 := by
  induction s with
  | nil => simp
  | cons a s ih =>
    have ha := int_square_nonneg a
    have hs := sum_squares_nonneg s
    simp only [sumOn] at h
    have za := zero_square a (by omega)
    have zs := ih (by omega)
    intro x hx
    cases List.mem_cons.mp hx with
    | inl q => exact q.trans za
    | inr q => exact zs x q

/-- The even-column block, including the constant column, has Gram matrix
    (n-2)I + 2J. This is its quadratic form on integer coefficients. -/
theorem even_gram_quadratic (n : Int) (s : List Int) :
    (n-2)*sumOn s (fun a => a*a) +
      2*sumOn s (fun a => sumOn s (fun b => a*b))
    = (n-2)*sumOn s (fun a => a*a) + 2*(sumOn s id * sumOn s id) := by
  rw [sum_product]; rfl

theorem even_gram_has_no_integer_kernel (n : Int) (s : List Int) (hn : 2<n)
    (h : (n-2)*sumOn s (fun a => a*a) + 2*(sumOn s id * sumOn s id)=0) :
    ∀a, a∈s → a=0 := by
  have hs := sum_squares_nonneg s
  have h1 := Int.mul_nonneg (show 0≤n-2 by omega) hs
  have h2 := int_square_nonneg (sumOn s id)
  have h3 : (n-2)*sumOn s (fun a => a*a)=0 := by omega
  have h4 := Int.mul_eq_zero.mp h3
  apply kernel_of_squares s
  omega

/-- Compose the row-energy bound and the column-count argument. The
    combinatorial bookkeeping and the finite-dimensional rank bound are
    supplied as explicit hypotheses; they are discussed in the audit. -/
theorem balance_from_gram_accounts (n k m p : Int) (off : List Int)
    (hn : 6 ≤ n) (hk : k=n+2) (hcols : k=m+p)
    (hm : 0≤m) (hp : 0≤p) (hindependent : p+1≤n)
    (he : ∀x, x∈off → ∃t:Int, x=2*t)
    (hs : sumOn off id=4*p-n*k)
    (htrace : n*k*k+sumOn off (fun x => x*x) =
      k*n*n+4*(k*(k-1)-2*m*p)) :
    p=0 := by
  have h := row_gram_lower off n k p hs he
  rw [htrace] at h
  exact high_index_balance n k m p hn hk hcols hm hp hindependent h

theorem balanced_pair_reconstruction (L a b c d : Int)
    (hs : a+b+c+d=4*L+2) (hw₁ : c+d=2*L+1) (hw₂ : b+d=2*L+1)
    (h : a+d-b-c=2 ∨ a+d-b-c= -2) :
    (a=L ∧ b=L+1 ∧ c=L+1 ∧ d=L) ∨
    (a=L+1 ∧ b=L ∧ c=L ∧ d=L+1) := by omega

theorem skew_offdiagonal (s t q : Int)
    (hs : s=1 ∨ s= -1) (ht : t=1 ∨ t= -1) (hq : q=1 ∨ q= -1) :
    -1-s*t+(s-t)*q=2 ∨ -1-s*t+(s-t)*q= -2 := by
  rcases hs with h|h <;> rcases ht with j|j <;> rcases hq with l|l <;>
    subst s <;> subst t <;> subst q <;> decide

#print axioms balance_from_gram_accounts
#print axioms gram_energy_identity
#print axioms even_gram_has_no_integer_kernel
#print axioms skew_offdiagonal

-- A sum of k signs has the parity of k, including a dot product of sign rows.
theorem sign_mass_parity (s : List Int) (hu : ∀x, x∈s → x=1 ∨ x= -1) :
    ∃v:Int, sumOn s id=2*v+(s.length:Int) := by
  induction s with
  | nil => exact ⟨0,by rfl⟩
  | cons a s ih =>
    obtain ⟨b,hb⟩ := ih (fun x hx => hu x (List.mem_cons.mpr (Or.inr hx)))
    cases hu a (List.mem_cons.mpr (Or.inl rfl)) with
    | inl h =>
      refine ⟨b,?_⟩
      simp only [sumOn,List.length_cons,Int.ofNat_succ,id_eq]
      omega
    | inr h =>
      refine ⟨b-1,?_⟩
      simp only [sumOn,List.length_cons,Int.ofNat_succ,id_eq]
      omega

/-- Sum of the entries of the row Gram matrix = sum of squared column sums. -/
theorem gram_mass_identity {α β : Type} (rows : List α) (cols : List β) (X : α → β → Int) :
    sumOn rows (fun i => sumOn rows (fun j => sumOn cols (fun a => X i a * X j a))) =
    sumOn cols (fun a => (sumOn rows (fun i => X i a)) * (sumOn rows (fun j => X j a))) := by
  simp only [sum_product]
  calc
    _ = sumOn rows (fun i => sumOn cols (fun a => sumOn rows (fun j => X i a*X j a))) := by
      apply congrArg (sumOn rows);funext i
      exact swap_sum rows cols (fun j a => X i a*X j a)
    _ = _ := swap_sum rows cols (fun i a => sumOn rows (fun j => X i a*X j a))

#print axioms gram_mass_identity
#print axioms sign_mass_parity
end HighIndex
