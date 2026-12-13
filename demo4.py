from automata_extensions.fa.nfa import ExtendedNFA

# Mots dont l'avant-dernière lettre est a, avec une ε-transition au départ
nfa = ExtendedNFA(
    states={"i", "0", "1", "2"},
    input_symbols={"a", "b"},
    transitions={
        "i": {"": {"0"}},
        "0": {"a": {"0", "1"}, "b": {"0"}},
        "1": {"a": {"2"}, "b": {"2"}},
    },
    initial_state="i",
    final_states={"2"},
)

sans_eps = nfa.without_epsilon()
dfa = nfa.determinize()
mini = dfa.minimized()

print("NFA :", len(nfa.states), "états")
print("DFA :", len(dfa.states), "états")
print("DFA minimal :", len(mini.states), "états")

for mot in ["ab", "aa", "ba", "b", "bbab"]:
    print(mot, nfa.accepts_input(mot), sans_eps.accepts_input(mot),
          mini.accepts_input(mot))
mini.print_trace("ab")