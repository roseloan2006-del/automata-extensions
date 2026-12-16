"""Tests des classes de Myhill-Nerode."""

from itertools import combinations


def test_nerode_parity(parity):
    """Cas classique : deux classes, représentées par « » et « a »."""
    classes = parity.nerode_classes()
    assert list(classes) == ["", "a"]
    assert parity.nerode_index() == 2


def test_nerode_matches_minimal_dfa(redundant):
    """L'indice est le nombre d'états du DFA minimal."""
    assert redundant.nerode_index() == len(redundant.minimized().states)


def test_nerode_representatives_are_distinct(messy):
    """Deux représentants n'ont jamais le même quotient."""
    quotients = list(messy.nerode_classes().values())
    for p, q in combinations(quotients, 2):
        assert not p.is_equivalent(q)


def test_nerode_one_state(one_state):
    """Cas minimal : une seule classe, représentée par le mot vide."""
    assert list(one_state.nerode_classes()) == [""]


def test_nerode_empty_language(empty_language):
    """Cas vide : une classe, dont le quotient est vide."""
    classes = empty_language.nerode_classes()
    assert list(classes) == [""]
    assert classes[""].is_empty()


def test_nerode_partial_dfa(partial):
    """Cas avec transitions manquantes : le puits compte comme classe."""
    assert partial.nerode_index() == len(partial.minimized().states)
