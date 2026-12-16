"""Tests du mélange de deux langages."""

from itertools import product

from automata_extensions.regex import parse

ALPHABET = {"a", "b", "c"}


def entrelacements(u, v):
    """Tous les mots obtenus en entrelaçant u et v (calcul de référence)."""
    if not u:
        return {v}
    if not v:
        return {u}
    return (
        {u[0] + w for w in entrelacements(u[1:], v)}
        | {v[0] + w for w in entrelacements(u, v[1:])}
    )


def mots_acceptes(automate, longueur):
    """Les mots de longueur au plus `longueur` acceptés par l'automate."""
    return {
        "".join(lettres)
        for k in range(longueur + 1)
        for lettres in product("abc", repeat=k)
        if automate.accepts_input("".join(lettres))
    }


def test_shuffle_two_words():
    """Cas classique : le mélange de {ab} et {c}."""
    premier = parse("ab").to_dfa(ALPHABET)
    second = parse("c").to_dfa(ALPHABET)
    melange = premier.shuffle(second)
    assert mots_acceptes(melange, 4) == {"abc", "acb", "cab"}


def test_shuffle_matches_reference():
    """Cas général : même résultat qu'un calcul par force brute."""
    premier = parse("ab|b").to_dfa(ALPHABET)
    second = parse("c|cc").to_dfa(ALPHABET)
    attendu = set()
    for u in ("ab", "b"):
        for v in ("c", "cc"):
            attendu |= entrelacements(u, v)
    assert mots_acceptes(premier.shuffle(second), 6) == attendu


def test_shuffle_with_empty_word():
    """Cas limite : mélanger avec {ε} ne change rien."""
    langage = parse("a*b").to_dfa(ALPHABET)
    vide = parse("()").to_dfa(ALPHABET)
    assert mots_acceptes(langage.shuffle(vide), 4) == mots_acceptes(
        langage, 4
    )


def test_shuffle_empty_language(empty_language, parity):
    """Cas vide : mélanger avec le langage vide donne le langage vide."""
    melange = parity.shuffle(empty_language)
    assert melange.is_empty()


def test_shuffle_nfa_with_epsilon(epsilon_nfa):
    """Le mélange marche aussi avec un NFA à ε-transitions."""
    seul = parse("c").to_dfa(ALPHABET)
    melange = epsilon_nfa.shuffle(seul)
    assert melange.accepts_input("ca")
    assert melange.accepts_input("ac")
    assert not melange.accepts_input("a")


def test_shuffle_different_alphabets():
    """Les alphabets peuvent différer : le résultat prend leur union."""
    premier = parse("a").to_dfa({"a"})
    second = parse("b").to_dfa({"b"})
    melange = premier.shuffle(second)
    assert melange.input_symbols == {"a", "b"}
    assert mots_acceptes(melange, 2) == {"ab", "ba"}
