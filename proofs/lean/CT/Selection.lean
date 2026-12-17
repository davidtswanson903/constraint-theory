import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.BigOperators.Group.Finset
import Mathlib.Algebra.Order.Field.Basic
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Data.Fintype.Card
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring

/-!
# The minimal constraint theory of selection

`term.selection.theory`'s objects and its three results in Appendix C: Price's identity under descent
(`theorem.selection.price`), Lewontin's principle under descent and faithful transmission
(`theorem.selection.faithful`), and the fundamental theorem's simplest form (`theorem.selection.fitness`). Censuses
are finite types, weights and traits rationals, and means, variances and covariances are uniform over a census.

The display writes the mean trait of a member's offspring as `z'ᵢ = Σⱼ aⱼᵢ z'ⱼ / wᵢ`, with `wᵢ z'ᵢ = Σⱼ aⱼᵢ z'ⱼ`
counted as zero for a member with none, as the statements take it: they use the offspring sum `Σⱼ aⱼᵢ z'ⱼ`, which is
`wᵢ z'ᵢ` wherever `wᵢ` is not zero and zero where it is, so `wᵢ Δzᵢ` is the offspring sum less `wᵢ zᵢ`. Lewontin's
principle divides by the mean fitness, so it states that the next census is not empty, as its display does.

Appendix C's proofs, step by step. Under descent each offspring's weights sum to one (`sum_parentage_eq_one`), so
`Σᵢ wᵢ = |P′|` (`sum_fitness_eq_card`) and `Σᵢ wᵢ z′ᵢ = Σⱼ z′ⱼ` (`sum_offspringSum_eq`), whence
`w̄ z̄′ = (1/|P|) Σⱼ z′ⱼ = E(w z′)` (`mean_fitness_mul_mean_eq`); `E(w z′) = E(wz) + E(w Δz)` and
`E(wz) = Cov(w, z) + w̄ z̄`, and subtracting `w̄ z̄` gives Price's identity. Under transmission too,
`Σⱼ z′ⱼ = Σⱼ Σᵢ aⱼᵢ zᵢ = Σᵢ wᵢ zᵢ`, so `E(w Δz) = 0` (`selection_term_eq_zero`), and with a next census `w̄ > 0`
(`mean_fitness_pos`), so Price's identity gives `Δz̄ = Cov(w, z)/w̄`. With fitness as the trait,
`Cov(w, w) = Var(w)`, the mean squared deviation (`var_eq_mean_sq_dev`), which is at least zero and zero exactly when
fitness is uniform (`var_eq_zero_iff`).
-/

namespace CT

variable {P P' : Type*} [Fintype P] [Fintype P']

