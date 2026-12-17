"""The tables' renders: a table's caption is the work's own, which its Markdown block opens with, while its LaTeX
tabular carries none, leaving the caption to the float the paper sets the table in, and a table longer than a page,
a longtable and no float, carries it itself; the template supplies no words of its own."""
from repokit.tables import Table, markdown, tex


def test_a_table_opens_its_markdown_block_with_the_works_caption_and_its_tabular_carries_none():
    """Known solution, by hand: a two-row table given a caption, and the same table given none."""
    plain = Table(name="toy", columns=("A", "B"), align=("l", "r"), rows=(("x", "1"), ("y", "2")))
    captioned = Table(name="toy", columns=("A", "B"), align=("l", "r"), rows=plain.rows, caption="Two rows, by hand.")
    assert markdown(plain) == "| A | B |\n| --- | ---: |\n| x | 1 |\n| y | 2 |\n"
    assert markdown(captioned) == "Two rows, by hand.\n\n" + markdown(plain)
    assert tex(captioned) == tex(plain) and "caption" not in tex(captioned)


def test_a_table_longer_than_a_page_breaks_and_carries_its_caption():
    """Known solution, by hand: the two-row table marked to break is a longtable whose caption and label, tab:<name>,
    come before its header, the header repeated for each page it runs onto; its Markdown block is unchanged."""
    plain = Table(name="toy", columns=("A", "B"), align=("l", "r"), rows=(("x", "1"), ("y", "2")),
                  caption="Two rows, by hand.")
    broken = Table(name="toy", columns=plain.columns, align=plain.align, rows=plain.rows, caption=plain.caption,
                   breaks=True)
    head = r"\toprule" + "\n" + r"A & B \tabularnewline" + "\n" + r"\midrule" + "\n"
    assert tex(broken) == (r"\begin{longtable}{lr}" + "\n"
                           + r"\caption{Two rows, by hand.}\label{tab:toy} \tabularnewline" + "\n"
                           + head + r"\endfirsthead" + "\n" + head + r"\endhead" + "\n"
                           + r"x & 1 \tabularnewline" + "\n" + r"y & 2 \tabularnewline" + "\n" + r"\bottomrule"
                           + "\n" + r"\end{longtable}" + "\n")
    assert markdown(broken) == markdown(plain) and "longtable" not in tex(plain)
