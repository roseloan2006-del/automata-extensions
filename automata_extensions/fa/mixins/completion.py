class CompletionMixin:
    """Complétion et complément d'un DFA."""

    def is_complete(self):
        """Vrai si chaque état a une transition pour chaque lettre."""
        return all(
            symbol in self.transitions.get(state, {})
            for state in self.states
            for symbol in self.input_symbols
        )

    def complete(self, sink="puits"):
        """Renvoie un DFA complet, avec un état puits si nécessaire."""
        if self.is_complete():
            return self
        if sink in self.states:
            raise ValueError(f"l'état {sink} existe déjà")

        states = set(self.states) | {sink}
        transitions = {}
        for state in states:
            transitions[state] = dict(self.transitions.get(state, {}))
            for symbol in self.input_symbols:
                transitions[state].setdefault(symbol, sink)

        return self.__class__(
            states=states,
            input_symbols=self.input_symbols,
            transitions=transitions,
            initial_state=self.initial_state,
            final_states=self.final_states,
        )

    def complemented(self):
        """Renvoie le DFA qui accepte les mots refusés par celui-ci."""
        dfa = self.complete()
        return self.__class__(
            states=dfa.states,
            input_symbols=dfa.input_symbols,
            transitions=dfa.transitions,
            initial_state=dfa.initial_state,
            final_states=dfa.states - dfa.final_states,
        )