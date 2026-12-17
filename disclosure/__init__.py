"""Renders the disclosure of each theory the paper discloses, one Markdown document per theory in `disclosure/`, named
by its key in `claims/theories.yaml`: its typing, its inference and, where the theory owes it, its formalism.

Every sentence of a theory in its document is rendered from the graph, never typed: a record's form
(`claims/claims.yaml`, `claims/predictions.yaml`) or a kernel entry's (`claims/kernels.yaml`), through the labels
table (`labels/labels.yaml`). The words this module adds name a field or cite a display by its key, and they are
forms too, their technical words tokens of the same table, so the relabeling test renders every document under a
permuted table and the validator holds these words free of any label word outside a token. A field the graph lacks
is computed here, exactly and on small sets, with its known-solution test in `tests/test_disclosures.py`; taken from the
registry entry that holds a received statement with its source; or flagged open, with what it would take, from the
theory's `open` in `claims/theories.yaml`.

Each document is a list of lines, each line a list of blocks, and each block a list of rendered pieces, as
`ct.labels.segments` gives them, with its origin: `own` for this module's words, `graph` for a form of the graph, and
`code` for a key, a path, a Lean name or a record's field quoted as it stands. `make generate` writes the documents
and `make check` compares them with the files, writing nothing.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from fractions import Fraction

from repokit import lean, paths, sources

from ct import labels as lab
from ct import tables, validator
from ct import values as V
from ct.lattice import census as C
from ct.lattice import reach as R

FOLDER = paths.ROOT / "disclosure"
TYPING = ("candidates", "kernel", "constraints", "claims", "content", "holds", "core")
INFERENCE = ("edges", "filings", "fits", "gaps", "between")
FORMALISM = ("homes", "proofs", "invariance", "soundness", "excluded", "open_items")
FIELDS = {"typing": TYPING, "inference": INFERENCE, "formalism": FORMALISM}  # each artifact's required fields
WAYS = ("stated", "computed", "read", "open", "none")  # how a field stands: in the graph, derived, received, a debt,
# or a field with no entries, stated as such
HEADINGS = {  # each field's heading, a form of the labels table
    "candidates": "⟦^candidate:plural⟧", "kernel": "Kernel", "constraints": "⟦^constraint:plural⟧",
    "claims": "Claims, graded", "content": "Content against coordinate",
    "holds": "⟦^hold:plural⟧ and ⟦tolerance:plural⟧", "core": "The core object, as mathematics",
    "edges": "Consumption edges", "filings": "Filings", "fits": "Fits", "gaps": "Gaps", "between": "The ⟦between⟧",
    "homes": "Mathematical homes", "proofs": "Theorems and their proofs", "invariance": "Invariance tests",
    "soundness": "The validator's soundness", "excluded": "What the formalism leaves out",
    "open_items": "Open items"}
ARTIFACT_HEADINGS = {"typing": "Typing", "inference": "Inference", "formalism": "Formalism"}
HOLD_ROWS = ("hold", "tolerance", "rate")  # the rows whose use marks a theory's holds
HOLD_OBJECTS = ("course", "hold", "crossing")  # the kernel's objects the holds field lists
SYMBOLS_LIMIT = ("the symbols in the forms (X, d, ρ and the rest) are no rows of `labels/labels.yaml`, so they lie "
                 "outside the ⟦relabeling⟧ test, which renames the words alone; no table of the symbols stands beside the "
                 "words' table, so the test's scope is the words.")


# --- the graph a document is rendered from ---

@dataclass(frozen=True)
class Graph:
    """The registries a disclosure renders from: the claims and predictions, the theories, the kernels and the ledger."""
    claims: dict
    predictions: dict
    theories: dict
    kernels: dict
    ledger: dict

    @classmethod
    def read(cls) -> "Graph":
        return cls(sources.claims(), sources.predictions(), validator.theories(), validator.kernels(),
                   validator.ledger())

    def records(self) -> dict:
        return {**self.claims, **self.predictions}

    def keys(self, theory: str) -> list[str]:
        """The theory's records: the definitions of its admitted class, then its claims, as theories.yaml lists them."""
        entry = self.theories[theory]
        return [*(entry.get("admitted_class") or []), *(entry.get("claims") or [])]

    def owner(self, key: str) -> str | None:
        """The theory whose document displays a record; a prediction is displayed with the theorem it is shown in."""
        key = self.predictions.get(key, {}).get("display", key)
        return next((name for name in self.theories if key in self.keys(name)), None)


@dataclass
class Document:
    """A rendered disclosure: the theory, its lines, the keys it displays in order, and how each field stands."""
    theory: str
    lines: list = field(default_factory=list)
    displayed: list = field(default_factory=list)
    fields: dict = field(default_factory=dict)

    def text(self) -> str:
        return "".join("".join(t for _, pieces in line for t, _ in pieces) + "\n" for line in self.lines)

    def pieces(self) -> list[list[tuple[str, str | None]]]:
        """Every block's rendered pieces, for the relabeling test."""
        return [pieces for line in self.lines for _, pieces in line]

    def own(self) -> list[list[tuple[str, str | None]]]:
        """The pieces of this module's own words, which carry no label word outside a token."""
        return [pieces for line in self.lines for origin, pieces in line if origin == "own"]


