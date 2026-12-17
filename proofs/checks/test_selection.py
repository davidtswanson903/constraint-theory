"""The minimal theory of selection's results, exactly, in rational arithmetic: theorem.selection.price on every asexual
record with |P| ≤ 3, |P′| ≤ 3 and traits in {0, 1, 2} in the gate (|P′| ≤ 4 on demand, `CT_FULL_SIZE=1`), and on
4,000 seeded two-parent records; theorem.selection.faithful on every faithful asexual record with |P| ≤ 3 and
|P′| ≤ 4 and on the faithful two-parent ones; theorem.selection.fitness on every faithful three-census asexual
record with |P| ≤ 3 and |P′| ≤ 4; and Appendix C's exits, the immigrant and the mutant, with an empty next census
and unfaithful fitness."""
import os
import random
from fractions import Fraction
from itertools import product

from ct.lattice import census as C
from repokit.equations import checks

TRAITS = tuple(map(Fraction, range(3)))
LARGEST = 3
LARGEST_NEXT = 4 if os.environ.get("CT_FULL_SIZE") == "1" else 3
SEED = 20261124


def asexual_records(largest_next: int):
    """Every asexual record: a census of one to three members, a next census of up to `largest_next`, each of whose
    members has one parent, and every trait in {0, 1, 2} at both."""
    for size in range(1, LARGEST + 1):
        for next_size in range(largest_next + 1):
            for parents in product(range(size), repeat=next_size):
                parentage = C.asexual(parents, size)
                for z in product(TRAITS, repeat=size):
                    for z2 in product(TRAITS, repeat=next_size):
                        yield C.Record(parentage, z, z2)


def faithful_asexual_records():
    """Every faithful asexual record with |P| ≤ 3 and |P′| ≤ 4: each offspring carries its parent's trait."""
    for size in range(1, LARGEST + 1):
        for next_size in range(5):
            for parents in product(range(size), repeat=next_size):
                for z in product(TRAITS, repeat=size):
                    yield C.Record(C.asexual(parents, size), z, tuple(z[i] for i in parents))


def two_parent_records(count: int = 4000):
    """Seeded records in which every member of the next census has two distinct parents, each of weight one half, with
    traits in {0, 1, 2} on P and arbitrary ones in {0, 1, 2} on P′."""
    rng = random.Random(SEED)
    for _ in range(count):
        size, next_size = rng.randint(2, 4), rng.randint(1, 4)
        pairs = [tuple(rng.sample(range(size), 2)) for _ in range(next_size)]
        z = tuple(rng.choice(TRAITS) for _ in range(size))
        yield C.Record(C.biparental(pairs, size), z, tuple(rng.choice(TRAITS) for _ in range(next_size)))


def faithful(record: C.Record) -> C.Record:
    """The record with each offspring's trait set to its parents' mean."""
    z2 = tuple(sum((a * x for a, x in zip(row, record.trait)), Fraction(0)) for row in record.parentage)
    return C.Record(record.parentage, record.trait, z2)


def lewontin_holds(record: C.Record) -> bool:
    """theorem.selection.faithful on a record with a next census: E(w Δz) = 0 and Δz̄ = Cov(w, z)/w̄, so Δz̄ is not
    zero exactly when the covariance is not, and has its sign."""
    w = C.fitness(record)
    change, covariance = C.change_in_mean(record), C.cov(w, record.trait)
    return (C.selection_term(record) == 0 and change == covariance / C.mean(w)
            and (change != 0) == (covariance != 0) and (change > 0) == (covariance > 0))


@checks("theorem.selection.price")
def test_prices_identity_on_every_asexual_record():
    """By computing w̄ Δz̄ and Cov(w, z) + E(w Δz) apart, exactly: they are equal on every asexual record of the size
    above, each of which meets descent."""
    count = 0
    for record in asexual_records(LARGEST_NEXT):
        assert C.descends(record)
        left, right = C.price_sides(record)
        assert left == right, record
        count += 1
    assert count == sum(p ** q * 3 ** (p + q) for p in range(1, LARGEST + 1) for q in range(LARGEST_NEXT + 1))
    assert count == (24_591 if LARGEST_NEXT == 3 else 213_645)


