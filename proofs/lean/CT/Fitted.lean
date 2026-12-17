import CT.Certify

/-!
# The carrier is a fitted model taken as a cause, its mathematical core

`theorem.carrier.fitted`: a model fitted to admit exactly the records of a constraint's registered regularities is
separated from the constraint by no such record, and whatever it says beyond them distinguishes courses the
description of regularities merges, so it is no function of those records. A model here has two parts, what it
admits of records of `r`-values, which the fit sets, and what it claims of each course, which the fit leaves free
(`CourseModel`). That a carrier is such a model, and that what it claims beyond the regularities is a further claim
owing an account of its own, is the display's construal. §5's proof is the construction: a fitted model matches every
record of the regularities (`fitted_agrees`), and what it adds is a distinction inside the blocks of `ker r`, which no
function of `r`'s outputs draws, the case `theorem.record.certify` (a) states in general (`not_comp_of_distinguishes`).
Conversely, claims that draw no such distinction are a function of `r`'s outputs (`exists_eq_comp_of_merges`), so once
the model has a word to claim, its claims distinguish two courses `r` merges exactly when they are a function of no
`r`-value (`distinguishes_iff_not_comp`), whichever way the display's second sentence is construed.
-/

namespace CT

/-- A model of courses described by `r : H → R` (`theorem.carrier.fitted`): the records of `r`-values it admits, and
what it claims of each course, in words `W`. -/
structure CourseModel (H R W : Type*) where
  /-- The records of `r`-values the model admits. -/
  admits : Finset R → Prop
  /-- What the model claims of each course. -/
  claims : H → W

/-- A model fitted so that it admits a record of `r`-values exactly when the constraint does gives every such record
the constraint's verdict. -/
theorem fitted_agrees {H R W : Type*} {κ : Finset R → Prop} {m : CourseModel H R W}
    (hfit : ∀ rec, m.admits rec ↔ κ rec) (rec : Finset R) : m.admits rec = κ rec :=
  propext (hfit rec)

/-- A claim about courses that distinguishes two courses `r` merges is a function of no record of `r`-values: by
`theorem.record.certify` (a), a function of `r`'s outputs takes one value on both. -/
theorem not_comp_of_distinguishes {H R W : Type*} (r : H → R) {u : H → W}
    (hu : ∃ h h', r h = r h' ∧ u h ≠ u h') : ¬ ∃ f : R → W, u = f ∘ r := by
  rintro ⟨f, rfl⟩
  obtain ⟨h, h', hr, hne⟩ := hu
  exact hne (comp_eq_of_merges r f hr)

/-- Claims that take one value on any two courses `r` merges are a function of `r`'s outputs, once there is a word to
claim: the converse of `not_comp_of_distinguishes`. The word is needed, since with no words and no courses every
claim is constant on the blocks of `ker r`, and no map from a non-empty set of `r`-values to no words exists. -/
theorem exists_eq_comp_of_merges {H R W : Type*} [Nonempty W] (r : H → R) {u : H → W}
    (hu : ∀ h h', r h = r h' → u h = u h') : ∃ f : R → W, u = f ∘ r :=
  (Function.factorsThrough_iff u).mp fun _ _ h => hu _ _ h

/-- Claims distinguish two courses `r` merges exactly when they are a function of no `r`-value, once there is a word to
claim. -/
theorem distinguishes_iff_not_comp {H R W : Type*} [Nonempty W] (r : H → R) {u : H → W} :
    (∃ h h', r h = r h' ∧ u h ≠ u h') ↔ ¬ ∃ f : R → W, u = f ∘ r := by
  refine ⟨not_comp_of_distinguishes r, fun hn => ?_⟩
  by_contra hc
  exact hn (exists_eq_comp_of_merges r fun h h' hr => Classical.byContradiction fun hne => hc ⟨h, h', hr, hne⟩)

/-- **`theorem.carrier.fitted`**, the mathematical core of its first two sentences. Let `r` describe courses by their
registered regularities, and let a model `m` admit a record of `r`-values exactly when the constraint `κ` does. Then
no record of `r`-values separates `m` from the constraint, and if what `m` claims of courses distinguishes two courses
`r` merges, it is a function of no record of `r`-values; once `m` has a word to claim, `[Nonempty W]`, the converse
holds too, so its claims distinguish two courses `r` merges exactly when they are a function of no `r`-value. The
display leaves the word to its definitions: a model claims something of each course. Its third sentence, that what a
carrier claims beyond the regularities owes an account of its own, is the display's construal. -/
theorem fitted_model_unseparated {H R W : Type*} (r : H → R) (κ : Finset R → Prop) (m : CourseModel H R W)
    (hfit : ∀ rec, m.admits rec ↔ κ rec) :
    (∀ rec, m.admits rec = κ rec) ∧
      ((∃ h h', r h = r h' ∧ m.claims h ≠ m.claims h') → ¬ ∃ f : R → W, m.claims = f ∘ r) ∧
      (Nonempty W →
        ((∃ h h', r h = r h' ∧ m.claims h ≠ m.claims h') ↔ ¬ ∃ f : R → W, m.claims = f ∘ r)) :=
  ⟨fitted_agrees hfit, not_comp_of_distinguishes r, fun _ => distinguishes_iff_not_comp r⟩

end CT
