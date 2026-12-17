<!-- GENERATED from the paper's sources; edit those, not this file. -->
# Every theory about reality is a constraint theory: the claims as records, with Lean 4 proofs and exact checks

**What it is.** The repository that holds the paper's checks: its claims as records, their proofs, and the renders generated from both, in three layers. The records in `claims/` are the theory, one record per claim the paper displays, under the key that heads its display; each states its grade, its statement, the claims it consumes and where it comes from. Every technical word of a record is a token of the labels table in `labels/`, so a renaming edits that table alone, and the validator shows that relabeling changes the text where tokens stand and nowhere else.

**What it proves.** In Lean 4 with Mathlib, with no sorry and no added axiom, in 147 declarations: each theorem and identity the paper displays, among them the thesis, the five consequences, the minimal theory of reality's horizon, present, mediation and correction, universal carriage, the decay ledger, the sustainable holds, and Price's identity, Lewontin's principle and the fundamental theorem. `proofs/blueprint.md` links each derived claim to the declarations that prove it.

**What it computes.** Each theorem tested exactly on small cases in `proofs/checks/`, on the partition lattice the library in `lattice/` computes, the detector on the case sets in `cases/`; the validator, which runs every check a valid disclosure passes, on the records and on each disclosure, and writes `validator/report.md`; and the renders, generated, never typed or drawn: the tables in `tables/`, the figures in `figures/`, and in `disclosure/` the dependency map and each theory's disclosure, its typing and its inference.

**Records.** `claims/kernels.yaml` gives each disclosed theory its kernel, and `claims/ledger.yaml` the graph's version with every record it superseded, kept as it stood. `searches/` holds the record of each search a sentence about a literature rests on: its queries, what they returned on the day they ran, and the results examined. `tables/differencing.md` sets each part of the account beside the positions nearest it in the literature, with what the account recovers and what it adds.

**What it is not.** It holds no measurement and no experiment, so it runs none, and it is not a library or a product: each file answers a claim of the paper, and the table in its README says which. The claims hold or fail the same without it; what it settles is whether anyone has to take them on trust.

**Check.** `pip install -e ".[dev]"`, then `make validate` for the validator and `make check` for every check and test; `make lean` rebuilds the proofs with the Lean toolchain and packages that `proofs/lean/` pins.

**Relation.** It supplements the paper, whose data availability statement cites this archive, and each record carries the other's DOI in its related works.

## Every theory about reality is a constraint theory

**Question.** What does a theory about reality say about it? The paper argues that a theory says something about reality only by excluding ways reality could be, so every theory about reality is a constraint theory, and that a substance or force posited to carry a constraint is then a further claim, owing an account of its own. Six theories, from mechanics to grammar, come first, set side by side before any definition: mechanics in its action form, the second law, natural selection, asset pricing, a statute, and generative grammar.

**Object.** A formal theory: a grain on a set X of candidates, the kernel of a description d, the pairs it records alike, together with a verdict v that depends on a candidate only through its block; its admitted class is A = v⁻¹(1). The constraint a theory states is the quotient X/ker d with the relations its formalizations induce on the blocks, taken up to isomorphism, and a theory is proper, about reality, when its rejected set is not empty. What a theory's makers posited to carry its exclusion is its carrier, and how the posit has fared is its ledger. The apparatus is finite combinatorics, on the partition lattice.

**Results.** (1) Every theory about reality is a constraint theory: whatever it says about reality, it says by the candidates it rejects, at the grain at which it rejects them. (2) Five consequences, each through an exhibit: content is exclusion; a constraint over courses is registerable only by records of two times or more; the carrier is a fitted model taken as a cause; no function of a description's outputs separates two candidates the description merges, and no description checks itself; admission is never identification. (3) A minimal constraint theory of reality, situatedness and finite reach: every span has a horizon, no site fixes the present, mediation is forced and tops are coarse, and self-correction is retrospective and distributed. (4) Universal carriage: a constraint that holds in every instance of its domain admits no contrast, so no contrast method exhibits a specific carrier for it; it fails if one constraint, classed as universal independently of the search, had a specific carrier found by a contrast method, and the searches for caloric and for a medium at rest are filed from the record as having ended without one, or with one kept only by exemption. (5) The decay ledger: a claim that a substrate carries a constraint owes the substrate's rate, the constraint's drift and the match, and the constraint's drift is at most the substrate's rate; the ledger's outcomes sort the gallery. (6) The world need not single out one individuation: the sustainable holds are closed under coarsening but not, in general, under common refinement, and the smallest case without a finest one has three points. (7) The standing dispute-form "is this regularity a force or a mere summary" dissolves by level, worked end to end on the dispute over selection through Price's identity, an exact case of Lewontin's principle, and the fundamental theorem in its simplest form. (8) A field that professes checkability owes, for each theory about reality it publishes, a disclosure of its typing and of how each claim is reached, and a join on words is not invariant under relabeling. Each theorem and identity is proved in Lean 4 against Mathlib and checked exactly on small sets; each filed claim is taken from the record.