@checks("theorem.selection.price", "theorem.selection.faithful")
def test_prices_identity_and_lewontins_principle_on_two_parent_records():
    """By the two sides computed apart, exactly: Price's identity holds on 4,000 seeded two-parent records, and with
    each offspring's trait set to its parents' mean so does Lewontin's principle."""
    for record in two_parent_records():
        assert C.descends(record)
        left, right = C.price_sides(record)
        assert left == right, record
        assert lewontin_holds(faithful(record)), record


@checks("theorem.selection.faithful")
def test_lewontins_principle_on_every_faithful_asexual_record():
    """By computing E(w Δz), Δz̄ and Cov(w, z)/w̄ apart, exactly: on every faithful asexual record with a next census,
    E(w Δz) = 0 and Δz̄ = Cov(w, z)/w̄, the mean moving exactly when trait and fitness covary, in its direction."""
    count = 0
    for record in faithful_asexual_records():
        assert C.descends(record) and C.transmits_faithfully(record)
        if record.next_trait:
            assert lewontin_holds(record), record
            count += 1
    assert count == sum(p ** q * 3 ** p for p in range(1, LARGEST + 1) for q in range(1, 5)) == 3_522


@checks("theorem.selection.fitness")
def test_the_fundamental_theorem_on_every_faithful_three_census_record():
    """By computing the change in mean fitness and Var(w)/w̄ apart, exactly: for every asexual parentage from P to P′
    with |P| ≤ 3 and 1 ≤ |P′| ≤ 4, the third census that transmits fitness faithfully gives each member of P′ as many
    offspring as its parent had, and then mean fitness changes by Var(w)/w̄ ≥ 0, zero exactly when fitness is
    uniform."""
    count = 0
    for size in range(1, LARGEST + 1):
        for next_size in range(1, 5):
            for parents in product(range(size), repeat=next_size):
                first = C.Record(C.asexual(parents, size), (Fraction(0),) * size, (Fraction(0),) * next_size)
                w = C.fitness(first)
                grandparents = [j for j in range(next_size) for _ in range(int(w[parents[j]]))]
                second = C.Record(C.asexual(grandparents, next_size), (Fraction(0),) * next_size,
                                  (Fraction(0),) * len(grandparents))
                w2 = C.fitness(second)
                assert C.transmits_faithfully(C.Record(first.parentage, w, w2)) and C.descends(second)
                change, bound = C.mean(w2) - C.mean(w), C.var(w) / C.mean(w)
                assert change == bound >= 0
                assert (change == 0) == (len(set(w)) == 1)
                count += 1
    assert count == sum(p ** q for p in range(1, LARGEST + 1) for q in range(1, 5)) == 154


def test_appendix_cs_exits():
    """The exits, each computed: the immigrant breaks descent and Price's identity, w̄ Δz̄ one half
    against zero, and Lewontin's principle, E(w Δz) zero with Δz̄ one half and Cov(w, z)/w̄ zero; the mutant breaks
    faithful transmission, Δz̄ one against zero; with no next census w̄ is zero while Δz̄ is minus the mean trait; and
    fitness transmitted unfaithfully, two parents of fitness two and zero whose two offspring have one offspring and
    none, has Var(w)/w̄ one while mean fitness falls by one half."""
    zero, one = Fraction(0), Fraction(1)
    immigrant = C.Record(((one,), (zero,)), (zero,), (zero, one))
    assert not C.descends(immigrant) and C.price_sides(immigrant) == (Fraction(1, 2), 0)
    w = C.fitness(immigrant)
    assert C.selection_term(immigrant) == 0 and C.change_in_mean(immigrant) == Fraction(1, 2)
    assert C.cov(w, immigrant.trait) / C.mean(w) == 0
    mutant = C.Record(((one,),), (zero,), (one,))
    assert C.descends(mutant) and not C.transmits_faithfully(mutant)
    assert C.change_in_mean(mutant) == 1 and C.cov(C.fitness(mutant), mutant.trait) / C.mean(C.fitness(mutant)) == 0
    empty = C.Record((), (one, Fraction(2)), ())
    assert C.mean(C.fitness(empty)) == 0 and C.change_in_mean(empty) == -Fraction(3, 2)
    first = C.Record(C.asexual((0, 0), 2), (zero, zero), (zero, zero))
    w = C.fitness(first)
    w2 = (one, zero)
    assert w == (2, 0) and not C.transmits_faithfully(C.Record(first.parentage, w, w2))
    assert C.var(w) / C.mean(w) == 1 and C.mean(w2) - C.mean(w) == -Fraction(1, 2)
