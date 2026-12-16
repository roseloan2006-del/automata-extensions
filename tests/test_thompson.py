"""Tests de la construction de Thompson."""

import pytest

from automata_extensions.regex import parse


@pytest.mark.parametrize("texte", [
    "a", "()", "a|b", "ab", "a*", "(a|b)*abb", "a(b|())*", "(ab)*|b",
])
def test_thompson_same_language_as_derivatives(texte):
    """Thompson et dérivées donnent le même langage."""
    alphabet = {"a", "b"}
    regex = parse(texte)
    nfa = regex.to_nfa(alphabet)
    assert nfa.determinize().is_equivalent(regex.to_dfa(alphabet))


def test_thompson_has_epsilon_transitions():
    """L'automate de Thompson contient des ε-transitions."""
    nfa = parse("a|b").to_nfa()
    assert any(symbol == "" for _, _, symbol in nfa.iter_transitions())


def test_thompson_single_final_state():
    """Cas minimal : une lettre donne deux états et un seul final."""
    nfa = parse("a").to_nfa()
    assert len(nfa.states) == 2
    assert len(nfa.final_states) == 1
    assert nfa.accepts_input("a")
    assert not nfa.accepts_input("")


def test_thompson_size_is_linear():
    """La taille reste au plus 2 fois celle de l'expression, plus 2."""
    texte = "(a|b)*abb"
    assert len(parse(texte).to_nfa().states) <= 2 * len(texte) + 2


def test_thompson_unknown_letter():
    """Une lettre hors de l'alphabet est refusée."""
    with pytest.raises(ValueError):
        parse("ac").to_nfa({"a", "b"})
