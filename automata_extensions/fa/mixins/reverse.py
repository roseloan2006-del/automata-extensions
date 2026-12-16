"""Langage miroir."""

from __future__ import annotations


class ReverseMixin:
    """Renversement d'un automate fini."""

    def mirror(self):
        """
        Construit un NFA qui accepte les mots lus à l'envers.

        On inverse toutes les transitions. L'ancien état initial devient
        l'unique état final. Un nouvel état initial, nommé « miroir »,
        part en ε vers chaque ancien état final.

        Returns
        -------
        NFA
            Un NFA du langage miroir.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        from ..nfa import ExtendedNFA

        start = "miroir"
        while start in self.states:
            start += "_"
        transitions = {start: {"": set(self.final_states)}}
        for source, target, symbol in self.iter_transitions():
            row = transitions.setdefault(target, {})
            row.setdefault(symbol, set()).add(source)
        return ExtendedNFA(
            states=set(self.states) | {start},
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=start,
            final_states={self.initial_state},
        )
