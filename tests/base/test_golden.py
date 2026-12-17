"""Golden outputs pin each experiment's logic, and the stored results follow it."""
from types import SimpleNamespace

from repokit import golden, sources


def test_golden_outputs_hold():
    problems = [p for name, module in golden.experiments().items() for p in golden.check_golden(name, module)]
    assert not problems, problems


def test_stored_results_follow_current_logic():
    problems = [p for name in golden.experiments() for grade in golden.stored_grades(name)
                for p in golden.check_provenance(name, grade)]
    assert not problems, problems


def test_every_grade_shares_the_golden_keys():
    wrong = [name for name, module in golden.experiments().items()
             if not golden.grades_share_keys(module) or set(module.CONFIGS) - set(golden.GRADES)]
    assert not wrong, f"every grade runs the golden configuration's code path, under a known grade name: {wrong}"


def test_printed_grades_are_stored(paper):
    chosen = sources.numbers_from()
    missing = [f"{name}: {grade}" for name, grade in chosen.items() if not golden.grade_path(name, grade).exists()]
    unnamed = [grade for grade in set(chosen.values()) if grade not in paper]
    assert not missing, f"the surfaces print grades that are not stored: {missing}"
    assert not unnamed, f"the paper does not name the grade its numbers come from: {unnamed}"


def test_reproduce_compares_and_writes_nothing(tmp_path, monkeypatch):
    monkeypatch.setattr(golden.paths, "RESULTS", tmp_path)
    experiment = SimpleNamespace(CONFIGS={"full": {"x": 2.0}, "golden": {"x": 1.0}},
                                 run=lambda config: {"y": config["x"] ** 2, "residual": 1e-9}, NOISE=("residual",))
    experiment.CONFIGS["quick"] = experiment.CONFIGS["full"]
    assert golden.reproduction_differences("toy", experiment, {"y": 4.0, "residual": 5e-9, "_provenance": {}}) == []
    assert golden.reproduction_differences("toy", experiment, {"y": 4.1, "residual": 0.0})
    assert list(tmp_path.iterdir()) == []


def test_a_run_told_where_hands_over_its_result_with_a_receipt(tmp_path, monkeypatch):
    """With REPOKIT_RESULTS_FROM naming a variable that holds a directory, a run leaves its result there with a
    receipt: the result's hash, the commit named by REPOKIT_COMMIT_FROM, and the hashes of the code it ran. The run is
    a toy experiment of the test's own, so the hand-over is checked whether or not the work has experiments."""
    import hashlib
    import json

    (tmp_path / "experiments").mkdir()
    source = tmp_path / "experiments" / "toy.py"
    source.write_text("CONFIGS = {}\n", encoding="utf-8")
    module = SimpleNamespace(__file__=str(source))
    results, out = tmp_path / "results", tmp_path / "out"
    (results / "quick").mkdir(parents=True)
    (results / "quick" / "toy.json").write_text('{"y": 4.0}\n', encoding="utf-8")
    monkeypatch.setattr(golden.paths, "RESULTS", results)
    tree_rel = golden.paths.rel
    monkeypatch.setattr(golden.paths, "rel", lambda p: p.resolve().relative_to(tmp_path).as_posix()
                        if p.resolve().is_relative_to(tmp_path) else tree_rel(p))
    monkeypatch.setenv("WHERE_RESULTS_GO", str(out))
    monkeypatch.setenv("WHICH_COMMIT", "0123abc")
    monkeypatch.setenv("REPOKIT_RESULTS_FROM", "WHERE_RESULTS_GO")
    monkeypatch.setenv("REPOKIT_COMMIT_FROM", "WHICH_COMMIT")
    monkeypatch.setenv("REPOKIT_TAKEN", "remote")
    assert golden.hand_over("toy", "quick", module) == out
    result = (out / "toy.quick.json").read_bytes()
    receipt = json.loads((out / "toy.quick.receipt.json").read_text(encoding="utf-8"))
    assert receipt["result_sha256"] == hashlib.sha256(result).hexdigest()
    assert receipt["commit"] == "0123abc" and receipt["taken"] == "remote"
    assert any(path.endswith("experiments/toy.py") for path in receipt["sources"])
    monkeypatch.delenv("REPOKIT_RESULTS_FROM")
    assert golden.hand_over("toy", "quick", module) is None


def test_a_named_key_takes_its_own_tolerance():
    """A key with its own tolerance is compared under it, with everything beneath it; the rest keep the module's."""
    old = {"fits": [{"limit": 1.0}], "depth": 1.0}
    new = {"fits": [{"limit": 1.0005}], "depth": 1.0005}
    found = golden.differences(new, old, 1e-6, 1e-9, "x", frozenset(), {"fits": {"rtol": 1e-3, "atol": 1e-9}})
    assert found == ["x.depth: 1.0005, stored 1.0"], found


def test_a_work_without_experiments_has_none(monkeypatch):
    """Known solution: a work whose package has no experiments package runs none."""
    from repokit import paths

    monkeypatch.setattr(paths, "package", lambda: "a_package_no_work_has")
    assert golden.experiments() == {}


def test_reproducing_no_experiment_says_so(monkeypatch, capsys):
    """Known solution: with no experiment at the grade, reproduce passes and says that nothing was reproduced, so a
    copy's checks always print a last line."""
    monkeypatch.setattr(golden, "experiments", lambda: {})
    assert golden.reproduce("quick", []) == 0
    assert "nothing is reproduced" in capsys.readouterr().out
