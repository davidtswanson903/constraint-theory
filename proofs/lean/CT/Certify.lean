import Mathlib.Order.Interval.Set.Defs
import CT.Basic

/-!
# What a record cannot certify

`theorem.record.certify`'s three parts, by §5's proof: (a) merged candidates have the same output, and a function of
the output takes the same value on both (`comp_eq_of_merges`); (b) a grain is consistent with a verdict observed on
every candidate exactly when the verdict is constant on its blocks, which is to refine `ker v`, so the consistent
grains are the interval up to `ker v` (`consistent_grains_eq_Iic`); (c) a second description checks a first on the
pairs the first merges and the second separates, `ker d ∖ ker e` (`checkedPairs_eq_ker_diff`), which is empty when
the grains coincide (`checkedPairs_eq_empty_of_ker_eq`), empty for a description beside itself (`checkedPairs_self`),
and not the same both ways for a constant description beside one that separates (`exists_checkedPairs_ne_swap`).
-/

namespace CT

/-- **`theorem.record.certify`** (a). No function of a description's outputs separates two candidates the
description merges. -/
theorem comp_eq_of_merges {X Y Z : Type*} (d : X → Y) (f : Y → Z) {x x' : X} (h : d x = d x') :
    f (d x) = f (d x') := by
  rw [h]

/-- **`theorem.record.certify`** (b). The grains consistent with a verdict `v` observed on every candidate are
exactly the partitions that refine `ker v`, the interval from the discrete partition up to `ker v` in the partition
lattice. -/
theorem consistent_grains_eq_Iic {X : Type*} (v : X → Bool) :
    {g : Setoid X | ∀ x x', g x x' → v x = v x'} = Set.Iic (Setoid.ker v) := by
  ext g
  exact ⟨fun h x x' hg => h x x' hg, fun h x x' hg => h hg⟩

/-- `theorem.record.certify` (c), the size of a check: `e` checks `d` on the pairs in `ker d ∖ ker e`. -/
theorem checkedPairs_eq_ker_diff {X Y Z : Type*} (e : X → Z) (d : X → Y) :
    checkedPairs e d = {p | Setoid.ker d p.1 p.2 ∧ ¬ Setoid.ker e p.1 p.2} :=
  rfl

/-- `theorem.record.certify` (c): descriptions that share a grain check each other nowhere, since a pair one merges
the other merges too. -/
theorem checkedPairs_eq_empty_of_ker_eq {X Y Z : Type*} (e : X → Z) (d : X → Y)
    (h : Setoid.ker d = Setoid.ker e) : checkedPairs e d = ∅ ∧ checkedPairs d e = ∅ := by
  have same : ∀ x x', d x = d x' ↔ e x = e x' := Setoid.ext_iff.mp h
  refine ⟨Set.eq_empty_of_forall_notMem fun p hp => hp.2 ((same _ _).mp hp.1),
    Set.eq_empty_of_forall_notMem fun p hp => hp.2 ((same _ _).mpr hp.1)⟩

/-- `theorem.record.certify` (c): no description checks itself. -/
theorem checkedPairs_self {X Y : Type*} (d : X → Y) : checkedPairs d d = ∅ :=
  Set.eq_empty_of_forall_notMem fun _ hp => hp.2 hp.1

/-- `theorem.record.certify` (c): checking is not symmetric. A constant description and one that separates two
candidates: the second checks the first on the pair, and the first checks the second nowhere. -/
theorem exists_checkedPairs_ne_swap :
    ∃ (X : Type) (d e : X → Bool), checkedPairs e d ≠ checkedPairs d e := by
  refine ⟨Bool, fun _ => true, id, fun h => ?_⟩
  have hp : (true, false) ∈ checkedPairs id (fun _ : Bool => true) := ⟨rfl, Bool.true_eq_false_eq_False⟩
  rw [h] at hp
  exact hp.2 rfl

/-- **`theorem.record.certify`** (c). A second description `e` checks a description `d` exactly on the pairs in
`ker d ∖ ker e`, so descriptions that share a grain check each other nowhere, no description checks itself, and
checking is not symmetric. -/
theorem checkedPairs_props :
    (∀ {X Y Z : Type} (e : X → Z) (d : X → Y), checkedPairs e d = {p | Setoid.ker d p.1 p.2 ∧ ¬ Setoid.ker e p.1 p.2}) ∧
    (∀ {X Y Z : Type} (e : X → Z) (d : X → Y), Setoid.ker d = Setoid.ker e → checkedPairs e d = ∅ ∧ checkedPairs d e = ∅) ∧
    (∀ {X Y : Type} (d : X → Y), checkedPairs d d = ∅) ∧
    ∃ (X : Type) (d e : X → Bool), checkedPairs e d ≠ checkedPairs d e :=
  ⟨checkedPairs_eq_ker_diff, checkedPairs_eq_empty_of_ker_eq, checkedPairs_self, exists_checkedPairs_ne_swap⟩

end CT
