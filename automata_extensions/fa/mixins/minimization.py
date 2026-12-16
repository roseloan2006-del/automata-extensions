"""Minimisation d'un DFA."""

from __future__ import annotations

from collections import deque

from .._types import SelfT, State


class MinimizationMixin:
    """Minimisation d'un automate déterministe."""

    def minimize(self: SelfT) -> SelfT:
        """
        Nom de l'énoncé pour `minimized`.

        Returns
        -------
        DFA
            Le DFA minimal complet, comme `minimized`.

        Complexity
        ----------
        O(|Q|² · |Σ|)
        """
        return self.minimized()

    def minimized(self: SelfT) -> SelfT:
        """
        Construit le DFA minimal du même langage.

        On complète l'automate, on ne garde que les états accessibles, puis
        on fusionne chaque classe d'états équivalents. Chaque classe est
        représentée par son plus petit état.

        Returns
        -------
        DFA
            Le DFA complet minimal, qui accepte les mêmes mots.

        Complexity
        ----------
        O(|Q|² · |Σ|)
        """
        dfa = self.complete()
        accessible = dfa.accessible_states()

        representative = {}
        for block in dfa.equivalence_classes():
            block = block & accessible
            if block:
                chosen = min(block, key=str)
                for state in block:
                    representative[state] = chosen

        kept = frozenset(representative.values())
        transitions = {
            state: {
                symbol: representative[dfa.transitions[state][symbol]]
                for symbol in dfa.input_symbols
            }
            for state in kept
        }
        return self.__class__(
            states=kept,
            input_symbols=dfa.input_symbols,
            transitions=transitions,
            initial_state=representative[dfa.initial_state],
            final_states=kept & dfa.final_states,
        )

    def is_minimal(self) -> bool:
        """
        Teste si l'automate est minimal.

        Un automate incomplet est d'abord complété : son état puits compte
        comme un état. Il est minimal si tous ses états sont accessibles
        et si chaque classe d'équivalence ne contient qu'un seul état.

        Returns
        -------
        bool
            Vrai si l'automate est minimal.

        Complexity
        ----------
        O(|Q|² · |Σ|)
        """
        dfa = self.complete()
        return dfa.accessible_states() == dfa.states and len(
            dfa.equivalence_classes()
        ) == len(dfa.states)

    def brzozowski_minimized(self: SelfT) -> SelfT:
        """
        Construit le DFA minimal par l'algorithme de Brzozowski.

        On renverse l'automate et on le déterminise, puis on recommence une
        seconde fois : le résultat est le DFA minimal complet. Les états du
        résultat sont numérotés "0", "1", ... dans l'ordre de découverte.

        Returns
        -------
        DFA
            Le DFA complet minimal, qui accepte les mêmes mots.

        Complexity
        ----------
        O(2^|Q| · |Σ|) au pire, à cause des deux déterminisations.

        References
        ----------
        Brzozowski, J. A. Canonical regular expressions and minimal state
        graphs for definite events (1962).
        """
        return self._reverse_determinize()._reverse_determinize()

    def _reverse_determinize(self: SelfT) -> SelfT:
        """
        Déterminise l'automate renversé par la construction des sous-ensembles.

        Dans l'automate renversé, les états initiaux sont les états finaux
        de départ, et l'état final est l'état initial de départ. On part
        donc de l'ensemble des états finaux, sans état supplémentaire.

        Returns
        -------
        DFA
            Un DFA complet du langage miroir, aux états numérotés.

        Complexity
        ----------
        O(2^|Q| · |Σ|) au pire.
        """
        previous: dict[tuple[State, str], set[State]] = {}
        for source, target, symbol in self.iter_transitions():
            previous.setdefault((target, symbol), set()).add(source)

        start = frozenset(self.final_states)
        names = {start: "0"}
        transitions = {}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            row = transitions[names[current]] = {}
            for symbol in sorted(self.input_symbols):
                following = frozenset(
                    p for q in current for p in previous.get((q, symbol), ())
                )
                if following not in names:
                    names[following] = str(len(names))
                    queue.append(following)
                row[symbol] = names[following]

        return self.__class__(
            states=frozenset(names.values()),
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state="0",
            final_states={
                name
                for subset, name in names.items()
                if self.initial_state in subset
            },
        )
