"""One Python version: the one pyproject.toml requires, and an older one is refused. The public tree carries no
workflow of its own; the private root's runs that version, which its own checks hold."""
import pytest

import repokit


def test_an_older_python_is_refused(tmp_path):
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text('[project]\nrequires-python = ">=3.14"\n', encoding="utf-8")
    with pytest.raises(SystemExit, match="needs Python 3.14 or later"):
        repokit.require_python((3, 10), pyproject)
    repokit.require_python((3, 14), pyproject)
