"""Tests de la conversion automate -> expression régulière."""

import pytest

from automata_extensions.fa import ExtendedNFA
from automata_extensions.fa.mixins.arden import solve_arden

LETTERS = {"a", "b"}


@pytest.mark.parametrize(
    "regex", ["ab", "(a|b)*a", "a*b*", "(ab|b)*", "(a|b)*abb"]
)
def test_arden_roundtrip(regex):
    """Cas classique : l'expression obtenue décrit le même langage."""
    original = ExtendedNFA.from_regex(regex, input_symbols=LETTERS)
    original = original.determinize()
    for automaton in (original, original.minimized()):
        result = ExtendedNFA.from_regex(
            automaton.to_regex_arden(), input_symbols=LETTERS
        )
        assert original.is_equivalent(result.determinize())


def test_arden_minimal_case(one_state):
    """Cas minimal : un seul état final avec une boucle donne « a* »."""
    assert one_state.to_regex_arden() == "a*"


def test_arden_empty_language(empty_language):
    """Cas vide : None, et « ∅ » pour `to_regex`."""
    assert empty_language.to_regex_arden() is None
    assert empty_language.to_regex() == "∅"


def test_arden_empty_word_only():
    """Le langage {ε} s'écrit « () »."""
    from automata_extensions.fa import ExtendedDFA

    dfa = ExtendedDFA(
        states={"0", "1"},
        input_symbols={"a"},
        transitions={"0": {}, "1": {"a": "1"}},
        initial_state="0",
        final_states={"0"},
        allow_partial=True,
    )
    assert dfa.to_regex_arden() == "()"


def test_arden_ignores_inaccessible_and_sink(messy):
    """États inaccessible et puits : l'expression reste correcte."""
    result = ExtendedNFA.from_regex(messy.to_regex(), input_symbols=LETTERS)
    assert messy.is_equivalent(result.determinize())


def test_arden_on_partial(partial):
    """Cas limite : un DFA incomplet qui n'accepte que « ab »."""
    assert partial.to_regex_arden() == "ab"


def test_arden_on_nfa_with_epsilon(epsilon_nfa):
    """Un NFA avec ε-transition."""
    result = ExtendedNFA.from_regex(
        epsilon_nfa.to_regex(), input_symbols=LETTERS
    )
    assert epsilon_nfa.determinize().is_equivalent(result.determinize())


def test_arden_several_components(several_components):
    """Plusieurs composantes fortement connexes."""
    result = ExtendedNFA.from_regex(
        several_components.to_regex(), input_symbols=LETTERS
    )
    assert several_components.is_equivalent(result.determinize())


def test_solve_arden_classic():
    """Cas classique : X = aX | b donne X = a*b."""
    assert solve_arden("a", "b") == "a*b"


def test_solve_arden_limits():
    """Cas limites : sans boucle, avec ε, avec un second membre vide."""
    assert solve_arden(None, "b") == "b"
    assert solve_arden("a", "()") == "a*"
    assert solve_arden("a", None) is None
    assert solve_arden("a|b", "c") == "(a|b)*c"
