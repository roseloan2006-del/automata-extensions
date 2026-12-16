"""Produit cartésien de deux DFA."""

from __future__ import annotations

from collections import deque

from .._types import SelfT

_MODES = {
    "intersection": lambda x, y: x and y,
    "union": lambda x, y: x or y,
    "difference": lambda x, y: x and not y,
    "symmetric_difference": lambda x, y: x != y,
}


class ProductMixin:
    """Produit cartésien de deux automates déterministes."""

    def product(self: SelfT, other, mode: str = "intersection") -> SelfT:
        """
        Construit le produit cartésien de deux DFA.

        Les états du produit sont des couples (p, q). On part de
        (initial1, initial2) et on ne construit que les couples accessibles.
        Un couple est final selon `mode`, à partir de « p est final » et
        « q est final ». Les automates incomplets sont d'abord complétés.

        Parameters
        ----------
        other : DFA
            L'autre automate, de même alphabet.
        mode : str, optional
            « intersection » (par défaut), « union », « difference »
            (mots de self qui ne sont pas dans other) ou
            « symmetric_difference ».

        Returns
        -------
        DFA
            Le produit, complet, dont les états sont des couples.

        Raises
        ------
        ValueError
            Si les alphabets diffèrent ou si le mode est inconnu.

        Complexity
        ----------
        O(|Q1| · |Q2| · |Σ|)

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages and Computation, section 4.2.
        """
        if mode not in _MODES:
            raise ValueError(f"mode inconnu : {mode}")
        if self.input_symbols != other.input_symbols:
            raise ValueError("les alphabets sont différents")
        accept = _MODES[mode]
        first = self.complete()
        second = other.complete()

        start = (first.initial_state, second.initial_state)
        transitions: dict = {}
        queue = deque([start])
        while queue:
            pair = queue.popleft()
            if pair in transitions:
                continue
            p, q = pair
            transitions[pair] = {}
            for symbol in first.input_symbols:
                target = (
                    first.transitions[p][symbol],
                    second.transitions[q][symbol],
                )
                transitions[pair][symbol] = target
                if target not in transitions:
                    queue.append(target)
        finals = {
            (p, q) for (p, q) in transitions
            if accept(p in first.final_states, q in second.final_states)
        }
        return self.__class__(
            states=set(transitions),
            input_symbols=first.input_symbols,
            transitions=transitions,
            initial_state=start,
            final_states=finals,
        )
