<!-- GENERATED from disclosure/__init__.py by `make generate`; edit the source, not this file. -->
# The account of description the paper teaches

The disclosure of the account of description the paper teaches, `account` in `claims/theories.yaml`: the graph at version 5 since 2026-12-16, its records' digest `208bb763080b4ede0fbd94dbd9961c667289dcef99f16ae15d012ee5a4e37d44`. It carries typing, inference and formalism. Every sentence of the theory below is rendered from a record or a kernel entry under `claims/`, its technical words from `labels/labels.yaml`. The words around them name a field or cite a display by its key, and `make generate` renders the document again whenever the graph changes.

## Typing

### Candidates

A set X of *candidates*, as the display `term.theory` states them.

### Kernel

Objects, each with its carrier and the display it is taken from:

| Object | Carrier | Source |
| --- | --- | --- |
| candidate | x ∈ X, the set a formal theory judges | `term.theory` |
| description | d: X → Y, from what is available at a site to what is recorded there | `term.theory` |
| grain | ker d = {(x, x′) : d(x) = d(x′)}, a partition of X | `term.theory` |
| block | a class of ker d, and q: X → X/ker d taking each element to its class | `term.theory` |
| verdict | v: X → {0, 1} with v = w ∘ q | `term.theory` |
| formal theory | a grain on X with a verdict | `term.theory` |
| admitted class | A = v⁻¹(1) | `term.theory` |
| course | (xₜ), one state of X at each step of a span T | `term.hold` |
| hold | ι, a partition of X stipulated unchanged over T | `term.hold` |
| crossing | a step t whose states xₜ and xₜ₊₁ lie in different blocks of ι | `term.hold` |
| relabeling | a substitution on a representation leaving its kernel and the relations over its classes as they are | `term.constraint` |
| constraint | X/ker d with the relations its formalizations induce on the blocks, up to isomorphism commuting with q | `term.constraint` |
| about reality | a formal theory over descriptions of reality whose rejected set v⁻¹(0) is not empty | `term.proper` |
| typing disclosure | the candidates, the grain, the constraint stated, the admitted class and each claim's standing | `term.disclosure` |
| inference disclosure | which claims are derived and from what, which are filed from the record, which are fitted to one | `term.disclosure` |
| cut | the site, grain and registering sequence of a description, each a hold over the span it registers | `term.cut` |

Measurable quantities:

| Symbol | What it measures | Source |
| --- | --- | --- |
| rate(ι) | the crossings of ι per unit of T, a rational number | `term.hold` |
| the drift ι survives | the drift under which what requires the hold is still served | `term.hold` |

The pairs told apart, the grain declared:

- two candidates x, x′ exactly when d(x) ≠ d(x′): the grain declares which pairs are told apart, and a verdict separates no pair within a block (`term.theory`)
- two states of a course, by the hold ι, exactly when they lie in different blocks of ι (`term.hold`)
- two representations of a formal theory only where they differ in what a relabeling leaves as it is: the kernel and the relations over its classes (`term.constraint`)

The relations over the kernel's classes:

| Relation | Form | Relates | Source |
| --- | --- | --- | --- |
| the verdict on the blocks | w: X/ker d → {0, 1} with v = w ∘ q | block | `term.theory` |
| a crossing | a step t of a course and a hold ι it leaves, [xₜ]ι ≠ [xₜ₊₁]ι | course, hold | `term.hold` |
| factoring | dₖ₊₁ = fₖ ∘ dₖ, the sole channel along a chain of descriptions when each later one factors so | description, description | `term.channel` |
| the induced relations | the relations a formalization induces on X/ker d, which a relabeling carries onto their images | block | `term.constraint` |
| rejection | v(x) = 0, the candidates whose exhibition certifies properness | candidate, verdict | `term.proper` |

### Constraints

