"""The thesis's core and the results on records, exactly, on small sets: theorem.reality.constraint's structure of a
proper verdict, theorem.content.exclusion, theorem.record.registerable, theorem.carrier.fitted's core,
theorem.record.certify, theorem.model.admission, theorem.carrier.universal's core, theorem.disclosure.owed's core and
theorem.vocabulary.join's, with the exits that show each need."""
import random
from fractions import Fraction
from itertools import combinations, permutations, product

from ct.lattice import partitions as P
from repokit.equations import checks

FOUR = range(4)


def subsets(points):
    """Every subset of the points."""
    points = list(points)
    return [frozenset(c) for k in range(len(points) + 1) for c in combinations(points, k)]


def verdicts(points):
    """Every verdict on the points, a map to {0, 1}."""
    points = list(points)
    return [dict(zip(points, values)) for values in product((0, 1), repeat=len(points))]


def factors_through(v: dict, grain) -> bool:
    """Whether the verdict depends on a candidate only through its block of the grain, v = w ∘ q."""
    return all(len({v[x] for x in block}) == 1 for block in grain)


def test_a_proper_verdict_has_the_shape_its_kernel_gives():
    """By enumerating every verdict and every grain on four candidates: a proper verdict admits a proper part of the
    candidates, factors through its own kernel, and factors through a grain exactly when the grain refines ker v, the
    interval up to ker v that theorem.record.certify (b) names; the improper verdict has the shape too and admits
    everything, so the thesis spends properness only on the proper part."""
    grains = list(P.partitions(FOUR))
    for v in verdicts(FOUR):
        kernel = P.kernel(v.get, FOUR)
        admitted = {x for x in FOUR if v[x] == 1}
        proper = any(v[x] == 0 for x in FOUR)
        assert proper == (admitted < set(FOUR))
        assert factors_through(v, kernel)
        assert [g for g in grains if factors_through(v, g)] == [g for g in grains if P.refines(g, kernel)]


def test_content_is_exclusion():
    """By enumerating every set of obtaining candidates, every sound verdict and every record: v₀ and v agree on every
    record, v is proper exactly when it rejects some candidate, and every candidate it rejects lies outside what
    obtains, so no record holds it; a v that rejects an obtaining candidate is separated from v₀ by the record holding
    it, the exit."""
    for obtain in subsets(FOUR):
        for v in verdicts(FOUR):
            sound = all(v[x] == 1 for x in obtain)
            for record in subsets(obtain):
                agree = all(v[x] == 1 for x in record)
                if sound:
                    assert agree
                elif any(v[x] == 0 for x in record):
                    assert not agree
            if sound:
                rejected = {x for x in FOUR if v[x] == 0}
                assert rejected.isdisjoint(obtain) and any(v[x] == 0 for x in FOUR) == bool(rejected)


def test_a_theory_of_courses_registers_only_on_records_of_two_times():
    """By enumerating every admitted class of courses from three times to two states and every record: wherever every
    state at every time lies on an admitted course, no one-time record is rejected and every rejected record registers two
    times or more; a law onto its states meets the hypothesis, its two-time records rejecting, and a law with a state
    no state precedes rejects that state singly, the Garden of Eden exit."""
    times, states = range(3), range(2)
    every_course = list(product(states, repeat=len(times)))
    records = [(ts, values) for ts in subsets(times) for values in product(states, repeat=len(ts))]

    def rejects(admitted, record):
        ts, values = record
        return not any(all(h[t] == s for t, s in zip(sorted(ts), values)) for h in admitted)

    covered = 0
    for keep in product((False, True), repeat=len(every_course)):
        admitted = [h for h, k in zip(every_course, keep) if k]
        if all(any(h[t] == s for h in admitted) for t in times for s in states):
            covered += 1
            assert all(len(record[0]) >= 2 for record in records if rejects(admitted, record))
    assert covered > 0

    def law_courses(step, values):
        return [h for h in product(values, repeat=len(times)) if all(h[t + 1] == step(h[t]) for t in times[:-1])]

    onto = law_courses(lambda x: 1 - x, states)
    assert all(any(h[t] == s for h in onto) for t in times for s in states)
    assert any(rejects(onto, record) for record in records if len(record[0]) == 2)
    eden = law_courses(lambda x: 1, range(3))
    assert rejects(eden, (frozenset({1}), (0,))) and rejects(eden, (frozenset({2}), (2,)))


