"""What each figure draws, against the construction computed apart and against the paper's own results as the known
solution: Figure 1's cones, the event outside them and its relay chain; Figure 2's two cuts and their common
refinement; Figure 3's five partitions, their order and their marks."""
from repokit import sources

from ct import figures, values as V
from ct.lattice import holds as H, partitions as P, reach as R


def _named(name: str):
    return next(p for p in V.course_partitions() if V.name(p) == name)


def test_figure_2_draws_the_two_cuts_and_their_common_refinement_with_the_steps_that_cross_each():
    """Known solution, the paper's Figure 2 and Appendix A: {a | bc} crossed once, by the step from a to b, {ab | c}
    once, by the step from b to c, neither refining the other, and their common refinement {a | b | c} crossed by
    both steps; the source draws each crossing step thick, every other dotted, and prints each count as its value."""
    panels = figures.two_cuts_panels()
    assert [V.name(panel["partition"]) for panel in panels] == ["a|bc", "ab|c", "a|b|c"]
    assert [panel["crossed"] for panel in panels] == [[0], [1], [0, 1]]
    first, second, meet = (panel["partition"] for panel in panels)
    assert meet == P.meet(first, second) and not P.refines(first, second) and not P.refines(second, first)
    assert all(panel["crossed"] == sorted(H.crossings(panel["partition"], V.COURSE)) for panel in panels)
    source, values = figures.two_cuts(), sources.values()
    assert source.count("very thick") == 4 and source.count("densely dotted") == 2
    for panel in panels:
        count = values[f"threePoint.{V.key(panel['partition'])}.crossings"].tex()
        assert f"{figures.tex_partition(panel['partition'])}, $|\\mathrm{{cross}}| = {count}$" in source


def test_figure_a1_draws_the_five_partitions_ordered_by_refinement_and_marked_by_their_crossings():
    """Known solution, the paper's Figure 3: the five partitions of {a, b, c}, the foot {a | b | c} lowest and the
    head {abc} highest, the head covering the three two-block partitions and each of them covering the foot, so six
    lines; marked 0, 1, 1, 2, 2 crossings; sustainable at one crossing per two steps exactly {abc}, {a | bc} and
    {ab | c}; the head the course's one free hold."""
    nodes = {V.name(n["partition"]): n for n in figures.lattice_nodes()}
    assert set(nodes) == {"abc", "a|bc", "ab|c", "ac|b", "a|b|c"}
    heights = {name: node["at"][1] for name, node in nodes.items()}
    assert heights["abc"] > heights["a|bc"] == heights["ab|c"] == heights["ac|b"] > heights["a|b|c"]
    assert {name: node["crossings"].x for name, node in nodes.items()} == \
        {"abc": 0, "a|bc": 1, "ab|c": 1, "ac|b": 2, "a|b|c": 2}
    assert {name for name, node in nodes.items() if node["sustainable"]} == {"abc", "a|bc", "ab|c"}
    assert {name for name, node in nodes.items() if node["free"]} == {"abc"}
    edges = {(V.name(upper), V.name(lower)) for upper, lower in figures.lattice_edges()}
    assert edges == {("abc", "a|bc"), ("abc", "ab|c"), ("abc", "ac|b"),
                     ("a|bc", "a|b|c"), ("ab|c", "a|b|c"), ("ac|b", "a|b|c")}
    source = figures.lattice()
    assert source.count("double, thick") == 1 and source.count("[draw, thick,") == 2 and source.count("dashed") == 2
    assert source.count(r"\draw (") == len(edges)


def test_figure_1s_cones_meet_the_horizon_and_its_outside_event_is_fixed_by_none():
    """Known solutions, theorem.reach.horizon and theorem.reach.present: on the arrangement of every hop finite reach
    allows, each cone is exactly the events within (r/τ)(t − t′) of its site at times t′ ≤ t; the event drawn outside
    every cone lies beyond each description's horizon, and two assignments differing there alone are recorded alike by
    the finest description each cone admits, so no description at e₁, e₂ or e₃ fixes it."""
    drawing = figures.cone_drawing()
    for (s, t), cone in drawing["cones"].items():
        assert cone == {(x, u) for x, u in V.events() if u <= t and V.DELAY * abs(x - s) <= V.REACH * (t - u)}
    outside = drawing["outside"]
    assert outside not in drawing["held"] and outside[1] < max(t for _, t in V.DESCRIBERS)
    w0 = {e: 0 for e in V.events()}
    w1 = {**w0, outside: 1}
    for (s, t), cone in drawing["cones"].items():
        assert V.DELAY * abs(outside[0] - s) > V.REACH * (t - outside[1])
        assert not R.fixes(R.restriction(cone), outside, [w0, w1])
    assert drawing["held"] == set().union(*drawing["cones"].values())


def test_figure_1s_relays_are_forced_and_their_retained_blocks_never_rise():
    """Known solutions, theorem.reach.mediation (a) and identity.regress.coarsening: a chain between sites
    ρ = 3 apart at r = 1 passes through ⌈ρ/r⌉ − 1 = 2 relays, each step within r; along the sole channel each
    description's grain is coarser than every one beneath it, so the blocks retained never rise, here halving from
    the sixteen states at the foot: 16, 8, 4, 2, each printed as its value."""
    sites = V.relay_sites()
    rho = abs(V.TOP - V.FOOT)
    assert len(sites) - 2 == -(-rho // V.REACH) - 1 == 2
    assert all(abs(a - b) <= V.REACH for a, b in zip(sites, sites[1:]))
    kernels = V.relay_kernels()
    assert all(P.refines(kernels[i], kernels[j]) for i in range(len(kernels)) for j in range(i, len(kernels)))
    counts = [len(k) for k in kernels]
    assert counts == [16, 8, 4, 2] and counts == sorted(counts, reverse=True)
    assert [len(level) for level in figures.relay_drawing()] == counts
    source, values = figures.cones_relays(), sources.values()
    for depth in range(len(kernels)):
        assert values[f"relay.depth{depth}.blocks"].x == counts[depth]
        assert f"{{${values[f'relay.depth{depth}.blocks'].tex()}$}};" in source


def test_the_figures_are_written_where_the_paper_inputs_them():
    """Known solution: the three files of the specification's figures folder, each a TikZ picture."""
    written = {path.name: text for path, text in figures.outputs().items()}
    assert set(written) == {"cones-relays.tex", "two-cuts.tex", "two-cuts-lattice.tex"}
    assert all(text.startswith(r"\begin{tikzpicture}") and text.rstrip().endswith(figures.CLOSE)
               for text in written.values())
