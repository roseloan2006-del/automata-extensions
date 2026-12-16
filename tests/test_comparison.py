"""Tests de la comparaison de deux DFA."""

import pytest

from automata_extensions.fa import ExtendedDFA


def rename(dfa, prefix):
    """Renvoie une copie de dfa dont les états sont préfixés."""
    return ExtendedDFA(
        states={prefix + s for s in dfa.states},
        input_symbols=dfa.input_symbols,
        transitions={
            prefix + p: {a: prefix + q for a, q in row.items()}
            for p, row in dfa.transitions.items()
        },
        initial_state=prefix + dfa.initial_state,
        final_states={prefix + s for s in dfa.final_states},
        allow_partial=True,
    )


def test_equivalent_after_minimization(redundant):
    """Cas classique : un automate et son minimal sont équivalents."""
    assert redundant.is_equivalent(redundant.minimized())
    assert redundant.distinguishing_word(redundant.minimized()) is None


def test_distinguishing_word(parity, redundant):
    """Le mot renvoyé est accepté par un seul des deux."""
    word = parity.distinguishing_word(redundant)
    assert word is not None
    assert parity.accepts_input(word) != redundant.accepts_input(word)


def test_distinguishing_word_is_shortest(parity):
    """Le plus court mot qui sépare « pair » de son complément est ε."""
    assert parity.distinguishing_word(parity.complemented()) == ""


def test_different_alphabets_are_rejected(parity, one_state):
    """Alphabets différents : ValueError."""
    with pytest.raises(ValueError):
        parity.is_equivalent(one_state)


def test_inclusion(redundant, several_components):
    """L'inclusion est vraie dans un sens seulement."""
    a_star = ExtendedDFA(
        states={"0", "x"},
        input_symbols={"a", "b"},
        transitions={"0": {"a": "0", "b": "x"}, "x": {"a": "x", "b": "x"}},
        initial_state="0",
        final_states={"0"},
    )
    assert a_star.is_included_in(several_components)
    assert not several_components.is_included_in(a_star)


def test_inclusion_of_empty_language(empty_language, one_state):
    """Cas vide : le langage vide est inclus dans tout langage."""
    assert empty_language.is_included_in(empty_language)
    assert not one_state.is_included_in(empty_language)


def test_disjoint(parity):
    """Un langage et son complément sont disjoints."""
    assert parity.is_disjoint_from(parity.complemented())
    assert not parity.is_disjoint_from(parity)


def test_universal(parity, one_state, empty_language):
    """Universel : tous les mots sont acceptés."""
    assert one_state.is_universal()
    assert not parity.is_universal()
    assert not empty_language.is_universal()


def test_universal_on_partial(partial):
    """Cas limite : un DFA incomplet n'est pas universel."""
    assert not partial.is_universal()


def test_isomorphism_after_renaming(parity, messy):
    """Renommer les états ne change pas l'automate."""
    assert parity.is_isomorphic_to(rename(parity, "x_"))
    assert messy.is_isomorphic_to(rename(messy, "y_"))


def test_not_isomorphic_when_language_differs(parity):
    """Les finaux différents rendent les automates non isomorphes."""
    assert not parity.is_isomorphic_to(parity.complemented())


def test_isomorphism_ignores_inaccessible_states(messy):
    """Les états inaccessibles ne comptent pas."""
    assert messy.is_isomorphic_to(messy.trim().complete())


def test_isomorphism_different_alphabets(parity, one_state):
    """Alphabets différents : jamais isomorphes."""
    assert not parity.is_isomorphic_to(one_state)
