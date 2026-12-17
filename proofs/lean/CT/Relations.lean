import CT.Orbit

/-!
# Relabelings carry relations

`theorem.invariance.relations`: a relabeling carries a formalization's relations exactly when they pull back to the
same relations on the candidates. Appendix A's proof: if a bijection `β` with `d′ = β ∘ d` carries each `Rᵢ` onto
`R′ᵢ`, the kernels agree by `theorem.invariance.orbit`, and a tuple of candidates lies in `d∗Rᵢ` exactly when its
image under `d′ = β ∘ d` lies in `R′ᵢ` (`pullback_eq_of_carries`). Conversely `theorem.invariance.orbit` gives `β`
with `d′ = β ∘ d`; every tuple of values is `d` of a tuple of candidates, because `d` is onto, and it lies in `Rᵢ`
exactly when that tuple lies in `d∗Rᵢ = d′∗R′ᵢ`, that is, exactly when its image under `β` lies in `R′ᵢ`
(`carries_of_pullback_eq`).
-/

namespace CT

/-- A relation on records pulled back along a description: `d∗R` holds of candidates `x₁, …, xₖ` when `R` holds of
`d(x₁), …, d(xₖ)`. -/
def pullback {X Y : Type*} {k : ℕ} (d : X → Y) (R : (Fin k → Y) → Prop) : (Fin k → X) → Prop :=
  fun xs => R (d ∘ xs)

variable {X Y Y' : Type*} {k : ℕ} {d : X → Y} {d' : X → Y'}

/-- A bijection with `d′ = β ∘ d` that carries `R` onto `R′` makes the pullbacks agree: `(d′(x₁), …, d′(xₖ))` is
`(β(d(x₁)), …, β(d(xₖ)))`, which lies in `R′` exactly when `(d(x₁), …, d(xₖ))` lies in `R`. -/
theorem pullback_eq_of_carries (β : Y ≃ Y') (h : d' = β ∘ d) {R : (Fin k → Y) → Prop} {R' : (Fin k → Y') → Prop}
    (hR : ∀ ys, R ys ↔ R' (β ∘ ys)) : pullback d R = pullback d' R' := by
  funext xs
  rw [h]
  exact propext (hR (d ∘ xs))

/-- Where `d` is onto and `d′ = β ∘ d`, pullbacks that agree make `β` carry `R` onto `R′`: every tuple of values is
`d` of a tuple of candidates, and lies in `R` exactly when that tuple lies in `d∗R = d′∗R′`. -/
theorem carries_of_pullback_eq (hd : Function.Surjective d) (β : Y ≃ Y') (h : d' = β ∘ d)
    {R : (Fin k → Y) → Prop} {R' : (Fin k → Y') → Prop} (hR : pullback d R = pullback d' R') (ys : Fin k → Y) :
    R ys ↔ R' (β ∘ ys) := by
  have hys : d ∘ (Function.surjInv hd ∘ ys) = ys := by
    funext j
    exact Function.surjInv_eq hd (ys j)
  have key := congrFun hR (Function.surjInv hd ∘ ys)
  simp only [pullback, h] at key
  rw [← hys, key]
  rfl

/-- **`theorem.invariance.relations`.** Let `d : X → Y` and `d' : X → Y'` be onto, and relations `R₁, …, Rₘ` on `Y`
and `R'₁, …, R'ₘ` on `Y'`, `Rᵢ` and `R'ᵢ` of one arity. There is a bijection `β : Y → Y'` with `d' = β ∘ d` that
carries each `Rᵢ` onto `R'ᵢ` if and only if `ker d = ker d'` and `d∗Rᵢ = d'∗R'ᵢ` for every `i`. -/
theorem exists_equiv_carrying_iff {X Y Y' : Type*} {m : ℕ} {k : Fin m → ℕ} {d : X → Y} {d' : X → Y'}
    (hd : Function.Surjective d) (hd' : Function.Surjective d')
    (R : (i : Fin m) → (Fin (k i) → Y) → Prop) (R' : (i : Fin m) → (Fin (k i) → Y') → Prop) :
    (∃ β : Y ≃ Y', d' = β ∘ d ∧ ∀ i ys, R i ys ↔ R' i (β ∘ ys)) ↔
      Setoid.ker d = Setoid.ker d' ∧ ∀ i, pullback d (R i) = pullback d' (R' i) := by
  constructor
  · rintro ⟨β, h, hR⟩
    exact ⟨ker_eq_of_eq_comp β h, fun i => pullback_eq_of_carries β h (hR i)⟩
  · rintro ⟨hk, hR⟩
    obtain ⟨β, h⟩ := (exists_equiv_comp_iff_ker_eq hd hd').mpr hk
    exact ⟨β, h, fun i => carries_of_pullback_eq hd β h (hR i)⟩

end CT
