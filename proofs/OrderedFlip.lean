import Lean

namespace OrderedFlip

-- A column is indexed by natural row numbers. Only rows 0,...,n-1 are used.
abbrev Column := Nat → Int

def dot (x y : Column) : Nat → Int
  | 0 => 0
  | n+1 => dot x y n + x n * y n

def flip (x : Column) (r i : Nat) : Int := if i=r then -x i else x i

def Sign (z : Int) : Prop := z=1 ∨ z= -1

theorem dot_symmetric (x y : Column) (n : Nat) : dot x y n = dot y x n := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [dot,ih,Int.mul_comm (x n) (y n)]

private theorem later_flip (x y : Column) (n r : Nat) (h : n≤r) :
    dot (flip x r) y n = dot x y n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have h' : n≤r := by omega
    have hn : n≠r := by omega
    simp only [dot,ih h',flip,if_neg hn]

theorem flip_left (x y : Column) (n r : Nat) (h : r<n) :
    dot (flip x r) y n = dot x y n - 2*(x r*y r) := by
  induction n with
  | zero => omega
  | succ n ih =>
    by_cases heq : n=r
    · subst r
      simp only [dot,later_flip x y n n (Nat.le_refl n),flip,if_pos rfl,if_true,Int.neg_mul]
      omega
    · have h' : r<n := by omega
      simp only [dot,ih h',flip,if_neg heq]
      omega

theorem flip_right (x y : Column) (n r : Nat) (h : r<n) :
    dot x (flip y r) n = dot x y n - 2*(x r*y r) := by
  rw [dot_symmetric x (flip y r),flip_left y x n r h,dot_symmetric y x,Int.mul_comm (y r) (x r)]

theorem same_position (x y : Column) (n r : Nat) (h : r<n) :
    dot (flip x r) (flip y r) n = dot x y n := by
  rw [flip_left x (flip y r) n r h,flip_right x y n r h]
  simp only [flip,if_pos rfl,if_true,Int.mul_neg]
  omega

-- Return the first index that satisfies pred, scanning a growing row prefix.
def first (pred : Nat → Bool) : Nat → Option Nat
  | 0 => none
  | n+1 => match first pred n with
    | some r => some r
    | none => if pred n then some n else none

theorem first_none (pred : Nat → Bool) (n : Nat) (hn : first pred n=none) :
    ∀i, i<n → pred i=false := by
  induction n with
  | zero => intro i hi; omega
  | succ n ih =>
    intro i hi
    cases h : first pred n with
    | some r => simp [first,h] at hn
    | none =>
      cases hh : pred n with
      | true => simp [first,h,hh] at hn
      | false =>
        by_cases he : i=n
        · simpa [he] using hh
        · exact ih h i (by omega)

theorem first_spec (pred : Nat → Bool) (n r : Nat) (h : first pred n=some r) :
    r<n ∧ pred r=true ∧ ∀i, i<r → pred i=false := by
  induction n with
  | zero => simp [first] at h
  | succ n ih =>
    cases ht : first pred n with
    | some s =>
      have heq : s=r := by simpa [first,ht] using h
      subst s
      obtain ⟨hr,hy,hprev⟩ := ih ht
      exact ⟨by omega,hy,hprev⟩
    | none =>
      cases hh : pred n with
      | false => simp [first,ht,hh] at h
      | true =>
        have heq : n=r := by simpa [first,ht,hh] using h
        subst r
        exact ⟨by omega,hh,first_none pred n ht⟩

def eligible (pivot x : Column) (i : Nat) : Bool := decide (pivot i= -1 ∧ x i=1)

-- Pointwise, if the sign pair (-1,+1) is absent, then p*x=1-p+x.
private theorem missing_pair_identity (pivot x : Column) (n : Nat)
    (hp : ∀i, i<n → Sign (pivot i)) (hx : ∀i, i<n → Sign (x i))
    (hh : ∀i, i<n → eligible pivot x i=false) :
    dot pivot x n = (n:Int) - dot pivot (fun _ => 1) n + dot x (fun _ => 1) n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    have hn : n<n+1 := Nat.lt_succ_self n
    have hi := ih (fun i h => hp i (by omega)) (fun i h => hx i (by omega))
      (fun i h => hh i (by omega))
    have ha := hh n hn
    have hnprod : pivot n*x n = 1-pivot n+x n := by
      cases hp n hn with
      | inl a => cases hx n hn with
                 | inl b => rw [a,b]; decide
                 | inr b => rw [a,b]; decide
      | inr a => cases hx n hn with
                 | inl b => simp [eligible,a,b] at ha
                 | inr b => rw [a,b]; decide
    simp only [dot,Int.ofNat_succ,Int.mul_one]
    omega

theorem first_exists (pivot x : Column) (n : Nat)
    (hp : ∀i, i<n → Sign (pivot i)) (hx : ∀i, i<n → Sign (x i))
    (hsums : dot pivot (fun _ => 1) n = dot x (fun _ => 1) n)
    (hpair : dot pivot x n = -2) :
    ∃r, first (eligible pivot x) n=some r := by
  cases h : first (eligible pivot x) n with
  | some r => exact ⟨r,rfl⟩
  | none =>
    have hpairs := missing_pair_identity pivot x n hp hx (first_none _ _ h)
    omega

theorem two_ordered_flips (pivot x y : Column) (n r s : Nat)
    (hx : first (eligible pivot x) n = some r)
    (hy : first (eligible pivot y) n = some s)
    (hxsign : ∀i, i<n → Sign (x i)) (hysign : ∀i, i<n → Sign (y i))
    (hold : dot x y n = -2) :
    dot (flip x r) (flip y s) n = -2 ∨ dot (flip x r) (flip y s) n = 2 := by
  obtain ⟨hr,hex,hpreX⟩ := first_spec _ _ _ hx
  obtain ⟨hs,hey,hpreY⟩ := first_spec _ _ _ hy
  have hxe : pivot r= -1 ∧ x r=1 := by simpa [eligible] using hex
  have hye : pivot s= -1 ∧ y s=1 := by simpa [eligible] using hey
  by_cases he : r=s
  · subst s; rw [same_position x y n r hr,hold]; exact Or.inl rfl
  · rw [flip_left x (flip y s) n r hr,flip_right x y n s hs,hold]
    simp only [flip,if_neg he,hxe.2,hye.2,Int.one_mul,Int.mul_one]
    by_cases hlt : r<s
    · have hprev := hpreY r hlt
      have hyneg : y r≠1 := by simpa [eligible,hxe.1] using hprev
      have hy_r := hysign r hr
      have hx_s := hxsign s hs
      unfold Sign at *
      omega
    · have hprev := hpreX s (by omega)
      have hxneg : x s≠1 := by simpa [eligible,hye.1] using hprev
      have hy_r := hysign r hr
      have hx_s := hxsign s hs
      unfold Sign at *
      omega

theorem mixed_after (pivot x : Column) (n r : Nat)
    (h : first (eligible pivot x) n=some r) (old : dot pivot x n= -2) :
    dot pivot (flip x r) n=0 := by
  obtain ⟨hr,he,_⟩ := first_spec _ _ _ h
  have hz : pivot r= -1 ∧ x r=1 := by simpa [eligible] using he
  rw [flip_right pivot x n r hr,old,hz.1,hz.2]; decide

theorem changed_sum (pivot x : Column) (n r : Nat)
    (h : first (eligible pivot x) n=some r) (old : dot x (fun _ => 1) n = 2) :
    dot (flip x r) (fun _ => 1) n=0 := by
  obtain ⟨hr,he,_⟩ := first_spec _ _ _ h
  have hz : pivot r= -1 ∧ x r=1 := by simpa [eligible] using he
  rw [flip_left x _ n r hr,old,hz.2]; decide

theorem opposite_after (pivot x z : Column) (n r : Nat)
    (h : first (eligible pivot x) n=some r) (hsgn : ∀i, i<n → Sign (z i))
    (old : dot x z n=0) :
    dot (flip x r) z n=2 ∨ dot (flip x r) z n= -2 := by
  obtain ⟨hr,he,_⟩ := first_spec _ _ _ h
  have hz : pivot r= -1 ∧ x r=1 := by simpa [eligible] using he
  rw [flip_left x z n r hr,old,hz.2,Int.one_mul]
  cases hsgn r hr with
  | inl hp => rw [hp]; decide
  | inr hm => rw [hm]; decide

#print axioms same_position
#print axioms first_spec
#print axioms first_exists
#print axioms two_ordered_flips
#print axioms mixed_after
#print axioms changed_sum
#print axioms opposite_after
end OrderedFlip
