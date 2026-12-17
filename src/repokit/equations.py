"""Equations as code. A function that computes an equation of the paper carries the
equation's label and states the equation in its docstring, so a reader can go from the
equation to the code and back; every such function has a check that reaches the same
result by another route, and says which route in the first line of its docstring.

    @equation("eq:density")
    def densities(...):
        '''D_x = h_x + 1/2 sum of the link pieces at x (eq:density).'''

    @checks("eq:density")
    def test_densities_split_the_hamiltonian():
        '''By summing every piece once ...'''

A labelled equation the code does not compute is marked in the paper by a comment
`% not computed: <why>` on the lines after its label.

A paper whose displays are headed by their claim keys labels its equations by those keys
instead, `equation_labels = "claims"` in `[tool.repokit]`: a function carries the key of the
display whose formula it computes, and states the formula in its docstring with the key
beside it. The paper then marks no equation either way, since its displays are statements
of every kind, so a display is an equation the code computes exactly when a function carries
its key, and the table lists those.

    @equation("claim.example")
    def kernel(...):
        '''ker f = {(x, x′) : f(x) = f(x′)}, its blocks the fibres of f (claim.example).'''

The table of the equations, their functions and their checks stands in the paper and the README. A work may place it
in the README alone, `equation_table = "readme"` in `[tool.repokit]`: the paper then sets no such table and points to
the README for it.
"""
from __future__ import annotations

import ast
import importlib
import inspect
import pathlib
import pkgutil
import re
import tomllib
from dataclasses import dataclass

from . import paths
from .tables import Sym, Table


def equation(*labels: str):
    def mark(function):
        function.__equations__ = tuple(labels)
        return function
    return mark


def checks(*labels: str):
    def mark(function):
        function.__checks__ = tuple(labels)
        return function
    return mark


@dataclass(frozen=True)
class Entry:
    label: str
    function: str
    path: str
    line: int
    doc: str


def functions() -> list[Entry]:
    """Every equation function in the work's package, found by importing its modules."""
    package = importlib.import_module(paths.package())
    found = set()
    for info in pkgutil.walk_packages(package.__path__, package.__name__ + "."):
        if info.name.endswith(".figures"):
            continue
        module = importlib.import_module(info.name)
        for obj in vars(module).values():
            labels = getattr(obj, "__equations__", None)
            if labels and getattr(obj, "__module__", None) == module.__name__:
                code = inspect.unwrap(obj).__code__
                for label in labels:
                    found.add(Entry(label, f"{module.__name__}.{obj.__qualname__}",
                                    paths.rel(pathlib.Path(code.co_filename)), code.co_firstlineno,
                                    inspect.getdoc(obj) or ""))
    return sorted(found, key=lambda e: (e.label, e.function))


def label_scheme() -> str:
    """How the paper labels the equations a function computes, `equation_labels` in `[tool.repokit]`: `latex`, the
    default, by `\\label{eq:...}`; or `claims`, by the claim key heading the display whose formula it is."""
    return str(paths.config().get("equation_labels", "latex"))


def check_folders() -> list[pathlib.Path]:
    """The folders the work's own tests are collected from: `testpaths` in `[tool.pytest.ini_options]` of the public
    tree's `pyproject.toml`, else `tests/`; each folder's own files, not its subfolders, so the shared checks in
    `tests/base/` stay apart."""
    path = paths.ROOT / "pyproject.toml"
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    named = tomllib.loads(text).get("tool", {}).get("pytest", {}).get("ini_options", {}).get("testpaths") or ["tests"]
    return [paths.ROOT / folder for folder in named if (paths.ROOT / folder).is_dir()]


def check_functions() -> dict[str, list[tuple[str, str]]]:
    """Label -> [(test, the first line of its docstring)], taken from the work's own tests, in every folder they are
    collected from."""
    out: dict[str, list[tuple[str, str]]] = {}
    for path in sorted(p for folder in check_folders() for p in folder.glob("test_*.py")):
        for node in ast.parse(path.read_text(encoding="utf-8")).body:
            if not isinstance(node, ast.FunctionDef):
                continue
            for decorator in node.decorator_list:
                name = getattr(getattr(decorator, "func", None), "id", None) or getattr(getattr(decorator, "func", None), "attr", None)
                if isinstance(decorator, ast.Call) and name == "checks":
                    doc = (ast.get_docstring(node) or "").split("\n")[0]
                    for arg in decorator.args:
                        if isinstance(arg, ast.Constant):
                            out.setdefault(arg.value, []).append((f"{paths.rel(path)}::{node.name}", doc))
    return out


