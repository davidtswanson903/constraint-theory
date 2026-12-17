import Mathlib.Order.Minimal
import Mathlib.Order.Preorder.Finite
import Mathlib.Data.Fintype.Card
import Mathlib.Basic.Finite.Prod
import Mathlib.Tactic.FinCases
import Mathlib.Tactic.NormNum
import CT.Budget

/-!
# The world need not single out one individuation

`theorem.hold.sustainable`, by Appendix A's proof. The sustainable holds at a budget are closed under coarsening by
the second half of `theorem.hold.budget` (`sustainable_of_le`). A step stays inside a block of `ι ∧ ι′` exactly when
it stays inside a block of each, so the crossings of a common refinement are the union of its members' crossings
(`crossings_inf`). Every sustainable hold lies above a minimal one (`exists_minimal_le`). Appendix A has this from the
finiteness of the partition lattice; term.hold puts no size on the states, so the proof here spends instead the
finitely many states a course visits, and the criterion holds on any set of states. A hold's crossings depend only on
how it divides the visited states: met with the partition that keeps them together and puts every other state alone
(`onCourse`), a hold keeps its crossings (`rate_inf_onCourse`), and the holds below that partition are finitely many,
each fixed by how it divides the visited states (`finite_Iic_onCourse`), so a sustainable hold has a minimal
sustainable hold below it. If the common refinement of the minimal ones is sustainable, it lies below every
member and is the finest (`isLeast_sInf_minimal`), and if a finest member exists it is the only minimal one, so the
common refinement of the minimal ones is that member (`sInf_minimal_eq_of_isLeast`). The three-point case: on the
course `a, b, c` the cuts `{a | bc}` and `{ab | c}` are crossed once each, at a budget of one crossing per two steps,
and their common refinement at both steps, so no sustainable hold refines both (`three_points_no_finest`). No smaller
case exists: on two points every partition is the discrete or the indiscrete one, a chain, and over one step the
pooled crossings of holds are those of one of them (`exists_finest_of_small`). Taken on the states a course visits,
the smallest case holds too: on a set of states of any size, a course that visits two states has a finest sustainable
hold, since a hold that separates them is crossed wherever the discrete partition is
(`exists_finest_of_two_states`). The budget is at least zero where the display assumes it. The three-point case is
the paper's Figure 2.
-/

namespace CT

variable {X : Type*}

/-- A hold is sustainable at budget `B` on a course when `rate(ι) ≤ B` (`theorem.hold.sustainable`). -/
def Sustainable {n : ℕ} (x : Fin (n + 1) → X) (B : ℚ) (ι : Setoid X) : Prop := rate ι x ≤ B

