"""Every claim key and prediction key in the paper resolves, and every claim, and every checked prediction, names
evidence that exists: a test, or a Lean declaration. Evidence still owed is listed as owed, not as evidence.
Predictions stand apart from claims: a prediction rests on claims, and no claim rests on a prediction."""
import ast
import re

from repokit import latex, paths, sources
from repokit.lean import evidence_list

STATUSES = {"checked", "stated", "open"}
PREDICTION_STATUSES = {"open", "checked"}
STANDINGS = {"derived", "stated", "measured", "fixed by comparison"}


def _exists(reference: str) -> bool:
    if reference.startswith("lean:"):
        path, _, declaration = reference[len("lean:"):].partition("::")
        file = paths.ROOT / path
        return file.is_file() and re.search(rf"\b(?:theorem|lemma|def)\s+{re.escape(declaration)}\b",
                                             file.read_text(encoding="utf-8")) is not None
    path, _, function = reference.partition("::")
    file = paths.ROOT / path
    if not file.is_file():
        return False
    return function in {n.name for n in ast.parse(file.read_text(encoding="utf-8")).body if isinstance(n, ast.FunctionDef)}


def test_paper_claim_keys_resolve(paper, claims):
    unknown = sorted(set(latex.claim_keys(paper)) - set(claims))
    assert not unknown, f"claim keys in the paper with no row in data/claims.yaml: {unknown}"


def test_paper_prediction_keys_resolve(paper, predictions):
    unknown = sorted(set(latex.prediction_keys(paper)) - set(predictions))
    assert not unknown, f"prediction keys in the paper with no entry in data/predictions.yaml: {unknown}"


def test_prediction_evidence_exists(predictions):
    problems = []
    for key, entry in predictions.items():
        if not entry.get("statement"):
            problems.append(f"{key}: no statement")
        if entry.get("status") not in PREDICTION_STATUSES:
            problems.append(f"{key}: status {entry.get('status')!r}, not open or checked")
        if entry.get("status") == "checked" and not evidence_list(entry):
            problems.append(f"{key}: checked, with no evidence")
        problems += [f"{key}: no such evidence {e}" for e in evidence_list(entry) if not _exists(e)]
    assert not problems, problems


def test_predictions_stand_apart_from_claims(predictions, claims):
    problems = [f"{key}: in both registries" for key in sorted(set(predictions) & set(claims))]
    for key, entry in predictions.items():
        uses = sources.uses(entry)
        if not uses:
            problems.append(f"{key}: rests on no claim")
        problems += [f"{key}: uses {used}, which is no claim" for used in uses if used not in claims]
    problems += [f"{key}: a claim uses the prediction {used}" for key, claim in claims.items()
                 for used in sources.uses(claim) if used in predictions]
    assert not problems, problems


PART = re.compile(r"^(?:§(\d+[a-z]?)|Appendix ([A-Z]))$")


def printed_label(where) -> str | None:
    """The label of the part of the paper a record names as printing its proof: §2a is sec:2a, Appendix A is app:a."""
    found = PART.match(str(where or ""))
    if not found:
        return None
    return f"sec:{found.group(1)}" if found.group(1) else f"app:{found.group(2).lower()}"


def test_derived_claims_carry_their_proofs(paper, claims):
    """A derived claim's proof is printed in full in the paper, so a reader needs neither the formal proof nor the
    repository to follow it: in the part its record names, under its source's `printed` for a theorem, or `unfolded`
    for an identity unfolded beside its display, the section that displays it or an appendix. The paper labels that
    part, an appendix's label standing after the appendices begin. This work prints most of its proofs where it states
    them, so the check takes in each record's part rather than asking for an appendix. The template's worked example has
    no part of the work's, so the check waits while the paper is the example."""
    if latex.is_example(paper):
        return
    labels = set(re.findall(r"\\label\{((?:sec|app):[^}]*)\}", latex.strip_comments(paper)))
    in_appendix = latex.appendix_labels(paper)
    missing = []
    for key, claim in claims.items():
        if claim.get("standing") != "derived":
            continue
        source = claim.get("source") or {}
        where = source.get("printed") or source.get("unfolded")
        label = printed_label(where)
        if label is None or label not in labels or (label.startswith("app:") and label not in in_appendix):
            missing.append(f"{key}: {where or 'printed nowhere'}")
    assert not missing, f"a derived claim names the part of the paper that prints its proof in full: {missing}"


def test_the_part_a_proof_is_printed_in_is_read_from_its_record():
    """Known solutions: a section and an appendix as a record names them, and a place the paper has no label for."""
    assert printed_label("§2a") == "sec:2a" and printed_label("§4") == "sec:4"
    assert printed_label("Appendix A") == "app:a" and printed_label("Appendix C") == "app:c"
    assert printed_label("the repository") is None and printed_label(None) is None


def test_claim_evidence_exists(claims):
    problems = []
    for key, claim in claims.items():
        if claim.get("status") not in STATUSES:
            problems.append(f"{key}: status {claim.get('status')!r}")
        if claim.get("standing") and claim["standing"] not in STANDINGS:
            problems.append(f"{key}: standing {claim['standing']!r}")
        if claim.get("status") == "checked" and not evidence_list(claim):
            problems.append(f"{key}: checked, with no evidence")
        problems += [f"{key}: no such evidence {e}" for e in evidence_list(claim) if not _exists(e)]
    assert not problems, problems


def test_the_worked_example_is_told_from_the_works_own_paper():
    """Known solutions: the template's worked example carries its marker, and a work's own paper does not."""
    # the marker word taken from the check itself, so this file carries none for a release to refuse on
    marker = latex.EXAMPLE_MARKER.pattern.replace("\\b", "")
    assert latex.is_example(f"% {marker}: example paper; replace every section with the work's own.\n\\section{{A}}")
    assert not latex.is_example("\\section{Introduction}\\label{sec:intro}\nThe work's own paper.")


def test_the_appendices_are_found_whichever_way_the_class_opens_them():
    r"""Known solutions: a label after `\appendix` and one inside the appendix package's `appendices` environment, as a
    journal class writes them, are both where a reader finds a proof in full; a label of the body is neither."""
    article = r"\section{A}\label{sec:a}\appendix\section{P}\label{app:p}"
    journal = r"\section{A}\label{sec:a}\begin{appendices}\section{P}\label{app:p}\end{appendices}"
    assert latex.appendix_labels(article) == latex.appendix_labels(journal) == {"app:p"}
    assert latex.appendix_labels(r"\section{A}\label{sec:a}") == set()
