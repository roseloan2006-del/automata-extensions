from automata_extensions.regex import parse

regex = parse("(a|b)*a")
regex.print_trace("ba")

print(regex.matches("bba"), regex.matches("ab"))

dfa = regex.to_dfa()
print(len(dfa.states), "états")
for etat in sorted(dfa.states):
    print(etat, "final" if etat in dfa.final_states else "")