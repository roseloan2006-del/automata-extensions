"""Tests des expressions régulières et des dérivées de Brzozowski."""

import itertools
import re

import pytest

from automata_extensions.regex import EMPTY, EPSILON, parse


def all_words(max_length):
    """Tous les mots sur {a, b} jusqu'à une longueur donnée."""
    for length in range(max_length + 1):
        for letters in itertools.product("ab", repeat=length):
            yield "".join(letters)


@pytest.mark.parametrize(
    "text", ["(a|b)*a", "a*b", "(ab)*", "a|b*", "()", "(a|b)*abb"]
)
def test_derivatives_match_python_re(text):
    """Comparaison avec le module re de Python sur tous les petits mots."""
    regex = parse(text)
    for word in all_words(6):
        assert regex.matches(word) == bool(re.fullmatch(text, word))


def test_derivative_step():
    """Une dérivée à la main."""
    assert str(parse("(a|b)*a").derivative("a")) == "(a|b)*a|ε"


def test_derivative_word_and_trace():
    """La trace donne une dérivée par lettre lue."""
    regex = parse("ab*")
    steps = regex.trace("abb")
    assert len(steps) == 4
    assert steps[-1] == regex.derivative_word("abb")
    assert steps[-1].nullable()


def test_print_trace(capsys):
    """L'affichage se termine par le verdict."""
    parse("ab").print_trace("ab")
    assert capsys.readouterr().out.strip().endswith("accepté")
    parse("ab").print_trace("b")
    assert capsys.readouterr().out.strip().endswith("refusé")


def test_nullable():
    """Le mot vide est accepté par ε, les étoiles et certaines unions."""
    assert parse("ε").nullable()
    assert parse("a*").nullable()
    assert parse("a|ε").nullable()
    assert not parse("a").nullable()
    assert not parse("∅").nullable()


def test_letters():
    """Les lettres de l'expression."""
    assert parse("(a|b)*c").letters() == {"a", "b", "c"}
    assert parse("ε").letters() == set()


def test_regex_to_dfa():
    """Cas classique : le DFA minimal de « (a|b)*abb » a 4 états."""
    dfa = parse("(a|b)*abb").to_dfa()
    assert len(dfa.states) == 4
    assert dfa.accepts_input("aabb")
    assert not dfa.accepts_input("abab")


def test_to_dfa_empty_language():
    """Cas vide : un seul état puits non final."""
    dfa = parse("∅").to_dfa(input_symbols={"a"})
    assert len(dfa.states) == 1
    assert dfa.final_states == frozenset()


def test_to_dfa_epsilon():
    """Cas minimal : « ε » accepte seulement le mot vide."""
    dfa = parse("ε").to_dfa(input_symbols={"a"})
    assert dfa.accepts_input("")
    assert not dfa.accepts_input("a")


def test_to_dfa_alphabet_too_small():
    """Une lettre hors de l'alphabet lève une ValueError."""
    with pytest.raises(ValueError):
        parse("ab").to_dfa(input_symbols={"a"})


def test_simplification():
    """Les expressions sont simplifiées à la construction."""
    assert str(parse("a|a")) == "a"
    assert str(parse("(a*)*")) == "a*"
    assert str(parse("a∅")) == "∅"
    assert parse("b|a") == parse("a|b")
    assert parse("aε") == parse("a")
    assert parse("∅*") == EPSILON
    assert parse("a|∅") == parse("a")
    assert parse("∅") == EMPTY


def test_parse_ignores_spaces():
    """Les espaces sont ignorés."""
    assert parse(" a | b ") == parse("a|b")


@pytest.mark.parametrize("text", ["a+b", "a?", "a.b", "[ab]", "a{2}", "a\\b"])
def test_parse_unsupported_characters(text):
    """Les opérateurs non pris en charge lèvent une ValueError."""
    with pytest.raises(ValueError):
        parse(text)


@pytest.mark.parametrize("text", ["(a", "a)", "*a", "(*)"])
def test_parse_syntax_errors(text):
    """Parenthèses ou étoiles mal placées : ValueError."""
    with pytest.raises(ValueError):
        parse(text)
