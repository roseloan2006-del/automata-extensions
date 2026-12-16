"""Comparaison de deux DFA : équivalence, inclusion, isomorphisme."""

from __future__ import annotations

from collections import deque
from collections.abc import Callable

from .._types import State


class ComparisonMixin:
    """Relations entre les langages de deux automates déterministes."""

    def distinguishing_word(self, other) -> str | None:
        """
        Cherche le plus court mot accepté par un seul des deux automates.

        Parameters
        ----------
        other : DFA
            L'autre automate, de même alphabet.

        Returns
        -------
        str or None
            Le mot, ou None si les deux langages sont égaux.

        Raises
        ------
        ValueError
            Si les alphabets sont différents.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|)
        """
        return self._search(other, lambda x, y: x != y)

    def is_equivalent(self, other) -> bool:
        """
        Teste si deux automates acceptent les mêmes mots.

        Parameters
        ----------
        other : DFA
            L'autre automate, de même alphabet.

        Returns
        -------
        bool
            Vrai si les langages sont égaux.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|)
        """
        return self.distinguishing_word(other) is None

    def is_included_in(self, other) -> bool:
        """
        Teste si le langage de self est inclus dans celui de other.

        Parameters
        ----------
        other : DFA
            L'autre automate, de même alphabet.

        Returns
        -------
        bool
            Vrai si tout mot accepté par self l'est aussi par other.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|)
        """
        return self._search(other, lambda x, y: x and not y) is None

    def is_disjoint_from(self, other) -> bool:
        """
        Teste si les deux langages n'ont aucun mot en commun.

        Parameters
        ----------
        other : DFA
            L'autre automate, de même alphabet.

        Returns
        -------
        bool
            Vrai si aucun mot n'est accepté par les deux automates.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|)
        """
        return self._search(other, lambda x, y: x and y) is None

    def language_equals(self, other) -> bool:
        """
        Nom de l'énoncé pour `is_equivalent` : langages égaux ?

        Parameters
        ----------
        other : DFA
            L'autre automate, de même alphabet.

        Returns
        -------
        bool
            Le résultat de `is_equivalent`.

        Complexity
        ----------
        Celle de `is_equivalent`.
        """
        return self.is_equivalent(other)

    def language_subset(self, other) -> bool:
        """
        Nom de l'énoncé pour is_included_in : langage inclus ?

        Parameters
        ----------
        other : DFA
            L'autre automate, de même alphabet.

        Returns
        -------
        bool
            Le résultat de `is_included_in`.

        Complexity
        ----------
        Celle de `is_included_in`.
        """
        return self.is_included_in(other)

    def language_disjoint(self, other) -> bool:
        """
        Nom de l'énoncé pour is_disjoint_from : langages disjoints ?

        Parameters
        ----------
        other : DFA
            L'autre automate, de même alphabet.

        Returns
        -------
        bool
            Le résultat de `is_disjoint_from`.

        Complexity
        ----------
        Celle de `is_disjoint_from`.
        """
        return self.is_disjoint_from(other)

    def is_isomorphic(self, other) -> bool:
        """
        Nom de l'énoncé pour is_isomorphic_to : isomorphes ?

        Parameters
        ----------
        other : DFA
            L'autre automate, de même alphabet.

        Returns
        -------
        bool
            Le résultat de `is_isomorphic_to`.

        Complexity
        ----------
        Celle de `is_isomorphic_to`.
        """
        return self.is_isomorphic_to(other)

    def is_universal(self) -> bool:
        """
        Teste si l'automate accepte tous les mots de l'alphabet.

        Returns
        -------
        bool
            Vrai si tous les états accessibles de l'automate complété
            sont finaux.

        Complexity
        ----------
        O(|Q| · |Σ|)
        """
        dfa = self.complete()
        return dfa.accessible_states() <= dfa.final_states

    def is_isomorphic_to(self, other) -> bool:
        """
        Teste si deux automates sont identiques au nom des états près.

        On lit les deux automates en parallèle depuis leurs états
        initiaux, en associant les états un à un. Seules les parties
        accessibles sont comparées.

        Parameters
        ----------
        other : DFA
            L'autre automate.

        Returns
        -------
        bool
            Vrai s'il existe une bijection des états accessibles qui
            respecte l'état initial, les états finaux et les transitions.

        Complexity
        ----------
        O(|Q| · |Σ|)
        """
        if self.input_symbols != other.input_symbols:
            return False

        mapping = {self.initial_state: other.initial_state}
        inverse = {other.initial_state: self.initial_state}
        queue = deque([self.initial_state])
        while queue:
            p = queue.popleft()
            q = mapping[p]
            if (p in self.final_states) != (q in other.final_states):
                return False
            row_p = self.transitions.get(p, {})
            row_q = other.transitions.get(q, {})
            if set(row_p) != set(row_q):
                return False
            for symbol in sorted(row_p):
                next_p, next_q = row_p[symbol], row_q[symbol]
                if next_p in mapping:
                    if mapping[next_p] != next_q:
                        return False
                elif next_q in inverse:
                    return False
                else:
                    mapping[next_p] = next_q
                    inverse[next_q] = next_p
                    queue.append(next_p)
        return True

    def _search(
        self, other, is_wanted: Callable[[bool, bool], bool]
    ) -> str | None:
        """
        Parcours en largeur des couples d'états des deux automates.

        Parameters
        ----------
        other : DFA
            L'autre automate, de même alphabet.
        is_wanted : callable
            Reçoit (p est final, q est final) et dit si le couple cherché
            est atteint.

        Returns
        -------
        str or None
            Le plus court mot qui mène à un couple cherché, ou None.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|)
        """
        if self.input_symbols != other.input_symbols:
            raise ValueError(
                "les deux automates doivent avoir le même alphabet"
            )
        first, second = self.complete(), other.complete()

        start: tuple[State, State] = (
            first.initial_state,
            second.initial_state,
        )
        queue = deque([(start, "")])
        visited = {start}
        while queue:
            (p, q), word = queue.popleft()
            if is_wanted(p in first.final_states, q in second.final_states):
                return word
            for symbol in sorted(first.input_symbols):
                pair = (
                    first.transitions[p][symbol],
                    second.transitions[q][symbol],
                )
                if pair not in visited:
                    visited.add(pair)
                    queue.append((pair, word + symbol))
        return None