**What it is not.** It does not claim that any of the gallery's theories is wrong: every constraint is kept, and only the carrier claims are audited, so where a carrier has fared badly, the theory it was posited for has not. It takes no side on realism: it types what is kept and audits carrier claims by a ledger. Each part has an antecedent, Popper's content as what a theory forbids, the semantic view, minimal-model and constraint-based explanations, and structural realism, built on the gallery's pattern, with caloric and the aether as standard cases in the debate over the pessimistic meta-induction; none supplies checking as a set of pairs that can be counted, admission that never identifies, and a prediction that one found carrier would refute.

**Table of contents.**

- I Method, declared
- II The gallery
- III The object, taught as used
- IV A minimal constraint theory of reality
- V The thesis and the qualifier
- VI Five consequences, each through an exhibit
- VII The carrier question, run back across the gallery
- VIII One dissolution, worked end to end
- IX Screening
- X What the thesis obliges
- Appendix A Proofs. Appendix B Displays and their keys. Appendix C A minimal constraint theory of selection.

**Terms.** Description: a map from what is available at a site to what is recorded there. Grain: a description's kernel, the pairs it records alike, whose classes are its blocks. Formal theory: a grain on a set of candidates together with a verdict that depends on a candidate only through its block. Admitted class: the candidates the verdict admits. Constraint: the quotient of the candidates by the grain, with the relations its formalizations induce on the blocks, taken up to isomorphism. Proper: a theory whose rejected set is not empty, certified only by exhibiting a candidate it rejects. Carrier: what a theory's makers posited to carry its exclusion. Ledger: how the posit has fared. Hold: a quantity stipulated invariant over a span at a grain; its rate is the number of crossings per unit of span. Sole channel: each later description factors through the one before. Cut: the standpoint from which a description registers, the site at which it is made, the grain it holds and the order in which it takes up what reaches it. Typing disclosure: a theory's candidates, its grain, the constraint it states, its admitted class and each claim's standing. Inference disclosure: which claims are derived and from what, which are filed from the record, and which are fitted to one.

## Abstract

A theory says something about reality only by excluding descriptions of it, so every theory about reality types as candidates, constraints, and an admitted class. I state the typing, derive what it buys, and run it across domains: mechanics in action form, where the constraint is criticality and no carrier is owed; the second law, where the constraint is monotone loss under a sole channel and the carrier was hunted and abandoned; selection, equilibrium, statute, and grammar beside them. Three results organize the cases. A constraint carried by every substrate admits no contrast class, so a search for its specific carrier finds none, or keeps one only by exempting it from test — a retrodiction the record bears out for caloric and the aether, with a stated falsifier. A theory that fixes a constraint to a substrate owes a decay ledger — the substrate's rate against the constraint's drift — and the ledger's outcomes sort the gallery. And the standing dispute-form “is this regularity a force or a mere summary” dissolves by level, as the dispute over selection shows. What the thesis obliges closes the paper: a field that professes checkability owes, for each theory about reality it publishes, a disclosure of its typing and of how each claim is reached.

## How to rerun each check

From this folder, once `pip install -e ".[dev]"` has installed the packages `pyproject.toml` names, each check reruns by one target of the `Makefile`:

- `make validate`: the validator, which runs every check a valid disclosure passes, on the records and on each disclosure, the relabeling test among them, and writes `validator/report.md`
- `make check`: the generated files and the validator's report current, then the tests and the exact checks in `proofs/checks/`
- `make generate`: regenerate the generated files, the values, the tables, the figures' sources, the paper's parts, the disclosures and the report
- `make lean`: build the Lean proofs in `proofs/lean/` with the toolchain and packages it pins, and rewrite the stored report the checks take in, `proofs/lean.json`
- `make paper`: build the paper, `paper/paper.pdf`, from `paper/paper.tex`

## The folders

