"""Builds the paper's generated tables from its records, and lists the generated documents that carry forms, so the
relabeling test renders each under a permuted labels table.

The table of displays and their keys, Appendix B's: every display under its key, in the order the paper displays it, with its
label, its section and where an objection to it lands. A key's first word is its standing, so the table carries no
column for it. The label is a theorem's title, or for a definition the words it defines, which are the tokens its form
marks in italics, each rendered in the form the display uses; a dash marks a display with neither. An objection lands
at a definition's adequacy, an identity's terms, a filed claim's record and a theorem's proof, where the paper prints
it, with its falsifier beside it where a prediction rests on the theorem.

The tables of received words render their records in `tables/` as they are, never reworded: Table 1, the gallery
(`gallery.yaml`), under the paper's caption, and its ledger column with the records each outcome rests on; Table 2,
the three literatures (`literatures.yaml`), under its caption, and each instance with the works cited for it; the
literature-differencing table (`differencing.yaml`) whole, the entries it marks, and its rows by the section where each
renders. Every citation is the author-year key the paper cites the work under.

The crossing-rate table of Appendix A's three-point course renders the values `ct.values` computes over the lattice,
under a caption and column labels written as forms of the labels table, so the relabeling test renders it too.
"""
from __future__ import annotations

import re

import yaml

from repokit import paths, sources
from repokit.tables import Sym, Table

from ct import labels as lab
from ct import notation
from ct import validator
from ct import values as values_module

DASH = "—"
WIDE = r">{\raggedright\arraybackslash}p"
DEFINED = re.compile(r"\*(⟦[^*]+⟧)\*")
GALLERY = ("theory", "candidates", "constraint", "carrier", "ledger")  # Table 1's cells, in its columns' order
MARKED = re.compile(r'"([^"]*)"|\*\*([^*]+)\*\*')  # a straight-quoted span, or a bold one
MARKS = {"quote": (Sym('"', "``"), Sym('"', "''")), "bold": (Sym("**", r"\textbf{"), Sym("**", "}"))}


def received(text: str) -> tuple:
    """Received words as a cell, unchanged: each straight-quoted span keeps its marks in text and takes TeX's opening
    and closing quotes, and each bold one its Markdown marks in text and TeX's bold face, its words escaped as any text
    is."""
    parts, at = [], 0
    for match in MARKED.finditer(text):
        opening, closing = MARKS["quote" if match.group(1) is not None else "bold"]
        words = match.group(1) if match.group(1) is not None else match.group(2)
        parts += [text[at:match.start()], opening, words, closing]
        at = match.end()
    parts.append(text[at:])
    return tuple(part for part in parts if part != "")


def ragged(fraction: str) -> str:
    """A ragged-right paragraph column of the given fraction of the line's width."""
    return WIDE + "{" + fraction + r"\linewidth}"


