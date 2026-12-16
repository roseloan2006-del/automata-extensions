"""Conversion d'un automate en expression régulière (élimination d'états)."""

from __future__ import annotations

from .arden import EPSILON, concat, star, union


class StateEliminationMixin:
    """Calcul d'une expression régulière par élimination d'états."""

    def to_regex_elimination(self) -> str | None:
        """
        Calcule une expression régulière du langage (élimination d'états).

        On ajoute un état de départ et un état d'arrivée, reliés à
        l'automate par des transitions « () » : c'est un automate
        généralisé (GNFA), dont les arêtes portent des expressions.
        On supprime ensuite les états d'origine un par un. Pour supprimer
        un état s, chaque chemin « p -> s -> q » est remplacé par une
        arête directe « p -> q » portant « R(p,s) · R(s,s)* · R(s,q) »,
        qu'on réunit avec l'arête déjà présente.

        Returns
        -------
        str or None
            L'expression, ou None si le langage est vide.

        Complexity
        ----------
        O(|Q|³) opérations sur des expressions, dont la taille peut
        croître vite.

        References
        ----------
        Sipser, M. Introduction to the Theory of Computation, lemme 1.60.
        """
        start, end = object(), object()
        edges: dict[tuple[object, object], str | None] = {}

        def add(p: object, q: object, label: str | None) -> None:
            edges[(p, q)] = union(edges.get((p, q)), label)

        add(start, self.initial_state, EPSILON)
        for state in self.final_states:
            add(state, end, EPSILON)
        for p, q, symbol in self.iter_transitions():
            add(p, q, symbol or EPSILON)

        for state in sorted(self.states, key=str):
            loop = star(edges.pop((state, state), None))
            incoming = [
                (p, label) for (p, q), label in edges.items()
                if q == state and p != state
            ]
            outgoing = [
                (q, label) for (p, q), label in edges.items()
                if p == state and q != state
            ]
            for p, before in incoming:
                for q, after in outgoing:
                    add(p, q, concat(concat(before, loop), after))
            for key in [k for k in edges if state in k]:
                del edges[key]
        return edges.get((start, end))
