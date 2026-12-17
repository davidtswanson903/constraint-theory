<!-- GENERATED from disclosure/__init__.py by `make generate`; edit the source, not this file. -->
# The minimal constraint theory of reality

The disclosure of the minimal constraint theory of reality, `reality` in `claims/theories.yaml`: the graph at version 5 since 2026-12-16, its records' digest `208bb763080b4ede0fbd94dbd9961c667289dcef99f16ae15d012ee5a4e37d44`. It carries typing and inference. Every sentence of the theory below is rendered from a record or a kernel entry under `claims/`, its technical words from `labels/labels.yaml`. The words around them name a field or cite a display by its key, and `make generate` renders the document again whenever the graph changes.

## Typing

### Candidates

Arrangements of sites, hops and descriptions at events, as the display `term.reach.theory` states them.

### Kernel

Objects, each with its carrier and the display it is taken from:

| Object | Carrier | Source |
| --- | --- | --- |
| site | s ∈ S, a finite set of at least two with a metric ρ | `term.reach.theory` |
| event | e = (s, t) ∈ S × 𝕋, 𝕋 a finite set of times in ℝ | `term.reach.theory` |
| assignment | w: E → V, V a set of at least two values | `term.reach.theory` |
| cone | C(e) = {e′ : e′ ≼ e} ⊆ E | `term.reach.theory` |
| description | d, a map on all assignments, made at an event | `term.reach.theory` |

Measurable quantities:

| Symbol | What it measures | Source |
| --- | --- | --- |
| ρ(s′, s) | the distance from one site to another | `term.reach.theory` |
| t − t′ | the time from one event to another | `term.reach.theory` |
| r, τ | the bounds on every hop: ρ(s′, s) ≤ r and t − t′ ≥ τ | `term.reach.theory` |

The pairs told apart, the grain declared:

- two events exactly when their sites or their times differ (`term.reach.theory`)
- two assignments exactly when some event takes different values under them (`term.reach.theory`)
- two assignments, by a description at e, only when they differ on C(e): situatedness (`term.reach.theory`)

The relations over the kernel's classes:

| Relation | Form | Relates | Source |
| --- | --- | --- | --- |
| a hop | e′ → e, what is at e′ bearing directly on e | event, event | `term.reach.theory` |
| reach | e′ ≼ e, the reflexive and transitive closure of the hops | event, event | `term.reach.theory` |
| fixing | a description at e fixes the value at e′ when every two assignments it records alike agree at e′ | description, event | `term.reach.theory` |

### Constraints

- **Situatedness** (`term.reach.theory`): every description is made at an event e and *registers* only its cone, that is, d(w) = g(w|C(e)) for some g.
  Exhibited rejection, computed: the description d(w) = w(2, 1) made at (0, 1). Its arrangement has the sites 0, 1, 2 at the times 0, 1 and the hops (x, 0) → (s, 1) for |x − s| ≤ 1, which meet finite reach at r = τ = 1. C(0, 1) = {(0, 0), (1, 0), (0, 1)} leaves out (2, 1), and two assignments equal on C(0, 1) differ under d, so no g gives d(w) = g(w|C(0, 1)).
- **Finite reach** (`term.reach.theory`): there are bounds r, τ > 0 such that every hop (s′, t′) → (s, t) has ρ(s′, s) ≤ r and t − t′ ≥ τ.
  Exhibited rejection, computed: the hop (1, 0) → (0, 0). Its arrangement has the sites 0, 1 at the times 0, 1 and a hop from every event to every other at the same or a later time. That hop has t − t′ = 0, below every τ > 0, and each description that registers only its cone there meets situatedness.

### Claims, graded

Every record of this theory under its key, whose first word is its grade, ordered by depth: each after every record of the theory it consumes, the definitions of its admitted class first wherever their edges allow. A prediction stands in the display of the theorem it rests on.

#### `term.reach.theory`

Let S be a finite set of at least two *sites* with a metric ρ, and let an *event* e = (s, t) pair a site with a time. Each event takes a value from a set V of at least two, and an *assignment* w gives every event its value. A *hop* e′ → e says that what is at e′ bears directly on e; *reach* ≼ is the reflexive and transitive closure of the hops, and the *cone* of e is C(e) = {e′ : e′ ≼ e}. A description at e *fixes* the value at e′ when every two assignments it records alike agree there. The minimal theory has two constraints. *Situatedness*: every description is made at an event e and *registers* only its cone, that is, d(w) = g(w|C(e)) for some g. *Finite reach*: there are bounds r, τ > 0 such that every hop (s′, t′) → (s, t) has ρ(s′, s) ≤ r and t − t′ ≥ τ. Its candidates are arrangements of sites, hops and descriptions at events, and its admitted class is the arrangements that meet both.

Status: stated.

#### `identity.reach.composition`

If e′ ≼ e, then C(e′) ⊆ C(e). So a combination h(d₁, …, dₖ) of descriptions made at events in C(e) registers only C(e), and situatedness admits it as a description at e.