- `claims/`: the records, one per claim the paper displays (`claims.yaml`), each disclosed theory's kernel (`kernels.yaml`), the theories (`theories.yaml`), the predictions (`predictions.yaml`) and the graph's version with every record it superseded (`ledger.yaml`)
- `labels/`: the labels table, every technical word of a record as one row
- `proofs/`: the Lean project in `proofs/lean/`, the exact checks in `proofs/checks/`, the stored report of the Lean build, and `proofs/blueprint.md`, which links each derived claim to the declarations that prove it
- `lattice/`: the library that computes the partition lattice and the constructions the checks run on
- `cases/`: the case sets the detector runs on
- `tables/`: the generated tables, with `tables/renders.md` listing each render with the function that writes it
- `figures/`: the generated figures, as TikZ source
- `disclosure/`: the dependency map and each theory's disclosure, rendered from the records
- `validator/`: the validator and its report, `validator/report.md`
- `searches/`: each search a sentence about a literature rests on, its queries and what they returned
- `paper/`: the paper's source, its generated parts and the built paper
- `src/`: the work's package, `ct`, with its values and notation, and the shared package, `repokit`
- `tests/`: the tests of the code and the generated files
- `Makefile`, `pyproject.toml`: the targets above, and the packages at their floors
- `CITATION.cff`, `.zenodo.json`: how to cite the paper, and this archive's record for Zenodo
- `LICENSE`: the MIT license, for the code and the text alike

## DOIs and the site

- This archive: https://doi.org/10.5281/zenodo.25323309
- The paper: https://doi.org/10.5281/zenodo.25323343

## Which file answers which claim

The disclosure of the account the paper teaches, `disclosure/account.md`, carries its typing, its inference and its formalism, and `disclosure/reality.md` and `disclosure/selection.md` carry the typing and the inference of the two minimal theories it builds. Where a sentence of the paper about what a literature holds or lacks rests on a search rather than on the works it cites, `searches/` holds the search: its queries, what they returned and the results examined. The table below gives, for each claim, the files that answer it, with the declarations in Lean that prove it and the functions that compute its display's formulas, and the disclosure that displays it; its record is in `claims/claims.yaml`. The table of equations after it gives each display whose formula the code computes, under its key, with those functions and the checks that reach the formula by another route.

