class LanguageMixin:
    """Préfixes et quotients du langage d'un DFA."""

    def is_prefix_closed(self):
        """Vrai si tout début d'un mot accepté est aussi accepté."""
        return self.useful_states() <= self.final_states

    def quotient_left(self, word):
        """DFA des mots v tels que word + v est accepté."""
        dfa = self.complete()
        start = dfa._read(dfa.initial_state, word)
        return self._rebuild(dfa, start, dfa.final_states)

    def quotient_right(self, word):
        """DFA des mots u tels que u + word est accepté."""
        dfa = self.complete()
        finals = {q for q in dfa.states if dfa._read(q, word) in dfa.final_states}
        return self._rebuild(dfa, dfa.initial_state, finals)

    def _read(self, state, word):
        """État atteint en lisant word depuis state (DFA complet)."""
        for symbol in word:
            if symbol not in self.input_symbols:
                raise ValueError(f"lettre inconnue : {symbol}")
            state = self.transitions[state][symbol]
        return state

    def _rebuild(self, dfa, initial_state, final_states):
        """Copie de dfa avec un autre départ et d'autres états finaux."""
        return self.__class__(
            states=dfa.states,
            input_symbols=dfa.input_symbols,
            transitions=dfa.transitions,
            initial_state=initial_state,
            final_states=final_states,
        )
