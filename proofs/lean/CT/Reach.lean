import Mathlib.Logic.Relation
import Mathlib.Topology.MetricSpace.Defs
import Mathlib.Algebra.Order.Archimedean.Real.Basic
import Mathlib.Data.Finset.Card
import Mathlib.Data.Fintype.Basic
import Mathlib.Data.List.ChainOfFn
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Linarith
import CT.Coarsening

/-!
# The minimal constraint theory of reality

`term.reach.theory`'s objects and the five results §3 derives from situatedness and finite reach. Sites carry a
metric, an event pairs a site with a real time, and a description at an event is a map on assignments. The proofs
follow §3's steps:

* cones grow along reach, by transitivity, so a combination of descriptions made in a cone registers only the cone
  (`identity.reach.composition`);
* a chain of `k` hops spans at most `kr`, by the triangle inequality, and takes at least `kτ`
  (`exists_hops_of_reach`), so whatever reaches a site over a span `Δ` lies within `(r/τ)Δ` of it
  (`theorem.reach.horizon`);
* if `e′` lies outside `C(e)`, change an assignment at `e′` alone: the two agree on the cone, so every description at
  `e` records them alike (`mem_cone_of_fixes`), and the horizon puts the present elsewhere outside every cone
  (`theorem.reach.present`);
* cutting the loops out of a chain's sites leaves its distinct sites, each within `r` of the one before, so any two of
  the chain's sites lie within `(m − 1) r` of each other, `m` the number of distinct sites
  (`dist_le_card_toFinset_sub_one_mul`), and sites farther apart than `r` need `⌈ρ/r⌉ − 1` sites between them
  (`theorem.reach.mediation` (a)); along the sole channel, `identity.regress.coarsening` link by link grows the kernel
  up the chain (`ker_le_ker_of_le_of_soleChannel`, `theorem.reach.mediation` (b));
* self-correction is the present's theorem and its lag for a system, and (b) of mediation for its chain
  (`theorem.reach.correction`).
-/

namespace CT

universe u

/-- An event pairs a site with a time (`term.reach.theory`). -/
abbrev Event (S : Type*) := S × ℝ

/-- An arrangement's hops: `hop e' e` says that what is at `e'` bears directly on `e` (`term.reach.theory`). -/
structure Arrangement (S : Type*) where
  /-- The hops between events. -/
  hop : Event S → Event S → Prop

variable {S : Type*}

/-- Reach, `≼`, the reflexive and transitive closure of the hops (`term.reach.theory`). -/
def Arrangement.reach (A : Arrangement S) : Event S → Event S → Prop := Relation.ReflTransGen A.hop

/-- The cone of an event, the events that reach it, `C(e) = {e' : e' ≼ e}` (`term.reach.theory`). -/
def Arrangement.cone (A : Arrangement S) (e : Event S) : Set (Event S) := {e' | A.reach e' e}

/-- Finite reach: bounds `r, τ > 0` such that every hop `(s', t') → (s, t)` has `ρ(s', s) ≤ r` and `t − t' ≥ τ`
(`term.reach.theory`). -/
def Arrangement.FiniteReach [MetricSpace S] (A : Arrangement S) (r τ : ℝ) : Prop :=
  0 < r ∧ 0 < τ ∧ ∀ e' e, A.hop e' e → dist e'.1 e.1 ≤ r ∧ τ ≤ e.2 - e'.2

/-- Situatedness for a description made at an event: it registers only the event's cone, `d(w) = g(w|C(e))` for some
`g` (`term.reach.theory`). -/
def Arrangement.Situated {V Y : Type*} (A : Arrangement S) (e : Event S) (d : (Event S → V) → Y) : Prop :=
  ∃ g : (A.cone e → V) → Y, ∀ w, d w = g fun e' => w e'

