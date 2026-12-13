from exemples import dfa

print(dfa.mirror().accepts_input("ba"))        # True
print(dfa.is_prefix_closed())                  # False
print(dfa.quotient_left("a").accepts_input("b"))   # True
print(dfa.quotient_right("b").accepts_input("a"))  # True