"""Writes the files a reader regenerates from the stored results: the values, the tables the work's own package
builds from its results, the table of the equations beside their code, the table of the datasets, the figures the
work's figures module offers as text and any other text its tables module offers, or a part of the package that
`offers` in `[tool.repokit]` names, each under its banner. With --check,
lists the files that differ from what it would write and exits non-zero. The paper's other generated parts are
written by the composer, at the private root, and stay here as files.

    python -m repokit.generate            write
    python -m repokit.generate --check    compare only
"""
from __future__ import annotations

import argparse
import importlib
import json
import pathlib
import sys

from . import datasets, equations, latex, paths, render, sources, tables

VALUES_JSON = paths.BUILD / "values.json"


def built() -> list[tables.Table]:
    """The tables a reader regenerates: the work's own, the equations' and the datasets'."""
    out = tables.collect(sources.results(), sources.values())
    listed = equations.table(sources.paper())
    if listed is not None:
        out.append(listed)
    held = datasets.table()
    if held is not None:
        out.append(held)
    return out


BANNER_STYLES = {".tex": "tex", ".svg": "markdown", ".md": "markdown"}  # a figure's banner, by the kind of its file


def offered(part: str) -> dict[pathlib.Path, str]:
    """The text a part of the work's package offers by `outputs()`: each path with its source, under a banner naming
    the module; none when the work has no such part or the part offers none."""
    name = f"{paths.package()}.{part}"
    try:
        module = importlib.import_module(name)
    except ModuleNotFoundError as missing:
        if missing.name in (name, paths.package()):
            return {}
        raise
    if not hasattr(module, "outputs"):
        return {}
    source = paths.rel(pathlib.Path(module.__file__))
    return {pathlib.Path(path): render.banner(source, BANNER_STYLES.get(pathlib.Path(path).suffix, "hash")) + text
            for path, text in module.outputs().items()}


def figures() -> dict[pathlib.Path, str]:
    """The figures the work's figures module offers as text, by `outputs()`: each path with its source (TikZ, SVG),
    under a banner naming the module; none when the work has no figures module or its figures are drawn otherwise."""
    return offered("figures")


def documents() -> dict[pathlib.Path, str]:
    """The text the work's tables module offers beside its tables, by `outputs()`, such as the paper's displays set
    from their records, and the text each further part of the package that `offers` in `[tool.repokit]` names offers
    the same way, such as documents rendered from the work's records; none when none offers any."""
    out = offered("tables")
    for part in paths.config().get("offers") or []:
        out.update(offered(str(part)))
    return out


def outputs() -> dict[pathlib.Path, str]:
    vals = sources.values()
    out = {
        VALUES_JSON: json.dumps(
            {key: {"kind": v.kind, "text": v.text(), "tex": v.tex()} for key, v in sorted(vals.items())},
            indent=2, ensure_ascii=False,
        ) + "\n",
        paths.LATEX / "values.tex": latex.values_tex(vals),
        **{paths.TABLES / f"table-{table.name}.tex":
           render.banner(tables.module_file(), "tex") + tables.tex(table) for table in built()},
        **figures(),
        **documents(),
    }
    inputs = latex.paper_inputs() if paths.PAPER.is_file() else set()
    return {path: text for path, text in out.items() if written(path, inputs)}


def written(path: pathlib.Path, inputs: set[pathlib.Path] | None = None) -> bool:
    """Whether a generated file is written: always, unless the work writes its generated LaTeX only where the paper
    takes it in, `latex_written = "inputs"` in `[tool.repokit]`; then a `.tex` among the paper's generated parts or its
    tables is written only where the paper, or a file it takes in, inputs it, so a table shown only on a page and a part
    the paper does not set stay unwritten. `inputs` is the paper's, taken in once by a caller writing many files."""
    if paths.config().get("latex_written", "all") != "inputs" or path.suffix != ".tex":
        return True
    target = path.resolve()
    if not any(target.is_relative_to(place.resolve()) for place in (paths.LATEX, paths.TABLES)):
        return True
    return target in (latex.paper_inputs() if inputs is None else inputs)


def stale(out: dict[pathlib.Path, str] | None = None) -> list[str]:
    out = outputs() if out is None else out
    return [paths.rel(p) for p, text in out.items() if not p.exists() or p.read_text(encoding="utf-8") != text]


def write(out: dict[pathlib.Path, str]) -> None:
    """Write each output whose text changed; an unchanged file keeps its time, so what is built from it stays fresh."""
    for path, text in out.items():
        if path.is_file() and path.read_text(encoding="utf-8") == text:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="python -m repokit.generate")
    parser.add_argument("--check", action="store_true", help="compare with the files on disk; write nothing")
    args = parser.parse_args(argv)
    out = outputs()
    if args.check:
        found = stale(out)
        if found:
            print("generated files differ from the stored results; run `make generate`:")
            for name in found:
                print(f"  {name}")
            return 1
        print(f"{len(out)} generated files match the stored results")
        return 0
    write(out)
    print(f"wrote {len(out)} generated files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
