"""Sets the paper's Unicode mathematics as LaTeX by one table, for the records' statements the displays render and for
the prose the paper is built from.

The records and the prose write their mathematics inline in Unicode: `ker d = {(x, x′) : d(x) = d(x′)}`, `dₖ₊₁ = fₖ ∘
dₖ`, `w̄ Δz̄ = Cov(w, z) + E(w Δz)`. A formula is found as a run of mathematical tokens and set in math mode; every
other piece of the text is set as text. Each character of the text lands in exactly one piece (`segments`), so the
conversion carries every word as it stands and changes none.

The tokens. A Greek letter, a mathematical symbol, a letter carrying a subscript, a superscript, a prime or an accent,
a single Latin letter other than a, A and I, which are English words too, a bold letter, an operator such as `ker` or
`Cov(`, and the few letter strings that are never English words (`dt`, `bc`, `GM`) are mathematical. A number, a, A
and I join a formula only where a symbol, a bracket or a comma ties them to one, and five phrases where the text uses
a or A as a variable with nothing to tie it are listed in `VARIABLES`. A claim key (`theorem.reach.horizon`), a
reference to a part of the paper (`Appendix A`, `Table B1`), an item label (`(b)`), any other word and a character the
table does not know end a formula. Brackets opened inside a formula close inside it, the words between them set as
text in math (`β(lawful) = 0`); a comma joins two formulas only when a single token follows it (`a, b, c`).

The table. Each symbol has one rendering in math mode (`SYMBOLS`, `GREEK`), each script character one in a subscript
or superscript, each accent one command; in text, the dashes, the ellipsis, the section sign and TeX's special
characters have theirs (`TEXT`). A character neither table holds is reported by `unmapped`, never guessed.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

GREEK = {
    "α": r"\alpha", "β": r"\beta", "γ": r"\gamma", "δ": r"\delta", "θ": r"\theta", "ι": r"\iota", "κ": r"\kappa",
    "λ": r"\lambda", "μ": r"\mu", "ν": r"\nu", "ξ": r"\xi", "π": r"\pi", "ρ": r"\rho", "σ": r"\sigma", "τ": r"\tau",
    "φ": r"\varphi", "χ": r"\chi", "ψ": r"\psi", "ω": r"\omega", "Γ": r"\Gamma", "Δ": r"\Delta", "Θ": r"\Theta",
    "Λ": r"\Lambda", "Π": r"\Pi", "Σ": r"\sum", "Φ": r"\Phi", "Ψ": r"\Psi", "Ω": r"\Omega",
}
# U+03C6 is the curled phi, LaTeX's \varphi; Σ is used only as a sum, so it is \sum.
SYMBOLS = {
    "→": r"\to", "⊆": r"\subseteq", "≤": r"\le", "≥": r"\ge", "∘": r"\circ", "×": r"\times", "·": r"\cdot",
    "≼": r"\preceq", "∧": r"\wedge", "∨": r"\vee", "∪": r"\cup", "∩": r"\cap", "∖": r"\setminus", "⌈": r"\lceil",
    "⌉": r"\rceil", "∇": r"\nabla", "∫": r"\int", "∂": r"\partial", "∈": r"\in", "−": "-", "…": r"\dots",
    "½": r"\tfrac{1}{2}", "∗": r"{\ast}", "=": "=", "<": "<", ">": ">", "+": "+", "/": "/", "|": "|", "≠": r"\ne",
}
# The asterisk operator is set as an ordinary symbol where the text puts it, between letters, with no spacing added.
SUBSCRIPTS = dict(zip("₀₁₂₃₄₅₆₇₈₉₊₋ᵢⱼₖₜₘₙₐₑₒₓₛ", "0123456789+-ijktmnaeoxs"))
SUPERSCRIPTS = dict(zip("⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻ᵀⁿ", "0123456789+-Tn"))
PRIMES = {"′": "'", "″": "''"}
ACCENTS = {"̄": r"\bar", "̇": r"\dot", "̂": r"\hat"}
OPERATORS = {"ker": r"\ker", "rate": r"\operatorname{rate}", "cross": r"\operatorname{cross}",
             "Cov": r"\operatorname{Cov}", "Var": r"\operatorname{Var}"}
APPLIED = {"rate", "cross", "Cov", "Var"}  # operators only where a bracket follows: rate(ι), never "its rate"
SYMBOL_WORDS = {"dt", "ab", "bc", "ac", "abc", "GM", "wz"}  # letter strings the text writes only as mathematics
ENGLISH = {"a", "A", "I"}
TEXT = {
    "—": "---", "–": "--", "…": r"\dots{}", "§": r"\S{}", "&": r"\&", "%": r"\%", "#": r"\#", "$": r"\$", "_": r"\_",
    "~": r"\textasciitilde{}", "^": r"\textasciicircum{}", "{": r"\{", "}": r"\}", "\\": r"\textbackslash{}",
    "<": r"\textless{}", ">": r"\textgreater{}", "|": r"\textbar{}",
}
# Letters the text uses as variables where nothing ties them to a formula: each phrase opens on the letter it marks,
# so a phrase is found whatever word stands before it.
VARIABLES = (
    "A, and call a record",
    "A is the grammatical strings",
    "a on the pairs",
    "a checks the line at b",
    "a and the other in",
)
KEY = r"(?:term|identity|theorem|filed|prediction)(?:\.[a-z]+)+"
REFERENCE = (r"(?:Appendix|Appendices|Table|Tables|Figure|Figures|Section|Sections)\s+(?:[A-C]\d?|\d+[a-z]?)"
             r"(?:\s+(?:and|to)\s+(?:[A-C]\d?|\d+[a-z]?))?(?![\w])")
ITEM = r"(?<![\w)′])\((?:a|b|c|i|ii|iii)\)"
MODIFIERS = "".join(SUBSCRIPTS) + "".join(SUPERSCRIPTS) + "".join(PRIMES) + "".join(ACCENTS)
LETTER = "[A-Za-zÀ-ÖØ-öø-ÿ]"  # a Latin letter, accented ones included, as in Thébault
TOKEN = re.compile(
    rf"(?P<sentinel>\ue000\d+\ue001)|(?P<key>{KEY})|(?P<reference>{REFERENCE})|(?P<item>{ITEM})"
    rf"|(?P<decade>\d{{3,4}}s)(?![A-Za-z])|(?P<boldvar>\*\*[A-Za-z]\*\*)|(?P<script>(?<=[A-Za-z0-9′])[_^][A-Za-z0-9]+[{MODIFIERS}]*)"
    rf"|(?P<word>{LETTER}+(?:'{LETTER}+)?[{MODIFIERS}]*)|(?P<number>\d+[{MODIFIERS}]*)"
    rf"|(?P<greek>[{''.join(GREEK)}][{MODIFIERS}]*)|(?P<symbol>[{re.escape(''.join(SYMBOLS))}][{MODIFIERS}]*)"
    rf"|(?P<colon>:)|(?P<open>[(\[{{])|(?P<closing>[)\]}}][{MODIFIERS}]*)|(?P<comma>,)|(?P<space>\s+)"
    rf"|(?P<other>.)", re.S)
PAIRS = {")": "(", "]": "[", "}": "{"}


@dataclass
class Token:
    kind: str
    text: str
    start: int
    math: bool = False      # a mathematical token, which makes a run a formula
    joins: bool = False     # a token that may sit inside a formula: a number, a, A or I, a bracket, a comma, a space


def _tokens(text: str) -> list[Token]:
    """The text's tokens, each marked mathematical, joining, or neither."""
    marked = {m.start() for phrase in VARIABLES for m in re.finditer(r"(?<![\w'])" + re.escape(phrase), text)}
    out = []
    for m in TOKEN.finditer(text):
        token = Token(m.lastgroup, m.group(0), m.start())
        body = token.text.rstrip(MODIFIERS)
        modified = body != token.text
        following = text[m.end():m.end() + 1]
        if token.kind == "word" and text[m.start() - 1:m.start()] == "'":
            pass  # a possessive's s, as in Section 2's
        elif token.kind == "word":
            single = len(body) == 1 and body.isascii()
            if (single and (body not in ENGLISH or modified or m.start() in marked or following == "(")) \
                    or body in SYMBOL_WORDS or (len(body) > 1 and modified) or body == "ker" \
                    or (body in APPLIED and following == "(") \
                    or (single and following == "-" and body not in ENGLISH):
                token.math = True
            elif single:
                token.joins = True
        elif token.kind in ("greek", "symbol", "boldvar", "script"):
            token.math = True
        elif token.kind == "number":
            token.math, token.joins = modified, True
        elif token.kind in ("open", "closing", "comma", "space", "colon"):
            token.joins = True
        out.append(token)
    return out


