from automata_extensions.fa.dfa import ExtendedDFA

# "mort" ne mène à aucun état final, "isole" est inatteignable
dfa = ExtendedDFA(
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

print("accessibles :", sorted(dfa.accessible_states()))
print("coaccessibles :", sorted(dfa.coaccessible_states()))
print("utiles :", sorted(dfa.useful_states()))
print("après émondage :", sorted(dfa.trim().states))