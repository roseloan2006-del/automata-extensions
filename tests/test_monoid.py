"""Tests du monoïde syntaxique."""

from automata_extensions.regex import parse


def test_monoid_parity(parity):
    """Cas classique : le langage « nombre pair de a » donne Z/2."""
    monoide = parity.syntactic_monoid()
    assert list(monoide) == ["", "a"]
    assert parity.syntactic_monoid_size() == 2
    assert not parity.is_aperiodic()


def test_monoid_identity_comes_first(messy):
    """Le mot vide est l'élément neutre, listé en premier."""
    monoide = messy.syntactic_monoid()
    assert next(iter(monoide)) == ""


def test_monoid_one_state(one_state):
    """Cas minimal : un seul élément, apériodique."""
    assert one_state.syntactic_monoid_size() == 1
    assert one_state.is_aperiodic()


def test_monoid_empty_language(empty_language):
    """Cas vide : le DFA minimal a un état, donc un seul élément."""
    assert empty_language.syntactic_monoid_size() == 1


def test_monoid_star_free_language():
    """Le langage « a*b » est sans étoile, donc apériodique."""
    dfa = parse("a*b").to_dfa({"a", "b"})
    assert dfa.syntactic_monoid_size() == 4
    assert dfa.is_aperiodic()


def test_monoid_closed_under_composition(redundant):
    """Lire deux mots de suite reste un élément du monoïde."""
    monoide = redundant.syntactic_monoid()
    images = set(monoide.values())
    minimal = redundant.minimized()
    ordre = sorted(minimal.states, key=str)
    for u in monoide:
        for v in monoide:
            image = []
            for q in ordre:
                for lettre in u + v:
                    q = minimal.transitions[q][lettre]
                image.append(q)
            assert tuple(image) in images
