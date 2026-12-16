"""Tests des grammaires régulières."""

import pytest

from automata_extensions.fa import ExtendedNFA

LETTERS = {"a", "b"}


def test_grammar_roundtrip(partial, epsilon_nfa, parity):
    """Cas classique : automate -> grammaire -> automate."""
    for original in (partial, epsilon_nfa.determinize(), parity):
        copy = ExtendedNFA.from_grammar(
            original.to_grammar(), input_symbols=LETTERS
        )
        assert original.is_equivalent(copy.determinize())


def test_to_grammar_format(partial):
    """Une règle par ligne, « ε » pour un état final."""
    lines = partial.to_grammar().splitlines()
    assert lines[0] == "0 -> a 1"
    assert lines[-1].endswith("ε")
    assert len(lines) == 3


def test_to_grammar_removes_useless_states(messy):
    """États inaccessible et puits : ils n'apparaissent pas."""
    text = messy.to_grammar()
    assert "isole" not in text
    assert "mort" not in text


def test_to_grammar_single_state(one_state):
    """Cas minimal : « q -> a q | ε »."""
    assert one_state.to_grammar() == "q -> a q | ε"


def test_from_grammar_all_rule_forms():
    """Les quatre formes de règles : « a B », « a », « B » et « ε »."""
    nfa = ExtendedNFA.from_grammar("S -> a S | B\nB -> b | ε")
    for word in ["", "b", "a", "ab", "aab"]:
        assert nfa.accepts_input(word)
    for word in ["ba", "bb", "abb"]:
        assert not nfa.accepts_input(word)


def test_from_grammar_not_regular():
    """Une règle qui n'est pas régulière lève une ValueError."""
    with pytest.raises(ValueError):
        ExtendedNFA.from_grammar("S -> a S b | ε")


def test_from_grammar_without_arrow():
    """Une ligne sans flèche lève une ValueError."""
    with pytest.raises(ValueError):
        ExtendedNFA.from_grammar("S a")


def test_from_grammar_final_state_name_clash():
    """Si « FIN » est déjà un non-terminal, l'état final change de nom."""
    nfa = ExtendedNFA.from_grammar("FIN -> a")
    assert "FIN_" in nfa.states
    assert nfa.accepts_input("a")


def test_from_grammar_uses_given_alphabet():
    """L'alphabet donné s'ajoute aux lettres de la grammaire."""
    nfa = ExtendedNFA.from_grammar("S -> a", input_symbols={"a", "b"})
    assert nfa.input_symbols == frozenset({"a", "b"})
