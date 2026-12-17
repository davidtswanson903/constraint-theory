"""Courses, the crossings of a hold along one, and its rate (term.hold), with the writes that keep a hold
(theorem.hold.budget), the partition a set of courses' steps generate and the free holds (theorem.hold.free), and the
holds a budget sustains (theorem.hold.sustainable).

A course of n steps is the tuple of its n + 1 states (x₀, …, xₙ), and step t runs from xₜ to xₜ₊₁. A hold is the
partition ι of the states it holds. Rates are exact fractions, crossings per step; a course of no steps crosses
nothing, and its rate is zero, as a division by zero is in Lean's rationals.
"""
from __future__ import annotations

from collections.abc import Hashable, Iterable, Sequence
from fractions import Fraction

from repokit.equations import equation

from ct.lattice.partitions import Partition, block_map, generated, partitions, related_pairs


def steps(course: Sequence[Hashable]) -> int:
    """The number of steps of a course, one fewer than its states."""
    return len(course) - 1


@equation("term.hold")
def crossings(hold: Partition, course: Sequence[Hashable]) -> frozenset[int]:
    """cross(ι): the steps t whose two states xₜ and xₜ₊₁ lie in different blocks of the hold (term.hold)."""
    blocks = block_map(hold)
    return frozenset(t for t in range(steps(course)) if blocks[course[t]] != blocks[course[t + 1]])


@equation("term.hold")
def rate(hold: Partition, course: Sequence[Hashable]) -> Fraction:
    """rate(ι) = |cross(ι)| / n, the hold's crossings per step of a course of n steps, zero when n is zero: the
    crossings per unit of span term.hold calls the hold's rate, a step the unit."""
    n = steps(course)
    return Fraction(len(crossings(hold, course)), n) if n else Fraction(0)


@equation("theorem.hold.budget")
def kept(hold: Partition, course: Sequence[Hashable], writes: Sequence[int]) -> bool:
    """Whether writes, a count at each step, keep the hold: every crossing answered by at least one write
    (theorem.hold.budget)."""
    return all(writes[t] >= 1 for t in crossings(hold, course))


@equation("theorem.hold.free")
def step_partition(courses: Iterable[Sequence[Hashable]], states: Iterable[Hashable]) -> Partition:
    """γ, the partition the courses' steps generate: the finest one putting xₜ and xₜ₊₁ in one block at every step of
    every course (theorem.hold.free)."""
    links = [(c[t], c[t + 1]) for c in courses for t in range(steps(c))]
    return generated(links, states)


@equation("theorem.hold.free")
def free(hold: Partition, courses: Iterable[Sequence[Hashable]]) -> bool:
    """Whether the hold is free on the courses: no step of any of them crosses it (theorem.hold.free)."""
    relation = related_pairs(hold)
    return all((c[t], c[t + 1]) in relation for c in courses for t in range(steps(c)))


@equation("theorem.hold.sustainable")
def sustainable(hold: Partition, course: Sequence[Hashable], budget: Fraction) -> bool:
    """Whether the hold is sustainable at the budget on the course, rate(ι) ≤ B (theorem.hold.sustainable)."""
    return rate(hold, course) <= budget


@equation("theorem.hold.sustainable")
def sustainable_holds(course: Sequence[Hashable], budget: Fraction, states: Iterable[Hashable]) -> list[Partition]:
    """S(B), every partition of the states that is sustainable at the budget on the course (theorem.hold.sustainable)."""
    return [p for p in partitions(states) if sustainable(p, course, budget)]
