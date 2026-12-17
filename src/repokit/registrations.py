"""Registered predictions: a prediction published on its own page before its data, frozen once registered.

A registration is an entry of data/registrations.yaml: one prediction of data/predictions.yaml, the test that will
confront it, the values it predicts under each construal, what published alternatives predict beside it, and one page.
The entry is written by hand and never by a tool. What the tools record about it sits beside it, in
registrations/<key>/:

    frozen.json    the freeze: the entry's hash, its prediction's, and a snapshot of every value the page prints
    deposit.json   the deposit: its DOI and date, the hashes of the freeze, the page and the deposit's metadata, and
                   its listing once listed
    page.pdf       the deposited page, with zenodo.json, the metadata it was deposited with
    outcome.json   what the data said, computed with the frozen commit alone

A registration's status is taken from those records, never typed: draft, frozen, deposited, listed, or superseded
once a later registration naming it is deposited.

    python -m repokit.registrations check     every registration rule a reader can check from this tree
    python -m repokit.registrations status    each registration and its status
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import pathlib
import sys

import yaml

from . import latex, paths

KINDS = ("kill", "measurement")
FORMS = ("page", "within-paper")
POWER_METHODS = ("mocks", "analytic", "region")
STATUSES = ("draft", "frozen", "deposited", "listed", "superseded")
#: What an outcome may say, in the registration's own terms: a kill survives or is excluded, never confirmed.
VERDICTS = {"kill": ("survived", "excluded", "inconclusive"), "measurement": ("measured", "inconclusive")}
#: The fields every registration states; a page also states the rest.
REQUIRED = ("prediction", "form", "kind", "observable", "test", "values", "comparators", "statistic")
PAGE_REQUIRED = ("title", "abstract", "law", "condition", "code", "keywords")
CODE_FIELDS = ("tag", "doi", "commit")
#: The entry's TeX fields, whose \val{key} tokens the page prints; every row's cells are TeX too.
TEX_FIELDS = ("title", "abstract", "law", "condition")


def _yaml(path: pathlib.Path):
    with open(path, encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def registry() -> dict:
    """The registrations: data/registrations.yaml, or none."""
    path = paths.DATA / "registrations.yaml"
    return (_yaml(path) or {}) if path.exists() else {}


def folder(key: str, root: pathlib.Path | None = None) -> pathlib.Path:
    return (root or paths.ROOT) / "registrations" / key


def canonical(entry) -> bytes:
    """An entry as canonical JSON, so its hash is the same on every platform and in every key order."""
    return json.dumps(entry, sort_keys=True, ensure_ascii=False, default=str, separators=(",", ":")).encode("utf-8")


def entry_hash(entry) -> str:
    return hashlib.sha256(canonical(entry)).hexdigest()


def file_hash(path: pathlib.Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record(key: str, name: str, root: pathlib.Path | None = None) -> dict | None:
    """One of a registration's records (frozen, deposit, outcome), or None where it has none."""
    path = folder(key, root) / f"{name}.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def write_record(key: str, name: str, data: dict, root: pathlib.Path | None = None) -> pathlib.Path:
    path = folder(key, root) / f"{name}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n", encoding="utf-8",
                    newline="\n")
    return path


def as_date(value) -> datetime.date | None:
    """A registry date, written YYYY-MM-DD, or None where none is given."""
    if value in (None, ""):
        return None
    if isinstance(value, datetime.date):
        return value
    return datetime.date.fromisoformat(str(value))


def status(key: str, rows: dict, root: pathlib.Path | None = None) -> str:
    later = [k for k, e in rows.items() if k != key and ((e or {}).get("supersedes") or {}).get("key") == key]
    if any(record(k, "deposit", root) for k in later):
        return "superseded"
    deposit = record(key, "deposit", root)
    if deposit:
        return "listed" if deposit.get("listing") else "deposited"
    return "frozen" if record(key, "frozen", root) else "draft"


