"""What a reader regenerates from the stored results matches the files here, and each carries its banner; a figures
module that offers its figures as text has them written and checked with the rest."""
from types import SimpleNamespace

from repokit import generate, paths, render


def test_generated_files_are_fresh():
    assert not generate.stale(), f"run `make generate`: {generate.stale()}"


def test_generated_files_carry_banners():
    out = generate.outputs()
    missing = [paths.rel(p) for p, text in out.items() if p != generate.VALUES_JSON and "GENERATED" not in text.splitlines()[0]]
    assert not missing, f"generated files without a banner: {missing}"


def test_a_figure_offered_as_text_is_written_under_its_banner(monkeypatch, tmp_path):
    """Known solution, a toy figures module of the test's own: the TikZ source its `outputs()` offers is written at its
    path under the banner naming the module; a module offering no text, or no figures module, offers none."""
    target, source = tmp_path / "toy.tex", "\\begin{tikzpicture}\\end{tikzpicture}\n"
    module_file = paths.ROOT / "src" / "toy_figures.py"
    toy = SimpleNamespace(__file__=str(module_file), outputs=lambda: {target: source})
    monkeypatch.setattr(generate.importlib, "import_module", lambda name: toy)
    assert generate.figures() == {target: render.banner("src/toy_figures.py", "tex") + source}
    monkeypatch.setattr(generate.importlib, "import_module", lambda name: SimpleNamespace(__file__=str(module_file)))
    assert generate.figures() == {}

    def missing(name):
        raise ModuleNotFoundError(name=name)

    monkeypatch.setattr(generate.importlib, "import_module", missing)
    assert generate.figures() == {}


def test_text_a_tables_module_offers_is_written_under_its_banner(monkeypatch, tmp_path):
    """Known solution, a toy tables module of the test's own: the text its `outputs()` offers beside its tables, such
    as a paper's displays, is written at its path under the banner naming the module, taken from the tables module;
    the work's configuration is the test's own, naming no further part, so a work's `offers` never changes it."""
    target, source = tmp_path / "toy.tex", "\\newcommand{\\toy}{}\n"
    module_file = paths.ROOT / "src" / "toy_tables.py"
    asked = []

    def toy(name):
        asked.append(name)
        return SimpleNamespace(__file__=str(module_file), outputs=lambda: {target: source})
    package = paths.package()
    monkeypatch.setattr(generate.importlib, "import_module", toy)
    monkeypatch.setattr(generate.paths, "config", lambda: {"package": package})
    assert generate.documents() == {target: render.banner("src/toy_tables.py", "tex") + source}
    assert asked == [f"{package}.tables"]


def test_text_a_part_named_under_offers_is_written_under_its_banner(monkeypatch, tmp_path):
    """Known solution, a toy part of the test's own that `offers` names: the text its `outputs()` offers is written at
    its path under the banner naming the module, beside what the tables module offers; with no part named, only the
    tables module is asked."""
    target, source = tmp_path / "toy.md", "# A toy document\n"
    module_file = paths.ROOT / "src" / "toy_part.py"
    asked = []

    def toy(name):
        asked.append(name)
        if name.endswith(".tables"):
            return SimpleNamespace(__file__=str(module_file))
        return SimpleNamespace(__file__=str(module_file), outputs=lambda: {target: source})
    monkeypatch.setattr(generate.importlib, "import_module", toy)
    monkeypatch.setattr(generate.paths, "config", lambda: {"package": "work", "offers": ["toy"]})
    assert generate.documents() == {target: render.banner("src/toy_part.py", "markdown") + source}
    assert asked == ["work.tables", "work.toy"]
    asked.clear()
    monkeypatch.setattr(generate.paths, "config", lambda: {"package": "work"})
    assert generate.documents() == {}
    assert asked == ["work.tables"]


def test_latex_the_paper_does_not_read_is_left_unwritten_where_the_work_asks(monkeypatch, tmp_path):
    """Known solution, a toy paper: it inputs a generated part and a table, and a title page that inputs another part,
    so under `latex_written = "inputs"` those three are written and a fourth part and a second table are not; a page's
    Markdown and the default setting write everything."""
    from repokit import latex

    tree = tmp_path.resolve()
    for folder in ("paper/generated", "tables"):
        (tree / folder).mkdir(parents=True)
    (tree / "paper" / "paper.tex").write_text(
        "\\input{generated/values.tex}\n% \\input{generated/commented.tex}\n\\input{title-page}\n"
        "\\input{../tables/table-shown.tex}\n", encoding="utf-8")
    (tree / "paper" / "title-page.tex").write_text("\\input{generated/authors}\n", encoding="utf-8")
    monkeypatch.setattr(paths, "PAPER", tree / "paper" / "paper.tex")
    monkeypatch.setattr(paths, "LATEX", tree / "paper" / "generated")
    monkeypatch.setattr(paths, "TABLES", tree / "tables")
    read = latex.paper_inputs()
    assert read == {tree / "paper" / "generated" / "values.tex", tree / "paper" / "title-page.tex",
                    tree / "paper" / "generated" / "authors.tex", tree / "tables" / "table-shown.tex"}
    monkeypatch.setattr(paths, "config", lambda: {"latex_written": "inputs"})
    kept = [p.name for p in (tree / "paper" / "generated" / "values.tex", tree / "paper" / "generated" / "authors.tex",
                             tree / "tables" / "table-shown.tex") if generate.written(p, read)]
    dropped = [p.name for p in (tree / "paper" / "generated" / "commented.tex", tree / "tables" / "table-other.tex")
               if generate.written(p, read)]
    assert kept == ["values.tex", "authors.tex", "table-shown.tex"] and dropped == []
    assert generate.written(tree / "tables" / "page.md", read)
    monkeypatch.setattr(paths, "config", lambda: {})
    assert generate.written(tree / "tables" / "table-other.tex", read)
