from automata_extensions.fa.dfa import ExtendedDFA

# Seul le mot "ab" est accepté ; il manque des transitions
dfa = ExtendedDFA(
    states={"0", "1", "2"},
    input_symbols={"a", "b"},
    transitions={"0": {"a": "1"}, "1": {"b": "2"}, "2": {}},
    initial_state="0",
    final_states={"2"},
    allow_partial=True,
)

print(dfa.is_complete())
print(dfa.complete().is_complete())
contraire = dfa.complemented()
for mot in ["", "a", "ab", "abb"]:
    print(repr(mot), dfa.accepts_input(mot), contraire.accepts_input(mot))