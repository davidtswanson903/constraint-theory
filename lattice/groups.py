"""Groups of permutations of a finite set of cases, the partitions they move, fix and sweep into orbits, and the
detector's sorting: theorem.redescription.detector's objects, with the group acting on the cases and through them on
their partitions, g·π = {g[B] : B ∈ π}.

A permutation of the cases 0, …, n − 1 is the tuple of their images, so g[i] is the image of case i, and a group is a
frozenset of permutations closed under composition.
"""
from __future__ import annotations

from collections.abc import Iterable
from itertools import permutations

from repokit.equations import equation

from ct.lattice.partitions import Partition, join_all, partitions, refines

Permutation = tuple


def identity(n: int) -> Permutation:
    """The permutation that leaves every case where it is."""
    return tuple(range(n))


def compose(g: Permutation, h: Permutation) -> Permutation:
    """g ∘ h, which applies h first and then g."""
    return tuple(g[h[i]] for i in range(len(h)))


def inverse(g: Permutation) -> Permutation:
    """g⁻¹, which takes each case back to the one g took to it."""
    back = [0] * len(g)
    for i, image in enumerate(g):
        back[image] = i
    return tuple(back)


def generated_group(generators: Iterable[Permutation], n: int) -> frozenset[Permutation]:
    """The group the permutations generate: the identity and every composition of them, closed under composition."""
    generators = list(generators)
    group = {identity(n)}
    frontier = [identity(n)]
    while frontier:
        found = []
        for g in frontier:
            for h in generators:
                product = compose(h, g)
                if product not in group:
                    group.add(product)
                    found.append(product)
        frontier = found
    return frozenset(group)


def symmetric_group(n: int) -> frozenset[Permutation]:
    """Every permutation of n cases."""
    return frozenset(permutations(range(n)))


def two_generated_subgroups(n: int) -> list[frozenset[Permutation]]:
    """Every subgroup of the permutations of n cases that two of its elements generate, each once."""
    elements = sorted(symmetric_group(n))
    found = {generated_group((g, h), n) for g in elements for h in elements}
    return sorted(found, key=lambda group: (len(group), sorted(group)))


@equation("theorem.redescription.detector")
def move_blocks(g: Permutation, p: Partition) -> Partition:
    """g·π = {g[B] : B ∈ π}: the partition whose blocks are the images of the blocks of π, the action
    theorem.redescription.detector's group takes on the partitions through the cases."""
    return frozenset(frozenset(g[x] for x in block) for block in p)


def orbit(group: Iterable[Permutation], p: Partition) -> frozenset[Partition]:
    """The orbit of a partition under the group, every g·π."""
    return frozenset(move_blocks(g, p) for g in group)


@equation("theorem.redescription.detector")
def is_fixed(group: Iterable[Permutation], p: Partition) -> bool:
    """Whether every element of the group fixes the partition, g·π = π for every g in G
    (theorem.redescription.detector)."""
    return all(move_blocks(g, p) == p for g in group)


@equation("theorem.redescription.detector")
def fixed_partitions(group: Iterable[Permutation], n: int) -> list[Partition]:
    """Every partition of the n cases that the group fixes, g·π = π for every g in G, among which
    theorem.redescription.detector takes those refining ker o."""
    group = list(group)
    return [p for p in partitions(range(n)) if is_fixed(group, p)]


def orbit_partition(group: Iterable[Permutation], n: int) -> Partition:
    """The partition of the cases into their orbits, two cases in one block when some element takes one to the
    other."""
    group = list(group)
    return frozenset(frozenset(g[i] for g in group) for i in range(n))


@equation("theorem.redescription.detector")
def detector(group: Iterable[Permutation], outcome_kernel: Partition, n: int) -> Partition:
    """The detector's sorting: the join of the partitions of the n cases that the group fixes and that refine the
    outcome's kernel ker o (theorem.redescription.detector)."""
    below = [p for p in fixed_partitions(group, n) if refines(p, outcome_kernel)]
    return join_all(below, range(n))
