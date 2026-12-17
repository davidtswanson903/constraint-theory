import CT.Budget

/-!
# The exact case

`theorem.hold.free`: the holds no step of a set of courses crosses are exactly the coarsenings of the partition
their steps generate, and exactly the holds kept at budget zero. Appendix A's proof: no step crosses `ι` exactly when
`ι`, taken as a relation, contains the pair `(xₜ, xₜ₊₁)` at every step of every course (`isFree_iff_forall_step`); an
equivalence relation contains those pairs exactly when it contains the one they generate, `γ`
(`stepPartition_le_iff`); a free hold has no crossing, so it is kept with no write at all, within a budget of zero;
and a hold kept at budget zero has rate zero by `theorem.hold.budget`, so no step crosses it
(`isFree_iff_kept_at_zero`).
-/

namespace CT

variable {X : Type*}

/-- A course with its number of steps. -/
structure Course (X : Type*) where
  /-- The course's steps. -/
  steps : ℕ
  /-- Its state at each tick, one more than its steps. -/
  state : Fin (steps + 1) → X

/-- A hold is free on a set of courses when no step of any of them crosses it (`theorem.hold.free`). -/
def IsFree (courses : Set (Course X)) (ι : Setoid X) : Prop :=
  ∀ c ∈ courses, crossings ι c.state = ∅

/-- The partition a set of courses' steps generate, the finest partition that puts `xₜ` and `xₜ₊₁` in one block at
every step of every course (`theorem.hold.free`). -/
def stepPartition (courses : Set (Course X)) : Setoid X :=
  sInf {π : Setoid X | ∀ c ∈ courses, ∀ t : Fin c.steps, π (c.state t.castSucc) (c.state t.succ)}

/-- A course crosses a hold nowhere exactly when the hold, taken as a relation, holds each step's pair of states. -/
theorem crossings_eq_empty_iff (ι : Setoid X) {n : ℕ} (x : Fin (n + 1) → X) :
    crossings ι x = ∅ ↔ ∀ t : Fin n, ι (x t.castSucc) (x t.succ) := by
  simp only [crossings, Finset.filter_eq_empty_iff, Finset.mem_univ, true_implies, not_not]

/-- A hold is free exactly when it contains the pair `(xₜ, xₜ₊₁)` at every step of every course. -/
theorem isFree_iff_forall_step (courses : Set (Course X)) (ι : Setoid X) :
    IsFree courses ι ↔ ∀ c ∈ courses, ∀ t : Fin c.steps, ι (c.state t.castSucc) (c.state t.succ) := by
  simp only [IsFree, crossings_eq_empty_iff]

/-- An equivalence relation contains the steps' pairs exactly when it contains the one they generate, `γ`. -/
theorem stepPartition_le_iff (courses : Set (Course X)) (ι : Setoid X) :
    stepPartition courses ≤ ι ↔ ∀ c ∈ courses, ∀ t : Fin c.steps, ι (c.state t.castSucc) (c.state t.succ) := by
  refine ⟨fun h c hc t => h (Setoid.sInf_iff.mpr fun π hπ => hπ c hc t), fun h => sInf_le h⟩

/-- A hold is free exactly when it can be kept at budget zero: a free hold has no crossing, so writing nothing keeps
it, and a hold kept at budget zero has rate zero by `theorem.hold.budget`, so no step crosses it. -/
theorem isFree_iff_kept_at_zero (courses : Set (Course X)) (ι : Setoid X) :
    IsFree courses ι ↔ ∀ c ∈ courses, ∃ writes : Fin c.steps → ℕ,
      KeptBy ι c.state writes ∧ (∑ t, (writes t : ℚ)) ≤ 0 * c.steps := by
  refine ⟨fun h c hc => ⟨fun _ => 0, fun t ht => ?_, by simp⟩, fun h c hc => ?_⟩
  · rw [h c hc] at ht
    exact absurd ht (Finset.notMem_empty t)
  · obtain ⟨writes, hkept, hzero⟩ := h c hc
    have hle := rate_le_of_kept ι c.state writes le_rfl hkept hzero
    exact crossings_eq_empty_of_rate_eq_zero (le_antisymm hle (rate_nonneg ι c.state))

/-- **`theorem.hold.free`.** A hold `ι` is free exactly when `γ ⊆ ι`, so the free holds are the partitions from `γ`
up to the indiscrete one; and a hold is free exactly when it can be kept at budget zero. -/
theorem isFree_iff {X : Type*} (courses : Set (Course X)) (ι : Setoid X) :
    (IsFree courses ι ↔ stepPartition courses ≤ ι) ∧
      (IsFree courses ι ↔ ∀ c ∈ courses, ∃ writes : Fin c.steps → ℕ,
        KeptBy ι c.state writes ∧ (∑ t, (writes t : ℚ)) ≤ 0 * c.steps) :=
  ⟨(isFree_iff_forall_step courses ι).trans (stepPartition_le_iff courses ι).symm, isFree_iff_kept_at_zero courses ι⟩

end CT
