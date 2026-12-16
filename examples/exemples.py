from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA

# Seul le mot "ab" est accepté ; l'état "x" est inatteignable
dfa = ExtendedDFA(
    states={"0", "1", "2", "x"},
    input_symbols={"a", "b"},
    transitions={"0": {"a": "1"}, "1": {"b": "2"}, "2": {}, "x": {"a": "2"}},
    initial_state="0",
    final_states={"2"},
    allow_partial=True,
)

# Mots qui finissent par "a", avec une ε-transition
nfa = ExtendedNFA(
    states={"i", "p", "q"},
    input_symbols={"a", "b"},
    transitions={"i": {"": {"p"}}, "p": {"a": {"p", "q"}, "b": {"p"}}},
    initial_state="i",
    final_states={"q"},
)

# TD6 : les états 3 et 4 sont indiscernables
td6 = ExtendedDFA(
    states={"1", "2", "3", "4"},
    input_symbols={"a", "b"},
    transitions={
        "1": {"a": "2", "b": "1"},
        "2": {"a": "2", "b": "3"},
        "3": {"a": "4", "b": "3"},
        "4": {"a": "4", "b": "3"},
    },
    initial_state="1",
    final_states={"3", "4"},
)