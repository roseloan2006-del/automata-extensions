"""Tests du GNFA étendu."""

import pytest

from automata_extensions.fa import ExtendedGNFA
from automata_extensions.regex import parse


def test_from_automaton_adds_start_and_end(parity):
    """Le GNFA a deux états de plus que l'automate."""
    gnfa = ExtendedGNFA.from_automaton(parity)
    assert len(gnfa.states) == len(parity.states) + 2
    assert gnfa.initial_state == "début"
    assert gnfa.final_state == "fin"


def test_to_regex_same_language(parity, messy):
    """L'expression trouvée reconnaît le même langage."""
    for dfa in (parity, messy):
        expr = ExtendedGNFA.from_automaton(dfa).to_regex()
        assert dfa.is_equivalent(parse(expr).to_dfa({"a", "b"}))


def test_to_regex_nfa_with_epsilon(epsilon_nfa):
    """Cas NFA : les ε-transitions sont acceptées."""
    expr = ExtendedGNFA.from_automaton(epsilon_nfa).to_regex()
    assert epsilon_nfa.determinize().is_equivalent(
        parse(expr).to_dfa({"a", "b"})
    )


def test_to_regex_empty_language(empty_language):
    """Cas vide : « ∅ »."""
    assert ExtendedGNFA.from_automaton(empty_language).to_regex() == "∅"


def test_to_regex_one_state(one_state):
    """Cas minimal : « a* »."""
    assert ExtendedGNFA.from_automaton(one_state).to_regex() == "a*"


def test_elimination_steps_remove_one_state_each(parity):
    """Chaque étape supprime un état et garde le langage."""
    gnfa = ExtendedGNFA.from_automaton(parity)
    steps = gnfa.elimination_steps()
    assert [len(s.states) for s in steps] == [4, 3, 2]
    for step in steps:
        expr = step.to_regex()
        assert parity.is_equivalent(parse(expr).to_dfa({"a", "b"}))


def test_eliminate_state_errors(parity):
    """On ne supprime ni l'initial, ni le final, ni un état inconnu."""
    gnfa = ExtendedGNFA.from_automaton(parity)
    for state in ("début", "fin", "inconnu"):
        with pytest.raises(ValueError):
            gnfa.eliminate_state(state)


def test_library_constructor_returns_extended(parity):
    """Les constructeurs d'automata-lib renvoient notre classe."""
    gnfa = ExtendedGNFA.from_dfa(parity)
    assert isinstance(gnfa, ExtendedGNFA)
