"""Tests du langage préfixe-clos et des quotients."""

import pytest

WORDS = ["", "a", "b", "aa", "ab", "ba", "bb", "aab", "bab", "abab"]


def test_is_prefix_closed(one_state, parity, several_components):
    """Préfixe-clos ou non."""
    assert one_state.is_prefix_closed()
    assert not parity.is_prefix_closed()
    assert several_components.is_prefix_closed()


def test_not_prefix_closed_when_a_prefix_is_missing(partial):
    """« ab » est accepté mais pas son préfixe « a »."""
    assert not partial.is_prefix_closed()


def test_prefix_closed_empty_language(empty_language):
    """Cas vide : le langage vide est clos par préfixe."""
    assert empty_language.is_prefix_closed()


def test_quotient_left(parity):
    """Le quotient à gauche par « a » : mots v tels que « a·v » est pair."""
    quotient = parity.quotient_left("a")
    for word in WORDS:
        assert quotient.accepts_input(word) == parity.accepts_input("a" + word)


def test_quotient_right(parity):
    """Le quotient à droite par « b » : mots u tels que « u·b » est pair."""
    quotient = parity.quotient_right("b")
    for word in WORDS:
        assert quotient.accepts_input(word) == parity.accepts_input(word + "b")


def test_quotient_by_empty_word(parity):
    """Quotienter par ε ne change pas le langage."""
    assert parity.quotient_left("").is_equivalent(parity)
    assert parity.quotient_right("").is_equivalent(parity)


def test_quotient_on_partial(partial):
    """Cas limite : le quotient de « ab » par « a » est « b »."""
    quotient = partial.quotient_left("a")
    assert quotient.accepts_input("b")
    assert not quotient.accepts_input("ab")
    assert quotient.is_complete()


def test_quotient_unknown_letter(parity):
    """Une lettre hors alphabet lève une ValueError."""
    with pytest.raises(ValueError):
        parity.quotient_left("z")
    with pytest.raises(ValueError):
        parity.quotient_right("z")


def test_prefix_closed_sublanguage_parity(parity):
    """Cas classique : « pair » est initial et final, « impair » ne l'est pas.

    Le plus grand sous-langage clos par préfixe ne garde que « b* ».
    """
    sous = parity.prefix_closed_sublanguage()
    assert sous.accepts_input("bbb")
    assert not sous.accepts_input("aa")
    assert sous.is_prefix_closed()


def test_prefix_closed_sublanguage_of_prefix_closed(messy):
    """Un langage déjà clos par préfixe ne change pas."""
    clos = messy.prefix_closed_sublanguage()
    assert clos.is_prefix_closed()
    assert clos.is_included_in(messy)


def test_prefix_closed_sublanguage_initial_not_final(empty_language):
    """Cas vide : initial non final donne le langage vide."""
    assert empty_language.prefix_closed_sublanguage().is_empty()


def test_prefix_closed_sublanguage_one_state(one_state):
    """Cas minimal : un seul état final, le langage reste a*."""
    assert one_state.prefix_closed_sublanguage().is_equivalent(one_state)
