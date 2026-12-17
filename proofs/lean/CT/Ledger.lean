import CT.Free

/-!
# The decay ledger, its mathematical core

`theorem.carrier.ledger` takes a claim that a substrate carries a constraint as a substrate partition `σ` refining
the constraint's partition `κ` over a span; that construal, and that the claim owes three entries, are the display's.
What is proved, by §6's steps: the first clause is the monotonicity of rate under refinement taken for a pair, since
a step that leaves a block of `κ` leaves the block of `σ` inside it (`theorem.hold.budget`); a substrate at rate zero
is free on its course in the sense of `theorem.hold.free`, never crossed (`isFree_of_rate_eq_zero`), and then neither
is the constraint; and a constraint that keeps its block along a course is constant across the substrate's states,
so every function of its block takes the same value at every step, whatever the substrate does.
-/

namespace CT

variable {X : Type*}

/-- **`theorem.carrier.ledger`**, its first clause. If `σ` refines `κ`, every crossing of `κ` is a crossing of `σ`,
so the constraint's drift is at most the substrate's rate. -/
theorem crossings_subset_and_drift_le {X : Type*} {σ κ : Setoid X} (h : σ ≤ κ) {n : ℕ} (x : Fin (n + 1) → X) :
    crossings κ x ⊆ crossings σ x ∧ rate κ x ≤ rate σ x :=
  crossings_subset_and_rate_le_of_le h x

/-- A substrate entered at rate zero is free on its course, in the sense of `theorem.hold.free`: an exact and unpaid
hold. -/
theorem isFree_of_rate_eq_zero {σ : Setoid X} {n : ℕ} {x : Fin (n + 1) → X} (h0 : rate σ x = 0) :
    IsFree {⟨n, x⟩} σ := by
  rintro c rfl
  exact crossings_eq_empty_of_rate_eq_zero h0

/-- **`theorem.carrier.ledger`**, the exempt substrate. A substrate entered at rate zero is never crossed, an exact and
unpaid hold, and the constraint it refines is never crossed either, so it adds no entry the constraint lacked. -/
theorem crossings_empty_of_rate_zero {X : Type*} {σ κ : Setoid X} (h : σ ≤ κ) {n : ℕ} (x : Fin (n + 1) → X)
    (h0 : rate σ x = 0) : crossings σ x = ∅ ∧ crossings κ x = ∅ := by
  have hσ : crossings σ x = ∅ := isFree_of_rate_eq_zero h0 ⟨n, x⟩ rfl
  exact ⟨hσ, Finset.subset_empty.mp (hσ ▸ (crossings_subset_and_drift_le h x).1)⟩

/-- **`theorem.carrier.ledger`**, the failed attribution. A constraint that keeps its block along a course takes the
same value in every record of it, whatever its substrate does: every function of the constraint's block is constant along
the course. -/
theorem block_function_const {X β : Type*} {κ : Setoid X} {n : ℕ} (x : Fin (n + 1) → X)
    (hkeep : ∀ t, κ (x 0) (x t)) (f : Quotient κ → β) (t : Fin (n + 1)) :
    f (Quotient.mk κ (x t)) = f (Quotient.mk κ (x 0)) :=
  congrArg f (Quotient.sound (κ.symm (hkeep t)))

end CT