def _maximal(tokens: list[Token]) -> list[tuple[int, int]]:
    """Every maximal run of tokens that are mathematical or join one, as half-open ranges of indices."""
    runs, i, n = [], 0, len(tokens)
    while i < n:
        if not (tokens[i].math or tokens[i].joins):
            i += 1
            continue
        k = i
        while k < n and (tokens[k].math or tokens[k].joins):
            k += 1
        runs.append((i, k))
        i = k
    return runs


def _split(tokens: list[Token], start: int, end: int) -> list[tuple[int, int]]:
    """A run split at each comma outside its brackets."""
    parts, depth, first = [], 0, start
    for idx in range(start, end):
        t = tokens[idx]
        if t.kind == "open":
            depth += 1
        elif t.kind == "closing":
            depth = max(0, depth - 1)
        elif t.kind == "comma" and depth == 0:
            parts.append((first, idx))
            first = idx + 1
    parts.append((first, end))
    return parts


def _unmatched(tokens: list[Token], start: int, end: int) -> set[int]:
    stack, bad = [], set()
    for idx in range(start, end):
        t = tokens[idx]
        if t.kind == "open":
            stack.append(idx)
        elif t.kind == "closing":
            if stack and tokens[stack[-1]].text == PAIRS[t.text[0]]:
                stack.pop()
            else:
                bad.add(idx)
    return bad | set(stack)


