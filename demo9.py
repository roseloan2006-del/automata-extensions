from automata_extensions.fa.nfa import ExtendedNFA
from exemples import dfa

text = dfa.to_grammar()
print(text)

again = ExtendedNFA.from_grammar(text, input_symbols={"a", "b"})
print(dfa.is_equivalent(again.determinize()))   # True

even = ExtendedNFA.from_grammar("S -> a A | b S | ε\nA -> a S | b A")
print(even.accepts_input("abab"), even.accepts_input("ab"))  # True False