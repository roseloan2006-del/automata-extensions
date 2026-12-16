"""Automates partagés par les tests."""

import pytest

from automata_extensions.fa import ExtendedDFA, ExtendedNFA


@pytest.fixture
def parity():
    """Cas classique : mots avec un nombre pair de « a » (DFA complet)."""
    return ExtendedDFA(
        states={"pair", "impair"},
        input_symbols={"a", "b"},
        transitions={
            "pair": {"a": "impair", "b": "pair"},
            "impair": {"a": "pair", "b": "impair"},
        },
        initial_state="pair",
        final_states={"pair"},
    )


@pytest.fixture
def one_state():
    """Cas minimal : un seul état, initial et final."""
    return ExtendedDFA(
        states={"q"},
        input_symbols={"a"},
        transitions={"q": {"a": "q"}},
        initial_state="q",
        final_states={"q"},
    )


@pytest.fixture
def empty_language():
    """Cas vide : aucun état final, donc aucun mot accepté."""
    return ExtendedDFA(
        states={"q0", "q1"},
        input_symbols={"a"},
        transitions={"q0": {"a": "q1"}, "q1": {"a": "q1"}},
        initial_state="q0",
        final_states=set(),
    )


@pytest.fixture
def messy():
    """Cas avec état inaccessible ("isole") et état puits ("mort")."""
    return ExtendedDFA(
        states={"0", "1", "mort", "isole"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "mort"},
            "1": {"a": "1", "b": "1"},
            "mort": {"a": "mort", "b": "mort"},
            "isole": {"a": "1", "b": "1"},
        },
        initial_state="0",
        final_states={"1"},
    )


@pytest.fixture
def partial():
    """Cas limite : DFA incomplet qui n'accepte que « ab »."""
    return ExtendedDFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={"0": {"a": "1"}, "1": {"b": "2"}, "2": {}},
        initial_state="0",
        final_states={"2"},
        allow_partial=True,
    )


@pytest.fixture
def epsilon_nfa():
    """NFA avec ε-transition : mots finissant par « a »."""
    return ExtendedNFA(
        states={"i", "p", "q"},
        input_symbols={"a", "b"},
        transitions={"i": {"": {"p"}}, "p": {"a": {"p", "q"}, "b": {"p"}}},
        initial_state="i",
        final_states={"q"},
    )


@pytest.fixture
def redundant():
    """DFA non minimal : « 1 » et « 2 » sont équivalents (mots en « a »)."""
    return ExtendedDFA(
        states={"0", "1", "2", "3"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "2"},
            "1": {"a": "3", "b": "3"},
            "2": {"a": "3", "b": "3"},
            "3": {"a": "3", "b": "3"},
        },
        initial_state="0",
        final_states={"1", "2"},
    )


@pytest.fixture
def several_components():
    """DFA avec deux composantes fortement connexes : « a* puis b* »."""
    return ExtendedDFA(
        states={"A", "B", "C"},
        input_symbols={"a", "b"},
        transitions={
            "A": {"a": "A", "b": "B"},
            "B": {"a": "C", "b": "B"},
            "C": {"a": "C", "b": "C"},
        },
        initial_state="A",
        final_states={"A", "B"},
    )


@pytest.fixture
def nondeterministic():
    """NFA sans ε-transition : mots dont l'avant-dernière lettre est « a »."""
    return ExtendedNFA(
        states={"0", "1", "2"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": {"0", "1"}, "b": {"0"}},
            "1": {"a": {"2"}, "b": {"2"}},
            "2": {},
        },
        initial_state="0",
        final_states={"2"},
    )