This theory's typing is its definitions, the records `claims/theories.yaml` lists as its admitted class. The constraints it names are what its results forbid, each a rejection the result's prediction states with its falsifier, taken from its record:
- `theorem.carrier.universal`, its rejection stated by `prediction.carrier.universal`: It fails if one constraint, classed as universal independently of the search, had a specific carrier found by a contrast method.
- `theorem.vocabulary.join`, its rejection stated by `prediction.vocabulary.join`: The prediction fails if work joined on vocabulary alone is shown to carry its source's constraint, conditions included, as reliably as work joined on disclosed typings.

### Claims, graded

Every record of this theory under its key, whose first word is its grade, ordered by depth: each after every record of the theory it consumes, the definitions of its admitted class first wherever their edges allow. A prediction stands in the display of the theorem it rests on.

#### `term.theory`

A *description* is a map d: X → Y from what is available at a site to what is recorded there. Its *grain* is its kernel, ker d = {(x, x′) : d(x) = d(x′)}, the pairs it records alike; the classes of ker d are its *blocks*, and q: X → X/ker d takes each element to its block. A *formal theory* is a grain on a set X of *candidates* together with a *verdict* v: X → {0, 1} that depends on a candidate only through its block, v = w ∘ q for some w on the blocks. Its *admitted class* is A = v⁻¹(1).

Status: stated.

#### `term.hold`

A *course* is a sequence (xₜ) of states in X over a span T, one state obtaining at each step. A *hold* is a quantity stipulated invariant over T at a grain; write ι for the partition of X it holds. A step *crosses* ι when xₜ and xₜ₊₁ lie in different blocks of ι, and the hold's *rate* is the number of crossings per unit of span. Its *tolerance* is the drift under which what requires the hold is still served.

Status: stated.

#### `term.channel`

The *sole-channel* condition holds when each later description factors through the one before, dₖ₊₁ = fₖ ∘ dₖ, so that it reaches what it describes only by way of its predecessor.

Status: stated.

#### `term.constraint`

A *relabeling* is a substitution on a representation that fixes its kernel and the relations over the kernel's classes. The *constraint* a formal theory states is the quotient X/ker d with the relations its formalizations induce on the blocks, taken up to isomorphism commuting with q.

Status: stated.

#### `term.proper`

Let a theory's candidates X be descriptions of reality and its verdict v: X → {0, 1}. What the theory says about reality is its rejected set v⁻¹(0), and the theory is *about reality* when v⁻¹(0) is not empty. Call such a theory *proper*: its properness is certified only by exhibiting an x ∈ X with v(x) = 0, and never by the descriptions it admits.

Status: stated.

#### `term.disclosure`

A theory's *typing disclosure* states its candidates, its grain, the constraint it states, its admitted class and each claim's standing. Its *inference disclosure* states which claims are derived and from what, which are filed from the record, and which are fitted to one.

Status: stated.

#### `filed.carrier.searches`

The searches for caloric and for a medium at rest each ended without a carrier, or with one kept only by exemption.

Status: stated.

#### `filed.disclosure.profession`

Scientific bodies and journals profess that the claims they publish are open to checking by others. The Royal Society takes its motto as a determination "to verify all statements by an appeal to facts determined by experiment" (Royal Society, n.d.), and the transparency guidelines written for journals begin from transparency, openness and reproducibility as "vital features of science" (Nosek et al., 2015, p. 1422).

Status: stated.

#### `theorem.invariance.orbit`

For surjections d: X → Y and d′: X → Y′, there is a bijection β: Y → Y′ with d′ = β ∘ d if and only if ker d = ker d′.

Status: checked.

#### `theorem.redescription.detector`

Let C be a finite set of cases, G the group the admissible redescriptions generate, acting on the cases and through them on their partitions, and o: C → O an outcome. Among the partitions of C that G fixes and that refine ker o, there is a unique coarsest one, their join.

Status: checked.

#### `identity.regress.coarsening`

A description of a description separates no more than the first did: if d₂ = f ∘ d₁, then ker d₁ ⊆ ker d₂.

Status: checked.

