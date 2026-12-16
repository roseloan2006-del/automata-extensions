"""Tests des parcours, cycles et composantes connexes."""

import pytest


def test_successors_and_predecessors(several_components):
    """Cas classique : voisins d'un état."""
    assert several_components.successors("A") == {"A", "B"}
    assert several_components.predecessors("C") == {"B", "C"}


def test_successors_unknown_state(parity):
    """Un état inconnu lève une ValueError."""
    with pytest.raises(ValueError):
        parity.successors("inconnu")
    with pytest.raises(ValueError):
        parity.predecessors("inconnu")


def test_bfs_order(several_components):
    """Le parcours en largeur part de l'état initial."""
    assert several_components.bfs_order() == ["A", "B", "C"]


def test_bfs_ignores_inaccessible_state(messy):
    """État inaccessible : « isole » n'est jamais visité."""
    assert "isole" not in messy.bfs_order()
    assert "isole" not in messy.dfs_order()


def test_dfs_order_single_state(one_state):
    """Cas minimal : un seul état."""
    assert one_state.dfs_order() == ["q"]
    assert one_state.dfs_order_recursive() == ["q"]


def test_dfs_recursive_matches_iterative(
    parity, messy, partial, several_components
):
    """Les deux versions du parcours donnent le même ordre."""
    for dfa in (parity, messy, partial, several_components):
        assert dfa.dfs_order() == dfa.dfs_order_recursive()


def test_dfs_goes_deep_first(messy):
    """« 0 » visite d'abord « 1 » (lettre a) avant « mort » (lettre b)."""
    assert messy.dfs_order() == ["0", "1", "mort"]


def test_strongly_connected_components(parity, several_components):
    """Une composante pour « parity », trois pour « several_components »."""
    assert parity.strongly_connected_components() == [
        frozenset({"pair", "impair"})
    ]
    assert len(several_components.strongly_connected_components()) == 3


def test_components_include_inaccessible_state(messy):
    """« isole » forme sa propre composante."""
    assert frozenset({"isole"}) in messy.strongly_connected_components()


def test_has_cycle(parity, partial, several_components):
    """Avec ou sans cycle."""
    assert parity.has_cycle()
    assert several_components.has_cycle()
    assert not partial.has_cycle()


def test_has_cycle_self_loop(one_state):
    """Cas minimal : une boucle sur un seul état est un cycle."""
    assert one_state.has_cycle()


def test_has_cycle_from(partial, several_components):
    """Cycle atteignable ou non depuis un état."""
    assert several_components.has_cycle_from("B")
    assert not partial.has_cycle_from("2")
    assert not partial.has_cycle_from("0")


def test_has_cycle_from_unknown_state(parity):
    """Un état inconnu lève une ValueError."""
    with pytest.raises(ValueError):
        parity.has_cycle_from("inconnu")


def test_has_cycle_on_nfa_with_epsilon(epsilon_nfa):
    """Le NFA « finit par a » a une boucle sur « p »."""
    assert epsilon_nfa.has_cycle()
    assert not epsilon_nfa.has_cycle_from("q")


def test_is_empty(parity, empty_language, partial):
    """Le langage vide est détecté."""
    assert empty_language.is_empty()
    assert not parity.is_empty()
    assert not partial.is_empty()


def test_is_empty_when_final_state_is_unreachable():
    """Cas limite : un état final inaccessible ne compte pas."""
    from automata_extensions.fa import ExtendedDFA

    dfa = ExtendedDFA(
        states={"0", "1"},
        input_symbols={"a"},
        transitions={"0": {"a": "0"}, "1": {"a": "1"}},
        initial_state="0",
        final_states={"1"},
    )
    assert dfa.is_empty()


def test_is_infinite_and_finite(parity, partial, empty_language, messy):
    """Fini ou infini, y compris pour le langage vide."""
    assert parity.is_infinite() and not parity.is_finite()
    assert partial.is_finite() and not partial.is_infinite()
    assert empty_language.is_finite()
    assert messy.is_infinite()


def test_epsilon_cycle_is_not_infinite():
    """Une boucle d'ε-transitions ne rend pas le langage infini."""
    from automata_extensions.fa import ExtendedNFA

    nfa = ExtendedNFA(
        states={"0", "1"},
        input_symbols={"a"},
        transitions={"0": {"": {"1"}}, "1": {"": {"0"}, "a": {"1"}}},
        initial_state="0",
        final_states={"1"},
    )
    assert nfa.is_infinite()
    nfa2 = ExtendedNFA(
        states={"0", "1"},
        input_symbols={"a"},
        transitions={"0": {"": {"1"}}, "1": {"": {"0"}}},
        initial_state="0",
        final_states={"1"},
    )
    assert nfa2.has_cycle()
    assert nfa2.is_finite()


def test_shortest_word(parity, partial, empty_language, epsilon_nfa):
    """Plus court mot accepté, ou None pour le langage vide."""
    assert parity.shortest_word() == ""
    assert partial.shortest_word() == "ab"
    assert empty_language.shortest_word() is None
    assert epsilon_nfa.shortest_word() == "a"
