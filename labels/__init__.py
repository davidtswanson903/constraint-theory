"""Renders the records' forms under the labels table, so that every technical word of a record comes from one table
and a renaming edits that table and nothing else.

A form is a record's statement with each technical occurrence of a label word written as a token: `⟦key⟧` for the
row's word, `⟦key:form⟧` for one of the forms the row lists, and `⟦^key⟧` or `⟦^key:form⟧` for either with its first
letter capitalized. The brackets are U+27E6 and U+27E7, which neither the value tokens (`{{key}}`), LaTeX nor
Markdown use. Rendering a form under the table as it stands gives back the record's statement word for word.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field, replace

import yaml

from repokit import paths

TOKEN = re.compile(r"⟦(\^?)([a-z][a-z0-9_]*)(?::([a-z_]+))?⟧")
TABLE = paths.ROOT / "labels" / "labels.yaml"  # beside this module


@dataclass(frozen=True)
class Label:
    """One row of the labels table: its key, its word and forms, its level, and the structure it names."""
    key: str
    word: str
    structure: str
    level: int | None = None
    forms: dict = field(default_factory=dict)
    theory: str | None = None
    draft: bool = False
    defined_by: str | None = None

    def surfaces(self) -> list[tuple[str, str | None]]:
        """Each spelling the row carries with its form's name, None for the word itself; two forms may share a
        spelling, as a plural noun and a verb do."""
        return [(self.word, None), *((text, name) for name, text in self.forms.items())]


def table(path=TABLE) -> dict[str, Label]:
    """The labels table, by key, in the order of the file."""
    with open(path, encoding="utf-8") as handle:
        rows = yaml.safe_load(handle) or []
    keys = [row["key"] for row in rows]
    if len(set(keys)) != len(keys):
        raise ValueError(f"keys listed twice in the labels table: {sorted({k for k in keys if keys.count(k) > 1})}")
    return {row["key"]: Label(**row) for row in rows}


THEORIES = ("reality", "selection")  # the paper's two minimal theories, whose own words sit at no level of the account
LEVELS = range(1, 7)
WHERE = re.compile(r"^§\d+[a-z]?$")  # a section that defines a word in its prose


def table_problems(labels: dict[str, Label], keys: set[str]) -> list[str]:
    """What keeps a table from being one: a spelling two rows share, so that they are not distinct; a row without its
    structure or level; a drafted row that names neither the display (a claim key) nor the section defining it."""
    problems, owner = [], {}
    for label in labels.values():
        for text, _ in label.surfaces():
            other = owner.setdefault(text.lower(), label.key)
            if other != label.key:
                problems.append(f"{label.key} and {other} share the spelling {text!r}, so the rows are not distinct")
        if not label.word.strip() or not label.structure.strip():
            problems.append(f"{label.key}: no word or no structure")
        if label.level not in LEVELS and not (label.level is None and label.theory in THEORIES):
            problems.append(f"{label.key}: level {label.level!r}, neither a level of the account nor a minimal theory's word")
        if label.draft and not (label.defined_by in keys or WHERE.match(str(label.defined_by or ""))):
            problems.append(f"{label.key}: a drafted row that names no display or section defining it")
    return problems


@dataclass(frozen=True)
class Token:
    """One token of a form: the row it names, the form it asks for, and whether it is capitalized."""
    key: str
    form: str | None
    capital: bool
    start: int
    end: int


def tokens(form: str) -> list[Token]:
    """The tokens of a form, in order."""
    return [Token(m.group(2), m.group(3), m.group(1) == "^", m.start(), m.end()) for m in TOKEN.finditer(form)]


def word(label: Label, form: str | None = None, strict: bool = True) -> str:
    """The row's word, or the form it names. A missing form is an error, or, when not strict, the word marked with the
    form's name, so that a table whose rows have been permuted renders every token."""
    if form is None:
        return label.word
    if form in label.forms:
        return label.forms[form]
    if strict:
        raise KeyError(f"the row {label.key} has no form {form!r}")
    return f"{label.word}-{form}"


def _rendered(token: Token, labels: dict[str, Label], strict: bool) -> str:
    if token.key not in labels:
        raise KeyError(f"no row {token.key} in the labels table")
    text = word(labels[token.key], token.form, strict)
    return text[:1].upper() + text[1:] if token.capital else text


def segments(form: str, labels: dict[str, Label], strict: bool = True) -> list[tuple[str, str | None]]:
    """The form as rendered pieces: each piece of literal text with None, each token's rendering with its key."""
    out, last = [], 0
    for token in tokens(form):
        if token.start > last:
            out.append((form[last:token.start], None))
        out.append((_rendered(token, labels, strict), token.key))
        last = token.end
    if last < len(form):
        out.append((form[last:], None))
    return out


def render(form: str, labels: dict[str, Label], strict: bool = True) -> str:
    """The form's text under the labels table."""
    return "".join(text for text, _ in segments(form, labels, strict))


def permuted(labels: dict[str, Label], shift: int = 1) -> dict[str, Label]:
    """The table with every row's word and forms moved to another row, by a cyclic shift of the rows in key order: each
    row keeps its key, level and structure, no row keeps its words, and the rows stay distinct."""
    keys = sorted(labels)
    if len(keys) < 2 or shift % len(keys) == 0:
        raise ValueError("a permutation that moves every word needs two rows and a shift that is not a whole turn")
    moved = {}
    for i, key in enumerate(keys):
        source = labels[keys[(i + shift) % len(keys)]]
        moved[key] = replace(labels[key], word=source.word, forms=dict(source.forms))
    return {key: moved[key] for key in labels}
