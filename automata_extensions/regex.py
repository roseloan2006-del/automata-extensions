"""Expressions régulières et dérivées de Brzozowski."""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable
from dataclasses import dataclass

UNSUPPORTED = "+?.[]{}\\"


class Regex:
    """
    Expression régulière sous forme normalisée.

    Six cas : `Empty`, `Epsilon`, `Symbol`, `Union`, `Concat` et `Star`.
    Les fonctions `union`, `concat` et `star` simplifient les expressions
    pour que le nombre de dérivées reste fini.
    """

    def nullable(self) -> bool:
        """
        Teste si le mot vide appartient au langage.

        Returns
        -------
        bool
            Vrai si l'expression accepte le mot vide.

        Complexity
        ----------
        O(taille de l'expression)
        """
        raise NotImplementedError

    def derivative(self, letter: str) -> Regex:
        """
        Calcule la dérivée de Brzozowski par une lettre.

        Parameters
        ----------
        letter : str
            La lettre.

        Returns
        -------
        Regex
            L'expression des mots w tels que « letter·w » est accepté.

        Complexity
        ----------
        O(taille de l'expression)

        References
        ----------
        Brzozowski, J. A. Derivatives of regular expressions (1964).
        """
        raise NotImplementedError

    def letters(self) -> set[str]:
        """
        Liste les lettres utilisées dans l'expression.

        Returns
        -------
        set of str
            Les lettres.

        Complexity
        ----------
        O(taille de l'expression)
        """
        raise NotImplementedError

    def derivative_word(self, word: str) -> Regex:
        """
        Calcule la dérivée par un mot, lettre après lettre.

        Parameters
        ----------
        word : str
            Le mot.

        Returns
        -------
        Regex
            L'expression des mots w tels que « word·w » est accepté.

        Complexity
        ----------
        O(|word| · taille de l'expression)
        """
        regex = self
        for letter in word:
            regex = regex.derivative(letter)
        return regex

    def matches(self, word: str) -> bool:
        """
        Teste si l'expression accepte un mot.

        Parameters
        ----------
        word : str
            Le mot à tester.

        Returns
        -------
        bool
            Vrai si word est dans le langage.

        Complexity
        ----------
        O(|word| · taille de l'expression)
        """
        return self.derivative_word(word).nullable()

    def trace(self, word: str) -> list[Regex]:
        """
        Donne les expressions obtenues après chaque lettre d'un mot.

        Parameters
        ----------
        word : str
            Le mot à lire.

        Returns
        -------
        list of Regex
            L'expression de départ, puis une dérivée par lettre lue.

        Complexity
        ----------
        O(|word| · taille de l'expression)
        """
        steps = [self]
        for letter in word:
            steps.append(steps[-1].derivative(letter))
        return steps

    def print_trace(self, word: str) -> None:
        """
        Affiche chaque dérivée, puis le verdict.

        Parameters
        ----------
        word : str
            Le mot à lire.

        Complexity
        ----------
        O(|word| · taille de l'expression)
        """
        steps = self.trace(word)
        print("expression :", steps[0])
        for letter, step in zip(word, steps[1:]):
            print(f"dérivée par {letter} :", step)
        print("accepté" if steps[-1].nullable() else "refusé")

    def to_nfa(self, input_symbols: Iterable[str] | None = None):
        """
        Construit un NFA du langage par la construction de Thompson.

        Chaque opérateur devient un petit automate à un état de départ et
        un état d'arrivée, relié aux autres par des ε-transitions :
        une lettre est une flèche, l'union ajoute un départ et une
        arrivée communs, la concaténation met les automates bout à bout,
        l'étoile ajoute un retour en arrière et un court-circuit.

        Parameters
        ----------
        input_symbols : iterable of str, optional
            L'alphabet. Par défaut, les lettres de l'expression.

        Returns
        -------
        NFA
            Un NFA avec ε-transitions, de taille au plus 2 fois celle de
        l'expression. Ses états s'appellent « t0 », « t1 », etc.

        Raises
        ------
        ValueError
            Si l'expression utilise une lettre hors de l'alphabet.

        Complexity
        ----------
        O(n), avec n la taille de l'expression.

        References
        ----------
        Thompson, K. Regular expression search algorithm (1968).
        """
        from .fa.nfa import ExtendedNFA

        found = self.letters()
        letters = set(input_symbols) if input_symbols is not None else found
        if not found <= letters:
            raise ValueError(
                f"lettres hors de l'alphabet : {sorted(found - letters)}"
            )
        transitions: dict[str, dict[str, set[str]]] = {}

        def new() -> str:
            name = f"t{len(transitions)}"
            transitions[name] = {}
            return name

        def link(p: str, letter: str, q: str) -> None:
            transitions[p].setdefault(letter, set()).add(q)

        def build(regex: Regex) -> tuple[str, str]:
            if isinstance(regex, Symbol):
                start, end = new(), new()
                link(start, regex.char, end)
            elif isinstance(regex, Epsilon):
                start, end = new(), new()
                link(start, "", end)
            elif isinstance(regex, Union):
                start, end = new(), new()
                for term in regex.terms:
                    first, last = build(term)
                    link(start, "", first)
                    link(last, "", end)
            elif isinstance(regex, Concat):
                parts = [build(factor) for factor in regex.factors]
                for (_, last), (first, _) in zip(parts, parts[1:]):
                    link(last, "", first)
                start, end = parts[0][0], parts[-1][1]
            elif isinstance(regex, Star):
                start, end = new(), new()
                first, last = build(regex.inner)
                link(start, "", first)
                link(start, "", end)
                link(last, "", first)
                link(last, "", end)
            else:  # Empty : aucun chemin de départ à arrivée
                start, end = new(), new()
            return start, end

        start, end = build(self)
        return ExtendedNFA(
            states=set(transitions),
            input_symbols=letters,
            transitions=transitions,
            initial_state=start,
            final_states={end},
        )

    def to_dfa(self, input_symbols: Iterable[str] | None = None):
        """
        Construit le DFA dont les états sont les dérivées de l'expression.

        Parameters
        ----------
        input_symbols : iterable of str, optional
            L'alphabet. Par défaut, les lettres de l'expression.

        Returns
        -------
        DFA
            Un DFA complet du langage. L'état « ∅ » est le puits.

        Raises
        ------
        ValueError
            Si l'expression utilise une lettre hors de l'alphabet.

        Complexity
        ----------
        O(n · |Σ| · taille), avec n le nombre de dérivées distinctes.
        """
        from .fa.dfa import ExtendedDFA

        found = self.letters()
        letters = set(input_symbols) if input_symbols is not None else found
        if not found <= letters:
            raise ValueError(
                f"lettres hors de l'alphabet : {sorted(found - letters)}"
            )

        seen = {self}
        queue = deque([self])
        transitions: dict[str, dict[str, str]] = {}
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

    def nullable(self) -> bool:
        """Le langage vide ne contient pas le mot vide."""
        return False

    def derivative(self, letter: str) -> Regex:
        """La dérivée du langage vide est vide."""
        return EMPTY

    def letters(self) -> set[str]:
        """Aucune lettre."""
        return set()

    def __str__(self) -> str:
        """Écrit « ∅ »."""
        return "∅"


