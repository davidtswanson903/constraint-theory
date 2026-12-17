"""The generated tables. The table of displays, from the records: every display once, in the order of the registry, which is the
order the paper displays them, each with where an objection to it lands; and every theorem names where its proof is
printed. The tables of received words, from their records in `tables/`: each row rendered unchanged, under its
caption."""
from repokit import sources
from ct import tables, validator


def test_table_b1_lists_every_display_once_in_order():
    """Known solution: the registry's keys in their order."""
    keys = [row[0] for row in tables.displays_table().rows]
    assert keys == list(sources.claims())


def test_an_objection_lands_by_standing():
    """Known solution, by hand: a definition at its adequacy, an identity at its terms, a filed claim at its record, a
    theorem at its proof where it is printed, with its falsifier where a prediction rests on it."""
    predictions = {"prediction.x": {"consumes": ["theorem.b"]}}
    assert tables.contested("term.a", {}, predictions) == "its adequacy"
    assert tables.contested("identity.a", {}, predictions) == "its terms"
    assert tables.contested("filed.a", {}, predictions) == "its record"
    assert tables.contested("theorem.a", {"source": {"printed": "§4"}}, predictions) == "its proof, §4"
    assert tables.contested("theorem.b", {"source": {"printed": "§5"}}, predictions) == "its proof, §5; its falsifier"


def test_every_theorem_names_where_its_proof_is_printed():
    assert not validator.printed_problems(sources.claims()), validator.printed_problems(sources.claims())


def test_a_theorem_printed_nowhere_or_elsewhere_is_found():
    found = validator.printed_problems({"theorem.a": {"section": "§2"},
                                        "theorem.b": {"section": "§2", "source": {"printed": "§3"}},
                                        "theorem.c": {"section": "§2", "source": {"printed": "Appendix A"}},
                                        "term.d": {"section": "§2", "source": {"printed": "§2"}}})
    assert [p.split(":")[0] for p in found] == ["theorem.a", "theorem.b", "term.d"], found


def test_table_1_renders_each_record_under_its_caption_and_its_ledger_column_with_its_records():
    """Known solution: the records file itself, row by row."""
    from repokit.tables import markdown

    gallery = tables.records("gallery")
    table, ledger = tables.gallery_table(gallery), tables.ledger_table(gallery)
    assert table.caption == gallery["caption"] and len(table.rows) == len(gallery["rows"]) == len(ledger.rows)
    text, column = markdown(table), markdown(ledger)
    for row in gallery["rows"]:
        assert "| " + " | ".join(row[f] for f in tables.GALLERY) + " |" in text
        assert f"| {row['theory']} | {row['ledger']} | {'; '.join(row['resting_on'])} |" in column


def test_received_words_keep_their_text_and_take_tex_quotes():
    """Known solution, by hand: a quoted phrase between words, and words with no quotes."""
    from repokit.tables import Table, markdown, tex

    cell = tables.received('a "quoted phrase" & more')
    one = Table(name="t", columns=("A",), align=("l",), rows=((cell,),))
    assert "| a \"quoted phrase\" & more |" in markdown(one)
    assert r"a ``quoted phrase'' \& more \tabularnewline" in tex(one)
    assert tables.received("no quotes") == ("no quotes",)


def test_table_2_renders_each_field_under_its_caption_and_its_instances_join_back_to_their_cells():
    """Known solution: the records file itself; each field's instances, joined as the cell joins them, give its cell."""
    from repokit.tables import markdown

    literatures = tables.records("literatures")
    text, parts = markdown(tables.literatures_table(literatures)), markdown(tables.instances_table(literatures))
    assert text.startswith(literatures["caption"] + "\n\n")
    for row in literatures["rows"]:
        assert f"| {row['field']} | {row['instance']} | {row['step']} |" in text
        assert "; ".join(part["words"] for part in row["instances"]) == row["instance"]
        for part in row["instances"]:
            assert part["cited"] and f"| {row['field']} | {part['words']} | {'; '.join(part['cited'])} |" in parts


