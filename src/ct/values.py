"""The paper's values: every number a table, a figure or the paper prints, computed exactly over the partition lattice
(`ct.lattice`) from the small constructions the paper states, which live here, each value given a kind. Nothing is
stored and nothing is run apart: the computations take milliseconds, so every value is recomputed each time the
generated files are built, and the check that holds those files current recomputes them too and compares, writing
nothing. Templates use {{key}}; the paper uses \\val{key}.

The constructions: section 2's speeds 0, …, 100 with the lines at 55 and 65, whose checking counts section 4 gives in
closed form; Appendix A's three-point course a, b, c at a budget of one crossing per two steps, each partition of its
states with its crossings and its rate; and Figure 1's arrangement, sites with bounded reach and relays as coarsenings:
on a path of eleven sites over four times with r = τ = 1 and every hop finite reach allows, descriptions at three
sites at the last time, each registering its cone, and an event no cone holds; and a chain from one site to another three
sites away, its two forced relays and the top each describing the one beneath, each forwarding all but the last bit
of what it receives, so that the blocks a description retains of the sixteen states at the chain's foot halve with
depth."""
from __future__ import annotations

from fractions import Fraction

from repokit.equations import equation
from repokit.values import Value, exact

from ct.lattice import holds as H, partitions as P, reach as R

SPEEDS = range(101)  # section 2's candidates, the speeds 0, …, 100 a driver can hold
LINES = (55, 65)  # the two lines, at a < b
COURSE = ("a", "b", "c")  # Appendix A's three-point course, over two steps
STATES = "abc"
BUDGET = Fraction(1, 2)  # one crossing per two steps
SITES, TIMES, REACH, DELAY = 11, 4, 1, 1  # Figure 1's path of sites 0, …, 10 over times 0, …, 3, with r and τ
DESCRIBERS = ((1, 3), (5, 3), (9, 3))  # the events the three descriptions are made at
FOOT, TOP = 0, 3  # the chain's ends: the site at its foot and the site at its top
RELAYED = range(16)  # the states the description at the chain's foot separates


def line(at: int) -> P.Partition:
    """The grain of the line drawn at a speed: the speeds at most it, and those above it."""
    return P.kernel(lambda x: x <= at, SPEEDS)


def blocks(p: P.Partition) -> tuple[str, ...]:
    """A partition of the course's states as the paper writes its blocks: each block's states in order, the blocks in
    order, so {a | bc} is ("a", "bc")."""
    return tuple(sorted("".join(sorted(block)) for block in p))


def name(p: P.Partition) -> str:
    """A partition's blocks joined by bars, as the paper writes {a | bc}: a|bc."""
    return "|".join(blocks(p))


def course_partitions() -> list[P.Partition]:
    """The five partitions of the course's states, from the head down: by their number of blocks, then by their
    blocks, the order Appendix A lists them in."""
    return sorted(P.partitions(STATES), key=lambda p: (len(p), blocks(p)))


def key(p: P.Partition) -> str:
    """A partition's part of a value key, its blocks joined by hyphens: a-bc for {a | bc}."""
    return name(p).replace("|", "-")


@equation("theorem.record.certify")
def checking_values() -> list[Value]:
    """Section 4's two checking counts: the pairs of speeds each line checks the other on, counted over the lattice
    as theorem.record.certify (c) gives checking, which are (b − a)(N − b) and (a + 1)(b − a) in closed form."""
    low, high = (line(at) for at in LINES)
    return [
        exact("topSpeed", max(SPEEDS), note="the fastest speed of section 2's candidates, the paper's N"),
        exact("lowerLine", LINES[0], note="the line section 2's first formalization draws, the paper's a"),
        exact("upperLine", LINES[1], note="the third formalization's line, the paper's b"),
        exact("upperLineChecks", P.checked_count(low, high),
              note="the pairs of speeds the line at 65 checks the line at 55 on, ker d ∖ ker e"),
        exact("lowerLineChecks", P.checked_count(high, low),
              note="the pairs of speeds the line at 55 checks the line at 65 on, ker d ∖ ker e"),
    ]


@equation("theorem.hold.sustainable")
def course_values() -> list[Value]:
    """Each partition of the three-point course's states with the number of steps crossing it and its rate: the
    smallest case theorem.hold.sustainable states, {a | bc} and {ab | c} crossed once and {a | b | c} twice."""
    out = []
    for p in course_partitions():
        out += [exact(f"threePoint.{key(p)}.crossings", len(H.crossings(p, COURSE)),
                      note=f"the steps of the course a, b, c crossing {{{name(p)}}}"),
                exact(f"threePoint.{key(p)}.rate", H.rate(p, COURSE),
                      note=f"the crossings of {{{name(p)}}} per step of the course a, b, c")]
    return out


def events() -> list[R.Event]:
    """Figure 1's events, every pair of a site and a time on its path."""
    return R.path_events(SITES, TIMES)


def cones() -> dict:
    """The cone of every event of Figure 1's arrangement, the one with every hop finite reach allows at r and τ."""
    return R.cones(R.path_arrangement(SITES, TIMES, REACH, DELAY), events())


@equation("theorem.reach.present")
def between() -> list[R.Event]:
    """The between theorem.reach.present leaves on Figure 1's arrangement: every event outside each description's
    cone, the present slice at the descriptions' own time included, latest first, then by site. Two assignments that
    differ there alone agree on every cone, so none of the descriptions separates them."""
    found = cones()
    held = set().union(*(found[e] for e in DESCRIBERS))
    return sorted((e for e in events() if e not in held), key=lambda e: (-e[1], e[0]))


@equation("theorem.reach.mediation")
def relay_sites() -> list[int]:
    """The sites of the chain from its foot to its top, each within r of the next: the foot, the relays finite reach
    forces between, ⌈ρ/r⌉ − 1 of them by theorem.reach.mediation (a), and the top."""
    step = 1 if TOP >= FOOT else -1
    return [*range(FOOT, TOP, step * REACH), TOP]


@equation("theorem.reach.mediation")
def relay_kernels() -> list[P.Partition]:
    """The grain of each description along the chain, from the foot up: the foot's separates every state, and each
    above it describes the one beneath, forwarding all but the last bit, so dᵢ₊₁ = fᵢ ∘ dᵢ under a sole channel and ker dᵢ ⊆ ker dₖ, as
    theorem.reach.mediation (b) has it."""
    reading = {x: x for x in RELAYED}
    kernels = []
    for depth in range(len(relay_sites())):
        kernels.append(P.kernel(reading.get, RELAYED))
        reading = {x: y // 2 for x, y in reading.items()}
    return kernels


def relay_values() -> list[Value]:
    """The blocks each description along the chain retains of the states at its foot, from the foot up."""
    return [exact(f"relay.depth{depth}.blocks", len(kernel),
                  note=f"the blocks the description at depth {depth} of Figure 1's relay chain retains")
            for depth, kernel in enumerate(relay_kernels())]


def values(results: dict) -> list[Value]:
    """The values the surfaces print, computed from the constructions; `results` is the template's stored results, of
    which this work has none."""
    return [*checking_values(), *course_values(), *relay_values()]