def records(name: str) -> dict:
    """A table's records, `tables/<name>.yaml`: the received words it renders, held once."""
    with open(paths.TABLES / f"{name}.yaml", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def _label_pieces(key: str, row: dict, table: dict) -> list[tuple[str, str | None]]:
    """A display's label as rendered pieces: a definition's defined words, comma-joined, else its title, else a dash."""
    if key.startswith(validator.DEFINITION):
        pieces = []
        for i, token in enumerate(DEFINED.findall(row["form"])):
            pieces += ([(", ", None)] if i else []) + lab.segments(token.replace("⟦^", "⟦"), table, strict=False)
        return pieces or [(DASH, None)]
    if row.get("label_form"):
        return lab.segments(row["label_form"], table, strict=False)
    return [(DASH, None)]


def contested(key: str, row: dict, predictions: dict) -> str:
    """Where an objection to the display lands, by its standing."""
    if key.startswith(validator.DEFINITION):
        return "its adequacy"
    if key.startswith(validator.FILED):
        return "its record"
    if key.startswith("identity."):
        return "its terms"
    staked = any(key in sources.uses(entry) for entry in predictions.values())
    return f"its proof, {row['source']['printed']}" + ("; its falsifier" if staked else "")


def displays_pieces(table: dict, claims: dict | None = None, predictions: dict | None = None) -> list[list]:
    """The table of displays' cells as rendered pieces, row by row: key, label, section, where an objection lands, each
    section by the number the built paper prints for it."""
    claims = sources.claims() if claims is None else claims
    predictions = sources.predictions() if predictions is None else predictions
    numbers, cells = paper_sections(), []
    for key, row in claims.items():
        cells += [[(key, None)], _label_pieces(key, row, table), [(printed(row["section"], numbers), None)],
                  [(printed(contested(key, row, predictions), numbers), None)]]
    return cells


def displays_table(table: dict | None = None) -> Table:
    """The table of the paper's displays and their keys, rendered under the labels table, its two paragraph columns
    fractions of the line's width so it fits the text width the class sets."""
    table = lab.table() if table is None else table
    cells = displays_pieces(table)
    text = ["".join(piece for piece, _ in cell) for cell in cells]
    rows = tuple(tuple(text[i:i + 4]) for i in range(0, len(text), 4))
    return Table(name="displays", columns=("Key", "Label", "Section", "Contested at"),
                 align=("l", ragged("0.25"), "l", ragged("0.21")), rows=rows)


# --- the displays: each record set as the paper sets it, by \display{key} ---

PLACE = "Zqtok"  # a token's stand-in while a form is set as LaTeX: letters, so the setting takes it as a word
# A key cited in prose breaks across lines only after one of its dots, each of its words boxed so none is hyphenated,
# so a broken key still comes across as the key.
DISPLAY_MACROS = r"""\makeatletter
\providecommand{\display}[1]{\par\medskip\noindent\phantomsection\label{display:#1}\@nameuse{ct@display@#1}\par\medskip}
\makeatother
\ExplSyntaxOn
\cs_new_protected:Npn \ct_breakable:n #1
  {
    \seq_set_split:Nnn \l_tmpa_seq { . } {#1}
    \seq_set_map:NNn \l_tmpa_seq \l_tmpa_seq { \mbox {##1} }
    \seq_use:Nn \l_tmpa_seq { . \allowbreak }
  }
\cs_set_eq:NN \ctbreakable \ct_breakable:n
\ExplSyntaxOff
\providecommand{\claimref}[1]{\hyperref[display:#1]{\ctbreakable{#1}}}"""


def _place(i: int) -> str:
    return PLACE + "".join(chr(ord("a") + int(d)) for d in str(i))


def form_pieces(form: str, table: dict) -> list[tuple[str, str | None]]:
    """A form set as LaTeX, as rendered pieces: the LaTeX `ct.notation` sets around the tokens with None, each token's
    word with its key. Each token stands in as a word while the form is set, so the LaTeX around the tokens is the
    same under every labels table, and only the words change."""
    tokens = lab.tokens(form)
    words = [piece for piece in lab.segments(form, table, strict=False) if piece[1] is not None]
    text = form
    for i, token in reversed(list(enumerate(tokens))):
        text = text[:token.start] + _place(i) + text[token.end:]
    tex = notation.latex(text)
    pieces, last = [], 0
    for match in re.finditer(PLACE + "([a-j]+)", tex):
        index = int("".join(str(ord(c) - ord("a")) for c in match.group(1)))
        if match.start() > last:
            pieces.append((tex[last:match.start()], None))
        pieces.append((notation.text(words[index][0]), words[index][1]))
        last = match.end()
    if last < len(tex):
        pieces.append((tex[last:], None))
    return pieces


def display_pieces(key: str, row: dict, staked: list[dict], table: dict) -> list[tuple[str, str | None]]:
    """One display as the paper sets it, in rendered pieces: its key in bold, its title in italics where it has one,
    its statement, and the statement of each prediction shown within it, as the Draft prints them."""
    pieces = [(rf"\textbf{{{key}.}}", None)]
    if row.get("label_form"):
        pieces += [(r" \emph{", None), *form_pieces(row["label_form"], table), (".}", None)]
    for form in [row["form"], *(entry["form"] for entry in staked)]:
        pieces += [(" ", None), *form_pieces(form, table)]
    merged: list[tuple[str, str | None]] = []
    for text, owner in pieces:
        if merged and owner is None and merged[-1][1] is None:
            merged[-1] = (merged[-1][0] + text, None)
        else:
            merged.append((text, owner))
    return merged


def every_display_pieces(table: dict, claims: dict | None = None, predictions: dict | None = None) -> list[list]:
    """Every display of the paper in rendered pieces, in the records' order, each prediction within the display of
    the theorem its record names."""
    claims = sources.claims() if claims is None else claims
    predictions = sources.predictions() if predictions is None else predictions
    return [display_pieces(key, row, [p for p in predictions.values() if p.get("display") == key], table)
            for key, row in claims.items()]


every_display_pieces.forms = True  # rendered from the records' forms, whose literal words the vocabulary check holds


def displays_tex(table: dict | None = None) -> str:
    r"""The paper's displays as LaTeX: `\display{key}` sets the record's display, headed by its key and labelled so
    `\claimref{key}` links to it, and every display is set from its record here, never typed into the paper."""
    table = lab.table() if table is None else table
    claims = sources.claims()
    lines = [DISPLAY_MACROS, r"\makeatletter"]
    for key, pieces in zip(claims, every_display_pieces(table, claims)):
        lines.append(rf"\@namedef{{ct@display@{key}}}{{{''.join(text for text, _ in pieces)}}}")
    lines.append(r"\makeatother")
    return "\n".join(lines) + "\n"


def outputs() -> dict:
    """The text written beside the tables: the paper's displays, `paper/generated/displays.tex`."""
    return {paths.LATEX / "displays.tex": displays_tex()}


def resting_on(key: str, claims: dict) -> list[str]:
    """Every claim that rests on the given one through a chain of uses, in the registry's order."""
    found, frontier = set(), [key]
    while frontier:
        here = frontier.pop()
        for other, row in claims.items():
            if here in sources.uses(row) and other not in found:
                found.add(other)
                frontier.append(other)
    return [k for k in claims if k in found]


def finiteness_table(claims: dict | None = None) -> Table:
    """The audit of finiteness: each claim whose display or proof spends the finiteness of a set, where, and what rests
    on it; then each that states a finite set no step of its proof needs, where finiteness is assumed, not spent."""
    claims = sources.claims() if claims is None else claims
    rows = []
    for use in ("spent", "assumed"):
        for key, row in claims.items():
            entry = row.get("finiteness") or {}
            if entry.get("use") == use:
                rests = resting_on(key, claims)
                rows.append((key, use, entry["where"], ", ".join(rests) if rests else DASH))
    return Table(name="finiteness", columns=("Claim", "Finiteness", "Where", "What rests on it"),
                 align=("l", "l", WIDE + "{2.6in}", WIDE + "{2.2in}"), rows=tuple(rows))


def aboutness_table(claims: dict | None = None) -> Table:
    """The audit of aboutness taken as properness: term.proper, the paper's own claim, and every claim resting on it,
    each with how: by using term.proper itself, or through the claims named."""
    claims = sources.claims() if claims is None else claims
    reached = ["term.proper", *resting_on("term.proper", claims)]
    rows = []
    for key in reached:
        consumed = sources.uses(claims[key])
        how = ("the definition" if key == "term.proper" else "consumes term.proper" if "term.proper" in consumed
               else "through " + ", ".join(u for u in consumed if u in reached))
        rows.append((key, how))
    return Table(name="aboutness", columns=("Claim", "How it consumes properness"),
                 align=("l", WIDE + "{4.2in}"), rows=tuple(rows))


def _files(refs, prefix: str = "") -> str:
    """The files a list of evidence names, each once, in its order, as paths from the public tree's top."""
    found = []
    for ref in refs:
        path = str(ref)[len(prefix):].partition("::")[0] if str(ref).startswith(prefix) else None
        if path and path not in found:
            found.append(path)
    return ", ".join(found) if found else DASH


def declarations(evidence) -> str:
    """The declarations in Lean a list of evidence names, by file in the evidence's order, each file once with its
    declarations' names in their order, as the functions computing a formula are named: `proofs/lean/X.lean (a, b)`;
    a file named with no declaration stands alone."""
    files: dict[str, list[str]] = {}
    for ref in evidence:
        if str(ref).startswith("lean:"):
            path, _, name = str(ref)[len("lean:"):].partition("::")
            files.setdefault(path, [])
            if name and name not in files[path]:
                files[path].append(name)
    return "; ".join(f"{path} ({', '.join(names)})" if names else path for path, names in files.items()) or DASH


def disclosing(key: str, theories: dict) -> str:
    """The disclosure that displays a claim, `disclosure/<theory>.md`, by the theory `claims/theories.yaml` gives it."""
    owner = next((name for name, entry in theories.items()
                  if key in [*(entry.get("admitted_class") or []), *(entry.get("claims") or [])]), None)
    return f"disclosure/{owner}.md" if owner else DASH


def answers_table(claims: dict | None = None, theories: dict | None = None) -> Table:
    """Which file answers which claim: each record under its key, the part of the paper that states or proves it, the
    declarations in Lean that prove it, by file, the files of the exact checks that tested it, the functions that
    compute its display's formulas, by file, from the keys they carry (`repokit.equations`), and the disclosure that
    displays it; a claim proved smaller than its display says so; a filed claim names the works it is taken from. Each
    section is named by the number the built paper prints for it. Every record is in `claims/claims.yaml`."""
    from repokit import equations

    claims = sources.claims() if claims is None else claims
    theories = validator.theories() if theories is None else theories
    computing: dict[str, dict[str, list[str]]] = {}
    for entry in equations.functions():
        computing.setdefault(entry.label, {}).setdefault(entry.path, []).append(entry.function.rsplit(".", 1)[1])
    rows, numbers = [], paper_sections()
    for key, row in claims.items():
        source = row.get("source") or {}
        if "stipulated" in source:
            where = f"stipulated, {source['stipulated']}"
        elif "unfolded" in source:
            where = f"unfolded beside its display, {source['unfolded']}"
        elif "printed" in source and row.get("status") == "open":
            where = f"open: proved smaller than displayed, as its record says; its proof, {source['printed']}"
        elif "printed" in source:
            where = f"proved in full, {source['printed']}"
        elif "read_from" in source:
            where = "taken from " + "; ".join(entry["work"] for entry in source["read_from"])
        else:
            where = DASH
        evidence = row.get("evidence") or []
        computed = "; ".join(f"{path} ({', '.join(sorted(names))})"
                             for path, names in sorted(computing.get(key, {}).items())) or DASH
        rows.append((key, printed(where, numbers), declarations(evidence), _files(e for e in evidence if not str(e).startswith("lean:")),
                     computed, disclosing(key, theories)))
    return Table(name="answers", columns=("Claim", "In the paper", "Lean proof", "Exact checks", "Computed by",
                                          "Disclosure"),
                 align=("l", WIDE + "{1.2in}", WIDE + "{1.2in}", WIDE + "{1.3in}", WIDE + "{1.5in}", WIDE + "{1.1in}"),
                 rows=tuple(rows))


def gallery_table(gallery: dict | None = None) -> Table:
    """Table 1, the gallery: each theory's five cells as its record gives them, under the paper's caption."""
    gallery = records("gallery") if gallery is None else gallery
    rows = tuple(tuple(received(row[field]) for field in GALLERY) for row in gallery["rows"])
    return Table(name="gallery", columns=tuple(gallery["columns"]),
                 align=tuple(ragged(f) for f in ("0.14", "0.16", "0.18", "0.17", "0.17")), rows=rows,
                 caption=gallery["caption"])


def ledger_table(gallery: dict | None = None) -> Table:
    """The gallery's ledger column: each theory's outcome with the records it rests on, by their author-year keys."""
    gallery = records("gallery") if gallery is None else gallery
    columns = dict(zip(GALLERY, gallery["columns"]))
    rows = tuple((received(row["theory"]), received(row["ledger"]), "; ".join(row["resting_on"])) for row in gallery["rows"])
    return Table(name="ledger", columns=(columns["theory"], columns["ledger"], "Resting on"),
                 align=(ragged("0.22"), ragged("0.32"), ragged("0.34")), rows=rows)


def literatures_table(literatures: dict | None = None) -> Table:
    """Table 2, the three literatures: each field's proved instance and the step it fills, under the paper's caption."""
    literatures = records("literatures") if literatures is None else literatures
    rows = tuple((received(row["field"]), received(row["instance"]), received(row["step"])) for row in literatures["rows"])
    return Table(name="literatures", columns=tuple(literatures["columns"]),
                 align=(ragged("0.18"), ragged("0.42"), ragged("0.28")), rows=rows, caption=literatures["caption"])


def instances_table(literatures: dict | None = None) -> Table:
    """Table 2's instances: each field's instances, one a row, in the table's words, with the works cited for each."""
    literatures = records("literatures") if literatures is None else literatures
    rows = tuple((received(row["field"]), received(part["words"]), "; ".join(part["cited"]))
                 for row in literatures["rows"] for part in row["instances"])
    return Table(name="instances", columns=(literatures["columns"][0], "Instance", "Cited"),
                 align=(ragged("0.2"), ragged("0.46"), ragged("0.22")), rows=rows)


DIFFERENCING = (("claim", "row.claim"), ("contact", "row.contact"), ("difference", "row.difference"),
                ("status", "row.status"), ("use", "row.use"))  # each row's fields, under the names its table gives them
SECTION = re.compile(r"§\d+[a-z]?|\bgallery\b|\bscreening")
NAMED = {"gallery": "§1", "screening": "§7"}  # the paper's section 1 is the gallery, and its section 7 the screening
ENTRY_MARKS = ("owed", "done", "withdrawn")  # the marks the table gives its entries, in the order its line gives them


def heading(row: dict) -> str:
    """A differencing row's heading as its table writes it: the interlocutor, the search mark, and any note after; a
    withdrawn row's, the interlocutor and the date and reason it was withdrawn."""
    if row.get("withdrawn"):
        return f"{row['interlocutor']} (withdrawn {row['withdrawn']})"
    return f"{row['interlocutor']} [{row['mark']}]" + (f" — {row['note']}" if row.get("note") else "")


def sections(use: str) -> list[str]:
    """The sections of the paper a row's use names, each once, in the order the use names them: a section by its §,
    the gallery as §1, the screening block and what sits beside it as §7; a use of none names none."""
    found = []
    for match in SECTION.finditer(use):
        name = NAMED.get(match.group(0), match.group(0))
        if name not in found:
            found.append(name)
    return found


def _paper_order(section: str) -> tuple:
    """A section's place in the paper: by its number, then its letter."""
    found = re.fullmatch(r"§(\d+)([a-z]?)", section)
    return int(found.group(1)), found.group(2)


def _row_lines(row: dict) -> list[tuple]:
    """A differencing row as the lines of a table: its number and heading on the first, then each field and its text;
    a withdrawn row, its number and heading alone."""
    if row.get("withdrawn"):
        return [(str(row["number"]), received(heading(row)), "", "")]
    return [(str(row["number"]) if i == 0 else "", received(heading(row)) if i == 0 else "", name, received(row[field]))
            for i, (field, name) in enumerate(DIFFERENCING)]


def differencing_table(differencing: dict | None = None) -> Table:
    """The literature-differencing table whole: each row in its group, its heading and its five fields as received."""
    differencing = records("differencing") if differencing is None else differencing
    lines, group = [], None
    for row in differencing["rows"]:
        if lines:
            lines.append(None)
        for i, line in enumerate(_row_lines(row)):
            lines.append((row["group"] if i == 0 and row["group"] != group else "", *line))
        group = row["group"]
    return Table(name="differencing", columns=("Group", "Row", "Interlocutor", "Field", "Text"),
                 align=(ragged("0.1"), "l", ragged("0.16"), "l", ragged("0.44")), rows=tuple(lines))


def differencing_section_tables(differencing: dict | None = None) -> list[Table]:
    """One render per section of the paper the rows' uses name, each holding the rows that render there whole, in the
    table's order, so each can be placed where its answering theorem is taught; a withdrawn row has no use, and renders
    in none."""
    differencing = records("differencing") if differencing is None else differencing
    named = sorted({s for row in differencing["rows"] for s in sections(row.get("use", ""))}, key=_paper_order)
    out = []
    for section in named:
        lines = []
        for row in differencing["rows"]:
            if section in sections(row.get("use", "")):
                lines += ([None] if lines else []) + _row_lines(row)
        out.append(Table(name="differencing-" + section.replace("§", "s"), columns=("Row", "Interlocutor", "Field", "Text"),
                         align=("l", ragged("0.2"), "l", ragged("0.5")), rows=tuple(lines)))
    return out


def marks_table(differencing: dict | None = None) -> Table:
    """The entries the differencing table itself marks owed, done and withdrawn, as it marks them, and none under a
    mark it gives none."""
    differencing = records("differencing") if differencing is None else differencing
    rows = tuple((mark, received(entry)) for mark in ENTRY_MARKS for entry in differencing.get(mark) or ["none"])
    return Table(name="differencing-marks", columns=("Marked", "Entry"), align=("l", ragged("0.7")), rows=rows)


CROSSINGS_CAPTION = ("Each partition of the states of the ⟦course⟧ a, b, c, with its ⟦crossing:plural⟧ and its ⟦rate⟧, "
                     "the ⟦crossing:plural⟧ per step.")
CROSSINGS_COLUMNS = ("Partition", "⟦^crossing:plural⟧", "⟦^rate⟧")  # the column labels, as forms of the labels table


def partition_cell(p) -> Sym:
    """A partition of the course's states as the paper writes it, {a | bc}, in text and in TeX."""
    blocks = values_module.blocks(p)
    return Sym("{" + " | ".join(blocks) + "}", r"$\{" + r" \mid ".join(blocks) + r"\}$")


def _course_value(values: dict, p, quantity: str):
    return values[f"threePoint.{values_module.key(p)}.{quantity}"]


def crossings_pieces(table: dict, values: dict | None = None) -> list[list]:
    """The crossing-rate table's text as rendered pieces, cell by cell: its caption and column labels as forms of the
    labels table, then each partition with its crossings and its rate, which carry no label word."""
    values = sources.values() if values is None else values
    cells = [lab.segments(form, table, strict=False) for form in (CROSSINGS_CAPTION, *CROSSINGS_COLUMNS)]
    for p in values_module.course_partitions():
        cells += [[(partition_cell(p).text, None)], [(_course_value(values, p, "crossings").text(), None)],
                  [(_course_value(values, p, "rate").text(), None)]]
    return cells


def crossings_table(values: dict | None = None, table: dict | None = None) -> Table:
    """The crossing-rate table of Appendix A's three-point course: every partition of its states, from the head down,
    with the number of the course's steps that cross it and its rate, each a value computed over the lattice."""
    values = sources.values() if values is None else values
    table = lab.table() if table is None else table
    words = lambda form: lab.render(form, table, strict=False)
    rows = tuple((partition_cell(p), _course_value(values, p, "crossings"), _course_value(values, p, "rate"))
                 for p in values_module.course_partitions())
    return Table(name="crossings", columns=tuple(words(c) for c in CROSSINGS_COLUMNS), align=("l", "r", "r"),
                 rows=rows, caption=words(CROSSINGS_CAPTION))


# Each table and figure the paper sets, as its source sets it: the float, across one column or both, and the render it
# inputs from the public tree.
FLOAT = re.compile(r"\\begin\{((?:table|figure)\*?)\}.*?\\input\{\.\./([^}]+)\}.*?\\end\{\1\}", re.S)


def roman(number: int) -> str:
    """A number in upper-case Roman numerals, as the class prints a section's or a table's."""
    out = ""
    for value, letters in ((1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"), (50, "L"),
                           (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")):
        while number >= value:
            out, number = out + letters, number - value
    return out


def paper_names(source: str | None = None) -> dict[str, str]:
    """The name the built paper prints for each table and figure it sets, by the file its render is in, taken from the
    manuscript: the class counts tables and figures apart in the order the paper sets them, tables in Roman numerals
    and figures in Arabic, the appendices continuing the main text's count, so the third table set is Table III
    wherever it stands."""
    from repokit import latex

    text = latex.strip_comments(sources.paper() if source is None else source)
    counts, out = {"table": 0, "figure": 0}, {}
    for kind, file in FLOAT.findall(text):
        kind = kind.rstrip("*")
        counts[kind] += 1
        out[file] = f"{kind.capitalize()} {roman(counts[kind]) if kind == 'table' else counts[kind]}"
    return out


# Each body section as the manuscript sets it, its heading and the Draft's label, before the appendices begin.
HEADING = re.compile(r"\\section\{[^\n]*?\}\\label\{sec:([^}]+)\}")
PART = re.compile(r"§\d+[a-z]?")


def paper_sections(source: str | None = None) -> dict[str, str]:
    """The number the built paper prints for each body section, by the label the Draft gives it, taken from the
    manuscript: the class numbers the sections in Roman numerals in their order, so §0 prints as §I, §2a after §2 as
    §IV and §8 as §X, the map taken in here by every page that names a section."""
    from repokit import latex

    text = latex.strip_comments(sources.paper() if source is None else source)
    body = text[:m.start()] if (m := re.search(r"\\appendix\b", text)) else text
    return {f"§{label}": f"§{roman(i)}" for i, label in enumerate(HEADING.findall(body), 1)}


def printed(text: str, numbers: dict[str, str] | None = None) -> str:
    """The text with each section the records name by the Draft's label, §2a, given the number the built paper
    prints, §IV; an appendix, and a label the paper does not number, stand as they are."""
    numbers = paper_sections() if numbers is None else numbers
    return PART.sub(lambda m: numbers.get(m.group(0), m.group(0)), text)


EQUATIONS = "src/repokit/equations.py"  # the shared module that builds the table of equations, shown in the README
CLAIMS, VALUES = "claims/claims.yaml", "src/ct/values.py"


def built(values: dict) -> list[tuple]:
    """Each generator of `make generate`'s tables, with the tables it builds and what it takes in, in the order written."""
    return [(displays_table, [displays_table()], CLAIMS + ", labels/labels.yaml"),
            (finiteness_table, [finiteness_table()], CLAIMS), (aboutness_table, [aboutness_table()], CLAIMS),
            (answers_table, [answers_table()], CLAIMS + ", claims/theories.yaml"),
            (gallery_table, [gallery_table()], "tables/gallery.yaml"), (ledger_table, [ledger_table()], "tables/gallery.yaml"),
            (literatures_table, [literatures_table()], "tables/literatures.yaml"),
            (instances_table, [instances_table()], "tables/literatures.yaml"),
            (differencing_table, [differencing_table()], "tables/differencing.yaml"),
            (marks_table, [marks_table()], "tables/differencing.yaml"),
            (differencing_section_tables, differencing_section_tables(), "tables/differencing.yaml"),
            (crossings_table, [crossings_table(values)], VALUES + ", labels/labels.yaml")]


# the page each table is shown on, where its LaTeX is not written because the paper does not set it
PAGES = {"aboutness": "tables/audits.md", "finiteness": "tables/audits.md", "answers": "README.md",
         "equations": "README.md", "crossings": "tables/crossings.md", "differencing": "tables/differencing.md", "displays": "tables/displays.md",
         "gallery": "tables/gallery.md", "ledger": "tables/gallery.md", "literatures": "tables/literatures.md",
         "instances": "tables/literatures.md", "renders": "tables/renders.md"}


def rendered_at(name: str) -> str | None:
    """Where a table is rendered: its LaTeX, `tables/table-<name>.tex`, where the paper sets it and so the file is
    written; else the page that shows it; None for a table neither set nor shown."""
    from repokit import generate

    tex = f"tables/table-{name}.tex"
    return tex if generate.written(paths.ROOT / tex) else PAGES.get(name)


def renders_table(values: dict | None = None) -> Table:
    """Every render the public tree generates, each file with the paper's name for it where it has one, its generator
    and what the generator takes in, so the paper points here for both: the values, the tables, the table of equations,
    this list, the figures and the validator's report; a table the paper does not set is listed at the page that
    shows it."""
    from ct import figures

    values = sources.values() if values is None else values
    names = paper_names()
    here = "tables/__init__.py"
    rows = [("", "paper/generated/values.json, paper/generated/values.tex", f"{VALUES}, values", "the constructions in it")]
    for build, made, reads in built(values):
        rows += [(names.get(at, ""), at, f"{here}, {build.__name__}", reads)
                 for t in made if (at := rendered_at(t.name))]
    rows.append((names.get(rendered_at("equations"), ""), rendered_at("equations"), f"{EQUATIONS}, table",
                 "the keys the functions carry, proofs/checks/, tests/"))
    rows.append(("", rendered_at("renders"), f"{here}, renders_table", here + ", figures/__init__.py"))
    rows.append(("", "paper/generated/displays.tex", f"{here}, displays_tex",
                 CLAIMS + ", claims/predictions.yaml, labels/labels.yaml"))
    rows += [(names.get(f"figures/{file}", ""), f"figures/{file}", f"figures/__init__.py, {draw.__name__}", VALUES)
             for file, draw in figures.FIGURES.items()]
    from ct import disclosure

    rows += [("", path, "disclosure/__init__.py, build", "claims/, labels/labels.yaml, proofs/lean/")
             for path in disclosure.documents()]
    rows.append(("", "validator/report.md", "validator/__main__.py", "claims/, labels/, disclosure/ and the paper"))
    return Table(name="renders", columns=("In the paper", "File", "Generator", "Takes in"),
                 align=("l", ragged("0.3"), ragged("0.3"), ragged("0.24")), rows=tuple(rows))


def tables(results: dict, values: dict) -> list[Table]:
    """The tables `make generate` writes, built from the records and the values rather than from stored results."""
    return [t for _, made, _ in built(values) for t in made] + [renders_table(values)]


def documents() -> dict:
    """Each generated document that carries forms, as a function from a labels table to its rendered pieces: the
    tables' and the displays', and each theory's disclosure (`ct.disclosure`)."""
    from ct import disclosure

    return {paper_names().get("tables/table-displays.tex", "the table of displays"): displays_pieces,
            "the kernels": validator.kernel_pieces,
            "the crossing-rate table": crossings_pieces, "the displays": every_display_pieces,
            **disclosure.rendered()}