/-- A description fixes the value at an event when every two assignments it records alike agree there
(`term.reach.theory`). -/
def Fixes {V Y : Type*} (d : (Event S → V) → Y) (e' : Event S) : Prop :=
  ∀ w w' : Event S → V, d w = d w' → w e' = w' e'

/-- **`identity.reach.composition`**, its first sentence. If `e' ≼ e`, then `C(e') ⊆ C(e)`. -/
theorem cone_subset_cone_of_reach {A : Arrangement S} {e' e : Event S} (h : A.reach e' e) :
    A.cone e' ⊆ A.cone e :=
  fun _ he'' => Relation.ReflTransGen.trans he'' h

/-- **`identity.reach.composition`**, its second sentence. A combination `h(d₁, …, dₖ)` of descriptions made at
events in `C(e)` registers only `C(e)`, and situatedness admits it as a description at `e`. -/
theorem situated_combination {A : Arrangement S} {V Y Z : Type*} {k : ℕ} {e : Event S} (es : Fin k → Event S)
    (hes : ∀ i, es i ∈ A.cone e) (ds : Fin k → (Event S → V) → Y) (hds : ∀ i, A.Situated (es i) (ds i))
    (h : (Fin k → Y) → Z) : A.Situated e fun w => h fun i => ds i w := by
  choose g hg using hds
  refine ⟨fun u => h fun i => g i fun e'' => u ⟨e'', cone_subset_cone_of_reach (hes i) e''.2⟩, fun w => ?_⟩
  exact congrArg h (funext fun i => hg i w)

/-- `theorem.reach.horizon`'s step: under finite reach a chain of `k` hops spans at most `kr`, by the triangle
inequality, and takes at least `kτ`. -/
theorem exists_hops_of_reach [MetricSpace S] {A : Arrangement S} {r τ : ℝ} (hA : A.FiniteReach r τ)
    {e' e : Event S} (h : A.reach e' e) : ∃ k : ℕ, dist e'.1 e.1 ≤ k * r ∧ k * τ ≤ e.2 - e'.2 := by
  induction h with
  | refl => exact ⟨0, by simp, by simp⟩
  | @tail b c _ hop ih =>
    obtain ⟨k, hd, ht⟩ := ih
    obtain ⟨hr, hτ⟩ := hA.2.2 _ _ hop
    refine ⟨k + 1, ?_, ?_⟩
    · calc dist e'.1 c.1 ≤ dist e'.1 b.1 + dist b.1 c.1 := dist_triangle _ _ _
        _ ≤ k * r + r := add_le_add hd hr
        _ = ((k + 1 : ℕ) : ℝ) * r := by push_cast; ring
    · push_cast
      linarith

/-- **`theorem.reach.horizon`.** Every span has a horizon: under finite reach, `e' ≼ e` implies
`ρ(s', s) ≤ (r/τ)(t − t')`, so whatever has reached a site over a span of length `Δ` lies within `(r/τ)Δ` of it. -/
theorem dist_le_of_reach [MetricSpace S] {A : Arrangement S} {r τ : ℝ} (hA : A.FiniteReach r τ)
    {e' e : Event S} (h : A.reach e' e) : dist e'.1 e.1 ≤ r / τ * (e.2 - e'.2) := by
  obtain ⟨k, hd, ht⟩ := exists_hops_of_reach hA h
  have hτ : τ ≠ 0 := hA.2.1.ne'
  calc dist e'.1 e.1 ≤ k * r := hd
    _ = r / τ * (k * τ) := by field_simp
    _ ≤ r / τ * (e.2 - e'.2) := mul_le_mul_of_nonneg_left ht (div_nonneg hA.1.le hA.2.1.le)

/-- `theorem.reach.present`'s step: a situated description fixes only values in its cone. If `e'` lay outside
`C(e)`, an assignment changed at `e'` alone would agree with the first on the cone, so the description would record
the two alike while they differ at `e'`. -/
theorem mem_cone_of_fixes {A : Arrangement S} {V Y : Type*} [Nontrivial V] {e e' : Event S}
    {d : (Event S → V) → Y} (hd : A.Situated e d) (hfix : Fixes d e') : e' ∈ A.cone e := by
  classical
  by_contra hout
  obtain ⟨g, hg⟩ := hd
  obtain ⟨v₀, v₁, hv⟩ := exists_pair_ne V
  let w : Event S → V := fun _ => v₀
  have hagree : (fun x : A.cone e => w x) = fun x : A.cone e => Function.update w e' v₁ x := by
    funext x
    rw [Function.update_of_ne (fun hx : (x : Event S) = e' => hout (hx ▸ x.2))]
  have hsame := hfix w (Function.update w e' v₁) (by rw [hg, hg, hagree])
  rw [Function.update_self] at hsame
  exact hv hsame

/-- **`theorem.reach.present`**, its first sentence. Under situatedness and finite reach, a description at `(s, t)`
fixes the value at `(s', t')` only if `ρ(s', s) ≤ (r/τ)(t − t')`. The display leaves two hypotheses to
term.reach.theory, which supplies them: `[Nontrivial V]`, from "Each event takes a value from a set V of at least
two", and `[MetricSpace S]`, its sites' metric ρ. That definition's sites are finite; the statement does not need
them to be. -/
theorem dist_le_of_fixes [MetricSpace S] {A : Arrangement S} {r τ : ℝ} (hA : A.FiniteReach r τ) {V Y : Type*}
    [Nontrivial V] {e e' : Event S} {d : (Event S → V) → Y} (hd : A.Situated e d) (hfix : Fixes d e') :
    dist e'.1 e.1 ≤ r / τ * (e.2 - e'.2) :=
  dist_le_of_reach hA (mem_cone_of_fixes hd hfix)

/-- At its own time a description fixes only its own site's value: the horizon allows no distance over no span. -/
theorem site_eq_of_fixes_same_time [MetricSpace S] {A : Arrangement S} {r τ : ℝ} (hA : A.FiniteReach r τ)
    {V Y : Type*} [Nontrivial V] {s s' : S} {t : ℝ} {d : (Event S → V) → Y} (hd : A.Situated (s, t) d)
    (hfix : Fixes d (s', t)) : s' = s := by
  have h := dist_le_of_fixes hA hd hfix
  rw [sub_self, mul_zero] at h
  exact dist_le_zero.mp h

/-- **`theorem.reach.present`**, its second sentence. No description at one site fixes another site's value at the
same time, so none fixes the state of the arrangement at its own time `t`, the present, as the display says. The
display leaves two hypotheses to term.reach.theory, which supplies them:
`[Nontrivial S]`, from "a finite set of at least two sites", and `[Nontrivial V]`, from "a set V of at least two"
values. -/
theorem not_fixes_present [MetricSpace S] [Nontrivial S] {A : Arrangement S} {r τ : ℝ} (hA : A.FiniteReach r τ)
    {V Y : Type*} [Nontrivial V] {s : S} {t : ℝ} {d : (Event S → V) → Y} (hd : A.Situated (s, t) d) :
    (∀ s', s' ≠ s → ¬ Fixes d (s', t)) ∧ ¬ ∀ s', Fixes d (s', t) := by
  have other : ∀ s', s' ≠ s → ¬ Fixes d (s', t) := fun s' hs' hfix => hs' (site_eq_of_fixes_same_time hA hd hfix)
  obtain ⟨s', hs'⟩ := exists_ne s
  exact ⟨other, fun hall => other s' hs' (hall s')⟩

/-- `theorem.reach.mediation` (a)'s step: cutting the loops out of a chain of sites leaves its distinct sites, each
within `r` of the one before, so any two sites of the chain lie within `(m − 1) r` of each other, `m` the number of
distinct sites. -/
theorem dist_le_card_toFinset_sub_one_mul [MetricSpace S] [DecidableEq S] {r : ℝ} (hr : 0 ≤ r) :
    ∀ l : List S, l.IsChain (fun a b => dist a b ≤ r) →
      ∀ x ∈ l, ∀ y ∈ l, dist x y ≤ ((l.toFinset.card : ℝ) - 1) * r := by
  intro l
  induction l with
  | nil => intro _ x hx; simp at hx
  | cons a L ih =>
    intro hl x hx y hy
    have hone : (1 : ℝ) ≤ ((a :: L).toFinset.card : ℝ) := by
      exact_mod_cast Finset.card_pos.mpr ⟨a, by simp⟩
    match L, hl, ih with
    | [], _, _ =>
      simp only [List.mem_singleton] at hx hy
      subst hx hy
      rw [dist_self]
      exact mul_nonneg (by linarith) hr
    | b :: L', hl, ih =>
      rw [List.isChain_cons_cons] at hl
      obtain ⟨hab, hl'⟩ := hl
      have ihL := ih hl'
      have hmono : ((b :: L').toFinset.card : ℝ) ≤ ((a :: b :: L').toFinset.card : ℝ) := by
        exact_mod_cast Finset.card_le_card (by rw [List.toFinset_cons (a := a)]; exact Finset.subset_insert _ _)
      have key : ∀ y ∈ b :: L', dist a y ≤ (((a :: b :: L').toFinset.card : ℝ) - 1) * r := by
        intro y hy
        by_cases ha : a ∈ b :: L'
        · have heq : (a :: b :: L').toFinset = (b :: L').toFinset := by
            rw [List.toFinset_cons (a := a), Finset.insert_eq_of_mem (List.mem_toFinset.mpr ha)]
          rw [heq]
          exact ihL a ha y hy
        · have hc : ((a :: b :: L').toFinset.card : ℝ) = ((b :: L').toFinset.card : ℝ) + 1 := by
            rw [List.toFinset_cons (a := a), Finset.card_insert_of_notMem (by simpa using ha)]
            push_cast
            ring
          calc dist a y ≤ dist a b + dist b y := dist_triangle _ _ _
            _ ≤ r + (((b :: L').toFinset.card : ℝ) - 1) * r := add_le_add hab (ihL b (by simp) y hy)
            _ = (((a :: b :: L').toFinset.card : ℝ) - 1) * r := by rw [hc]; ring
      rcases List.mem_cons.mp hx with hxa | hxL <;> rcases List.mem_cons.mp hy with hya | hyL
      · rw [hxa, hya, dist_self]
        exact mul_nonneg (by linarith) hr
      · rw [hxa]
        exact key y hyL
      · rw [hya, dist_comm]
        exact key x hxL
      · exact (ihL x hxL y hyL).trans (mul_le_mul_of_nonneg_right (by linarith) hr)

/-- **`theorem.reach.mediation`** (a), mediation is forced. Under finite reach, if `ρ(s', s) > r`, every chain of
hops from `s'` to `s` passes through at least `⌈ρ(s', s)/r⌉ − 1` sites other than `s'` and `s`. -/
theorem card_relays_of_chain [MetricSpace S] [DecidableEq S] {A : Arrangement S} {r τ : ℝ}
    (hA : A.FiniteReach r τ) {k : ℕ} (c : Fin (k + 1) → Event S) (hc : ∀ i : Fin k, A.hop (c i.castSucc) (c i.succ))
    (hfar : r < dist (c 0).1 (c (Fin.last k)).1) :
    ⌈dist (c 0).1 (c (Fin.last k)).1 / r⌉ - 1 ≤
      ((((Finset.univ.image fun i => (c i).1).erase (c 0).1).erase (c (Fin.last k)).1).card : ℤ) := by
  set U := Finset.univ.image fun i => (c i).1 with hUdef
  have hr : 0 < r := hA.1
  have hchain : (List.ofFn fun i => (c i).1).IsChain (fun a b => dist a b ≤ r) := by
    rw [List.isChain_ofFn]
    intro i hi
    exact (hA.2.2 _ _ (hc ⟨i, by omega⟩)).1
  have hD : dist (c 0).1 (c (Fin.last k)).1 ≤ ((U.card : ℝ) - 1) * r := by
    rw [hUdef, Fin.univ_image_def]
    exact dist_le_card_toFinset_sub_one_mul hr.le _ hchain _ (List.mem_ofFn.mpr ⟨0, rfl⟩) _
      (List.mem_ofFn.mpr ⟨Fin.last k, rfl⟩)
  have hne : (c 0).1 ≠ (c (Fin.last k)).1 := fun h => by
    rw [h, dist_self] at hfar
    linarith
  have h0 : (c 0).1 ∈ U := Finset.mem_image_of_mem _ (Finset.mem_univ 0)
  have hl : (c (Fin.last k)).1 ∈ U.erase (c 0).1 :=
    Finset.mem_erase.mpr ⟨hne.symm, Finset.mem_image_of_mem _ (Finset.mem_univ _)⟩
  have htwo : 2 ≤ U.card := Finset.one_lt_card.mpr ⟨_, h0, _, Finset.mem_of_mem_erase hl, hne⟩
  have hcard : (((U.erase (c 0).1).erase (c (Fin.last k)).1).card : ℤ) = U.card - 2 := by
    rw [Finset.card_erase_of_mem hl, Finset.card_erase_of_mem h0]
    omega
  have hceil : ⌈dist (c 0).1 (c (Fin.last k)).1 / r⌉ ≤ (U.card : ℤ) - 1 := by
    rw [Int.ceil_le, div_le_iff₀ hr]
    push_cast
    linarith
  rw [hcard]
  linarith

/-- `identity.regress.coarsening` link by link along the sole channel: the kernel can only grow up the chain,
`ker dᵢ ⊆ ker dⱼ` whenever `i ≤ j`. -/
theorem ker_le_ker_of_le_of_soleChannel {X : Type*} {k : ℕ} {Y : Fin (k + 1) → Type u}
    {d : (i : Fin (k + 1)) → X → Y i} (h : SoleChannel d) {i : Fin (k + 1)} :
    ∀ j, i ≤ j → Setoid.ker (d i) ≤ Setoid.ker (d j) := by
  intro j
  induction j using Fin.induction with
  | zero =>
    intro hij
    obtain rfl := Fin.le_zero_iff.mp hij
    exact le_rfl
  | succ t ih =>
    intro hij
    rcases hij.lt_or_eq with hlt | rfl
    · obtain ⟨f, hf⟩ := h t
      exact (ih (Fin.le_castSucc_iff.mpr hlt)).trans (ker_le_ker_of_eq_comp hf)
    · exact le_rfl

/-- **`theorem.reach.mediation`** (b), tops are coarse. Where descriptions `d₀, …, dₖ` form the sole channel,
`dᵢ₊₁ = fᵢ ∘ dᵢ`, the description at the top separates no more than any beneath it: `ker dᵢ ⊆ ker dₖ` for every `i`. -/
theorem ker_le_ker_top_of_soleChannel {X : Type*} {k : ℕ} {Y : Fin (k + 1) → Type u}
    {d : (i : Fin (k + 1)) → X → Y i} (h : SoleChannel d) (i : Fin (k + 1)) :
    Setoid.ker (d i) ≤ Setoid.ker (d (Fin.last k)) :=
  ker_le_ker_of_le_of_soleChannel h _ (Fin.le_last i)

/-- **`theorem.reach.correction`**, its second sentence. Let a system be a set of at least two sites. Under
situatedness and finite reach, no description at one of its sites fixes the system's present. The display leaves to
term.reach.theory the hypothesis `[Nontrivial V]`, from "a set V of at least two" values, and the system's being
finite, a `Finset` here, which holds since that definition's sites are "a finite set". The proof does not use that the
description's site is the system's: the system has a site other than it, whose present the description does not
fix. -/
theorem not_fixes_system_present [MetricSpace S] {A : Arrangement S} {r τ : ℝ} (hA : A.FiniteReach r τ)
    {V Y : Type*} [Nontrivial V] (sys : Finset S) (hsys : 2 ≤ sys.card) {s : S} (_hs : s ∈ sys) {t : ℝ}
    {d : (Event S → V) → Y} (hd : A.Situated (s, t) d) : ¬ ∀ s' ∈ sys, Fixes d (s', t) := by
  intro hall
  obtain ⟨s', hs', hne⟩ := (Finset.one_lt_card_iff_nontrivial.mp hsys).exists_ne s
  exact hne (site_eq_of_fixes_same_time hA hd (hall s' hs'))

/-- **`theorem.reach.correction`**, its third sentence. A description at `(s'', t'')` fixes the value at an event
`(s', t')` only if `t'' − t' ≥ (τ/r) ρ(s', s'')`: none made earlier fixes it, and at its own time only a description
at its own site does. The display leaves to term.reach.theory the hypothesis `[Nontrivial V]`, from "a set V of at
least two" values. -/
theorem lag_of_fixes [MetricSpace S] {A : Arrangement S} {r τ : ℝ} (hA : A.FiniteReach r τ) {V Y : Type*}
    [Nontrivial V] {e'' e' : Event S} {d : (Event S → V) → Y} (hd : A.Situated e'' d) (hfix : Fixes d e') :
    τ / r * dist e'.1 e''.1 ≤ e''.2 - e'.2 ∧ e'.2 ≤ e''.2 ∧ (e''.2 = e'.2 → e''.1 = e'.1) := by
  have h := dist_le_of_fixes hA hd hfix
  have hr := hA.1
  have hτ := hA.2.1
  refine ⟨?_, ?_, fun ht => ?_⟩
  · calc τ / r * dist e'.1 e''.1 ≤ τ / r * (r / τ * (e''.2 - e'.2)) :=
          mul_le_mul_of_nonneg_left h (div_pos hτ hr).le
      _ = e''.2 - e'.2 := by field_simp
  · by_contra hlt
    have hneg : r / τ * (e''.2 - e'.2) < 0 := mul_neg_of_pos_of_neg (div_pos hr hτ) (by linarith)
    linarith [dist_nonneg (x := e'.1) (y := e''.1)]
  · rw [ht, sub_self, mul_zero] at h
    exact (dist_le_zero.mp h).symm

/-- **`theorem.reach.correction`**, its last sentence. Where a chain from `s'` to `s''` is the sole channel, no
description along it separates more than the one at `s'`: `ker d₀ ⊆ ker dᵢ` for every `i`. -/
theorem ker_first_le_of_soleChannel {X : Type*} {k : ℕ} {Y : Fin (k + 1) → Type u}
    {d : (i : Fin (k + 1)) → X → Y i} (h : SoleChannel d) (i : Fin (k + 1)) :
    Setoid.ker (d 0) ≤ Setoid.ker (d i) :=
  ker_le_ker_of_le_of_soleChannel h i (Fin.zero_le i)

end CT
