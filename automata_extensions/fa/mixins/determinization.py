from ..dfa import ExtendedDFA


class DeterminizationMixin:
    """Déterminisation et suppression des ε-transitions."""

    def determinize(self):
        """Renvoie un DFA équivalent (construction des sous-ensembles)."""
        return ExtendedDFA.from_nfa(self, minify=False)

    def without_epsilon(self):
        """Renvoie un NFA équivalent sans ε-transitions."""
        states = set(self.states)
        transitions = {}
        final_states = set()
        for state in states:
            closure = self._epsilon_closure(state)
            if closure & self.final_states:
                final_states.add(state)
            transitions[state] = {}
            for symbol in self.input_symbols:
                targets = set()
                for p in closure:
                    for q in self.transitions.get(p, {}).get(symbol, set()):
                        targets |= self._epsilon_closure(q)
                if targets:
                    transitions[state][symbol] = targets
        return self.__class__(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=final_states,
        )

    def _epsilon_closure(self, state):
        """États atteignables depuis state sans lire de lettre."""
        edges = [(p, q) for p, q, symbol in self.iter_transitions() if symbol == ""]
        return self._explore({state}, edges)