#### `theorem.record.certify` · *What a record cannot certify*

(a) No function of a description's outputs separates two candidates the description merges. (b) The grains consistent with a verdict v observed on every candidate are exactly the partitions that refine ker v, the interval from the discrete partition up to ker v in the partition lattice. (c) A second description e checks a description d exactly on the pairs in ker d ∖ ker e, so descriptions that share a grain check each other nowhere, no description checks itself, and checking is not symmetric.

Status: checked.

#### `theorem.reality.constraint`

Every theory about reality is a constraint theory: whatever it says about reality, it says by the candidates it rejects, at the grain at which it rejects them.

Status: checked.

#### `theorem.content.exclusion` · *Content is exclusion*

Let O ⊆ X be the candidates that obtain, and a record any finite R ⊆ O. Let v₀ admit every candidate, and let v be sound, v(x) = 1 for every x ∈ O. Then v₀ and v agree on every record, so no record separates them, and v is certified proper only by exhibiting an x ∈ X with v(x) = 0.

Status: checked.

#### `theorem.record.registerable` · *Registerability*

Let a theory's candidates be courses h: T → S with admitted class A, and call a record k-time when it registers a course's states at k times. If for every time t and state s some h ∈ A has h(t) = s, no one-time record exhibits a rejection, and the theory's constraint is registerable only by records of two times or more.

Status: checked.

#### `theorem.carrier.fitted` · *The carrier is a fitted model taken as a cause*

Let r be the description of courses whose outputs are a constraint's registered regularities, and let a model m be fitted so that, for every record R of r-values, m admits R exactly when the constraint does. Then no record of r-values separates m from the constraint, and what m says beyond them distinguishes courses that r merges, which no such record registers. Whatever the carrier claims beyond the regularities is therefore a further claim, owing an account of its own.

Status: checked.

#### `theorem.carrier.universal` · *Universal carriage*

If a constraint holds in every instance of its domain, no contrast within the domain separates instances where it holds from instances where it fails, so no contrast method exhibits a specific carrier for it.

Status: checked.

Prediction `prediction.carrier.universal`, status open: The prediction is that every search for such a carrier ends without one, or with a candidate that survives only by an exemption. It fails if one constraint, classed as universal independently of the search, had a specific carrier found by a contrast method.

#### `theorem.vocabulary.join`

A join on words pairs the blocks of two fields' theories that their vocabularies name alike. Without a typing they share, whether disclosed or carried by a common formalism, theories in two fields can be joined only on their words, and a join on words is not invariant under relabeling: once there are two words and each field has a block, some renaming of one field's terms leaves its content as it was (theorem.invariance.orbit) and changes the join.

Status: checked.

Prediction `prediction.vocabulary.join`, status open: So work joined on vocabulary fails in three ways, as a mechanism imported with a word, as a claim carried without its conditions, and as a dispute in which one word names two grains, while work joined on disclosed typings composes across fields that share no words. The prediction fails if work joined on vocabulary alone is shown to carry its source's constraint, conditions included, as reliably as work joined on disclosed typings.

#### `theorem.invariance.relations`

Let d: X → Y and d′: X → Y′ be onto, and let relations R₁, …, Rₘ on Y and R′₁, …, R′ₘ on Y′ be given, Rᵢ and R′ᵢ of one arity. Pull a relation back along a description, so that d∗Rᵢ holds of (x₁, …, xₖ) when Rᵢ holds of (d(x₁), …, d(xₖ)). There is a bijection β: Y → Y′ with d′ = β ∘ d that carries each Rᵢ onto R′ᵢ if and only if ker d = ker d′ and d∗Rᵢ = d′∗R′ᵢ for every i.

Status: checked.

#### `theorem.hold.budget` · *The bound*

Call an act that restores a hold after a crossing a *write*, say that the hold is *kept* over the span when each of its crossings is answered by at least one write, and let a budget B allow at most B writes per step. A hold kept within budget B has rate(ι) ≤ B. Rate is monotone under refinement: if ι ⊆ ι′, then cross(ι′) ⊆ cross(ι), so rate(ι′) ≤ rate(ι).

