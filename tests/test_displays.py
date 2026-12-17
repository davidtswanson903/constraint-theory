"""The paper's displays, each set by \\display{key} from its record: one definition per record, headed by its key and
titled by its label, its statement set by the one table, a prediction within the display of its theorem, and the
words of the labels table standing exactly where the form's tokens do."""
import re

from repokit import sources

from ct import labels as lab
from ct import tables


def test_every_record_has_one_display_set_from_it():
    tex = tables.displays_tex()
    defined = re.findall(r"\\@namedef\{ct@display@([^}]+)\}", tex)
    assert defined == list(sources.claims()), "one display per claim, in the records' order"
    staked = {p["display"] for p in sources.predictions().values()}
    for key in staked:
        line = next(line for line in tex.splitlines() if line.startswith(rf"\@namedef{{ct@display@{key}}}"))
        assert "The prediction is" in line or "prediction fails" in line, key


def test_a_display_is_set_as_written_out_by_hand():
    """Known solution: term.channel's display, its key in bold, its defined word in italics, its formula in math."""
    table = lab.table()
    row = sources.claims()["term.channel"]
    text = "".join(piece for piece, _ in tables.display_pieces("term.channel", row, [], table))
    assert text == (r"\textbf{term.channel.} The \emph{sole-channel} condition holds when each later description "
                    r"factors through the one before, $d_{k+1}=f_{k}\circ d_{k}$, so that it reaches what it describes "
                    r"only by way of its predecessor.")


def test_a_titled_display_carries_its_label_in_italics():
    """Known solution: theorem.reach.horizon's title, as the paper prints it, before its statement."""
    table = lab.table()
    row = sources.claims()["theorem.reach.horizon"]
    text = "".join(piece for piece, _ in tables.display_pieces("theorem.reach.horizon", row, [], table))
    assert text.startswith(r"\textbf{theorem.reach.horizon.} \emph{Every span has a horizon.} Under finite reach, ")


def test_a_permuted_table_moves_only_the_words():
    """Under a permutation of the labels table, every display keeps its LaTeX and changes exactly at its tokens."""
    table = lab.table()
    moved = lab.permuted(table)
    for one, other in zip(tables.every_display_pieces(table), tables.every_display_pieces(moved)):
        assert [p for p, key in one if key is None] == [p for p, key in other if key is None]
        assert all(a != b for (a, ka), (b, kb) in zip(one, other) if ka is not None)