def _juxtaposed(tokens: list[Token], edge: int, inner: int, start: int, end: int) -> bool:
    """A word or number at a formula's edge tied to it by a space alone, beside a letter rather than a symbol."""
    t = tokens[edge]
    if t.math or t.kind not in ("word", "number"):
        return False
    if not (start <= inner < end) or tokens[inner].kind != "space":
        return False
    beyond = inner + (inner - edge)
    return start <= beyond < end and tokens[beyond].kind not in ("symbol", "colon", "comma")


def _trim(tokens: list[Token], start: int, end: int, brackets: bool = True) -> tuple[int, int]:
    """A formula's edges: no space, comma or colon at either end, no bracket whose partner lies outside (unless
    `brackets` is false, before a bracket's words are taken in), and no English letter or number set beside it by a
    space alone."""
    while start < end:
        if tokens[start].kind in ("space", "comma", "colon"):
            start += 1
        elif tokens[end - 1].kind in ("space", "comma", "colon"):
            end -= 1
        elif brackets and start in _unmatched(tokens, start, end):
            start += 1
        elif brackets and end - 1 in _unmatched(tokens, start, end):
            end -= 1
        elif _juxtaposed(tokens, start, start + 1, start, end):
            start += 1
        elif _juxtaposed(tokens, end - 1, end - 2, start, end):
            end -= 1
        else:
            break
    return start, end


