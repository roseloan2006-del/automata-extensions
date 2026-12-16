"""Morphismes d'automates déterministes."""

from __future__ import annotations

from .._types import State


class MorphismMixin:
    """Applications qui respectent la structure d'un DFA."""

    def find_morphism(self, other) -> dict[State, State] | None:
        """
        Cherche un morphisme de self vers un autre DFA.

        Un morphisme est une application f des états accessibles de self
        vers ceux de other telle que :

        - f envoie l'état initial sur l'état initial ;
        - f(δ(q, a)) = δ'(f(q), a) pour toute transition ;
        - q est final si et seulement si f(q) est final.

        Dans un DFA, f est imposée par l'état initial : on la construit
        en parcourant l'automate et on vérifie qu'elle est cohérente.

        Parameters
        ----------
        other : DFA
            L'automate d'arrivée, de même alphabet.

        Returns
        -------
        dict or None
            L'application f (état de self -> état de other), ou None s'il
            n'existe aucun morphisme.

        Raises
        ------
        ValueError
            Si les alphabets diffèrent.

        Complexity
        ----------
        O(|Q| · |Σ|)
        """
        if self.input_symbols != other.input_symbols:
            raise ValueError("les alphabets sont différents")
        mapping = {self.initial_state: other.initial_state}
        stack = [self.initial_state]
        while stack:
            state = stack.pop()
            image = mapping[state]
            if (state in self.final_states) != (image in other.final_states):
                return None
            for symbol, target in self.transitions[state].items():
                expected = other.transitions.get(image, {}).get(symbol)
                if expected is None:
                    return None
                if target not in mapping:
                    mapping[target] = expected
                    stack.append(target)
                elif mapping[target] != expected:
                    return None
        return mapping

    def is_morphism(self, mapping: dict[State, State], other) -> bool:
        """
        Vérifie qu'une application est un morphisme vers un autre DFA.

        Parameters
        ----------
        mapping : dict
            Une application des états accessibles de self vers ceux de
            other.
        other : DFA
            L'automate d'arrivée, de même alphabet.

        Returns
        -------
        bool
            Vrai si les trois conditions de `find_morphism` sont vérifiées.

        Complexity
        ----------
        O(|Q| · |Σ|)
        """
        if self.input_symbols != other.input_symbols:
            return False
        if mapping.get(self.initial_state) != other.initial_state:
            return False
        for state in self.accessible_states():
            if state not in mapping:
                return False
            image = mapping[state]
            if (state in self.final_states) != (image in other.final_states):
                return False
            for symbol, target in self.transitions[state].items():
                expected = other.transitions.get(image, {}).get(symbol)
                if mapping.get(target) != expected:
                    return False
        return True
