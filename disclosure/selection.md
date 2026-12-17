<!-- GENERATED from disclosure/__init__.py by `make generate`; edit the source, not this file. -->
# The minimal constraint theory of selection

The disclosure of the minimal constraint theory of selection, `selection` in `claims/theories.yaml`: the graph at version 5 since 2026-12-16, its records' digest `208bb763080b4ede0fbd94dbd9961c667289dcef99f16ae15d012ee5a4e37d44`. It carries typing and inference. Every sentence of the theory below is rendered from a record or a kernel entry under `claims/`, its technical words from `labels/labels.yaml`. The words around them name a field or cite a display by its key, and `make generate` renders the document again whenever the graph changes.

## Typing

### Candidates

Records of two censuses with their parentage, as the display `term.selection.theory` states them.

### Kernel

Objects, each with its carrier and the display it is taken from:

| Object | Carrier | Source |
| --- | --- | --- |
| a census | P, a finite set of members of a population, and P′ the next | `term.selection.theory` |
| the parentage | aⱼᵢ ≥ 0 for each j ∈ P′ and i ∈ P | `term.selection.theory` |

Measurable quantities:

| Symbol | What it measures | Source |
| --- | --- | --- |
| z, z′ | the trait, measured at P and at P′ | `term.selection.theory` |
| wᵢ = Σⱼ aⱼᵢ | the fitness of i | `term.selection.theory` |
| z′ᵢ = Σⱼ aⱼᵢ z′ⱼ / wᵢ, Δzᵢ = z′ᵢ − zᵢ | the mean trait of the offspring of i, and its change | `term.selection.theory` |
| w̄, Cov, Var | the mean fitness, covariances and variances, taken uniformly over P | `term.selection.theory` |

The pairs told apart, the grain declared:

- two members of a census as the census lists them, and two records of two censuses exactly when their parentage or their traits differ (`term.selection.theory`)

The relations over the kernel's classes:

| Relation | Form | Relates | Source |
| --- | --- | --- | --- |
| parentage | aⱼᵢ > 0, j an offspring of i | a census, a census | `term.selection.theory` |
| descent | Σᵢ aⱼᵢ = 1 for every j ∈ P′ | a census, a census | `term.selection.theory` |
| faithful transmission | z′ⱼ = Σᵢ aⱼᵢ zᵢ for every j ∈ P′ | a census, a census | `term.selection.theory` |

### Constraints

- **Descent** (`term.selection.theory`): every member of P′ descends from members of P, Σᵢ aⱼᵢ = 1 for every j, with one weight of 1 for an asexual parent and two of ½ for two parents.
  Exhibited rejection, computed: P = {1} and P′ = {1, 2}, with a₁₁ = 1 and a₂₁ = 0, z₁ = 0, z′₁ = 0 and z′₂ = 0: Σᵢ a₂ᵢ = 0, not 1. The record meets faithful transmission.
- **Faithful transmission** (`term.selection.theory`): each offspring's trait is its parents' mean, z′ⱼ = Σᵢ aⱼᵢ zᵢ.
  Exhibited rejection, computed: P = {1} and P′ = {1}, with a₁₁ = 1, z₁ = 0 and z′₁ = 1: z′₁ is not Σᵢ a₁ᵢ zᵢ = 0, while the record meets descent.

### Claims, graded

Every record of this theory under its key, whose first word is its grade, ordered by depth: each after every record of the theory it consumes, the definitions of its admitted class first wherever their edges allow. A prediction stands in the display of the theorem it rests on.

#### `term.selection.theory`

Let P be a census of a population and P′ the next, with one trait measured at both, z on P and z′ on P′, and let parentage give each member j of P′ weights aⱼᵢ ≥ 0 over the members i of P. Write wᵢ = Σⱼ aⱼᵢ for the fitness of i, z′ᵢ = Σⱼ aⱼᵢ z′ⱼ / wᵢ for the mean trait of its offspring, with wᵢ z′ᵢ = Σⱼ aⱼᵢ z′ⱼ counted as zero for a member with none, and Δzᵢ = z′ᵢ − zᵢ, with means, variances and covariances taken over P and w̄ the mean fitness. The theory has two constraints. *Descent*: every member of P′ descends from members of P, Σᵢ aⱼᵢ = 1 for every j, with one weight of 1 for an asexual parent and two of ½ for two parents. *Faithful transmission*: each offspring's trait is its parents' mean, z′ⱼ = Σᵢ aⱼᵢ zᵢ. Its candidates are records of two censuses with their parentage, and its admitted class is the records that meet both.

