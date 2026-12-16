"""Tests de la déterminisation et des ε-transitions."""

import pytest

WORDS = ["", "a", "b", "aa", "ab", "ba", "bb", "aab", "abb", "baba"]


def test_epsilon_closure(epsilon_nfa):
    """Cas classique : « i » atteint « p » sans lire de lettre."""
    assert epsilon_nfa.epsilon_closure("i") == frozenset({"i", "p"})
    assert epsilon_nfa.epsilon_closure("q") == frozenset({"q"})


def test_epsilon_closure_of_set(epsilon_nfa):
    """Fermeture d'un ensemble, y compris l'ensemble vide."""
    assert epsilon_nfa.epsilon_closure_of_set({"i", "q"}) == {"i", "p", "q"}
    assert epsilon_nfa.epsilon_closure_of_set(set()) == frozenset()


def test_epsilon_closure_unknown_state(epsilon_nfa):
    """Un état inconnu lève une ValueError."""
    with pytest.raises(ValueError):
        epsilon_nfa.epsilon_closure("inconnu")


def test_is_deterministic(epsilon_nfa, nondeterministic, parity):
    """ε-transition ou choix multiple : non déterministe."""
    assert not epsilon_nfa.is_deterministic()
    assert not nondeterministic.is_deterministic()
    assert parity.is_deterministic()


def test_determinize_keeps_language(epsilon_nfa, nondeterministic):
    """Le DFA obtenu accepte les mêmes mots."""
    for nfa in (epsilon_nfa, nondeterministic):
        dfa = nfa.determinize()
        assert dfa.is_deterministic()
        assert all(dfa.accepts_input(w) == nfa.accepts_input(w) for w in WORDS)


def test_without_epsilon(epsilon_nfa):
    """Plus aucune ε-transition, même langage."""
    result = epsilon_nfa.without_epsilon()
    assert all(not row.get("") for row in result.transitions.values())
    assert all(
        result.accepts_input(w) == epsilon_nfa.accepts_input(w) for w in WORDS
    )


def test_without_epsilon_makes_initial_final():
    """Si l'ε-fermeture de l'état initial touche un final, il devient final."""
    from automata_extensions.fa import ExtendedNFA

    nfa = ExtendedNFA(
        states={"0", "1"},
        input_symbols={"a"},
        transitions={"0": {"": {"1"}}, "1": {}},
        initial_state="0",
        final_states={"1"},
    )
    result = nfa.without_epsilon()
    assert "0" in result.final_states
    assert result.accepts_input("")


def test_without_epsilon_on_epsilon_free_nfa(nondeterministic):
    """Cas limite : un NFA sans ε reste équivalent."""
    result = nondeterministic.without_epsilon()
    assert all(
        result.accepts_input(w) == nondeterministic.accepts_input(w)
        for w in WORDS
    )