def tex_cells(entry: dict) -> dict[str, str]:
    """Every TeX text the page prints, by where it sits in the entry."""
    out = {f: str(entry.get(f) or "") for f in TEX_FIELDS}
    out["test.name"] = str((entry.get("test") or {}).get("name") or "")
    for i, r in enumerate(entry.get("values") or [], 1):
        out[f"values.{i}.label"], out[f"values.{i}.prediction"] = str(r.get("label") or ""), str(r.get("prediction") or "")
    for i, c in enumerate(entry.get("comparators") or [], 1):
        out[f"comparators.{i}.label"], out[f"comparators.{i}.predicts"] = str(c.get("label") or ""), str(c.get("predicts") or "")
    out["statistic.text"] = str((entry.get("statistic") or {}).get("text") or "")
    power = entry.get("power") or {}
    out["power.text"] = str(power.get("text") or "")
    for i, column in enumerate(power.get("columns") or [], 1):
        out[f"power.columns.{i}"] = str(column)
    for a in power.get("against") or []:
        for i, r in enumerate(a.get("rows") or [], 1):
            where = f"power.{a.get('comparator')}.{i}"
            out[f"{where}.label"], out[f"{where}.value"] = str(r.get("label") or ""), str(r.get("value") or "")
    return {k: v for k, v in out.items() if v}


def printed_keys(entry: dict) -> list[str]:
    """Every value the page prints: the tokens of its TeX texts, and every value it names by key."""
    keys = [k for text in tex_cells(entry).values() for k in latex.val_keys(text)]
    keys += [entry[f] for f in ("threshold", "significance", "precision") if entry.get(f)]
    power = entry.get("power") or {}
    keys += [power["false_kill"]] if power.get("false_kill") else []
    keys += [a["power"] for a in power.get("against") or [] if a.get("power")]
    return list(dict.fromkeys(keys))


def snapshot(entry: dict, vals: dict) -> dict:
    """The values the page prints, as the current code computes them: what a freeze fixes."""
    missing = [k for k in printed_keys(entry) if k not in vals]
    if missing:
        raise KeyError(f"values the page prints and the code does not compute: {missing}")
    return {k: {"kind": vals[k].kind, "text": vals[k].text(), "tex": vals[k].tex()} for k in printed_keys(entry)}


def page_values(key: str, entry: dict, vals: dict, root: pathlib.Path | None = None) -> dict:
    """The values a page is built from: the frozen snapshot once frozen, the current values before."""
    frozen = record(key, "frozen", root)
    return frozen["values"] if frozen else snapshot(entry, vals)


def drift(key: str, vals: dict, root: pathlib.Path | None = None) -> list[str]:
    """Each frozen value the current code no longer reproduces as printed."""
    frozen = record(key, "frozen", root)
    if not frozen:
        return []
    out = []
    for k, was in frozen["values"].items():
        now = vals.get(k)
        if now is None:
            out.append(f"{key}: {k} is no longer computed (frozen at {was['text']})")
        elif now.text() != was["text"]:
            out.append(f"{key}: {k} now {now.text()}, frozen at {was['text']}")
    return out


# The rules a reader can check from the public tree. Each returns its problems as lines.

def schema_problems(rows: dict, predictions: dict, claims: dict, vals: dict, datasets: set[str],
                    root: pathlib.Path | None = None) -> list[str]:
    """[register.schema]: every field present and of its kind, and every key resolving."""
    out = []
    for key, entry in rows.items():
        entry = entry or {}
        need = REQUIRED + (PAGE_REQUIRED if entry.get("form") == "page" else ())
        out += [f"{key}: no {field}" for field in need if entry.get(field) in (None, "", [], {})]
        if entry.get("form") not in FORMS:
            out.append(f"{key}: form {entry.get('form')!r}, not one of {', '.join(FORMS)}")
        if entry.get("kind") not in KINDS:
            out.append(f"{key}: kind {entry.get('kind')!r}, not one of {', '.join(KINDS)}")
        if entry.get("prediction") and entry["prediction"] not in predictions:
            out.append(f"{key}: registers {entry['prediction']}, which data/predictions.yaml does not hold")
        test = entry.get("test") or {}
        if not test.get("name"):
            out.append(f"{key}: the test names no data release or experiment")
        if "public_date" not in test:
            out.append(f"{key}: the test gives no public_date (null where none is known)")
        else:
            try:
                as_date(test.get("public_date"))
            except ValueError:
                out.append(f"{key}: public_date {test.get('public_date')!r} is not YYYY-MM-DD")
        if test.get("dataset") and test["dataset"] not in datasets:
            out.append(f"{key}: the dataset {test['dataset']} has no record in data/datasets.yaml")
        if not (entry.get("statistic") or {}).get("function"):
            out.append(f"{key}: the statistic names no function that computes the outcome")
        known = set(vals) | set((record(key, "frozen", root) or {}).get("values") or {})
        out += [f"{key}: prints {k}, which is no value" for k in printed_keys(entry) if k not in known]
        for r in entry.get("values") or []:
            if r.get("claim") not in claims:
                out.append(f"{key}: a predicted value rests on {r.get('claim')!r}, which is no claim")
        superseded = entry.get("supersedes")
        if superseded:
            if superseded.get("key") not in rows or superseded.get("key") == key:
                out.append(f"{key}: supersedes {superseded.get('key')!r}, which is no other registration")
            if not superseded.get("reason"):
                out.append(f"{key}: supersedes {superseded.get('key')} without its reason")
    return out