class Writer:
    """Builds a document's lines under a labels table."""

    def __init__(self, table: dict, cells: bool = False):
        self.table, self.lines, self.cells = table, [], cells

    def form(self, text: str, origin: str) -> tuple[str, list]:
        pieces = lab.segments(text, self.table, strict=False)
        if self.cells:
            pieces = [(t.replace("|", "\\|"), k) for t, k in pieces]
        return (origin, pieces)

    def own(self, text: str) -> tuple[str, list]:
        return self.form(text, "own")

    def graph(self, text: str) -> tuple[str, list]:
        return self.form(text, "graph")

    @staticmethod
    def code(text: str) -> tuple[str, list]:
        return ("code", [(text, None)])

    def line(self, *blocks) -> None:
        self.lines.append([b if isinstance(b, tuple) else self.own(b) for b in blocks])

    def blank(self) -> None:
        self.lines.append([])


def ticked(key: str) -> tuple[str, list]:
    return Writer.code(f"`{key}`")


def cite_list(keys: list[str]) -> list:
    """Keys as code, joined by commas and a final and, as blocks."""
    out = []
    for i, key in enumerate(keys):
        if i:
            out.append(("own", [(" and " if i == len(keys) - 1 else ", ", None)]))
        out.append(ticked(key))
    return out


# --- the order of the displays ---

def depth(claims: dict) -> dict[str, int]:
    """Each claim's depth: zero for one that consumes nothing, else one more than the deepest claim it consumes."""
    found: dict[str, int] = {}

    def of(key: str, path: tuple = ()) -> int:
        if key not in found:
            used = [u for u in sources.uses(claims.get(key, {})) if u in claims and u not in path]
            found[key] = 1 + max((of(u, path + (key,)) for u in used), default=-1)
        return found[key]

    for key in claims:
        of(key)
    return found


def display_order(graph: Graph, theory: str) -> list[str]:
    """The theory's records in the graph's depth order: each after every record of the theory it consumes, the
    definitions of its admitted class first wherever their edges allow, then by depth, then as theories.yaml lists them."""
    keys = graph.keys(theory)
    first = set(graph.theories[theory].get("admitted_class") or [])
    deep, placed = depth(graph.claims), []
    remaining = list(keys)
    while remaining:
        ready = [k for k in remaining
                 if all(u in placed or u not in keys for u in sources.uses(graph.claims.get(k, {})))]
        pick = min(ready or remaining, key=lambda k: (k not in first, deep.get(k, 0), keys.index(k)))
        placed.append(pick)
        remaining.remove(pick)
    return placed


# --- computed fields: the exhibited rejections and the between ---

def _cone_text(cone) -> str:
    return "{" + ", ".join(f"({s}, {t})" for s, t in sorted(cone, key=lambda e: (e[1], e[0]))) + "}"


def rejected_by_situatedness() -> dict:
    """§3's second independence model at its smallest: the sites 0, 1, 2 over the times 0, 1, a hop (x, 0) → (s, 1)
    for |x − s| ≤ 1, and the description d(w) = w(2, 1) made at (0, 1). Finite reach holds at r = τ = 1; the event it
    registers lies outside the cone of (0, 1), and two assignments that agree on the cone differ under d, so no g gives
    d(w) = g(w|C(0, 1)). Returns the construction and what is computed of it."""
    events = R.path_events(3, 2)
    hops = {((x, t - 1), (s, t)) for (s, t) in events for x in range(3) if t >= 1 and abs(x - s) <= 1}
    made, read = (0, 1), (2, 1)
    cone = R.cones(hops, events)[made]
    every = list(R.assignments(events, (0, 1)))
    on_cone, seen, separated = R.restriction(cone), {}, False
    for w in every:
        if seen.setdefault(on_cone(w), w[read]) != w[read]:
            separated = True
    return {"events": events, "hops": hops, "made": made, "read": read, "cone": cone,
            "finite_reach": R.has_finite_reach(hops, 1, 1), "outside": read not in cone, "rejected": separated}


def rejected_by_finite_reach() -> dict:
    """§3's first independence model at its smallest: the sites 0, 1 over the times 0, 1, a hop from every event to
    every other at the same or a later time. The hop (1, 0) → (0, 0) takes t − t′ = 0, below every τ > 0, so finite
    reach fails at every pair of bounds; each description registering its cone meets situatedness."""
    events = R.path_events(2, 2)
    hops = {(a, b) for a in events for b in events if a != b and a[1] <= b[1]}
    hop = ((1, 0), (0, 0))
    return {"events": events, "hops": hops, "hop": hop, "in_arrangement": hop in hops,
            "lag": hop[1][1] - hop[0][1], "rejected": not R.has_finite_reach(hops, Fraction(10), Fraction(1, 10))}


def rejected_by_descent() -> C.Record:
    """Appendix C's immigrant: P = {1}, P′ = {1, 2}, the first member of P′ the one member of P's offspring and the
    second with no parent in P, so its weights sum to zero; every trait zero, so each offspring's trait is its
    parents' mean and faithful transmission holds."""
    zero, one = Fraction(0), Fraction(1)
    return C.Record(((one,), (zero,)), (zero,), (zero, zero))


def rejected_by_faithful_transmission() -> C.Record:
    """Appendix C's mutant: P = {1}, P′ = {1}, the offspring of the one parent with trait one where its parent's is
    zero; descent holds."""
    zero, one = Fraction(0), Fraction(1)
    return C.Record(((one,),), (zero,), (one,))


