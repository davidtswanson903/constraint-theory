"""The graph as the disclosure's specification records it, on the records and on seeded bad cases: every record's
grade, the claims it consumes and its source by grade; every consumption edge resolving, with no cycle; every theorem
and identity derived or flagged open; each disclosed theory's kernel and the relations over its classes; the graph's
version, whose digest the records must still give, with its ledger of superseded records; and the validator's report,
current."""
import importlib

from repokit import sources
from ct import labels, validator


def test_every_record_states_its_grade_what_it_consumes_and_its_source():
    """Known solution: the registry as it stands, each grade with the source the specification gives it."""
    found = validator.record_problems(sources.claims(), sources.predictions())
    assert not found, found


def test_a_wrong_grade_a_missing_source_and_a_stray_proof_file_are_found():
    claims = {"term.a": {"grade": "theorem", "consumes": [], "section": "§2", "source": {"stipulated": "§2"}},
              "identity.b": {"grade": "identity", "consumes": [], "section": "§2",
                             "source": {"unfolded": "§3", "lean": ["proofs/lean/X.lean"]},
                             "evidence": ["lean:proofs/lean/Y.lean::y"]},
              "theorem.c": {"grade": "theorem", "consumes": ["term.a"], "section": "§2"},
              "filed.d": {"grade": "filed", "section": "§8", "source": {"read_from": [], "printed": "§8"}},
              "fitted.e": {"grade": "fitted", "consumes": [], "source": {"family": "a family", "record": " "}},
              "theorem.f": {"grade": "lemma", "consumes": []}}
    predictions = {"prediction.g": {"consumes": ["theorem.c"], "display": "theorem.f"}}
    found = validator.record_problems(claims, predictions)
    expected = ["term.a: grade theorem", "identity.b: unfolded in §3", "identity.b: its proof files",
                "theorem.c: no source", "filed.d: no list of the claims it consumes", "filed.d: a filed's source names ['printed']",
                "fitted.e: a fitted claim names no record", "theorem.f: grade 'lemma'", "prediction.g: shown in the display of theorem.f"]
    for start in expected:
        assert any(p.startswith(start) for p in found), (start, found)


def test_each_theory_has_its_kernel_read_from_its_definitions():
    """Known solution: the three kernels beside the claims, every entry taken from its theory's definitions and every
    text a form whose tokens resolve."""
    found = validator.kernel_problems(validator.kernels(), validator.theories(), labels.table())
    assert not found, found


def test_a_kernel_read_from_another_theory_or_relating_nothing_is_found():
    theories = {"t": {"admitted_class": ["term.t"]}, "u": {"admitted_class": ["term.u"]}}
    kernels = {"t": {"objects": [{"key": "site", "carrier": "a ⟦site⟧", "defined_by": "term.t"},
                                 {"key": "thing", "carrier": "x", "defined_by": "term.u"}],
                     "told_apart": [{"form": "two ⟦nowhere⟧", "defined_by": "term.t"}],
                     "relations": [{"name": "r", "form": "x r y", "relates": ["site", "ghost"], "defined_by": "term.t"}]},
               "v": {"objects": [], "told_apart": []}}
    found = validator.kernel_problems(kernels, theories, labels.table())
    expected = ["u: a disclosed theory with no kernel", "v: a kernel of no disclosed theory", "v: a kernel needs",
                "t.objects[1]: taken from term.u", "t.objects[1]: thing is no row", "t.relations[0]: relates ghost",
                "t.told_apart[0].form: "]
    for start in expected:
        assert any(p.startswith(start) for p in found), (start, found)


def test_the_ledger_holds_the_records_digest_at_its_version():
    """Known solution: the ledger as it stands, at version 1 with nothing superseded."""
    found = validator.ledger_problems(validator.ledger(), sources.claims(), sources.predictions())
    assert not found, found


