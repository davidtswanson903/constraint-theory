"""The minimal theory of reality's results, exactly, on paths of 2 to 8 sites: identity.reach.composition,
theorem.reach.horizon, theorem.reach.present, theorem.reach.mediation and theorem.reach.correction, on the arrangement
of every hop finite reach allows and on seeded sparser ones, with fixing taken by its definition wherever the events
are few enough to enumerate every assignment, and with the exits that show each need."""
import random
from itertools import product

from ct.lattice import partitions as P, reach as R
from repokit.equations import checks

SIZES = range(2, 9)
TIMES = 5
BOUNDS = ((1, 1), (2, 1), (1, 2), (3, 2))
SEED = 20261124


def arrangements(sizes=SIZES, times=TIMES):
    """For each path and pair of bounds (r, τ): the arrangement of every hop they allow, then two that keep each of its
    hops with probability one half, seeded."""
    rng = random.Random(SEED)
    for n in sizes:
        events = R.path_events(n, times)
        for r, tau in BOUNDS:
            full = R.path_arrangement(n, times, r, tau)
            yield n, r, tau, events, full
            for _ in range(2):
                yield n, r, tau, events, {hop for hop in sorted(full) if rng.random() < 0.5}


def ceil_div(a: int, b: int) -> int:
    """⌈a / b⌉ for positive b, in integers."""
    return -(-a // b)


def test_cones_grow_along_reach():
    """By comparing the cones the closure computes: on every arrangement, e′ ≼ e gives C(e′) ⊆ C(e), the first
    sentence of identity.reach.composition; every arrangement has finite reach at its bounds."""
    for n, r, tau, events, hops in arrangements():
        assert R.has_finite_reach(hops, r, tau)
        cones = R.cones(hops, events)
        assert all(cones[e2] <= cones[e] for e in events for e2 in cones[e])


def test_every_span_has_a_horizon_and_a_lag():
    """By comparing each pair the cones hold with the bound, in integers: on every arrangement, e′ ≼ e gives
    τ ρ(s′, s) ≤ r (t − t′), so ρ(s′, s) ≤ (r/τ)(t − t′) and (τ/r) ρ(s′, s) ≤ t − t′; nothing later reaches an event,
    and at its own time only its own site does."""
    for n, r, tau, events, hops in arrangements():
        cones = R.cones(hops, events)
        for (s, t), cone in cones.items():
            for s2, t2 in cone:
                assert tau * R.site_distance(s2, s) <= r * (t - t2)
                assert t2 <= t and (t2 != t or s2 == s)


def small_arrangements():
    """The arrangements with at most nine events, where every assignment of two values is enumerated."""
    yield from arrangements(sizes=(2, 3), times=3)


@checks("theorem.reach.present", "term.reach.theory")
def test_no_site_fixes_the_present():
    """By fixing taken on every assignment of two values, beside the cones: on every arrangement of two or three sites
    over three times, the description registering a cone fixes exactly the values in it, and two coarser descriptions it
    admits, the parity of the cone's values and a constant, fix none outside it; on every path of up to eight sites no
    cone holds another site at its own time, so no description at one site fixes another site's present, or the
    present of any system of two sites or more."""
    for n, r, tau, events, hops in small_arrangements():
        every = list(R.assignments(events, (0, 1)))
        cones = R.cones(hops, events)
        for e, cone in cones.items():
            finest = R.restriction(cone)
            coarser = (lambda w, c=finest: sum(c(w)) % 2, lambda w: 0)
            for e2 in events:
                assert R.fixes(finest, e2, every) == (e2 in cone)
                assert all(e2 in cone for d in coarser if R.fixes(d, e2, every))
    for n, r, tau, events, hops in arrangements():
        cones = R.cones(hops, events)
        assert all((s2, t) not in cones[(s, t)] for (s, t) in events for s2 in range(n) if s2 != s)


def test_a_combination_of_descriptions_in_a_cone_reads_only_the_cone():
    """By grouping every assignment by its restriction to C(e): on every arrangement of six events, every pair of
    descriptions made at events of C(e), each registering its own cone, combined as a pair or as the parity of their sum,
    records alike every two assignments that agree on C(e), so situatedness admits the combination at e."""
    for sizes, times in (((2,), 3), ((3,), 2)):
        for n, r, tau, events, hops in arrangements(sizes=sizes, times=times):
            every = list(R.assignments(events, (0, 1)))
            cones = R.cones(hops, events)
            for e, cone in cones.items():
                here = R.restriction(cone)
                for e1, e2 in product(sorted(cone), repeat=2):
                    d1, d2 = R.restriction(cones[e1]), R.restriction(cones[e2])
                    for combine in (lambda a, b: (a, b), lambda a, b: (sum(a) + sum(b)) % 2):
                        seen = {}
                        for w in every:
                            assert seen.setdefault(here(w), combine(d1(w), d2(w))) == combine(d1(w), d2(w))


def walks(n: int, r: int, length: int):
    """Every sequence of `length` + 1 sites on a path of n sites whose consecutive sites are at most r apart: the site
    sequences of the chains of hops under finite reach."""
    def extend(walk):
        if len(walk) == length + 1:
            yield walk
            return
        for s in range(max(0, walk[-1] - r), min(n, walk[-1] + r + 1)):
            yield from extend(walk + (s,))
    for start in range(n):
        yield from extend((start,))


@checks("theorem.reach.mediation")
def test_mediation_is_forced():
    """By counting the distinct sites of every walk of up to five hops on paths of up to eight sites at r = 1 and 2:
    whenever the ends are more than r apart, the walk passes through at least ⌈ρ/r⌉ − 1 sites other than its ends, and
    a walk reaching that count exists wherever one fits in five hops."""
    for n in SIZES:
        for r in (1, 2):
            fewest: dict = {}
            for length in range(1, 6):
                for walk in walks(n, r, length):
                    a, b = walk[0], walk[-1]
                    rho = R.site_distance(a, b)
                    if rho > r:
                        relays = len(set(walk) - {a, b})
                        assert relays >= ceil_div(rho, r) - 1
                        fewest[(a, b)] = min(fewest.get((a, b), relays), relays)
            assert all(count == ceil_div(R.site_distance(a, b), r) - 1 for (a, b), count in fewest.items()
                       if ceil_div(R.site_distance(a, b), r) <= 5)


@checks("theorem.reach.mediation")
def test_tops_are_coarse_along_the_sole_channel():
    """By comparing kernels as partitions: over three candidates, for every first description into three values and
    every link fᵢ, each a map of three values to three, the descriptions dᵢ₊₁ = fᵢ ∘ dᵢ have ker dᵢ ⊆ ker dⱼ whenever
    i ≤ j, so the top separates no more than any beneath it and none separates more than the first; chains of one link
    from every first description, and of two from the identity."""
    candidates = range(3)
    maps = [dict(enumerate(values)) for values in product(range(3), repeat=3)]

    def chain(first, links):
        ds = [first]
        for f in links:
            ds.append({x: f[ds[-1][x]] for x in candidates})
        return [P.kernel(d.get, candidates) for d in ds]

    identity = {x: x for x in candidates}
    for first, links in [(d, (f,)) for d in maps for f in maps] + [(identity, fs) for fs in product(maps, repeat=2)]:
        kernels = chain(first, links)
        assert all(P.refines(kernels[i], kernels[j]) for i in range(len(kernels)) for j in range(i, len(kernels)))


def test_a_side_channel_lets_the_top_separate_more():
    """The exit of the sole channel: over two candidates, d₀ the identity, d₁ constant and d₂ registering
    the candidates directly; ker d₁ is the indiscrete partition and ker d₂ the discrete one."""
    candidates = range(2)
    d1, d2 = P.kernel(lambda x: 0, candidates), P.kernel(lambda x: x, candidates)
    assert d1 == P.indiscrete(candidates) and d2 == P.discrete(candidates) and not P.refines(d1, d2)


def test_the_independence_models_and_the_other_exits():
    """The exits, by their definitions: hops from every event to every other at the same or a later
    time break finite reach, put another site's present in a cone, which the description registering it fixes, and join
    distant sites with no relay; hops of one site per unit time meet finite reach while a description at (0, t) that
    records (5, t) fixes a value outside its cone and is no function of the cone; with one value every description
    fixes every value; with one site the state at a time is that site's value, which the cone fixes."""
    events = R.path_events(2, 2)
    instant = {(a, b) for a in events for b in events if a != b and a[1] <= b[1]}
    assert not R.has_finite_reach(instant, 1, 1)
    cones = R.cones(instant, events)
    every = list(R.assignments(events, (0, 1)))
    assert (1, 0) in cones[(0, 0)] and R.fixes(R.restriction(cones[(0, 0)]), (1, 0), every)
    wide = R.path_events(6, 2)
    instant_wide = {(a, b) for a in wide for b in wide if a != b and a[1] <= b[1]}
    assert ((0, 0), (5, 0)) in instant_wide and ceil_div(5, 1) - 1 > 0
    stepwise = {((x, t - 1), (s, t)) for (s, t) in wide for x in range(6) if t >= 1 and abs(x - s) <= 1}
    assert R.has_finite_reach(stepwise, 1, 1)
    cone, far = R.cones(stepwise, wide)[(0, 1)], (5, 1)
    every_wide = list(R.assignments(wide, (0, 1)))
    view = lambda w: w[far]
    assert far not in cone and R.fixes(view, far, every_wide)
    on_cone, seen = R.restriction(cone), {}
    assert any(seen.setdefault(on_cone(w), view(w)) != view(w) for w in every_wide)
    one_value = list(R.assignments(events, (0,)))
    assert all(R.fixes(lambda w: 0, e, one_value) for e in events)
    alone = R.path_events(1, 2)
    alone_cones = R.cones(R.path_arrangement(1, 2, 1, 1), alone)
    assert R.fixes(R.restriction(alone_cones[(0, 1)]), (0, 1), list(R.assignments(alone, (0, 1))))
