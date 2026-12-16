from automata_extensions.fa.dfa import ExtendedDFA

dfa = ExtendedDFA(
    states={"0", "1", "2", "3"},
    input_symbols={"a", "b"},
    transitions={
        "0": {"a": "1", "b": "0"},
        "1": {"a": "2", "b": "0"},
        "2": {"a": "2", "b": "3"},
        "3": {"a": "3", "b": "3"},
    },
    initial_state="0",
    final_states={"3"},
)

print(dfa.bfs_order())                      # ['0', '1', '2', '3']
print(dfa.dfs_order())                      # ['0', '1', '2', '3']
print(sorted(dfa.successors("2")), sorted(dfa.predecessors("2")))
# ['2', '3'] ['1', '2']
print([sorted(c) for c in dfa.strongly_connected_components()])
# [['0', '1'], ['2'], ['3']]
print(dfa.shortest_word())                  # aab
print(dfa.is_infinite())                    # True