def test_a_fitted_model_is_separated_by_no_record_of_regularities():
    """By enumerating every description of four courses by two regularity values, every constraint on the records of
    r-values, and every model with a part on records and a part on courses, what it claims of each course in two or
    three words: a model whose part on records is fitted to admit exactly the records the constraint admits agrees with it on
    every record of r-values, whatever its part on courses claims, and its part on courses is a function of the r-values
    exactly when it distinguishes no two courses r merges. The exit that shows a word is needed for the converse: with
    no courses and no words, the claims distinguish nothing, and no map from the two r-values to no words exists."""
    values = range(2)
    records = subsets(values)
    for r in [dict(zip(FOUR, rs)) for rs in product(values, repeat=4)]:
        for words in (range(2), range(3)):
            functions = [dict(zip(values, fs)) for fs in product(words, repeat=2)]
            for claims in [dict(zip(FOUR, ws)) for ws in product(words, repeat=4)]:
                for kappa in product((False, True), repeat=len(records)):
                    model = {"admits": dict(zip(records, kappa)), "claims": claims}
                    assert all(model["admits"][rec] == kappa[i] for i, rec in enumerate(records))
                distinguishes = any(r[h] == r[h2] and claims[h] != claims[h2] for h, h2 in product(FOUR, repeat=2))
                is_function = any(all(claims[h] == f[r[h]] for h in FOUR) for f in functions)
                assert is_function == (not distinguishes)
    courses, claims = (), {}
    functions = [dict(zip(values, fs)) for fs in product((), repeat=len(values))]
    distinguishes = any(claims[h] != claims[h2] for h, h2 in product(courses, repeat=2))
    assert not distinguishes and not functions


def checked(e: dict, d: dict) -> frozenset:
    """The pairs e checks d on: those d merges and e separates."""
    return frozenset((x, y) for x, y in product(d, repeat=2) if d[x] == d[y] and e[x] != e[y])


@checks("theorem.record.certify")
def test_what_a_record_cannot_certify():
    """By enumerating descriptions of three candidates into three values and every function of their outputs: (a) no
    function of the outputs separates candidates the description merges; (c) e checks d exactly on ker d ∖ ker e, as
    relations, shared grains check each other nowhere, no description checks itself, and some pair checks each other on
    different pairs; (b) is the interval of the thesis's check."""
    candidates, values = range(3), range(3)
    maps = [dict(zip(candidates, vs)) for vs in product(values, repeat=3)]
    functions = [dict(zip(values, fs)) for fs in product(range(2), repeat=3)]
    asymmetric = False
    for d in maps:
        assert all(f[d[x]] == f[d[y]] for f in functions for x, y in product(candidates, repeat=2) if d[x] == d[y])
        for e in maps:
            kd, ke = P.kernel(d.get, candidates), P.kernel(e.get, candidates)
            assert checked(e, d) == P.related_pairs(kd) - P.related_pairs(ke) == P.checked_pairs(kd, ke)
            assert P.checked_count(kd, ke) == len(checked(e, d)) // 2
            if kd == ke:
                assert not checked(e, d) and not checked(d, e)
            asymmetric |= checked(e, d) != checked(d, e)
        assert not checked(d, d)
    assert asymmetric


@checks("theorem.record.certify")
def test_two_lines_check_each_other_on_the_band_between_them():
    """By counting the checked pairs of speeds directly, beside §5's counts: on the speeds 0, …, N with lines at
    a < b, the line at b checks the line at a on (b − a)(N − b) pairs and the line at a checks the line at b on
    (a + 1)(b − a), each pair counted once, for every N ≤ 12 and for the lines at 55 and 65 on 0, …, 100."""
    def count(e, d, speeds):
        return len(checked(e, d)) // 2

    cases = [(n, a, b) for n in range(2, 13) for a in range(n) for b in range(a + 1, n)] + [(100, 55, 65)]
    for n, a, b in cases:
        speeds = range(n + 1)
        line_a, line_b = {x: x <= a for x in speeds}, {x: x <= b for x in speeds}
        assert count(line_b, line_a, speeds) == (b - a) * (n - b)
        assert count(line_a, line_b, speeds) == (a + 1) * (b - a)


def test_admission_is_never_identification():
    """By enumerating every family of three members' admissions of the records over two observations: wherever every
    consistent record is admitted by some member, no consistent record rejects the family, and the members a record
    admits all admit it alike; a family of one member is rejected by any record it rejects, the exit. Lagrange's
    interpolant shows the hypothesis for polynomials: through n seeded values at distinct points one polynomial of
    degree below n passes, exactly."""
    members, records = range(3), subsets(range(2))
    for consistent in subsets(records):
        for table in product((False, True), repeat=len(members) * len(records)):
            admits = {(m, rec): table[i * len(records) + j] for i, m in enumerate(members) for j, rec in enumerate(records)}
            if all(any(admits[(m, rec)] for m in members) for rec in consistent):
                for rec in consistent:
                    fitted = [m for m in members if admits[(m, rec)]]
                    assert fitted and all(admits[(m, rec)] for m in fitted)
    alone = {rec: rec != frozenset({0}) for rec in records}
    assert not alone[frozenset({0})] and not any([alone[frozenset({0})]])
    rng = random.Random(20261124)
    for n in range(1, 6):
        points = rng.sample(range(-10, 11), n)
        readings = [Fraction(rng.randint(-5, 5)) for _ in points]

        def interpolant(x):
            total = Fraction(0)
            for i, (xi, yi) in enumerate(zip(points, readings)):
                term = yi
                for j, xj in enumerate(points):
                    if j != i:
                        term *= Fraction(x - xj, xi - xj)
                total += term
            return total

        assert [interpolant(x) for x in points] == readings


