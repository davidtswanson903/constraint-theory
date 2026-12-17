import Mathlib.Data.Finset.Defs
import CT.Basic

/-!
# Content is exclusion

`theorem.content.exclusion`: a verdict that admits everything and a sound one agree on every record, a record being
a finite set of the candidates that obtain, so properness shows only in an exhibited rejection, which no record
holds. §5's proof is the two definitions side by side: the first verdict admits everything, the second admits
everything that obtains (`sound_admits_record`), and a record holds only what obtains.
-/

namespace CT

/-- A sound verdict admits every candidate of a record, since a record holds only candidates that obtain. -/
theorem sound_admits_record {X : Type*} {O : Set X} {v : X → Bool} (hsound : ∀ x ∈ O, v x = true) {R : Finset X}
    (hR : ↑R ⊆ O) {x : X} (hx : x ∈ R) : v x = true :=
  hsound x (hR hx)

/-- **`theorem.content.exclusion`.** Let `O ⊆ X` be the candidates that obtain, a record any finite `R ⊆ O`, `v₀`
admit every candidate, and `v` be sound, `v(x) = 1` for every `x ∈ O`. Then `v₀` and `v` agree on every record, so
no record separates them, and `v` is certified proper only by exhibiting an `x ∈ X` with `v(x) = 0`, which no
record holds. -/
theorem agree_on_records {X : Type*} (O : Set X) (v : X → Bool) (hsound : ∀ x ∈ O, v x = true) :
    (∀ R : Finset X, ↑R ⊆ O → ∀ x ∈ R, (fun _ => true) x = v x) ∧ (IsProper v ↔ ∃ x, v x = false) ∧
      ∀ R : Finset X, ↑R ⊆ O → ∀ x ∈ R, v x ≠ false := by
  refine ⟨fun R hR x hx => (sound_admits_record hsound hR hx).symm, Iff.rfl, fun R hR x hx => ?_⟩
  rw [sound_admits_record hsound hR hx]
  exact Bool.true_eq_false_eq_False

end CT