Status: checked.

#### `term.cut`

A *cut* is the standpoint from which a description registers: the site at which it is made, the grain it holds, and the order in which it takes up what reaches it, each a hold kept over the span it registers. A claim about descriptions is *cut-invariant* when it holds of every description whatever its cut, and a law that is cut-invariant is *first order*.

Status: stated.

#### `theorem.model.admission` · *Admission is never identification*

Let a model be a family of members m(θ), θ ∈ Θ, and for a record R let Θ(R) be the parameters whose members admit R. If Θ(R) is not empty for every finite record R consistent with the candidates, no finite record rejects the model, and fit to R certifies of a member only that its parameter lies in Θ(R).

Status: checked.

#### `theorem.hold.sustainable` · *The world need not single out one individuation*

Call a hold ι sustainable at budget B when rate(ι) ≤ B. The sustainable holds are closed under coarsening but not, in general, under common refinement, because the crossings of a common refinement are the union of its members' crossings. They have one finest member exactly when the common refinement of all the minimal ones, those with no sustainable proper refinement, is itself sustainable. The smallest case without one has three points. Take the course a, b, c at a budget of one crossing per two steps: {a | bc} and {ab | c} are each crossed once, and their common refinement {a | b | c} twice.

Status: checked.

#### `theorem.hold.free` · *The exact case*

Call a hold *free* on a set of courses when no step of any of them crosses it, so that the block it assigns is conserved along each course, and let γ be the partition their steps generate, the finest partition that puts xₜ and xₜ₊₁ in one block at every step of every course. A hold ι is free exactly when γ ⊆ ι, so the free holds are the partitions from γ up to the indiscrete one. A free hold is exact, with no drift to tolerate, and unpaid: a hold is free exactly when it can be kept at budget zero.

Status: checked.

#### `theorem.carrier.ledger` · *The decay ledger*

Take a claim that a substrate carries a constraint as saying that the substrate's state fixes the constraint's: over a span, the substrate is held as a partition σ that refines the constraint's partition κ. Every crossing of κ is then a crossing of σ, so the constraint's drift is at most the substrate's rate. The claim owes three entries: the substrate's rate, the constraint's drift, and the match, which says which of the substrate's crossings carry over to the constraint. A substrate entered at rate zero is never crossed, an exact and unpaid hold of the kind Appendix A calls free, so it adds no entry the constraint lacked. A constraint that keeps its block while its substrate turns over depends on the substrate in no record, so the attribution fails whole.

Status: checked.

#### `theorem.disclosure.owed`

A second description checks a theory only on pairs the theory's grain merges, a record of its verdicts fixes no grain finer than ker v, and fit certifies only admission. So a field that holds filed.disclosure.profession owes, for each theory about reality it publishes, both disclosures, and nothing less lets another description know that it has checked all that it says.

Status: checked.

### Content against coordinate

`labels/labels.yaml` gives the structure each word names as the content, and the words as presentation. This theory's records and kernel use 37 of its rows, in 243 tokens; the relabeling test moves every word to another row and requires each rendering, this document included, to change at its tokens and nowhere else (`validator/report.md`).

