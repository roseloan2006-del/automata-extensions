"""Conversion d'un automate en expression régulière (lemme d'Arden)."""

from __future__ import annotations

from .._types import State

END = object()
EPSILON = "()"


def union(a: str | None, b: str | None) -> str | None:
    """
    Fait l'union de deux expressions, None étant le langage vide.

    Parameters
    ----------
    a, b : str or None
        Les deux expressions.

    Returns
    -------
    str or None
        L'expression « a|b », simplifiée si l'une est vide ou si elles
        sont égales.

    Complexity
    ----------
    O(|a| + |b|)
    """
    if a is None:
        return b
    if b is None or a == b:
        return a
    return f"{a}|{b}"


def _has_top_level_union(text: str) -> bool:
    """
    Teste si une « | » apparaît en dehors de toute parenthèse.

    Parameters
    ----------
    text : str
        Une expression régulière.

    Returns
    -------
    bool
        Vrai pour « a|b », faux pour « (a|b)* » ou « ab ».

    Complexity
    ----------
    O(|text|)
    """
    depth = 0
    for char in text:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        elif char == "|" and depth == 0:
            return True
    return False


def concat(a: str | None, b: str | None) -> str | None:
    """
    Concatène deux expressions, None étant le langage vide.

    Parameters
    ----------
    a, b : str or None
        Les deux expressions. « () » désigne le mot vide.

    Returns
    -------
    str or None
        L'expression « ab », avec des parenthèses autour des unions et sans
        « () » inutile. None si l'une des deux est vide.

    Complexity
    ----------
    O(|a| + |b|)
    """
    if a is None or b is None:
        return None
    if a == EPSILON:
        return b
    if b == EPSILON:
        return a
    a = f"({a})" if _has_top_level_union(a) else a
    b = f"({b})" if _has_top_level_union(b) else b
    return a + b


def star(a: str | None) -> str:
    """
    Met une expression sous une étoile de Kleene.

    Parameters
    ----------
    a : str or None
        L'expression, None étant le langage vide.

    Returns
    -------
    str
        « a* » (entre parenthèses si a a plus d'une lettre). Le résultat
        est « () » si a est vide ou égal à « () ».

    Complexity
    ----------
    O(|a|)
    """
    if a is None or a == EPSILON:
        return EPSILON
    return f"{a}*" if len(a) == 1 else f"({a})*"


def solve_arden(a: str | None, b: str | None) -> str | None:
    """
    Résout l'équation « X = a·X | b » par le lemme d'Arden.

    Si a ne contient pas le mot vide, la seule solution est « X = a*·b ».
    Sinon, c'est la plus petite solution. L'équation « X = a·X | b »
    exprime que X est soit b, soit a suivi de X.

    Parameters
    ----------
    a : str or None
        Le coefficient de X (None pour le langage vide).
    b : str or None
        Le second membre (None pour le langage vide).

    Returns
    -------
    str or None
        L'expression « a*·b », ou None si b est vide.

    Complexity
    ----------
    O(|a| + |b|)

    References
    ----------
    Arden, D. N. Delayed-logic and finite-state machines (1961).
    """
    return concat(star(a), b)


class ArdenMixin:
    """Calcul d'une expression régulière équivalente à l'automate."""

    def equation_system(self) -> list[str]:
        """
        Écrit le système d'équations du langage, une équation par état.

        Pour chaque état q, « L(q) » est le langage reconnu depuis q :
        « L(q) = a·L(p) | ... » avec une alternative par transition
        « q -a-> p », plus « ε » si q est final. Résoudre ce système avec
        le lemme d'Arden donne `to_regex_arden`.

        Returns
        -------
        list of str
            Une équation par état, l'état initial en premier.

        Complexity
        ----------
        O(|Q| + |E| log |E|)
        """
        rows: dict[State, list[str]] = {q: [] for q in self.states}
        for p, q, symbol in self.iter_transitions():
            term = f"L({self._show(q)})"
            rows[p].append(f"{symbol}·{term}" if symbol else term)
        for q in self.final_states:
            rows[q].append("ε")
        others = sorted(self.states - {self.initial_state}, key=str)
        return [
            f"L({self._show(q)}) = " + (" | ".join(sorted(rows[q])) or "∅")
            for q in [self.initial_state] + others
        ]

    def to_regex_arden(self) -> str | None:
        """
        Calcule une expression régulière du langage (lemme d'Arden).

        Chaque état q devient l'équation « L(q) = Σ a·L(q') + ε » (le ε
        seulement si q est final). On élimine les états un par un : une
        équation « X = A·X + B » se résout en « X = A*·B ». L'état
        initial est éliminé en dernier, et son équation donne l'expression.

        Le mot vide s'écrit « () », comme dans automata-lib.

        Returns
        -------
        str or None
            L'expression, ou None si le langage est vide.

        Complexity
        ----------
        O(|Q|³) opérations sur des expressions, dont la taille peut
        croître vite (jusqu'à exponentiellement dans le pire cas).

        References
        ----------
        Arden, D. N. Delayed-logic and finite-state machines (1961).
        """
        equations: dict[State, dict[object, str | None]] = {
            state: {} for state in self.states
        }
        for state in self.final_states:
            equations[state][END] = EPSILON
        for p, q, symbol in sorted(self.iter_transitions(), key=str):
            old = equations[p].get(q)
            equations[p][q] = union(old, symbol or EPSILON)
        start = self.initial_state
        others = sorted(self.states - {start}, key=str)
        for state in others + [start]:
            loop = equations[state].pop(state, None)
            equations[state] = {
                key: solve_arden(loop, value)
                for key, value in equations[state].items()
            }
            for other, row in equations.items():
                if other != state and state in row:
                    factor = row.pop(state)
                    for key, value in equations[state].items():
                        row[key] = union(row.get(key), concat(factor, value))
        return equations[start].get(END)

    def to_regex(self, method: str = "arden") -> str:
        """
        Donne une expression régulière du langage, lisible par `parse`.

        Parameters
        ----------
        method : str, optional
            « arden » (par défaut, `to_regex_arden`) ou « elimination »
            (`to_regex_elimination`).

        Raises
        ------
        ValueError
            Si la méthode est inconnue.

        Returns
        -------
        str
            L'expression régulière (« () » pour le mot vide, « ∅ » pour
            le langage vide).

        Complexity
        ----------
        O(|Q|³) opérations sur des expressions.
        """
        if method == "arden":
            result = self.to_regex_arden()
        elif method == "elimination":
            result = self.to_regex_elimination()
        else:
            raise ValueError(f"méthode inconnue : {method}")
        return "∅" if result is None else result
