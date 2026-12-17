"""The values the renders print, each computed over the lattice from the paper's constructions and checked against a
known solution the test names: section 4's closed forms for the checking counts, and Appendix A's listing of the
three-point course's crossings."""
from fractions import Fraction

from repokit import sources

from ct import tables, values as V
from ct.lattice import holds as H, partitions as P


def test_the_checking_counts_are_section_4s_closed_forms():
    """Known solution, section 4: on X = {0, …, N} with lines at a < b, the line at b checks the line at a on
    (b − a)(N − b) pairs and the line at a checks the line at b on (a + 1)(b − a); here N = 100, a = 55, b = 65, and
    the counts over the lattice meet the closed forms for every N ≤ 12 and every a < b as well."""
    found = sources.values()
    n, (a, b) = max(V.SPEEDS), V.LINES
    assert found["upperLineChecks"].x == (b - a) * (n - b)
    assert found["lowerLineChecks"].x == (a + 1) * (b - a)
    for n in range(2, 13):
        for a in range(n):
            for b in range(a + 1, n):
                low, high = (P.kernel(lambda x, at=at: x <= at, range(n + 1)) for at in (a, b))
                assert P.checked_count(low, high) == (b - a) * (n - b)
                assert P.checked_count(high, low) == (a + 1) * (b - a)


def test_the_three_point_course_crosses_each_partition_as_appendix_a_lists():
    """Known solution, Appendix A: on the course a, b, c the indiscrete partition is never crossed, {a | bc} and
    {ab | c} once, {ac | b} and {a | b | c} twice, over two steps, so the rates are the counts halved; at one crossing
    per two steps the sustainable holds are the first three."""
    found = sources.values()
    listed = {"abc": 0, "a|bc": 1, "ab|c": 1, "ac|b": 2, "a|b|c": 2}
    partitions = V.course_partitions()
    assert [V.name(p) for p in partitions] == list(listed)
    for p in partitions:
        assert found[f"threePoint.{V.key(p)}.crossings"].x == listed[V.name(p)]
        assert found[f"threePoint.{V.key(p)}.rate"].x == Fraction(listed[V.name(p)], 2)
    assert {V.name(p) for p in H.sustainable_holds(V.COURSE, V.BUDGET, V.STATES)} == {"abc", "a|bc", "ab|c"}


def test_the_crossing_rate_table_prints_the_values_under_its_forms():
    """Known solution: the values themselves, one row per partition from the head down, and the caption and column
    labels rendered from their forms under the labels table."""
    from repokit.tables import markdown

    table = tables.crossings_table()
    assert [row[0].text for row in table.rows] == ["{" + " | ".join(V.blocks(p)) + "}" for p in V.course_partitions()]
    assert table.columns == ("Partition", "Crossings", "Rate") and "course a, b, c" in table.caption
    text = markdown(table)
    assert "| {a \\| bc} | 1 | 1/2 |" in text and "| {abc} | 0 | 0 |" in text
