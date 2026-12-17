import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import CT.Basic

/-!
# The bound

`theorem.hold.budget`: a hold kept within a budget of writes has its rate within the budget, and rate is monotone
under refinement. A course has `n` steps; a write answers a crossing; the budget allows at most `B` writes a step,
`B` at least zero, which the display assumes of a budget. Appendix A's proof: a kept hold receives at least
`|cross(ι)|` writes over the span (`card_crossings_le_sum_writes`), and within the budget at most `Bn`, so
`rate(ι) ≤ B`; and a step that stays in a block of `ι` stays in the block of `ι′` holding it, so a step that crosses
`ι′` crosses `ι` (`crossings_subset_of_le`). Taken the other way, a hold at rate zero is never crossed
(`crossings_eq_empty_of_rate_eq_zero`), which `theorem.hold.free` and `theorem.carrier.ledger` use.
-/

namespace CT

variable {X : Type*}

/-- A hold is kept over a course by a count of writes at each step when every crossing is answered by at least one
write (`theorem.hold.budget`). -/
def KeptBy (ι : Setoid X) {n : ℕ} (x : Fin (n + 1) → X) (writes : Fin n → ℕ) : Prop :=
  ∀ t ∈ crossings ι x, 1 ≤ writes t

/-- A kept hold receives at least one write a crossing, so at least `|cross(ι)|` writes over the span. -/
theorem card_crossings_le_sum_writes {ι : Setoid X} {n : ℕ} {x : Fin (n + 1) → X} {writes : Fin n → ℕ}
    (hkept : KeptBy ι x writes) : ((crossings ι x).card : ℚ) ≤ ∑ t, (writes t : ℚ) := by
  have hcross : (crossings ι x).card ≤ ∑ t ∈ crossings ι x, writes t := by
    simpa using Finset.card_nsmul_le_sum (crossings ι x) writes 1 hkept
  have hall : ∑ t ∈ crossings ι x, writes t ≤ ∑ t, writes t :=
    Finset.sum_le_sum_of_subset (Finset.subset_univ _)
  have hcast : ((∑ t, writes t : ℕ) : ℚ) = ∑ t, (writes t : ℚ) := Nat.cast_sum _ _
  rw [← hcast]
  exact_mod_cast hcross.trans hall

/-- **`theorem.hold.budget`**, its first half. A hold kept within budget `B`, at most `B` writes per step, has
`rate(ι) ≤ B`. The budget is taken over the span, at most `B · n` writes in its `n` steps, which every bound of `B` per
step implies, so the statement is the more general. The display leaves `0 ≤ B` to its definition of a budget, a
number of writes per step, which is never below zero; the course of no steps needs it, its rate being zero. -/
theorem rate_le_of_kept {X : Type*} (ι : Setoid X) {n : ℕ} (x : Fin (n + 1) → X) (writes : Fin n → ℕ) {B : ℚ}
    (hB : 0 ≤ B) (hkept : KeptBy ι x writes) (hbudget : (∑ t, (writes t : ℚ)) ≤ B * n) : rate ι x ≤ B :=
  div_le_of_le_mul₀ (Nat.cast_nonneg n) hB ((card_crossings_le_sum_writes hkept).trans hbudget)

/-- If `ι ⊆ ι′`, a step whose states lie in one block of `ι` has them in the block of `ι′` holding it, so a step
that crosses `ι′` crosses `ι`. -/
theorem crossings_subset_of_le {ι ι' : Setoid X} (h : ι ≤ ι') {n : ℕ} (x : Fin (n + 1) → X) :
    crossings ι' x ⊆ crossings ι x := by
  intro t ht
  simp only [crossings, Finset.mem_filter, Finset.mem_univ, true_and] at ht ⊢
  exact fun hι => ht (h hι)

/-- **`theorem.hold.budget`**, its second half. Rate is monotone under refinement: if `ι ⊆ ι'`, then
`cross(ι') ⊆ cross(ι)`, so `rate(ι') ≤ rate(ι)`. -/
theorem crossings_subset_and_rate_le_of_le {X : Type*} {ι ι' : Setoid X} (h : ι ≤ ι') {n : ℕ}
    (x : Fin (n + 1) → X) : crossings ι' x ⊆ crossings ι x ∧ rate ι' x ≤ rate ι x :=
  ⟨crossings_subset_of_le h x, div_le_div_of_nonneg_right
    (by exact_mod_cast Finset.card_le_card (crossings_subset_of_le h x)) (Nat.cast_nonneg n)⟩

/-- A rate is never negative: crossings over steps. -/
theorem rate_nonneg (ι : Setoid X) {n : ℕ} (x : Fin (n + 1) → X) : 0 ≤ rate ι x :=
  div_nonneg (Nat.cast_nonneg _) (Nat.cast_nonneg _)

/-- A hold at rate zero is never crossed: its crossings number zero, or the course has no step to cross. -/
theorem crossings_eq_empty_of_rate_eq_zero {ι : Setoid X} {n : ℕ} {x : Fin (n + 1) → X} (h : rate ι x = 0) :
    crossings ι x = ∅ := by
  rcases div_eq_zero_iff.mp h with h | h
  · exact Finset.card_eq_zero.mp (by exact_mod_cast h)
  · obtain rfl : n = 0 := by exact_mod_cast h
    exact Finset.eq_empty_of_isEmpty _

end CT
