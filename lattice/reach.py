"""Events, hops, reach and cones on a finite arrangement (term.reach.theory), with fixing by its definition on the
assignments, finite reach as a test of an arrangement's hops, and the arrangements on a path of sites that the checks
and Figure 1 build.

An event is a pair (site, time). An arrangement's hops are a set of pairs (e′, e), each saying that what is at e′
bears directly on e; reach ≼ is their reflexive and transitive closure, and the cone of e is C(e) = {e′ : e′ ≼ e}. An
assignment gives every event a value, a dict from events to values, and a description is a function on assignments.
"""
from __future__ import annotations

from collections.abc import Callable, Hashable, Iterable, Iterator, Sequence
from fractions import Fraction
from itertools import product

from repokit.equations import equation

Event = tuple


@equation("term.reach.theory")
def cones(hops: Iterable[tuple[Event, Event]], events: Iterable[Event]) -> dict[Event, frozenset[Event]]:
    """C(e) = {e′ : e′ ≼ e} for every event: e itself and every event a chain of hops leads from to e, reach being
    the reflexive and transitive closure of the hops (term.reach.theory)."""
    into: dict = {}
    for source, target in hops:
        into.setdefault(target, set()).add(source)
    found = {}
    for e in events:
        cone, frontier = {e}, [e]
        while frontier:
            frontier = [s for t in frontier for s in into.get(t, ()) if s not in cone]
            cone.update(frontier)
        found[e] = frozenset(cone)
    return found


@equation("term.reach.theory")
def site_distance(x: int, y: int) -> int:
    """ρ(x, y) = |x − y|, the metric of sites on a path, the line of sites the paper takes for term.reach.theory's
    independence models."""
    return abs(x - y)


@equation("term.reach.theory")
def has_finite_reach(hops: Iterable[tuple[Event, Event]], r: Fraction, tau: Fraction,
                     distance: Callable[[Hashable, Hashable], Fraction] = site_distance) -> bool:
    """Finite reach at bounds r, τ > 0: every hop (s′, t′) → (s, t) has ρ(s′, s) ≤ r and t − t′ ≥ τ
    (term.reach.theory)."""
    return r > 0 and tau > 0 and all(distance(a[0], b[0]) <= r and b[1] - a[1] >= tau for a, b in hops)


def path_events(sites: int, times: int) -> list[Event]:
    """The events of a path of sites 0, …, sites − 1 over the times 0, …, times − 1."""
    return [(s, t) for t in range(times) for s in range(sites)]


def path_arrangement(sites: int, times: int, r: int, tau: int) -> set[tuple[Event, Event]]:
    """Every hop finite reach allows on the path: (x, t′) → (s, t) whenever |x − s| ≤ r and t − t′ ≥ τ, the
    arrangement whose cones are as large as the bounds let them be."""
    events = path_events(sites, times)
    return {(a, b) for a in events for b in events if site_distance(a[0], b[0]) <= r and b[1] - a[1] >= tau}


def assignments(events: Sequence[Event], values: Sequence[Hashable]) -> Iterator[dict[Event, Hashable]]:
    """Every assignment of the values to the events."""
    for choice in product(values, repeat=len(events)):
        yield dict(zip(events, choice))


@equation("term.reach.theory")
def restriction(cone: Iterable[Event]) -> Callable[[dict], tuple]:
    """The description that registers a cone and nothing else, w ↦ w|C: the finest description situatedness admits at the
    cone's event, every other being d(w) = g(w|C(e)) for some g (term.reach.theory)."""
    order = sorted(cone)
    return lambda w: tuple(w[e] for e in order)


@equation("term.reach.theory")
def fixes(description: Callable[[dict], Hashable], event: Event, every: Iterable[dict]) -> bool:
    """Whether the description fixes the value at the event: every two assignments it records alike agree there
    (term.reach.theory)."""
    seen: dict = {}
    for w in every:
        if seen.setdefault(description(w), w[event]) != w[event]:
            return False
    return True
