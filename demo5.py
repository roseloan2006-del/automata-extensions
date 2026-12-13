from automata_extensions.fa.nfa import ExtendedNFA


def build(regex):
    nfa = ExtendedNFA.from_regex(regex, input_symbols={"a", "b"})
    return nfa.determinize()


ends_with_a = build("(a|b)*a")
contains_a = build("(a|b)*a(a|b)*")

print(ends_with_a.is_equivalent(contains_a))       # False
print(ends_with_a.distinguishing_word(contains_a)) # ab
print(ends_with_a.is_included_in(contains_a))      # True
print(contains_a.is_included_in(ends_with_a))      # False