def test_a_changed_record_and_a_superseded_record_without_its_date_are_found():
    """A record whose statement changes without the version raised is found by the digest, and a superseded record
    must keep its key, version, date, statement and why, held until a version before the current one."""
    claims = {"theorem.a": {"grade": "theorem", "statement": "One.", "consumes": []}}
    entry = {"version": 2, "digest": validator.digest(claims, {}),
             "superseded": [{"key": "theorem.a", "until": 1, "date": "2026-11-24", "statement": "Zero.", "why": "restated"}]}
    assert validator.ledger_problems(entry, claims, {}) == []
    changed = {"theorem.a": {**claims["theorem.a"], "statement": "Two."}}
    assert any("the records changed since version 2" in p for p in validator.ledger_problems(entry, changed, {}))
    entry["superseded"] += [{"key": "theorem.a", "until": 2, "statement": "One.", "why": "restated"}]
    found = validator.ledger_problems(entry, claims, {})
    assert [p.split(":")[0] for p in found] == ["superseded[1]"] and "names no date" in found[0], found


def test_every_edge_resolves_and_the_chain_is_acyclic():
    """Known solution: the registry as it stands, by the validator's own walk of the edges."""
    found = validator.edge_problems(sources.claims(), sources.predictions())
    assert not found, found


def test_a_cycle_and_an_edge_to_nothing_are_found():
    claims = {"term.a": {"consumes": []}, "theorem.b": {"consumes": ["theorem.c"]},
              "theorem.c": {"consumes": ["theorem.b", "term.a"]}, "theorem.d": {"consumes": ["theorem.missing"]}}
    found = validator.edge_problems(claims, {"prediction.e": {"consumes": ["prediction.f"]}})
    assert "theorem.d: consumes theorem.missing, which is no claim" in found, found
    assert "prediction.e: consumes prediction.f, which is no claim" in found, found
    assert any(p.startswith("a cycle: ") and "theorem.b" in p and "theorem.c" in p for p in found), found


def test_every_theorem_derives_or_is_flagged_open():
    found = validator.derivation_problems(sources.claims())
    assert not found, found


def test_a_claim_neither_derived_nor_flagged_is_found():
    found = validator.derivation_problems({"theorem.a": {"status": "checked"}, "identity.b": {"status": "stated"},
                                           "theorem.c": {"status": "open"}, "term.d": {"status": "stated"}})
    assert [p.split(":")[0] for p in found] == ["theorem.a", "identity.b"], found


def test_the_validator_report_is_current():
    """The report the paper cites, written by `python -m ct.validator`, is what the checks give now, every one
    passing."""
    command = importlib.import_module("ct.validator.__main__")
    found = command.results()
    assert not [name for name, _, problems in found if problems], [(n, p) for n, _, p in found if p]
    assert command.REPORT.read_text(encoding="utf-8") == command.report(found), "run `python -m ct.validator`"


def test_each_span_of_a_displays_words_stands_in_its_statement():
    """Known solution: the kernels as they stand, each theory's candidates and constraints found word for word in the
    statement of the display they name."""
    found = validator.span_problems(validator.kernels(), sources.claims(), labels.table())
    assert not found, found


def test_a_span_not_in_its_display_a_constraint_without_its_rejection_and_a_stray_core_are_found():
    table = labels.table()
    claims = {"term.a": {"statement": "Its candidates are the sites at hand."}}
    kernels = {"t": {"objects": [{"key": "site"}],
                     "candidates": {"form": "the ⟦site:plural⟧ far away", "defined_by": "term.a"},
                     "constraints": [{"label": "site", "form": "the ⟦site:plural⟧ at hand", "defined_by": "term.a"}],
                     "core": {"object": "hop", "read_from": "a tab"}}}
    found = validator.span_problems(kernels, claims, table)
    assert any(p.startswith("t.candidates: its words are not in the statement") for p in found), found
    assert not any(p.startswith("t.constraints[0]: its words") for p in found), found
    assert any(p.startswith("t.constraints[0]: names no row") for p in found), found
    assert any(p.startswith("t.core: hop is no object") for p in found), found
