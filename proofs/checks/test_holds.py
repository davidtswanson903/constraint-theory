"""The results on holds, exactly, on every course of up to four steps through up to three states and of up to three
steps through four: theorem.hold.budget (the bound and the monotonicity of rate), theorem.hold.sustainable (closure
under coarsening, the crossings of a meet, the least-element criterion, also with states the course never visits, the
three-point case and why it is the smallest), theorem.hold.free (the free holds and budget zero) and
theorem.carrier.ledger's core, with the exits that show each need."""
from fractions import Fraction
from itertools import product

from ct.lattice import holds as H, partitions as P
from repokit.equations import checks


def courses(states: int, most: int):
    """Every course of up to `most` steps through the states 0, …, states − 1."""
    for n in range(most + 1):
        yield from product(range(states), repeat=n + 1)


def worlds():
    """The cases the checks enumerate: each set of states with the courses through it."""
    for states, most in ((1, 4), (2, 4), (3, 4), (4, 3)):
        yield range(states), list(P.partitions(range(states))), list(courses(states, most))


def budgets(n: int) -> list[Fraction]:
    """The budgets k/n for k = 0, …, n, which every rate on a course of n steps meets exactly, and one below zero."""
    return [Fraction(-1)] + ([Fraction(k, n) for k in range(n + 1)] if n else [Fraction(0), Fraction(1)])


@checks("theorem.hold.budget")
def test_the_bound_a_kept_hold_has_its_rate_within_the_budget():
    """By enumerating writes: on every course of up to three steps through up to three states, for every hold and every
    count of writes in {0, 1, 2} at each step that keeps it, the rate is at most the writes per step, so within every
    budget the writes fit; on a course of no steps the rate is zero, within every budget of at least zero."""
    for states in (1, 2, 3):
        for course in courses(states, 3):
            n = H.steps(course)
            for hold in P.partitions(range(states)):
                for writes in product(range(3), repeat=n):
                    if H.kept(hold, course, writes):
                        assert n == 0 or H.rate(hold, course) <= Fraction(sum(writes), n)
                if n == 0:
                    assert H.rate(hold, course) == 0


def test_without_writes_a_hold_keeps_any_rate_at_budget_zero():
    """The exit: a hold none of whose crossings is answered is not kept, and its rate exceeds a
    budget of zero."""
    hold, course = P.discrete(range(2)), (0, 1, 0)
    assert not H.kept(hold, course, (0, 0)) and H.rate(hold, course) == 1 > 0


@checks("theorem.hold.sustainable")
def test_rate_is_monotone_and_a_meet_is_crossed_where_either_member_is():
    """By computing each crossing set directly: for every pair of holds and every course, ι ⊆ ι′ gives
    cross(ι′) ⊆ cross(ι) and rate(ι′) ≤ rate(ι), and cross(ι ∧ ι′) = cross(ι) ∪ cross(ι′)."""
    for states, every, all_courses in worlds():
        short = [c for c in all_courses if H.steps(c) <= (4 if len(states) <= 3 else 2)]
        for course in short:
            cross = {p: H.crossings(p, course) for p in every}
            for p, q in product(every, repeat=2):
                if P.refines(p, q):
                    assert cross[q] <= cross[p] and H.rate(q, course) <= H.rate(p, course)
                assert H.crossings(P.meet(p, q), course) == cross[p] | cross[q]


@checks("theorem.hold.sustainable")
def test_the_sustainable_holds_and_the_least_element_criterion():
    """By brute force over S(B) at every budget k/n and one below zero: S(B) is closed under coarsening, and it has a
    finest member exactly when the common refinement of its minimal members is sustainable; a case without one
    visits at least three states over at least two steps, under either construal of the display's points."""
    without = []
    for states, every, all_courses in worlds():
        for course in all_courses:
            rates = {p: H.rate(p, course) for p in every}
            for budget in budgets(H.steps(course)):
                held = [p for p in every if rates[p] <= budget]
                assert all(q in held for p in held for q in every if P.refines(p, q))
                finest = P.least(held)
                criterion = P.meet_all(P.minimal(held), states) in held
                assert (finest is not None) == criterion, (course, budget)
                if finest is None and budget >= 0:
                    without.append(course)
    assert without and all(len(set(c)) >= 3 and H.steps(c) >= 2 for c in without)


def on_course(course, states):
    """The partition with the states the course visits in one block and every other state alone."""
    visited = set(course)
    return P.partition([visited] + [[s] for s in states if s not in visited])