Status: checked.

#### `theorem.reach.horizon` · *Every span has a horizon*

Under finite reach, e′ ≼ e implies ρ(s′, s) ≤ (r/τ)(t − t′): whatever has reached a site over a span of length Δ lies within (r/τ)Δ of it.

Status: checked.

#### `theorem.reach.mediation` · *Mediation is forced, and tops are coarse*

(a) Under finite reach, if ρ(s′, s) > r, every chain of hops from s′ to s passes through at least ⌈ρ(s′, s)/r⌉ − 1 sites other than s′ and s. (b) Where descriptions d₀, …, dₖ along such a chain form the sole channel term.channel defines, dᵢ₊₁ = fᵢ ∘ dᵢ, the description at its top separates no more than any beneath it: ker dᵢ ⊆ ker dₖ for every i.

Status: checked.

#### `theorem.reach.present` · *No site fixes the present*

Under situatedness and finite reach, a description at (s, t) fixes the value at (s′, t′) only if ρ(s′, s) ≤ (r/τ)(t − t′). In particular no description at one site fixes another site's value at the same time, so none fixes the state of the arrangement at its own time.

Status: checked.

#### `theorem.reach.correction` · *Self-correction is retrospective and distributed*

Let a system be a set of at least two sites. Under situatedness and finite reach, no description at one of its sites fixes the system's present. A description at (s″, t″) fixes the value at an event (s′, t′), such as a fault, only if t″ − t′ ≥ (τ/r) ρ(s′, s″): none made earlier fixes it, and at its own time only a description at its own site does. Where a chain from s′ to s″ is the sole channel, no description along it separates more than the one at s′.

Status: checked.

### Content against coordinate

`labels/labels.yaml` gives the structure each word names as the content, and the words as presentation. This theory's records and kernel use 16 of its rows, in 96 tokens; the relabeling test moves every word to another row and requires each rendering, this document included, to change at its tokens and nowhere else (`validator/report.md`).

| Word | Key | Tokens |
| --- | --- | --- |
| description | `description` | 17 |
| site | `site` | 14 |
| span | `span` | 2 |
| sole channel | `sole_channel` | 2 |
| admitted class | `admitted_class` | 2 |
| assignment | `assignment` | 6 |
| candidate | `candidate` | 1 |
| cone | `cone` | 3 |
| constraint | `constraint` | 1 |
| event | `event` | 13 |
| finite reach | `finite_reach` | 5 |
| fixes | `fixes` | 9 |
| hop | `hop` | 10 |
| reach | `reach` | 3 |
| registers | `registers` | 3 |
| situatedness | `situatedness` | 5 |

A limit, stated: the symbols in the forms (X, d, ρ and the rest) are no rows of `labels/labels.yaml`, so they lie outside the relabeling test, which renames the words alone; no table of the symbols stands beside the words' table, so the test's scope is the words.

### Holds and tolerances

No entries, computed: no record or kernel entry of this theory uses the rows hold, tolerance or rate.

### The core object, as mathematics

Computed: the Lean definitions whose docstrings name a definition of this theory's admitted class, the structures its proofs run on, each object's carrier under Kernel:

- `CT.Event` (abbrev, `proofs/lean/CT/Reach.lean`, line 40), naming `term.reach.theory`
- `CT.Arrangement` (structure, `proofs/lean/CT/Reach.lean`, line 43), naming `term.reach.theory`
- `CT.Arrangement.reach` (def, `proofs/lean/CT/Reach.lean`, line 50), naming `term.reach.theory`
- `CT.Arrangement.cone` (def, `proofs/lean/CT/Reach.lean`, line 53), naming `term.reach.theory`
- `CT.Arrangement.FiniteReach` (def, `proofs/lean/CT/Reach.lean`, line 57), naming `term.reach.theory`
- `CT.Arrangement.Situated` (def, `proofs/lean/CT/Reach.lean`, line 62), naming `term.reach.theory`
- `CT.Fixes` (def, `proofs/lean/CT/Reach.lean`, line 67), naming `term.reach.theory`

## Inference

### Consumption edges

Each record of this theory with the records it consumes, in the sequence of the displays; a record of another theory is named with the document that displays it. The validator tests that every edge resolves and that the chain is acyclic (`validator/report.md`), and `disclosure/dependencies.md` draws the edges.

- `term.reach.theory` ← `term.theory` (`disclosure/account.md`), `term.constraint` (`disclosure/account.md`)
- `identity.reach.composition` ← `term.reach.theory`
- `theorem.reach.horizon` ← `term.reach.theory`
- `theorem.reach.mediation` ← `term.reach.theory`, `term.channel` (`disclosure/account.md`), `identity.regress.coarsening` (`disclosure/account.md`)
- `theorem.reach.present` ← `term.reach.theory`, `theorem.reach.horizon`
- `theorem.reach.correction` ← `theorem.reach.present`, `theorem.reach.mediation`

### Filings

No entries: no record of this theory is filed.

### Fits

No entries: no record of this theory has the grade fitted.

