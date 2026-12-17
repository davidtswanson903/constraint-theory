"""The one table setting the paper's Unicode mathematics as LaTeX, and the citations set by key, each against a known
solution written out by hand: the formula as LaTeX sets it, the pieces a sentence falls into, the key of a citation."""
from ct import notation


def test_formulas_are_set_as_written_out_by_hand():
    """Known solutions: each formula's LaTeX, written out by hand from the table."""
    cases = {
        "ker d = {(x, x′) : d(x) = d(x′)}": r"\ker d=\{(x,x'):d(x)=d(x')\}",
        "d: X → Y": r"d\colon X\to Y",
        "dₖ₊₁ = fₖ ∘ dₖ": r"d_{k+1}=f_{k}\circ d_{k}",
        "w̄ Δz̄ = Cov(w, z) + E(w Δz)": r"\bar{w}\Delta\bar{z}=\operatorname{Cov}(w,z)+E(w\Delta z)",
        "g_rr = (1 − r_s/r)⁻¹": r"g_{rr}=(1-r_{s}/r)^{-1}",
        "K = R_abcd R^abcd = 12 r_s²/r⁶": r"K=R_{abcd}R^{abcd}=12r_{s}^{2}/r^{6}",
        "{a | bc}": r"\{a\mid bc\}",
        "|x − s| ≤ 1": r"|x-s|\le 1",
        "⌈ρ(s′, s)/r⌉ − 1": r"\lceil\rho(s',s)/r\rceil-1",
        "d∗Rᵢ = d′∗R′ᵢ": r"d{\ast}R_{i}=d'{\ast}R'_{i}",
        "**B** = ∇ × **A**": r"\mathbf{B}=\nabla\times\mathbf{A}",
        "Σⱼ aⱼᵢ = 1": r"\sum_{j}a_{ji}=1",
        "m(θ̂(R))": r"m(\hat{\theta}(R))",
        "β(lawful) = 0": r"\beta(\text{lawful})=0",
    }
    for source, tex in cases.items():
        assert notation.math(source) == tex, (source, notation.math(source))


def test_a_sentence_falls_into_text_and_formulas_and_keeps_every_character():
    """Known solutions: which pieces are formulas, the English a and A left as words unless a symbol, a bracket, a
    comma or a listed phrase ties them to one, and a key, a reference to a part of the paper and an item label left
    as text."""
    def formulas(text):
        pieces = notation.segments(text)
        assert "".join(source for _, source in pieces) == text
        return [source for kind, source in pieces if kind == "math"]

    assert formulas("Its admitted class is A = v⁻¹(1).") == ["A = v⁻¹(1)"]
    assert formulas("the course a, b, c at a budget of one") == ["a, b, c"]
    assert formulas("Take sites 0, …, 5 on a line") == ["0, …, 5"]
    assert formulas("lines at a < b, the line at b checks the line at a on the pairs") == ["a < b", "b", "a"]
    assert formulas("bounds r, τ > 0 such that") == ["r, τ > 0"]
    assert formulas("above b, (b − a)(N − b) of them") == ["b", "(b − a)(N − b)"]
    assert formulas("call a record k-time when") == ["k"]
    assert formulas("theorem.reach.mediation (a) and Appendix A and Section 2's") == []
    assert formulas("A(F) = {h : h(t + 1) = F(h(t)) for every t < T}") == ["A(F) = {h : h(t + 1) = F(h(t)) for every t < T}"]
    assert formulas("Psychologists of the 1940s spoke") == []


def test_a_citation_is_set_by_its_key():
    """Known solutions: the key derived from the author-year form, and each form of citation set in natbib's numeric
    forms, pages and pointers kept, a bracket of numbers tied to the word before it."""
    assert notation.cite_key("Carnot (1824)") == "carnot1824"
    assert notation.cite_key("Chandy & Lamport (1985)") == "chandy-lamport1985"
    assert notation.cite_key("Avery et al. (1944)") == "avery-etal1944"
    assert notation.cite_key("Duhem (1906/1954)") == "duhem1906-1954"
    assert notation.cite_key("Royal Society (n.d.)") == "royalsociety-nd"
    assert notation.cite_key("Smart & Thébault (2015)") == "smart-thebault2015"
    assert notation.cite_key("de Queiroz (2007)") == "dequeiroz2007"
    assert notation.latex("Carnot (1824) derived it (Clausius, 1850).") == r"\citet{carnot1824} derived it~\cite{clausius1850}."
    assert notation.latex("Price's (1970) equation") == r"\citeauthor{price1970}'s~\cite{price1970} equation"
    assert notation.latex("as shown (Lamport, 1978; Chandy & Lamport, 1985)") == \
        r"as shown~\cite{lamport1978,chandy-lamport1985}"
    assert notation.latex("checking (Nosek et al., 2015, p. 1422)") == r"checking~\cite[p.~1422]{nosek-etal2015}"
    assert notation.latex("(Nosek et al., 2015, p. 1422; Price, 1970)") == \
        r"[\citealp[p.~1422]{nosek-etal2015}; \citealp{price1970}]"
    assert notation.latex("the equation (Price, 1970; Appendix C)") == r"the equation (\cite{price1970}; Appendix C)"
    assert notation.latex("(Price, 1970; Appendix C)", ref=lambda r: r.replace(" ", "~\\ref{app:") + "}") == \
        r"(\cite{price1970}; Appendix~\ref{app:C})"
    assert notation.latex("MacCorquodale and Meehl (1948) drew") == r"\citet{maccorquodale-meehl1948} drew"


def test_text_is_set_with_its_marks_and_a_character_the_table_lacks_is_reported():
    """Known solutions: emphasis, quotation marks, dashes and keys in text; a character outside the table listed."""
    assert notation.latex('A *hold* is "kept" — see theorem.hold.budget.') == \
        r"A \emph{hold} is ``kept'' --- see \claimref{theorem.hold.budget}."
    assert notation.unmapped("ℵ₀ and ⊕") == ["ℵ", "⊕"]
    assert notation.unmapped("Thébault, Lemaître, x ≤ y") == []
