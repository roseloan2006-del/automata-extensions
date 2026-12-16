"""Tests de la complétion et du complément."""

import pytest

WORDS = ["", "a", "b", "ab", "ba", "abb", "aab"]


def test_complete_adds_sink(partial):
    assert not partial.is_complete()
    completed = partial.complete()
    assert completed.is_complete()
    assert "puits" in completed.states
    assert "puits" not in completed.final_states
    for word in WORDS:
        assert completed.accepts_input(word) == partial.accepts_input(word)


def test_complete_is_identity_when_complete(parity):
    assert parity.is_complete()
    assert parity.complete() is parity


def test_complete_does_not_modify_original(partial):
    partial.complete()
    assert partial.states == {"0", "1", "2"}


def test_complete_refuses_existing_sink_name(partial):
    with pytest.raises(ValueError):
        partial.complete(sink="0")


def test_complement_classical(parity):
    other = parity.complemented()
    for word in WORDS:
        assert other.accepts_input(word) != parity.accepts_input(word)


def test_complement_of_partial_automaton(partial):
    other = partial.complemented()
    for word in WORDS:
        assert other.accepts_input(word) != partial.accepts_input(word)


def test_complement_of_empty_language_accepts_everything(empty_language):
    other = empty_language.complemented()
    assert all(other.accepts_input(w) for w in ["", "a", "aa", "aaa"])


def test_complement_of_one_state(one_state):
    other = one_state.complemented()
    assert not any(other.accepts_input(w) for w in ["", "a", "aa"])
