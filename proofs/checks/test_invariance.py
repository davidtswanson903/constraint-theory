"""theorem.invariance.orbit and theorem.invariance.relations on small sets, exactly: a renaming exists exactly when
the kernels agree, and carries the relations exactly when they pull back alike, each side found by its own route."""
from itertools import permutations, product

from ct.lattice import partitions as P

VALUES = range(3)


def descriptions(size: int):
    """Every description of the candidates 0, …, size − 1 into three values, each taken onto its image."""
    for values in product(VALUES, repeat=size):
        yield dict(enumerate(values))


def bijections(source, target):
    """Every bijection from one finite set onto another, found by trying each ordering of the second."""
    source, target = sorted(source), sorted(target)
    if len(source) == len(target):
        for order in permutations(target):
            yield dict(zip(source, order))


def renamings(d: dict, d2: dict):
    """Every bijection β from d's image onto d′'s."""
    return bijections(set(d.values()), set(d2.values()))


def renames(beta: dict, d: dict, d2: dict) -> bool:
    """Whether d′ = β ∘ d."""
    return all(d2[x] == beta[d[x]] for x in d)


def test_a_renaming_exists_exactly_when_the_kernels_agree():
    """By trying every bijection between the images, beside the kernels compared as partitions: for every pair of
    descriptions of up to four candidates into three values, onto their images, some β has d′ = β ∘ d exactly when
    ker d = ker d′."""
    for size in range(1, 5):
        every = list(descriptions(size))
        for d, d2 in product(every, repeat=2):
            exists = any(renames(beta, d, d2) for beta in renamings(d, d2))
            assert exists == (P.kernel(d.get, d) == P.kernel(d2.get, d2)), (d, d2)


def test_without_onto_no_bijection_joins_the_images():
    """The exit: one candidate described onto a one-element set and into a two-element one; the
    kernels agree, and no bijection joins sets of two sizes."""
    assert P.kernel(lambda x: 0, [0]) == P.kernel(lambda x: 0, [0])
    assert not list(bijections({0}, {0, 1}))


def pullback(d: dict, relation: frozenset, arity: int) -> frozenset:
    """d∗R: the tuples of candidates whose tuple of values lies in R."""
    return frozenset(xs for xs in product(sorted(d), repeat=arity) if tuple(d[x] for x in xs) in relation)


def relations(image: list, arity: int):
    """Every relation of the arity on the image."""
    tuples = list(product(image, repeat=arity))
    for keep in product((False, True), repeat=len(tuples)):
        yield frozenset(t for t, k in zip(tuples, keep) if k)


def carries(beta: dict, relation: frozenset, relation2: frozenset, image: list, arity: int) -> bool:
    """Whether β carries R onto R′: a tuple of values lies in R exactly when its image under β lies in R′."""
    return all((ys in relation) == (tuple(beta[y] for y in ys) in relation2) for ys in product(image, repeat=arity))


def test_a_renaming_carries_the_relations_exactly_when_they_pull_back_alike():
    """By trying every bijection between the images, beside the kernels and the pullbacks compared on the candidates:
    on three candidates, for every description d in the first-occurrence form and every d′ into three values, and
    every relation of arity one on their images, or of arity two where each image has at most two values, some β
    with d′ = β ∘ d carries R onto R′ exactly when ker d = ker d′ and d∗R = d′∗R′."""
    firsts = [d for d in descriptions(3) if list(dict.fromkeys(d.values())) == sorted(set(d.values()))
              and sorted(set(d.values())) == list(range(len(set(d.values()))))]
    assert len(firsts) == 5
    for d, d2 in product(firsts, descriptions(3)):
        image, image2 = sorted(set(d.values())), sorted(set(d2.values()))
        same_kernel = P.kernel(d.get, d) == P.kernel(d2.get, d2)
        for arity in (1, 2):
            if arity == 2 and max(len(image), len(image2)) > 2:
                continue
            for relation, relation2 in product(list(relations(image, arity)), list(relations(image2, arity))):
                exists = any(renames(beta, d, d2) and carries(beta, relation, relation2, image, arity)
                             for beta in renamings(d, d2))
                alike = same_kernel and pullback(d, relation, arity) == pullback(d2, relation2, arity)
                assert exists == alike, (d, d2, relation, relation2)