| Word | Key | Tokens |
| --- | --- | --- |
| description | `description` | 23 |
| site | `site` | 4 |
| grain | `grain` | 15 |
| course | `course` | 11 |
| span | `span` | 7 |
| hold | `hold` | 22 |
| tolerance | `tolerance` | 1 |
| rate | `rate` | 7 |
| write | `write` | 3 |
| sole channel | `sole_channel` | 2 |
| cut | `cut` | 2 |
| substrate | `substrate` | 9 |
| formal theory | `formal_theory` | 5 |
| admitted class | `admitted_class` | 10 |
| check | `check` | 6 |
| properness | `properness` | 4 |
| model | `model` | 4 |
| relabeling | `relabeling` | 4 |
| redescription | `redescription` | 1 |
| cut-invariant | `cut_invariant` | 2 |
| about reality | `about_reality` | 3 |
| block | `block` | 16 |
| candidate | `candidate` | 15 |
| constraint | `constraint` | 18 |
| crossing | `crossing` | 15 |
| exemption | `exemption` | 2 |
| fixes | `fixes` | 1 |
| free | `free` | 6 |
| inference disclosure | `inference_disclosure` | 1 |
| reach | `reach` | 1 |
| registerable | `registerable` | 3 |
| registers | `registers` | 6 |
| typing disclosure | `typing_disclosure` | 1 |
| verdict | `verdict` | 7 |
| kept | `kept` | 4 |
| first order | `first_order` | 1 |
| constraint theory | `constraint_theory` | 1 |

A limit, stated: the symbols in the forms (X, d, ρ and the rest) are no rows of `labels/labels.yaml`, so they lie outside the relabeling test, which renames the words alone; no table of the symbols stands beside the words' table, so the test's scope is the words.

### Holds and tolerances

- Course: (xₜ), one state of X at each step of a span T (`term.hold`)
- Hold: ι, a partition of X stipulated unchanged over T (`term.hold`)
- Crossing: a step t whose states xₜ and xₜ₊₁ lie in different blocks of ι (`term.hold`)
- rate(ι): the crossings of ι per unit of T, a rational number (`term.hold`); a fillable, left to measurement: as received, the labels table notes the rate as the fillable
- the drift ι survives: the drift under which what requires the hold is still served (`term.hold`)

### The core object, as mathematics

Received: Description: the object is a map, its kernel a partition, the apparatus the partition lattice (as received with the specification of the disclosure format).

Computed: the Lean definitions whose docstrings name a definition of this theory's admitted class, the structures its proofs run on, each object's carrier under Kernel:

- `CT.grain` (abbrev, `proofs/lean/CT/Basic.lean`, line 20), naming `term.theory`
- `CT.FormalTheory` (structure, `proofs/lean/CT/Basic.lean`, line 24), naming `term.theory`
- `CT.FormalTheory.admitted` (def, `proofs/lean/CT/Basic.lean`, line 33), naming `term.theory`
- `CT.crossings` (def, `proofs/lean/CT/Basic.lean`, line 41), naming `term.hold`
- `CT.rate` (def, `proofs/lean/CT/Basic.lean`, line 45), naming `term.hold`
- `CT.SoleChannel` (def, `proofs/lean/CT/Basic.lean`, line 50), naming `term.channel`
- `CT.IsProper` (def, `proofs/lean/CT/Basic.lean`, line 36), naming `term.proper`

## Inference

### Consumption edges

Each record of this theory with the records it consumes, in the sequence of the displays; a record of another theory is named with the document that displays it. The validator tests that every edge resolves and that the chain is acyclic (`validator/report.md`), and `disclosure/dependencies.md` draws the edges.