def test_a_use_names_its_sections_in_order_each_once():
    """Known solution, by hand: sections by their §, the gallery as §1, the screening block and its neighbours as §7,
    a section named twice listed once, and a use of none naming none."""
    assert tables.sections("§3 qualifier; the dissolution at §6.") == ["§3", "§6"]
    assert tables.sections("gallery and §2, as recruitment.") == ["§1", "§2"]
    assert tables.sections("screening entry 1; §4 consequence 5.") == ["§7", "§4"]
    assert tables.sections("§6's schema or screening-adjacent") == ["§6", "§7"]
    assert tables.sections("clause; §7 roster entry; §7 again") == ["§7"]
    assert tables.sections("none") == []
    assert tables.sections("nowhere in particular") == []


def test_the_differencing_table_renders_every_row_whole_and_each_where_its_use_places_it():
    """Known solution: the records file itself; each row's five fields once in the whole render, and in the render of
    every section its use names and no other, a use of none in none; a withdrawn row its number and heading alone in
    the whole render, and in no section's; and each mark's entries, or none."""
    from repokit.tables import markdown

    differencing = tables.records("differencing")
    whole = markdown(tables.differencing_table(differencing))
    by_section = {t.name: markdown(t) for t in tables.differencing_section_tables(differencing)}
    withdrawn = [row for row in differencing["rows"] if row.get("withdrawn")]
    assert [row["number"] for row in withdrawn] == [17]
    for row in withdrawn:
        line = f"| {row['number']} | {row['interlocutor']} (withdrawn {row['withdrawn']}) |  |  |"
        assert line in whole and not any(line in text for text in by_section.values()), row["number"]
        assert not set(row) - {"number", "group", "interlocutor", "withdrawn"}, row["number"]
    for row in differencing["rows"]:
        if row.get("withdrawn"):
            continue
        named = {"differencing-" + s.replace("§", "s") for s in tables.sections(row["use"])}
        head = f"{row['interlocutor']} [{row['mark']}]" + (f" — {row['note']}" if row.get("note") else "")
        fields = [(name, row[field]) for field, name in tables.DIFFERENCING]
        block = [f"| {row['number']} | {head} | {fields[0][0]} | {fields[0][1]} |"]
        block += [f"|  |  | {name} | {text} |" for name, text in fields[1:]]
        section_block = "\n".join(block) + "\n"
        assert "\n".join(block[:1]) in whole and "\n".join("|  " + line for line in block[1:]) in whole, row["number"]
        assert {n for n, text in by_section.items() if section_block in text} == named, row["number"]
    marks = markdown(tables.marks_table(differencing))
    assert all(f"| {m} | {e} |" in marks for m in tables.ENTRY_MARKS for e in differencing.get(m) or ["none"])


def test_every_generated_file_is_listed_with_a_generator_that_exists_and_what_it_reads():
    """Known solution: the files `make generate` writes, taken from the generator itself, and the validator's report;
    each listed once, its generator a function of the module named, each file it takes in present."""
    import importlib

    from repokit import generate, paths

    rows = tables.renders_table().rows
    listed = [f.strip() for row in rows for f in row[1].split(",")]
    written = [paths.rel(p) for p in generate.outputs()] + ["validator/report.md"]
    assert set(written) <= set(listed), sorted(set(written) - set(listed))
    # a table the paper does not set is listed at the page the composer writes it on, and nothing else is listed
    shown = [f for f in listed if f not in written]
    assert all(f in tables.PAGES.values() and (paths.ROOT / f).is_file() for f in shown), shown
    assert len(set(written)) == len([f for f in listed if f in written])
    modules = {"src/ct/values.py": "ct.values", "tables/__init__.py": "ct.tables", "figures/__init__.py": "ct.figures",
               "disclosure/__init__.py": "ct.disclosure", "src/repokit/equations.py": "repokit.equations"}
    for _, _, generator, reads in rows:
        module, _, function = generator.partition(", ")
        assert (paths.ROOT / module).is_file() and (not function or hasattr(importlib.import_module(modules[module]),
                                                                          function)), generator
        for path in reads.split(", "):
            assert path.startswith("the ") or (paths.ROOT / path.split(" ")[0].rstrip("/")).exists(), path
    named = {row[0]: row[1] for row in rows if row[0]}
    assert named == {"Table III": "tables/table-displays.tex", "Table I": "tables/table-gallery.tex",
                     "Table II": "tables/table-literatures.tex", "Figure 1": "figures/cones-relays.tex",
                     "Figure 2": "figures/two-cuts.tex", "Figure 3": "figures/two-cuts-lattice.tex"}
    # the table of equations, which the paper does not set, is shown in the README beside the table of answers
    assert [row[1] for row in rows if row[2] == "src/repokit/equations.py, table"] == ["README.md"]