def reading_problems(rows: dict) -> list[str]:
    """[register.reading]: every predicted value names the construal it is made under and the claim it rests on."""
    out = []
    for key, entry in rows.items():
        for i, r in enumerate((entry or {}).get("values") or [], 1):
            under = r.get("under")
            if under != "none" and not (isinstance(under, dict) and len(under) == 1
                                        and set(under) <= {"reading", "import"}):
                out.append(f"{key}: value row {i} is made under {under!r}: name a reading, an import, or none")
            if not r.get("label"):
                out.append(f"{key}: value row {i} gives no label for its reading")
            if not latex.val_keys(str(r.get("prediction") or "")):
                out.append(f"{key}: value row {i} predicts no value: its prediction prints none")
    return out


def power_problems(rows: dict) -> list[str]:
    """[register.power]: a kill states its threshold, significance, power against each comparator and false-kill
    rate; a measurement its expected precision."""
    out = []
    for key, entry in rows.items():
        entry = entry or {}
        if entry.get("kind") == "measurement":
            if not entry.get("precision"):
                out.append(f"{key}: a measurement states its expected precision")
            continue
        if entry.get("kind") != "kill":
            continue
        out += [f"{key}: a kill states its {f}" for f in ("threshold", "significance") if not entry.get(f)]
        power = entry.get("power") or {}
        method = power.get("method")
        if method not in POWER_METHODS:
            out.append(f"{key}: power method {method!r}, not one of {', '.join(POWER_METHODS)}")
        if not power.get("false_kill"):
            out.append(f"{key}: a kill states its false-kill rate")
        against = {a.get("comparator"): a for a in power.get("against") or []}
        for c in entry.get("comparators") or []:
            a = against.get(c.get("reference"))
            if a is None:
                out.append(f"{key}: no power stated against {c.get('reference')}")
            elif method == "region" and not all(latex.val_keys(str(r.get("value") or "")) for r in a.get("rows") or [{}]):
                out.append(f"{key}: the region against {c.get('reference')} lists no rows, or a row prints no value")
            elif method in ("mocks", "analytic") and not a.get("power"):
                out.append(f"{key}: no power value against {c.get('reference')}")
        if method == "region" and not power.get("text"):
            out.append(f"{key}: a region of power is stated in words, as power.text")
    return out


def comparator_problems(rows: dict) -> list[str]:
    """[register.comparator], as far as the public tree shows it: at least one comparator, each a reference key
    with what it predicts."""
    out = []
    for key, entry in rows.items():
        comparators = (entry or {}).get("comparators") or []
        if not comparators:
            out.append(f"{key}: names no comparator")
        for c in comparators:
            if not c.get("reference"):
                out.append(f"{key}: a comparator names no reference")
            if not latex.val_keys(str(c.get("predicts") or "")):
                out.append(f"{key}: the comparator {c.get('reference')} predicts no value: its predicts prints none")
    return out


def code_problems(rows: dict, root: pathlib.Path | None = None) -> list[str]:
    """[register.code]: no registration is frozen until its code is a tagged public release with its DOI and
    commit recorded."""
    out = []
    for key, entry in rows.items():
        if record(key, "frozen", root) is None:
            continue
        code = (entry or {}).get("code") or {}
        out += [f"{key}: frozen with no code {f}" for f in CODE_FIELDS if not code.get(f)]
    return out


