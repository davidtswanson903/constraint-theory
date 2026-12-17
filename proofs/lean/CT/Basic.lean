import Mathlib.Data.Setoid.Basic
import Mathlib.Data.Fintype.Card
import Mathlib.Algebra.Order.Field.Rat

/-!
# The objects

The objects the definitions display, each defined once under the paper's word, which every statement uses:
a description's grain and a formal theory (`term.theory`), properness (`term.proper`), a course, its crossings and
its rate (`term.hold`), the sole channel (`term.channel`) and the pairs a second description checks
(`theorem.record.certify` (c)). Partitions are Mathlib's `Setoid`s, ordered by refinement, so a finer partition is
smaller and the meet is the common refinement. This module proves nothing.
-/

namespace CT

universe u

/-- A description's grain is its kernel, the pairs it records alike (`term.theory`). -/
abbrev grain {X Y : Type*} (d : X → Y) : Setoid X := Setoid.ker d

/-- A formal theory: a grain on a set of candidates together with a verdict that depends on a candidate only through
its block (`term.theory`). -/
structure FormalTheory (X : Type*) where
  /-- The grain the theory judges at. -/
  grain : Setoid X
  /-- The verdict, `true` for admission. -/
  verdict : X → Bool
  /-- The verdict depends on a candidate only through its block. -/
  factors : ∀ x x', grain x x' → verdict x = verdict x'

/-- A formal theory's admitted class, the verdict's preimage of admission (`term.theory`). -/
def FormalTheory.admitted {X : Type*} (T : FormalTheory X) : Set X := {x | T.verdict x = true}

/-- A verdict is proper, about reality, when its rejected set is not empty (`term.proper`). -/
def IsProper {X : Type*} (v : X → Bool) : Prop := ∃ x, v x = false

open Classical in
/-- The steps of a course of `n` steps that cross a hold: those whose two states lie in different blocks
(`term.hold`). -/
noncomputable def crossings {X : Type*} (ι : Setoid X) {n : ℕ} (x : Fin (n + 1) → X) : Finset (Fin n) :=
  Finset.univ.filter fun t => ¬ ι (x t.castSucc) (x t.succ)

/-- A hold's rate on a course: its crossings per step of the span (`term.hold`). -/
noncomputable def rate {X : Type*} (ι : Setoid X) {n : ℕ} (x : Fin (n + 1) → X) : ℚ :=
  (crossings ι x).card / n

/-- Descriptions `d₀, …, dₖ` form the sole channel when each later one factors through the one before,
`dᵢ₊₁ = fᵢ ∘ dᵢ` (`term.channel`). -/
def SoleChannel {X : Type*} {k : ℕ} {Y : Fin (k + 1) → Type u} (d : (i : Fin (k + 1)) → X → Y i) : Prop :=
  ∀ i : Fin k, ∃ f : Y i.castSucc → Y i.succ, d i.succ = f ∘ d i.castSucc

/-- The pairs a second description `e` checks a description `d` on: those `d` merges and `e` separates, the pairs
in `ker d ∖ ker e` (`theorem.record.certify` (c)). -/
def checkedPairs {X Y Z : Type*} (e : X → Z) (d : X → Y) : Set (X × X) :=
  {p | d p.1 = d p.2 ∧ e p.1 ≠ e p.2}

end CT
