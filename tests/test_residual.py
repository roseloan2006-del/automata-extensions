"""Tests de l'automate résiduel."""

import pytest

from automata_extensions.regex import parse


@pytest.mark.parametrize("nom", [
    "parity", "messy", "redundant", "partial", "one_state",
])
def test_residual_same_language(nom, request):
    """Cas classiques et limites : le langage ne change pas."""
    dfa = request.getfixturevalue(nom)
    residuel = dfa.residual_automaton()
    assert dfa.is_equivalent(residuel.determinize())


def test_residual_never_bigger_than_minimal(parity, redundant):
    """Les états premiers sont au plus ceux du DFA minimal (plus « init »)."""
    for dfa in (parity, redundant):
        residuel = dfa.residual_automaton()
        assert len(residuel.states) <= len(dfa.minimized().states) + 1


def test_residual_smaller_than_minimal_dfa():
    """Le 3e symbole avant la fin est « a » : 8 états, 5 pour le RFSA."""
    dfa = parse("(a|b)*a(a|b)(a|b)").to_dfa({"a", "b"})
    residuel = dfa.residual_automaton()
    assert len(dfa.minimized().states) == 8
    assert len(residuel.states) == 5
    assert dfa.is_equivalent(residuel.determinize())


def test_residual_empty_language(empty_language):
    """Cas vide : le résiduel vide est composé, aucun état premier."""
    residuel = empty_language.residual_automaton()
    assert residuel.states == {"init"}
    assert not residuel.accepts_input("")
    assert not residuel.accepts_input("a")