| Claim | In the paper | Lean proof | Exact checks | Computed by | Disclosure |
| --- | --- | --- | --- | --- | --- |
| term.theory | stipulated, §III | — | — | lattice/partitions.py (kernel) | disclosure/account.md |
| term.hold | stipulated, §III | — | — | lattice/holds.py (crossings, rate) | disclosure/account.md |
| term.channel | stipulated, §III | — | — | — | disclosure/account.md |
| theorem.invariance.orbit | proved in full, Appendix A | proofs/lean/CT/Orbit.lean (exists_equiv_comp_iff_ker_eq) | proofs/checks/test_invariance.py, tests/test_disclosure.py | — | disclosure/account.md |
| term.constraint | stipulated, §III | — | — | — | disclosure/account.md |
| theorem.redescription.detector | proved in full, Appendix A | proofs/lean/CT/Detector.lean (isGreatest_sSup_fixed_le_ker) | proofs/checks/test_detector.py | lattice/groups.py (detector, fixed_partitions, is_fixed, move_blocks); lattice/partitions.py (join, join_all) | disclosure/account.md |
| term.reach.theory | stipulated, §IV | — | — | lattice/reach.py (cones, fixes, has_finite_reach, restriction, site_distance) | disclosure/reality.md |
| identity.reach.composition | unfolded beside its display, §IV | proofs/lean/CT/Reach.lean (cone_subset_cone_of_reach, situated_combination) | proofs/checks/test_reach.py | — | disclosure/reality.md |
| theorem.reach.horizon | proved in full, §IV | proofs/lean/CT/Reach.lean (dist_le_of_reach) | proofs/checks/test_reach.py | — | disclosure/reality.md |
| theorem.reach.present | proved in full, §IV | proofs/lean/CT/Reach.lean (dist_le_of_fixes, not_fixes_present) | proofs/checks/test_reach.py | src/ct/values.py (between) | disclosure/reality.md |
| identity.regress.coarsening | unfolded beside its display, §IV | proofs/lean/CT/Coarsening.lean (ker_le_ker_of_eq_comp) | proofs/checks/test_reach.py | lattice/partitions.py (refines) | disclosure/account.md |
| theorem.reach.mediation | proved in full, §IV | proofs/lean/CT/Reach.lean (card_relays_of_chain, ker_le_ker_top_of_soleChannel) | proofs/checks/test_reach.py | src/ct/values.py (relay_kernels, relay_sites) | disclosure/reality.md |
| theorem.reach.correction | proved in full, §IV | proofs/lean/CT/Reach.lean (not_fixes_system_present, lag_of_fixes, ker_first_le_of_soleChannel) | proofs/checks/test_reach.py | — | disclosure/reality.md |
| theorem.reality.constraint | proved in full, §V | proofs/lean/CT/Thesis.lean (constraint_of_proper) | proofs/checks/test_records.py | — | disclosure/account.md |
| term.proper | stipulated, §V | — | — | — | disclosure/account.md |
| theorem.content.exclusion | proved in full, §VI | proofs/lean/CT/Exclusion.lean (agree_on_records) | proofs/checks/test_records.py | — | disclosure/account.md |
| theorem.record.registerable | proved in full, §VI | proofs/lean/CT/Registerable.lean (two_le_card_of_rejects) | proofs/checks/test_records.py | — | disclosure/account.md |
| theorem.carrier.fitted | proved in full, §VI | proofs/lean/CT/Fitted.lean (fitted_model_unseparated) | proofs/checks/test_records.py | — | disclosure/account.md |
| theorem.record.certify | proved in full, §VI | proofs/lean/CT/Certify.lean (comp_eq_of_merges, consistent_grains_eq_Iic, checkedPairs_props) | proofs/checks/test_records.py | lattice/partitions.py (checked_count, checked_pairs); src/ct/values.py (checking_values) | disclosure/account.md |
| theorem.model.admission | proved in full, §VI | proofs/lean/CT/Admission.lean (admission_not_identification) | proofs/checks/test_records.py | — | disclosure/account.md |
| theorem.carrier.ledger | proved in full, §VII | proofs/lean/CT/Ledger.lean (crossings_subset_and_drift_le, crossings_empty_of_rate_zero, block_function_const) | proofs/checks/test_holds.py | — | disclosure/account.md |
| theorem.carrier.universal | proved in full, §VII | proofs/lean/CT/Universal.lean (no_contrast_of_universal) | proofs/checks/test_records.py | — | disclosure/account.md |
| filed.carrier.searches | taken from Fox (1971); Rumford (1798); Joule (1850); Michelson and Morley (1887); FitzGerald (1889); Lorentz (1904); Einstein (1905) | — | — | — | disclosure/account.md |
| theorem.hold.sustainable | proved in full, Appendix A | proofs/lean/CT/Sustainable.lean (sustainable_of_le, crossings_inf, exists_isLeast_iff_sInf_minimal, three_points_no_finest, exists_finest_of_small) | proofs/checks/test_holds.py | lattice/holds.py (sustainable, sustainable_holds); lattice/partitions.py (meet, meet_all); src/ct/values.py (course_values) | disclosure/account.md |
| filed.disclosure.profession | taken from Royal Society (n.d.); Nosek et al. (2015) | — | — | — | disclosure/account.md |
| term.disclosure | stipulated, §X | — | — | — | disclosure/account.md |
| theorem.disclosure.owed | proved in full, §X | proofs/lean/CT/Owed.lean (owed_core) | proofs/checks/test_records.py | — | disclosure/account.md |
| theorem.vocabulary.join | proved in full, §X | proofs/lean/CT/Join.lean (exists_renaming_changes_wordJoin) | proofs/checks/test_records.py | — | disclosure/account.md |
| term.cut | stipulated, Appendix A | — | — | — | disclosure/account.md |
| theorem.invariance.relations | proved in full, Appendix A | proofs/lean/CT/Relations.lean (exists_equiv_carrying_iff) | proofs/checks/test_invariance.py, tests/test_disclosure.py | — | disclosure/account.md |
| theorem.hold.budget | proved in full, Appendix A | proofs/lean/CT/Budget.lean (rate_le_of_kept, crossings_subset_and_rate_le_of_le) | proofs/checks/test_holds.py | lattice/holds.py (kept) | disclosure/account.md |
| theorem.hold.free | proved in full, Appendix A | proofs/lean/CT/Free.lean (isFree_iff) | proofs/checks/test_holds.py | lattice/holds.py (free, step_partition); lattice/partitions.py (generated) | disclosure/account.md |
| term.selection.theory | stipulated, Appendix C | — | — | lattice/census.py (cov, descends, fitness, mean, offspring_sum, transmits_faithfully, var) | disclosure/selection.md |
| theorem.selection.price | proved in full, Appendix C | proofs/lean/CT/Selection.lean (price) | proofs/checks/test_selection.py | lattice/census.py (change_in_mean, price_sides, selection_term) | disclosure/selection.md |
| theorem.selection.faithful | proved in full, Appendix C | proofs/lean/CT/Selection.lean (lewontin) | proofs/checks/test_selection.py | lattice/census.py (change_in_mean, selection_term) | disclosure/selection.md |
| theorem.selection.fitness | proved in full, Appendix C | proofs/lean/CT/Selection.lean (fisher) | proofs/checks/test_selection.py | lattice/census.py (var) | disclosure/selection.md |


