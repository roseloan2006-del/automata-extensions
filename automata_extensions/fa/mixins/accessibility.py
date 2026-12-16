"""États accessibles, coaccessibles, utiles et émondage."""

from __future__ import annotations

from collections.abc import Iterable

from .._types import SelfT, State


class AccessibilityMixin:
    """Analyse d'accessibilité d'un automate fini, DFA ou NFA."""

    def accessible_states(self) -> frozenset[State]:
        """
        Calcule les états atteignables depuis l'état initial.

        Returns
        -------
        frozenset
            Les états accessibles.

        Complexity
        ----------
        O(|Q| + |E|), avec |E| le nombre de transitions.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory.
        """
        return self.reachable_from(self.initial_state)

    def is_accessible(self, state: State) -> bool:
        """
        Teste si un état est accessible.

        Parameters
        ----------
        state : State
            L'état à tester.

        Returns
        -------
        bool
            Vrai si l'état est atteignable depuis l'état initial.

        Raises
        ------
        ValueError
            Si l'état n'appartient pas à l'automate.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        self._check_state(state)
        return state in self.accessible_states()

    def reachable_from(self, state: State) -> frozenset[State]:
        """
        Calcule les états atteignables depuis un état donné.

        Parameters
        ----------
        state : State
            L'état de départ, qui fait partie du résultat.

        Returns
        -------
        frozenset
            Les états atteignables, par un parcours de graphe.

        Raises
        ------
        ValueError
            Si l'état n'appartient pas à l'automate.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        self._check_state(state)
        edges = [(p, q) for p, q, _ in self.iter_transitions()]
        return self._explore({state}, edges)

    def coaccessible_states(self) -> frozenset[State]:
        """
        Calcule les états depuis lesquels on atteint un état final.

        On parcourt l'automate à l'envers, à partir des états finaux.

        Returns
        -------
        frozenset
            Les états coaccessibles.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        reversed_edges = [(q, p) for p, q, _ in self.iter_transitions()]
        return self._explore(self.final_states, reversed_edges)

    def is_coaccessible(self, state: State) -> bool:
        """
        Teste si un état est coaccessible.

        Parameters
        ----------
        state : State
            L'état à tester.

        Returns
        -------
        bool
            Vrai si un état final est atteignable depuis cet état.

        Raises
        ------
        ValueError
            Si l'état n'appartient pas à l'automate.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        self._check_state(state)
        return state in self.coaccessible_states()

    def useful_states(self) -> frozenset[State]:
        """
        Calcule les états à la fois accessibles et coaccessibles.

        Returns
        -------
        frozenset
            Les états utiles.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return self.accessible_states() & self.coaccessible_states()

    def trim(self: SelfT) -> SelfT:
        """
        Émonde l'automate : supprime les états inutiles.

        L'état initial est toujours conservé, même si le langage est vide.
        Le langage reconnu ne change pas.

        Returns
        -------
        FA
            Un nouvel automate dont tous les états sont utiles.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        keep = self.useful_states() | {self.initial_state}
        return self._restrict(keep)

    def is_trim(self) -> bool:
        """
        Teste si l'automate est émondé.

        Un automate au langage vide est émondé s'il se réduit à son état
        initial, comme le résultat de `trim`.

        Returns
        -------
        bool
            Vrai si tous les états sont utiles.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return self.states == self.useful_states() | {self.initial_state}

    def _check_state(self, state: State) -> None:
        """Lève ValueError si state n'est pas un état de l'automate."""
        if state not in self.states:
            raise ValueError(f"état inconnu : {state}")

    @staticmethod
    def _explore(
        starts: Iterable[State], edges: Iterable[tuple[State, State]]
    ) -> frozenset[State]:
        """
        Parcours de graphe à partir de plusieurs états de départ.

        Parameters
        ----------
        starts : iterable
            Les états de départ.
        edges : iterable of (State, State)
            Les arêtes orientées du graphe.

        Returns
        -------
        frozenset
            Les départs et tous les états atteignables depuis eux.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        neighbours: dict[State, list[State]] = {}
        for source, target in edges:
            neighbours.setdefault(source, []).append(target)

        visited = set(starts)
        stack = list(visited)
        while stack:
            state = stack.pop()
            for target in neighbours.get(state, ()):
                if target not in visited:
                    visited.add(target)
                    stack.append(target)
        return frozenset(visited)