def _readme_rows(header: str) -> dict:
    """The README's table under the given header row, as written: each row's cells by the key in its first cell."""
    from repokit import paths

    lines = (paths.ROOT / "README.md").read_text(encoding="utf-8").splitlines()
    out = {}
    for line in lines[lines.index(header) + 2:]:
        if not line.startswith("| "):
            break
        cells = [cell.strip() for cell in line.strip().strip("|").split(" | ")]
        out[cells[0].strip("`")] = cells
    return out


def test_lean_declarations_are_named_by_file_in_the_order_their_evidence_gives():
    """Known solution, by hand: two declarations of one file and one of another, a file named alone, and none."""
    evidence = ["lean:proofs/lean/A.lean::first", "proofs/checks/test_a.py::test_x", "lean:proofs/lean/B.lean::only",
                "lean:proofs/lean/A.lean::second", "lean:proofs/lean/C.lean"]
    assert tables.declarations(evidence) == ("proofs/lean/A.lean (first, second); proofs/lean/B.lean (only); "
                                             "proofs/lean/C.lean")
    assert tables.declarations(["proofs/checks/test_a.py"]) == tables.DASH


def test_the_readme_carries_every_proof_check_and_function_the_paper_points_to():
    """Known solution: the README's table of answers gives every claim each declaration in Lean its evidence names, in
    its file, and the files of its exact checks; every display whose formula the code computes, each function by its
    file; and its table of equations, each such display's checks by another route. By hand: theorem.reach.present,
    proofs/lean/CT/Reach.lean (dist_le_of_fixes, not_fixes_present) and proofs/checks/test_reach.py; term.hold,
    lattice/holds.py (crossings, rate)."""
    from repokit import equations

    answers = _readme_rows("| Claim | In the paper | Lean proof | Exact checks | Computed by | Disclosure |")
    claims = sources.claims()
    assert list(answers) == list(claims)
    for key, row in claims.items():
        lean, checks, computed = answers[key][2], answers[key][3], answers[key][4]
        for ref in row.get("evidence") or []:
            path, _, name = str(ref).removeprefix("lean:").partition("::")
            if str(ref).startswith("lean:"):
                assert path in lean and (not name or name in lean.split(path, 1)[1]), (key, ref)
            else:
                assert path in checks.split(", "), (key, ref)
    for entry in equations.functions():
        computed = answers[entry.label][4]
        assert entry.path in computed and entry.function.rsplit(".", 1)[1] in computed.split(entry.path, 1)[1], entry
    table = _readme_rows("| " + " | ".join(equations.COLUMNS) + " |")
    assert set(table) == {entry.label for entry in equations.functions()}
    for label, tests in equations.check_functions().items():
        assert all(f"`{test.split('::')[-1]}`" in table[label][2] for test, _ in tests), label
    assert answers["theorem.reach.present"][2:4] == [
        "proofs/lean/CT/Reach.lean (dist_le_of_fixes, not_fixes_present)", "proofs/checks/test_reach.py"]
    assert answers["term.hold"][4] == "lattice/holds.py (crossings, rate)"


