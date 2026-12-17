"""Every registration keeps its rules: its entry resolves, its kill states its power, its code is released before it
is frozen, and nothing frozen or deposited has moved since. A repository with no registration has nothing to check."""
import pytest

from repokit import datasets, registrations


@pytest.fixture(scope="module")
def rows():
    return registrations.registry()


def test_registrations_resolve(rows, predictions, claims, values):
    found = registrations.schema_problems(rows, predictions, claims, values, {d["key"] for d in datasets.registry()})
    assert not found, found


def test_every_predicted_value_names_its_reading(rows):
    found = registrations.reading_problems(rows)
    assert not found, found


def test_a_kill_states_its_power(rows):
    found = registrations.power_problems(rows)
    assert not found, found


def test_every_registration_names_a_comparator(rows):
    found = registrations.comparator_problems(rows)
    assert not found, found


def test_nothing_freezes_before_its_code_is_released(rows):
    found = registrations.code_problems(rows)
    assert not found, found


def test_nothing_frozen_or_deposited_has_moved(rows, predictions):
    found = registrations.frozen_problems(rows, predictions)
    assert not found, found


def test_a_registration_after_its_data_is_a_measurement(rows):
    found = registrations.order_problems(rows)
    assert not found, found


def test_outcomes_are_computed_with_the_frozen_commit(rows):
    found = registrations.outcome_problems(rows)
    assert not found, found
