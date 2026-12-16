"""Complétion et complément d'un DFA."""

from __future__ import annotations

from .._types import SelfT


class CompletionMixin:
    """Complétion et complément d'un automate déterministe."""

    def is_complete(self) -> bool:
        """
        Teste si chaque état a une transition pour chaque lettre.

        Returns
        -------
        bool
            Vrai si l'automate est complet.

        Complexity
        ----------
        O(|Q| · |Σ|)
        """
        return all(
            symbol in self.transitions.get(state, {})
            for state in self.states
            for symbol in self.input_symbols
        )

    def complete(self: SelfT, sink: str = "puits") -> SelfT:
        """
        Complète l'automate avec un état puits si nécessaire.

        Les transitions manquantes mènent à un état non final dont on ne
        sort plus. Un automate déjà complet est renvoyé tel quel.

        Parameters
        ----------
        sink : str, optional
            Nom de l'état puits ajouté.

        Returns
        -------
        DFA
            Un automate complet qui accepte les mêmes mots.

        Raises
        ------
        ValueError
            Si un état porte déjà le nom du puits.

        Complexity
        ----------
        O(|Q| · |Σ|)
        """
        if self.is_complete():
            return self
        if sink in self.states:
            raise ValueError(f"l'état {sink} existe déjà")

        states = frozenset(self.states) | {sink}
        transitions = {}
        for state in states:
            transitions[state] = dict(self.transitions.get(state, {}))
            for symbol in self.input_symbols:
                transitions[state].setdefault(symbol, sink)

        return self.__class__(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=self.final_states,
        )

    def complemented(self: SelfT) -> SelfT:
        """
        Construit l'automate du langage complémentaire.

        On complète d'abord l'automate, puis on échange états finaux et
        non finaux. Sans complétion, un mot bloqué faute de transition
        resterait refusé par les deux automates.

        Returns
        -------
        DFA
            Un automate qui accepte exactement les mots refusés.

        Complexity
        ----------
        O(|Q| · |Σ|)
        """
        dfa = self.complete()
        return self.__class__(
            states=dfa.states,
            input_symbols=dfa.input_symbols,
            transitions=dfa.transitions,
            initial_state=dfa.initial_state,
            final_states=dfa.states - dfa.final_states,
        )