/-- **`theorem.hold.sustainable`**, closure under coarsening. -/
theorem sustainable_of_le {X : Type*} {n : ℕ} (x : Fin (n + 1) → X) (B : ℚ) {ι ι' : Setoid X}
    (h : Sustainable x B ι) (hle : ι ≤ ι') : Sustainable x B ι' :=
  (crossings_subset_and_rate_le_of_le hle x).2.trans h

/-- **`theorem.hold.sustainable`**, the reason common refinement is not closed in general: the crossings of a
common refinement are the union of its members' crossings. -/
theorem crossings_inf {X : Type*} (ι ι' : Setoid X) {n : ℕ} (x : Fin (n + 1) → X) :
    crossings (ι ⊓ ι') x = crossings ι x ∪ crossings ι' x := by
  ext t
  simp only [crossings, Finset.mem_filter, Finset.mem_univ, true_and, Finset.mem_union]
  exact Setoid.inf_iff_and.not.trans not_and_or

/-- The partition that keeps the states a course visits in one block and puts every other state in a block of its
own. -/
def onCourse {n : ℕ} (x : Fin (n + 1) → X) : Setoid X where
  r u v := (u ∈ Set.range x ∧ v ∈ Set.range x) ∨ u = v
  iseqv := by
    refine ⟨fun _ => Or.inr rfl, ?_, ?_⟩
    · rintro u v (h | rfl)
      · exact Or.inl h.symm
      · exact Or.inr rfl
    · rintro u v w (⟨hu, hv⟩ | rfl) (⟨hv', hw⟩ | rfl)
      · exact Or.inl ⟨hu, hw⟩
      · exact Or.inl ⟨hu, hv⟩
      · exact Or.inl ⟨hv', hw⟩
      · exact Or.inr rfl

/-- The course never crosses `onCourse x`: both states of each of its steps are states it visits. -/
theorem crossings_onCourse {n : ℕ} (x : Fin (n + 1) → X) : crossings (onCourse x) x = ∅ := by
  ext t
  simp only [crossings, Finset.mem_filter, Finset.mem_univ, true_and, Finset.notMem_empty, iff_false, not_not]
  exact Or.inl ⟨⟨_, rfl⟩, ⟨_, rfl⟩⟩

/-- Splitting every unvisited state off adds no crossing: a hold met with `onCourse x` is crossed where the hold is,
so its rate is the hold's. -/
theorem rate_inf_onCourse (ι : Setoid X) {n : ℕ} (x : Fin (n + 1) → X) : rate (ι ⊓ onCourse x) x = rate ι x := by
  rw [rate, rate, crossings_inf, crossings_onCourse, Finset.union_empty]

/-- A hold below `onCourse x` refines any hold that joins every pair of visited states it joins: every other pair it
joins is a state with itself. -/
theorem le_of_le_onCourse {n : ℕ} {x : Fin (n + 1) → X} {ρ σ : Setoid X} (hρ : ρ ≤ onCourse x)
    (h : ∀ i j, ρ (x i) (x j) → σ (x i) (x j)) : ρ ≤ σ := by
  intro u v huv
  rcases hρ huv with ⟨⟨i, rfl⟩, ⟨j, rfl⟩⟩ | rfl
  · exact h i j huv
  · exact σ.refl _

/-- The holds below `onCourse x` are finitely many: each is fixed by how it divides the visited states, a relation on
the course's `n + 1` times. -/
theorem finite_Iic_onCourse {n : ℕ} (x : Fin (n + 1) → X) : (Set.Iic (onCourse x)).Finite := by
  have : Finite (Set.Iic (onCourse x)) :=
    Finite.of_injective (fun ρ : Set.Iic (onCourse x) => fun i j : Fin (n + 1) => ρ.1 (x i) (x j))
      fun ρ σ h => Subtype.ext (le_antisymm
        (le_of_le_onCourse ρ.2 fun i j => (congrFun (congrFun h i) j).mp)
        (le_of_le_onCourse σ.2 fun i j => (congrFun (congrFun h i) j).mpr))
  exact Set.toFinite _

/-- Every sustainable hold lies above a minimal one. Met with `onCourse x`, a sustainable hold stays sustainable; the
sustainable holds below `onCourse x` are finitely many, so one below it is minimal among them, and so among all
sustainable holds, since a sustainable hold below it lies below `onCourse x` too. -/
theorem exists_minimal_le {n : ℕ} (x : Fin (n + 1) → X) (B : ℚ) {ι : Setoid X}
    (h : Sustainable x B ι) : ∃ ι₀ ≤ ι, Minimal (Sustainable x B) ι₀ := by
  have hs : (Set.Iic (onCourse x) ∩ {ρ | Sustainable x B ρ}).Finite :=
    (finite_Iic_onCourse x).subset Set.inter_subset_left
  have hmem : ι ⊓ onCourse x ∈ Set.Iic (onCourse x) ∩ {ρ | Sustainable x B ρ} :=
    ⟨Set.mem_Iic.mpr inf_le_right, show rate _ x ≤ B from (rate_inf_onCourse ι x).trans_le h⟩
  obtain ⟨ι₀, hle, hmin⟩ := hs.exists_le_minimal hmem
  exact ⟨ι₀, hle.trans inf_le_left, hmin.prop.2, fun σ hσ hσle => hmin.2 ⟨hσle.trans hmin.prop.1, hσ⟩ hσle⟩

/-- If the common refinement of the minimal sustainable holds is sustainable, it lies below every minimal one and so
below every sustainable hold: it is the finest. -/
theorem isLeast_sInf_minimal {n : ℕ} (x : Fin (n + 1) → X) (B : ℚ)
    (h : Sustainable x B (sInf {ι | Minimal (Sustainable x B) ι})) :
    IsLeast {ι | Sustainable x B ι} (sInf {ι | Minimal (Sustainable x B) ι}) := by
  refine ⟨h, fun ι hι => ?_⟩
  obtain ⟨ι₀, hle, hmin⟩ := exists_minimal_le x B hι
  exact (sInf_le (show ι₀ ∈ {ι | Minimal (Sustainable x B) ι} from hmin)).trans hle

/-- A finest sustainable hold is the only minimal one, so the common refinement of the minimal ones is that hold. -/
theorem sInf_minimal_eq_of_isLeast {n : ℕ} {x : Fin (n + 1) → X} {B : ℚ} {μ : Setoid X}
    (hμ : IsLeast {ι | Sustainable x B ι} μ) : sInf {ι | Minimal (Sustainable x B) ι} = μ := by
  have hset : {ι | Minimal (Sustainable x B) ι} = {μ} := by
    ext ι
    refine ⟨fun hι => le_antisymm (hι.2 hμ.1 (hμ.2 hι.1)) (hμ.2 hι.1), ?_⟩
    rintro rfl
    exact ⟨hμ.1, fun y hy _ => hμ.2 hy⟩
  rw [hset, sInf_singleton]

/-- **`theorem.hold.sustainable`**, the criterion. The sustainable holds have one finest member exactly when the
common refinement of all the minimal ones, those with no sustainable proper refinement, is itself sustainable. -/
theorem exists_isLeast_iff_sInf_minimal {X : Type*} {n : ℕ} (x : Fin (n + 1) → X) (B : ℚ) :
    (∃ μ, IsLeast {ι | Sustainable x B ι} μ) ↔ Sustainable x B (sInf {ι | Minimal (Sustainable x B) ι}) := by
  refine ⟨fun ⟨μ, hμ⟩ => ?_, fun h => ⟨_, isLeast_sInf_minimal x B h⟩⟩
  rw [sInf_minimal_eq_of_isLeast hμ]
  exact hμ.1

/-- The cut `{a | bc}` of the three points `a, b, c`, written `0, 1, 2`. -/
def firstCut : Setoid (Fin 3) := Setoid.ker fun i => decide (i = 0)

/-- The cut `{ab | c}` of the three points `a, b, c`, written `0, 1, 2`. -/
def lastCut : Setoid (Fin 3) := Setoid.ker fun i => decide (i = 2)

/-- The course `a, b, c` crosses `{a | bc}` at its first step alone. -/
theorem crossings_firstCut : crossings (n := 2) firstCut id = {0} := by
  have h01 : ¬ firstCut 0 1 := by rw [firstCut, Setoid.ker_def]; decide
  have h12 : firstCut 1 2 := by rw [firstCut, Setoid.ker_def]; decide
  ext t
  fin_cases t <;> simp [crossings, h01, h12]

/-- The course `a, b, c` crosses `{ab | c}` at its second step alone. -/
theorem crossings_lastCut : crossings (n := 2) lastCut id = {1} := by
  have h01 : lastCut 0 1 := by rw [lastCut, Setoid.ker_def]; decide
  have h12 : ¬ lastCut 1 2 := by rw [lastCut, Setoid.ker_def]; decide
  ext t
  fin_cases t <;> simp [crossings, h01, h12]

/-- Each cut is crossed once in two steps, within the budget of one crossing per two steps. -/
theorem sustainable_cuts : Sustainable (n := 2) id (1 / 2) firstCut ∧ Sustainable (n := 2) id (1 / 2) lastCut := by
  refine ⟨?_, ?_⟩ <;> simp [Sustainable, rate, crossings_firstCut, crossings_lastCut]

/-- A hold refining both cuts refines their common refinement `{a | b | c}`, which the course crosses at both steps,
so it is crossed twice in two steps and is not sustainable at one crossing per two steps. -/
theorem not_sustainable_of_le_cuts {μ : Setoid (Fin 3)} (h₁ : μ ≤ firstCut) (h₂ : μ ≤ lastCut) :
    ¬ Sustainable (n := 2) id (1 / 2) μ := by
  have hmeet : crossings (n := 2) (firstCut ⊓ lastCut) id = Finset.univ := by
    rw [crossings_inf, crossings_firstCut, crossings_lastCut]
    decide
  have hμ : crossings (n := 2) μ id = Finset.univ :=
    Finset.eq_univ_of_forall fun t => (crossings_subset_of_le (le_inf h₁ h₂) id) (hmeet ▸ Finset.mem_univ t)
  intro hs
  unfold Sustainable rate at hs
  rw [hμ, Finset.card_univ, Fintype.card_fin] at hs
  norm_num at hs

/-- **`theorem.hold.sustainable`**, the smallest case without a finest member. Take the course `a, b, c` at a budget
of one crossing per two steps: `{a | bc}` and `{ab | c}` are each crossed once, and their common refinement
`{a | b | c}` twice, so the sustainable holds have no finest member. -/
theorem three_points_no_finest :
    ¬ ∃ μ, IsLeast {ι : Setoid (Fin 3) | Sustainable (n := 2) id (1 / 2) ι} μ := by
  rintro ⟨μ, hμ, hleast⟩
  exact not_sustainable_of_le_cuts (hleast sustainable_cuts.1) (hleast sustainable_cuts.2) hμ

/-- The indiscrete partition is never crossed, so it is sustainable at every budget of at least zero. -/
theorem sustainable_top {n : ℕ} (x : Fin (n + 1) → X) {B : ℚ} (hB : 0 ≤ B) : Sustainable x B ⊤ := by
  have : crossings (⊤ : Setoid X) x = ∅ := by
    simp [crossings, Setoid.top_def]
  simp [Sustainable, rate, this, hB]

/-- On at most two points every partition is the discrete or the indiscrete one: a partition that separates two
points separates the only two there are. -/
theorem eq_bot_or_eq_top_of_card_le_two [Fintype X] (hX : Fintype.card X ≤ 2) (ι : Setoid X) :
    ι = ⊥ ∨ ι = ⊤ := by
  classical
  by_cases hall : ∀ a b, ι a b
  · exact Or.inr (Setoid.eq_top_iff.mpr hall)
  push Not at hall
  obtain ⟨a, b, hab⟩ := hall
  have hne : a ≠ b := fun h => hab (h ▸ ι.refl a)
  have two : ∀ w, w = a ∨ w = b := by
    intro w
    by_contra hw
    push Not at hw
    have : ({a, b, w} : Finset X).card = 3 := by
      rw [Finset.card_insert_of_notMem (by simp [hne, hw.1.symm]), Finset.card_pair hw.2.symm]
    exact absurd (this ▸ Finset.card_le_univ _) (by omega)
  refine Or.inl (le_bot_iff.mp fun {u v} huv => ?_)
  rw [Setoid.bot_def]
  by_contra huv'
  rcases two u with rfl | rfl <;> rcases two v with rfl | rfl
  · exact huv' rfl
  · exact hab huv
  · exact hab (ι.symm huv)
  · exact huv' rfl

/-- Over a single step, the common refinement of the sustainable holds is crossed only where one of them is, so it is
sustainable: the pooled crossings of holds are those of one of them. -/
theorem sustainable_sInf_of_steps_le_one {n : ℕ} (x : Fin (n + 1) → X) {B : ℚ} (hB : 0 ≤ B) (hn : n ≤ 1) :
    Sustainable x B (sInf {ι | Sustainable x B ι}) := by
  have : Subsingleton (Fin n) := Fin.subsingleton_iff_le_one.mpr hn
  by_cases hempty : crossings (sInf {ι | Sustainable x B ι}) x = ∅
  · show rate _ x ≤ B
    rw [rate, hempty]
    simpa using hB
  obtain ⟨t, ht⟩ := Finset.nonempty_iff_ne_empty.mpr hempty
  have hcross : ∃ ι, Sustainable x B ι ∧ ¬ ι (x t.castSucc) (x t.succ) := by
    simp only [crossings, Finset.mem_filter, Finset.mem_univ, true_and] at ht
    by_contra hc
    push Not at hc
    exact ht (Setoid.sInf_iff.mpr fun ι hι => hc ι hι)
  obtain ⟨ι, hι, hιt⟩ := hcross
  have hsub : crossings (sInf {ι | Sustainable x B ι}) x ⊆ crossings ι x := by
    intro t' _
    rw [Subsingleton.elim t' t]
    simpa [crossings] using hιt
  exact (div_le_div_of_nonneg_right (by exact_mod_cast Finset.card_le_card hsub) (Nat.cast_nonneg n)).trans hι

/-- **`theorem.hold.sustainable`**, why three points are the fewest: on at most two points, or over a single step,
the sustainable holds at a budget of at least zero have a finest member. The display's points are the states of `X`,
`Fintype.card X ≤ 2`, and the statement adds the course of one step, `n ≤ 1`. The display leaves `0 ≤ B` to the
definition of a budget in theorem.hold.budget, at most B writes per step, which a count of writes never puts below
zero; at a negative budget no hold is sustainable, so none is finest even on one point. -/
theorem exists_finest_of_small {X : Type*} [Fintype X] {n : ℕ} (x : Fin (n + 1) → X) {B : ℚ} (hB : 0 ≤ B)
    (hsmall : Fintype.card X ≤ 2 ∨ n ≤ 1) : ∃ μ, IsLeast {ι | Sustainable x B ι} μ := by
  rcases hsmall with hX | hn
  · by_cases hbot : Sustainable x B ⊥
    · exact ⟨⊥, hbot, fun _ _ => bot_le⟩
    refine ⟨⊤, sustainable_top x hB, fun ι hι => ?_⟩
    rcases eq_bot_or_eq_top_of_card_le_two hX ι with rfl | rfl
    · exact absurd hι hbot
    · exact le_rfl
  · exact ⟨_, sustainable_sInf_of_steps_le_one x hB hn, fun ι hι => sInf_le hι⟩

/-- On a course that visits at most two states, among any three of its times two visiting one state, a hold that
separates two visited states is crossed wherever the discrete partition is: a step that moves goes between those two
states. -/
theorem crossings_bot_subset_of_two_states {n : ℕ} {x : Fin (n + 1) → X}
    (hx : ∀ i j k, x i = x j ∨ x i = x k ∨ x j = x k) {ι : Setoid X} {i j : Fin (n + 1)}
    (hij : ¬ ι (x i) (x j)) : crossings ⊥ x ⊆ crossings ι x := by
  have hne : x i ≠ x j := fun h => hij (h ▸ ι.refl _)
  have visited : ∀ k, x k = x i ∨ x k = x j := fun k => by
    rcases hx i j k with h | h | h
    · exact absurd h hne
    · exact Or.inl h.symm
    · exact Or.inr h.symm
  intro t ht
  simp only [crossings, Finset.mem_filter, Finset.mem_univ, true_and, Setoid.bot_def] at ht ⊢
  intro hι
  rcases visited t.castSucc with ha | ha <;> rcases visited t.succ with hb | hb <;> rw [ha, hb] at ht hι
  · exact ht rfl
  · exact hij hι
  · exact hij (ι.symm hι)
  · exact ht rfl

/-- `theorem.hold.sustainable`'s smallest case taken on the states a course visits: a course that
visits at most two states has a finest sustainable hold at every budget of at least zero, on a set of states of any
size. If the discrete partition is sustainable it is the finest. If not, no sustainable hold separates two visited
states, since it would be crossed wherever the discrete partition is, so `onCourse x`, never crossed, lies below
every sustainable hold. -/
theorem exists_finest_of_two_states {X : Type*} {n : ℕ} (x : Fin (n + 1) → X) {B : ℚ} (hB : 0 ≤ B)
    (hx : ∀ i j k, x i = x j ∨ x i = x k ∨ x j = x k) : ∃ μ, IsLeast {ι | Sustainable x B ι} μ := by
  by_cases hbot : Sustainable x B ⊥
  · exact ⟨⊥, hbot, fun _ _ => bot_le⟩
  refine ⟨onCourse x, ?_, fun ι hι => le_of_le_onCourse le_rfl fun i j _ => ?_⟩
  · show rate _ x ≤ B
    rw [rate, crossings_onCourse]
    simpa using hB
  · by_contra hnot
    have hcard := Finset.card_le_card (crossings_bot_subset_of_two_states hx hnot)
    exact hbot ((div_le_div_of_nonneg_right (by exact_mod_cast hcard) (Nat.cast_nonneg n)).trans hι)

end CT