- `term.theory` consumes no record
- `term.hold` ← `term.theory`
- `term.channel` ← `term.theory`
- `term.constraint` ← `term.theory`
- `term.proper` ← `term.theory`
- `term.disclosure` ← `term.theory`, `term.constraint`
- `filed.carrier.searches` consumes no record
- `filed.disclosure.profession` consumes no record
- `theorem.invariance.orbit` ← `term.theory`
- `theorem.redescription.detector` ← `term.theory`
- `identity.regress.coarsening` ← `term.theory`
- `theorem.record.certify` ← `term.theory`
- `theorem.reality.constraint` ← `term.theory`, `term.constraint`, `term.proper`
- `theorem.content.exclusion` ← `term.theory`, `term.proper`
- `theorem.record.registerable` ← `term.theory`, `term.hold`, `term.constraint`
- `theorem.carrier.fitted` ← `term.theory`, `theorem.record.certify`, `term.hold`, `term.constraint`
- `theorem.carrier.universal` ← `term.theory`, `term.constraint`
- `prediction.carrier.universal` ← `theorem.carrier.universal`
- `theorem.vocabulary.join` ← `term.constraint`, `theorem.invariance.orbit`
- `prediction.vocabulary.join` ← `theorem.vocabulary.join`
- `theorem.invariance.relations` ← `theorem.invariance.orbit`
- `theorem.hold.budget` ← `term.hold`
- `term.cut` ← `term.theory`, `term.hold`, `term.reach.theory` (`disclosure/reality.md`), `theorem.hold.budget`
- `theorem.model.admission` ← `term.theory`, `theorem.content.exclusion`
- `theorem.hold.sustainable` ← `term.hold`, `theorem.hold.budget`
- `theorem.hold.free` ← `term.hold`, `theorem.hold.budget`
- `theorem.carrier.ledger` ← `term.hold`, `theorem.hold.free`, `theorem.hold.budget`, `term.constraint`
- `theorem.disclosure.owed` ← `filed.disclosure.profession`, `term.disclosure`, `theorem.record.certify`, `theorem.model.admission`

### Filings

- `filed.carrier.searches`, taken from:
  - Fox (1971) (`fox1971`), the history of the caloric theory and its successes, Laplace's account of the speed of sound among them: “None”; the book, Open Library's record of its 1971 edition
  - Rumford (1798) (`rumford1798`), the boring of cannon, water brought to the boil by the friction alone, the source of the heat appearing inexhaustible: “None”; Philosophical Transactions 88, the paper's text
  - Joule (1850) (`joule1850`), the paddle-wheel measurements, the work that raises a pound of water one degree at a fixed rate of exchange: “None”; Philosophical Transactions 140, the paper's text
  - Michelson and Morley (1887) (`michelson-morley1887`), the results, no relative motion of the Earth and the medium found: “None”; Wikisource's text, the results
  - FitzGerald (1889) (`fitzgerald1889`), the letter proposing that moving bodies contract, which hides the drift: “None”; Wikisource's text of the letter
  - Lorentz (1904) (`lorentz1904`), section 1, the contraction of moving bodies given in his electron theory: “None”; Wikisource's text, section 1
  - Einstein (1905) (`einstein1905`), the introduction, the constancy of light's speed stated without the medium: “None”; Wikisource's text, the introduction
  - the instrument of each examination: none beyond the examination, since an examination of a text has no other; its span: none beyond the text's date
- `filed.disclosure.profession`, taken from:
  - Royal Society (n.d.) (`royalsociety-nd`), the passage in which the Society takes its motto, a web page without a date or a page number: “to verify all statements by an appeal to facts determined by experiment”; https://royalsociety.org/about-us/who-we-are/history/
  - Nosek et al. (2015) (`nosek-etal2015`), p. 1422: “vital features of science”; p. 1422, the article's first sentence
  - the instrument of each examination: none beyond the examination, since an examination of a text has no other; its span: none beyond the text's date

### Fits

No entries: no record of this theory has the grade fitted.

### Gaps

No entries among the records: every theorem and identity of this theory is checked, its evidence named in its record.

### The between

Settled as apparatus: left to each theory the account types: the between of a theory is what no admissible description separates at its kernel, and which descriptions are admissible that theory's records say, as the minimal theory of reality's do (`disclosure/reality.md`); the account names no admissible descriptions of its own candidates.

## Formalism

### Mathematical homes

Each record of the account that a Lean definition's docstring names, with those definitions, computed from the Lean sources; each object's carrier is under Kernel.

