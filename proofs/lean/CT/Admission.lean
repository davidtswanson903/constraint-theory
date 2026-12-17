import Mathlib.Data.Finset.Insert
import CT.Exclusion

/-!
# Admission is never identification

`theorem.model.admission`: when every finite consistent record is admitted by some member of a family, no finite
record rejects the family, and fitting to a record leaves every member that admits it standing alike, so fit
certifies of a member only that its parameter admits the record. §5's proof: the first clause restates the
hypothesis (`not_rejected_of_admitted`); the second follows from `theorem.content.exclusion`, since toward the record
that fitted them the members of `Θ(R)` stand as the coin theory stands toward every record, the verdict "admits `R`"
sound on them and so agreeing with the verdict that admits everything on every record of them (`admits_alike`).
-/

namespace CT

/-- The first clause of `theorem.model.admission`: a consistent record some member admits does not reject the
family. -/
theorem not_rejected_of_admitted {Θ Obs : Type*} {admits : Θ → Finset Obs → Prop} {R : Finset Obs}
    (h : {θ | admits θ R}.Nonempty) : ¬ ∀ θ, ¬ admits θ R := by
  obtain ⟨θ, hθ⟩ := h
  exact fun hall => hall θ hθ

/-- The second clause of `theorem.model.admission`, by `theorem.content.exclusion`: take the members as candidates
and those that admit `R` as what obtains; the verdict "admits `R`" is then sound, so on the record of any two members
of `Θ(R)` it agrees with the verdict that admits everything, and the two admit `R` alike. -/
theorem admits_alike {Θ Obs : Type*} (admits : Θ → Finset Obs → Prop) (R : Finset Obs) {θ θ' : Θ}
    (hθ : admits θ R) (hθ' : admits θ' R) : admits θ R ↔ admits θ' R := by
  classical
  have hsound : ∀ x ∈ {x | admits x R}, decide (admits x R) = true := fun x hx => decide_eq_true hx
  have hrec : ((({θ, θ'} : Finset Θ)) : Set Θ) ⊆ {x | admits x R} := by
    intro x hx
    rcases Finset.mem_insert.mp hx with rfl | hx
    · exact hθ
    · rw [Finset.mem_singleton.mp hx]
      exact hθ'
  have agree := (agree_on_records _ _ hsound).1 _ hrec
  exact iff_of_true (of_decide_eq_true (agree θ (Finset.mem_insert_self θ {θ'})).symm)
    (of_decide_eq_true (agree θ' (Finset.mem_insert_of_mem (Finset.mem_singleton_self θ'))).symm)

/-- **`theorem.model.admission`.** Let a model be a family of members `m(θ)`, `θ ∈ Θ`, and for a record `R` let `Θ(R)`
be the parameters whose members admit `R`. If `Θ(R)` is not empty for every finite record `R` consistent with the
candidates, no finite record rejects the model, and fit to `R` certifies of a member only that its parameter lies in
`Θ(R)`: `R` separates no two members of `Θ(R)`. -/
theorem admission_not_identification {Θ Obs : Type*} (admits : Θ → Finset Obs → Prop)
    (consistent : Finset Obs → Prop) (h : ∀ R, consistent R → {θ | admits θ R}.Nonempty) :
    (∀ R, consistent R → ¬ ∀ θ, ¬ admits θ R) ∧
      ∀ R, ∀ θ ∈ {θ | admits θ R}, ∀ θ' ∈ {θ | admits θ R}, (admits θ R ↔ admits θ' R) :=
  ⟨fun R hR => not_rejected_of_admitted (h R hR), fun R _ hθ _ hθ' => admits_alike admits R hθ hθ'⟩

end CT