def _extend(tokens: list[Token], start: int, end: int) -> int:
    """A bracket opened inside a formula and closed after words makes one formula with the words in it, set as text:
    the end moved to the closing bracket within the sentence, or left where it was."""
    stack = [tokens[i].text for i in sorted(_unmatched(tokens, start, end)) if tokens[i].kind == "open"]
    if not stack:
        return end
    k = end
    while k < len(tokens) and stack:
        t = tokens[k]
        if t.kind in ("sentinel", "key", "reference") or t.text in (".", ";", "*"):
            return end
        if t.kind == "open":
            stack.append(t.text)
        elif t.kind == "closing" and stack[-1] == PAIRS[t.text[0]]:
            stack.pop()
        k += 1
    return k if not stack else end


def _rejoin(tokens: list[Token], runs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    """Two pieces separated by a comma join when the second opens on a lone item, as a list does: a, b, c and
    0, …, 5 and r, τ > 0, never b, (b − a)(N − b); a piece with no formula in it stays text."""
    def follows(prev: tuple[int, int], part: tuple[int, int]) -> bool:
        start, end = part
        between = [t.kind for t in tokens[prev[1]:start]]
        lone = tokens[start].kind != "open" and (end - start == 1 or tokens[start + 1].kind == "space")
        return bool(between) and between[0] == "comma" and set(between[1:]) <= {"space"} and lone

    out: list[tuple[int, int]] = []
    for i, part in enumerate(runs):
        if out and follows(out[-1], part):
            english = part[1] - part[0] == 1 and tokens[part[0]].kind == "word" and not tokens[part[0]].math
            # an English letter after a comma joins only inside a list that goes on: a, b, c, never "F, a proper"
            if not english or (i + 1 < len(runs) and follows(part, runs[i + 1])):
                out[-1] = (out[-1][0], part[1])
                continue
        out.append(part)
    return out


def segments(text: str) -> list[tuple[str, str]]:
    """The text in pieces, each `("math", source)` for a formula or `("text", source)`, in order; joined, the sources
    give back the text."""
    tokens = _tokens(text)
    parts = []
    for start, end in _maximal(tokens):
        for first, last in _split(tokens, start, end):
            first, last = _trim(tokens, first, last, brackets=False)
            if first < last:
                parts.append((first, last))
    runs = [(start, _extend(tokens, start, end)) for start, end in _rejoin(tokens, parts)
            if any(t.math for t in tokens[start:end])]
    merged: list[tuple[int, int]] = []
    for start, end in runs:  # a bracket taken past a later run takes it in
        if merged and start < merged[-1][1]:
            merged[-1] = (merged[-1][0], max(end, merged[-1][1]))
        else:
            merged.append((start, end))
    merged = [edges for edges in (_trim(tokens, start, end) for start, end in merged)
              if edges[0] < edges[1] and any(t.math for t in tokens[edges[0]:edges[1]])]
    pieces, last = [], 0
    for start, end in merged:
        begin, finish = tokens[start].start, tokens[end - 1].start + len(tokens[end - 1].text)
        if begin > last:
            pieces.append(("text", text[last:begin]))
        pieces.append(("math", text[begin:finish]))
        last = finish
    if last < len(text):
        pieces.append(("text", text[last:]))
    return pieces


def _scripts(chars: str) -> str:
    """The LaTeX of the modifiers after a base: accents first, then primes, subscripts and superscripts, in order."""
    out, sub, sup = [], [], []

    def flush():
        if sub:
            out.append("_{" + "".join(sub) + "}")
            sub.clear()
        if sup:
            out.append("^{" + "".join(sup) + "}")
            sup.clear()
    for ch in chars:
        if ch in PRIMES:
            flush()
            out.append(PRIMES[ch])
        elif ch in SUBSCRIPTS:
            if sup:
                flush()
            sub.append(SUBSCRIPTS[ch])
        elif ch in SUPERSCRIPTS:
            sup.append(SUPERSCRIPTS[ch])
    flush()
    return "".join(out)


def _base(body: str, accents: str) -> str:
    for accent in accents:
        body = f"{ACCENTS[accent]}{{{body}}}"
    return body


def _math_token(token: Token) -> str:
    text = token.text
    stripped = text.rstrip(MODIFIERS)
    mods = text[len(stripped):]
    accents = "".join(ch for ch in mods if ch in ACCENTS)
    rest = "".join(ch for ch in mods if ch not in ACCENTS)
    if token.kind == "boldvar":
        return rf"\mathbf{{{text.strip('*')}}}"
    if token.kind == "script":
        return f"{stripped[0]}{{{stripped[1:]}}}" + _scripts(rest)
    if token.kind == "greek":
        return _base(GREEK[stripped], accents) + _scripts(rest)
    if token.kind == "symbol":
        return SYMBOLS[stripped] + _scripts(rest)
    if token.kind == "closing":
        return (r"\}" if stripped == "}" else stripped) + _scripts(rest)
    if token.kind == "open":
        return r"\{" if text == "{" else text
    if token.kind == "comma":
        return ","
    if token.kind == "colon":
        return ":"
    if token.kind == "number":
        return stripped + _scripts(rest)
    if token.kind == "word":
        if stripped in OPERATORS and (stripped not in APPLIED or token.math):
            return OPERATORS[stripped] + _scripts(rest)
        if token.math or len(stripped) == 1:
            letters = stripped if len(stripped) == 1 or stripped in SYMBOL_WORDS else stripped
            return _base(letters, accents) + _scripts(rest)
        return rf"\text{{{stripped}}}"
    raise ValueError(f"no rendering in math for {text!r}")


def math(source: str) -> str:
    """A formula's LaTeX, without the dollar signs."""
    tokens = _tokens(source)
    out: list[str] = []
    for i, token in enumerate(tokens):
        if token.kind == "space":
            prev = tokens[i - 1] if i else None
            nxt = tokens[i + 1] if i + 1 < len(tokens) else None
            # words inside a formula keep their spaces, as text; between mathematical tokens a space is dropped
            if prev and nxt and ((prev.kind == "word" and not prev.math and len(prev.text) > 1)
                                 or (nxt.kind == "word" and not nxt.math and len(nxt.text) > 1)):
                out.append(r"\ ")
            continue
        if token.kind == "colon":
            prev = tokens[i - 1] if i else None
            out.append(r"\colon" if prev is not None and prev.kind != "space" else ":")
            continue
        if token.kind == "symbol" and token.text == "|":
            spaced = i and tokens[i - 1].kind == "space" and i + 1 < len(tokens) and tokens[i + 1].kind == "space"
            out.append(r"\mid" if spaced else "|")
            continue
        if token.kind == "other":
            raise ValueError(f"no rendering in math for {token.text!r} in {source!r}")
        piece = _math_token(token)
        if out and re.search(r"\\[A-Za-z]+$", out[-1]) and re.match(r"[A-Za-z0-9]", piece):
            out.append(" ")
        out.append(piece)
    return "".join(out)


EMPHASIS = re.compile(r"\*\*(?P<bold>[^*]+)\*\*|\*(?P<italic>[^*]+)\*")
SENTINEL = re.compile("\ue000(\\d+)\ue001")

# Author-year citations, as the prose writes them in APA's forms, which the paper prints in numeric ones (`citations`):
# Carnot (1824), Price's (1970), (Clausius, 1850), (Bennett, 1982; Earman &
# Norton, 1999), (Nosek et al., 2015, p. 1422), (Price, 1970; Appendix C). A narrative author is one surname, with its
# particle (de Queiroz) and a second author or et al.; inside brackets an author may run to two words (Royal Society).
SURNAME = r"(?:(?:de|van|von|der) )?[A-Z][A-Za-zÀ-ÖØ-öø-ÿ\-]+"
AUTHORS = rf"{SURNAME}(?:(?: & | and ){SURNAME})?(?: et al\.)?"
YEAR = r"\d{4}(?:/\d{4})?[a-z]?|n\.d\."
NARRATIVE = re.compile(rf"(?<![\w'])(?P<author>{AUTHORS})(?P<possessive>'s)? \((?P<year>{YEAR})\)")
GROUP = re.compile(r"\(([^()]+)\)")
ITEM_CITE = re.compile(rf"^(?P<author>{SURNAME}(?: [A-Z][a-z]+)?(?:(?: & | and ){SURNAME})?(?: et al\.)?), "
                       rf"(?P<year>{YEAR})(?:, (?P<page>p\. \d+(?:–\d+)?))?$")


@dataclass(frozen=True)
class Citation:
    """One citation in the text: where it stands, the works it cites as the text writes them, and its LaTeX."""
    start: int
    end: int
    cites: tuple[str, ...]  # each work as "Author (Year)", the seed list's form
    tex: str


def cite_key(cite: str) -> str:
    """The bibliography key of a work cited as "Author (Year)": each author's surname folded to ASCII lower case and
    joined by hyphens, et al. as etal, then the year, a second year after a hyphen, and n.d. as -nd. Carnot (1824) is
    carnot1824, Chandy & Lamport (1985) chandy-lamport1985, Avery et al. (1944) avery-etal1944, Duhem (1906/1954)
    duhem1906-1954, Royal Society (n.d.) royalsociety-nd."""
    import unicodedata

    m = re.match(r"^(.*) \((.*)\)$", cite)
    if not m:
        raise ValueError(f"not a citation in the form Author (Year): {cite!r}")
    authors, year = m.groups()
    etal = authors.endswith(" et al.")
    names = re.split(r" & | and ", authors[: -len(" et al.")] if etal else authors)
    fold = lambda s: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
    stem = "-".join([fold(n) for n in names] + (["etal"] if etal else []))
    return stem + ("-nd" if year == "n.d." else year.replace("/", "-"))


def citations(source: str, ref=None) -> list[Citation]:
    """Every author-year citation in the text, in order, each set in the numeric form of natbib's commands. A narrative
    one is set by \\citet, which prints the author and the number, Carnot [3], or by \\citeauthor and \\cite where the
    text makes the author possessive, Price's [5]. A bracket of works is set by one \\cite, which prints their numbers
    in one bracket, [1, 4]; one work with its page by \\cite with the page, [4, p. 1422]; several with a page by
    \\citealp inside a bracket of the paper's own, [4, p. 1422; 7]. A bracket that also holds a pointer of the paper's
    own keeps the text's brackets, each run of works set by one \\cite and the pointer by `ref` where one is given, as
    text otherwise, ([5]; Appendix C), so the order and the words stand as written."""
    found: list[Citation] = []
    for m in GROUP.finditer(source):
        items = m.group(1).split("; ")
        parsed = [ITEM_CITE.match(item) for item in items]
        if not any(parsed):
            continue
        cites = tuple(f"{p.group('author')} ({p.group('year')})" for p in parsed if p)
        keys = [cite_key(f"{p.group('author')} ({p.group('year')})") if p else None for p in parsed]
        pages = [p.group("page").replace(". ", ".~") if p and p.group("page") else None for p in parsed]
        if all(parsed) and not any(pages):
            tex = rf"\cite{{{','.join(keys)}}}"
        elif all(parsed) and len(items) == 1:
            tex = rf"\cite[{pages[0]}]{{{keys[0]}}}"
        elif all(parsed):
            tex = "[" + "; ".join(rf"\citealp[{page}]{{{key}}}" if page else rf"\citealp{{{key}}}"
                                  for key, page in zip(keys, pages)) + "]"
        else:
            parts, run = [], []
            for item, key, page in zip(items, keys, pages):
                if key and not page:
                    run.append(key)
                    continue
                if run:
                    parts.append(rf"\cite{{{','.join(run)}}}")
                    run = []
                if key:
                    parts.append(rf"\cite[{page}]{{{key}}}")
                elif ref and re.fullmatch(REFERENCE, item):
                    parts.append(ref(item))
                else:
                    parts.append(_plain(item))
            if run:
                parts.append(rf"\cite{{{','.join(run)}}}")
            tex = "(" + "; ".join(parts) + ")"
        found.append(Citation(m.start(), m.end(), cites, tex))
    taken = [(c.start, c.end) for c in found]
    for m in NARRATIVE.finditer(source):
        if any(a <= m.start() < b for a, b in taken):
            continue
        cite = f"{m.group('author')} ({m.group('year')})"
        key = cite_key(cite)
        tex = rf"\citeauthor{{{key}}}'s~\cite{{{key}}}" if m.group("possessive") else rf"\citet{{{key}}}"
        found.append(Citation(m.start(), m.end(), (cite,), tex))
    return sorted(found, key=lambda c: c.start)


NAMED = re.compile(rf"(?P<key>{KEY})|(?P<reference>{REFERENCE})")


def text(source: str, key=lambda k: rf"\claimref{{{k}}}", ref=None) -> str:
    """A piece of prose's LaTeX: emphasis, quotation marks, claim keys, references to parts of the paper (set by
    `ref` where one is given, as text otherwise) and TeX's special characters."""
    out = []
    last = 0
    for m in NAMED.finditer(source):
        out.append(_plain(source[last:m.start()]))
        if m.group("key"):
            out.append(key(m.group("key")))
        else:
            out.append(ref(m.group("reference")) if ref else _plain(m.group("reference")))
        last = m.end()
    out.append(_plain(source[last:]))
    joined = "".join(out)
    return EMPHASIS.sub(lambda m: rf"\textbf{{{m.group('bold')}}}" if m.group("bold") else rf"\emph{{{m.group('italic')}}}",
                        joined)


def _plain(source: str) -> str:
    out = []
    for i, ch in enumerate(source):
        if ch == '"':
            before = source[i - 1] if i else " "
            out.append("``" if before.isspace() or before in "([{\ue001" else "''")
        elif ch in TEXT:
            out.append(TEXT[ch])
        else:
            out.append(ch)
    return "".join(out)


def protect(source: str, spans: list[tuple[int, int, str]]) -> tuple[str, list[str]]:
    """The text with each span (start, end, its LaTeX) replaced by a sentinel the conversion carries as a word, and
    the LaTeX of each sentinel in order."""
    out, tex, last = [], [], 0
    for start, end, latex_text in sorted(spans):
        if start < last:
            raise ValueError(f"overlapping spans at {start}")
        out.append(source[last:start])
        out.append(f"\ue000{len(tex)}\ue001")
        tex.append(latex_text)
        last = end
    out.append(source[last:])
    return "".join(out), tex


def latex(source: str, key=lambda k: rf"\claimref{{{k}}}", spans: list[tuple[int, int, str]] = (), ref=None) -> str:
    """The text's LaTeX: its citations set by key, each formula in math mode, the rest as text; `spans` are further
    pieces the caller sets itself, each (start, end, its LaTeX), and `ref` sets a reference to a part of the paper. A
    bracket of numbers is tied to the word before it, so no line begins with one."""
    found = [(c.start, c.end, c.tex) for c in citations(source, ref)]
    protected, tex = protect(source, [*found, *spans])
    body = "".join(f"${math(piece)}$" if kind == "math" else text(piece, key, ref)
                   for kind, piece in segments(protected))
    bracket = lambda m: "~" + m.group(1) if tex[int(m.group(2))].startswith((r"\cite{", r"\cite[", "[")) else m.group(0)
    body = re.sub(" ((\\d+))", bracket, body)
    return SENTINEL.sub(lambda m: tex[int(m.group(1))], body)


def unmapped(source: str) -> list[str]:
    """Each character of the text that neither table renders: outside ASCII, not a Latin letter inputenc sets (to the
    end of Latin Extended-B), not a curly quotation mark and not in any table."""
    known = set(GREEK) | set(SYMBOLS) | set(SUBSCRIPTS) | set(SUPERSCRIPTS) | set(PRIMES) | set(ACCENTS) | set(TEXT)
    return sorted({ch for ch in source if ord(ch) > 127 and ch not in known and not (ch.isalpha() and ord(ch) < 0x250)
                   and ch not in "\ue000\ue001\u201c\u201d\u2018\u2019"})