def _fraction(x: Fraction) -> str:
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def rejection_text(name: str) -> str:
    """The exhibited rejection of a constraint as an own form, every value in it computed by its construction."""
    if name == "situatedness":
        c = rejected_by_situatedness()
        assert c["finite_reach"] and c["outside"] and c["rejected"]
        made, read = c["made"], c["read"]
        return (f"the ⟦description⟧ d(w) = w{read} made at {made}. Its arrangement has the ⟦site:plural⟧ 0, 1, 2 at "
                f"the times 0, 1 and the ⟦hop:plural⟧ (x, 0) → (s, 1) for |x − s| ≤ 1, which meet ⟦finite_reach⟧ at "
                f"r = τ = 1. C{made} = {_cone_text(c['cone'])} leaves out {read}, and two ⟦assignment:plural⟧ equal "
                f"on C{made} differ under d, so no g gives d(w) = g(w|C{made}).")
    if name == "finite_reach":
        c = rejected_by_finite_reach()
        assert c["in_arrangement"] and c["rejected"]
        (a, b) = c["hop"]
        return (f"the ⟦hop⟧ {a} → {b}. Its arrangement has the ⟦site:plural⟧ 0, 1 at the times 0, 1 and a ⟦hop⟧ "
                f"from every ⟦event⟧ to every other at the same or a later time. That ⟦hop⟧ has t − t′ = {c['lag']}, "
                f"below every τ > 0, and each ⟦description⟧ that ⟦registers⟧ only its ⟦cone⟧ there meets ⟦situatedness⟧.")
    if name == "descent":
        r = rejected_by_descent()
        assert not C.descends(r) and C.transmits_faithfully(r)
        sums = [sum(row, Fraction(0)) for row in r.parentage]
        return (f"P = {{1}} and P′ = {{1, 2}}, with a₁₁ = {_fraction(r.parentage[0][0])} and a₂₁ = "
                f"{_fraction(r.parentage[1][0])}, z₁ = {_fraction(r.trait[0])}, z′₁ = {_fraction(r.next_trait[0])} "
                f"and z′₂ = {_fraction(r.next_trait[1])}: Σᵢ a₂ᵢ = {_fraction(sums[1])}, not 1. The record meets "
                f"⟦faithful_transmission⟧.")
    if name == "faithful_transmission":
        r = rejected_by_faithful_transmission()
        assert C.descends(r) and not C.transmits_faithfully(r)
        mean = sum((a * z for a, z in zip(r.parentage[0], r.trait)), Fraction(0))
        return (f"P = {{1}} and P′ = {{1}}, with a₁₁ = {_fraction(r.parentage[0][0])}, z₁ = {_fraction(r.trait[0])} "
                f"and z′₁ = {_fraction(r.next_trait[0])}: z′₁ is not Σᵢ a₁ᵢ zᵢ = {_fraction(mean)}, while the record "
                f"meets ⟦descent⟧.")
    raise KeyError(f"no construction exhibits a rejection by {name}")


REJECTIONS = ("situatedness", "finite_reach", "descent", "faithful_transmission")  # the constructions above


def between_on_figure_one() -> list[R.Event]:
    """The between of reality on Figure 1's arrangement, as `ct.values.between` computes it: the events outside every
    cone of the three descriptions, the present slice included, latest first, then by site. Two assignments that
    differ only there agree on each description's cone, so no description at those events that situatedness admits
    tells them apart."""
    return V.between()


def selection_candidates(census: int = 2, values: tuple = (0, 1)) -> list[C.Record]:
    """Every asexual record of two censuses of at most `census` members each, with traits among `values`."""
    from itertools import product
    out = []
    for size in range(1, census + 1):
        for next_size in range(1, census + 1):
            for parents in product(range(size), repeat=next_size):
                for trait in product(values, repeat=size):
                    for next_trait in product(values, repeat=next_size):
                        out.append(C.Record(C.asexual(parents, size), tuple(map(Fraction, trait)),
                                            tuple(map(Fraction, next_trait))))
    return out


def merged_by_selection_kernel(records: list[C.Record]) -> list[tuple]:
    """The pairs of distinct records the selection kernel tells apart by nothing: the same parentage and the same
    traits. None, since a record is its parentage and its traits."""
    seen: dict = {}
    merged = []
    for r in records:
        told = (r.parentage, r.trait, r.next_trait)
        if told in seen and seen[told] is not r:
            merged.append((seen[told], r))
        seen.setdefault(told, r)
    return merged


def between_text(theory: str) -> str | None:
    """The between of a theory, computed, as an own form ending where the kernel entry it rests on is cited; None where
    no computation supplies it."""
    if theory == "reality":
        events = between_on_figure_one()
        listed = ", ".join(f"({s}, {t})" for s, t in events)
        made = " and ".join([", ".join(str(e) for e in V.DESCRIBERS[:-1]), str(V.DESCRIBERS[-1])])
        return (f"Computed on Figure 1's arrangement (`src/ct/values.py`): the ⟦site:plural⟧ 0 to {V.SITES - 1} at the "
                f"times 0 to {V.TIMES - 1}, every ⟦hop⟧ ⟦finite_reach⟧ allows at r = τ = 1, and ⟦description:plural⟧ "
                f"made at {made}. The ⟦event:plural⟧ outside every ⟦cone⟧ of the three, {len(events)} of them: "
                f"{listed}. Two ⟦assignment:plural⟧ that differ only there agree on each ⟦cone⟧. So no "
                f"⟦description⟧ made at the three that ⟦situatedness⟧ ⟦admitted_class:verb⟧ tells them apart, by the "
                f"kernel's entry: ")
    if theory == "selection":
        records = selection_candidates()
        assert not merged_by_selection_kernel(records)
        return (f"No entries, computed on every asexual record of censuses of one or two members with traits 0 and 1, "
                f"{len(records)} records. No two distinct ⟦candidate:plural⟧ are merged at the kernel, by its entry: ")
    return None


