"""Tests des états accessibles, coaccessibles et utiles, et de l'émondage."""

import pytest

WORDS = ["", "a", "b", "ab", "ba", "aab"]


def test_classical_all_states_useful(parity):
    assert parity.accessible_states() == {"pair", "impair"}
    assert parity.coaccessible_states() == {"pair", "impair"}
    assert parity.useful_states() == {"pair", "impair"}
    assert parity.is_trim()


def test_results_are_frozensets(parity):
    assert isinstance(parity.accessible_states(), frozenset)
    assert isinstance(parity.coaccessible_states(), frozenset)
    assert isinstance(parity.useful_states(), frozenset)


def test_inaccessible_and_dead_states(messy):
    assert messy.accessible_states() == {"0", "1", "mort"}
    assert messy.coaccessible_states() == {"0", "1", "isole"}
    assert messy.useful_states() == {"0", "1"}
    assert not messy.is_trim()


def test_trim_removes_useless_states(messy):
    trimmed = messy.trim()
    assert trimmed.states == {"0", "1"}
    assert trimmed.is_trim()
    for word in WORDS:
        assert trimmed.accepts_input(word) == messy.accepts_input(word)


def test_trim_does_not_modify_original(messy):
    messy.trim()
    assert "mort" in messy.states


def test_one_state(one_state):
    assert one_state.useful_states() == {"q"}
    assert one_state.is_trim()
    assert one_state.trim().states == {"q"}


def test_empty_language_keeps_only_initial_state(empty_language):
    assert empty_language.useful_states() == frozenset()
    trimmed = empty_language.trim()
    assert trimmed.states == {"q0"}
    assert trimmed.is_trim()
    assert not empty_language.is_trim()


def test_is_accessible_and_is_coaccessible(messy):
    assert messy.is_accessible("mort")
    assert not messy.is_accessible("isole")
    assert messy.is_coaccessible("isole")
    assert not messy.is_coaccessible("mort")


def test_reachable_from_a_given_state(messy):
    assert messy.reachable_from("isole") == {"isole", "1"}
    assert messy.reachable_from("mort") == {"mort"}
    assert messy.reachable_from("0") == {"0", "1", "mort"}


def test_unknown_state_raises(messy):
    methods = (
        messy.is_accessible,
        messy.is_coaccessible,
        messy.reachable_from,
    )
    for method in methods:
        with pytest.raises(ValueError):
            method("inconnu")


def test_nfa_follows_epsilon_transitions(epsilon_nfa):
    assert epsilon_nfa.accessible_states() == {"i", "p", "q"}
    assert epsilon_nfa.is_trim()
