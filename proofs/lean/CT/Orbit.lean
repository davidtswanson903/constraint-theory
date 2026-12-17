import Mathlib.Logic.Equiv.Defs
import CT.Basic

/-!
# Relabelings are classified by kernels

`theorem.invariance.orbit`: two descriptions onto their records are relabelings of each other exactly when they
record the same candidates alike. Appendix A's proof, step by step: a bijection `β` with `d′ = β ∘ d` leaves the
kernel as it was, since `β` is one-to-one (`ker_eq_of_eq_comp`); conversely, put `β(y) = d′(x)` for any `x` that `d`
takes to `y`, which exists because `d` is onto (`inducedMap`); it does not depend on the `x` taken, because two such
candidates are recorded alike by `d` and so by `d′`, which makes `β ∘ d = d′` (`inducedMap_comp`); `β` is onto because
`d′` is (`inducedMap_surjective`), and one-to-one because `β(d(x)) = β(d(x′))` gives `d′(x) = d′(x′)` and so
`d(x) = d(x′)` (`inducedMap_injective`).
-/

namespace CT

variable {X Y Y' : Type*} {d : X → Y} {d' : X → Y'}

/-- Kernels that agree record the same pairs alike: `d(x) = d(x′)` exactly when `d′(x) = d′(x′)`. -/
theorem eq_iff_eq_of_ker_eq (hk : Setoid.ker d = Setoid.ker d') (x x' : X) : d x = d x' ↔ d' x = d' x' :=
  Setoid.ext_iff.mp hk x x'

/-- The first half of `theorem.invariance.orbit`: if `d′ = β ∘ d` with `β` a bijection, then `d′(x) = d′(x′)` exactly
when `d(x) = d(x′)`, so the kernels agree. -/
theorem ker_eq_of_eq_comp (β : Y ≃ Y') (h : d' = β ∘ d) : Setoid.ker d = Setoid.ker d' := by
  ext x x'
  simp only [Setoid.ker_def, h, Function.comp_apply, β.apply_eq_iff_eq]

/-- The map the converse of `theorem.invariance.orbit` builds: `β(y) = d′(x)` for a candidate `x` that `d` takes
to `y`, which exists because `d` is onto. -/
noncomputable def inducedMap (hd : Function.Surjective d) (d' : X → Y') (y : Y) : Y' :=
  d' (Function.surjInv hd y)

/-- The map does not depend on the candidate taken, since two that `d` records alike are recorded alike by `d′`;
so `β ∘ d = d′`. -/
theorem inducedMap_comp (hd : Function.Surjective d) (hk : Setoid.ker d = Setoid.ker d') : inducedMap hd d' ∘ d = d' := by
  funext x
  exact (eq_iff_eq_of_ker_eq hk _ _).mp (Function.surjInv_eq hd (d x))

/-- The map is onto, because `d′` is. -/
theorem inducedMap_surjective (hd : Function.Surjective d) (hd' : Function.Surjective d')
    (hk : Setoid.ker d = Setoid.ker d') : Function.Surjective (inducedMap hd d') := by
  intro y'
  obtain ⟨x, rfl⟩ := hd' y'
  exact ⟨d x, congrFun (inducedMap_comp hd hk) x⟩

/-- The map is one-to-one: `β(y) = β(y′)` gives `d′` alike on candidates over `y` and `y′`, so `d` alike on them,
so `y = y′`. -/
theorem inducedMap_injective (hd : Function.Surjective d) (hk : Setoid.ker d = Setoid.ker d') :
    Function.Injective (inducedMap hd d') := by
  intro y y' h
  rw [← Function.surjInv_eq hd y, ← Function.surjInv_eq hd y']
  exact (eq_iff_eq_of_ker_eq hk _ _).mpr h

/-- **`theorem.invariance.orbit`.** For surjections `d : X → Y` and `d' : X → Y'`, there is a bijection
`β : Y → Y'` with `d' = β ∘ d` if and only if `ker d = ker d'`. -/
theorem exists_equiv_comp_iff_ker_eq {X Y Y' : Type*} {d : X → Y} {d' : X → Y'}
    (hd : Function.Surjective d) (hd' : Function.Surjective d') :
    (∃ β : Y ≃ Y', d' = β ∘ d) ↔ Setoid.ker d = Setoid.ker d' := by
  refine ⟨fun ⟨β, h⟩ => ker_eq_of_eq_comp β h, fun hk => ?_⟩
  exact ⟨Equiv.ofBijective _ ⟨inducedMap_injective hd hk, inducedMap_surjective hd hd' hk⟩,
    (inducedMap_comp hd hk).symm⟩

end CT
