"""The disclosure's checks, run on the records and each on a seeded bad case: every display renders from its record
and every record is displayed; every filed claim carries its source; no orphan vocabulary; the relabeling test, which
runs theorem.invariance.orbit and theorem.invariance.relations as code; and the admitted class consumes only
disclosed claims. The same checks run on each theory's disclosure in disclosure/, with the format's own two, the
depth order and every required field present, each on the three documents and on a seeded bad case."""
import pytest
import yaml

from repokit import paths, sources
from ct import labels, tables, validator


@pytest.fixture(scope="module")
def table():
    return labels.table()


@pytest.fixture(scope="module")
def rows():
    return validator.records(sources.claims(), sources.predictions())


def theories() -> dict:
    return validator.theories()


HOLD = labels.Label("hold", "hold", "a quantity stipulated invariant", 2, {"plural": "holds"})
SITE = labels.Label("site", "site", "where a description is made", 1)


def test_every_display_renders_from_its_record(rows):
    """Known solution: the paper carries no display until it is built from its export, so nothing is out of place."""
    assert not validator.display_problems(sources.paper(), rows), validator.display_problems(sources.paper(), rows)


def test_a_display_without_a_record_and_a_record_without_its_display_are_found():
    found = validator.display_problems(r"\display{a} \display{c} \display{c}", {"a": {}, "b": {}, "c": {}})
    assert set(found) == {"b: displayed 0 times", "c: displayed 2 times"}, found
    shown = {"theorem.a": {}, "prediction.a": {"display": "theorem.a"}, "prediction.z": {"display": "theorem.z"}}
    found = validator.display_problems(r"\display{theorem.a}", shown)
    assert found == ["prediction.z: displayed 0 times"], found
    found = validator.display_problems(r"\display{a} \display{z}", {"a": {}})
    assert found == ["a display of z, which is no record"], found


def test_every_filed_claim_carries_its_source():
    assert not validator.filed_problems(sources.claims()), validator.filed_problems(sources.claims())


def test_a_filed_claim_without_its_source_is_found():
    found = validator.filed_problems({"filed.a": {}, "filed.b": {"source": {"read_from": [{"work": "A (2000)", "where": " "}]}},
                                      "term.c": {}})
    assert [p.split(":")[0] for p in found] == ["filed.a", "filed.b"], found


def test_no_orphan_vocabulary(rows, table):
    """Known solution: every defined word is a token, and every plain label word is listed as ordinary."""
    assert not validator.vocabulary_problems(rows, table), validator.vocabulary_problems(rows, table)


def test_an_orphan_word_and_an_unlisted_ordinary_word_are_found():
    table = {"hold": HOLD, "site": SITE}
    bad = {"a": {"form": "A *keep* is a ⟦hold⟧."},
           "b": {"form": "A hold at a ⟦site⟧."},
           "c": {"form": "It holds.", "ordinary": [{"word": "holds", "why": "is true"}]},
           "d": {"form": "It holds.", "ordinary": [{"word": "holds"}]}}
    found = validator.vocabulary_problems(bad, table)
    assert any(p.startswith("a.form: the defined word *keep*") for p in found), found
    assert any(p.startswith("b: 'hold' stands plain 1 times") for p in found), found
    assert not any(p.startswith("c:") for p in found), found
    assert any(p.startswith("d: an ordinary occurrence with no why") for p in found), found


def test_relabeling_changes_the_text_exactly_at_the_tokens(rows, table):
    """theorem.invariance.orbit and theorem.invariance.relations, run as code: under a permutation of the labels table
    that moves every word, every form and the table of displays change exactly where their tokens stand, the kernels on the rows
    agree, and every relation the table states on its rows pulls back alike."""
    problems = validator.relabeling_problems(rows, table, tables.documents())
    assert not problems, problems


def test_a_word_typed_outside_a_token_and_a_relabeling_that_merges_rows_are_found():
    table = {"hold": HOLD, "site": SITE}
    rows = {"a": {"statement": "A hold.", "form": "A ⟦hold⟧."}}
    typed = {"note": lambda t: [[("the hold is typed here", None)]]}
    found = validator.relabeling_problems(rows, table, typed)
    assert any("label words typed outside a token" in p for p in found), found
    merged = {"hold": HOLD, "site": labels.Label("site", "hold", "where a description is made", 1)}
    found = validator.relabeling_problems(rows, table, {}, moved=merged)
    assert any("theorem.invariance.orbit" in p for p in found), found
    restructured = {"hold": labels.Label("hold", "site", "where a description is made", 1),
                    "site": labels.Label("site", "hold", "a quantity stipulated invariant", 2, {"plural": "holds"})}
    found = validator.relabeling_problems(rows, table, {}, moved=restructured)
    assert any("theorem.invariance.relations" in p for p in found), found


def test_the_admitted_class_consumes_only_disclosed_claims():
    claims = sources.claims()
    assert not validator.admitted_problems(claims, theories()), validator.admitted_problems(claims, theories())


