"""Tests de l'exécution d'un mot."""


def test_trace_classical(parity):
    assert parity.trace("aba") == ["pair", "impair", "impair", "pair"]


def test_trace_empty_word(parity):
    assert parity.trace("") == ["pair"]


def test_trace_stops_when_no_transition(partial):
    assert partial.trace("b") == ["0"]
    assert partial.trace("abb") == ["0", "1", "2"]


def test_trace_letter_outside_alphabet(parity):
    assert parity.trace("axa") == ["pair", "impair"]


def test_trace_nfa_gives_sets(epsilon_nfa):
    steps = epsilon_nfa.trace("ba")
    assert steps[0] == frozenset({"i", "p"})
    assert steps[-1] == frozenset({"p", "q"})


def test_print_trace(parity, capsys):
    parity.print_trace("ab")
    output = capsys.readouterr().out
    assert "lit a -> impair" in output
    assert output.strip().endswith("refusé")
