from automata_extensions.fa.nfa import ExtendedNFA
from exemples import dfa, nfa

print(dfa.to_regex_arden())  # ab

regex = nfa.to_regex_arden()
print(regex)                 # ((a|b)*)a

again = ExtendedNFA.from_regex(regex, input_symbols={"a", "b"})
print(nfa.determinize().is_equivalent(again.determinize()))  # True