def test_an_undisclosed_claim_doing_work_is_found():
    claims = {"term.a": {"consumes": []}, "theorem.b": {"consumes": ["term.a", "theorem.hidden"]},
              "theorem.c": {"consumes": []}, "theorem.d": {"consumes": ["term.a"]}}
    found = validator.admitted_problems(claims, {"t": {"admitted_class": ["term.a"], "claims": ["theorem.b", "theorem.c"]}})
    assert any("theorem.hidden, which is no row" in p for p in found), found
    assert any("ends at theorem.c" in p for p in found), found
    assert any(p.startswith("theorem.d: belongs to no disclosed theory") for p in found), found


# --- the disclosures: each check on the three documents, and on a seeded bad case ---

from ct import disclosure  # noqa: E402


class Seeded:
    """A document as the checks take it in: its theory, its text, how each field stands, and its renderer's own words."""

    def __init__(self, theory, text, fields=None, own=()):
        self.theory, self._text, self.fields, self._own = theory, text, dict(fields or {}), list(own)

    def text(self):
        return self._text

    def own(self):
        return self._own


def docs_and_headings():
    table = labels.table()
    return disclosure.documents(table), {n: labels.render(w, table) for n, w in disclosure.HEADINGS.items()}


def test_every_disclosure_passes_the_formats_checks():
    """Known solution: the three documents as rendered, every display resolving and every record of each theory
    displayed once, every edge resolving, every standing carried, no label word outside a token in the renderer's
    words, the admitted classes disclosed, the depth order kept and every field present."""
    claims, predictions, table = sources.claims(), sources.predictions(), labels.table()
    docs, headings = docs_and_headings()
    rows = validator.records(claims, predictions)
    found = (validator.document_display_problems(docs, claims, predictions, theories())
             + validator.document_edge_problems(docs, claims, predictions)
             + validator.document_standing_problems(docs, claims, headings)
             + validator.document_vocabulary_problems(docs, table, set(rows))
             + validator.document_admitted_problems(docs, claims, theories())
             + validator.document_order_problems(docs, rows)
             + validator.document_field_problems(docs, theories(), disclosure.FIELDS, headings, disclosure.WAYS))
    assert not found, found
    assert sorted(docs) == ["disclosure/account.md", "disclosure/reality.md", "disclosure/selection.md"]


def test_a_missing_a_repeated_a_stray_and_an_unknown_display_are_found():
    claims = {"term.a": {}, "theorem.b": {}, "theorem.c": {}}
    predictions = {"prediction.b": {"display": "theorem.b"}}
    the = {"t": {"admitted_class": ["term.a"], "claims": ["theorem.b"]}, "u": {"admitted_class": ["theorem.c"]}}
    text = "#### `term.a`\n#### `term.a`\n#### `theorem.c`\n#### `theorem.z`\n"
    found = validator.document_display_problems({"d.md": Seeded("t", text)}, claims, predictions, the)
    assert set(found) == {"d.md: a display of theorem.z, which is no record", "d.md: term.a displayed 2 times",
                          "d.md: theorem.b displayed 0 times", "d.md: prediction.b displayed 0 times",
                          "d.md: theorem.c displayed, a record of another theory"}, found


def test_an_edge_to_an_undisplayed_record_and_a_cycle_are_found():
    claims = {"theorem.a": {"consumes": ["theorem.b"]}, "theorem.b": {"consumes": ["theorem.a"]},
              "theorem.c": {"consumes": ["term.hidden"]}, "term.hidden": {"consumes": []}}
    text = "#### `theorem.a`\n#### `theorem.b`\n#### `theorem.c`\n"
    found = validator.document_edge_problems({"d.md": Seeded("t", text)}, claims, {})
    assert "d.md: theorem.c consumes term.hidden, which no document displays" in found, found
    assert any(p.startswith("a cycle: ") for p in found), found


def test_a_filed_claim_without_its_works_a_fitted_one_without_its_record_and_a_silent_gap_are_found():
    headings = {"filings": "Filings", "fits": "Fits", "gaps": "Gaps"}
    claims = {"filed.a": {"source": {"read_from": [{"work": "A (2000)"}]}},
              "fitted.b": {"source": {"family": "lines", "record": "the readings of 1900"}},
              "theorem.c": {"status": "open"}, "theorem.d": {"status": "checked", "evidence": ["x"]},
              "identity.e": {"status": "checked"}}
    text = ("#### `filed.a`\n#### `fitted.b`\n#### `theorem.c`\n#### `theorem.d`\n#### `identity.e`\n"
            "### Filings\n- `filed.a`, read from: nothing named\n### Fits\n- `fitted.b`: the family lines\n"
            "### Gaps\nNo entries.\n")
    found = validator.document_standing_problems({"d.md": Seeded("t", text)}, claims, headings)
    assert set(found) == {"d.md: the filed filed.a without its works under the filings",
                          "d.md: the fitted fitted.b without its family and record under the fits",
                          "d.md: theorem.c neither checked with its evidence nor listed open under the gaps",
                          "d.md: identity.e neither checked with its evidence nor listed open under the gaps"}, found
    listed = text.replace("No entries.", "- `theorem.c`: open.\n- `identity.e`: open.").replace(
        "nothing named", "A (2000)").replace("the family lines", "the family lines, fitted to the readings of 1900")
    assert not validator.document_standing_problems({"d.md": Seeded("t", listed)}, claims, headings)


