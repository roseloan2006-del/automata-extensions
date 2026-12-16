"""Déterminisation, ε-fermeture et suppression des ε-transitions."""

from __future__ import annotations

from collections.abc import Iterable

from .._types import SelfT, State
from ..dfa import ExtendedDFA


class DeterminizationMixin:
    """Opérations propres aux automates non déterministes."""

    def epsilon_closure(self, state: State) -> frozenset[State]:
        """
        Calcule l'ε-fermeture d'un état.

        Parameters
        ----------
        state : State
            L'état de départ, qui fait partie du résultat.

        Returns
        -------
        frozenset
            Les états atteignables sans lire de lettre.

        Raises
        ------
        ValueError
            Si l'état n'appartient pas à l'automate.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        self._check_state(state)
        return self._explore({state}, self._epsilon_edges())

    def epsilon_closure_of_set(
        self, states: Iterable[State]
    ) -> frozenset[State]:
        """
        Calcule l'ε-fermeture d'un ensemble d'états.

        Parameters
        ----------
        states : iterable
            Les états de départ, qui font partie du résultat.

        Returns
        -------
        frozenset
            Les états atteignables sans lire de lettre.

        Raises
        ------
        ValueError
            Si un état n'appartient pas à l'automate.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        starts = list(states)
        for state in starts:
            self._check_state(state)
        return self._explore(starts, self._epsilon_edges())

    def is_deterministic(self) -> bool:
        """
        Teste si l'automate est déterministe.

        Il l'est s'il n'a aucune ε-transition et au plus une transition
        pour chaque couple (état, lettre).

        Returns
        -------
        bool
            Vrai si l'automate est déterministe.

        Complexity
        ----------
        O(|E|)
        """
        for row in self.transitions.values():
            for symbol, targets in row.items():
                if targets and (symbol == "" or len(targets) > 1):
                    return False
        return True

    def determinize(self) -> ExtendedDFA:
        """
        Construit un DFA équivalent par la construction des sous-ensembles.

        Chaque état du DFA est un ensemble d'états du NFA. Cette méthode
        s'appuie sur l'algorithme d'automata-lib.

        Returns
        -------
        DFA
            Un DFA complet qui accepte les mêmes mots.

        Complexity
        ----------
        O(2^|Q| · |Σ|) au pire.
        """
        return ExtendedDFA.from_nfa(self, minify=False)

    def without_epsilon(self: SelfT) -> SelfT:
        """
        Construit un NFA équivalent sans ε-transition.

        Pour chaque état, on ajoute directement les transitions que son
        ε-fermeture permettait. Un état devient final si sa fermeture
        contient un état final.

        Returns
        -------
        NFA
            Un NFA sans ε-transition qui accepte les mêmes mots.

        Complexity
        ----------
        O(|Q|³ · |Σ|)
        """
        closures = {q: self.epsilon_closure(q) for q in self.states}

        # états atteints en lisant une lettre depuis p, puis des ε
        after = {}
        for p in self.states:
            for symbol in self.input_symbols:
                targets: set[State] = set()
                for q in self.transitions.get(p, {}).get(symbol, ()):
                    targets |= closures[q]
                after[p, symbol] = targets

        transitions = {}
        final_states = set()
        for state in self.states:
            if closures[state] & self.final_states:
                final_states.add(state)
            row = {}
            for symbol in self.input_symbols:
                targets = set()
                for p in closures[state]:
                    targets |= after[p, symbol]
                if targets:
                    row[symbol] = targets
            transitions[state] = row

        return self.__class__(
            states=self.states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=final_states,
        )

    def _epsilon_edges(self) -> list[tuple[State, State]]:
        """Les arêtes (p, q) étiquetées par une ε-transition."""
        return [
            (p, q) for p, q, symbol in self.iter_transitions() if symbol == ""
        ]
