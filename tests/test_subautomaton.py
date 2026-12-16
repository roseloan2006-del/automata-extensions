"""Tests du sous-automate induit."""

import pytest


def test_sub_automaton_dfa(several_components):
    """On garde « A » et « B » : le mot « ab » reste accepté."""
    sub = several_components.sub_automaton({"A", "B"})
    assert sub.states == frozenset({"A", "B"})
    assert sub.accepts_input("aab")
    assert not sub.accepts_input("aba")


def test_sub_automaton_is_immutable(several_components):
    """Immuabilité : l'automate de départ est inchangé."""
    several_components.sub_automaton({"A"})
    assert len(several_components.states) == 3


def test_sub_automaton_nfa(epsilon_nfa):
    """Le sous-automate d'un NFA garde son type."""
    sub = epsilon_nfa.sub_automaton({"i", "p"})
    assert type(sub) is type(epsilon_nfa)
    assert sub.final_states == frozenset()


def test_sub_automaton_whole_automaton(parity):
    """Cas limite : garder tous les états ne change rien."""
    assert parity.sub_automaton(parity.states).is_equivalent(parity)


def test_sub_automaton_initial_only(one_state):
    """Cas minimal : l'état initial seul."""
    assert one_state.sub_automaton({"q"}).states == frozenset({"q"})


def test_sub_automaton_errors(parity):
    """État inconnu ou état initial absent : ValueError."""
    with pytest.raises(ValueError):
        parity.sub_automaton({"pair", "inconnu"})
    with pytest.raises(ValueError):
        parity.sub_automaton({"impair"})
