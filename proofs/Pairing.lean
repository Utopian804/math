import Lean

namespace PairedBlocks

/-- Any balanced column has four exact counts with a low margin column. -/
theorem four_mixed_cells (L a b c d : Int)
    (hsize : a+b+c+d = 4*L+2) (hA : c+d = 2*L)
    (hbal : b+d = 2*L+1) (ha : L≤a) (hb : L≤b) (hc : L≤c) (hd : L≤d) :
    a=L+1 ∧ b=L+1 ∧ c=L ∧ d=L := by omega

/-- Two balanced sign columns of length h have dot product h modulo 4. -/
theorem balanced_dot_mod_four (h a b c d : Int)
    (hsize : h=a+b+c+d) (hb₁ : 2*(c+d)=h) (hb₂ : 2*(b+d)=h) :
    ∃ t : Int, a+d-b-c=h+4*t := by
  exact ⟨-b,by omega⟩

/-- If the two columns coincide on the larger block of length a+2,
    they must have zero equal-coordinate count on the smaller block.
    Thus their restrictions to the smaller block are negatives. -/
theorem same_large_forces_opposite (a agree disagree : Int)
    (hsize : agree+disagree=a) (hn : 0≤agree)
    (hpair : a+2+agree-disagree=2 ∨ a+2+agree-disagree= -2) :
    agree=0 := by omega

/-- The four cross-pairs between two groups put both u+w and u-w at ±2. -/
theorem two_pair_dots (u w : Int)
    (hplus : u+w=2 ∨ u+w= -2) (hminus : u-w=2 ∨ u-w= -2) :
    (u=0 ∧ (w=2 ∨ w= -2)) ∨ (w=0 ∧ (u=2 ∨ u= -2)) := by omega

/-- At odd index the larger-block columns are orthogonal. -/
theorem odd_index_pair (u w L t j : Int)
    (hL : L=2*j+1) (hu : u=2*L+4*t)
    (hplus : u+w=2 ∨ u+w= -2) (hminus : u-w=2 ∨ u-w= -2) :
    w=0 ∧ (u=2 ∨ u= -2) := by
  have h := two_pair_dots u w hplus hminus
  omega

/-- At even index the smaller-block columns are orthogonal. -/
theorem even_index_pair (u w L t j : Int)
    (hL : L=2*j) (hw : w=2*L+2+4*t)
    (hplus : u+w=2 ∨ u+w= -2) (hminus : u-w=2 ∨ u-w= -2) :
    u=0 ∧ (w=2 ∨ w= -2) := by
  have h := two_pair_dots u w hplus hminus
  omega

/-- A mixed pair of column sums zero and two has dot product divisible
    by four. An absolute bound of two forces all four coverage counts. -/
theorem mixed_maxdot_to_cover (L a b c d : Int)
    (hsize : a+b+c+d=4*L+2) (hA : c+d=2*L) (hbal : b+d=2*L+1)
    (hlo : -2≤a+d-b-c) (hhi : a+d-b-c≤2) :
    a=L+1 ∧ b=L+1 ∧ c=L ∧ d=L := by omega

#print axioms four_mixed_cells
#print axioms balanced_dot_mod_four
#print axioms same_large_forces_opposite
#print axioms odd_index_pair
#print axioms even_index_pair
#print axioms mixed_maxdot_to_cover
end PairedBlocks
