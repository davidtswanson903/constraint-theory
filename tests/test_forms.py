"""The records' forms: every claim and prediction carries one, every token resolves, and every form renders under the
labels table to its statement, and every display title to its label, word for word."""
import pytest

from repokit import sources
from ct import labels, validator


@pytest.fixture(scope="module")
def rows():
    return validator.records(sources.claims(), sources.predictions())


def test_every_form_renders_to_its_statement(rows):
    """Known solution: the statements as received, which each form must give back under the table as it stands."""
    problems = validator.form_problems(rows, labels.table())
    assert not problems, problems


def test_the_renderer_capitalizes_and_takes_forms():
    """Known solution, by hand: a capital token, a form token and a possessive render as the words they stand for."""
    table = {"hold": labels.Label("hold", "hold", "a quantity held", 2, {"plural": "holds"}),
             "site": labels.Label("site", "site", "where a description is made", 1)}
    assert labels.render("⟦^hold:plural⟧ at a ⟦site⟧; the ⟦site⟧'s ⟦hold⟧.", table) == "Holds at a site; the site's hold."
    assert labels.segments("a ⟦site⟧.", table) == [("a ", None), ("site", "site"), (".", None)]


def test_a_misrendered_form_and_an_unknown_token_are_found():
    """Seeded: a form that renders to other words, a token naming no row, and a form the row does not list."""
    table = {"hold": labels.Label("hold", "hold", "a quantity held", 2)}
    bad = {"a": {"statement": "A hold.", "form": "A ⟦hold⟧s."},
           "b": {"statement": "A hold.", "form": "A ⟦hole⟧."},
           "c": {"statement": "Holds.", "form": "⟦^hold:plural⟧."},
           "d": {"statement": "A hold.", "label": "The hold", "form": "A ⟦hold⟧."}}
    found = validator.form_problems(bad, table)
    assert [p.split(":")[0].split(".")[0] for p in found] == ["a", "b", "c", "d"], found


def test_each_reading_a_row_quotes_is_its_display_s_words(rows):
    """Where a display also projects its structure onto theories, fields or records, the row quotes the words that are
    the construal under `asserted`, and each quotation is the display's own text."""
    misquoted = [(key, words) for key, row in rows.items() for words in row.get("asserted") or []
                 if words not in row["statement"]]
    assert not misquoted, misquoted
