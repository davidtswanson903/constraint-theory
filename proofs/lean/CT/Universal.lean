import CT.Basic

/-!
# Universal carriage, its mathematical core

`theorem.carrier.universal`: a constraint that holds in every instance of its domain is separated by no contrast
within the domain, so no candidate carrier's presence goes with a difference in it. That a contrast method is what
exhibits a specific carrier is the display's construal. §6's proof takes one line: a contrast method asks whether an
outcome differs with a candidate's presence, and an outcome that holds in every instance differs between none
(`holds_iff_of_universal`), so with nothing.
-/

namespace CT

/-- A constraint that holds in every instance of its domain holds alike in any two of them. -/
theorem holds_iff_of_universal {I : Type*} {domain : Set I} {holds : I → Prop} (h : ∀ i ∈ domain, holds i)
    {i j : I} (hi : i ∈ domain) (hj : j ∈ domain) : holds i ↔ holds j :=
  iff_of_true (h i hi) (h j hj)

/-- **`theorem.carrier.universal`**, its mathematical core, no contrast within the domain. If a constraint holds in
every instance of its domain, no contrast within the domain separates instances where it holds from instances where it
fails, so for no candidate carrier `c` do two instances, one with `c` and one without, differ in it. -/
theorem no_contrast_of_universal {I : Type*} (domain : Set I) (holds : I → Prop) (h : ∀ i ∈ domain, holds i) :
    (¬ ∃ i ∈ domain, ∃ j ∈ domain, holds i ∧ ¬ holds j) ∧
      ∀ c : I → Prop, ¬ ∃ i ∈ domain, ∃ j ∈ domain, c i ∧ ¬ c j ∧ (holds i ↔ ¬ holds j) := by
  refine ⟨fun ⟨i, hi, j, hj, _, hn⟩ => hn (h j hj), fun c ⟨i, hi, j, hj, _, _, hd⟩ => ?_⟩
  exact iff_not_self ((holds_iff_of_universal h hj hi).trans hd)

end CT
