"""The labels table: one row per label, the rows distinct, each with its level and the structure it names, and each
drafted row naming where its word is defined."""
from repokit import sources
from ct import labels

RECEIVED = 30  # the rows of the labels tab as received; the rest are drafted


def test_the_table_is_distinct_and_complete():
    """Known solution: the received table and the drafted rows, taken from labels/labels.yaml, have no problem."""
    table = labels.table()
    keys = set(sources.claims()) | set(sources.predictions())
    assert not labels.table_problems(table, keys), labels.table_problems(table, keys)


def test_the_received_rows_come_first_and_the_drafted_rows_are_marked():
    rows = list(labels.table().values())
    assert not any(row.draft for row in rows[:RECEIVED]), "a received row is marked as a draft"
    assert all(row.draft for row in rows[RECEIVED:]), "a row after the received ones is not marked as a draft"


def test_a_shared_spelling_and_an_unplaced_draft_are_found():
    """Seeded: two rows that spell a form alike are not distinct, and a draft that names no display is refused."""
    table = {
        "hold": labels.Label("hold", "hold", "a quantity held", 2, {"plural": "holds"}),
        "keep": labels.Label("keep", "keep", "a kept quantity", 2, {"verb": "holds"}),
        "loose": labels.Label("loose", "loose", "a word", 2, draft=True, defined_by="nowhere"),
        "levelless": labels.Label("levelless", "levelless", "a word", None),
    }
    found = labels.table_problems(table, {"term.hold"})
    assert any("share the spelling 'holds'" in p for p in found), found
    assert any(p.startswith("loose:") for p in found), found
    assert any(p.startswith("levelless:") for p in found), found
