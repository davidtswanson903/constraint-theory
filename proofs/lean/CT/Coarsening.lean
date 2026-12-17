import CT.Basic

/-!
# A description of a description separates no more

`identity.regress.coarsening`: holds by unfolding the kernels. If `d₂ = f ∘ d₁`, two candidates `d₁` records alike
are recorded alike by `d₂`, since `d₂` registers them only through `d₁`.
-/

namespace CT

/-- **`identity.regress.coarsening`.** A description of a description separates no more than the first did: if
`d₂ = f ∘ d₁`, then `ker d₁ ⊆ ker d₂`. -/
theorem ker_le_ker_of_eq_comp {X Y Z : Type*} {d₁ : X → Y} {d₂ : X → Z} {f : Y → Z} (h : d₂ = f ∘ d₁) :
    Setoid.ker d₁ ≤ Setoid.ker d₂ := by
  intro x x' hx
  simp only [Setoid.ker_def] at hx ⊢
  rw [h, Function.comp_apply, Function.comp_apply, hx]

end CT
