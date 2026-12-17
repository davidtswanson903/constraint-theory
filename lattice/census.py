"""The minimal theory of selection's quantities on a record of two censuses, exactly (term.selection.theory, Appendix
C): fitness, offspring sums, means, variances and covariances over a census, the record's two constraints, descent
and faithful transmission, and the two sides of Price's identity.

A record holds the trait z on the census P, the trait z′ on the next census P′, and the parentage, the weight aⱼᵢ of
each member i of P in each member j of P′, all as fractions. The offspring sum Σⱼ aⱼᵢ z′ⱼ stands for wᵢ z′ᵢ without
dividing by a zero fitness, so wᵢ Δzᵢ is the offspring sum less wᵢ zᵢ. The mean over an empty census is zero, as a
division by zero is in Lean's rationals.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction

from repokit.equations import equation

HALF = Fraction(1, 2)


@dataclass(frozen=True)
class Record:
    """A record of two censuses with their parentage: `parentage[j][i]` is aⱼᵢ, `trait[i]` is zᵢ on P and
    `next_trait[j]` is z′ⱼ on P′."""
    parentage: tuple[tuple[Fraction, ...], ...]
    trait: tuple[Fraction, ...]
    next_trait: tuple[Fraction, ...]


def asexual(parents: Sequence[int], census: int) -> tuple[tuple[Fraction, ...], ...]:
    """The parentage in which member j of the next census has the one parent `parents[j]`, with weight one."""
    return tuple(tuple(Fraction(int(i == parent)) for i in range(census)) for parent in parents)


def biparental(pairs: Sequence[tuple[int, int]], census: int) -> tuple[tuple[Fraction, ...], ...]:
    """The parentage in which member j of the next census has the two parents `pairs[j]`, each with weight one half."""
    return tuple(tuple(HALF * (i == a) + HALF * (i == b) for i in range(census)) for a, b in pairs)


@equation("term.selection.theory")
def fitness(record: Record) -> tuple[Fraction, ...]:
    """wᵢ = Σⱼ aⱼᵢ, the weight member i's offspring give it: its fitness (term.selection.theory)."""
    return tuple(sum((row[i] for row in record.parentage), Fraction(0)) for i in range(len(record.trait)))


@equation("term.selection.theory")
def offspring_sum(record: Record) -> tuple[Fraction, ...]:
    """Σⱼ aⱼᵢ z′ⱼ for each member i, which is wᵢ z′ᵢ wherever wᵢ is not zero and zero where it is, term.selection.theory
    defining z′ᵢ = Σⱼ aⱼᵢ z′ⱼ / wᵢ."""
    return tuple(sum((row[i] * z for row, z in zip(record.parentage, record.next_trait)), Fraction(0))
                 for i in range(len(record.trait)))


@equation("term.selection.theory")
def mean(values: Sequence[Fraction]) -> Fraction:
    """The uniform mean over a census, zero over an empty one: the means term.selection.theory takes over P."""
    return Fraction(sum(values, Fraction(0)), len(values)) if values else Fraction(0)


@equation("term.selection.theory")
def cov(f: Sequence[Fraction], g: Sequence[Fraction]) -> Fraction:
    """Cov(f, g) = E(fg) − E(f) E(g), uniform over a census (term.selection.theory)."""
    return mean([a * b for a, b in zip(f, g)]) - mean(f) * mean(g)


@equation("term.selection.theory", "theorem.selection.fitness")
def var(f: Sequence[Fraction]) -> Fraction:
    """Var(f) = Cov(f, f) (term.selection.theory), whose value at fitness, over its mean, is the change in mean
    fitness theorem.selection.fitness gives."""
    return cov(f, f)


@equation("term.selection.theory")
def descends(record: Record) -> bool:
    """Descent: every member of P′ descends from members of P, with one weight of one for an asexual parent or two
    of one half for two parents, and no other weight, so Σᵢ aⱼᵢ = 1 for every j (term.selection.theory)."""
    def one_or_two_parents(row):
        weights = sorted(w for w in row if w)
        return weights == [1] or weights == [HALF, HALF]
    return all(one_or_two_parents(row) for row in record.parentage)


@equation("term.selection.theory")
def transmits_faithfully(record: Record) -> bool:
    """Faithful transmission: each offspring's trait is its parents' mean, z′ⱼ = Σᵢ aⱼᵢ zᵢ (term.selection.theory)."""
    return all(z == sum((a * x for a, x in zip(row, record.trait)), Fraction(0))
               for row, z in zip(record.parentage, record.next_trait))


@equation("theorem.selection.price", "theorem.selection.faithful")
def change_in_mean(record: Record) -> Fraction:
    """Δz̄ = z̄′ − z̄, the mean over P′ less the mean over P, the change theorem.selection.price and
    theorem.selection.faithful state."""
    return mean(record.next_trait) - mean(record.trait)


@equation("theorem.selection.price", "theorem.selection.faithful")
def selection_term(record: Record) -> Fraction:
    """E(w Δz), the mean over P of the offspring sum less wᵢ zᵢ: the second term of theorem.selection.price, zero
    under theorem.selection.faithful."""
    w = fitness(record)
    return mean([s - wi * z for s, wi, z in zip(offspring_sum(record), w, record.trait)])


@equation("theorem.selection.price")
def price_sides(record: Record) -> tuple[Fraction, Fraction]:
    """The two sides of Price's identity on the record, w̄ Δz̄ and Cov(w, z) + E(w Δz) (theorem.selection.price)."""
    w = fitness(record)
    return mean(w) * change_in_mean(record), cov(w, record.trait) + selection_term(record)
