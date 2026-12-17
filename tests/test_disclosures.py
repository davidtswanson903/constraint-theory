"""The disclosures' renderer (`ct.disclosure`), each computation it makes tested against a known solution: the depth
order of the displays, the exhibited rejection of each constraint, the between of reality on Figure 1's arrangement
and of selection at its kernel, and the Lean definitions that are the objects' homes."""
from fractions import Fraction
from itertools import combinations

from repokit import lean, paths

from ct import disclosure as D
from ct import values as V
from ct.lattice import census as C
from ct.lattice import reach as R


def toy_graph(claims: dict, theories: dict) -> D.Graph:
    return D.Graph(claims, {}, theories, {}, {"version": 1, "since": "2026-01-01", "superseded": []})


def test_the_displays_follow_the_depth_order_definitions_first():
    """Known solution, a toy graph: a definition that consumes a theorem waits for it, every other definition comes
    first, and among the rest the shallower claim comes before the deeper, ties as the theory lists them."""
    claims = {"term.a": {"consumes": []}, "theorem.b": {"consumes": ["term.a"]},
              "term.c": {"consumes": ["theorem.b"]}, "theorem.d": {"consumes": ["theorem.e"]},
              "theorem.e": {"consumes": ["term.a"]}, "term.f": {"consumes": ["term.a"]}}
    graph = toy_graph(claims, {"t": {"admitted_class": ["term.a", "term.c", "term.f"],
                                     "claims": ["theorem.d", "theorem.b", "theorem.e"]}})
    assert D.display_order(graph, "t") == ["term.a", "term.f", "theorem.b", "term.c", "theorem.e", "theorem.d"]


def test_no_display_of_the_three_documents_comes_before_a_record_it_consumes():
    graph = D.Graph.read()
    for name in graph.theories:
        order = D.display_order(graph, name)
        assert sorted(order) == sorted(graph.keys(name))
        for i, key in enumerate(order):
            assert all(u not in order[i:] for u in graph.claims[key].get("consumes") or []), (name, key)


def test_situatedness_rejects_a_description_reading_outside_its_cone():
    """Known solution: on the sites 0, 1, 2 over two times, with a hop from each site to itself and its neighbours a
    time later, the cone of (0, 1) is (0, 1), (0, 0) and (1, 0), so d(w) = w(2, 1) registers outside it; finite reach
    holds at r = τ = 1, and the restriction to the cone records alike two assignments d separates."""
    c = D.rejected_by_situatedness()
    assert c["cone"] == frozenset({(0, 1), (0, 0), (1, 0)})
    assert c["finite_reach"] and c["outside"] and c["rejected"]


def test_finite_reach_rejects_a_hop_that_takes_no_time():
    """Known solution: the hop (1, 0) → (0, 0) has t − t′ = 0, so no τ > 0 bounds it; each description registering its
    cone in that arrangement meets situatedness, by its definition."""
    c = D.rejected_by_finite_reach()
    assert c["in_arrangement"] and c["lag"] == 0 and c["rejected"]
    for tau in (Fraction(1, 1000), Fraction(1), Fraction(5)):
        assert not R.has_finite_reach(c["hops"], Fraction(100), tau)


def test_descent_rejects_the_immigrant_and_transmission_the_mutant():
    """Known solution: the immigrant's second member has weights summing to zero, so descent fails; the mutant meets
    descent, its offspring's trait one against its parent's zero."""
    immigrant, mutant = D.rejected_by_descent(), D.rejected_by_faithful_transmission()
    assert [sum(row, Fraction(0)) for row in immigrant.parentage] == [1, 0] and not C.descends(immigrant)
    assert C.descends(mutant) and not C.transmits_faithfully(mutant)
    assert "Σᵢ a₂ᵢ = 0, not 1" in D.rejection_text("descent")
    assert "z′₁ is not Σᵢ a₁ᵢ zᵢ = 0" in D.rejection_text("faithful_transmission")


def test_the_between_on_figure_ones_arrangement():
    """Known solution, the closed form: with every hop finite reach allows at r = τ = 1 on a path, (x, t′) is in the
    cone of (s, t) exactly when |x − s| ≤ t − t′, so the events outside the three cones are those no describer at
    (s, 3) is within 3 − t′ of: the eight other sites at the descriptions' own time and two sites one time before.
    `ct.values.between` computes it and the disclosure reuses it."""
    found = set(D.between_on_figure_one())
    expected = {(x, t) for x in range(V.SITES) for t in range(V.TIMES)
                if all(abs(x - s) > t0 - t for s, t0 in V.DESCRIBERS)}
    assert found == expected == set(V.between()) and len(found) == 10
    assert len({e for e in found if e[1] == 3}) == 8


def test_the_pairs_no_situated_description_separates_agree_on_the_cones():
    """Known solution, exhaustively on a path of four sites over two times with descriptions at (0, 1) and (3, 1):
    a description at e meets situatedness exactly when it factors through w ↦ w|C(e), the finest of them, so the
    pairs that every such description at the two events records alike are those that agree on the union of the two
    cones, and they differ exactly at the events the between lists."""
    events = R.path_events(4, 2)
    hops = R.path_arrangement(4, 2, 1, 1)
    cones = R.cones(hops, events)
    made = [(0, 1), (3, 1)]
    held = set().union(*(cones[e] for e in made))
    every = list(R.assignments(events, (0, 1)))
    finest = [R.restriction(cones[e]) for e in made]
    for w, u in combinations(every, 2):
        unseparated = all(f(w) == f(u) for f in finest)
        assert unseparated == all(w[e] == u[e] for e in held)
    outside = [e for e in events if e not in held]
    assert outside == [(1, 1), (2, 1)]


def test_selection_merges_no_two_records_at_its_kernel_and_a_repeated_record_is_found():
    """Known solution: censuses of one or two members have one asexual parentage of one member by one, one of two by
    one, two of one by two and four of two by two, so with traits in {0, 1} there are 4 + 8 + 16 + 64 records; none
    is merged, while a record listed twice is merged with its copy."""
    records = D.selection_candidates()
    assert len(records) == 4 + 8 + 16 + 64
    assert not D.merged_by_selection_kernel(records)
    copy = C.Record(records[0].parentage, records[0].trait, records[0].next_trait)
    assert D.merged_by_selection_kernel([records[0], copy]) == [(records[0], copy)]


def test_the_homes_are_the_lean_definitions_naming_each_record():
    """Known solution, taken from proofs/lean/CT/Basic.lean: the grain, the formal theory and its admitted class name
    term.theory; properness names term.proper; and every definition found is one the stored report holds."""
    found = D.homes(["term.theory", "term.proper", "term.constraint"])
    assert [d["name"] for d in found["term.theory"]] == ["CT.grain", "CT.FormalTheory", "CT.FormalTheory.admitted"]
    assert [d["name"] for d in found["term.proper"]] == ["CT.IsProper"]
    assert found["term.constraint"] == []
    reported = lean.load_report()["declarations"]
    assert all(d["name"] in reported for d in D.lean_definitions() if d["names"])


def test_each_document_is_written_where_its_theory_is_named():
    """The documents, one per theory, at `disclosure/<key>.md`."""
    docs = D.outputs()
    assert sorted(p.relative_to(paths.ROOT).as_posix() for p in docs) == [
        "disclosure/account.md", "disclosure/reality.md", "disclosure/selection.md"]
