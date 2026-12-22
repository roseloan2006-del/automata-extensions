from automata_extensions.fa import ExtendedDFA, ExtendedNFA, ExtendedGNFA
from automata_extensions.regex import parse

# DFA complet : mots avec un nombre pair de « a »
pair = ExtendedDFA(
    states={"pair", "impair"},
    input_symbols={"a", "b"},
    transitions={
        "pair": {"a": "impair", "b": "pair"},
        "impair": {"a": "pair", "b": "impair"},
    },
    initial_state="pair",
    final_states={"pair"},
)

# DFA incomplet : accepte seulement « ab »
ab = ExtendedDFA(
    states={"0", "1", "2"},
    input_symbols={"a", "b"},
    transitions={"0": {"a": "1"}, "1": {"b": "2"}, "2": {}},
    initial_state="0",
    final_states={"2"},
    allow_partial=True,
)

# DFA avec un état inaccessible (isole) et un puits (mort)
sale = ExtendedDFA(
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

# Pour la partie parcours : un arbre qui se referme sur l'état 3
arbre = ExtendedDFA(
    states={"0", "1", "2", "3"},
    input_symbols={"a", "b"},
    transitions={
        "0": {"a": "1", "b": "2"},
        "1": {"a": "3", "b": "3"},
        "2": {"a": "3", "b": "3"},
        "3": {"a": "3", "b": "3"},
    },
    initial_state="0",
    final_states={"3"},
)

# DFA non minimal : les états 1 et 2 sont équivalents
redondant = ExtendedDFA(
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

# NFA avec ε-transition : mots qui finissent par « a »
nfa_eps = ExtendedNFA(
    states={"i", "p", "q"},
    input_symbols={"a", "b"},
    transitions={"i": {"": {"p"}}, "p": {"a": {"p", "q"}, "b": {"p"}}},
    initial_state="i",
    final_states={"q"},
)

# Pour la partie « opérations » : mots qui finissent par « b »
fin_b = ExtendedDFA(
    states={"x", "y"},
    input_symbols={"a", "b"},
    transitions={
        "x": {"a": "x", "b": "y"},
        "y": {"a": "x", "b": "y"},
    },
    initial_state="x",
    final_states={"y"},
)

# DFA du langage « a* puis b* » (pour le monoïde et le préfixe)
a_puis_b = ExtendedDFA(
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

# Pour la partie concaténation : deux petits DFA incomplets
a_seul = ExtendedDFA(
    states={"0", "1"},
    input_symbols={"a", "b"},
    transitions={"0": {"a": "1"}, "1": {}},
    initial_state="0",
    final_states={"1"},
    allow_partial=True,
)  # accepte seulement « a »
b_seul = ExtendedDFA(
    states={"0", "1"},
    input_symbols={"a", "b"},
    transitions={"0": {"b": "1"}, "1": {}},
    initial_state="0",
    final_states={"1"},
    allow_partial=True,
)  # accepte seulement « b »

# Partie comparison : « pair » avec d'autres noms d'états
pair_bis = ExtendedDFA(
    states={"u", "v"},
    input_symbols={"a", "b"},
    transitions={
        "u": {"a": "v", "b": "u"},
        "v": {"a": "u", "b": "v"},
    },
    initial_state="u",
    final_states={"u"},
)