def test_a_label_word_in_the_renderers_words_is_found_and_code_is_not():
    table = {"hold": HOLD, "site": SITE}
    own = [[("the hold is typed here, and `test_holds.py` is code", None)], [("a ", None), ("hold", "hold")]]
    found = validator.document_vocabulary_problems({"d.md": Seeded("t", "", own=own)}, table, set())
    assert found == ["d.md: label words typed outside a token: ['hold']"], found
    clean = [[("the word is a token: ", None), ("hold", "hold"), (", and `site.py` is code", None)]]
    assert not validator.document_vocabulary_problems({"d.md": Seeded("t", "", own=clean)}, table, set())


def test_an_admitted_class_resting_on_an_undisplayed_record_is_found():
    claims = {"term.a": {"consumes": ["term.b"]}, "term.b": {"consumes": []}}
    found = validator.document_admitted_problems({"d.md": Seeded("t", "#### `term.a`\n")}, claims,
                                                 {"t": {"admitted_class": ["term.a"]}})
    assert found == ["t: its admitted class rests on term.b, which no document displays"], found


def test_a_display_before_a_record_it_consumes_is_found():
    records = {"term.a": {"consumes": []}, "theorem.b": {"consumes": ["term.a"]}}
    found = validator.document_order_problems({"d.md": Seeded("t", "#### `theorem.b`\n#### `term.a`\n")}, records)
    assert found == ["d.md: theorem.b displayed before term.a, which it consumes"], found
    assert not validator.document_order_problems({"d.md": Seeded("t", "#### `term.a`\n#### `theorem.b`\n")}, records)


def test_a_missing_field_a_blank_one_and_an_unflagged_open_one_are_found():
    fields = {"typing": ("candidates", "kernel", "constraints")}
    headings = {"candidates": "Candidates", "kernel": "Kernel", "constraints": "Constraints"}
    text = "## Typing\n### Candidates\nopen, but not said\n### Constraints\nno words\n"
    seeded = Seeded("t", text, fields={"candidates": "open", "constraints": ""})
    found = validator.document_field_problems({"d.md": seeded}, {"t": {"artifacts": ["typing"]}}, fields, headings,
                                              disclosure.WAYS)
    assert set(found) == {"d.md: no field kernel", "d.md: the field candidates is open with no flag",
                          "d.md: the field constraints is neither stated, computed, received nor flagged open"}, found
    found = validator.document_field_problems({"d.md": seeded}, {"t": {}}, fields, headings, disclosure.WAYS)
    assert "d.md: its theory names no artifact" in found, found


def test_a_disclosure_whose_words_do_not_move_with_the_table_is_found():
    """A document that types a row's word into its text, rather than rendering a token, keeps the word when the table
    is permuted, so the relabeling test finds text changed outside the tokens; the documents as rendered pass."""
    table = {"hold": HOLD, "site": SITE}
    rows = {"a": {"statement": "A hold.", "form": "A ⟦hold⟧."}}

    def typed(t):
        return [[(f"the {t['hold'].word} is typed", None)], labels.segments("a ⟦site⟧", t, strict=False)]
    typed.forms = True
    found = validator.relabeling_problems(rows, table, {"the disclosure of t": typed})
    assert any(p.startswith("the disclosure of t: text outside the tokens changed") for p in found), found
    rendered = disclosure.rendered()
    assert sorted(rendered) == ["the disclosure of account", "the disclosure of reality", "the disclosure of selection"]
    assert not validator.relabeling_problems(validator.records(sources.claims(), sources.predictions()),
                                             labels.table(), rendered)


def test_the_account_names_as_its_constraints_what_its_predictions_forbid():
    """Known solution, the records: a prediction's falsifier is the sentence of its form that says it fails if; the
    account, whose kernel names no constraint, lists each result whose prediction states one, and its settled fields
    are stated as settled, none flagged open."""
    assert disclosure.falsifier("A claim. It fails if a record shows x. Then more.") == "It fails if a record shows x."
    assert disclosure.falsifier("No refuting sentence here.") == ""
    text = disclosure.documents()["disclosure/account.md"].text()
    assert "its rejection stated by `prediction.carrier.universal`: It fails if one constraint" in text
    assert "its rejection stated by `prediction.vocabulary.join`: The prediction fails if" in text
    assert text.count("Settled as apparatus: ") == 2 and "Flagged open" not in text
    assert "the instrument of each examination: none beyond the examination" in text
