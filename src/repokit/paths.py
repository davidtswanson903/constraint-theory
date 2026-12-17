"""Where things live. The root is found from the working directory, so the same
code serves any checkout of the repository. A work whose own layout puts a place
elsewhere names it under `[tool.repokit.paths]` in pyproject.toml, each place a
path from the root; every place it leaves unnamed keeps the template's."""
from __future__ import annotations

import os
import pathlib
import tomllib

# The template's places, as paths from the root. `latex` follows `build`, `tables` follows `latex` and `blueprint`
# follows `docs` unless named; an empty `claims_page` leaves the claims page unwritten.
DEFAULTS = {
    "data": "data",
    "results": "results",
    "build": "build",
    "latex": None,
    "tables": None,
    "docs": "docs",
    "paper": "paper/draft/paper.tex",
    "blueprint": None,
    "claims_page": "CLAIMS.md",
}


def _find_root() -> pathlib.Path:
    env = os.environ.get("REPOKIT_ROOT")
    if env:
        return pathlib.Path(env).resolve()
    here = pathlib.Path.cwd().resolve()
    for candidate in (here, *here.parents):
        pyproject = candidate / "pyproject.toml"
        if pyproject.is_file() and "[tool.repokit]" in pyproject.read_text(encoding="utf-8"):
            return candidate
    return pathlib.Path(__file__).resolve().parents[2]


def places(pyproject_text: str = "") -> dict[str, str]:
    """Each place as a path from the root: what `[tool.repokit.paths]` names, else the template's default."""
    named = tomllib.loads(pyproject_text).get("tool", {}).get("repokit", {}).get("paths", {}) if pyproject_text else {}
    unknown = sorted(set(named) - set(DEFAULTS))
    if unknown:
        raise SystemExit(f"[tool.repokit.paths] names places the machinery does not have: {unknown}")
    out = {name: str(named.get(name, default)) if named.get(name, default) is not None else None
           for name, default in DEFAULTS.items()}
    out["latex"] = out["latex"] or f"{out['build']}/latex"
    out["tables"] = out["tables"] or out["latex"]
    out["blueprint"] = out["blueprint"] or f"{out['docs']}/blueprint.md"
    return out


FIELDS = ("uses",)  # the record fields a work may give its own word, in the `tool.repokit.fields` table


def field_names(pyproject_text: str = "") -> dict[str, str]:
    """Each record field the machinery takes in, under the word the work gives it, else the template's own."""
    named = tomllib.loads(pyproject_text).get("tool", {}).get("repokit", {}).get("fields", {}) if pyproject_text else {}
    unknown = sorted(set(named) - set(FIELDS))
    if unknown:
        raise SystemExit(f"[tool.repokit.fields] names fields the machinery does not read: {unknown}")
    return {name: str(named.get(name, name)) for name in FIELDS}


def _pyproject_text() -> str:
    path = ROOT / "pyproject.toml"
    return path.read_text(encoding="utf-8") if path.is_file() else ""


ROOT = _find_root()
PLACES = places(_pyproject_text())
NAMES = field_names(_pyproject_text())
DATA = ROOT / PLACES["data"]
RESULTS = ROOT / PLACES["results"]
GOLDEN = RESULTS / "golden"
BUILD = ROOT / PLACES["build"]
LATEX = ROOT / PLACES["latex"]
TABLES = ROOT / PLACES["tables"]
DOCS_SRC = ROOT / "docs-src"
DOCS = ROOT / PLACES["docs"]
PAPER = ROOT / PLACES["paper"]
BLUEPRINT = ROOT / PLACES["blueprint"]
CLAIMS_PAGE = ROOT / PLACES["claims_page"] if PLACES["claims_page"] else None
TESTS = ROOT / "tests"
PREVIEW_CUT = 190  # characters a link preview keeps of the description
ARXIV_LIMIT = 1920  # characters arXiv accepts in its abstract field


def config() -> dict:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    return tomllib.loads(text).get("tool", {}).get("repokit", {})


def package() -> str:
    return config().get("package", "work")


def package_parts(pyproject_text: str | None = None, root: pathlib.Path | None = None) -> dict[str, pathlib.Path]:
    """The work's package and each part of it setuptools lists, by dotted name, with the folder that holds it: the
    folder `package-dir` maps it to, else its parent's, else the root's under `packages.find`'s `where` (`src/`)."""
    root = ROOT if root is None else root
    tool = tomllib.loads(_pyproject_text() if pyproject_text is None else pyproject_text).get("tool", {})
    setup = tool.get("setuptools", {})
    mapped = setup.get("package-dir") or {}
    name, listed = tool.get("repokit", {}).get("package", "work"), setup.get("packages")
    names = [p for p in listed if p == name or p.startswith(name + ".")] if isinstance(listed, list) else [name]
    where = ((listed.get("find") or {}).get("where") if isinstance(listed, dict) else None) or [mapped.get("", "src")]
    out: dict[str, pathlib.Path] = {}
    for dotted in sorted(names, key=lambda n: n.count(".")):
        parent, _, last = dotted.rpartition(".")
        if dotted in mapped:
            out[dotted] = root / mapped[dotted]
        elif parent in out:
            out[dotted] = out[parent] / last
        else:
            out[dotted] = root / where[0] / dotted.replace(".", "/")
    return {key: folder for key, folder in out.items() if folder.is_dir()}


def code_folders() -> list[pathlib.Path]:
    """Every folder of the public tree's code: `src/`, holding the shared package and the work's root, and each part
    of the work's package that `package-dir` maps outside it."""
    out = [ROOT / "src"] if (ROOT / "src").is_dir() else []
    for folder in package_parts().values():
        if not any(folder.resolve().is_relative_to(known.resolve()) for known in out):
            out.append(folder)
    return out


def code_files() -> list[pathlib.Path]:
    """Every Python module of the public tree's code, each once."""
    found = {p.resolve(): p for folder in code_folders() for p in folder.rglob("*.py") if "__pycache__" not in p.parts}
    return sorted(found.values())


def project_version() -> str:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    return tomllib.loads(text)["project"]["version"]


def rel(path: pathlib.Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()