### Gaps

No entries among the records: every theorem and identity of this theory is checked, its evidence named in its record.

### The between

Computed on Figure 1's arrangement (`src/ct/values.py`): the sites 0 to 10 at the times 0 to 3, every hop finite reach allows at r = τ = 1, and descriptions made at (1, 3), (5, 3) and (9, 3). The events outside every cone of the three, 10 of them: (0, 3), (2, 3), (3, 3), (4, 3), (6, 3), (7, 3), (8, 3), (10, 3), (3, 2), (7, 2). Two assignments that differ only there agree on each cone. So no description made at the three that situatedness admits tells them apart, by the kernel's entry: two assignments, by a description at e, only when they differ on C(e): situatedness (`term.reach.theory`).

## Labels and keys

Each display's label, the words it defines or its title, beside its key; a dash marks a display with neither.

| Label | Key |
| --- | --- |
| sites, event, assignment, hop, reach, cone, fixes, situatedness, registers, finite reach | `term.reach.theory` |
| — | `identity.reach.composition` |
| Every span has a horizon | `theorem.reach.horizon` |
| Mediation is forced, and tops are coarse | `theorem.reach.mediation` |
| No site fixes the present | `theorem.reach.present` |
| Self-correction is retrospective and distributed | `theorem.reach.correction` |

## Versions

Version 5 of the graph, since 2026-12-16; the records it supersedes, each with its date and why (`claims/ledger.yaml`):

- `theorem.hold.sustainable`, until version 1, 2026-11-25: its title restated: the theorem gives the condition under which the sustainable holds have one finest member, so the world need not, rather than does not, single out one individuation; its statement unchanged
- `theorem.disclosure.owed`, until version 1, 2026-11-25: its last clause restated: by theorem.record.certify (c) a partial disclosure lets a partial check run, so what only both disclosures buy is a check of all that a theory says
- `theorem.vocabulary.join`, until version 1, 2026-11-25: its first clause restated: fields also join through a shared formalism, a typing carried without being declared, as distributed computing joined physics on a partial order
- `filed.disclosure.profession`, until version 1, 2026-11-25: its first sentence restated: the display files two records, a society's and a set of journal guidelines, so it speaks of scientific bodies and journals rather than the sciences
- `theorem.redescription.detector`, until version 2, 2026-11-25: its action restated: the theorem holds with G acting on the cases and through them on their partitions, and fails for an action on the partitions that no permutation of the cases induces, so the display states the action its proof uses
- `theorem.reach.present`, until version 2, 2026-11-25: its last clause restated: a description at an event can fix the whole state at an earlier time, when every site hops to it, so the display says what the proof gives, that none fixes the state at its own time
- `theorem.vocabulary.join`, until version 2, 2026-11-25: its join on words defined and its hypotheses stated: the renaming exists once there are two words and each field has a block, since with one word every renaming is the identity and with a field of no blocks the join is empty under every renaming
- `term.selection.theory`, until version 2, 2026-11-25: its offspring mean read at zero fitness: a member with no offspring has fitness zero, so its offspring mean is undefined, and the theorems use it only through the offspring sum, which is zero there
- `theorem.selection.faithful`, until version 2, 2026-11-25: its next census stated: the covariance form divides by the mean fitness, which is zero when the next census is empty
- `theorem.disclosure.owed`, until version 2, 2026-11-25: its last clause restated on the reading on which it holds: a second description that separates every candidate checks every pair a grain merges with nothing disclosed, while no record of verdicts says which pairs those are (theorem.record.certify (b)), so what only both disclosures buy is knowing that a check covered all that a theory says
- `theorem.selection.fitness`, until version 3, 2026-11-26: its second census stated: Var(w)/w̄ divides by the mean fitness, which is zero when the second census is empty
- `term.reach.theory`, until version 4, 2026-12-16: restated with the verb registers, which situatedness defines: what a description, record or site takes into its value
- `identity.reach.composition`, until version 4, 2026-12-16: restated with the verb registers, which situatedness defines: what a description, record or site takes into its value
- `theorem.record.registerable`, until version 4, 2026-12-16: restated with the verb registers, which situatedness defines: what a description, record or site takes into its value
- `theorem.carrier.fitted`, until version 4, 2026-12-16: its title and its last sentence restated, one verb in each replaced by its sense's word: the model taken as a cause, and what no such record registers
- `theorem.carrier.ledger`, until version 4, 2026-12-16: its first word restated: the instruction to the reader dropped, the claim taken as saying
- `filed.disclosure.profession`, until version 4, 2026-12-16: its second sentence restated: the Society takes its motto as a determination
- `term.cut`, until version 4, 2026-12-16: restated with the verb registers, which situatedness defines: what a description, record or site takes into its value
- `term.selection.theory`, until version 4, 2026-12-16: its census restated: the trait measured at both, and the offspring sum counted as zero for a member with none
- `theorem.selection.fitness`, until version 4, 2026-12-16: its hypothesis restated: take fitness itself as the trait

