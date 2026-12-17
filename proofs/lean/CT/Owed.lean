import CT.Certify
import CT.Admission

/-!
# What is owed, its mathematical core

`theorem.disclosure.owed` runs from the filed premise through `theorem.record.certify` (b) and (c) and
`theorem.model.admission`, and its first sentence is their mathematics: a second description checks a theory only on
pairs the theory's grain merges, by (c); a record of the theory's verdicts on any finite set of candidates is
consistent with every grain from the discrete partition up to `ker v`, so it fixes none finer, by (b), since a grain
consistent with the verdict on every candidate is consistent with its verdicts on any of them
(`consistent_record_of_le_ker`); and fit to a record leaves every member that admits it standing alike, so
certifies only admission, by `theorem.model.admission`. That a field holding the premise owes both disclosures, and
that nothing less lets another description know that it has checked all that a theory says, is the display's
construal, which rests on (b): no record of the verdicts says which pairs a grain merges. No mathematical statement
here carries "nothing less": a second description checks a first on the pairs the first merges and the second
separates whether or not anything is disclosed, so less than both lets a check run without telling what it covered.
-/

namespace CT

/-- A record of a verdict's values on a finite set `R` of candidates is consistent with every grain that refines
`ker v`: by `theorem.record.certify` (b) such a grain is consistent with the verdict on every candidate, so with its
values on the candidates in `R`. -/
theorem consistent_record_of_le_ker {X : Type*} {v : X → Bool} {γ : Setoid X} (hγ : γ ≤ Setoid.ker v)
    (R : Finset X) : ∀ x ∈ R, ∀ x' ∈ R, γ x x' → v x = v x' := by
  have hγ' : γ ∈ {g : Setoid X | ∀ x x', g x x' → v x = v x'} := (consistent_grains_eq_Iic v).symm ▸ hγ
  exact fun x _ x' _ => hγ' x x'

/-- **`theorem.disclosure.owed`**, its first sentence, the mathematical core; the second sentence is not proved. A
second description `e` checks a theory described by its grain `g` only on pairs `g` merges; a record of the theory's
verdicts `v` on any finite set of candidates is consistent with every grain that refines `ker v`, so it fixes no grain
finer than `ker v`; and fit to a record certifies only admission, the record separating no two members of a family
that admit it. -/
theorem owed_core {X Y Z : Type*} (g : X → Y) (e : X → Z) (v : X → Bool) :
    checkedPairs e g ⊆ {p | g p.1 = g p.2} ∧
      (∀ R : Finset X, Set.Iic (Setoid.ker v) ⊆ {γ : Setoid X | ∀ x ∈ R, ∀ x' ∈ R, γ x x' → v x = v x'}) ∧
      ∀ {Θ Obs : Type} (admits : Θ → Finset Obs → Prop) (R : Finset Obs),
        ∀ θ ∈ {θ | admits θ R}, ∀ θ' ∈ {θ | admits θ R}, (admits θ R ↔ admits θ' R) := by
  refine ⟨fun p hp => ?_, fun R _ hγ => consistent_record_of_le_ker hγ R,
    fun admits R _ hθ _ hθ' => admits_alike admits R hθ hθ'⟩
  rw [checkedPairs_eq_ker_diff] at hp
  exact hp.1

end CT