@dataclass(frozen=True)
class Epsilon(Regex):
    """Langage réduit au mot vide."""

    def nullable(self) -> bool:
        """Le mot vide est dans le langage."""
        return True

    def derivative(self, letter: str) -> Regex:
        """Aucun mot ne commence par une lettre : la dérivée est vide."""
        return EMPTY

    def letters(self) -> set[str]:
        """Aucune lettre."""
        return set()

    def __str__(self) -> str:
        """Écrit « ε »."""
        return "ε"


@dataclass(frozen=True)
class Symbol(Regex):
    """Une lettre."""

    char: str

    def nullable(self) -> bool:
        """Une lettre n'accepte pas le mot vide."""
        return False

    def derivative(self, letter: str) -> Regex:
        """La dérivée est ε si la lettre est la bonne, ∅ sinon."""
        return EPSILON if letter == self.char else EMPTY

    def letters(self) -> set[str]:
        """La lettre elle-même."""
        return {self.char}

    def __str__(self) -> str:
        """Écrit la lettre."""
        return self.char


@dataclass(frozen=True)
class Union(Regex):
    """Union d'au moins deux termes, triés et sans doublon."""

    terms: tuple

    def nullable(self) -> bool:
        """Vrai si un terme accepte le mot vide."""
        return any(t.nullable() for t in self.terms)

    def derivative(self, letter: str) -> Regex:
        """L'union des dérivées des termes."""
        return union(*(t.derivative(letter) for t in self.terms))

    def letters(self) -> set[str]:
        """Les lettres de tous les termes."""
        return set().union(*(t.letters() for t in self.terms))

    def __str__(self) -> str:
        """Écrit les termes séparés par « | »."""
        return "|".join(str(t) for t in self.terms)


@dataclass(frozen=True)
class Concat(Regex):
    """Concaténation d'au moins deux facteurs."""

    factors: tuple

    def nullable(self) -> bool:
        """Vrai si tous les facteurs acceptent le mot vide."""
        return all(f.nullable() for f in self.factors)

    def derivative(self, letter: str) -> Regex:
        """
        Dérive le premier facteur.

        Si le premier facteur accepte le mot vide, il peut disparaître :
        on ajoute alors la dérivée du reste.
        """
        first, rest = self.factors[0], concat(*self.factors[1:])
        result = concat(first.derivative(letter), rest)
        if first.nullable():
            result = union(result, rest.derivative(letter))
        return result

    def letters(self) -> set[str]:
        """Les lettres de tous les facteurs."""
        return set().union(*(f.letters() for f in self.factors))

    def __str__(self) -> str:
        """Écrit les facteurs, avec des parenthèses autour des unions."""
        return "".join(
            f"({f})" if isinstance(f, Union) else str(f)
            for f in self.factors
        )


