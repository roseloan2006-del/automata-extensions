"""Tests des opérations sur les langages (DFA et NFA)."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA

WORDS = ["", "a", "b", "aa", "ab", "ba", "bb", "aab", "abb", "abab", "baa"]


@pytest.fixture
def a_star():
    """Langage « a* » (DFA complet)."""
    return ExtendedDFA(
        states={"0", "x"},
        input_symbols={"a", "b"},
        transitions={"0": {"a": "0", "b": "x"}, "x": {"a": "x", "b": "x"}},
        initial_state="0",
        final_states={"0"},
    )


def test_concatenate(a_star, parity):
    """Cas classique : un mot de a* suivi d'un mot de « pair »."""
    result = a_star.concatenate(parity)
    assert isinstance(result, ExtendedDFA)
    for word in WORDS:
        expected = any(
            a_star.accepts_input(word[:i]) and parity.accepts_input(word[i:])
            for i in range(len(word) + 1)
        )
        assert result.accepts_input(word) == expected


def test_concatenate_with_empty_language(a_star, empty_language):
    """Cas vide : concaténer avec le langage vide donne le vide."""
    other = ExtendedDFA(
        states={"q"},
        input_symbols={"a", "b"},
        transitions={"q": {"a": "q", "b": "q"}},
        initial_state="q",
        final_states=set(),
    )
    assert a_star.concatenate(other).is_empty()


def test_concatenate_partial(partial):
    """Cas limite : « ab » suivi de « ab » donne « abab »."""
    result = partial.concatenate(partial)
    assert result.accepts_input("abab")
    assert not result.accepts_input("ab")


def test_concatenate_different_alphabets(parity, one_state):
    """Alphabets différents : ValueError."""
    with pytest.raises(ValueError):
        parity.concatenate(one_state)


def test_kleene_star(parity, partial):
    """Cas classique : l'étoile accepte le mot vide et les répétitions."""
    star = partial.kleene_star()
    assert isinstance(star, ExtendedDFA)
    assert star.accepts_input("")
    assert star.accepts_input("abab")
    assert not star.accepts_input("aba")
    assert parity.kleene_star().accepts_input("bb")


def test_kleene_star_of_empty_language(empty_language):
    """Cas vide : l'étoile du langage vide est {ε}."""
    star = empty_language.kleene_star()
    assert star.accepts_input("")
    assert not star.accepts_input("a")


def test_reverse(partial, parity):
    """Le renversé accepte les mots lus à l'envers."""
    for dfa in (partial, parity):
        reverse = dfa.reverse()
        assert isinstance(reverse, ExtendedDFA)
        for word in WORDS:
            assert reverse.accepts_input(word) == dfa.accepts_input(word[::-1])


def test_dfa_union_intersection_difference(a_star, parity):
    """Les opérations d'automata-lib renvoient des ExtendedDFA."""
    for operation in ("union", "intersection", "difference"):
        result = getattr(a_star, operation)(parity)
        assert isinstance(result, ExtendedDFA)
    union = a_star.union(parity)
    inter = a_star.intersection(parity)
    diff = a_star.difference(parity)
    for word in WORDS:
        x, y = a_star.accepts_input(word), parity.accepts_input(word)
        assert union.accepts_input(word) == (x or y)
        assert inter.accepts_input(word) == (x and y)
        assert diff.accepts_input(word) == (x and not y)


def test_operations_results_can_be_minimized(a_star, parity):
    """Le résultat garde toutes nos méthodes."""
    assert a_star.union(parity).minimized().is_minimal()


def test_nfa_operations_keep_type(epsilon_nfa, nondeterministic):
    """Les opérations sur les NFA renvoient des ExtendedNFA."""
    assert isinstance(epsilon_nfa.union(nondeterministic), ExtendedNFA)
    assert isinstance(epsilon_nfa.concatenate(nondeterministic), ExtendedNFA)
    assert isinstance(epsilon_nfa.kleene_star(), ExtendedNFA)