def frozen_problems(rows: dict, predictions: dict, root: pathlib.Path | None = None) -> list[str]:
    """[register.frozen]: a frozen registration's entry and prediction hash as frozen, and a deposited one's freeze,
    page and deposit metadata hash as deposited."""
    out = []
    for key, entry in rows.items():
        frozen = record(key, "frozen", root)
        here = folder(key, root)
        if frozen is None:
            if record(key, "deposit", root):
                out.append(f"{key}: deposited with no freeze")
            continue
        if entry_hash(entry) != frozen.get("row_sha256"):
            out.append(f"{key}: the entry changed after it was frozen; a changed prediction is a new registration")
        prediction = predictions.get((entry or {}).get("prediction"))
        if entry_hash(prediction) != frozen.get("prediction_sha256"):
            out.append(f"{key}: its prediction changed after it was frozen")
        missing = [k for k in printed_keys(entry or {}) if k not in (frozen.get("values") or {})]
        if missing:
            out.append(f"{key}: the freeze's snapshot lacks {missing}")
        deposit = record(key, "deposit", root)
        if deposit is None:
            continue
        if file_hash(here / "frozen.json") != deposit.get("frozen_sha256"):
            out.append(f"{key}: the freeze changed after the deposit")
        if deposit.get("form", "page") == "page":
            for name in ("page.pdf", "zenodo.json"):
                path = here / name
                digest = deposit.get(name.replace(".", "_") + "_sha256")
                if not path.exists():
                    out.append(f"{key}: deposited with no {name}")
                elif file_hash(path) != digest:
                    out.append(f"{key}: {name} changed after the deposit")
        if not deposit.get("doi"):
            out.append(f"{key}: deposited with no DOI")
    return out


def order_problems(rows: dict, root: pathlib.Path | None = None) -> list[str]:
    """[register.order]: a registration deposited on or after its data's public date is marked post-data and is a
    measurement."""
    out = []
    for key, entry in rows.items():
        deposit = record(key, "deposit", root)
        if deposit is None:
            continue
        public = as_date(((entry or {}).get("test") or {}).get("public_date"))
        made = as_date(deposit.get("deposited"))
        after = public is not None and made is not None and made >= public
        if bool(deposit.get("post_data")) != after:
            out.append(f"{key}: post_data is {deposit.get('post_data')!r}; deposited {made}, data public {public}")
        if after and entry.get("kind") != "measurement":
            out.append(f"{key}: deposited after its data, so it can only be a measurement")
    return out


def outcome_problems(rows: dict, root: pathlib.Path | None = None) -> list[str]:
    """[register.outcome]: an outcome is recorded only for a deposited registration, names the frozen commit, and
    says what the data said in the registration's own terms."""
    out = []
    for key, entry in rows.items():
        result = record(key, "outcome", root)
        if result is None:
            continue
        if record(key, "deposit", root) is None:
            out.append(f"{key}: an outcome with no deposit")
        if result.get("commit") != ((entry or {}).get("code") or {}).get("commit"):
            out.append(f"{key}: the outcome was computed at {result.get('commit')}, not the frozen commit")
        allowed = VERDICTS.get((entry or {}).get("kind"), ())
        if result.get("verdict") not in allowed:
            out.append(f"{key}: the outcome says {result.get('verdict')!r}, not one of {', '.join(allowed)}")
    return out


def problems(rows: dict, predictions: dict, claims: dict, vals: dict, datasets: set[str],
             root: pathlib.Path | None = None) -> list[str]:
    return (schema_problems(rows, predictions, claims, vals, datasets, root) + reading_problems(rows)
            + power_problems(rows) + comparator_problems(rows) + code_problems(rows, root)
            + frozen_problems(rows, predictions, root) + order_problems(rows, root) + outcome_problems(rows, root))


def main(argv=None) -> int:
    from . import datasets as dataset_records, sources
    parser = argparse.ArgumentParser(prog="python -m repokit.registrations")
    parser.add_argument("action", choices=("check", "status"))
    args = parser.parse_args(argv)
    rows = registry()
    if args.action == "status":
        for key in rows:
            print(f"{status(key, rows):>10}  {key}")
        return 0
    found = problems(rows, sources.predictions(), sources.claims(), sources.values(),
                     {d["key"] for d in dataset_records.registry()})
    for line in found:
        print(line)
    print(f"{len(rows)} registrations, {len(found)} problems")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())