/-- A member's fitness, the weight its offspring give it, `wᵢ = Σⱼ aⱼᵢ` (`term.selection.theory`). -/
def fitness (a : P' → P → ℚ) (i : P) : ℚ := ∑ j, a j i

/-- A member's offspring sum, `Σⱼ aⱼᵢ z'ⱼ`, which is `wᵢ z'ᵢ` without dividing by a zero fitness. -/
def offspringSum (a : P' → P → ℚ) (z' : P' → ℚ) (i : P) : ℚ := ∑ j, a j i * z' j

/-- The mean of a quantity over a census. -/
def mean {Q : Type*} [Fintype Q] (f : Q → ℚ) : ℚ := (∑ q, f q) / Fintype.card Q

/-- The covariance of two quantities over a census. -/
def cov {Q : Type*} [Fintype Q] (f g : Q → ℚ) : ℚ := mean (fun q => f q * g q) - mean f * mean g

/-- The variance of a quantity over a census. -/
def var {Q : Type*} [Fintype Q] (f : Q → ℚ) : ℚ := cov f f

/-- Descent: every member of the next census descends from members of this one, one weight of `1` for an asexual
parent and two of `½` for two parents, so `Σᵢ aⱼᵢ = 1` for every `j` (`term.selection.theory`). -/
def Descent [DecidableEq P] (a : P' → P → ℚ) : Prop :=
  ∀ j, (∃ i, ∀ i', a j i' = if i' = i then 1 else 0) ∨
    ∃ i₁ i₂, i₁ ≠ i₂ ∧ ∀ i', a j i' = (if i' = i₁ then 1 / 2 else 0) + (if i' = i₂ then 1 / 2 else 0)

/-- Faithful transmission: each offspring's trait is its parents' mean, `z'ⱼ = Σᵢ aⱼᵢ zᵢ` (`term.selection.theory`). -/
def FaithfulTransmission (a : P' → P → ℚ) (z : P → ℚ) (z' : P' → ℚ) : Prop := ∀ j, z' j = ∑ i, a j i * z i

/-- The mean is linear: the mean of a difference is the difference of the means. -/
theorem mean_sub {Q : Type*} [Fintype Q] (f g : Q → ℚ) : mean (fun q => f q - g q) = mean f - mean g := by
  simp only [mean, Finset.sum_sub_distrib, sub_div]

omit [Fintype P'] in
/-- Under descent each offspring's weights sum to one: one weight of `1`, or two of `½`. -/
theorem sum_parentage_eq_one [DecidableEq P] {a : P' → P → ℚ} (h : Descent a) (j : P') : ∑ i, a j i = 1 := by
  rcases h j with ⟨i, hi⟩ | ⟨i₁, i₂, -, hi⟩
  · simp [hi]
  · simp only [hi, Finset.sum_add_distrib, Finset.sum_ite_eq', Finset.mem_univ, ite_true]
    norm_num

/-- Under descent the fitnesses sum to the size of the next census, `Σᵢ wᵢ = |P′|`. -/
theorem sum_fitness_eq_card [DecidableEq P] {a : P' → P → ℚ} (h : Descent a) :
    ∑ i, fitness a i = Fintype.card P' := by
  simp only [fitness]
  rw [Finset.sum_comm]
  simp [sum_parentage_eq_one h]

/-- Under descent the offspring sums add to the next census's total trait, `Σᵢ wᵢ z′ᵢ = Σⱼ z′ⱼ`. -/
theorem sum_offspringSum_eq [DecidableEq P] {a : P' → P → ℚ} (h : Descent a) (z' : P' → ℚ) :
    ∑ i, offspringSum a z' i = ∑ j, z' j := by
  simp only [offspringSum]
  rw [Finset.sum_comm]
  refine Finset.sum_congr rfl fun j _ => ?_
  rw [← Finset.sum_mul, sum_parentage_eq_one h, one_mul]

/-- Under descent `w̄ = |P′|/|P|`, so `w̄ z̄′ = (1/|P|) Σⱼ z′ⱼ`, the mean offspring sum `E(w z′)`. -/
theorem mean_fitness_mul_mean_eq [DecidableEq P] {a : P' → P → ℚ} (h : Descent a) (z' : P' → ℚ) :
    mean (fitness a) * mean z' = mean (offspringSum a z') := by
  simp only [mean]
  rw [sum_fitness_eq_card h, sum_offspringSum_eq h]
  by_cases h0 : Fintype.card P' = 0
  · have : IsEmpty P' := Fintype.card_eq_zero_iff.mp h0
    simp
  · have : (Fintype.card P' : ℚ) ≠ 0 := by exact_mod_cast h0
    field_simp

/-- **`theorem.selection.price`.** Price's identity: under descent, `w̄ Δz̄ = Cov(w, z) + E(w Δz)`. -/
theorem price [DecidableEq P] (a : P' → P → ℚ) (z : P → ℚ) (z' : P' → ℚ) (h : Descent a) :
    mean (fitness a) * (mean z' - mean z) =
      cov (fitness a) z + mean (fun i => offspringSum a z' i - fitness a i * z i) := by
  rw [mul_sub, mean_fitness_mul_mean_eq h, mean_sub, cov]
  ring

/-- Under both constraints the selection term vanishes, `E(w Δz) = 0`: by descent and then transmission,
`Σᵢ wᵢ z′ᵢ = Σⱼ z′ⱼ = Σⱼ Σᵢ aⱼᵢ zᵢ = Σᵢ wᵢ zᵢ`. -/
theorem selection_term_eq_zero [DecidableEq P] {a : P' → P → ℚ} {z : P → ℚ} {z' : P' → ℚ} (hd : Descent a)
    (ht : FaithfulTransmission a z z') : mean (fun i => offspringSum a z' i - fitness a i * z i) = 0 := by
  have hsum : ∑ i, offspringSum a z' i = ∑ i, fitness a i * z i := by
    rw [sum_offspringSum_eq hd, Finset.sum_congr rfl fun j _ => ht j]
    simp only [fitness, Finset.sum_mul]
    exact Finset.sum_comm
  simp only [mean, Finset.sum_sub_distrib, hsum, sub_self, zero_div]

/-- With a next census, descent gives each of its members a parent, so the census is not empty, and
`w̄ = |P′|/|P| > 0`. -/
theorem mean_fitness_pos [DecidableEq P] [Nonempty P'] {a : P' → P → ℚ} (h : Descent a) :
    0 < mean (fitness a) := by
  obtain ⟨j⟩ := ‹Nonempty P'›
  have hP : Nonempty P := by
    rcases h j with ⟨i, -⟩ | ⟨i, -, -, -⟩ <;> exact ⟨i⟩
  simp only [mean, sum_fitness_eq_card h]
  exact div_pos (by exact_mod_cast Fintype.card_pos) (by exact_mod_cast Fintype.card_pos)

/-- **`theorem.selection.faithful`.** Lewontin's principle, exact: under both constraints, with a next census that is
not empty, `E(w Δz) = 0` and `Δz̄ = Cov(w, z)/w̄`, so the mean trait changes exactly when trait and fitness covary,
and in the direction of the covariance. The display states `[Nonempty P']`, a next census that is not empty: `Δz̄`
takes the mean over `P′`, and `w̄ = |P′|/|P|` is not zero only when `P′` has a member. Its censuses are finite, as
means over them need (`Fintype`). -/
theorem lewontin [DecidableEq P] [Nonempty P'] (a : P' → P → ℚ) (z : P → ℚ) (z' : P' → ℚ) (hd : Descent a)
    (ht : FaithfulTransmission a z z') :
    mean (fun i => offspringSum a z' i - fitness a i * z i) = 0 ∧
      mean z' - mean z = cov (fitness a) z / mean (fitness a) ∧
      (mean z' - mean z ≠ 0 ↔ cov (fitness a) z ≠ 0) ∧
      (0 < mean z' - mean z ↔ 0 < cov (fitness a) z) := by
  have h0 := selection_term_eq_zero hd ht
  have hw := mean_fitness_pos (a := a) hd
  have hchange : mean z' - mean z = cov (fitness a) z / mean (fitness a) := by
    rw [eq_div_iff hw.ne', mul_comm, price a z z' hd, h0, add_zero]
  refine ⟨h0, hchange, ?_, ?_⟩
  · rw [hchange, div_ne_zero_iff]
    exact ⟨fun h => h.1, fun h => ⟨h, hw.ne'⟩⟩
  · rw [hchange]
    exact div_pos_iff_of_pos_right hw

/-- The variance is the mean squared deviation from the mean, `Var(f) = E((f − f̄)²)`. -/
theorem var_eq_mean_sq_dev {Q : Type*} [Fintype Q] (f : Q → ℚ) :
    var f = mean (fun q => (f q - mean f) ^ 2) := by
  by_cases h0 : Fintype.card Q = 0
  · have : IsEmpty Q := Fintype.card_eq_zero_iff.mp h0
    simp [var, cov, mean]
  have hc : (Fintype.card Q : ℚ) ≠ 0 := by exact_mod_cast h0
  have hsq : ∀ q, (f q - mean f) ^ 2 = f q * f q - 2 * mean f * f q + mean f * mean f := fun q => by ring
  simp only [var, cov, hsq]
  simp only [mean, Finset.sum_add_distrib, Finset.sum_sub_distrib, ← Finset.mul_sum, Finset.sum_const,
    Finset.card_univ, nsmul_eq_mul]
  field_simp
  ring

/-- The variance is at least zero and is zero exactly when the quantity is uniform over a census that is not
empty. -/
theorem var_eq_zero_iff {Q : Type*} [Fintype Q] [Nonempty Q] (f : Q → ℚ) :
    0 ≤ var f ∧ (var f = 0 ↔ ∀ q q', f q = f q') := by
  have hc : (0 : ℚ) < Fintype.card Q := by exact_mod_cast Fintype.card_pos
  have hnn : ∀ q ∈ Finset.univ, 0 ≤ (f q - mean f) ^ 2 := fun q _ => sq_nonneg _
  rw [var_eq_mean_sq_dev]
  refine ⟨div_nonneg (Finset.sum_nonneg hnn) hc.le, ⟨fun h => ?_, fun h => ?_⟩⟩
  · have hsum : ∑ q, (f q - mean f) ^ 2 = 0 := by
      simp only [mean] at h ⊢
      rcases div_eq_zero_iff.mp h with h | h
      · exact h
      · exact absurd h hc.ne'
    have hdev := (Finset.sum_eq_zero_iff_of_nonneg hnn).mp hsum
    intro q q'
    have h1 := pow_eq_zero_iff (n := 2) (by norm_num) |>.mp (hdev q (Finset.mem_univ q))
    have h2 := pow_eq_zero_iff (n := 2) (by norm_num) |>.mp (hdev q' (Finset.mem_univ q'))
    linarith
  · obtain ⟨q₀⟩ := ‹Nonempty Q›
    have hmean : mean f = f q₀ := by
      simp only [mean, fun q => h q q₀, Finset.sum_const, Finset.card_univ, nsmul_eq_mul]
      field_simp
    have hdev : (fun q => (f q - mean f) ^ 2) = fun _ => 0 := by
      funext q
      rw [hmean, h q q₀, sub_self, zero_pow two_ne_zero]
    rw [hdev]
    simp [mean]

/-- **`theorem.selection.fitness`.** The fundamental theorem, simplest form: over three censuses, the second not empty,
take fitness itself as the trait and let it be transmitted faithfully. Then the change in mean fitness is
`Var(w)/w̄ ≥ 0`, zero exactly when every member has the same fitness. The display states `[Nonempty P']`, the second
census not empty: the next mean fitness is taken over `P′`, and `w̄ = |P′|/|P|` is not zero only when `P′` has a
member. The three censuses are finite (`Fintype`). The proof uses descent from the census to the next, not from the
next to the third. -/
theorem fisher [DecidableEq P] [DecidableEq P'] [Nonempty P'] {P'' : Type*} [Fintype P''] (a : P' → P → ℚ)
    (b : P'' → P' → ℚ) (hd : Descent a) (_hd' : Descent b) (ht : FaithfulTransmission a (fitness a) (fitness b)) :
    mean (fitness b) - mean (fitness a) = var (fitness a) / mean (fitness a) ∧
      0 ≤ var (fitness a) / mean (fitness a) ∧
      (mean (fitness b) - mean (fitness a) = 0 ↔ ∀ i i', fitness a i = fitness a i') := by
  have hw := mean_fitness_pos (a := a) hd
  have hP : Nonempty P := by
    obtain ⟨j⟩ := ‹Nonempty P'›
    rcases hd j with ⟨i, -⟩ | ⟨i, -, -, -⟩ <;> exact ⟨i⟩
  have hchange := (lewontin a (fitness a) (fitness b) hd ht).2.1
  have hvar := var_eq_zero_iff (fitness a)
  refine ⟨hchange, div_nonneg hvar.1 hw.le, ?_⟩
  rw [hchange, div_eq_zero_iff, ← hvar.2]
  exact ⟨fun h => h.resolve_right hw.ne', Or.inl⟩

end CT