BETWEEN_ENTRY = {"reality": "⟦situatedness⟧", "selection": ""}  # what marks the told-apart entry each between rests on


# --- the Lean definitions that are the objects' mathematical homes ---

def lean_definitions() -> list[dict]:
    """Every Lean definition of the project, each with its name, kind, file, line and the record keys its docstring
    names in backticks; theorems and lemmas left out."""
    root = lean.project()
    if root is None:
        return []
    reported = lean.load_report().get("declarations") or {}
    out = []
    for path in lean.lean_files(root):
        module = lean.module(root, path)
        for decl in lean.declarations(path):
            if decl["kind"] in ("theorem", "lemma") or not decl.get("doc"):
                continue
            named = set(re.findall(r"`([a-z]+\.[a-z.]+)`", decl["doc"]))
            matches = [name for name, entry in reported.items() if entry.get("module") == module
                       and (name == decl["name"] or name.endswith("." + decl["name"]))]
            full = min(matches, key=len) if matches else decl["name"]  # the declaration, not a field of the same name
            out.append({"name": full, "kind": decl["kind"], "file": paths.rel(path),
                        "line": decl["line"], "names": named, "reported": full in reported})
    return out


def homes(keys: list[str], definitions: list[dict] | None = None) -> dict[str, list[dict]]:
    """For each key, the Lean definitions whose docstrings name it, in the files' order."""
    definitions = lean_definitions() if definitions is None else definitions
    return {key: [d for d in definitions if key in d["names"]] for key in keys}


def _lean_ref(d: dict) -> str:
    return f"`{d['name']}` ({d['kind']}, `{d['file']}`, line {d['line']})"


# --- the fields ---

def _display(w: Writer, graph: Graph, key: str) -> None:
    row = graph.claims[key]
    head = [Writer.code(f"#### `{key}`")]
    if row.get("label_form"):
        head += [w.own(" · *"), w.graph(row["label_form"]), w.own("*")]
    w.line(*head)
    w.blank()
    w.line(w.graph(row["form"]))
    w.blank()
    status = row.get("status")
    if status == "open":
        w.line(w.own("Status: open. Its record's note on what is proved: “"), Writer.code(row.get("proved", "")),
               w.own("”"))
    else:
        w.line(w.own("Status: "), Writer.code(str(status)), w.own("."))
    for pkey, prediction in graph.predictions.items():
        if prediction.get("display") == key:
            w.blank()
            w.line(w.own("Prediction "), ticked(pkey), w.own(f", status {prediction.get('status')}: "),
                   w.graph(prediction["form"]))
    w.blank()


def _object_cell(w: Writer, key: str, entry_name: str | None):
    return w.graph(f"⟦{key}⟧") if key in w.table else Writer.code(entry_name or key)


def _settled(w: Writer, doc: Document, graph: Graph, name: str, opening: str = "Settled as apparatus: ") -> bool:
    """Writes the theory's settled statement for a field, if it has one, the repository's apparatus stated as such;
    True when it did."""
    text = (graph.theories[doc.theory].get("settled") or {}).get(name)
    if not text:
        return False
    w.line(w.own(opening), w.own(text))
    w.blank()
    return True


def falsifier(form: str) -> str:
    """The sentence of a prediction's form that says what would refute it, the one that says it fails if."""
    sentences = [s.strip() for s in form.replace(". ", ".\n").split("\n") if s.strip()]
    found = [s for s in sentences if "fails if" in s]
    return found[0] if found else ""


def _flag(w: Writer, doc: Document, graph: Graph, name: str, text: str | None = None) -> bool:
    """Writes the theory's open flag for a field, if it has one; True when it did."""
    flagged = text or (graph.theories[doc.theory].get("open") or {}).get(name)
    if not flagged:
        return False
    w.line(w.own("Flagged open: "), w.own(flagged))
    w.blank()
    return True


def _kernel(w: Writer, graph: Graph, theory: str) -> str:
    kernel = graph.kernels.get(theory) or {}
    if not kernel:
        return ""
    cells = Writer(w.table, cells=True)
    w.line("Objects, each with its carrier and the display it is taken from:")
    w.blank()
    w.line("| Object | Carrier | Source |")
    w.line("| --- | --- | --- |")
    for entry in kernel.get("objects") or []:
        w.line(w.own("| "), _object_cell(w, entry["key"], entry.get("name")), w.own(" | "),
               cells.graph(entry["carrier"]), w.own(" | "), ticked(entry["defined_by"]), w.own(" |"))
    w.blank()
    w.line("Measurable quantities:")
    w.blank()
    w.line("| Symbol | What it measures | Source |")
    w.line("| --- | --- | --- |")
    for entry in kernel.get("quantities") or []:
        w.line(w.own("| "), cells.graph(entry["symbol"]), w.own(" | "), cells.graph(entry["measures"]), w.own(" | "),
               ticked(entry["defined_by"]), w.own(" |"))
    w.blank()
    w.line("The pairs told apart, the ⟦grain⟧ declared:")
    w.blank()
    for entry in kernel.get("told_apart") or []:
        w.line(w.own("- "), w.graph(entry["form"]), w.own(" ("), ticked(entry["defined_by"]), w.own(")"))
    w.blank()
    w.line("The relations over the kernel's classes:")
    w.blank()
    w.line("| Relation | Form | Relates | Source |")
    w.line("| --- | --- | --- | --- |")
    names = {e["key"]: e.get("name") for e in kernel.get("objects") or []}
    for entry in kernel.get("relations") or []:
        relates = []
        for i, key in enumerate(entry.get("relates") or []):
            relates += ([w.own(", ")] if i else []) + [_object_cell(w, key, names.get(key))]
        w.line(w.own("| "), cells.graph(entry["name"]), w.own(" | "), cells.graph(entry["form"]), w.own(" | "),
               *relates, w.own(" | "), ticked(entry["defined_by"]), w.own(" |"))
    w.blank()
    return "stated"


