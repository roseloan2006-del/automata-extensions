from automata_extensions.fa.dfa import ExtendedDFA

# Mots contenant un nombre pair de a
dfa = ExtendedDFA(
    states={"pair", "impair"},
    input_symbols={"a", "b"},
    transitions={
        "pair": {"a": "impair", "b": "pair"},
        "impair": {"a": "pair", "b": "impair"},
    },
    initial_state="pair",
    final_states={"pair"},
)

dfa.print_trace("aba")
dfa.print_trace("ab")