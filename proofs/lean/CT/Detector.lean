import Mathlib.Algebra.Group.Action.Defs
import Mathlib.Order.Bounds.Defs
import CT.Basic

/-!
# The detector

`theorem.redescription.detector`, as its display states it and its proof in Appendix A uses it: the group acts on
the cases, and through them on their partitions, `g·π = {g[B] : B ∈ π}`. An action on the partitions alone would
not do: an action of the group of two elements that swaps the discrete and the indiscrete
partitions of three cases and fixes the others leaves three fixed partitions below a constant outcome's kernel, none
of them coarsest. Appendix A's proof, step by step: each `g` is a bijection of the cases, so `π ⊆ π′` exactly when
`g·π ⊆ g·π′` (`moveBlocks_mono`, with `g⁻¹` undoing `g`, `moveBlocks_inv_cancel`), which makes `g` an automorphism of
the partition lattice; the discrete partition is fixed and refines `ker o` (`bot_mem_fixed_le_ker`); the join of the
fixed partitions refining `ker o` refines it, since `ker o` lies above each and the join is the least partition that
does; it is fixed, because each `g` fixes every member and so fixes their join (`sSup_isFixedBy`); so it is a member
and lies above every member. No step spends the finiteness of the cases.
-/

namespace CT

variable {C G : Type*} [Group G] [MulAction G C]

/-- A group element moves a partition of the cases by moving its blocks, `g·π = {g[B] : B ∈ π}`: two cases share a
block of `g·π` when their preimages under `g` share a block of `π`. -/
def moveBlocks (g : G) (π : Setoid C) : Setoid C :=
  Setoid.comap (fun c => g⁻¹ • c) π

/-- A partition of the cases that every element of the group fixes. -/
def IsFixedBy (G : Type*) {C : Type*} [Group G] [MulAction G C] (π : Setoid C) : Prop :=
  ∀ g : G, moveBlocks g π = π

/-- Moving blocks keeps refinement: if `π ⊆ π′`, then `g·π ⊆ g·π′`. -/
theorem moveBlocks_mono (g : G) {π π' : Setoid C} (h : π ≤ π') : moveBlocks g π ≤ moveBlocks g π' :=
  fun {_ _} hab => h hab

/-- `g` undoes `g⁻¹`: `g·(g⁻¹·π) = π`, so each `g` is a bijection of the partitions. -/
theorem moveBlocks_inv_cancel (g : G) (π : Setoid C) : moveBlocks g (moveBlocks g⁻¹ π) = π := by
  ext a b
  show π ((g⁻¹)⁻¹ • g⁻¹ • a) ((g⁻¹)⁻¹ • g⁻¹ • b) ↔ π a b
  rw [inv_inv, smul_inv_smul, smul_inv_smul]

/-- The discrete partition is fixed by every `g` and refines `ker o`, so the fixed partitions refining `ker o` are
not none. -/
theorem bot_mem_fixed_le_ker {O : Type*} (o : C → O) :
    (⊥ : Setoid C) ∈ {π : Setoid C | IsFixedBy G π ∧ π ≤ Setoid.ker o} := by
  refine ⟨fun g => ?_, bot_le⟩
  ext a b
  show g⁻¹ • a = g⁻¹ • b ↔ a = b
  exact ⟨fun h => by simpa using congrArg (g • ·) h, fun h => h ▸ rfl⟩

/-- The join of fixed partitions is fixed: each `g` fixes every member, so the join lies below its own image under
every `g`, and applying `g` to that inequality for `g⁻¹` gives the other way. -/
theorem sSup_isFixedBy {F : Set (Setoid C)} (hF : ∀ π ∈ F, IsFixedBy G π) : IsFixedBy G (sSup F) := by
  have below : ∀ g : G, sSup F ≤ moveBlocks g (sSup F) := fun g =>
    sSup_le fun π hπ => (hF π hπ g) ▸ moveBlocks_mono g (le_sSup hπ)
  intro g
  refine le_antisymm ?_ (below g)
  have := moveBlocks_mono g (below g⁻¹)
  rwa [moveBlocks_inv_cancel] at this

/-- **`theorem.redescription.detector`**, the whole display, with G acting on the cases. Let `C` be a finite set of
cases, `G` the group the admissible redescriptions generate, acting on the cases and through them on their partitions, and
`o : C → O` an outcome. Among the partitions of `C` that `G` fixes and that refine `ker o`, there is a unique coarsest
one, their join. With an action on the partitions alone the statement fails; the action on the cases is the one
the display states and its proof uses. -/
theorem isGreatest_sSup_fixed_le_ker {C O G : Type*} [Finite C] [Group G] [MulAction G C] (o : C → O) :
    IsGreatest {π : Setoid C | IsFixedBy G π ∧ π ≤ Setoid.ker o}
      (sSup {π : Setoid C | IsFixedBy G π ∧ π ≤ Setoid.ker o}) :=
  ⟨⟨sSup_isFixedBy fun _ hπ => hπ.1, sSup_le fun _ hπ => hπ.2⟩, fun _ hπ => le_sSup hπ⟩

end CT
