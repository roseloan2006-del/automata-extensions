"""Opérations rationnelles sur les DFA (concaténation, étoile, miroir)."""

from __future__ import annotations

from .._types import SelfT


class OperationsMixin:
    """
    Opérations que automata-lib ne propose que sur les NFA.

    L'union, l'intersection, la différence et le complément existent déjà
    sur les DFA d'automata-lib et renvoient des `ExtendedDFA`. Ici, on
    passe par un NFA puis on redéterminise : le résultat est un DFA.
    """

    def concatenate(self: SelfT, other: SelfT) -> SelfT:
        """
        Construit un DFA du langage « L1·L2 ».

        Parameters
        ----------
        other : DFA
            Le second automate, de même alphabet.

        Returns
        -------
        DFA
            Un DFA qui accepte les mots u·v avec u dans L1 et v dans L2.

        Raises
        ------
        ValueError
            Si les alphabets sont différents.

        Complexity
        ----------
        O(2^(|Q1| + |Q2|)) au pire, à cause de la déterminisation.
        """
        from ..nfa import ExtendedNFA

        self._check_same_alphabet(other)
        first = ExtendedNFA.from_dfa(self)
        second = ExtendedNFA.from_dfa(other)
        return first.concatenate(second).determinize()

    def kleene_star(self: SelfT) -> SelfT:
        """
        Construit un DFA du langage « L* ».

        Returns
        -------
        DFA
            Un DFA qui accepte toute suite (éventuellement vide) de mots
            de L.

        Complexity
        ----------
        O(2^|Q|) au pire, à cause de la déterminisation.
        """
        from ..nfa import ExtendedNFA

        return ExtendedNFA.from_dfa(self).kleene_star().determinize()

    def reverse(self: SelfT) -> SelfT:
        """
        Construit un DFA du langage miroir.

        Returns
        -------
        DFA
            Un DFA qui accepte les mots lus à l'envers.

        Complexity
        ----------
        O(2^|Q|) au pire, à cause de la déterminisation.
        """
        return self.mirror().determinize()

    def _check_same_alphabet(self, other) -> None:
        """
        Vérifie que deux automates ont le même alphabet.

        Raises
        ------
        ValueError
            Si les alphabets sont différents.

        Complexity
        ----------
        O(|Σ|)
        """
        if self.input_symbols != other.input_symbols:
            raise ValueError(
                "les deux automates doivent avoir le même alphabet"
            )