Status: stated.

#### `theorem.selection.price` · *Price's identity*

Under descent, w̄ Δz̄ = Cov(w, z) + E(w Δz).

Status: checked.

#### `theorem.selection.faithful` · *Lewontin's principle, exact*

Under both constraints, with a next census that is not empty, E(w Δz) = 0 and Δz̄ = Cov(w, z)/w̄: the mean trait changes exactly when trait and fitness covary, and in the direction of the covariance.

Status: checked.

#### `theorem.selection.fitness` · *The fundamental theorem, simplest form*

Over three censuses, the second not empty, take fitness itself as the trait and let it be transmitted faithfully. Then the change in mean fitness is Var(w)/w̄ ≥ 0, zero exactly when every member has the same fitness.

Status: checked.

### Content against coordinate

`labels/labels.yaml` gives the structure each word names as the content, and the words as presentation. This theory's records and kernel use 5 of its rows, in 12 tokens; the relabeling test moves every word to another row and requires each rendering, this document included, to change at its tokens and nowhere else (`validator/report.md`).

| Word | Key | Tokens |
| --- | --- | --- |
| admitted class | `admitted_class` | 1 |
| candidate | `candidate` | 1 |
| constraint | `constraint` | 2 |
| descent | `descent` | 5 |
| faithful transmission | `faithful_transmission` | 3 |

A limit, stated: the symbols in the forms (X, d, ρ and the rest) are no rows of `labels/labels.yaml`, so they lie outside the relabeling test, which renames the words alone; no table of the symbols stands beside the words' table, so the test's scope is the words.

### Holds and tolerances

No entries, computed: no record or kernel entry of this theory uses the rows hold, tolerance or rate.

### The core object, as mathematics

Computed: the Lean definitions whose docstrings name a definition of this theory's admitted class, the structures its proofs run on, each object's carrier under Kernel:

- `CT.fitness` (def, `proofs/lean/CT/Selection.lean`, line 39), naming `term.selection.theory`
- `CT.Descent` (def, `proofs/lean/CT/Selection.lean`, line 55), naming `term.selection.theory`
- `CT.FaithfulTransmission` (def, `proofs/lean/CT/Selection.lean`, line 60), naming `term.selection.theory`

## Inference

### Consumption edges

Each record of this theory with the records it consumes, in the sequence of the displays; a record of another theory is named with the document that displays it. The validator tests that every edge resolves and that the chain is acyclic (`validator/report.md`), and `disclosure/dependencies.md` draws the edges.

- `term.selection.theory` ← `term.theory` (`disclosure/account.md`), `term.constraint` (`disclosure/account.md`)
- `theorem.selection.price` ← `term.selection.theory`
- `theorem.selection.faithful` ← `theorem.selection.price`
- `theorem.selection.fitness` ← `theorem.selection.faithful`

### Filings

No entries: no record of this theory is filed.

### Fits

No entries: no record of this theory has the grade fitted.

### Gaps

No entries among the records: every theorem and identity of this theory is checked, its evidence named in its record.

### The between

No entries, computed on every asexual record of censuses of one or two members with traits 0 and 1, 92 records. No two distinct candidates are merged at the kernel, by its entry: two members of a census as the census lists them, and two records of two censuses exactly when their parentage or their traits differ (`term.selection.theory`).

## Labels and keys

Each display's label, the words it defines or its title, beside its key; a dash marks a display with neither.

| Label | Key |
| --- | --- |
| descent, faithful transmission | `term.selection.theory` |
| Price's identity | `theorem.selection.price` |
| Lewontin's principle, exact | `theorem.selection.faithful` |
| The fundamental theorem, simplest form | `theorem.selection.fitness` |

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

