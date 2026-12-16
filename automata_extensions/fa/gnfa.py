"""GNFA étendu : automate généralisé dont les arêtes portent des regex."""

from __future__ import annotations

from automata.fa.gnfa import GNFA

from ._types import SelfT, State
from .base import ExtendedFA
from .mixins.arden import EPSILON, concat, star, union


class ExtendedGNFA(ExtendedFA, GNFA):
    """
    GNFA d'automata-lib enrichi : construction et élimination d'états.

    Un GNFA a un état initial sans arête entrante, un état final sans
    arête sortante, et une expression régulière sur chaque arête (« "" »
    pour le mot vide, None pour aucune arête). Il sert à passer d'un
    automate à une expression régulière en supprimant les états un à un.

    La lecture de mots n'a pas de sens sur un GNFA : les méthodes
    d'exécution héritées ne sont pas à utiliser.
    """

    @classmethod
    def from_automaton(cls, automaton) -> ExtendedGNFA:
        """
        Construit un GNFA équivalent à un DFA ou à un NFA.

        On ajoute un état initial et un état final, reliés à l'automate
        par des arêtes « ε », puis on regroupe les transitions de même
        départ et de même arrivée en une seule arête (union des lettres).

        Parameters
        ----------
        automaton : DFA or NFA
            L'automate de départ.

        Returns
        -------
        ExtendedGNFA
            Le GNFA du même langage, dont les états sont ceux de
            l'automate plus « début » et « fin ».

        Complexity
        ----------
        O(|Q|² + |E|)
        """
        taken = set(automaton.states)
        start, end = "début", "fin"
        while start in taken:
            start += "_"
        taken.add(start)
        while end in taken:
            end += "_"
        edges: dict[tuple[State, State], str | None] = {}

        def add(p: State, q: State, label: str) -> None:
            edges[(p, q)] = union(edges.get((p, q)), label)

        add(start, automaton.initial_state, EPSILON)
        for state in automaton.final_states:
            add(state, end, EPSILON)
        for p, q, symbol in automaton.iter_transitions():
            add(p, q, symbol or EPSILON)
        states = set(automaton.states) | {start, end}
        return cls._from_edges(
            states, automaton.input_symbols, edges, start, end
        )

    def eliminate_state(self: SelfT, state: State) -> SelfT:
        """
        Supprime un état en le remplaçant par des arêtes directes.

        Pour chaque chemin « p -> state -> q », l'arête « p -> q » devient
        « R(p,q) | R(p,state) · R(state,state)* · R(state,q) ».

        Parameters
        ----------
        state : State
            L'état à supprimer, ni initial ni final.

        Returns
        -------
        ExtendedGNFA
            Un GNFA du même langage, avec un état de moins.

        Raises
        ------
        ValueError
            Si l'état est inconnu, initial ou final.

        Complexity
        ----------
        O(|Q|²) opérations sur des expressions.
        """
        if state not in self.states:
            raise ValueError(f"état inconnu : {state}")
        if state in (self.initial_state, self.final_state):
            raise ValueError("on ne supprime ni l'état initial ni le final")
        edges = self._edges()
        loop = star(edges.get((state, state)))
        remaining = self.states - {state}
        new_edges: dict[tuple[State, State], str | None] = {}
        for p in remaining - {self.final_state}:
            for q in remaining - {self.initial_state}:
                direct = edges.get((p, q))
                through = concat(
                    concat(edges.get((p, state)), loop),
                    edges.get((state, q)),
                )
                new_edges[(p, q)] = union(direct, through)
        return self._from_edges(
            remaining, self.input_symbols, new_edges,
            self.initial_state, self.final_state,
        )

    def elimination_steps(self: SelfT) -> list[SelfT]:
        """
        Donne tous les GNFA intermédiaires de l'élimination d'états.

        On supprime les états autres que l'initial et le final, dans
        l'ordre alphabétique de leur nom.

        Returns
        -------
        list
            Le GNFA de départ, puis un GNFA après chaque suppression. Le
            dernier n'a plus que l'état initial et l'état final.

        Complexity
        ----------
        O(|Q|³) opérations sur des expressions.
        """
        steps = [self]
        current = self
        middle = self.states - {self.initial_state, self.final_state}
        for state in sorted(middle, key=str):
            current = current.eliminate_state(state)
            steps.append(current)
        return steps

    def to_regex(self) -> str:
        """
        Calcule l'expression régulière du langage du GNFA.

        On supprime tous les états intermédiaires, puis on lit l'arête
        qui va de l'état initial à l'état final.

        Returns
        -------
        str
            L'expression (« () » pour le mot vide, « ∅ » pour le langage
            vide).

        Complexity
        ----------
        O(|Q|³) opérations sur des expressions.
        """
        last = self.elimination_steps()[-1]
        label = last._edges().get((last.initial_state, last.final_state))
        return "∅" if label is None else label

    def _edges(self) -> dict[tuple[State, State], str]:
        """Renvoie les arêtes (p, q) -> expression, sans les arêtes None."""
        edges = {}
        for p, row in self.transitions.items():
            for q, label in row.items():
                if label is not None:
                    edges[(p, q)] = EPSILON if label == "" else label
        return edges

    @classmethod
    def _from_edges(cls, states, symbols, edges, start, end):
        """
        Construit un GNFA complet à partir d'un dictionnaire d'arêtes.

        Parameters
        ----------
        states : set
            Les états, dont `start` et `end`.
        symbols : set of str
            L'alphabet.
        edges : dict
            (p, q) -> expression ou None. Les arêtes absentes valent None.
        start, end : State
            L'état initial et l'état final.

        Returns
        -------
        ExtendedGNFA
            Un GNFA où chaque état (sauf `end`) a une valeur vers chaque
            état (sauf `start`).

        Complexity
        ----------
        O(|Q|²)
        """
        transitions = {}
        for p in states - {end}:
            transitions[p] = {}
            for q in states - {start}:
                label = edges.get((p, q))
                transitions[p][q] = "" if label == EPSILON else label
        return cls(
            states=set(states),
            input_symbols=set(symbols),
            transitions=transitions,
            initial_state=start,
            final_state=end,
        )
