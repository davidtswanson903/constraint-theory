"""The public tree's places: the template's unless the work names one under [tool.repokit.paths], where a place
named moves the places that follow it, and a place the machinery does not have is refused."""
import pytest

from repokit import paths


def test_unnamed_places_are_the_templates():
    """Known solution: with nothing named, every place is the template's layout."""
    found = paths.places("")
    assert found == {"data": "data", "results": "results", "build": "build", "latex": "build/latex",
                     "tables": "build/latex", "docs": "docs", "paper": "paper/draft/paper.tex",
                     "blueprint": "docs/blueprint.md", "claims_page": "CLAIMS.md"}, found


def test_a_named_place_moves_what_follows_it():
    """Known solution: the paper's generated parts follow the build, the tables follow those parts and the blueprint
    the pages, unless each is named; an empty claims page is left unwritten."""
    text = ('[tool.repokit]\npackage = "w"\n[tool.repokit.paths]\ndata = "records"\nbuild = "out"\n'
            'docs = "pages"\nclaims_page = ""\n')
    found = paths.places(text)
    assert (found["data"], found["latex"], found["tables"], found["blueprint"], found["claims_page"]) == (
        "records", "out/latex", "out/latex", "pages/blueprint.md", ""), found
    named = paths.places(text + 'tables = "tables"\nblueprint = "proofs/blueprint.md"\n')
    assert (named["tables"], named["blueprint"], named["latex"]) == ("tables", "proofs/blueprint.md", "out/latex")


def test_an_unknown_place_is_refused():
    with pytest.raises(SystemExit, match="does not have"):
        paths.places('[tool.repokit.paths]\nrecords = "claims"\n')


def test_the_package_is_read_where_setuptools_maps_its_parts(tmp_path):
    """Known solution: a root package under src/ found by packages.find, and one whose parts package-dir maps to
    folders of their own; the code folders are src/ and each mapped part once."""
    for folder in ("src/w", "lib", "checks/inner"):
        (tmp_path / folder).mkdir(parents=True)
    found = paths.package_parts('[tool.repokit]\npackage = "w"\n[tool.setuptools.packages.find]\nwhere = ["src"]\n',
                                tmp_path)
    assert found == {"w": tmp_path / "src" / "w"}, found
    mapped = ('[tool.repokit]\npackage = "w"\n[tool.setuptools]\npackages = ["w", "w.lib", "w.checks", "w.checks.inner"]\n'
              '[tool.setuptools.package-dir]\n"" = "src"\n"w.lib" = "lib"\n"w.checks" = "checks"\n')
    found = paths.package_parts(mapped, tmp_path)
    assert found == {"w": tmp_path / "src" / "w", "w.lib": tmp_path / "lib", "w.checks": tmp_path / "checks",
                     "w.checks.inner": tmp_path / "checks" / "inner"}, found


def test_a_field_is_read_under_the_works_word(monkeypatch):
    """Known solution: the template's word by default, the work's where it names one, and an unknown field refused;
    the records' uses taken under the word in force."""
    from repokit import sources

    assert paths.field_names("") == {"uses": "uses"}
    assert paths.field_names('[tool.repokit.fields]\nuses = "consumes"\n') == {"uses": "consumes"}
    with pytest.raises(SystemExit, match="does not read"):
        paths.field_names('[tool.repokit.fields]\nstatement = "says"\n')
    monkeypatch.setattr(paths, "NAMES", {"uses": "consumes"})
    assert sources.uses({"consumes": ["a"], "uses": ["b"]}) == ["a"] and sources.uses({}) == []
