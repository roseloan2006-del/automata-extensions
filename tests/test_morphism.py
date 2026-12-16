"""Tests des morphismes d'automates."""

import pytest

from automata_extensions.fa import ExtendedDFA


def test_morphism_to_minimal(redundant):
    """Un DFA a toujours un morphisme vers son DFA minimal."""
    minimal = redundant.minimized()
    mapping = redundant.find_morphism(minimal)
    assert mapping is not None
    assert redundant.is_morphism(mapping, minimal)
    assert len(set(mapping.values())) == len(minimal.states)


def test_morphism_to_itself(parity):
    """Cas classique : l'identité est un morphisme."""
    assert parity.find_morphism(parity) == {
        "pair": "pair", "impair": "impair",
    }


def test_morphism_collapses_equivalent_states(redundant):
    """Les états équivalents ont la même image."""
    mapping = redundant.find_morphism(redundant.minimized())
    assert mapping["1"] == mapping["2"]


def test_no_morphism_between_different_languages(parity):
    """Deux langages différents n'ont pas de morphisme."""
    autre = ExtendedDFA(
        states={"0", "1"},
        input_symbols={"a", "b"},
        transitions={"0": {"a": "1", "b": "0"}, "1": {"a": "1", "b": "1"}},
        initial_state="0",
        final_states={"1"},
    )
    assert parity.find_morphism(autre) is None


def test_is_morphism_rejects_wrong_mapping(parity):
    """Une application qui échange les états n'est pas un morphisme."""
    mauvais = {"pair": "impair", "impair": "pair"}
    assert not parity.is_morphism(mauvais, parity)
    assert not parity.is_morphism({"pair": "pair"}, parity)


def test_morphism_one_state(one_state):
    """Cas minimal : un seul état s'envoie sur lui-même."""
    assert one_state.find_morphism(one_state) == {"q": "q"}


def test_morphism_different_alphabets(parity, one_state):
    """Des alphabets différents sont refusés."""
    with pytest.raises(ValueError):
        parity.find_morphism(one_state)