def test_a_universal_constraint_has_no_contrast():
    """By enumerating every domain of four instances, every constraint holding on all of it, and every candidate
    carrier: no two instances of the domain differ in the constraint, so none differs with a carrier's presence; a
    constraint failing in one instance has its contrast class, the exit."""
    for domain in subsets(FOUR):
        for holds in [dict(zip(FOUR, hs)) for hs in product((False, True), repeat=4)]:
            universal = all(holds[i] for i in domain)
            contrast = any(holds[i] and not holds[j] for i, j in product(domain, repeat=2))
            if universal:
                assert not contrast
                for carrier in [dict(zip(FOUR, cs)) for cs in product((False, True), repeat=4)]:
                    assert not any(carrier[i] and not carrier[j] and holds[i] != holds[j]
                                   for i, j in product(domain, repeat=2))
            elif any(holds[i] for i in domain):
                assert contrast


def test_a_second_description_checks_a_theory_only_where_its_grain_merges():
    """By the checked pairs computed directly: for every grain g and second description e on three candidates, every
    pair e checks g on is one g merges, theorem.disclosure.owed's first clause."""
    candidates = range(3)
    maps = [dict(zip(candidates, vs)) for vs in product(range(3), repeat=3)]
    for g, e in product(maps, repeat=2):
        assert checked(e, g) <= P.related_pairs(P.kernel(g.get, candidates))


def test_a_record_of_verdicts_fixes_no_grain_finer_than_the_kernel():
    """By enumerating every verdict, every record and every grain on four candidates: a grain is consistent with a
    record of v's verdicts when no two recorded candidates in one of its blocks carry different verdicts; every grain
    that refines ker v is consistent with every record, theorem.disclosure.owed's second clause; the record of every
    candidate is consistent with those alone, theorem.record.certify (b); and a smaller record can be consistent with
    a grain that does not refine ker v as well."""
    grains = list(P.partitions(FOUR))
    coarser = False
    for v in verdicts(FOUR):
        kernel = P.kernel(v.get, FOUR)
        for record in subsets(FOUR):
            for grain in grains:
                blocks = P.block_map(grain)
                consistent = all(v[x] == v[y] for x in record for y in record if blocks[x] == blocks[y])
                if P.refines(grain, kernel):
                    assert consistent
                if record == frozenset(FOUR):
                    assert consistent == P.refines(grain, kernel)
                coarser |= consistent and not P.refines(grain, kernel)
    assert coarser


def word_join(l1: dict, l2: dict) -> frozenset:
    """The join on words: the pairs of blocks, one from each field, whose labellings give one word."""
    return frozenset((b1, b2) for b1 in l1 for b2 in l2 if l1[b1] == l2[b2])


def test_a_join_on_words_is_not_invariant_under_relabeling():
    """By trying every renaming of the words: for every labelling of up to two blocks in each field by two or three
    words, every renaming keeps the first field's kernel, its content, and some renaming changes the join; with one
    word no renaming changes it, and with a field of no blocks the join is empty under every renaming, the exits."""
    for words in (range(2), range(3)):
        renamings = [dict(zip(words, order)) for order in permutations(words)]
        for n1, n2 in product((1, 2), repeat=2):
            for l1 in [dict(enumerate(ws)) for ws in product(words, repeat=n1)]:
                for l2 in [dict(enumerate(ws)) for ws in product(words, repeat=n2)]:
                    renamed = [{b: s[w] for b, w in l1.items()} for s in renamings]
                    assert all(P.kernel(r.get, l1) == P.kernel(l1.get, l1) for r in renamed)
                    assert any(word_join(r, l2) != word_join(l1, l2) for r in renamed)
    only = [dict(zip(range(1), order)) for order in permutations(range(1))]
    assert only == [{0: 0}] and all({0: s[0]} == {0: 0} for s in only)
    assert all(word_join({0: s[0]}, {}) == frozenset() for s in permutations(range(3)))