| Record | Lean definitions |
| --- | --- |
| `term.theory` | `CT.grain` (abbrev, `proofs/lean/CT/Basic.lean`, line 20); `CT.FormalTheory` (structure, `proofs/lean/CT/Basic.lean`, line 24); `CT.FormalTheory.admitted` (def, `proofs/lean/CT/Basic.lean`, line 33) |
| `term.hold` | `CT.crossings` (def, `proofs/lean/CT/Basic.lean`, line 41); `CT.rate` (def, `proofs/lean/CT/Basic.lean`, line 45) |
| `term.channel` | `CT.SoleChannel` (def, `proofs/lean/CT/Basic.lean`, line 50) |
| `term.proper` | `CT.IsProper` (def, `proofs/lean/CT/Basic.lean`, line 36) |
| `theorem.invariance.orbit` | `CT.inducedMap` (def, `proofs/lean/CT/Orbit.lean`, line 32) |
| `theorem.carrier.fitted` | `CT.CourseModel` (structure, `proofs/lean/CT/Fitted.lean`, line 23) |
| `theorem.record.certify` | `CT.checkedPairs` (def, `proofs/lean/CT/Basic.lean`, line 55) |
| `theorem.hold.sustainable` | `CT.Sustainable` (def, `proofs/lean/CT/Sustainable.lean`, line 39) |
| `theorem.vocabulary.join` | `CT.wordJoin` (def, `proofs/lean/CT/Join.lean`, line 21) |
| `theorem.hold.budget` | `CT.KeptBy` (def, `proofs/lean/CT/Budget.lean`, line 24) |
| `theorem.hold.free` | `CT.IsFree` (def, `proofs/lean/CT/Free.lean`, line 27); `CT.stepPartition` (def, `proofs/lean/CT/Free.lean`, line 32) |

No Lean definition names the definitions `term.constraint`, `term.disclosure` and `term.cut`.

### Theorems and their proofs

Each theorem and identity of the account, with the part of the paper printing or unfolding its proof, its Lean files and the files of the exact tests that tried its statement first, as its record names them.

| Record | In the paper | Lean | Exact tests | Status |
| --- | --- | --- | --- | --- |
| `theorem.invariance.orbit` | Appendix A | `proofs/lean/CT/Orbit.lean` | `proofs/checks/test_invariance.py`, `tests/test_disclosure.py` | checked |
| `theorem.redescription.detector` | Appendix A | `proofs/lean/CT/Detector.lean` | `proofs/checks/test_detector.py` | checked |
| `identity.regress.coarsening` | §IV | `proofs/lean/CT/Coarsening.lean` | `proofs/checks/test_reach.py` | checked |
| `theorem.record.certify` | §VI | `proofs/lean/CT/Certify.lean` | `proofs/checks/test_records.py` | checked |
| `theorem.reality.constraint` | §V | `proofs/lean/CT/Thesis.lean` | `proofs/checks/test_records.py` | checked |
| `theorem.content.exclusion` | §VI | `proofs/lean/CT/Exclusion.lean` | `proofs/checks/test_records.py` | checked |
| `theorem.record.registerable` | §VI | `proofs/lean/CT/Registerable.lean` | `proofs/checks/test_records.py` | checked |
| `theorem.carrier.fitted` | §VI | `proofs/lean/CT/Fitted.lean` | `proofs/checks/test_records.py` | checked |
| `theorem.carrier.universal` | §VII | `proofs/lean/CT/Universal.lean` | `proofs/checks/test_records.py` | checked |
| `theorem.vocabulary.join` | §X | `proofs/lean/CT/Join.lean` | `proofs/checks/test_records.py` | checked |
| `theorem.invariance.relations` | Appendix A | `proofs/lean/CT/Relations.lean` | `proofs/checks/test_invariance.py`, `tests/test_disclosure.py` | checked |
| `theorem.hold.budget` | Appendix A | `proofs/lean/CT/Budget.lean` | `proofs/checks/test_holds.py` | checked |
| `theorem.model.admission` | §VI | `proofs/lean/CT/Admission.lean` | `proofs/checks/test_records.py` | checked |
| `theorem.hold.sustainable` | Appendix A | `proofs/lean/CT/Sustainable.lean` | `proofs/checks/test_holds.py` | checked |
| `theorem.hold.free` | Appendix A | `proofs/lean/CT/Free.lean` | `proofs/checks/test_holds.py` | checked |
| `theorem.carrier.ledger` | §VII | `proofs/lean/CT/Ledger.lean` | `proofs/checks/test_holds.py` | checked |
| `theorem.disclosure.owed` | §X | `proofs/lean/CT/Owed.lean` | `proofs/checks/test_records.py` | checked |

