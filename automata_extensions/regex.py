from collections import deque
from dataclasses import dataclass

UNSUPPORTED = "+?.[]{}\\"


class Regex:
    """Expression régulière sous forme normalisée (base des six cas)."""

    def nullable(self):
        """Vrai si le mot vide appartient au langage."""
        raise NotImplementedError

    def derivative(self, letter):
        """Dérivée de Brzozowski : mots w tels que letter + w est accepté."""
        raise NotImplementedError

    def letters(self):
        """Lettres utilisées dans l'expression."""
        raise NotImplementedError

    def derivative_word(self, word):
        """Dérivée par un mot, lettre après lettre."""
        regex = self
        for letter in word:
            regex = regex.derivative(letter)
        return regex

    def matches(self, word):
        """Vrai si l'expression accepte word."""
        return self.derivative_word(word).nullable()

    def trace(self, word):
        """Liste des expressions obtenues après chaque lettre de word."""
        steps = [self]
        for letter in word:
            steps.append(steps[-1].derivative(letter))
        return steps

    def print_trace(self, word):
        """Affiche chaque dérivée, puis le verdict."""
        steps = self.trace(word)
        print("expression :", steps[0])
        for letter, step in zip(word, steps[1:]):
            print(f"dérivée par {letter} :", step)
        print("accepté" if steps[-1].nullable() else "refusé")

    def to_dfa(self, input_symbols=None):
        """DFA dont les états sont les dérivées de l'expression."""
        from .fa.dfa import ExtendedDFA

        found = self.letters()
        letters = set(input_symbols) if input_symbols is not None else found
        if not found <= letters:
            raise ValueError(f"lettres hors de l'alphabet : {sorted(found - letters)}")

        seen = {self}
        queue = deque([self])
        transitions = {}
        while queue:
            current = queue.popleft()
            row = transitions[str(current)] = {}
            for letter in sorted(letters):
                following = current.derivative(letter)
                row[letter] = str(following)
                if following not in seen:
                    seen.add(following)
                    queue.append(following)

        return ExtendedDFA(
            states={str(r) for r in seen},
            input_symbols=letters,
            transitions=transitions,
            initial_state=str(self),
            final_states={str(r) for r in seen if r.nullable()},
        )


@dataclass(frozen=True)
class Empty(Regex):
    """Langage vide."""

    def nullable(self):
        return False

    def derivative(self, letter):
        return EMPTY

    def letters(self):
        return set()

    def __str__(self):
        return "∅"


@dataclass(frozen=True)
class Epsilon(Regex):
    """Langage réduit au mot vide."""

    def nullable(self):
        return True

    def derivative(self, letter):
        return EMPTY

    def letters(self):
        return set()

    def __str__(self):
        return "ε"


@dataclass(frozen=True)
class Symbol(Regex):
    """Une lettre."""

    char: str

    def nullable(self):
        return False

    def derivative(self, letter):
        return EPSILON if letter == self.char else EMPTY

    def letters(self):
        return {self.char}

    def __str__(self):
        return self.char


@dataclass(frozen=True)
class Union(Regex):
    """Union d'au moins deux termes, triés et sans doublon."""

    terms: tuple

    def nullable(self):
        return any(t.nullable() for t in self.terms)

    def derivative(self, letter):
        return union(*(t.derivative(letter) for t in self.terms))

    def letters(self):
        return set().union(*(t.letters() for t in self.terms))

    def __str__(self):
        return "|".join(str(t) for t in self.terms)


@dataclass(frozen=True)
class Concat(Regex):
    """Concaténation d'au moins deux facteurs."""

    factors: tuple

    def nullable(self):
        return all(f.nullable() for f in self.factors)

    def derivative(self, letter):
        first, rest = self.factors[0], concat(*self.factors[1:])
        result = concat(first.derivative(letter), rest)
        if first.nullable():  # le premier facteur peut disparaître
            result = union(result, rest.derivative(letter))
        return result

    def letters(self):
        return set().union(*(f.letters() for f in self.factors))

    def __str__(self):
        return "".join(
            f"({f})" if isinstance(f, Union) else str(f) for f in self.factors
        )


@dataclass(frozen=True)
class Star(Regex):
    """Étoile de Kleene."""

    inner: Regex

    def nullable(self):
        return True

    def derivative(self, letter):
        return concat(self.inner.derivative(letter), self)

    def letters(self):
        return self.inner.letters()

    def __str__(self):
        if isinstance(self.inner, Symbol):
            return f"{self.inner}*"
        return f"({self.inner})*"


EMPTY = Empty()
EPSILON = Epsilon()


def union(*terms):
    """Union simplifiée : à plat, sans ∅ ni doublon, triée."""
    flat = set()
    for term in terms:
        flat.update(term.terms if isinstance(term, Union) else [term])
    flat.discard(EMPTY)
    if not flat:
        return EMPTY
    if len(flat) == 1:
        return next(iter(flat))
    return Union(tuple(sorted(flat, key=str)))


def concat(*factors):
    """Concaténation simplifiée : à plat, sans ε, et ∅ absorbe tout."""
    flat = []
    for factor in factors:
        flat.extend(factor.factors if isinstance(factor, Concat) else [factor])
    if EMPTY in flat:
        return EMPTY
    flat = [f for f in flat if f != EPSILON]
    if not flat:
        return EPSILON
    if len(flat) == 1:
        return flat[0]
    return Concat(tuple(flat))


def star(regex):
    """Étoile simplifiée : ∅* = ε* = ε et (r*)* = r*."""
    if regex in (EMPTY, EPSILON):
        return EPSILON
    if isinstance(regex, Star):
        return regex
    return Star(regex)


def parse(text):
    """Lit une expression : lettres, |, *, parenthèses, ε (ou ()) et ∅."""
    text = "".join(text.split())
    for char in text:
        if char in UNSUPPORTED:
            raise ValueError(f"caractère non pris en charge : {char}")
    parser = _Parser(text)
    regex = parser.union()
    if parser.peek() is not None:
        raise ValueError(f"parenthèse fermante en trop, position {parser.position}")
    return regex


class _Parser:
    """Analyseur par descente récursive."""

    def __init__(self, text):
        self.text = text
        self.position = 0

    def peek(self):
        if self.position < len(self.text):
            return self.text[self.position]
        return None

    def union(self):
        terms = [self.concatenation()]
        while self.peek() == "|":
            self.position += 1
            terms.append(self.concatenation())
        return union(*terms)

    def concatenation(self):
        factors = []
        while self.peek() not in (None, "|", ")"):
            factors.append(self.repetition())
        return concat(*factors)

    def repetition(self):
        regex = self.atom()
        while self.peek() == "*":
            self.position += 1
            regex = star(regex)
        return regex

    def atom(self):
        char = self.peek()
        self.position += 1
        if char == "(":
            regex = self.union()
            if self.peek() != ")":
                raise ValueError("parenthèse non fermée")
            self.position += 1
            return regex
        if char == "*":
            raise ValueError("étoile sans expression avant elle")
        if char == "ε":
            return EPSILON
        if char == "∅":
            return EMPTY
        return Symbol(char)
