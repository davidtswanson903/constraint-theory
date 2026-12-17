"""Checks the records as the paper's object: each a form whose technical words are tokens of the labels table, every
form rendering to its statement, and the checks a valid disclosure passes. Each function returns the problems it
finds, an empty list when the records pass, so a test can run it on the records and on a seeded bad case alike."""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from typing import Callable

import yaml

from ct import labels as lab
from repokit import paths, sources

FIELDS = (("statement", "form"), ("label", "label_form"))
ITALIC = re.compile(r"\*([^*]+)\*")
DISPLAY = re.compile(r"\\display\{([^}]+)\}")
DEFINITION, FILED = "term.", "filed."
GRADES = ("term", "identity", "theorem", "filed", "fitted")  # a definition's grade is term, as its key's first word
SOURCES = {"term": {"stipulated"}, "identity": {"unfolded", "lean"}, "theorem": {"printed", "lean"},
           "filed": {"read_from"}, "fitted": {"family", "record"}}  # what a record's source names, by its grade


def records(claims: dict, predictions: dict) -> dict[str, dict]:
    """The paper's records: its claims and its predictions."""
    return {**claims, **predictions}


def _registry(name: str):
    with open(paths.DATA / name, encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def theories() -> dict:
    """The theories the paper discloses, each with the definitions stating its admitted class and its claims."""
    return _registry("theories.yaml")


def kernels() -> dict:
    """Each disclosed theory's kernel: its objects, quantities, the pairs it tells apart and the relations."""
    return _registry("kernels.yaml")


def ledger() -> dict:
    """The graph's version, the digest of its records at that version, and the records it superseded."""
    return _registry("ledger.yaml")


def form_problems(rows: dict[str, dict], labels: dict[str, lab.Label]) -> list[str]:
    """Each record has a form, and each display title a label form; every token names a row and a form the row lists;
    and every form renders under the table to its record's text, word for word."""
    problems = []
    for key, row in rows.items():
        for text_field, form_field in FIELDS:
            if not row.get(text_field):
                continue
            form = row.get(form_field)
            if form is None:
                problems.append(f"{key}: no {form_field}")
                continue
            try:
                rendered = lab.render(form, labels)
            except KeyError as missing:
                problems.append(f"{key}.{form_field}: {missing.args[0]}")
                continue
            if rendered != row[text_field]:
                problems.append(f"{key}.{form_field} renders to text that differs from its {text_field}")
    return problems


# --- every display renders from its record, and every record is displayed ---

def display_problems(paper: str, rows: dict[str, dict]) -> list[str]:
    r"""Each display of the paper is `\display{key}`, which sets its record's rendering, so a display renders from its
    record by construction: every key it names is a record, and every record is displayed once, a prediction within
    the display its record names. A paper that carries no
    display yet, before the paper is built from its export, has nothing to check."""
    shown = Counter(DISPLAY.findall(paper))
    if not shown:
        return []
    problems = [f"a display of {key}, which is no record" for key in sorted(set(shown) - set(rows))]
    for key, row in rows.items():  # a prediction is shown in the display of the theorem it rests on
        if row.get("display") and key not in shown:
            shown[key] = shown[row["display"]]
    problems += [f"{key}: displayed {shown[key]} times" for key in rows if shown[key] != 1]
    return problems


# --- every theorem names where its proof is printed ---

def printed_problems(claims: dict[str, dict]) -> list[str]:
    """A theorem names under its source's `printed` the part of the paper that prints its proof in full: the section
    that displays it, for a proof in the body, or an appendix; no other row names one."""
    problems = []
    for key, row in claims.items():
        where = (row.get("source") or {}).get("printed")
        if key.startswith("theorem."):
            if not where:
                problems.append(f"{key}: a theorem that names no part printing its proof")
            elif where != row.get("section") and not str(where).startswith("Appendix "):
                problems.append(f"{key}: printed in {where}, neither its own section {row.get('section')} nor an appendix")
        elif where:
            problems.append(f"{key}: names a printed proof, which only a theorem has")
    return problems


# --- every filed claim carries its source ---

def filed_problems(claims: dict[str, dict]) -> list[str]:
    """A filed claim names, under its source's `read_from`, each work it is taken from and where in that work the filed
    words are."""
    problems = []
    for key, row in claims.items():
        if not key.startswith(FILED):
            continue
        read_from = (row.get("source") or {}).get("read_from") or []
        if not read_from:
            problems.append(f"{key}: a filed claim with no source")
        for entry in read_from:
            if not str(entry.get("work", "")).strip() or not str(entry.get("where", "")).strip():
                problems.append(f"{key}: a source that names no work or no place in it: {entry}")
    return problems


# --- no orphan vocabulary ---

def _masked(form: str, keys: set[str]) -> str:
    """The form's literal text, its tokens and the record keys it cites blanked, so neither comes across as a word."""
    text = lab.TOKEN.sub(lambda m: " " * len(m.group(0)), form)
    for key in sorted(keys, key=len, reverse=True):
        text = re.sub(r"(?<![\w.])" + re.escape(key) + r"(?![\w.])", lambda m: " " * len(m.group(0)), text)
    return text


def surface_pattern(labels: dict[str, lab.Label]) -> re.Pattern:
    """Every spelling of every row, longest first, as a whole word, case ignored."""
    spellings = sorted({text for label in labels.values() for text, _ in label.surfaces()}, key=len, reverse=True)
    return re.compile(r"(?<![\w\-])(" + "|".join(re.escape(s) for s in spellings) + r")(?![\w\-])", re.I)


def vocabulary_problems(rows: dict[str, dict], labels: dict[str, lab.Label]) -> list[str]:
    """Every word a display defines, marked in italics as the Draft marks a defined word, is one token, so it is a row
    of the table; and no spelling of a row stands in a form outside a token, except each occurrence the record lists
    under `ordinary` as the word in its ordinary sense."""
    pattern, keys = surface_pattern(labels), set(rows)
    problems = []
    for key, row in rows.items():
        plain: Counter = Counter()
        for _, form_field in FIELDS:
            form = row.get(form_field)
            if not form:
                continue
            for span in ITALIC.findall(form):
                if not lab.TOKEN.fullmatch(span):
                    problems.append(f"{key}.{form_field}: the defined word *{span}* is not one token")
            plain.update(m.group(1) for m in pattern.finditer(_masked(form, keys)))
        listed = Counter(str(entry.get("word")) for entry in row.get("ordinary") or [])
        for word in sorted(set(plain) | set(listed)):
            if plain[word] != listed[word]:
                problems.append(f"{key}: {word!r} stands plain {plain[word]} times and is listed as ordinary "
                                f"{listed[word]} times")
        problems += [f"{key}: an ordinary occurrence with no why: {entry.get('word')}" for entry in row.get("ordinary") or []
                     if not str(entry.get("why", "")).strip()]
    return problems


# --- the relabeling test: theorem.invariance.orbit and theorem.invariance.relations run as code ---

Document = Callable[[dict], list[list[tuple[str, str | None]]]]  # a generated document as rendered pieces, by table
RELATIONS = ("level", "theory", "draft", "defined_by", "structure")  # what the table states of its rows, beside words


def relabeling_problems(rows: dict[str, dict], labels: dict[str, lab.Label], documents: dict[str, Document],
                        moved: dict[str, lab.Label] | None = None) -> list[str]:
    """Render every form and every generated document under the table and under a permutation of it that moves every
    word, and require the two to differ exactly where tokens stand: the literal text alike, every token's rendering
    changed, and no literal piece carrying a spelling of the table, which would be content hiding in a word.

    The rows are the candidates and the words the description of them. theorem.invariance.orbit: the table and its
    permutation are relabelings of each other exactly when their kernels on the rows agree, so the test computes both
    kernels and the bijection β between the words. theorem.invariance.relations: β carries a relation on the words
    onto its image exactly when the relation pulls back to the same relation on the rows, so the test pulls back each
    relation the table states on its rows (level, theory, draft, where defined) under both tables."""
    moved = lab.permuted(labels) if moved is None else moved
    problems = []
    before = {key: label.word for key, label in labels.items()}
    after = {key: moved[key].word for key in labels}
    kernel = lambda words: {(a, b) for a in words for b in words if words[a] == words[b]}
    if kernel(before) != kernel(after):
        problems.append("the permuted table merges or splits rows, so it is no relabeling (theorem.invariance.orbit)")
    beta = {before[key]: after[key] for key in labels}
    if any(after[key] != beta[before[key]] for key in labels):
        problems.append("no bijection β carries the table's words to the permuted table's")
    for name in RELATIONS:
        on_words = {(before[key], getattr(labels[key], name)) for key in labels}
        on_moved = {(after[key], getattr(moved[key], name)) for key in labels}
        pulled = {(key, value) for word, value in on_words for key in labels if before[key] == word}
        pulled_moved = {(key, value) for word, value in on_moved for key in labels if after[key] == word}
        carried = {(beta.get(word), value) for word, value in on_words}
        if pulled != pulled_moved or carried != on_moved:
            problems.append(f"the relation {name} pulls back differently under the permuted table, so β does not "
                            "carry it (theorem.invariance.relations)")
    fixed = [key for key in labels if before[key] == after[key]]
    if fixed:
        problems.append(f"the permutation leaves words in place: {fixed}")
    pieces = {f"{key}.{form_field}": [lab.segments(row[form_field], labels, strict=False)]
              for key, row in rows.items() for _, form_field in FIELDS if row.get(form_field)}
    permuted = {f"{key}.{form_field}": [lab.segments(row[form_field], moved, strict=False)]
                for key, row in rows.items() for _, form_field in FIELDS if row.get(form_field)}
    for name, build in documents.items():
        pieces[name], permuted[name] = build(labels), build(moved)
    pattern, keys = surface_pattern(labels), set(rows)
    for name in pieces:
        for one, other in zip(pieces[name], permuted[name], strict=True):
            if len(one) != len(other):
                problems.append(f"{name}: the permuted rendering has another shape")
                continue
            for (text, key), (moved_text, moved_key) in zip(one, other):
                if key != moved_key or (key is None and text != moved_text):
                    problems.append(f"{name}: text outside the tokens changed under the permutation: {text!r}")
                elif key is not None and text == moved_text:
                    problems.append(f"{name}: the token for {key} renders alike under the permutation")
        # a document set from the records' forms keeps their literal words, which the vocabulary check holds
        if name not in rows and not any(name.startswith(k + ".") for k in rows) \
                and not getattr(documents[name], "forms", False):
            literal = " ".join(text for segs in pieces[name] for text, key in segs if key is None)
            found = sorted({m.group(1) for m in pattern.finditer(_masked(literal, keys))})
            if found:
                problems.append(f"{name}: label words typed outside a token: {found}")
    return problems


# --- the admitted class consumes only disclosed claims ---

def admitted_problems(claims: dict[str, dict], theories: dict[str, dict]) -> list[str]:
    """For each theory the paper discloses, the definitions stating its admitted class and the claims derived in it are
    rows of the registry; every claim they rest on, through any chain of uses, is a row; and every chain ends at a
    definition or a filed premise, so nothing undisclosed does work. Every row belongs to exactly one theory."""
    problems, owner = [], Counter()
    for name, theory in theories.items():
        stated = list(theory.get("admitted_class") or [])
        derived = list(theory.get("claims") or [])
        if not stated:
            problems.append(f"{name}: no definition states its admitted class")
        problems += [f"{name}: its admitted class is stated by {k}, which is no definition" for k in stated
                     if not k.startswith(DEFINITION)]
        owner.update(stated + derived)
        frontier, seen = stated + derived, set()
        while frontier:
            key = frontier.pop()
            if key in seen:
                continue
            seen.add(key)
            if key not in claims:
                problems.append(f"{name}: rests on {key}, which is no row of the registry")
                continue
            consumed = sources.uses(claims[key])
            if not consumed and not key.startswith((DEFINITION, FILED)):
                problems.append(f"{name}: a chain of uses ends at {key}, which is neither a definition nor a filed premise")
            frontier += consumed
    problems += [f"{key}: belongs to no disclosed theory" for key in claims if owner[key] == 0]
    problems += [f"{key}: belongs to {owner[key]} theories" for key in claims if owner[key] > 1]
    return problems


# --- the record: grade, consumes and source, as the disclosure's specification has them ---

def _lean_files(row: dict) -> list[str]:
    files = []
    for ref in row.get("evidence") or []:
        if str(ref).startswith("lean:"):
            path = str(ref)[len("lean:"):].partition("::")[0]
            if path not in files:
                files.append(path)
    return files


def record_problems(claims: dict[str, dict], predictions: dict[str, dict]) -> list[str]:
    """Every claim states its grade, one of term, identity, theorem, filed and fitted, the first word of its key; lists
    the claims it consumes; and says under source where it comes from, by its grade: a definition where it is
    stipulated and an identity where it is unfolded, each its own section; a theorem where its proof is printed; an
    identity or a theorem its proof files, exactly the files its Lean evidence names; a filed claim the works it is
    taken from; a fitted one its family and its record. A prediction names the display it is shown in, a claim it
    rests on."""
    problems = []
    for key, row in claims.items():
        grade = row.get("grade")
        if grade not in GRADES:
            problems.append(f"{key}: grade {grade!r} is not one of {', '.join(GRADES)}")
            continue
        if key.split(".", 1)[0] != grade:
            problems.append(f"{key}: grade {grade}, but its key's first word is {key.split('.', 1)[0]}")
        if not isinstance(row.get(paths.NAMES["uses"]), list):
            problems.append(f"{key}: no list of the claims it {paths.NAMES['uses']}")
        source = row.get("source")
        if not isinstance(source, dict) or not source:
            problems.append(f"{key}: no source")
            continue
        if set(source) - SOURCES[grade]:
            problems.append(f"{key}: a {grade}'s source names {sorted(set(source) - SOURCES[grade])}")
        for field in sorted(SOURCES[grade] - set(source)):
            problems.append(f"{key}: a {grade}'s source names no {field}")
        for field in ("stipulated", "unfolded"):
            if field in source and source[field] != row.get("section"):
                problems.append(f"{key}: {field} in {source[field]}, not its own section {row.get('section')}")
        if "lean" in SOURCES[grade] and list(source.get("lean") or []) != _lean_files(row):
            problems.append(f"{key}: its proof files {source.get('lean')} are not the files its Lean evidence names")
        if grade == "fitted":
            problems += [f"{key}: a fitted claim names no {field}" for field in ("family", "record")
                         if not str(source.get(field, "")).strip()]
    for key, row in predictions.items():
        if row.get("display") not in sources.uses(row):
            problems.append(f"{key}: shown in the display of {row.get('display')}, which is no claim it rests on")
    return problems


# --- each theory's kernel and the relations over its classes ---

TEXTS = {"objects": ("carrier", "name"), "quantities": ("symbol", "measures", "fillable"), "told_apart": ("form",),
         "relations": ("name", "form"), "constraints": ("form",)}


SINGLE = {"candidates": ("form",), "core": ("words", "read_from")}  # the kernel's parts that are one entry each


def kernel_forms(kernels: dict) -> list[tuple[str, str]]:
    """Every text of the kernels, each a form, with where it stands."""
    out = []
    for theory, kernel in kernels.items():
        for part, fields in TEXTS.items():
            for i, entry in enumerate(kernel.get(part) or []):
                out += [(f"{theory}.{part}[{i}].{f}", str(entry[f])) for f in fields if entry.get(f)]
        for part, fields in SINGLE.items():
            entry = kernel.get(part) or {}
            out += [(f"{theory}.{part}.{f}", str(entry[f])) for f in fields if entry.get(f)]
    return out


def kernel_problems(kernels: dict, theories: dict, labels: dict[str, lab.Label]) -> list[str]:
    """Each disclosed theory has a kernel and each kernel a theory; every entry is taken from a definition of that
    theory's admitted class; an object is a row of the labels table or has a name; every label named is a row; each
    relation relates objects of its kernel; and every text is a form whose tokens resolve."""
    problems = [f"{name}: a disclosed theory with no kernel" for name in theories if name not in kernels]
    problems += [f"{name}: a kernel of no disclosed theory" for name in kernels if name not in theories]
    for name, kernel in kernels.items():
        stated = set((theories.get(name) or {}).get("admitted_class") or [])
        objects = {entry.get("key") for entry in kernel.get("objects") or []}
        if not kernel.get("objects") or not kernel.get("told_apart"):
            problems.append(f"{name}: a kernel needs its objects and the pairs it tells apart")
        for part in TEXTS:
            for i, entry in enumerate(kernel.get(part) or []):
                where = f"{name}.{part}[{i}]"
                if entry.get("defined_by") not in stated:
                    problems.append(f"{where}: taken from {entry.get('defined_by')}, no definition of {name}'s admitted class")
                if entry.get("label") is not None and entry["label"] not in labels:
                    problems.append(f"{where}: labelled {entry['label']}, no row of the labels table")
                if part == "objects" and entry.get("key") not in labels and not entry.get("name"):
                    problems.append(f"{where}: {entry.get('key')} is no row of the labels table and has no name")
                if part == "relations":
                    problems += [f"{where}: relates {o}, no object of the kernel" for o in entry.get("relates") or []
                                 if o not in objects]
    for where, form in kernel_forms(kernels):
        try:
            lab.render(form, labels)
        except KeyError as missing:
            problems.append(f"{where}: {missing.args[0]}")
    return problems


def span_problems(kernels: dict, claims: dict[str, dict], labels: dict[str, lab.Label]) -> list[str]:
    """Each kernel entry that is a display's own words, a theory's candidates and each of its constraints, renders to
    words that stand in the statement of the display it names, word for word; a constraint names a row of the labels
    table and the construction exhibiting its rejection; and a core object is one of the kernel's objects."""
    problems = []
    for name, kernel in kernels.items():
        spans = [("candidates", kernel["candidates"])] if kernel.get("candidates") else []
        spans += [(f"constraints[{i}]", entry) for i, entry in enumerate(kernel.get("constraints") or [])]
        for where, entry in spans:
            statement = (claims.get(entry.get("defined_by")) or {}).get("statement", "")
            try:
                words = lab.render(str(entry.get("form", "")), labels)
            except KeyError as missing:
                problems.append(f"{name}.{where}: {missing.args[0]}")
                continue
            if not words or words not in statement:
                problems.append(f"{name}.{where}: its words are not in the statement of {entry.get('defined_by')}")
        for i, entry in enumerate(kernel.get("constraints") or []):
            if entry.get("label") not in labels or not str(entry.get("rejection", "")).strip():
                problems.append(f"{name}.constraints[{i}]: names no row of the labels table or no rejection")
        core = kernel.get("core")
        if core and core.get("object") not in {e.get("key") for e in kernel.get("objects") or []}:
            problems.append(f"{name}.core: {core.get('object')} is no object of the kernel")
        if core and not str(core.get("read_from", "")).strip():
            problems.append(f"{name}.core: taken from no source")
    return problems


def kernel_pieces(table: dict, entries: dict | None = None) -> list[list[tuple[str, str | None]]]:
    """The kernels' texts as rendered pieces under a labels table, for the relabeling test."""
    entries = kernels() if entries is None else entries
    return [lab.segments(form, table, strict=False) for _, form in kernel_forms(entries)]


# --- the graph's version and its ledger ---

def digest(claims: dict[str, dict], predictions: dict[str, dict]) -> str:
    """The graph's digest: every record's key, grade, statement and the keys it consumes, in the registries' order."""
    rows = [[key, row.get("grade", "prediction" if key in predictions else None), row.get("statement"),
             sources.uses(row)] for key, row in {**claims, **predictions}.items()]
    return hashlib.sha256(json.dumps(rows, ensure_ascii=False, separators=(",", ":")).encode("utf-8")).hexdigest()


def ledger_problems(entry: dict, claims: dict[str, dict], predictions: dict[str, dict]) -> list[str]:
    """The ledger names the graph's version and the digest of its records at that version, which the records still
    give, so no record changes without the version raised; and every superseded record is kept with its key, the
    version it held until, its date, its statement and why."""
    problems = []
    version = entry.get("version")
    if not isinstance(version, int) or version < 1:
        problems.append(f"the graph's version {version!r} is not a whole number from 1")
        version = 0
    found = digest(claims, predictions)
    if entry.get("digest") != found:
        problems.append(f"the records changed since version {version}: raise the version, enter each superseded "
                        f"record in the ledger, and record the digest {found}")
    for i, old in enumerate(entry.get("superseded") or []):
        missing = [f for f in ("key", "until", "date", "statement", "why") if not str(old.get(f, "")).strip()]
        if missing:
            problems.append(f"superseded[{i}]: names no {', '.join(missing)}")
        elif not isinstance(old["until"], int) or not 1 <= old["until"] < max(version, 1):
            problems.append(f"superseded[{i}] ({old['key']}): held until version {old['until']}, not one before {version}")
    return problems


# --- every consumption edge resolves, and the chain is acyclic ---

def edge_problems(claims: dict[str, dict], predictions: dict[str, dict]) -> list[str]:
    """Every key a record consumes is a claim (a prediction rests on claims and no claim on a prediction), and the
    claims' chain of consumption has no cycle."""
    problems = [f"{key}: consumes {used}, which is no claim" for key, row in {**claims, **predictions}.items()
                for used in sources.uses(row) if used not in claims]
    state: dict[str, int] = {}

    def visit(key: str, path: list[str]) -> None:
        state[key] = 1
        for used in sources.uses(claims.get(key, {})):
            if used not in claims:
                continue
            if state.get(used) == 1:
                cycle = path[path.index(used):] + [used] if used in path else [key, used]
                problems.append("a cycle: " + " → ".join(cycle))
            elif not state.get(used):
                visit(used, path + [used])
        state[key] = 2

    for key in claims:
        if not state.get(key):
            visit(key, [key])
    return problems


# --- a theorem or identity derives or is flagged open ---

def derivation_problems(claims: dict[str, dict]) -> list[str]:
    """Every claim that is neither a definition, a filed premise nor a fitted claim derives, checked with its evidence
    named, or is flagged open: nothing is carried silently."""
    problems = []
    for key, row in claims.items():
        if key.split(".", 1)[0] not in ("identity", "theorem"):
            continue
        if row.get("status") == "checked" and not row.get("evidence"):
            problems.append(f"{key}: checked, with no evidence named")
        elif row.get("status") not in ("checked", "open"):
            problems.append(f"{key}: status {row.get('status')!r}, neither derived and checked nor flagged open")
    return problems


# --- the disclosures: the format's checks, run on each document `ct.disclosure` renders ---

DISPLAYED = re.compile(r"^#### `([^`]+)`", re.M)  # a display's heading, its key
PREDICTED = re.compile(r"^Prediction `([^`]+)`", re.M)  # a prediction within the display of its theorem
CODE = re.compile(r"`[^`]*`")


def displayed_in(text: str) -> list[str]:
    """The keys a document displays, in its order: each display's, and each prediction's within it."""
    found = [(m.start(), m.group(1)) for m in DISPLAYED.finditer(text)]
    found += [(m.start(), m.group(1)) for m in PREDICTED.finditer(text)]
    return [key for _, key in sorted(found)]


def document_sections(text: str, headings: dict[str, str]) -> dict[str, str]:
    """Each field's section of a document, found by its heading as the labels table renders it: the lines after the
    heading up to the next heading of a field or an artifact."""
    by_heading = {f"### {words}": name for name, words in headings.items()}
    sections, current = {}, None
    for line in text.splitlines():
        if line.startswith("### ") or line.startswith("## "):
            current = by_heading.get(line)
            if current is not None:
                sections[current] = ""
            continue
        if current is not None:
            sections[current] += line + "\n"
    return sections


def _theory_records(theory: dict, predictions: dict) -> list[str]:
    keys = [*(theory.get("admitted_class") or []), *(theory.get("claims") or [])]
    return keys + [p for p, row in predictions.items() if row.get("display") in keys]


def document_display_problems(docs: dict, claims: dict, predictions: dict, theories: dict) -> list[str]:
    """Every display of each document resolves to a record, and every record of its theory, a prediction within the
    display of the theorem it rests on, is displayed in it exactly once and no other record is."""
    problems, records = [], {**claims, **predictions}
    for path, doc in docs.items():
        shown = Counter(displayed_in(doc.text()))
        problems += [f"{path}: a display of {key}, which is no record" for key in sorted(set(shown) - set(records))]
        expected = _theory_records(theories.get(doc.theory) or {}, predictions)
        problems += [f"{path}: {key} displayed {shown[key]} times" for key in expected if shown[key] != 1]
        problems += [f"{path}: {key} displayed, a record of another theory" for key in sorted(set(shown) & set(records))
                     if key not in expected]
    return problems


def document_edge_problems(docs: dict, claims: dict, predictions: dict) -> list[str]:
    """Every edge of a displayed record resolves to a record some document displays, and the chain over the
    documents' records is acyclic."""
    records = {**claims, **predictions}
    shown = {key for doc in docs.values() for key in displayed_in(doc.text())}
    problems = [f"{path}: {key} consumes {used}, which no document displays" for path, doc in docs.items()
                for key in displayed_in(doc.text()) for used in sources.uses(records.get(key, {})) if used not in shown]
    problems += edge_problems({k: v for k, v in claims.items() if k in shown},
                              {k: v for k, v in predictions.items() if k in shown})
    return problems


def document_standing_problems(docs: dict, claims: dict, headings: dict[str, str]) -> list[str]:
    """In each document, every filed record carries its works under the filings, every fitted record its family and
    its record under the fits, and every theorem and identity that is not checked, its evidence named, is listed open
    under the gaps: nothing is carried silently."""
    problems = []
    for path, doc in docs.items():
        sections = document_sections(doc.text(), headings)
        for key in displayed_in(doc.text()):
            row = claims.get(key)
            if row is None:
                continue
            grade = key.split(".", 1)[0]
            if grade == "filed":
                filings = sections.get("filings", "")
                works = [str(e.get("work", "")) for e in (row.get("source") or {}).get("read_from") or []]
                if f"`{key}`" not in filings or not works or any(w not in filings for w in works):
                    problems.append(f"{path}: the filed {key} without its works under the filings")
            elif grade == "fitted":
                fits, source = sections.get("fits", ""), row.get("source") or {}
                if f"`{key}`" not in fits or any(not source.get(f) or str(source[f]) not in fits
                                                 for f in ("family", "record")):
                    problems.append(f"{path}: the fitted {key} without its family and record under the fits")
            elif grade in ("theorem", "identity"):
                if not (row.get("status") == "checked" and row.get("evidence")) \
                        and f"`{key}`: open" not in sections.get("gaps", ""):
                    problems.append(f"{path}: {key} neither checked with its evidence nor listed open under the gaps")
    return problems


def document_vocabulary_problems(docs: dict, labels: dict[str, lab.Label], keys: set[str]) -> list[str]:
    """The words each document's renderer adds carry no spelling of the labels table outside a token, so a renaming
    moves every technical word of the document; code between backticks and the record keys are masked."""
    pattern, problems = surface_pattern(labels), []
    for path, doc in docs.items():
        found = set()
        for pieces in doc.own():
            for text, key in pieces:
                if key is None:
                    masked = _masked(CODE.sub(lambda m: " " * len(m.group(0)), text), keys)
                    found |= {m.group(1) for m in pattern.finditer(masked)}
        if found:
            problems.append(f"{path}: label words typed outside a token: {sorted(found)}")
    return problems


def document_admitted_problems(docs: dict, claims: dict, theories: dict) -> list[str]:
    """Each theory's admitted class consumes only disclosed records: every record its definitions rest on, through any
    chain of uses, is displayed in one of the documents, so nothing undisclosed does work."""
    shown = {key for doc in docs.values() for key in displayed_in(doc.text())}
    problems = []
    for name, theory in theories.items():
        frontier, seen = list(theory.get("admitted_class") or []), set()
        while frontier:
            key = frontier.pop()
            if key in seen:
                continue
            seen.add(key)
            if key not in shown:
                problems.append(f"{name}: its admitted class rests on {key}, which no document displays")
            frontier += sources.uses(claims.get(key, {}))
    return problems


def document_order_problems(docs: dict, records: dict) -> list[str]:
    """In each document, the graph's depth order: no display comes before a record of the same document that it
    consumes."""
    problems = []
    for path, doc in docs.items():
        order = displayed_in(doc.text())
        for i, key in enumerate(order):
            problems += [f"{path}: {key} displayed before {used}, which it consumes" for used in
                         sources.uses(records.get(key, {})) if used in order[i + 1:]]
    return problems


def document_field_problems(docs: dict, theories: dict, fields: dict[str, tuple], headings: dict[str, str],
                            ways: tuple) -> list[str]:
    """Each document carries every field of each artifact its theory owes, under its heading, and each field stands
    one of the ways the format allows: stated, computed, received, flagged open in its section, or stated to have no
    entries."""
    problems = []
    for path, doc in docs.items():
        artifacts = (theories.get(doc.theory) or {}).get("artifacts") or []
        if not artifacts:
            problems.append(f"{path}: its theory names no artifact")
        sections = document_sections(doc.text(), headings)
        for artifact in artifacts:
            for name in fields.get(artifact, ()):
                way = doc.fields.get(name)
                if name not in sections:
                    problems.append(f"{path}: no field {name}")
                elif way not in ways:
                    problems.append(f"{path}: the field {name} is neither stated, computed, received nor flagged open")
                elif way == "open" and "Flagged open: " not in sections[name]:
                    problems.append(f"{path}: the field {name} is open with no flag")
    return problems
