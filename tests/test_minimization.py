"""Tests de la minimisation."""

import pytest

WORDS = ["", "a", "b", "aa", "ab", "ba", "bb", "aab", "abab", "bbb"]


def same_language(first, second):
    """Compare deux DFA complets sur quelques mots."""
    return all(
        first.accepts_input(w) == second.accepts_input(w) for w in WORDS
    )


def test_minimized_merges_states(redundant):
    """Cas classique : 4 états deviennent 3."""
    minimal = redundant.minimized()
    assert len(minimal.states) == 3
    assert same_language(minimal, redundant)


def test_minimized_is_minimal(redundant):
    """Le résultat est minimal et la méthode est idempotente."""
    minimal = redundant.minimized()
    assert minimal.is_minimal()
    assert minimal.minimized().is_isomorphic_to(minimal)


def test_minimized_single_state(one_state):
    """Cas minimal : rien à fusionner."""
    assert len(one_state.minimized().states) == 1


def test_minimized_empty_language(empty_language):
    """Cas vide : un seul état non final."""
    minimal = empty_language.minimized()
    assert len(minimal.states) == 1
    assert minimal.final_states == frozenset()


def test_minimized_removes_inaccessible_state(messy):
    """État inaccessible et puits : « isole » disparaît."""
    minimal = messy.minimized()
    assert len(minimal.states) == 3
    assert same_language(minimal, messy.complete())


def test_minimized_partial_is_complete(partial):
    """Cas limite : le résultat est complet (avec un puits)."""
    minimal = partial.minimized()
    assert minimal.is_complete()
    assert minimal.accepts_input("ab")
    assert not minimal.accepts_input("a")


def test_minimized_does_not_modify_original(redundant):
    """Immuabilité : l'automate de départ est inchangé."""
    redundant.minimized()
    assert len(redundant.states) == 4


def test_is_minimal(parity, redundant, messy, partial):
    """is_minimal sur des cas variés."""
    assert parity.is_minimal()
    assert not redundant.is_minimal()
    assert not messy.is_minimal()
    assert not partial.is_minimal() or partial.complete().is_minimal()


def test_is_minimal_counts_sink(partial):
    """Un DFA incomplet est minimal si son complété l'est."""
    assert partial.is_minimal() == partial.complete().is_minimal()


@pytest.mark.parametrize(
    "name", ["parity", "redundant", "messy", "partial", "empty_language"]
)
def test_brzozowski_matches_minimized(name, request):
    """Brzozowski donne le même automate minimal, au nom des états près."""
    dfa = request.getfixturevalue(name)
    assert dfa.brzozowski_minimized().is_isomorphic_to(dfa.minimized())


def test_brzozowski_from_nfa(nondeterministic):
    """Après déterminisation d'un NFA, Brzozowski renvoie un DFA minimal."""
    result = nondeterministic.determinize().brzozowski_minimized()
    assert result.is_minimal()
    assert result.accepts_input("aab")
    assert not result.accepts_input("abb")