@dataclass(frozen=True)
class Star(Regex):
    """Étoile de Kleene."""

    inner: Regex

    def nullable(self) -> bool:
        """Une étoile accepte toujours le mot vide."""
        return True

    def derivative(self, letter: str) -> Regex:
        """La dérivée de l'intérieur, suivie de l'étoile."""
        return concat(self.inner.derivative(letter), self)

    def letters(self) -> set[str]:
        """Les lettres de l'intérieur."""
        return self.inner.letters()

    def __str__(self) -> str:
        """Écrit « a* » ou « (...)* »."""
        if isinstance(self.inner, Symbol):
            return f"{self.inner}*"
        return f"({self.inner})*"


EMPTY = Empty()
EPSILON = Epsilon()


def union(*terms: Regex) -> Regex:
    """
    Fait l'union simplifiée de plusieurs expressions.

    Parameters
    ----------
    *terms : Regex
        Les expressions à réunir.

    Returns
    -------
    Regex
        L'union mise à plat, sans ∅ ni doublon, triée.

    Complexity
    ----------
    O(n log n), avec n le nombre de termes.
    """
    flat = set()
    for term in terms:
        flat.update(term.terms if isinstance(term, Union) else [term])
    flat.discard(EMPTY)
    if not flat:
        return EMPTY
    if len(flat) == 1:
        return next(iter(flat))
    return Union(tuple(sorted(flat, key=str)))


def concat(*factors: Regex) -> Regex:
    """
    Fait la concaténation simplifiée de plusieurs expressions.

    Parameters
    ----------
    *factors : Regex
        Les expressions à concaténer.

    Returns
    -------
    Regex
        La concaténation mise à plat, sans ε, où ∅ absorbe tout.

    Complexity
    ----------
    O(n), avec n le nombre de facteurs.
    """
    flat: list[Regex] = []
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


def star(regex: Regex) -> Regex:
    """
    Met une expression sous une étoile, en simplifiant.

    Parameters
    ----------
    regex : Regex
        L'expression.

    Returns
    -------
    Regex
        ε si regex est ∅ ou ε, regex si elle est déjà une étoile (car
        (r*)* = r*), et « regex* » sinon.

    Complexity
    ----------
    O(1)
    """
    if regex in (EMPTY, EPSILON):
        return EPSILON
    if isinstance(regex, Star):
        return regex
    return Star(regex)


def parse(text: str) -> Regex:
    """
    Lit une expression régulière.

    Syntaxe : lettres, « | » pour l'union, « * » pour l'étoile,
    parenthèses, « ε » ou « () » pour le mot vide et « ∅ » pour le langage
    vide. Les espaces sont ignorés.

    Parameters
    ----------
    text : str
        L'expression à lire.

    Returns
    -------
    Regex
        L'expression, simplifiée.

    Raises
    ------
    ValueError
        Si l'expression utilise un caractère non pris en charge
        (« + ? . [ ] { } \\ »), si une parenthèse manque ou est en trop,
        ou si une étoile n'a rien devant elle.

    Complexity
    ----------
    O(|text|)
    """
    text = "".join(text.split())
    for char in text:
        if char in UNSUPPORTED:
            raise ValueError(f"caractère non pris en charge : {char}")
    parser = _Parser(text)
    regex = parser.union()
    if parser.peek() is not None:
        raise ValueError(
            f"parenthèse fermante en trop, position {parser.position}"
        )
    return regex


class _Parser:
    """Analyseur par descente récursive de la grammaire des expressions."""

    def __init__(self, text: str) -> None:
        """Prépare l'analyse de text, depuis le début."""
        self.text = text
        self.position = 0

    def peek(self) -> str | None:
        """Renvoie le caractère courant sans l'avancer, ou None à la fin."""
        if self.position < len(self.text):
            return self.text[self.position]
        return None

    def union(self) -> Regex:
        """Lit des concaténations séparées par « | »."""
        terms = [self.concatenation()]
        while self.peek() == "|":
            self.position += 1
            terms.append(self.concatenation())
        return union(*terms)

    def concatenation(self) -> Regex:
        """Lit des facteurs à la suite, jusqu'à « | », « ) » ou la fin."""
        factors = []
        while self.peek() not in (None, "|", ")"):
            factors.append(self.repetition())
        return concat(*factors)

    def repetition(self) -> Regex:
        """Lit un atome suivi d'un nombre quelconque d'étoiles."""
        regex = self.atom()
        while self.peek() == "*":
            self.position += 1
            regex = star(regex)
        return regex

    def atom(self) -> Regex:
        """Lit une lettre, ε, ∅ ou une expression entre parenthèses."""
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