def _candidates(w: Writer, doc: Document, graph: Graph) -> str:
    entry = (graph.kernels.get(doc.theory) or {}).get("candidates")
    if entry:
        w.line(w.graph(_capitalized(entry["form"])), w.own(", as the display "), ticked(entry["defined_by"]),
               w.own(" states them."))
        w.blank()
        return "stated"
    return "open" if _flag(w, doc, graph, "candidates") else ""


def _constraints(w: Writer, doc: Document, graph: Graph) -> str:
    entries = (graph.kernels.get(doc.theory) or {}).get("constraints") or []
    if not entries:
        staked = [(p, row) for p, row in graph.predictions.items() if row.get("display") in graph.keys(doc.theory)
                  and falsifier(row.get("form", ""))]
        if staked:  # a theory typed by its definitions names as its constraints what its results forbid
            w.line(w.own("This theory's typing is its definitions, the records "), Writer.code("`claims/theories.yaml`"),
                   w.own(" lists as its ⟦admitted_class⟧. The ⟦constraint:plural⟧ it names are what its results "
                         "forbid, each a rejection the result's prediction states with its falsifier, taken from its "
                         "record:"))
            for pkey, row in staked:
                w.line(w.own("- "), ticked(row["display"]), w.own(", its rejection stated by "), ticked(pkey),
                       w.own(": "), w.graph(falsifier(row["form"])))
            w.blank()
            return "stated"
        return "open" if _flag(w, doc, graph, "constraints") else ""
    for entry in entries:
        w.line(w.own("- **"), w.graph(f"⟦^{entry['label']}⟧"), w.own("** ("), ticked(entry["defined_by"]),
               w.own("): "), w.graph(entry["form"]), w.own("."))
        try:
            rejection = rejection_text(entry.get("rejection", ""))
        except KeyError:
            rejection = None
        if rejection:
            w.line(w.own("  Exhibited rejection, computed: "), w.own(rejection))
    w.blank()
    return "stated"


def _claims(w: Writer, doc: Document, graph: Graph) -> str:
    w.line("Every record of this theory under its key, whose first word is its grade, ordered by depth: each after "
           "every record of the theory it consumes, the definitions of its ⟦admitted_class⟧ first wherever their "
           "edges allow. A prediction stands in the display of the theorem it rests on.")
    w.blank()
    for key in display_order(graph, doc.theory):
        if key in graph.claims:
            _display(w, graph, key)
            doc.displayed.append(key)
            doc.displayed += [p for p, row in graph.predictions.items() if row.get("display") == key]
    return "stated"


def used_rows(graph: Graph, theory: str) -> dict[str, int]:
    """Each row of the labels table the theory's records and kernel use, with the number of its tokens there."""
    counted: dict[str, int] = {}
    keys = graph.keys(theory)
    forms = [graph.claims[k].get(f) for k in keys for f in ("form", "label_form")]
    forms += [p.get("form") for p in graph.predictions.values() if p.get("display") in keys]
    forms += [text for _, text in validator.kernel_forms({theory: graph.kernels.get(theory) or {}})]
    for form in filter(None, forms):
        for token in lab.tokens(form):
            counted[token.key] = counted.get(token.key, 0) + 1
    return counted


def _content(w: Writer, doc: Document, graph: Graph) -> str:
    rows = used_rows(graph, doc.theory)
    w.line(f"`labels/labels.yaml` gives the structure each word names as the content, and the words as presentation. "
           f"This theory's records and kernel use {len(rows)} of its rows, in {sum(rows.values())} tokens; the "
           f"⟦relabeling⟧ test moves every word to another row and requires each rendering, this document included, "
           f"to change at its tokens and nowhere else (`validator/report.md`).")
    w.blank()
    w.line("| Word | Key | Tokens |")
    w.line("| --- | --- | --- |")
    for key in [k for k in w.table if k in rows]:
        w.line(w.own("| "), w.graph(f"⟦{key}⟧"), w.own(" | "), Writer.code(f"`{key}`"), w.own(f" | {rows[key]} |"))
    w.blank()
    w.line(w.own("A limit, stated: "), w.own(SYMBOLS_LIMIT))
    w.blank()
    return "computed"


def _holds(w: Writer, doc: Document, graph: Graph) -> str:
    kernel = graph.kernels.get(doc.theory) or {}
    objects = [e for e in kernel.get("objects") or [] if e["key"] in HOLD_OBJECTS]
    quantities = [e for e in kernel.get("quantities") or [] if e.get("label") in HOLD_ROWS]
    if not objects and not quantities:
        if any(k in HOLD_ROWS for k in used_rows(graph, doc.theory)):
            return ""
        w.line("No entries, computed: no record or kernel entry of this theory uses the rows ⟦hold⟧, ⟦tolerance⟧ or "
               "⟦rate⟧.")
        w.blank()
        return "computed"
    way = "stated"
    for entry in objects:
        w.line(w.own("- "), w.graph(f"⟦^{entry['key']}⟧"), w.own(": "), w.graph(entry["carrier"]), w.own(" ("),
               ticked(entry["defined_by"]), w.own(")"))
    for entry in quantities:
        line = [w.own("- "), w.graph(entry["symbol"]), w.own(": "), w.graph(entry["measures"]), w.own(" ("),
                ticked(entry["defined_by"]), w.own(")")]
        if entry.get("fillable"):
            line += [w.own("; a fillable, left to measurement: "), w.graph(entry["fillable"])]
            way = "read"
        w.line(*line)
    w.blank()
    return way


