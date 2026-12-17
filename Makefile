# Every target runs from this directory with nothing outside it.
#   make validate   the validator: every check of the disclosure as one command, writing validator/report.md
#   make check      the checks: generated files and the validator's report current, the tests and the exact checks
#   make generate   regenerate the generated files: the values, the tables, the paper's parts and the report
#   make lean       build the Lean proofs in proofs/lean and rewrite the stored report the checks take in; Mathlib
#                   comes built with the project's packages, so the build fetches no cache
#   make paper      build the paper, paper/paper.pdf, in REVTeX 4.2 with its bibliography style apsrev4-2, both
#                   shipped with TeX Live and MiKTeX
#   make scholar    build the paper's copy for Google Scholar, paper/scholar.pdf, from paper/scholar.tex where the
#                   paper has one: paper.tex unchanged under the few changes that file lists; git ignores the copy
#   make run GRADE=g [EXP=x], make golden EXP=x, make reproduce, make results
#                   an experiment's grades and golden output; the work has no experiment, so they run none
# The interpreter: PYTHON if given, else this directory's .venv, else python on the path.
VENV_PYTHON := $(firstword $(wildcard $(CURDIR)/.venv/bin/python $(CURDIR)/.venv/Scripts/python.exe))
PYTHON ?= $(or $(VENV_PYTHON),python)
export PYTHONPATH := src

.PHONY: install validate generate check test paper scholar figures lean results run golden reproduce

install:
	$(PYTHON) -m pip install -e ".[dev]"

validate:
	$(PYTHON) -m ct.validator

generate:
	$(PYTHON) -m repokit.generate
	$(PYTHON) -m ct.validator

check:
	$(PYTHON) -m repokit.generate --check
	$(PYTHON) -m ct.validator --check
	$(PYTHON) -m pytest -q

test:
	$(PYTHON) -m pytest -q

results:
	$(PYTHON) -m repokit.golden run paper

run:
	$(PYTHON) -m repokit.golden run $(or $(GRADE),paper) $(EXP)

golden:
	$(PYTHON) -m repokit.golden pin $(EXP)

reproduce:
	$(PYTHON) -m repokit.golden reproduce $(or $(GRADE),quick) $(EXP)

paper: generate figures
	cd paper && pdflatex -interaction=nonstopmode paper.tex
	-cd paper && bibtex paper
	cd paper && for pass in 1 2 3; do pdflatex -interaction=nonstopmode paper.tex || exit 1; grep -q "Rerun to get cross-references" paper.log || break; done

scholar: generate figures
	@test -f paper/scholar.tex || { echo "paper/scholar.tex is absent: this paper has no Scholar copy"; exit 1; }
	cd paper && pdflatex -interaction=nonstopmode scholar.tex
	-cd paper && bibtex scholar
	cd paper && for pass in 1 2 3; do pdflatex -interaction=nonstopmode scholar.tex || exit 1; grep -q "Rerun to get cross-references" scholar.log || break; done

figures:
	$(PYTHON) -m repokit.figures

lean:
	cd proofs/lean && lake build
	$(PYTHON) -m repokit.lean report
	$(PYTHON) -m repokit.generate
