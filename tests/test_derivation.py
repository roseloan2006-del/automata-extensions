"""Tests des dérivations, des arbres et du système d'équations."""


def test_derivation_dfa(parity):
    """Cas classique : « ab » est refusé, « aa » est dérivé."""
    assert parity.derivation("ab") is None
    assert parity.derivation("aa") == ["pair", "aimpair", "aapair", "aa"]


def test_derivation_empty_word(parity):
    """Cas limite : le mot vide se dérive en « ε »."""
    assert parity.derivation("") == ["pair", "ε"]


def test_derivation_nfa_with_epsilon(epsilon_nfa):
    """Les ε-transitions ne produisent aucune lettre."""
    assert epsilon_nfa.derivation("ba") == ["i", "p", "bp", "baq", "ba"]
    assert epsilon_nfa.derivation("b") is None


def test_derivation_last_form_is_word(messy):
    """La dernière forme est le mot dérivé."""
    forme = messy.derivation("ab")
    assert forme[-1] == "ab"


def test_derivation_empty_language(empty_language):
    """Cas vide : aucun mot n'a de dérivation."""
    assert empty_language.derivation("") is None
    assert empty_language.accepting_path("a") is None


def test_derivation_tree(epsilon_nfa):
    """L'arbre donne un nœud par ligne et finit par « ε »."""
    arbre = epsilon_nfa.derivation_tree("a")
    lignes = arbre.splitlines()
    assert lignes[0] == "i"
    assert lignes[-1].strip() == "└── ε"
    assert epsilon_nfa.derivation_tree("b") is None


def test_equation_system(parity):
    """Une équation par état, l'état initial en premier."""
    equations = parity.equation_system()
    assert equations[0] == "L(pair) = a·L(impair) | b·L(pair) | ε"
    assert equations[1] == "L(impair) = a·L(pair) | b·L(impair)"


def test_equation_system_empty_language(empty_language):
    """Cas vide : un état sans transition sortante s'écrit « ∅ »."""
    assert all("ε" not in ligne for ligne in empty_language.equation_system())