def paper_labels(paper: str) -> dict[str, bool]:
    """Each labelled equation of the paper, in order, and whether it is marked as not computed. Under the claims
    scheme, each key the paper marks `% claim:`, in order, each taken as marked: the paper marks no display computed,
    so which of them the code computes is taken from the functions alone."""
    if label_scheme() == "claims":
        from . import latex
        return dict.fromkeys(latex.claim_keys(paper), True)
    out = {}
    for match in re.finditer(r"\\label\{(eq:[^}]+)\}", paper):
        out[match.group(1)] = bool(re.match(r"\s*(?:\n\s*)?%\s*not computed:", paper[match.end():match.end() + 200]))
    return out


COLUMNS = ("Equation", "Computed by", "Checked by")  # the table's columns, which the README carries where it stands
PLACEMENTS = ("paper", "readme")  # where the table stands: the paper and the README, or the README alone


def table_placement() -> str:
    """Where the table of equations stands, `equation_table` in `[tool.repokit]`: `paper`, the default, in the paper and
    the README; or `readme`, in the README alone, the paper setting no such table and pointing to the README for it."""
    placement = str(paths.config().get("equation_table", "paper"))
    if placement not in PLACEMENTS:
        raise SystemExit(f"equation_table in [tool.repokit] is {placement!r}; the table stands in one of {PLACEMENTS}")
    return placement


def placement_problems(paper: str, readme: str, placement: str | None = None) -> list[str]:
    """Why the table of equations does not stand where the work places it; none when it does. Placed in the paper, the
    paper inputs its LaTeX, `table-equations.tex`, and the README carries its column of functions, "Computed by". Placed
    in the README alone, the README carries the table, its header row of every column, and the paper, its comments
    aside, inputs no such table and names the README."""
    from . import latex

    placement = table_placement() if placement is None else placement
    found = []
    if placement == "readme":
        text = latex.strip_comments(paper)
        if "| " + " | ".join(COLUMNS) + " |" not in readme:
            found.append("the README does not place the table of equations")
        if "table-equations.tex" in text:
            found.append("the paper places the table of equations, which the work places in the README alone")
        if "README" not in text:
            found.append("the paper does not point to the README for the table of equations")
        return found
    if "table-equations.tex" not in paper:
        found.append("the paper does not place the table of equations")
    if COLUMNS[1] not in readme:
        found.append("the README does not place it")
    return found


def _tex_code(text: str) -> str:
    return r"\texttt{" + text.replace("_", r"\_\allowbreak{}").replace(".", r".\allowbreak{}") + "}"


def table(paper: str) -> Table | None:
    """Each equation, the function that computes it, and the check that reaches it another way."""
    entries = functions()
    if not entries:
        return None
    order = {label: i for i, label in enumerate(paper_labels(paper))}
    tested = check_functions()
    claims = label_scheme() == "claims"
    rows = []
    for label in sorted({e.label for e in entries}, key=lambda l: order.get(l, len(order))):
        here = [e for e in entries if e.label == label]
        tests = [Sym(f"`{t.split('::')[-1]}`", _tex_code(t.split("::")[-1])) for t, _ in tested.get(label, [])]
        if claims:  # a display headed by its key is named by the key, its functions grouped by module
            name, code = Sym(f"`{label}`", _tex_code(label)), _by_module(here)
        else:  # a labelled equation by its number, each function in full
            name = Sym(label, r"Eq.~\eqref{" + label + "}")
            code = [Sym(f"[`{e.function}`]({e.path}#L{e.line})", _tex_code(e.function)) for e in here]
        rows.append((name, _joined(code), _joined(tests)))
    ragged = r">{\raggedright\arraybackslash}p"
    # a key is long and breaks at its dots, so under the claims scheme every column wraps, each a share of the line
    align = ((ragged + r"{0.2\linewidth}", ragged + r"{0.3\linewidth}", ragged + r"{0.4\linewidth}") if claims
             else ("l", ragged + "{2.55in}", ragged + "{3.15in}"))
    return Table(name="equations", columns=COLUMNS, align=align, rows=tuple(rows))


def _by_module(entries: list[Entry]) -> list:
    """The functions of one display, a part per module: the module within the work's package, then its functions'
    names, each linked to its line."""
    modules: dict[str, list[Entry]] = {}
    for e in entries:
        modules.setdefault(e.function.rpartition(".")[0], []).append(e)
    package = paths.package() + "."
    parts = []
    for module, found in modules.items():
        short = module[len(package):] if module.startswith(package) else module
        names = [e.function.rpartition(".")[2] for e in found]
        text = f"`{short}`: " + ", ".join(f"[`{n}`]({e.path}#L{e.line})" for n, e in zip(names, found))
        parts.append(Sym(text, _tex_code(short) + ": " + ", ".join(_tex_code(n) for n in names)))
    return parts


def _joined(parts: list) -> list:
    out: list = []
    for i, part in enumerate(parts):
        out += ([Sym("; ", "; ")] if i else []) + [part]
    return out or ["none"]