| Equation | Computed by | Checked by |
| --- | --- | --- |
| `term.theory` | `lattice.partitions`: [`kernel`](lattice/partitions.py#L40) | `test_a_kernel_is_the_pairs_a_map_records_alike` |
| `term.hold` | `lattice.holds`: [`crossings`](lattice/holds.py#L24), [`rate`](lattice/holds.py#L31) | `test_a_step_crosses_a_hold_exactly_where_no_block_holds_both_its_states` |
| `theorem.redescription.detector` | `lattice.groups`: [`detector`](lattice/groups.py#L101), [`fixed_partitions`](lattice/groups.py#L86), [`is_fixed`](lattice/groups.py#L79), [`move_blocks`](lattice/groups.py#L67); `lattice.partitions`: [`join`](lattice/partitions.py#L116), [`join_all`](lattice/partitions.py#L134) | `test_the_join_of_the_fixed_refinements_is_their_unique_coarsest`; `test_meet_and_join_are_the_bounds_the_order_gives` |
| `term.reach.theory` | `lattice.reach`: [`cones`](lattice/reach.py#L20), [`fixes`](lattice/reach.py#L78), [`has_finite_reach`](lattice/reach.py#L44), [`restriction`](lattice/reach.py#L70), [`site_distance`](lattice/reach.py#L37) | `test_no_site_fixes_the_present`; `test_cones_are_the_closure_of_the_hops` |
| `theorem.reach.present` | `values`: [`between`](src/ct/values.py#L101) | `test_no_site_fixes_the_present` |
| `identity.regress.coarsening` | `lattice.partitions`: [`refines`](lattice/partitions.py#L80) | `test_refinement_is_the_inclusion_of_relations` |
| `theorem.reach.mediation` | `values`: [`relay_kernels`](src/ct/values.py#L119), [`relay_sites`](src/ct/values.py#L111) | `test_mediation_is_forced`; `test_tops_are_coarse_along_the_sole_channel` |
| `theorem.record.certify` | `lattice.partitions`: [`checked_count`](lattice/partitions.py#L73), [`checked_pairs`](lattice/partitions.py#L65); `values`: [`checking_values`](src/ct/values.py#L62) | `test_what_a_record_cannot_certify`; `test_two_lines_check_each_other_on_the_band_between_them` |
| `theorem.hold.sustainable` | `lattice.holds`: [`sustainable`](lattice/holds.py#L61), [`sustainable_holds`](lattice/holds.py#L67); `lattice.partitions`: [`meet`](lattice/partitions.py#L87), [`meet_all`](lattice/partitions.py#L124); `values`: [`course_values`](src/ct/values.py#L78) | `test_rate_is_monotone_and_a_meet_is_crossed_where_either_member_is`; `test_the_sustainable_holds_and_the_least_element_criterion`; `test_meet_and_join_are_the_bounds_the_order_gives` |
| `theorem.hold.budget` | `lattice.holds`: [`kept`](lattice/holds.py#L39) | `test_the_bound_a_kept_hold_has_its_rate_within_the_budget` |
| `theorem.hold.free` | `lattice.holds`: [`free`](lattice/holds.py#L54), [`step_partition`](lattice/holds.py#L46); `lattice.partitions`: [`generated`](lattice/partitions.py#L109) | `test_the_free_holds_are_the_coarsenings_of_the_step_partition` |
| `term.selection.theory` | `lattice.census`: [`cov`](lattice/census.py#L60), [`descends`](lattice/census.py#L73), [`fitness`](lattice/census.py#L40), [`mean`](lattice/census.py#L54), [`offspring_sum`](lattice/census.py#L46), [`transmits_faithfully`](lattice/census.py#L83), [`var`](lattice/census.py#L66) | `test_census_quantities` |
| `theorem.selection.price` | `lattice.census`: [`change_in_mean`](lattice/census.py#L90), [`price_sides`](lattice/census.py#L105), [`selection_term`](lattice/census.py#L97) | `test_prices_identity_on_every_asexual_record`; `test_prices_identity_and_lewontins_principle_on_two_parent_records` |
| `theorem.selection.faithful` | `lattice.census`: [`change_in_mean`](lattice/census.py#L90), [`selection_term`](lattice/census.py#L97) | `test_prices_identity_and_lewontins_principle_on_two_parent_records`; `test_lewontins_principle_on_every_faithful_asexual_record` |
| `theorem.selection.fitness` | `lattice.census`: [`var`](lattice/census.py#L66) | `test_the_fundamental_theorem_on_every_faithful_three_census_record` |