def test_the_renders_page_lists_every_table_and_figure_the_paper_names_with_its_generator():
    """Known solution, by hand: `tables/renders.md` lists Tables I, II and III and Figures 1, 2 and 3, each with the
    file the paper sets it from and the function that writes it, the displays and the values, and the validator's
    report with its generator."""
    from repokit import paths

    text = (paths.ROOT / "tables" / "renders.md").read_text(encoding="utf-8")
    for line in ("| Table III | tables/table-displays.tex | tables/__init__.py, displays_table |",
                 "| Table I | tables/table-gallery.tex | tables/__init__.py, gallery_table |",
                 "| Table II | tables/table-literatures.tex | tables/__init__.py, literatures_table |",
                 "| Figure 1 | figures/cones-relays.tex | figures/__init__.py, cones_relays |",
                 "| Figure 2 | figures/two-cuts.tex | figures/__init__.py, two_cuts |",
                 "| Figure 3 | figures/two-cuts-lattice.tex | figures/__init__.py, lattice |",
                 "|  | paper/generated/displays.tex | tables/__init__.py, displays_tex |",
                 "|  | paper/generated/values.json, paper/generated/values.tex | src/ct/values.py, values |",
                 "|  | validator/report.md | validator/__main__.py |"):
        assert line in text, line


def test_the_paper_points_to_the_pages_that_carry_the_rest_and_sets_only_the_tables_it_names():
    """Known solution: the paper names the README, `tables/renders.md` and `validator/report.md`, each a file of the
    tree, and the tables it sets are the three it names, Tables 1, 2 and 3."""
    import re

    from repokit import latex, paths

    text = latex.strip_comments(sources.paper()).replace("$/$", "/")
    for name in ("README", "tables/renders.md", "validator/report.md"):
        assert name in text and (paths.ROOT / (name + ".md" if name == "README" else name)).is_file(), name
    assert set(re.findall(r"tables/table-([a-z-]+)\.tex", text)) == {
        f.removeprefix("tables/table-").removesuffix(".tex") for f in tables.paper_names() if f.startswith("tables/")} == {
        "displays", "gallery", "literatures"}


def test_the_names_the_paper_prints_count_tables_and_figures_apart_through_the_appendices():
    """Known solution, a source of the test's own: two tables and a figure in the body, one across both columns, then
    an appendix with a table and a figure, which continue the body's count, so the appendix's are Table III and
    Figure 2, tables in Roman numerals and figures in Arabic; a commented float and a tabular are no float."""
    source = "\n".join([
        r"\begin{table*}[tp]\caption{a}\label{tab:one}\input{../tables/table-one.tex}\end{table*}",
        r"% \begin{figure}\input{../figures/commented.tex}\end{figure}",
        r"\begin{figure*}[tp]\centering\input{../figures/first.tex}\caption{b}\end{figure*}",
        r"\begin{table}[tp]\caption{c}\begin{tabular}{l}x\end{tabular}\input{../tables/table-two.tex}\end{table}",
        r"\appendix",
        r"\begin{figure*}[tp]\input{../figures/second.tex}\caption{d}\end{figure*}",
        r"\begin{table*}[tp]\caption{e}\input{../tables/table-three.tex}\end{table*}"])
    assert tables.paper_names(source) == {"tables/table-one.tex": "Table I", "figures/first.tex": "Figure 1",
                                          "tables/table-two.tex": "Table II", "figures/second.tex": "Figure 2",
                                          "tables/table-three.tex": "Table III"}
    assert [tables.roman(n) for n in (1, 4, 9, 10, 14, 40)] == ["I", "IV", "IX", "X", "XIV", "XL"]


def test_a_section_prints_the_number_the_class_gives_it():
    """Known solution, a manuscript of the test's own: the class numbers the body's sections in Roman numerals in
    their order, so each label the Draft gives a section prints as its place among them; a commented section, an
    appendix's and an unnumbered label stand."""
    source = ("\\section{Method}\\label{sec:0}\n\\section{The object}\\label{sec:2}\n"
              "\\section{A minimal theory}\\label{sec:2a}\n"
              "% \\section{A comment}\\label{sec:9}\n"
              "\\section{The thesis}\\label{sec:3}\n\\appendix\n\\section{Proofs}\\label{sec:7}\n")
    numbers = tables.paper_sections(source)
    assert numbers == {"§0": "§I", "§2": "§II", "§2a": "§III", "§3": "§IV"}
    assert tables.printed("its proof, §2a; §3 and §9, Appendix A", numbers) == "its proof, §III; §IV and §9, Appendix A"

