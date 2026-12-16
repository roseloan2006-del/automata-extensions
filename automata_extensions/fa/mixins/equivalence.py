class EquivalenceMixin:
    """États équivalents d'un DFA (partition de Moore)."""

    def equivalence_classes(self):
        """Classes d'états indiscernables, du DFA complété."""
        dfa = self.complete()
        letters = sorted(dfa.input_symbols)
        block = {q: int(q in dfa.final_states) for q in dfa.states}
        count = len(set(block.values()))
        while True:
            signature = {
                q: (block[q], tuple(block[dfa.transitions[q][a]] for a in letters))
                for q in dfa.states
            }
            ids = {sig: i for i, sig in enumerate(sorted(set(signature.values())))}
            block = {q: ids[signature[q]] for q in dfa.states}
            if len(ids) == count:
                break
            count = len(ids)

        classes = {}
        for state, number in block.items():
            classes.setdefault(number, set()).add(state)
        return sorted(
            (frozenset(c) for c in classes.values()),
            key=lambda c: min(map(str, c)),
        )

    def are_equivalent_states(self, p, q):
        """Vrai si p et q acceptent les mêmes mots."""
        return self.states_distinguishing_word(p, q) is None

    def states_distinguishing_word(self, p, q):
        """Plus court mot accepté depuis un seul des deux états, sinon None."""
        dfa = self.complete()
        for state in (p, q):
            if state not in dfa.states:
                raise ValueError(f"état inconnu : {state}")
        from_p = self._rebuild(dfa, p, dfa.final_states)
        from_q = self._rebuild(dfa, q, dfa.final_states)
        return from_p.distinguishing_word(from_q)