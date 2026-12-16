"""Tests du produit cartésien."""

import pytest

from automata_extensions.fa import ExtendedDFA


def contient_a():
    """DFA des mots contenant au moins un « a »."""
    return ExtendedDFA(
        states={"0", "1"},
        input_symbols={"a", "b"},
        transitions={
            "0": {"a": "1", "b": "0"},
            "1": {"a": "1", "b": "1"},
        },
        initial_state="0",
        final_states={"1"},
    )


@pytest.mark.parametrize("mode, attendu", [
    ("intersection", {"a": False, "aa": True, "ab": False, "b": False}),
    ("union", {"a": True, "aa": True, "ab": True, "b": True}),
    ("difference", {"a": True, "aa": False, "ab": True, "b": False}),
    ("symmetric_difference",
     {"a": True, "aa": False, "ab": True, "b": True}),
])
def test_product_modes(parity, mode, attendu):
    """Chaque mode donne le bon langage sur quelques mots."""
    produit = contient_a().product(parity, mode)
    for mot, verdict in attendu.items():
        assert produit.accepts_input(mot) == verdict


def test_product_states_are_pairs(parity):
    """Les états sont des couples et seuls les accessibles sont créés."""
    produit = contient_a().product(parity)
    assert produit.initial_state == ("0", "pair")
    assert produit.states <= {
        (p, q) for p in {"0", "1"} for q in {"pair", "impair"}
    }


def test_product_with_itself_is_equivalent(parity):
    """L'intersection d'un automate avec lui-même a le même langage."""
    assert parity.product(parity).is_equivalent(parity)


def test_product_empty_language(parity):
    """Cas vide : l'intersection avec le langage vide est vide."""
    vide = ExtendedDFA(
        states={"q"}, input_symbols={"a", "b"},
        transitions={"q": {"a": "q", "b": "q"}},
        initial_state="q", final_states=set(),
    )
    assert parity.product(vide).is_empty()


def test_product_partial_dfa():
    """Cas limite : un DFA incomplet est complété avant le produit."""
    partiel = ExtendedDFA(
        states={"0", "1"}, input_symbols={"a", "b"},
        transitions={"0": {"a": "1"}, "1": {}},
        initial_state="0", final_states={"1"}, allow_partial=True,
    )
    produit = partiel.product(contient_a(), "union")
    assert produit.accepts_input("b") is False
    assert produit.accepts_input("a") is True
    assert produit.accepts_input("ba") is True


def test_product_errors(parity, one_state):
    """Alphabets différents et mode inconnu sont refusés."""
    with pytest.raises(ValueError):
        parity.product(one_state)
    with pytest.raises(ValueError):
        parity.product(parity, "xor")
