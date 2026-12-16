import pytest

import itertools
import re

from automata_extensions.fa.dfa import ExtendedDFA
from automata_extensions.fa.nfa import ExtendedNFA
from automata_extensions.regex import parse


@pytest.fixture
def dfa():
    """Seul le mot "ab" est accepté ; l'état "x" est inatteignable."""
    return ExtendedDFA(
        states={"0", "1", "2", "x"},
        input_symbols={"a", "b"},
        transitions={"0": {"a": "1"}, "1": {"b": "2"}, "2": {}, "x": {"a": "2"}},
        initial_state="0",
        final_states={"2"},
        allow_partial=True,
    )


@pytest.fixture
def nfa():
    """Mots qui finissent par "a", avec une ε-transition."""
    return ExtendedNFA(
        states={"i", "p", "q"},
        input_symbols={"a", "b"},
        transitions={"i": {"": {"p"}}, "p": {"a": {"p", "q"}, "b": {"p"}}},
        initial_state="i",
        final_states={"q"},
    )


WORDS = ["", "a", "b", "ab", "ba", "aba", "abb"]


def test_trace(dfa):
    assert dfa.trace("ab") == ["0", "1", "2"]
    assert dfa.trace("b") == ["0"]


def test_complete(dfa):
    assert not dfa.is_complete()
    assert dfa.complete().is_complete()


def test_complement(dfa):
    other = dfa.complemented()
    for word in WORDS:
        assert other.accepts_input(word) != dfa.accepts_input(word)


def test_useful_states(dfa):
    assert "x" not in dfa.accessible_states()
    assert dfa.useful_states() == {"0", "1", "2"}
    assert dfa.trim().states == {"0", "1", "2"}


def test_without_epsilon(nfa):
    result = nfa.without_epsilon()
    assert all("" not in row for row in result.transitions.values())
    for word in WORDS:
        assert result.accepts_input(word) == nfa.accepts_input(word)


def test_determinize_and_minimize(nfa):
    mini = nfa.determinize().minimized()
    assert mini.is_minimal()
    assert len(mini.states) == 2
    for word in WORDS:
        assert mini.accepts_input(word) == nfa.accepts_input(word)


def test_comparison(dfa):
    assert dfa.is_equivalent(dfa.complete())
    assert dfa.distinguishing_word(dfa.complemented()) == ""
    assert dfa.is_included_in(dfa)


def test_dot(nfa):
    text = nfa.to_dot()
    assert text.startswith("digraph")
    assert "doublecircle" in text
    assert "ε" in text


def test_mirror(dfa, nfa):
    for automaton in (dfa, nfa):
        mirror = automaton.mirror()
        for word in WORDS:
            assert mirror.accepts_input(word[::-1]) == automaton.accepts_input(word)


def test_prefix_and_quotients(dfa):
    assert not dfa.is_prefix_closed()
    for word in WORDS:
        assert dfa.quotient_left("a").accepts_input(word) == dfa.accepts_input("a" + word)
        assert dfa.quotient_right("b").accepts_input(word) == dfa.accepts_input(word + "b")


@pytest.mark.parametrize("regex", ["ab", "(a|b)*a", "a*b*", "(ab|b)*", "(a|b)*abb"])
def test_arden(regex):
    letters = {"a", "b"}
    original = ExtendedNFA.from_regex(regex, input_symbols=letters).determinize()
    for automaton in (original, original.minimized()):
        result = ExtendedNFA.from_regex(
            automaton.to_regex_arden(), input_symbols=letters
        )
        assert original.is_equivalent(result.determinize())


def test_grammar(dfa, nfa):
    for original in (dfa, nfa.determinize()):
        copy = ExtendedNFA.from_grammar(original.to_grammar(), input_symbols={"a", "b"})
        assert original.is_equivalent(copy.determinize())


def test_grammar_not_regular():
    with pytest.raises(ValueError):
        ExtendedNFA.from_grammar("S -> a S b | ε")


def test_equivalent_states():
    dfa = ExtendedDFA(
        states={"1", "2", "3", "4"},
        input_symbols={"a", "b"},
        transitions={
            "1": {"a": "2", "b": "1"},
            "2": {"a": "2", "b": "3"},
            "3": {"a": "4", "b": "3"},
            "4": {"a": "4", "b": "3"},
        },
        initial_state="1",
        final_states={"3", "4"},
    )
    classes = [sorted(c) for c in dfa.equivalence_classes()]
    assert classes == [["1"], ["2"], ["3", "4"]]
    assert dfa.are_equivalent_states("3", "4")
    assert not dfa.are_equivalent_states("1", "2")
    assert dfa.states_distinguishing_word("1", "2") == "b"


def test_graph():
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
    assert dfa.bfs_order() == ["0", "1", "2", "3"]
    assert dfa.successors("2") == {"2", "3"}
    assert dfa.predecessors("2") == {"1", "2"}
    components = [sorted(c) for c in dfa.strongly_connected_components()]
    assert components == [["0", "1"], ["2"], ["3"]]
    assert dfa.shortest_word() == "aab"
    assert dfa.is_infinite()


def test_epsilon_cycle_is_finite():
    nfa = ExtendedNFA(
        states={"x", "y"},
        input_symbols={"a"},
        transitions={"x": {"": {"y"}}, "y": {"": {"x"}}},
        initial_state="x",
        final_states={"y"},
    )
    assert nfa.shortest_word() == ""
    assert not nfa.is_infinite()


@pytest.mark.parametrize("text", ["(a|b)*a", "a*b", "(ab)*", "a|b*", "()", "(a|b)*abb"])
def test_derivatives_match_python_re(text):
    regex = parse(text)
    for length in range(7):
        for letters in itertools.product("ab", repeat=length):
            word = "".join(letters)
            assert regex.matches(word) == bool(re.fullmatch(text, word))


def test_derivative_step():
    assert str(parse("(a|b)*a").derivative("a")) == "(a|b)*a|ε"


def test_regex_to_dfa():
    dfa = parse("(a|b)*abb").to_dfa()
    assert len(dfa.states) == 4
    assert dfa.accepts_input("aabb")
    assert not dfa.accepts_input("abab")


def test_simplification_and_errors():
    assert str(parse("a|a")) == "a"
    assert str(parse("(a*)*")) == "a*"
    assert str(parse("a∅")) == "∅"
    with pytest.raises(ValueError):
        parse("a+b")
