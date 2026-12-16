"""Propriétés du langage : préfixe-clos et quotients."""

from __future__ import annotations

from collections.abc import Iterable

from .._types import SelfT, State


class LanguageMixin:
    """Opérations sur le langage d'un automate déterministe."""

    def is_prefix_closed(self) -> bool:
        """
        Teste si le langage est clos par préfixe.

        Un langage est clos par préfixe si tout préfixe d'un mot du langage
        est aussi dans le langage. C'est le cas quand tous les états utiles
        (accessibles et coaccessibles) sont finaux.

        Returns
        -------
        bool
            Vrai si le langage est clos par préfixe.

        Complexity
        ----------
        O(|Q| + |E|)
        """
        return self.useful_states() <= self.final_states

    def prefix_closed_sublanguage(self: SelfT) -> SelfT:
        """
        Construit le plus grand sous-langage clos par préfixe.

        C'est l'ensemble des mots dont **tous** les préfixes (le mot lui
        même compris) sont dans le langage. On ne garde que les états
        finals atteignables depuis l'état initial en ne passant que par
        des états finals : toute transition vers un état non final mène
        à un puits.

        Returns
        -------
        DFA
            Un DFA complet du plus grand sous-langage clos par préfixe.
            Il est vide si l'état initial n'est pas final.

        Complexity
        ----------
        O(|Q| · |Σ|)
        """
        dfa = self.complete()
        start = dfa.initial_state
        kept = set()
        if start in dfa.final_states:
            kept.add(start)
            stack = [start]
            while stack:
                state = stack.pop()
                for target in dfa.transitions[state].values():
                    if target in dfa.final_states and target not in kept:
                        kept.add(target)
                        stack.append(target)
        sink = "puits"
        while sink in kept:
            sink += "_"
        transitions = {
            state: {
                symbol: (target if target in kept else sink)
                for symbol, target in dfa.transitions[state].items()
            }
            for state in kept
        }
        transitions[sink] = {symbol: sink for symbol in dfa.input_symbols}
        return self.__class__(
            states=kept | {sink},
            input_symbols=dfa.input_symbols,
            transitions=transitions,
            initial_state=start if kept else sink,
            final_states=kept,
        )

    def quotient_left(self: SelfT, word: str) -> SelfT:
        """
        Construit le quotient à gauche : {v | word·v est dans le langage}.

        On lit word depuis l'état initial, puis on prend l'état atteint
        comme nouvel état initial.

        Parameters
        ----------
        word : str
            Le mot à retirer au début.

        Returns
        -------
        DFA
            Un DFA complet du quotient.

        Raises
        ------
        ValueError
            Si word contient une lettre hors de l'alphabet.

        Complexity
        ----------
        O(|word| + |Q| · |Σ|)
        """
        dfa = self.complete()
        start = dfa._read(dfa.initial_state, word)
        return self._rebuild(dfa, start, dfa.final_states)

    def quotient_right(self: SelfT, word: str) -> SelfT:
        """
        Construit le quotient à droite : {u | u·word est dans le langage}.

        Un état devient final si lire word depuis lui mène à un état final.

        Parameters
        ----------
        word : str
            Le mot à retirer à la fin.

        Returns
        -------
        DFA
            Un DFA complet du quotient.

        Raises
        ------
        ValueError
            Si word contient une lettre hors de l'alphabet.

        Complexity
        ----------
        O(|Q| · |word| + |Q| · |Σ|)
        """
        dfa = self.complete()
        finals = {
            q for q in dfa.states if dfa._read(q, word) in dfa.final_states
        }
        return self._rebuild(dfa, dfa.initial_state, finals)

    def _read(self, state: State, word: str) -> State:
        """
        Lit un mot depuis un état d'un DFA complet.

        Parameters
        ----------
        state : State
            L'état de départ.
        word : str
            Le mot à lire.

        Returns
        -------
        State
            L'état atteint.

        Raises
        ------
        ValueError
            Si une lettre n'est pas dans l'alphabet.

        Complexity
        ----------
        O(|word|)
        """
        for symbol in word:
            if symbol not in self.input_symbols:
                raise ValueError(f"lettre inconnue : {symbol}")
            state = self.transitions[state][symbol]
        return state

    def _rebuild(
        self: SelfT,
        dfa,
        initial_state: State,
        final_states: Iterable[State],
    ) -> SelfT:
        """
        Reconstruit un DFA avec un autre état initial et d'autres finals.

        Parameters
        ----------
        dfa : DFA
            L'automate dont on garde les états et les transitions.
        initial_state : State
            Le nouvel état initial.
        final_states : iterable
            Les nouveaux états finaux.

        Returns
        -------
        DFA
            Le nouvel automate.

        Complexity
        ----------
        O(|Q| · |Σ|)
        """
        return self.__class__(
            states=dfa.states,
            input_symbols=dfa.input_symbols,
            transitions=dfa.transitions,
            initial_state=initial_state,
            final_states=final_states,
        )
