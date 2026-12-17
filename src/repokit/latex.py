"""LaTeX the reader's tree needs: the values file, and the keys and claims the paper marks. The composer's writers
of the paper's other generated parts extend this module from the private root."""
from __future__ import annotations

import pathlib
import re
import unicodedata

from . import paths

from .render import banner
from .values import Value

COMMENT = re.compile(r"(?<!\\)%.*")
ABSTRACT = re.compile(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", re.S)
CLAIM = re.compile(r"%\s*claim:\s*([^\n]+)")
PREDICTION = re.compile(r"%\s*prediction:\s*([^\n]+)")
CITE = re.compile(r"\\cite[a-zA-Z]*\*?(?:\[[^\]]*\]){0,2}\{([^}]*)\}")
VAL = re.compile(r"\\val\{([^}]*)\}")
MATH = re.compile(r"\$([^$]*)\$")
EXAMPLE_MARKER = re.compile(r"\bTEMPLATE\b")

GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε", "varepsilon": "ε",
    "zeta": "ζ", "eta": "η", "theta": "θ", "kappa": "κ", "lambda": "λ", "mu": "μ", "nu": "ν",
    "xi": "ξ", "pi": "π", "rho": "ρ", "sigma": "σ", "tau": "τ", "phi": "φ", "varphi": "φ",
    "chi": "χ", "psi": "ψ", "omega": "ω", "Gamma": "Γ", "Delta": "Δ", "Theta": "Θ",
    "Lambda": "Λ", "Xi": "Ξ", "Pi": "Π", "Sigma": "Σ", "Phi": "Φ", "Psi": "Ψ", "Omega": "Ω",
}
SYMBOLS = {
    "times": "×", "cdot": "·", "approx": "≈", "sim": "∼", "simeq": "≃", "le": "≤", "leq": "≤",
    "ge": "≥", "geq": "≥", "neq": "≠", "ne": "≠", "pm": "±", "infty": "∞", "partial": "∂",
    "to": "→", "rightarrow": "→", "propto": "∝", "ell": "ℓ", "hbar": "ħ", "langle": "⟨",
    "rangle": "⟩", "sum": "Σ", "int": "∫", "nabla": "∇", "ll": "≪", "gg": "≫", "in": "∈",
    "min": "min", "max": "max", "inf": "inf", "sup": "sup", "lim": "lim", "log": "log", "exp": "exp",
    "det": "det", "equiv": "≡",
}
ACCENTS = {
    '"': "\u0308", "'": "\u0301", "`": "\u0300", "^": "\u0302", "~": "\u0303", "=": "\u0304",
    ".": "\u0307", "c": "\u0327", "v": "\u030c", "u": "\u0306", "H": "\u030b", "r": "\u030a",
    "k": "\u0328",
}
ACCENT = re.compile(r"\\([\"'`^~=.])\{?([A-Za-z])\}?|\\([cvuHrk])\{([A-Za-z])\}")
UNWRAP_TEXT = re.compile(r"\\(?:emph|textit|textbf|textrm|textsc|textsf|mbox|text)\{([^{}]*)\}")
UNWRAP_MATH = re.compile(r"\\(?:mathrm|mathit|mathbf|mathsf|operatorname|text|textrm)\{([^{}]*)\}")
FRAC = re.compile(r"\\[dt]?frac\{([^{}]*)\}\{([^{}]*)\}")
SQRT = re.compile(r"\\sqrt\{([^{}]*)\}")
SUPERSCRIPT = str.maketrans("0123456789+-−=()n", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁼⁽⁾ⁿ")
SUBSCRIPT = str.maketrans("0123456789+-−=()", "₀₁₂₃₄₅₆₇₈₉₊₋₋₌₍₎")


def strip_comments(tex: str) -> str:
    return COMMENT.sub("", tex)


ABSTRACT_COMMAND = re.compile(r"\\abstract\s*\{")  # a journal class's front matter: \abstract{...} before \maketitle
APPENDIX = re.compile(r"\\appendix\b|\\begin\{appendices\}")  # \appendix, or the appendix package's environment


def _braced(text: str, open_at: int) -> int:
    """The index just past the brace group opening at `open_at`, nested braces kept, escaped ones skipped."""
    depth, i = 0, open_at
    while i < len(text):
        ch = text[i]
        if ch == "\\":
            i += 2
            continue
        depth += {"{": 1, "}": -1}.get(ch, 0)
        i += 1
        if depth == 0:
            return i
    raise ValueError("an unclosed brace group")


def abstract_span(paper: str) -> tuple[int, int, int, int] | None:
    r"""Where the abstract stands, as (start, its text's start, its text's end, end): from the `abstract` environment
    or, as a journal class's front matter writes it, `\abstract{...}`, whichever comes first; None for a paper with
    neither."""
    match = ABSTRACT.search(paper)
    command = ABSTRACT_COMMAND.search(paper)
    if match and (not command or match.start() < command.start()):
        return match.start(), match.start(1), match.end(1), match.end()
    if command:
        end = _braced(paper, command.end() - 1)
        return command.start(), command.end(), end - 1, end
    return None


def abstract(paper: str) -> str:
    span = abstract_span(paper)
    if span is None:
        raise ValueError("the paper has no abstract, as an environment or as \\abstract{...}")
    return paper[span[1]:span[2]]


def abstract_end(paper: str) -> int:
    """The index just past the abstract, where the body's prose begins; 0 for a paper with none."""
    span = abstract_span(paper)
    return span[3] if span else 0


def abstract_start(paper: str) -> int:
    """The index where the abstract begins; 0 for a paper with none."""
    span = abstract_span(paper)
    return span[0] if span else 0


def appendix_start(paper: str) -> int:
    r"""Where the appendices begin, at `\appendix` or `\begin{appendices}`; -1 for a paper with none."""
    match = APPENDIX.search(paper)
    return match.start() if match else -1


LABEL = re.compile(r"\\label\{([^}]*)\}")


def is_example(paper: str) -> bool:
    """True while the paper is still the template's worked example, which carries the template's marker: a check that
    examines the paper for what a registry names, such as the appendix each derived claim's proof is in, waits until the
    work's own paper replaces it, and a release refuses while the marker remains."""
    return bool(EXAMPLE_MARKER.search(paper))


def appendix_labels(paper: str) -> set[str]:
    """Labels defined after \\appendix or \\begin{appendices}: where a reader finds a proof in full."""
    body = strip_comments(paper)
    at = appendix_start(body)
    return set(LABEL.findall(body[at:])) if at >= 0 else set()


INPUT = re.compile(r"\\(?:input|include)\{([^}]+)\}")


def paper_inputs(paper: pathlib.Path | None = None) -> set[pathlib.Path]:
    """Every file the paper takes in by \\input or \\include, followed through the files it takes in, each resolved as TeX
    resolves it, from the paper's folder, where it is built, with `.tex` added where the name has none; a file not
    yet written is among them, since a generator decides from this whether to write it."""
    paper = (paths.PAPER if paper is None else paper).resolve()
    found: set[pathlib.Path] = set()
    todo = [paper]
    while todo:
        current = todo.pop()
        if current in found:
            continue
        found.add(current)
        if current.suffix != ".tex" or not current.is_file():
            continue
        for name in INPUT.findall(strip_comments(current.read_text(encoding="utf-8"))):
            target = (paper.parent / name.strip()).resolve()
            todo.append(target if target.suffix else target.with_suffix(".tex"))
    found.discard(paper)
    return found


def claim_keys(paper: str) -> list[str]:
    keys: list[str] = []
    for match in CLAIM.finditer(paper):
        keys += [key.strip() for key in match.group(1).split(",") if key.strip()]
    return keys


def prediction_keys(paper: str) -> list[str]:
    """The keys the paper marks `% prediction: key`, each an entry of data/predictions.yaml."""
    keys: list[str] = []
    for match in PREDICTION.finditer(paper):
        keys += [key.strip() for key in match.group(1).split(",") if key.strip()]
    return keys


def cite_keys(paper: str) -> list[str]:
    keys: list[str] = []
    for match in CITE.finditer(strip_comments(paper)):
        keys += [key.strip() for key in match.group(1).split(",") if key.strip()]
    return keys


def val_keys(tex: str) -> list[str]:
    return VAL.findall(strip_comments(tex))


def values_tex(vals: dict[str, Value]) -> str:
    lines = [
        banner(f"{paths.PLACES['results']}/ through the work's values module", "tex").rstrip("\n"),
        "\\makeatletter",
        "\\providecommand{\\val}[1]{\\@ifundefined{repokit@val@#1}"
        "{\\textbf{??#1??}\\PackageWarning{repokit}{undefined value #1}}"
        "{\\csname repokit@val@#1\\endcsname}}",
        "\\makeatother",
    ]
    for key in sorted(vals):
        lines.append(
            f"\\expandafter\\def\\csname repokit@val@{key}\\endcsname{{\\ensuremath{{{vals[key].tex()}}}}}"
        )
    return "\n".join(lines) + "\n"
