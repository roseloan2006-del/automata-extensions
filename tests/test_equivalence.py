"""Tests des états équivalents."""

import pytest


def test_classes_of_minimal_automaton(parity):
    """Cas classique : un automate minimal a une classe par état."""
    assert len(parity.equivalence_classes()) == 2


def test_classes_merge_equivalent_states(redundant):
    """Cas classique : « 1 » et « 2 » sont dans la même classe."""
    classes = redundant.equivalence_classes()
    assert frozenset({"1", "2"}) in classes
    assert len(classes) == 3


def test_classes_single_state(one_state):
    """Cas minimal : une seule classe."""
    assert one_state.equivalence_classes() == [frozenset({"q"})]


def test_classes_empty_language(empty_language):
    """Cas vide : aucun état final, donc tous les états sont équivalents."""
    assert len(empty_language.equivalence_classes()) == 1


def test_classes_partial_includes_sink(partial):
    """Cas limite : le puits ajouté apparaît dans les classes."""
    states = set().union(*partial.equivalence_classes())
    assert len(states) == 4


def test_classes_keep_inaccessible_state(messy):
    """État inaccessible : « isole » a sa propre classe (distinct de « 1 »)."""
    classes = messy.equivalence_classes()
    assert frozenset({"isole"}) in classes
    assert len(classes) == 4
    assert messy.states_distinguishing_word("isole", "1") == ""


def test_are_equivalent_states(redundant):
    """Deux états équivalents ou non."""
    assert redundant.are_equivalent_states("1", "2")
    assert not redundant.are_equivalent_states("0", "1")


def test_distinguishing_word_between_states(redundant):
    """Le mot renvoyé est accepté depuis un seul des deux états."""
    assert redundant.states_distinguishing_word("1", "3") == ""
    assert redundant.states_distinguishing_word("1", "2") is None


def test_unknown_state_is_rejected(parity):
    """Un état inconnu lève une ValueError."""
    with pytest.raises(ValueError):
        parity.are_equivalent_states("pair", "inconnu")


def test_distinguishable_pairs(redundant):
    """Tous les couples sauf {1, 2} sont distinguables."""
    pairs = redundant.distinguishable_pairs()
    assert len(pairs) == 5
    assert frozenset({"1", "2"}) not in pairs
    assert frozenset({"0", "3"}) in pairs