### Invariance tests

- Relabeling: `theorem.invariance.orbit` and `theorem.invariance.relations`, run as code by `tests/test_disclosure.py::test_relabeling_changes_the_text_exactly_at_the_tokens`, the test their evidence names, which the validator runs on the records, the kernels and every rendered document, this one included.
- Redescription: `theorem.redescription.detector`, status checked, by `proofs/lean/CT/Detector.lean` and `proofs/checks/test_detector.py`, over the case sets of `cases/detector.yaml`.
- Cut-invariant: stated by `term.cut` and not run here, and not owed by this paper: it needs only the first order (Appendix A), and each theorem of the minimal theory of reality is stated for an arbitrary event and an arbitrary description made at it and proved from its two constraints alone, which is the sense in which the paper calls that theory cut-invariant. A test over an enumerated space of cuts would separate the claims bound to one cut, whose distinctions Appendix A leaves to the account's specification.

### The validator's soundness

Settled as apparatus: the relabeling test decides whether two renderings carry one content on the ground of `theorem.invariance.orbit`, with `theorem.invariance.relations` for the relations: two formalizations are renamings of each other exactly when they share a kernel and pull their relations back to the same relations on the candidates, so a rendering that changes only where tokens stand carries the content it carried. That ground is named here, and no display of its own states it.

### What the formalism leaves out

Computed from the records and the labels table:

- the records no Lean declaration proves, each stipulated or taken from a work: `term.theory`, `term.hold`, `term.channel`, `term.constraint`, `term.proper`, `term.disclosure`, `term.cut`, `filed.carrier.searches` and `filed.disclosure.profession`;
- the records whose displays carry words asserted as the paper's construal, the rest of each stated in Lean: `theorem.reality.constraint` (1), `theorem.carrier.fitted` (1), `theorem.carrier.ledger` (3), `theorem.carrier.universal` (1), `theorem.disclosure.owed` (1), `theorem.vocabulary.join` (1);
- the rows of `labels/labels.yaml` no record uses: clock, side channel, enactment, transport, invariant, orders, between, register, residue, arity.

### Open items

No entries: no record of the account is open.

## Labels and keys

Each display's label, the words it defines or its title, beside its key; a dash marks a display with neither.

| Label | Key |
| --- | --- |
| description, grain, blocks, formal theory, candidates, verdict, admitted class | `term.theory` |
| course, hold, crosses, rate, tolerance | `term.hold` |
| sole-channel | `term.channel` |
| relabeling, constraint | `term.constraint` |
| about reality, proper | `term.proper` |
| typing disclosure, inference disclosure | `term.disclosure` |
| — | `filed.carrier.searches` |
| — | `filed.disclosure.profession` |
| — | `theorem.invariance.orbit` |
| — | `theorem.redescription.detector` |
| — | `identity.regress.coarsening` |
| What a record cannot certify | `theorem.record.certify` |
| — | `theorem.reality.constraint` |
| Content is exclusion | `theorem.content.exclusion` |
| Registerability | `theorem.record.registerable` |
| The carrier is a fitted model taken as a cause | `theorem.carrier.fitted` |
| Universal carriage | `theorem.carrier.universal` |
| — | `theorem.vocabulary.join` |
| — | `theorem.invariance.relations` |
| The bound | `theorem.hold.budget` |
| cut, cut-invariant, first order | `term.cut` |
| Admission is never identification | `theorem.model.admission` |
| The world need not single out one individuation | `theorem.hold.sustainable` |
| The exact case | `theorem.hold.free` |
| The decay ledger | `theorem.carrier.ledger` |
| — | `theorem.disclosure.owed` |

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