def _core(w: Writer, doc: Document, graph: Graph) -> str:
    kernel = graph.kernels.get(doc.theory) or {}
    stated = graph.theories[doc.theory].get("admitted_class") or []
    found = homes(stated)
    way = ""
    core = kernel.get("core")
    if core:
        w.line(w.own("Received: "), w.graph(f"⟦^{core['object']}⟧"), w.own(": "), w.graph(core["words"]), w.own(" ("),
               w.graph(core["read_from"]), w.own(")."))
        w.blank()
        way = "read"
    listed = [(key, d) for key in stated for d in found[key]]
    if listed:
        w.line(w.own("Computed: the Lean definitions whose docstrings name a definition of this theory's "
                     "⟦admitted_class⟧, the structures its proofs run on, each object's carrier under Kernel:"))
        w.blank()
        for key, d in listed:
            w.line(w.own("- "), Writer.code(_lean_ref(d)), w.own(", naming "), ticked(key))
        w.blank()
        way = way or "computed"
    if not way:
        return "open" if _flag(w, doc, graph, "core") else ""
    return way


def _edges(w: Writer, doc: Document, graph: Graph) -> str:
    w.line("Each record of this theory with the records it consumes, in the sequence of the displays; a record of "
           "another theory is named with the document that displays it. The validator tests that every edge resolves "
           "and that the chain is acyclic (`validator/report.md`), and `disclosure/dependencies.md` draws the edges.")
    w.blank()
    for key in doc.displayed:
        used = sources.uses(graph.records().get(key, {}))
        line = [w.own("- "), ticked(key)]
        if not used:
            line.append(w.own(" consumes no record"))
        else:
            line.append(w.own(" ← "))
            for i, u in enumerate(used):
                if i:
                    line.append(w.own(", "))
                line.append(ticked(u))
                owner = graph.owner(u)
                if owner and owner != doc.theory:
                    line.append(Writer.code(f" (`disclosure/{owner}.md`)"))
        w.line(*line)
    w.blank()
    return "stated"


def _filings(w: Writer, doc: Document, graph: Graph) -> str:
    filed = [k for k in graph.keys(doc.theory) if graph.claims[k].get("grade") == "filed"]
    if not filed:
        w.line("No entries: no record of this theory is filed.")
        w.blank()
        return "none"
    for key in filed:
        w.line(w.own("- "), ticked(key), w.own(", taken from:"))
        for entry in (graph.claims[key].get("source") or {}).get("read_from") or []:
            w.line(w.own("  - "), Writer.code(f"{entry.get('work')} (`{entry.get('ref')}`), {entry.get('where')}: "
                                              f"“{entry.get('words')}”; {entry.get('locator')}"))
        reading = graph.claims[key].get("reading") or {}
        if reading:
            w.line(w.own("  - "), Writer.code(f"the instrument of each examination: {reading.get('instrument')}; its span: "
                                              f"{reading.get('span')}"))
    w.blank()
    _flag(w, doc, graph, "filings")
    return "stated"


def _fits(w: Writer, doc: Document, graph: Graph) -> str:
    fitted = [k for k in graph.keys(doc.theory) if graph.claims[k].get("grade") == "fitted"]
    if not fitted:
        w.line("No entries: no record of this theory has the grade fitted.")
        w.blank()
        return "none"
    for key in fitted:
        source = graph.claims[key].get("source") or {}
        w.line(w.own("- "), ticked(key), Writer.code(f": the family {source.get('family')}, fitted to "
                                                    f"{source.get('record')}"))
    w.blank()
    return "stated"


def _gaps(w: Writer, doc: Document, graph: Graph, flagged: list[str]) -> str:
    opened = [k for k in graph.keys(doc.theory) if graph.claims[k].get("status") == "open"]
    if opened:
        for key in opened:
            w.line(w.own("- "), ticked(key), w.own(": open. Its record's note on what is proved: “"),
                   Writer.code(graph.claims[key].get("proved", "")), w.own("”"))
    else:
        w.line(w.own("No entries among the records: every theorem and identity of this theory is "), Writer.code("checked"),
               w.own(", its evidence named in its record."))
    w.blank()
    if flagged:
        w.line(w.own("Fields of this document flagged open, whole or in part: "),
               *[b for i, f in enumerate(flagged) for b in ([w.own(", ")] if i else []) + [w.own(HEADINGS[f])]],
               w.own("."))
        w.blank()
    return "stated" if opened else "none"


def _between(w: Writer, doc: Document, graph: Graph) -> str:
    text = between_text(doc.theory)
    if text:
        mark = BETWEEN_ENTRY.get(doc.theory, "")
        entry = next((e for e in (graph.kernels.get(doc.theory) or {}).get("told_apart") or [] if mark in e["form"]),
                     None)
        tail = [w.graph(entry["form"]), w.own(" ("), ticked(entry["defined_by"]), w.own(").")] if entry else []
        w.line(w.own(text), *tail)
        w.blank()
        return "computed"
    if _settled(w, doc, graph, "between"):
        return "stated"
    return "open" if _flag(w, doc, graph, "between") else ""


