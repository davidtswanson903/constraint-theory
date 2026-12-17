import Mathlib.Data.Finset.Card
import CT.Basic

/-!
# Registerability

`theorem.record.registerable`: when every state at every time lies on some admitted course, no record of one time
exhibits a rejection, so the theory's constraint is registerable only by records of two times or more. The statement adds
that there is a time and a state, which the display assumes of courses. §5's proof: a one-time record, state `s` at
time `t`, is rejected only if no admitted course has `h(t) = s`, and by hypothesis one does; a record of no times is
matched by any admitted course (`not_rejectsRecord_of_card_le_one`).
-/

namespace CT

/-- A record of a course: the states registered at a finite set of times. -/
structure CourseRecord (T S : Type*) where
  /-- The times the record registers. -/
  times : Finset T
  /-- The state it registers at each. -/
  state : T → S

/-- A theory of courses with admitted class `A` rejects a record when no admitted course agrees with it at its
times: the record exhibits a rejection. -/
def RejectsRecord {T S : Type*} (A : Set (T → S)) (R : CourseRecord T S) : Prop :=
  ¬ ∃ h ∈ A, ∀ t ∈ R.times, h t = R.state t

/-- A record of at most one time exhibits no rejection when every state at every time lies on an admitted course:
at its one time an admitted course takes its state, and a record of no times any admitted course matches. -/
theorem not_rejectsRecord_of_card_le_one {T S : Type*} [Nonempty T] [Nonempty S] {A : Set (T → S)}
    (hA : ∀ t s, ∃ h ∈ A, h t = s) (R : CourseRecord T S) (hcard : R.times.card ≤ 1) : ¬ RejectsRecord A R := by
  intro hR
  rcases Nat.le_one_iff_eq_zero_or_eq_one.mp hcard with h0 | h1
  · obtain ⟨t⟩ := ‹Nonempty T›
    obtain ⟨s⟩ := ‹Nonempty S›
    obtain ⟨h, hmem, -⟩ := hA t s
    exact hR ⟨h, hmem, fun t' ht' => by simp [Finset.card_eq_zero.mp h0] at ht'⟩
  · obtain ⟨t, ht⟩ := Finset.card_eq_one.mp h1
    obtain ⟨h, hmem, hh⟩ := hA t (R.state t)
    exact hR ⟨h, hmem, fun t' ht' => by rw [ht, Finset.mem_singleton] at ht'; rw [ht', hh]⟩

/-- **`theorem.record.registerable`.** Let a theory's candidates be courses `h : T → S` with admitted class `A`. If
for every time `t` and state `s` some `h ∈ A` has `h(t) = s`, no one-time record exhibits a rejection, and the
theory's constraint is registerable only by records of two times or more. The display leaves to its definitions
that there is a time and a state, `[Nonempty T]` and `[Nonempty S]`, which a record of a course supplies: the record
registers a course's states, and the courses are term.hold's, "one state obtaining at each step" of a span. Without
them a record of no times is rejected when `A` is empty. -/
theorem two_le_card_of_rejects {T S : Type*} [Nonempty T] [Nonempty S] (A : Set (T → S))
    (hA : ∀ t s, ∃ h ∈ A, h t = s) (R : CourseRecord T S) (hR : RejectsRecord A R) : 2 ≤ R.times.card := by
  by_contra hlt
  exact not_rejectsRecord_of_card_le_one hA R (by omega) hR

end CT
