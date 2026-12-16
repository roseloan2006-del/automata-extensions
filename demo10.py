from automata_extensions.fa.dfa import ExtendedDFA

# Même automate que le TD6 : les états 3 et 4 sont indiscernables
dfa = ExtendedDFA(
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

for classe in dfa.equivalence_classes():
    print(sorted(classe))
print(dfa.are_equivalent_states("3", "4"))   # True
print(dfa.are_equivalent_states("1", "2"))   # False
print(dfa.states_distinguishing_word("1", "2"))  # b