def _homes(w: Writer, doc: Document, graph: Graph) -> str:
    keys = graph.keys(doc.theory)
    found = homes(keys)
    w.line("Each record of the account that a Lean definition's docstring names, with those definitions, computed "
           "from the Lean sources; each object's carrier is under Kernel.")
    w.blank()
    w.line("| Record | Lean definitions |")
    w.line("| --- | --- |")
    for key in keys:
        if found[key]:
            w.line(w.own("| "), ticked(key), w.own(" | "), Writer.code("; ".join(_lean_ref(d) for d in found[key])),
                   w.own(" |"))
    w.blank()
    bare = [k for k in keys if k.startswith(validator.DEFINITION) and not found[k]]
    if bare:
        w.line(w.own("No Lean definition names the definitions "), *cite_list(bare), w.own("."))
        w.blank()
    return "computed"


def _files(row: dict, lean_files: bool) -> str:
    out = []
    for ref in row.get("evidence") or []:
        is_lean = str(ref).startswith("lean:")
        if is_lean == lean_files:
            path = str(ref)[len("lean:"):] if is_lean else str(ref)
            path = path.partition("::")[0]
            if path not in out:
                out.append(path)
    return ", ".join(f"`{p}`" for p in out) or "—"


def _proofs(w: Writer, doc: Document, graph: Graph) -> str:
    w.line("Each theorem and identity of the account, with the part of the paper printing or unfolding its proof, its "
           "Lean files and the files of the exact tests that tried its statement first, as its record names them.")
    w.blank()
    w.line("| Record | In the paper | Lean | Exact tests | Status |")
    w.line("| --- | --- | --- | --- | --- |")
    for key in doc.displayed:
        row = graph.claims.get(key)
        if not row or key.split(".", 1)[0] not in ("theorem", "identity"):
            continue
        source = row.get("source") or {}
        where = tables.printed(str(source.get("printed") or source.get("unfolded") or "—"))
        w.line(w.own("| "), ticked(key), w.own(" | "), Writer.code(str(where)), w.own(" | "),
               Writer.code(_files(row, True)), w.own(" | "), Writer.code(_files(row, False)),
               w.own(" | "), Writer.code(str(row.get('status'))), w.own(" |"))
    w.blank()
    return "stated"


def _invariance(w: Writer, doc: Document, graph: Graph) -> str:
    keys = graph.keys(doc.theory)
    tests = {}
    for key in ("theorem.invariance.orbit", "theorem.invariance.relations"):
        if key in keys:
            tests[key] = [e for e in graph.claims[key].get("evidence") or [] if str(e).startswith("tests/")]
    if tests:
        named = sorted({t for found in tests.values() for t in found})
        w.line(w.own("- ⟦^relabeling⟧: "), *cite_list(list(tests)), w.own(", run as code by "), *cite_list(named),
               w.own(", the test their evidence names, which the validator runs on the records, the kernels and every "
                     "rendered document, this one included."))
    detector = "theorem.redescription.detector"
    if detector in keys:
        row = graph.claims[detector]
        w.line(w.own("- ⟦^redescription⟧: "), ticked(detector), w.own(", status "), Writer.code(str(row.get('status'))),
               w.own(", by "),
               *cite_list([str(e).partition("::")[0].removeprefix("lean:") for e in row.get("evidence") or []][:2]),
               w.own(", over the case sets of "), ticked("cases/detector.yaml"), w.own("."))
    flagged = (graph.theories[doc.theory].get("open") or {}).get("cut_invariance")
    settled = (graph.theories[doc.theory].get("settled") or {}).get("cut_invariance")
    if settled:
        w.line(w.own("- ⟦^cut_invariant⟧: "), w.own(settled))
    elif flagged:
        w.line(w.own("- ⟦^cut_invariant⟧, flagged open: "), w.own(flagged))
    w.blank()
    return "stated"


def _soundness(w: Writer, doc: Document, graph: Graph) -> str:
    if _settled(w, doc, graph, "soundness"):
        return "stated"
    return "open" if _flag(w, doc, graph, "soundness") else ""


def _excluded(w: Writer, doc: Document, graph: Graph) -> str:
    keys = graph.keys(doc.theory)
    unproved = [k for k in keys if "lean" not in (graph.claims[k].get("source") or {})]
    asserted = [(k, len(graph.claims[k].get("asserted") or [])) for k in keys if graph.claims[k].get("asserted")]
    records = graph.records()
    used = {t.key for row in records.values() for f in ("form", "label_form") if row.get(f) for t in lab.tokens(row[f])}
    unused = [k for k in w.table if k not in used]
    w.line("Computed from the records and the labels table:")
    w.blank()
    w.line(w.own("- the records no Lean declaration proves, each stipulated or taken from a work: "), *cite_list(unproved),
           w.own(";"))
    w.line(w.own("- the records whose displays carry words asserted as the paper's construal, the rest of each stated "
                 "in Lean: "),
           *[b for i, (k, n) in enumerate(asserted) for b in ([w.own(", ")] if i else []) + [ticked(k), w.own(f" ({n})")]],
           w.own(";"))
    w.line(w.own("- the rows of `labels/labels.yaml` no record uses: "),
           *[b for i, k in enumerate(unused) for b in ([w.own(", ")] if i else []) + [w.graph(f"⟦{k}⟧")]], w.own("."))
    w.blank()
    return "computed"


def _open_items(w: Writer, doc: Document, graph: Graph) -> str:
    opened = [k for k in graph.keys(doc.theory) if graph.claims[k].get("status") == "open"]
    if not opened:
        w.line("No entries: no record of the account is open.")
        w.blank()
        return "none"
    w.line(w.own("The records of status open, each with its note under Gaps: "), *cite_list(opened), w.own("."))
    w.blank()
    return "stated"


