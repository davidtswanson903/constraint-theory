import CT.Basic

/-!
# The thesis, its mathematical core

`theorem.reality.constraint` projects a structure onto every theory about reality: that such a theory is a verdict on
descriptions of reality is the display's construal, asserted, not proved. What is proved, by §4's two steps, is the
structure every proper verdict has: a rejected candidate makes the admitted class a proper part of the candidates
(`admitted_ssubset_univ`); the verdict depends on a candidate only through its block of `ker v`, so with `ker v` as its
grain it is a formal theory, whether or not anyone declared one (`kernelTheory`); and a grain a verdict factors
through refines `ker v`, since the verdict cannot admit one member of a block and reject another
(`le_ker_of_factors`).
-/

namespace CT

/-- §4's first step: if `v⁻¹(0)` is not empty, the admitted class `v⁻¹(1)` is a proper part of the candidates. -/
theorem admitted_ssubset_univ {X : Type*} {v : X → Bool} (hv : IsProper v) : {x | v x = true} ⊂ Set.univ := by
  obtain ⟨x, hx⟩ := hv
  refine Set.ssubset_univ_iff.mpr fun h => ?_
  have : v x = true := (Set.ext_iff.mp h x).mpr trivial
  rw [hx] at this
  exact Bool.false_ne_true this

/-- §4's second step: a verdict is a formal theory with its own kernel as its grain, since it takes each block of
`ker v` to the verdict its members share. -/
def kernelTheory {X : Type*} (v : X → Bool) : FormalTheory X where
  grain := Setoid.ker v
  verdict := v
  factors := fun _ _ h => h

/-- A grain `g` declared for a verdict, which the verdict factors through, refines `ker v`, `g ⊆ ker v`. -/
theorem le_ker_of_factors {X : Type*} {v : X → Bool} {g : Setoid X} (hg : ∀ x x', g x x' → v x = v x') :
    g ≤ Setoid.ker v :=
  fun {x x'} h => hg x x' h

/-- **`theorem.reality.constraint`**, its mathematical core, the shape of a proper verdict. A proper verdict `v` admits
a proper part of the candidates, is a formal theory whose grain is `ker v`, and every grain a verdict factoring
through it is declared at refines `ker v`. The display's "every theory about reality" enters as the hypothesis
`hv : IsProper v`, and that step is term.proper's identification, a definition and not a result: a theory is about
reality exactly when its verdict rejects some candidate. The theory is taken as its verdict `v`, as term.theory
types it, and "whatever it says, it says by the candidates it rejects" is `T.verdict = v`. -/
theorem constraint_of_proper {X : Type*} (v : X → Bool) (hv : IsProper v) :
    {x | v x = true} ⊂ Set.univ ∧ (∃ T : FormalTheory X, T.grain = Setoid.ker v ∧ T.verdict = v) ∧
      ∀ g : Setoid X, (∀ x x', g x x' → v x = v x') → g ≤ Setoid.ker v :=
  ⟨admitted_ssubset_univ hv, ⟨kernelTheory v, rfl, rfl⟩, fun _ hg => le_ker_of_factors hg⟩

end CT