def test_the_criterion_holds_with_states_the_course_never_visits():
    """By brute force on courses through three states in a set of four or five, at every budget k/n: a hold met with
    the partition that splits every unvisited state off keeps its crossings, the holds below that partition number as
    the partitions of the visited states, every minimal sustainable hold lies below it, and S(B) has a finest member
    exactly when the common refinement of its minimal members is sustainable, and exactly when it has one on the
    visited states alone, the unvisited states then standing alone in it; a course visiting two states has one."""
    without = 0
    for size, most in ((4, 4), (5, 3)):
        states = range(size)
        every = list(P.partitions(states))
        below = {p: [q for q in every if q != p and P.refines(q, p)] for p in every}
        for course in courses(3, most):
            n, visited = H.steps(course), sorted(set(course))
            cut = on_course(course, states)
            assert len([p for p in every if P.refines(p, cut)]) == len(list(P.partitions(visited)))
            rates = {p: H.rate(p, course) for p in every}
            for p in every:
                assert H.crossings(P.meet(p, cut), course) == H.crossings(p, course)
            for budget in ([Fraction(k, n) for k in range(n + 1)] if n else [Fraction(0)]):
                held = {p for p in every if rates[p] <= budget}
                least_members = [m for m in held if not any(q in held for q in below[m])]
                assert least_members and all(P.refines(m, cut) for m in least_members)
                assert all(any(P.refines(m, P.meet(p, cut)) for m in least_members) for p in held)
                finest = P.least(held)
                assert (finest is not None) == (P.meet_all(least_members, states) in held), (size, course, budget)
                alone = P.least(H.sustainable_holds(course, budget, visited))
                assert (finest is None) == (alone is None)
                assert finest is not None or len(visited) >= 3
                if finest is None:
                    without += 1
                else:
                    assert finest == alone | P.discrete(s for s in states if s not in visited)
    assert without


def test_the_three_point_case():
    """Figure 3's counts, by listing the five partitions: on the course a, b, c the indiscrete partition is never
    crossed, {a | bc} and {ab | c} once, {ac | b} and {a | b | c} twice, so at one crossing per two steps S(B) holds the
    first three and no finest member."""
    course, budget = ("a", "b", "c"), Fraction(1, 2)
    named = {"abc": [["a", "b", "c"]], "a|bc": [["a"], ["b", "c"]], "ab|c": [["a", "b"], ["c"]],
             "ac|b": [["a", "c"], ["b"]], "a|b|c": [["a"], ["b"], ["c"]]}
    counts = {name: len(H.crossings(P.partition(blocks), course)) for name, blocks in named.items()}
    assert counts == {"abc": 0, "a|bc": 1, "ab|c": 1, "ac|b": 2, "a|b|c": 2}
    held = H.sustainable_holds(course, budget, "abc")
    assert set(held) == {P.partition(named[k]) for k in ("abc", "a|bc", "ab|c")} and len(held) == 3
    assert P.least(held) is None
    assert P.meet(P.partition(named["a|bc"]), P.partition(named["ab|c"])) == P.partition(named["a|b|c"])


def test_two_points_or_one_step_have_a_finest_sustainable_hold():
    """By brute force, Appendix A's reason the three-point case is the smallest: at every budget of at least zero, on
    one or two states, over a single step, or on a course visiting at most two states, S(B) has a finest member."""
    for states, every, all_courses in worlds():
        for course in all_courses:
            if len(states) <= 2 or H.steps(course) <= 1 or len(set(course)) <= 2:
                for budget in budgets(H.steps(course))[1:]:
                    assert P.least(H.sustainable_holds(course, budget, states)) is not None


@checks("theorem.hold.free")
def test_the_free_holds_are_the_coarsenings_of_the_step_partition():
    """By testing each step against each hold, beside γ generated from the steps: for every set of one or two courses
    of up to two steps through three states, a hold is free exactly when γ refines it, and exactly when writing
    nothing at every step keeps it, the only writes within a budget of zero."""
    states = range(3)
    short = list(courses(3, 2))
    every = list(P.partitions(states))
    for pair in product(short, repeat=2):
        for chosen in (pair[:1], pair):
            gamma = H.step_partition(chosen, states)
            for hold in every:
                free = H.free(hold, chosen)
                assert free == P.refines(gamma, hold)
                assert free == all(H.kept(hold, c, (0,) * H.steps(c)) for c in chosen)
                assert free == all(H.rate(hold, c) == 0 for c in chosen)


def test_the_ledger_drift_within_rate_and_the_exempt_substrate():
    """By computing both crossing sets: for every substrate σ refining a constraint κ and every course, every crossing
    of κ is one of σ, so the drift is at most the rate; a substrate at rate zero is never crossed, nor is κ; and a
    constraint that keeps its block along a course takes the same block at every step."""
    for states, every, all_courses in worlds():
        for course in all_courses:
            for sigma, kappa in product(every, repeat=2):
                if not P.refines(sigma, kappa):
                    continue
                assert H.crossings(kappa, course) <= H.crossings(sigma, course)
                assert H.rate(kappa, course) <= H.rate(sigma, course)
                if H.rate(sigma, course) == 0:
                    assert not H.crossings(sigma, course) and not H.crossings(kappa, course)
            for kappa in every:
                blocks = P.block_map(kappa)
                if all(P.same_block(kappa, course[0], x) for x in course):
                    assert {blocks[x] for x in course} == {blocks[course[0]]}


def test_without_refinement_the_drift_can_exceed_the_rate():
    """The exit: two states, the constraint separating them and the substrate lumping them; the
    course between them crosses the constraint once and the substrate never."""
    kappa, sigma, course = P.discrete(range(2)), P.indiscrete(range(2)), (0, 1)
    assert not P.refines(sigma, kappa)
    assert H.rate(kappa, course) == 1 > H.rate(sigma, course) == 0
