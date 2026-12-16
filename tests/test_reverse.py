"""Tests du langage miroir."""

WORDS = ["", "a", "b", "ab", "ba", "aab", "abb", "bab", "aabb"]


def test_mirror_dfa(partial, parity):
    """Le miroir accepte les mots lus à l'envers."""
    for dfa in (partial, parity):
        mirror = dfa.mirror()
        for word in WORDS:
            assert mirror.accepts_input(word[::-1]) == dfa.accepts_input(word)


def test_mirror_nfa(epsilon_nfa):
    """Le miroir d'un NFA avec ε fonctionne aussi."""
    mirror = epsilon_nfa.mirror()
    for word in WORDS:
        assert mirror.accepts_input(word[::-1]) == epsilon_nfa.accepts_input(
            word
        )


def test_mirror_empty_language(empty_language):
    """Cas vide : le miroir du langage vide est vide."""
    assert empty_language.mirror().is_empty()


def test_mirror_twice(partial):
    """Le miroir du miroir (déterminisé) est équivalent à l'original."""
    twice = partial.mirror().mirror().determinize()
    assert twice.is_equivalent(partial)


def test_mirror_avoids_name_clash():
    """Si « miroir » est déjà un état, le nouvel état change de nom."""
    from automata_extensions.fa import ExtendedDFA

    dfa = ExtendedDFA(
        states={"miroir"},
        input_symbols={"a"},
        transitions={"miroir": {"a": "miroir"}},
        initial_state="miroir",
        final_states={"miroir"},
    )
    mirror = dfa.mirror()
    assert len(mirror.states) == 2
    assert mirror.initial_state == "miroir_"
