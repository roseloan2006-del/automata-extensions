"""Tests de l'élimination d'états et des noms de l'énoncé."""

import pytest

from automata_extensions.regex import parse


def test_elimination_equivalent_to_automaton(parity):
    """L'expression trouvée reconnaît le même langage."""
    expr = parity.to_regex("elimination")
    assert parity.is_equivalent(parse(expr).to_dfa({"a", "b"}))


def test_elimination_agrees_with_arden(messy, parity):
    """Les deux méthodes donnent des expressions équivalentes."""
    for dfa in (messy, parity):
        a = parse(dfa.to_regex("arden")).to_dfa({"a", "b"})
        b = parse(dfa.to_regex("elimination")).to_dfa({"a", "b"})
        assert a.is_equivalent(b)


def test_elimination_empty_language(empty_language):
    """Cas vide : pas d'expression."""
    assert empty_language.to_regex_elimination() is None
    assert empty_language.to_regex("elimination") == "∅"


def test_elimination_one_state(one_state):
    """Cas minimal : un état avec une boucle donne « a* »."""
    assert one_state.to_regex("elimination") == "a*"


def test_elimination_on_nfa(epsilon_nfa):
    """L'élimination marche aussi sur un NFA avec ε-transitions."""
    expr = epsilon_nfa.to_regex("elimination")
    alphabet = set(epsilon_nfa.input_symbols)
    assert epsilon_nfa.determinize().is_equivalent(
        parse(expr).to_dfa(alphabet)
    )


def test_unknown_method(parity):
    """Une méthode inconnue est refusée."""
    with pytest.raises(ValueError):
        parity.to_regex("magie")


def test_run_summary(parity):
    """`run` résume le chemin et le verdict."""
    assert parity.run("ab") == "pair → impair → impair → refusé"
    assert parity.run("aa") == "pair → impair → pair → accepté"


def test_names_of_the_statement(parity, messy):
    """Les noms de l'énoncé renvoient les mêmes résultats."""
    assert parity.language_equals(parity)
    assert parity.language_subset(parity)
    assert not parity.language_disjoint(parity)
    assert parity.is_isomorphic(parity)
    assert messy.minimize().is_equivalent(messy.minimized())
