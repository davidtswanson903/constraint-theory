"""Equations as code: the paper states the mathematics; each equation the code computes is a
function carrying the equation's label and stating it; each such function is checked by
another route; and the table of all three is generated and placed."""
from repokit import equations, paths


def test_every_equation_function_names_an_equation_of_the_paper(paper):
    unknown = sorted({e.label for e in equations.functions()} - set(equations.paper_labels(paper)))
    assert not unknown, f"functions carry labels the paper does not have: {unknown}"


def test_every_computed_equation_has_its_function(paper):
    computed = {e.label for e in equations.functions()}
    missing = [label for label, marked in equations.paper_labels(paper).items() if not marked and label not in computed]
    assert not missing, f"labelled equations with no function, and not marked % not computed: {missing}"


def test_equation_functions_state_their_equation():
    bare = [f"{e.function} ({e.label})" for e in equations.functions() if e.label not in e.doc]
    assert not bare, f"equation functions whose docstring does not state their equation: {bare}"


def test_every_equation_function_is_checked_by_another_route():
    checked = equations.check_functions()
    unchecked = sorted({e.label for e in equations.functions()} - set(checked))
    unstated = [test for tests in checked.values() for test, first in tests if not first.startswith("By ")]
    assert not unchecked, f"equations with no independent check: {unchecked}"
    assert not unstated, f"checks whose first line does not name their route: {unstated}"


def test_the_equation_table_is_placed(paper):
    if not equations.functions():
        return
    found = equations.placement_problems(paper, (paths.ROOT / "README.md").read_text(encoding="utf-8"))
    assert not found, found


def test_the_table_is_checked_where_the_work_places_it():
    """Known solution, toy papers and READMEs: placed in the paper, a paper inputting the table beside a README with its
    column of functions passes, and a paper with none is found; placed in the README alone, a README with the table's
    header and a paper naming the README with no table pass, and a README without the header, a paper inputting the
    table and a paper naming the README only in a comment are each found."""
    header = "| " + " | ".join(equations.COLUMNS) + " |\n| --- | --- | --- |\n"
    table, pointer = "\\input{../tables/table-equations.tex}\n", "The README lists the functions.\n"
    assert equations.placement_problems(table, "| Computed by |", "paper") == []
    assert equations.placement_problems(pointer, "| Computed by |", "paper") == [
        "the paper does not place the table of equations"]
    assert equations.placement_problems(pointer, header, "readme") == []
    assert equations.placement_problems(pointer, "| Computed by |", "readme") == [
        "the README does not place the table of equations"]
    assert equations.placement_problems(table + pointer, header, "readme") == [
        "the paper places the table of equations, which the work places in the README alone"]
    assert equations.placement_problems("% see the README\nText.\n", header, "readme") == [
        "the paper does not point to the README for the table of equations"]


def test_the_placement_is_read_from_the_configuration(monkeypatch):
    """Known solution: no setting places the table in the paper, `readme` in the README alone, and any other word is
    refused, naming the setting."""
    import pytest

    for config, placement in (({}, "paper"), ({"equation_table": "readme"}, "readme")):
        monkeypatch.setattr(paths, "config", lambda: config)
        assert equations.table_placement() == placement
    monkeypatch.setattr(paths, "config", lambda: {"equation_table": "appendix"})
    with pytest.raises(SystemExit, match="equation_table"):
        equations.table_placement()


def test_each_scheme_reads_the_papers_labels(monkeypatch):
    """Known solution, two toy papers: under the `latex` scheme each `\\label{eq:...}` with whether the lines after it
    mark it not computed; under `claims` each key a `% claim:` marker names, in order, the paper marking none."""
    marked = "\\begin{equation}x\\label{eq:a}\n% not computed: by hand\n\\end{equation}\n\\begin{equation}y\\label{eq:b}\\end{equation}"
    keyed = "% claim: first.key\n\\display{first.key}\n\nText.\n\n% claim: second.key, third.key\nMore text."
    monkeypatch.setattr(equations, "label_scheme", lambda: "latex")
    assert equations.paper_labels(marked) == {"eq:a": True, "eq:b": False}
    assert equations.paper_labels(keyed) == {}
    monkeypatch.setattr(equations, "label_scheme", lambda: "claims")
    assert equations.paper_labels(keyed) == {"first.key": True, "second.key": True, "third.key": True}
    assert equations.paper_labels(marked) == {}


def test_the_checks_are_read_from_every_folder_the_tests_are_collected_from(tmp_path, monkeypatch):
    """Known solution, a toy tree: with `testpaths` naming two folders, a check in each is taken in and one in a subfolder
    is not; with none named, `tests/` alone."""
    check = 'from repokit.equations import checks\n\n@checks("eq:a")\ndef test_x():\n    """By another route."""\n'
    tmp_path = tmp_path.resolve()
    for folder in ("tests", "tests/base", "proofs/checks"):
        (tmp_path / folder).mkdir(parents=True)
        (tmp_path / folder / "test_route.py").write_text(check, encoding="utf-8")
    monkeypatch.setattr(paths, "ROOT", tmp_path)
    (tmp_path / "pyproject.toml").write_text('[tool.pytest.ini_options]\ntestpaths = ["tests", "proofs/checks"]\n',
                                             encoding="utf-8")
    found = equations.check_functions()["eq:a"]
    assert sorted(test for test, _ in found) == ["proofs/checks/test_route.py::test_x", "tests/test_route.py::test_x"]
    (tmp_path / "pyproject.toml").write_text("[project]\nname = 'toy'\n", encoding="utf-8")
    assert [test for test, _ in equations.check_functions()["eq:a"]] == ["tests/test_route.py::test_x"]


def test_the_paper_loads_what_its_tables_need():
    """The generated tables draw booktabs rules: a paper that places one loads the presentation layer or booktabs."""
    from repokit import latex, sources

    paper = latex.strip_comments(sources.paper())
    tables, latex_parts = paths.PLACES["tables"], paths.PLACES["latex"]
    if f"{tables.rsplit('/', 1)[-1]}/table-" in paper:
        assert f"{latex_parts.rsplit('/', 1)[-1]}/presentation.tex" in paper or "{booktabs}" in paper, \
            "the tables need booktabs"
