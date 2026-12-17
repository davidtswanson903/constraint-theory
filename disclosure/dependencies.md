<!-- GENERATED from the paper's sources; edit those, not this file. -->
# What each claim rests on

The dependency map, generated from what the claims and predictions consume (`claims/claims.yaml`, `claims/predictions.yaml`):
an arrow runs from a claim to each claim it uses. A claim uses another where its statement or its proof needs it.

```mermaid
graph BT
  term_theory[term.theory]
  term_hold[term.hold]
  term_channel[term.channel]
  theorem_invariance_orbit([theorem.invariance.orbit])
  term_constraint[term.constraint]
  theorem_redescription_detector([theorem.redescription.detector])
  term_reach_theory[term.reach.theory]
  identity_reach_composition([identity.reach.composition])
  theorem_reach_horizon([theorem.reach.horizon])
  theorem_reach_present([theorem.reach.present])
  identity_regress_coarsening([identity.regress.coarsening])
  theorem_reach_mediation([theorem.reach.mediation])
  theorem_reach_correction([theorem.reach.correction])
  theorem_reality_constraint([theorem.reality.constraint])
  term_proper[term.proper]
  theorem_content_exclusion([theorem.content.exclusion])
  theorem_record_registerable([theorem.record.registerable])
  theorem_carrier_fitted([theorem.carrier.fitted])
  theorem_record_certify([theorem.record.certify])
  theorem_model_admission([theorem.model.admission])
  theorem_carrier_ledger([theorem.carrier.ledger])
  theorem_carrier_universal([theorem.carrier.universal])
  filed_carrier_searches[filed.carrier.searches]
  theorem_hold_sustainable([theorem.hold.sustainable])
  filed_disclosure_profession[filed.disclosure.profession]
  term_disclosure[term.disclosure]
  theorem_disclosure_owed([theorem.disclosure.owed])
  theorem_vocabulary_join([theorem.vocabulary.join])
  term_cut[term.cut]
  theorem_invariance_relations([theorem.invariance.relations])
  theorem_hold_budget([theorem.hold.budget])
  theorem_hold_free([theorem.hold.free])
  term_selection_theory[term.selection.theory]
  theorem_selection_price([theorem.selection.price])
  theorem_selection_faithful([theorem.selection.faithful])
  theorem_selection_fitness([theorem.selection.fitness])
  reading_the_speed_of_light{{the speed of light}}
  reading_the_cosmological_horizon{{the cosmological horizon}}
  reading_registers_and_information_sets{{registers and information sets}}
  reading_the_knowledge_problem{{the knowledge problem}}
  reading_communication_and_the_reach_of_polities{{communication and the reach of polities}}
  reading_the_species_problem_and_units_of_selection{{the species problem and units of selection}}
  reading_mechanics_in_action_form{{mechanics in action form}}
  reading_the_second_law{{the second law}}
  reading_natural_selection{{natural selection}}
  reading_no-arbitrage_equilibrium{{no-arbitrage equilibrium}}
  reading_a_statute{{a statute}}
  reading_generative_grammar{{generative grammar}}
  reading_the_searches_on_record{{the searches on record}}
  reading_concept_misformation_and_entropy{{concept misformation and entropy}}
  prediction_prediction_carrier_universal>prediction.carrier.universal]
  prediction_prediction_vocabulary_join>prediction.vocabulary.join]
  term_hold --> term_theory
  term_channel --> term_theory
  theorem_invariance_orbit --> term_theory
  term_constraint --> term_theory
  theorem_redescription_detector --> term_theory
  term_reach_theory --> term_theory
  term_reach_theory --> term_constraint
  identity_reach_composition --> term_reach_theory
  theorem_reach_horizon --> term_reach_theory
  theorem_reach_present --> term_reach_theory
  theorem_reach_present --> theorem_reach_horizon
  identity_regress_coarsening --> term_theory
  theorem_reach_mediation --> term_reach_theory
  theorem_reach_mediation --> term_channel
  theorem_reach_mediation --> identity_regress_coarsening
  theorem_reach_correction --> theorem_reach_present
  theorem_reach_correction --> theorem_reach_mediation
  theorem_reality_constraint --> term_theory
  theorem_reality_constraint --> term_constraint
  theorem_reality_constraint --> term_proper
  term_proper --> term_theory
  theorem_content_exclusion --> term_theory
  theorem_content_exclusion --> term_proper
  theorem_record_registerable --> term_theory
  theorem_record_registerable --> term_hold
  theorem_record_registerable --> term_constraint
  theorem_carrier_fitted --> term_theory
  theorem_carrier_fitted --> theorem_record_certify
  theorem_carrier_fitted --> term_hold
  theorem_carrier_fitted --> term_constraint
  theorem_record_certify --> term_theory
  theorem_model_admission --> term_theory
  theorem_model_admission --> theorem_content_exclusion
  theorem_carrier_ledger --> term_hold
  theorem_carrier_ledger --> theorem_hold_free
  theorem_carrier_ledger --> theorem_hold_budget
  theorem_carrier_ledger --> term_constraint
  theorem_carrier_universal --> term_theory
  theorem_carrier_universal --> term_constraint
  theorem_hold_sustainable --> term_hold
  theorem_hold_sustainable --> theorem_hold_budget
  term_disclosure --> term_theory
  term_disclosure --> term_constraint
  theorem_disclosure_owed --> filed_disclosure_profession
  theorem_disclosure_owed --> term_disclosure
  theorem_disclosure_owed --> theorem_record_certify
  theorem_disclosure_owed --> theorem_model_admission
  theorem_vocabulary_join --> term_constraint
  theorem_vocabulary_join --> theorem_invariance_orbit
  term_cut --> term_theory
  term_cut --> term_hold
  term_cut --> term_reach_theory
  term_cut --> theorem_hold_budget
  theorem_invariance_relations --> theorem_invariance_orbit
  theorem_hold_budget --> term_hold
  theorem_hold_free --> term_hold
  theorem_hold_free --> theorem_hold_budget
  term_selection_theory --> term_theory
  term_selection_theory --> term_constraint
  theorem_selection_price --> term_selection_theory
  theorem_selection_faithful --> theorem_selection_price
  theorem_selection_fitness --> theorem_selection_faithful
  prediction_prediction_carrier_universal --> theorem_carrier_universal
  prediction_prediction_vocabulary_join --> theorem_vocabulary_join
  reading_the_speed_of_light --> term_reach_theory
  reading_the_speed_of_light --> theorem_reach_horizon
  reading_the_speed_of_light --> theorem_reach_present
  reading_the_cosmological_horizon --> theorem_reach_horizon
  reading_registers_and_information_sets --> theorem_reach_horizon
  reading_the_knowledge_problem --> theorem_reach_present
  reading_communication_and_the_reach_of_polities --> theorem_reach_mediation
  reading_the_species_problem_and_units_of_selection --> theorem_hold_sustainable
  reading_mechanics_in_action_form --> theorem_reality_constraint
  reading_mechanics_in_action_form --> theorem_carrier_ledger
  reading_the_second_law --> theorem_reality_constraint
  reading_the_second_law --> theorem_carrier_ledger
  reading_natural_selection --> theorem_carrier_ledger
  reading_natural_selection --> theorem_selection_faithful
  reading_no-arbitrage_equilibrium --> theorem_carrier_ledger
  reading_a_statute --> theorem_carrier_ledger
  reading_a_statute --> theorem_hold_budget
  reading_generative_grammar --> theorem_carrier_ledger
  reading_the_searches_on_record --> theorem_carrier_universal
  reading_the_searches_on_record --> filed_carrier_searches
  reading_concept_misformation_and_entropy --> theorem_vocabulary_join
```

