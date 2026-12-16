"""Mélange (shuffle) de deux langages."""

from __future__ import annotations


class ShuffleMixin:
    """Mélange de deux automates finis."""

    def shuffle(self, other):
        """
        Construit un NFA du mélange des deux langages.

        Le mélange de L1 et L2 est l'ensemble des mots obtenus en
        entrelaçant un mot u de L1 et un mot v de L2, sans changer l'ordre
        des lettres de u ni celui des lettres de v. Par exemple, le mélange
        de {ab} et {c} est {abc, acb, cab}.

        Les états sont des couples (p, q). À chaque pas, l'un des deux
        automates avance pendant que l'autre reste en place. Un couple est
        final si ses deux composantes le sont.

        Parameters
        ----------
        other : FA
            L'autre automate. Les alphabets peuvent être différents.

        Returns
        -------
        NFA
            Le NFA du mélange. Ses états sont des couples.

        Complexity
        ----------
        O((|Q1| · |E2| + |Q2| · |E1|)), avec |E| le nombre de transitions.

        References
        ----------
        Hopcroft, Motwani, Ullman. Introduction to Automata Theory,
        Languages and Computation (exercice sur le mélange).
        """
        from ..nfa import ExtendedNFA

        edges1 = list(self.iter_transitions())
        edges2 = list(other.iter_transitions())
        transitions: dict = {
            (p, q): {} for p in self.states for q in other.states
        }
        for p, target, symbol in edges1:
            for q in other.states:
                row = transitions[(p, q)]
                row.setdefault(symbol or "", set()).add((target, q))
        for q, target, symbol in edges2:
            for p in self.states:
                row = transitions[(p, q)]
                row.setdefault(symbol or "", set()).add((p, target))
        return ExtendedNFA(
            states=set(transitions),
            input_symbols=set(self.input_symbols) | set(other.input_symbols),
            transitions=transitions,
            initial_state=(self.initial_state, other.initial_state),
            final_states={
                (p, q)
                for p in self.final_states for q in other.final_states
            },
        )