def _labels(w: Writer, doc: Document, graph: Graph) -> None:
    w.line("## Labels and keys")
    w.blank()
    w.line("Each display's label, the words it defines or its title, beside its key; a dash marks a display with "
           "neither.")
    w.blank()
    w.line("| Label | Key |")
    w.line("| --- | --- |")
    for key in doc.displayed:
        if key in graph.claims:
            w.line(w.own("| "), ("graph", tables._label_pieces(key, graph.claims[key], w.table)), w.own(" | "),
                   ticked(key), w.own(" |"))
    w.blank()


def _versions(w: Writer, graph: Graph) -> None:
    entry = graph.ledger
    w.line("## Versions")
    w.blank()
    superseded = entry.get("superseded") or []
    if not superseded:
        w.line(f"Version {entry.get('version')} of the graph, since {entry.get('since')}, supersedes no record "
               "(`claims/ledger.yaml`).")
    else:
        w.line(f"Version {entry.get('version')} of the graph, since {entry.get('since')}; the records it supersedes, "
               "each with its date and why (`claims/ledger.yaml`):")
        w.blank()
        for old in superseded:
            w.line(w.own("- "), ticked(old.get("key", "")), Writer.code(f", until version {old.get('until')}, "
                                                                        f"{old.get('date')}: {old.get('why')}"))
    w.blank()


FIELD_WRITERS = {"candidates": _candidates, "constraints": _constraints, "claims": _claims, "content": _content,
                 "holds": _holds, "core": _core, "edges": _edges, "filings": _filings, "fits": _fits,
                 "between": _between, "homes": _homes, "proofs": _proofs, "invariance": _invariance,
                 "soundness": _soundness, "excluded": _excluded, "open_items": _open_items}


def build(theory: str, table: dict | None = None, graph: Graph | None = None) -> Document:
    """The theory's disclosure, rendered from the graph under the labels table."""
    table = lab.table() if table is None else table
    graph = Graph.read() if graph is None else graph
    entry = graph.theories[theory]
    doc, w = Document(theory), Writer(table)
    artifacts = list(entry.get("artifacts") or ["typing", "inference"])
    w.line(w.own("# "), w.graph(_capitalized(entry.get("form", ""))))
    w.blank()
    entry_ledger = graph.ledger
    w.line(w.own("The disclosure of "), w.graph(entry.get("form", "")), w.own(", "), ticked(theory),
           w.own(f" in `claims/theories.yaml`: the graph at version {entry_ledger.get('version')} since "
                 f"{entry_ledger.get('since')}, its records' digest "),
           Writer.code(f"`{validator.digest(graph.claims, graph.predictions)}`"),
           w.own(f". It carries {_listed([ARTIFACT_HEADINGS[a].lower() for a in artifacts])}. Every sentence of the "
                 f"theory below is rendered from a record or a kernel entry under `claims/`, its technical words "
                 f"from `labels/labels.yaml`. The words around them name a field or cite a display by its key, and "
                 f"`make generate` renders the document again whenever the graph changes."))
    w.blank()
    flags = graph.theories[theory].get("open") or {}
    flagged = [f for a in artifacts for f in FIELDS[a] if _flag_key(f) in flags]  # the symbols are a stated limit
    for artifact in artifacts:
        w.line(f"## {ARTIFACT_HEADINGS[artifact]}")
        w.blank()
        for name in FIELDS[artifact]:
            w.line(w.own("### "), w.own(HEADINGS[name]))
            w.blank()
            if name == "kernel":
                way = _kernel(w, graph, theory)
            elif name == "gaps":
                way = _gaps(w, doc, graph, flagged)
            else:
                way = FIELD_WRITERS[name](w, doc, graph)
            if not way:
                w.line("Not in the graph, computed by nothing here and flagged by nothing.")
                w.blank()
            doc.fields[name] = way
    _labels(w, doc, graph)
    _versions(w, graph)
    doc.lines = w.lines
    return doc


def _flag_key(name: str) -> str:
    """The key under `open` that flags a field: its own name, cut invariance for the invariance tests."""
    return {"invariance": "cut_invariance"}.get(name, name)


def _capitalized(form: str) -> str:
    """A form with its first letter capitalized, a leading token marked so."""
    if form.startswith("⟦"):
        return "⟦^" + form[1:]
    return form[:1].upper() + form[1:]


def _listed(words: list[str]) -> str:
    return words[0] if len(words) == 1 else ", ".join(words[:-1]) + " and " + words[-1]


def names() -> list[str]:
    """The disclosed theories, by their keys, in the order of `claims/theories.yaml`."""
    return list(validator.theories())


def documents(table: dict | None = None, graph: Graph | None = None) -> dict[str, Document]:
    """Every disclosure, by its file's path from the public tree's top."""
    graph = Graph.read() if graph is None else graph
    return {f"disclosure/{name}.md": build(name, table, graph) for name in graph.theories}


def outputs() -> dict:
    """The disclosures `make generate` writes, one per theory, each under the banner `repokit.generate` gives it."""
    return {paths.ROOT / path: doc.text() for path, doc in documents().items()}


def rendered() -> dict:
    """Each disclosure as a function from a labels table to its rendered pieces, for the relabeling test."""
    graph = Graph.read()

    def builder(name):
        def build_pieces(table):
            return build(name, table, graph).pieces()
        build_pieces.forms = True  # rendered from the graph's forms, whose literal words the vocabulary check holds
        return build_pieces

    return {f"the disclosure of {name}": builder(name) for name in graph.theories}
