import Mathlib.Logic.Equiv.Basic
import CT.Orbit

/-!
# A join on words is not invariant under relabeling

`theorem.vocabulary.join` defines a join on words in its first sentence, and the definition here is that sentence:
two fields' theories each label their blocks with words, and a join on words pairs the blocks that carry one
word. A renaming of one field's words leaves its content, its kernel, as it was, by
`theorem.invariance.orbit` (`ker_comp_equiv`), and once there are two words some renaming changes the join: take a
block of each field, and swap the first block's word with the second's where they differ, or with another word where
they agree, so that the pair of blocks enters or leaves the join (`exists_swap_moves_pair`). That theories in two
fields can be joined only on their words without a typing they share, whether disclosed or carried by a common
formalism, is the display's construal.
-/

namespace CT

/-- A join on words, `theorem.vocabulary.join`'s first sentence: the pairs of blocks, one from each field, that their
labellings give one word. -/
def wordJoin {B₁ B₂ W : Type*} (ℓ₁ : B₁ → W) (ℓ₂ : B₂ → W) : Set (B₁ × B₂) := {p | ℓ₁ p.1 = ℓ₂ p.2}

/-- A renaming of one field's words leaves its content as it was: `ker (σ ∘ ℓ) = ker ℓ`, by
`theorem.invariance.orbit`. -/
theorem ker_comp_equiv {B W : Type*} (σ : W ≃ W) (ℓ : B → W) : Setoid.ker (σ ∘ ℓ) = Setoid.ker ℓ :=
  (ker_eq_of_eq_comp σ rfl).symm

/-- With two words, for any block of each field some renaming moves the pair across the join: swap the first block's
word with the second's where they differ, or with another word where they agree. -/
theorem exists_swap_moves_pair {B₁ B₂ W : Type*} [Nontrivial W] (ℓ₁ : B₁ → W) (ℓ₂ : B₂ → W) (b₁ : B₁) (b₂ : B₂) :
    ∃ σ : W ≃ W, ((b₁, b₂) ∈ wordJoin (σ ∘ ℓ₁) ℓ₂ ↔ (b₁, b₂) ∉ wordJoin ℓ₁ ℓ₂) := by
  classical
  by_cases h : ℓ₁ b₁ = ℓ₂ b₂
  · obtain ⟨w, hw⟩ := exists_ne (ℓ₁ b₁)
    refine ⟨Equiv.swap (ℓ₁ b₁) w, ?_⟩
    show Equiv.swap (ℓ₁ b₁) w (ℓ₁ b₁) = ℓ₂ b₂ ↔ ¬ ℓ₁ b₁ = ℓ₂ b₂
    rw [Equiv.swap_apply_left, ← h]
    exact iff_of_false hw (not_not.mpr rfl)
  · refine ⟨Equiv.swap (ℓ₁ b₁) (ℓ₂ b₂), ?_⟩
    show Equiv.swap (ℓ₁ b₁) (ℓ₂ b₂) (ℓ₁ b₁) = ℓ₂ b₂ ↔ ¬ ℓ₁ b₁ = ℓ₂ b₂
    rw [Equiv.swap_apply_left]
    exact iff_of_true rfl h

/-- **`theorem.vocabulary.join`**, its mathematical core, the second clause of its second sentence. A join on words
is not invariant under relabeling: some renaming `σ` of one field's words leaves its content as it was,
`ker (σ ∘ ℓ₁) = ker ℓ₁`, and changes the join. The display states the three hypotheses, "once there are two words
and each field has a block": `[Nontrivial W]`, at least two words, and `[Nonempty B₁]` and `[Nonempty B₂]`, a block
in each field. With one word every renaming is the identity and changes nothing, and with a field of no blocks the
join is empty under every renaming. -/
theorem exists_renaming_changes_wordJoin {B₁ B₂ W : Type*} [Nonempty B₁] [Nonempty B₂] [Nontrivial W]
    (ℓ₁ : B₁ → W) (ℓ₂ : B₂ → W) :
    ∃ σ : W ≃ W, Setoid.ker (σ ∘ ℓ₁) = Setoid.ker ℓ₁ ∧ wordJoin (σ ∘ ℓ₁) ℓ₂ ≠ wordJoin ℓ₁ ℓ₂ := by
  obtain ⟨b₁⟩ := ‹Nonempty B₁›
  obtain ⟨b₂⟩ := ‹Nonempty B₂›
  obtain ⟨σ, hσ⟩ := exists_swap_moves_pair ℓ₁ ℓ₂ b₁ b₂
  refine ⟨σ, ker_comp_equiv σ ℓ₁, fun heq => ?_⟩
  rw [heq] at hσ
  exact iff_not_self hσ

end CT
