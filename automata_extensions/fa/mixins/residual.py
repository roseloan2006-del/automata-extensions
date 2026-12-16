"""Automate résiduel canonique d'un langage régulier."""

from __future__ import annotations

from collections import deque


class ResidualMixin:
    """Automate résiduel (RFSA) d'un automate déterministe."""

    def residual_automaton(self):
        """
        Construit l'automate résiduel canonique du langage.

        Le résiduel d'un état q est le langage L(q) reconnu depuis q.
        Dans le DFA minimal, chaque état est un résiduel. Un résiduel est
        **composé** s'il est l'union de résiduels strictement plus petits,
        et **premier** sinon (le résiduel vide est composé). L'automate
        résiduel garde seulement les états premiers :

        - un état premier est initial si son résiduel est inclus dans
          celui de l'état initial ;
        - il est final si son résiduel contient le mot vide ;
        - il y a une transition « p -a-> r » si le résiduel de r est
          inclus dans celui de δ(p, a).

        C'est un NFA qui reconnaît le même langage, avec toujours au plus
        autant d'états que le DFA minimal, et parfois beaucoup moins.

        Returns
        -------
        NFA
            Le NFA résiduel canonique, dont les états sont ceux du DFA
            minimal qui sont premiers, plus un état initial « init ».

        Complexity
        ----------
        O(|Q|⁴ · |Σ|) dans le pire cas, avec |Q| le nombre d'états du
        DFA minimal.

        References
        ----------
        Denis, F., Lemay, A., Terlutte, A. Residual finite state automata
        (2002).
        """
        from ..nfa import ExtendedNFA

        dfa = self.minimized()
        states = sorted(dfa.states, key=str)
        below = {
            (p, q): self._included(dfa, p, q)
            for p in states for q in states
        }
        primes = [
            q for q in states
            if not self._is_composite(dfa, q, [
                p for p in states if p != q and below[(p, q)]
            ])
        ]
        start = dfa.initial_state
        transitions = {p: {} for p in primes}
        for p in primes:
            for symbol in sorted(dfa.input_symbols):
                image = dfa.transitions[p][symbol]
                targets = {r for r in primes if below[(r, image)]}
                if targets:
                    transitions[p][symbol] = targets
        initial = "init"
        while initial in primes:
            initial += "_"
        transitions[initial] = {}
        for symbol in sorted(dfa.input_symbols):
            targets = set()
            for p in primes:
                if below[(p, start)]:
                    targets |= transitions[p].get(symbol, set())
            if targets:
                transitions[initial][symbol] = targets
        finals = {p for p in primes if p in dfa.final_states}
        if start in dfa.final_states:
            finals.add(initial)
        return ExtendedNFA(
            states=set(transitions),
            input_symbols=dfa.input_symbols,
            transitions=transitions,
            initial_state=initial,
            final_states=finals,
        )

    @staticmethod
    def _included(dfa, p, q) -> bool:
        """Teste si L(p) est inclus dans L(q) dans un DFA complet."""
        seen = {(p, q)}
        queue = deque(seen)
        while queue:
            x, y = queue.popleft()
            if x in dfa.final_states and y not in dfa.final_states:
                return False
            for symbol in dfa.input_symbols:
                pair = (dfa.transitions[x][symbol],
                        dfa.transitions[y][symbol])
                if pair not in seen:
                    seen.add(pair)
                    queue.append(pair)
        return True

    @staticmethod
    def _is_composite(dfa, q, smaller) -> bool:
        """
        Teste si L(q) est l'union des résiduels de la liste `smaller`.

        On suit en parallèle q et l'ensemble des états de `smaller` :
        les deux doivent accepter exactement les mêmes mots.
        """
        start = (q, frozenset(smaller))
        seen = {start}
        queue = deque(seen)
        while queue:
            state, group = queue.popleft()
            accepted = any(x in dfa.final_states for x in group)
            if (state in dfa.final_states) != accepted:
                return False
            for symbol in dfa.input_symbols:
                pair = (
                    dfa.transitions[state][symbol],
                    frozenset(dfa.transitions[x][symbol] for x in group),
                )
                if pair not in seen:
                    seen.add(pair)
                    queue.append(pair)
        return True
