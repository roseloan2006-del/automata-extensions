"""États équivalents d'un DFA (partition de Moore)."""

from collections.abc import Iterable
from itertools import combinations

from .._types import SelfT, State


class EquivalenceMixin:
    """Classes d'états indiscernables d'un automate déterministe."""

    def equivalence_classes(self) -> list[frozenset[State]]:
        """
        Calcule les classes d'états équivalents (Myhill-Nerode).

        Deux états sont équivalents si, en lisant n'importe quel mot depuis
        l'un ou depuis l'autre, on obtient le même verdict. On part de deux
        blocs (états finaux et non finaux), puis on raffine : deux états
        d'un même bloc sont séparés dès qu'une lettre les envoie dans des
        blocs différents. On s'arrête quand plus rien ne change.

        Un automate incomplet est d'abord complété : l'état puits
        apparaît alors dans les classes.

        Returns
        -------
        list of frozenset
            Les classes, triées par leur plus petit état.

        Complexity
        ----------
        O(|Q|² · |Σ|) : au plus |Q| tours de raffinement.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory.
        """
        dfa = self.complete()
        letters = sorted(dfa.input_symbols)
        block = {q: int(q in dfa.final_states) for q in dfa.states}
        count = len(set(block.values()))
        while True:
            signature = {
                q: (
                    block[q],
                    tuple(block[dfa.transitions[q][a]] for a in letters),
                )
                for q in dfa.states
            }
            numbers = {
                sig: i for i, sig in enumerate(sorted(set(signature.values())))
            }
            block = {q: numbers[signature[q]] for q in dfa.states}
            if len(numbers) == count:
                break
            count = len(numbers)

        classes: dict[int, set[State]] = {}
        for state, number in block.items():
            classes.setdefault(number, set()).add(state)
        return sorted(
            (frozenset(c) for c in classes.values()),
            key=lambda c: min(map(str, c)),
        )

    def are_equivalent_states(self, p: State, q: State) -> bool:
        """
        Teste si deux états acceptent les mêmes mots.

        Parameters
        ----------
        p, q : State
            Les deux états à comparer.

        Returns
        -------
        bool
            Vrai si aucun mot ne les distingue.

        Raises
        ------
        ValueError
            Si un des états n'appartient pas à l'automate.

        Complexity
        ----------
        O(|Q|² · |Σ|)
        """
        return self.states_distinguishing_word(p, q) is None

    def states_distinguishing_word(self, p: State, q: State) -> str | None:
        """
        Cherche le plus court mot qui distingue deux états.

        Parameters
        ----------
        p, q : State
            Les deux états à comparer.

        Returns
        -------
        str or None
            Un mot accepté depuis un seul des deux états, ou None si les
            états sont équivalents.

        Raises
        ------
        ValueError
            Si un des états n'appartient pas à l'automate.

        Complexity
        ----------
        O(|Q|² · |Σ|) : parcours en largeur des couples d'états.
        """
        dfa = self.complete()
        for state in (p, q):
            if state not in dfa.states:
                raise ValueError(f"état inconnu : {state}")
        from_p = self._rebuild(dfa, p, dfa.final_states)
        from_q = self._rebuild(dfa, q, dfa.final_states)
        return from_p.distinguishing_word(from_q)

    def distinguishable_pairs(self) -> frozenset[frozenset[State]]:
        """
        Calcule les couples d'états distinguables.

        Returns
        -------
        frozenset of frozenset
            Chaque couple {p, q} est un ensemble de deux états qu'un mot
            au moins sépare, dans l'automate complété.

        Complexity
        ----------
        O(|Q|² · |Σ|)
        """
        classes = self.equivalence_classes()
        return frozenset(
            frozenset({p, q})
            for first, second in combinations(classes, 2)
            for p in first
            for q in second
        )

    def _rebuild(
        self: SelfT,
        dfa,
        initial_state: State,
        final_states: Iterable[State],
    ) -> SelfT:
        """
        Reconstruit un DFA avec un autre état initial et d'autres finals.
        """
        return self.__class__(
            states=dfa.states,
            input_symbols=dfa.input_symbols,
            transitions=dfa.transitions,
            initial_state=initial_state,
            final_states=final_states,
        )
